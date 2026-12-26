"""Sonde du L201, jeu INCHANGÉ, aucun tirage consommé : où sortirait le ballon tenu s'il n'était pas borné au terrain ?

`match._place_at_foot` appelle `clamp_to_pitch` sur le ballon au pied, puis sur le ballon de la touche en cours ; la sonde
relaie cet appel et garde le point non borné qui a donné la position du ballon. Sortie : premier instant d'une possession où
ce point est hors du terrain (`restart.exit_point`, depuis la position du ballon au pas précédent).
- ligne : « but » (entre les poteaux), « but contre son camp », « ligne de but », « touche » ;
- façon : « conduite », « contrôle » (réception), « rotation » (il se retourne avant son geste) ;
- suite : une autre sortie a déjà eu lieu depuis le dernier arrêt de jeu ; avec la règle, le jeu se serait arrêté à la
  première. Tout se lit hors suites, total brut à côté ;
- posé : ballon placé par le corps d'un joueur presque arrêté, hors touche en cours : déplacement réel depuis le pas
  précédent sous `conduite._HEADING_MPS` (un joueur bloqué contre la ligne garde une vitesse qu'il ne parcourt pas) ;
  ancienne définition à côté (contrôle ou rotation, ou moins de 0,5 m/s vers la ligne hors touche en cours) ;
- gardien : gardien adverse au contact du ballon (`match._contacts`) dans la même possession, 1 s ou moins avant la sortie ;
- visé dehors : point de conduite hors du terrain ou à moins de 0,1 m d'une ligne ;
- marqué : son équipe marque avant le prochain arrêt de jeu (but qui existe déjà) ;
- but qui disparaîtrait : but réel précédé, dans la même action, d'une première sortie qui n'était pas ce but.

  python l201_sorties.py DEBUT N SORTIE.json [--processus 18]    python l201_sorties.py --lire SORTIE.json
  python l201_sorties.py --neutre DEBUT N [--processus 6]    (empreintes sans sonde, comparées à SORTIE.json par --contre F)
"""
import hashlib
import json
import math
import os
import random
import sys

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src")]
import scripts.processus  # noqa: E402,F401
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from v2engine import conduite, match  # noqa: E402
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M  # noqa: E402

TICK_S = match.TICK_SECONDS
SEED, MOVING_MPS, EDGE_M, CONTACT_S = 20260923, 0.5, 0.1, 1.0


