"""Règle du plongeon jouée EN OMBRE (L100a1, règle de Fred du 27/12/2026) et base du ticket, en une seule passe, jeu INCHANGÉ,
aucun tirage consommé. Trois relevés sur le même match : `l100a1_base` (Q1 à Q4, témoins), `l201_avant_apres` (K3 C, entrées
balle au pied) et l'ombre, ci-dessous. Le même fichier servira d'« avant » et d'« après » (geste réel lu au journal).

Ombre, par possession d'un porteur de champ (ballon en main et coup franc exclus) :
- déclenchement : premier instant où le ballon tenu, sur le segment du pas (`SUBSTEPS` points), est à portée du gardien adverse
  (`shooting.keeper_reach_m`, élan nul, `keeper_profile` hors face-à-face), le porteur ne s'éloignant pas du but, le gardien
  pouvant toucher le ballon (`portee.can_touch_from_s`), et personne n'ayant touché le ballon avant (`_touch_intercepted`).
  Temps écoulé depuis la touche en cours, ou depuis qu'il peut rejouer s'il est plus tardif ; sans touche : 0 ;
- traversée : le porteur ou le ballon tenu, d'abord devant le gardien, passe plus près de la ligne que lui (0,5 m), à moins de
  3 m de lui, dans le cadre ou plus près du centre du but que lui, sans geste de sa part avant (tacle, plongeon) ; le ballon
  entré entre les poteaux à moins de 3 m de lui compte aussi ;
- T : traversées où il aurait plongé avant ou au même pas. E : premiers plongeons d'une possession sans traversée, ni entrée
  dans le but, ni tir du porteur ensuite.
Le jeu ne réagit pas : après un plongeon, la suite réelle changerait ; seul le premier de chaque possession est compté.

  python l100a1_ombre.py DEBUT N SORTIE.jsonl [--processus 4]   (une ligne par match, reprise des matchs manquants)
  python l100a1_ombre.py --lire SORTIE.jsonl [SORTIE2.jsonl ...]
  python l100a1_ombre.py --neutre SORTIE.jsonl N [--processus 4]   (empreintes sans sonde, N premiers matchs du relevé)
  python l100a1_ombre.py --cas SORTIE.jsonl N   (possessions à relire)
"""
import hashlib
import json
import math
import os
import random
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src"), HERE]
import scripts.processus  # noqa: E402,F401
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402

import l100a1_base as base  # noqa: E402
import l201_avant_apres as l201  # noqa: E402
from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from v2engine import gardien, match, portee, shooting  # noqa: E402
from v2engine.attributes import duel_probability  # noqa: E402
from v2engine.condition import effective_rating  # noqa: E402

SUBSTEPS, BEHIND_M, CLOSE_M, POST_M = 5, 0.5, 3.0, match.GOAL_WIDTH_M / 2.0
DIVE_EVENT = "plongeon"  # événement du futur geste (joueur : le gardien ; autre : le porteur) ; absent du moteur actuel


# révision et empreinte du code moteur réellement joué
MOTEUR = [subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip(), hashlib.sha256(
    b"".join(open(os.path.join("v2engine", f), "rb").read() for f in sorted(os.listdir("v2engine")) if f.endswith(".py"))).hexdigest()[:16]]


def depth(goal, point) -> float:
    return abs(point.x - goal.x)


def trigger(ball, holder, keeper, start, dt, now_s) -> dict | None:
    """Le premier instant du pas où il plongerait ; `None` sinon."""
    free_s = portee.can_touch_from_s(keeper, ball)
    goal = gardien.own_goal(keeper.team)
    to_goal = goal - holder.position
    if free_s > now_s or holder.velocity.x * to_goal.x + holder.velocity.y * to_goal.y < 0.0:
        return None
    reaction, standing, dive = shooting.keeper_profile(keeper, False)
    touch = ball.touch if ball.touch is not None and ball.touch.carrier == holder.name else None
    since = None if touch is None else max(touch.start_s, free_s)
    for k in range(SUBSTEPS + 1):
        at_s, at = now_s - dt * (1.0 - k / SUBSTEPS), start + (ball.position - start) * (k / SUBSTEPS)
        elapsed = 0.0 if since is None else max(0.0, at_s - since)
        gap = keeper.position.distance_to(at)
        if gap <= shooting.keeper_reach_m(elapsed, 0.0, reaction, standing, dive):
            return {"s": round(now_s, 1), "ecoule": round(elapsed, 2), "ecart": round(gap, 2), "but_m": round(at.distance_to(goal), 1),
                    "ballon_pied": round(at.distance_to(holder.position), 2), "touche": touch is not None,
                    "mains": portee.uses_hands(keeper, at), "vitesse_g": round(keeper.velocity.length(), 2),
                    "gagne": round(duel_probability(effective_rating(keeper, "One on Ones"), effective_rating(holder, "Dribbling")), 3)}
    return None


class Crossed(base.Probe):
    """Relevé de base ; à l'instant de la traversée au sens de Q1 : gardien au sol ? plongeon déjà fait sur ce porteur ?"""

    def tick(self, now_s, players, ball, scoring_team) -> None:
        super().tick(now_s, players, ball, scoring_team)
        e = self.open
        if e is not None and e["crossed"] is not None and "crossed_s" not in e:
            events = ball.log.events if ball.log is not None else []
            e["crossed_s"] = round(now_s, 1)
            e["down"] = ball.down_until_s.get(e["ep"].keeper, 0.0) > now_s
            e["dived"] = any(x.kind == DIVE_EVENT and x.other == e["ep"].holder for x in events[e["ep"].first_event:])

    def end(self, events) -> list[dict]:
        rows = super().end(events)  # une ligne par possession de `done`, dans le même ordre
        for row, e in zip(rows, self.done, strict=True):
            row |= {"traverse_s": e.get("crossed_s"), "au_sol": e.get("down", False), "plonge": e.get("dived", False)}
        return rows


class Carried(l201.Probe):
    """Relevé du L201 ; le geste du gardien compte aussi le plongeon, lu au journal."""
    seen_events = 0

    def tick(self, now_s, players, ball, scoring_team) -> None:
        super().tick(now_s, players, ball, scoring_team)
        events = ball.log.events if ball.log is not None else []
        if ball.holder is not None and ball.holder == self.holder:
            self.gesture |= any(e.kind == DIVE_EVENT and e.other == ball.holder for e in events[self.seen_events:])
        self.seen_events = len(events)