class Probe:
    def __init__(self) -> None:
        self.raw, self.on, self.rows, self.holder, self.out = [], False, [], None, None
        self.places, self.ball_at, self.contact_s, self.action, self.lost = {}, None, -math.inf, [], 0
        self.clamp, self.place = match.clamp_to_pitch, match._place_at_foot

    def clamped(self, point):
        if self.on:
            self.raw.append(point)
        return self.clamp(point)

    def placed(self, ball, holder, now_s):
        before, turning = ball.position, ball.pending is not None and ball.pending[0] == holder.name
        receiving, controlling = ball.receiving or turning, bool(ball.receiving)
        touch, self.raw, self.on = ball.touch, [], True
        try:
            self.place(ball, holder, now_s)
        finally:
            self.on = False
        if self.holder != holder.name:
            self.holder, self.out, self.contact_s = holder.name, None, -math.inf
        if not self.raw:  # ballon en main ou coup franc : à sa position
            return
        point = next((p for p in reversed(self.raw) if self.clamp(p) == ball.position), None)
        crossing = None if point is None else match.exit_point(before, point)
        if crossing is None:
            return
        line, spot = crossing
        if self.out is not None:
            self.out["duree"] = round(now_s - self.out["s"], 1)
            return
        rolling = len(self.raw) == 2 and point is self.raw[1] and ball.touch is touch
        normal = (-1.0 if spot.x < 1.0 else 1.0, 0.0) if line == "but" else (0.0, -1.0 if spot.y < 1.0 else 1.0)
        moved = (holder.position - self.places.get(holder.name, holder.position)) * (1.0 / TICK_S)  # déplacement réel
        outward = moved.x * normal[0] + moved.y * normal[1]
        where = line
        if line == "but":
            inside = abs(spot.y - match.GOAL_CENTER_Y) < match.GOAL_WIDTH_M / 2.0
            own = (holder.team == "home") == (spot.x < 1.0)
            where = ("but contre son camp" if own else "but") if inside else "ligne de but"
        aim = ball.dribble[1] if ball.dribble is not None and ball.dribble[0] == holder.name else None
        self.out = {"s": round(now_s, 1), "joueur": holder.name, "equipe": holder.team, "poste": holder.poste, "ligne": where,
                    "facon": "contrôle" if controlling else "rotation" if turning else "conduite",
                    "pose": not rolling and moved.length() < conduite._HEADING_MPS,
                    "pose_ancien": receiving or (not rolling and outward < MOVING_MPS),
                    "gardien": False, "marque": False, "suite": bool(self.action),
                    "vitesse_totale": round(moved.length(), 2), "vitesse": round(outward, 2), "x": round(spot.x, 1), "y": round(spot.y, 1), "duree": 0.0, "neuf": True,
                    "vise_dehors": aim is not None and not (EDGE_M <= aim.x <= PITCH_LENGTH_M - EDGE_M and EDGE_M <= aim.y <= PITCH_WIDTH_M - EDGE_M)}
        self.rows.append(self.out)
        self.action.append(self.out)

    def tick(self, now_s, players, ball, scoring_team) -> None:
        if self.holder is not None and self.ball_at is not None:
            mine = next((p.team for p in players if p.name == self.holder), None)
            if match._contacts(self.ball_at, ball.position, TICK_S, [p for p in players if p.team != mine and p.poste == "GK"]):
                self.contact_s = now_s
        if self.out is not None and self.out.pop("neuf", False):
            self.out["gardien"] = now_s - self.contact_s <= CONTACT_S + 1e-6
        if scoring_team is not None and self.action:
            for row in self.action:
                row["marque"] = row["equipe"] == scoring_team
            first = self.action[0]
            self.lost += not (first["ligne"] == "but" and first["equipe"] == scoring_team)
        if ball.restart is not None:
            self.action = []
        if ball.holder != self.holder:
            self.holder, self.out, self.contact_s = None, None, -math.inf
        self.places, self.ball_at = {p.name: p.position for p in players}, ball.position


def play(i: int, bare: bool = False) -> dict:
    clubs, probe = load_clubs(CLUBS_PATH, "Ligue 1"), Probe()
    if not bare:
        match.clamp_to_pitch, match._place_at_foot = probe.clamped, probe.placed
    try:
        random.seed(SEED + i)
        trace = match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=90.0,
                                     **({} if bare else {"observer": probe.tick}))
    finally:
        match.clamp_to_pitch, match._place_at_foot = probe.clamp, probe.place
    kinds = {}
    for e in trace.restarts:
        kinds[e.kind] = kinds.get(e.kind, 0) + 1
    return {"graine": i, "empreinte": hashlib.sha256(repr(trace).encode()).hexdigest()[:16], "sorties": probe.rows, "buts_perdus": probe.lost,
            "buts": trace.home_goals + trace.away_goals, "remises": kinds}


def bare(i: int) -> str:
    return play(i, True)["empreinte"]