class Shadow:
    def __init__(self) -> None:
        self.now, self.done, self.tackles, self.taken = None, [], {}, 0
        self.touch, self.touches, self.early = None, 0, 0

    def relay(self, real):
        def intercepted(ball, holder, players, start, dt, now_s):
            taker = real(ball, holder, players, start, dt, now_s)
            self.step(ball, holder, players, start, dt, now_s, taker)
            return taker
        return intercepted

    def tackle(self, real):
        def resolve(tackler, holder, **kwargs):
            result = real(tackler, holder, **kwargs)
            if tackler.poste == "GK":
                key = "gagné" if result.won else "faute" if result.foul else "raté"
                self.tackles[key] = self.tackles.get(key, 0) + 1
            return result
        return resolve

    def step(self, ball, holder, players, start, dt, now_s, taker) -> None:
        events = ball.log.events if ball.log is not None else []
        if self.now is not None and self.now["porteur"] != holder.name:
            self.close(events)
        if ball.touch is not None and ball.touch is not self.touch:
            self.touches += 1
            self.early += (self.touch is not None and self.touch.carrier == ball.touch.carrier
                           and ball.touch.start_s < self.touch.start_s + self.touch.period_s - 1e-6)
            self.touch = ball.touch
        if holder.poste == "GK" or holder.in_hands or (ball.set_piece is not None and ball.set_piece.taker == holder.name):
            return
        keeper = next((p for p in players if p.team != holder.team and p.poste == "GK"), None)
        if keeper is None:
            return
        p = self.now
        if p is None:
            p = self.now = {"porteur": holder.name, "gardien": keeper.name, "debut": round(now_s, 1), "premier": len(events), "devant": False,
                            "dribble": effective_rating(holder, "Dribbling"), "plongeon": None, "traversee": None, "geste": False}
        p["fin"] = round(now_s, 1)
        if taker is not None:
            self.taken += taker.poste == "GK"
            return
        if p["plongeon"] is None:
            p["plongeon"] = trigger(ball, holder, keeper, start, dt, now_s)
            if p["plongeon"] is not None:
                p["plongeon"] |= {"face": gardien.face_to_face(keeper, holder, players), "rang": len(events),
                                  "defenseur": any(o.team == keeper.team and o.poste != "GK"
                                                   and o.position.distance_to(holder.position) <= match.TACKLE_RADIUS_M for o in players)}
        goal, his = gardien.own_goal(keeper.team), depth(gardien.own_goal(keeper.team), keeper.position)
        spots = {"porteur": holder.position, "ballon": ball.position}
        beyond = {k: depth(goal, s) < his - BEHIND_M for k, s in spots.items()}
        entered = depth(goal, ball.position) < 1e-6 and abs(ball.position.y - goal.y) < POST_M
        if p["traversee"] is None and p["devant"]:
            for who, spot in spots.items():
                gap = spot.distance_to(keeper.position)
                inside = abs(spot.y - goal.y) <= POST_M or spot.distance_to(goal) < keeper.position.distance_to(goal) - BEHIND_M
                if gap < CLOSE_M and ((beyond[who] and inside) or (who == "ballon" and entered)):
                    p["traversee"] = {"s": round(now_s, 1), "par": who, "ecart": round(gap, 2), "entre": entered, "geste": p["geste"],
                                      "au_sol": ball.down_until_s.get(keeper.name, 0.0) > now_s}
                    break
        p["devant"] |= not any(beyond.values())

    def tick(self, now_s, players, ball, scoring_team) -> None:
        events = ball.log.events if ball.log is not None else []
        p = self.now
        if p is None:
            return
        if ball.holder == p["porteur"]:
            p["geste"] |= p["gardien"] in ball.engaged or any(
                e.kind == DIVE_EVENT and e.other == p["porteur"] for e in events[p["premier"]:])
        else:
            p["but"] = scoring_team is not None
            self.close(events)

    def close(self, events) -> None:
        p, self.now = self.now, None
        if p["plongeon"] is None and p["traversee"] is None:
            return
        if p["traversee"] is not None:  # plongeon réel au même pas que la traversée : c'est un geste (moteur d'après)
            p["traversee"]["geste"] |= any(e.kind == DIVE_EVENT and e.other == p["porteur"] and e.minute * 60.0 <= p["traversee"]["s"] + 0.05
                                           for e in events[p["premier"]:])
        after = events[p["plongeon"]["rang"] if p["plongeon"] else p["premier"]:]
        p["tir"] = any(e.kind == match.TIR_EVENT and e.player == p["porteur"] for e in after)
        p["entree"] = any(e.kind == match.BUT and e.detail == "balle au pied" and e.player == p["porteur"] for e in after)
        p["suite"] = [e.kind for e in after[:3]]
        self.done.append(p)


def play(i: int, bare: bool = False) -> dict:
    clubs, state, resolve = load_clubs(CLUBS_PATH, "Ligue 1"), gardien.state, match.resolve_tackle
    one, two, shadow = Crossed(), Carried(), Shadow()

    def observer(*args) -> None:
        for probe in (one, two, shadow):
            probe.tick(*args)
    if not bare:
        two.install()
        match._touch_intercepted = shadow.relay(match._touch_intercepted)
        match.resolve_tackle = shadow.tackle(resolve)
        gardien.state = one.state(state)
    try:
        random.seed(base.SEED + i)
        trace = match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=90.0,
                                     **({} if bare else {"observer": observer}))
    finally:
        two.remove()
        gardien.state, match.resolve_tackle = state, resolve
    print_ = hashlib.sha256(repr(trace).encode()).hexdigest()[:16]
    if bare:
        return {"graine": i, "empreinte": print_}
    if shadow.now is not None:
        shadow.close(trace.events)
    goals = (gardien.own_goal("home"), gardien.own_goal("away"))
    near = sum(min(math.dist((s.x, s.y), (g.x, g.y)) for g in goals) <= 16.0 for s in trace.shots)
    return {"graine": i, "moteur": MOTEUR, "empreinte": print_, "possessions": one.end(trace.events), "etats": one.runs, "tirs": len(trace.shots), "tirs_pres": near,
            "buts": trace.home_goals + trace.away_goals, "sorties": two.rows,
            "buts_pied": sum(e.kind == "but" and e.detail == "balle au pied" for e in trace.events),
            "ombre": shadow.done, "tacles_gardien": shadow.tackles, "prises_gardien": shadow.taken,
            "touches": shadow.touches, "touches_tot": shadow.early,
            "plongeons": [[round(e.minute * 60.0, 1), e.detail, e.player, e.other] for e in trace.events if e.kind == DIVE_EVENT]}