def read(rows: list[dict]) -> None:
    n, rng = len(rows), random.Random(1)
    samples = [[rng.randrange(n) for _ in range(n)] for _ in range(4000)]

    def line(label, num, den=None, scale=1.0, unit="", bar=None):
        a, b = [num(r) for r in rows], [1 if den is None else den(r) for r in rows]
        def value(idx):
            d = sum(b[i] for i in idx)
            return scale * sum(a[i] for i in idx) / d if d else math.nan
        boots = sorted(v for v in map(value, samples) if not math.isnan(v))
        low, high = (boots[int(0.025 * len(boots))], boots[int(0.975 * len(boots)) - 1]) if boots else (math.nan, math.nan)
        verdict = "" if bar is None else f"  seuil {bar} : " + ("tout en dessous" if high < bar else "tout au-dessus" if low > bar else "entre les deux")
        print(f"  {label:<66} {value(range(n)):7.2f}{unit} [{low:.2f} ; {high:.2f}]{verdict}")

    def many(test=lambda s: True, raw=False):
        return lambda r: sum(bool(test(s)) and (raw or not s["suite"]) for s in r["sorties"])
    print(f"{n} matchs, par match [intervalle à 95 %], premières sorties d'une action (hors suites) sauf mention")
    line("S1 : sorties, toutes lignes", many())
    line("     total brut, suites comprises", many(raw=True))
    for where in ("but", "but contre son camp", "ligne de but", "touche"):
        line(f"S1 : {where}", many(lambda s: s["ligne"] == where))
        for how in ("conduite", "contrôle", "rotation"):
            line(f"       {where}, {how}", many(lambda s: s["ligne"] == where and s["facon"] == how))
    line("     sorties hors du but", many(lambda s: s["ligne"] in ("ligne de but", "touche")))
    plus = many(lambda s: s["ligne"].startswith("but") and not (s["ligne"] == "but" and s["marque"]))
    line("buts en plus (entre les poteaux, pas de but avant l'arrêt)", plus)
    line("     dont pendant un contrôle", many(lambda s: s["ligne"] == "but" and s["facon"] == "contrôle" and not s["marque"]))
    line("buts réels qui disparaîtraient (sortie avant)", lambda r: r["buts_perdus"])
    line("hausse nette attendue des buts, jeu qui ne réagit pas", lambda r: plus(r) - r["buts_perdus"])
    for how in ("conduite", "contrôle"):
        line(f"entrée dans le but, gardien touché dans la seconde, {how}", many(lambda s: s["ligne"] == "but" and s["gardien"] and s["facon"] == how))
    line("S2 : part « posé » (déplacement réel)", many(lambda s: s["pose"]), many(), 100.0, " %", 20.0)
    line("     suites comprises", many(lambda s: s["pose"], True), many(raw=True), 100.0, " %")
    line("     ancienne définition, à côté", many(lambda s: s["pose_ancien"]), many(), 100.0, " %")
    line("S3 : part « visé dehors », conduites seules", many(lambda s: s["vise_dehors"]), many(lambda s: s["facon"] == "conduite"), 100.0, " %")
    line("     visé dehors, hors du but, par match", many(lambda s: s["vise_dehors"] and s["ligne"] in ("ligne de but", "touche")))
    line("dehors 0,5 s ou plus (du premier au dernier pas)", many(lambda s: s["duree"] >= 0.5))
    line("sorties d'un gardien", many(lambda s: s["poste"] == "GK"))
    line("buts", lambda r: r["buts"])
    for kind in sorted({k for r in rows for k in r["remises"]}):
        line(f"remise en jeu : {kind}", lambda r: r["remises"].get(kind, 0))


if __name__ == "__main__":
    args = sys.argv[1:]
    workers = int(args[args.index("--processus") + 1]) if "--processus" in args else 1
    if args[0] == "--lire":
        read(json.load(open(args[1], encoding="utf-8")))
    elif args[0] == "--neutre":
        start, count = int(args[1]), int(args[2])
        known = {r["graine"]: r["empreinte"] for r in json.load(open(args[args.index("--contre") + 1], encoding="utf-8"))}
        with ProcessPoolExecutor(workers) as pool:
            got = list(pool.map(bare, range(start, start + count)))
        print(f"graines {start} à {start + count - 1}, empreintes égales avec et sans sonde : {sum(known[start + k] == g for k, g in enumerate(got))} sur {count}")
    else:
        start, count, out = int(args[0]), int(args[1]), args[2]
        with ProcessPoolExecutor(workers) as pool:
            rows = list(pool.map(play, range(start, start + count)))
        json.dump(rows, open(out, "w", encoding="utf-8"), ensure_ascii=False)
        read(rows)