def bare(i: int) -> dict:
    return play(i, True)


def load(paths) -> list[dict]:
    rows = [json.loads(line) for path in paths for line in open(path, encoding="utf-8") if line.strip()]
    assert len({r["graine"] for r in rows}) == len(rows), "graine en double"
    return sorted(rows, key=lambda r: r["graine"])


def interval(rows, num, den=None, scale=1.0) -> tuple[float, float, float]:
    rng, n = random.Random(1), len(rows)
    a, b = [num(r) for r in rows], [1 if den is None else den(r) for r in rows]
    def value(idx):
        d = sum(b[i] for i in idx)
        return scale * sum(a[i] for i in idx) / d if d else math.nan
    boots = sorted(v for v in (value([rng.randrange(n) for _ in range(n)]) for _ in range(2000)) if not math.isnan(v))
    if not boots:
        return math.nan, math.nan, math.nan
    return value(range(n)), boots[int(0.025 * len(boots))], boots[int(0.975 * len(boots)) - 1]


def verdict(low, high) -> str:
    return "tout au-dessus de 50 %" if low > 50.0 else "tout en dessous de 50 %" if high < 50.0 else "entre les deux"


def read(rows) -> None:
    whole = rows[-1]["graine"] - rows[0]["graine"] + 1 == len(rows)
    print(f"graines {rows[0]['graine']} à {rows[-1]['graine']}, {len(rows)} matchs, {'toutes là' if whole else 'GRAINES MANQUANTES'}"
          f" ; moteur {sorted({tuple(r['moteur']) for r in rows})}")

    def line(label, num, den=None, scale=1.0, unit=""):
        v, low, high = interval(rows, num, den, scale)
        print(f"  {label:<78} {v:7.2f}{unit} [{low:.2f} ; {high:.2f}]")
        return low, high

    def count(test, key="ombre"):
        return lambda r: sum(bool(test(p)) for p in r[key])
    dive = lambda p: p["plongeon"] is not None  # noqa: E731
    cross = lambda p: p["traversee"] is not None and not p["traversee"]["geste"]  # noqa: E731
    before = lambda p: cross(p) and dive(p) and p["plongeon"]["s"] <= p["traversee"]["s"]  # noqa: E731
    empty = lambda p: dive(p) and p["traversee"] is None and not p["tir"] and not p["entree"]  # noqa: E731
    print("CRITÈRES DE L'OMBRE")
    line("traversées sans geste, par match", count(cross))
    print("  T :", verdict(*line("T, traversées où il aurait plongé avant (%)", count(before), count(cross), 100.0)))
    line("premiers plongeons, par match", count(dive))
    print("  E :", verdict(*line("E, premiers plongeons sans traversée, entrée ni tir ensuite (%)", count(empty), count(dive), 100.0)))
    print("CRITÈRE D'APRÈS LE CODE (définition de Q1 ; décide : sans plongeon, geste ni gardien déjà au sol)")
    q1 = lambda p: p["traverse_m"] is not None and p["traverse_m"] < 3.0 and not p["gestes"] and not p["traverse_sur_ligne"]  # noqa: E731
    line("Q1 sans plongeon, geste ni gardien au sol, par match", count(lambda p: q1(p) and not p["plonge"] and not p["au_sol"], "possessions"))
    line("Q1, gardien au sol compris, par match", count(lambda p: q1(p) and not p["plonge"], "possessions"))
    line("traversées de l'ombre sans geste, gardien au sol exclu, par match", count(lambda p: cross(p) and not p["traversee"]["au_sol"]))
    print("MESURES ANNEXES")
    carry = lambda s: s["ligne"] == "but" and s["facon"] == "conduite"  # noqa: E731
    line("entrées en conduite dans le but, par match", count(carry, "sorties"))
    line("K3 C, entrées en conduite, gardien passif à portée (%)", count(lambda s: carry(s) and s["gardien_passif"], "sorties"), count(carry, "sorties"), 100.0)
    line("buts entrés balle au pied, par match", lambda r: r["buts_pied"])
    for label, test in (("en face-à-face", lambda d: d["face"]), ("hors de sa surface", lambda d: not d["mains"]),
                        ("un défenseur à 1,5 m ou moins du porteur", lambda d: d["defenseur"]), ("ballon à plus de 1 m du porteur", lambda d: d["ballon_pied"] > 1.0),
                        ("portée debout seule (0,3 s ou moins)", lambda d: d["ecoule"] <= 0.3), ("sans touche en cours", lambda d: not d["touche"])):
        line(f"premier plongeon : {label} (%)", count(lambda p: dive(p) and test(p["plongeon"])), count(dive), 100.0)
    for key in ("but_m", "ecoule", "vitesse_g", "ecart"):
        line(f"premier plongeon : {key}, moyenne", lambda r: sum(p["plongeon"][key] for p in r["ombre"] if dive(p)), count(dive))
    line("ballons attendus gagnés, premiers plongeons, par match", lambda r: sum(p["plongeon"]["gagne"] for p in r["ombre"] if dive(p)))
    line("premiers plongeons suivis d'un tir du porteur, par match", count(lambda p: dive(p) and p["tir"]))
    line("premiers plongeons suivis d'une entrée dans le but, par match", count(lambda p: dive(p) and p["entree"]))
    notes = sorted(p["dribble"] for r in rows for p in r["ombre"] if cross(p))
    if notes:
        cuts = (-math.inf, notes[len(notes) // 3], notes[2 * len(notes) // 3], math.inf)
        for low, high in zip(cuts, cuts[1:]):
            tier = lambda p: low <= p["dribble"] < high  # noqa: E731
            line(f"Dribbling [{low:.0f} ; {high:.0f}[ : T (%)", count(lambda p: before(p) and tier(p)), count(lambda p: cross(p) and tier(p)), 100.0)
            line(f"Dribbling [{low:.0f} ; {high:.0f}[ : chance moyenne du gardien (%)",
                 lambda r: sum(p["plongeon"]["gagne"] for p in r["ombre"] if dive(p) and tier(p)), count(lambda p: dive(p) and tier(p)), 100.0)
    line("tacles du gardien, par match", lambda r: sum(r["tacles_gardien"].values()))
    line("ballons pris par le gardien entre deux touches, par match", lambda r: r["prises_gardien"])
    line("touches rejouées avant leur fin (%)", lambda r: r["touches_tot"], lambda r: r["touches"], 100.0)
    line("plongeons réels, par match", lambda r: len(r["plongeons"]))
    for issue in sorted({d[1] for r in rows for d in r["plongeons"]}):
        line(f"plongeons réels, {issue} (%)", lambda r: sum(d[1] == issue for d in r["plongeons"]), lambda r: len(r["plongeons"]), 100.0)
    print("BASE DU TICKET (sonde l100a1_base)")
    base.read(rows)


if __name__ == "__main__":
    args = sys.argv[1:]
    workers = int(args[args.index("--processus") + 1]) if "--processus" in args else os.cpu_count()
    if args[0] == "--lire":
        read(load(args[1:]))
    elif args[0] == "--cas":
        cases = [(r["graine"], p) for r in load([args[1]]) for p in r["ombre"]]
        for seed, p in cases[:int(args[2])]:
            print(seed, json.dumps(p, ensure_ascii=False))
    elif args[0] == "--neutre":
        rows = load([args[1]])[:int(args[2])]
        with ProcessPoolExecutor(workers) as pool:
            same = [r["empreinte"] == b["empreinte"] for r, b in zip(rows, pool.map(bare, [r["graine"] for r in rows]))]
        print(f"empreintes égales avec et sans sonde : {sum(same)} sur {len(same)}")
    else:
        start, number, out = int(args[0]), int(args[1]), args[2]
        have = {r["graine"] for r in load([out])} if os.path.exists(out) else set()
        with ProcessPoolExecutor(workers) as pool, open(out, "a", encoding="utf-8") as file:
            for job in as_completed([pool.submit(play, i) for i in range(start, start + number) if i not in have]):
                file.write(json.dumps(job.result(), ensure_ascii=False) + "\n")
                file.flush()
        rows = load([out])
        print(f"{len(rows)} matchs dans {out}")
