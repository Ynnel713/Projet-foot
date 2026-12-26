"""Sonde M1 du L200, jeu INCHANGÉ : que déciderait le gardien s'il se trompait sur le temps d'arrivée de l'attaquant ?

Temps vu = temps réel x exp(k x z). z : une valeur par ballon libre, ici les 200 quantiles de la loi normale (espérance par
ballon sans bruit de tirage). k suit `decision.perception_error` : k(55) = 0,13 (0,22 donné à côté, jamais pour choisir).

Pour chaque ballon libre (du premier instant où le moteur demande `gardien.race` jusqu'au prochain contact) :
- vrai départ : premier instant où la course vraie dit « sors » ;
- départ de l'ombre : premier instant où elle le dirait avec le temps vu. Après le vrai départ, l'ombre qui n'est pas partie
  reste à sa place (arrêtée là où il était) et continue de juger, contre les vrais adversaires et le vrai ballon.
Classes, par ballon et par z :
- battu    : l'ombre part, le vrai jamais, l'attaquant est vraiment devant à cet instant (écart en s) ;
- hardi    : l'ombre part, le vrai jamais, il est vraiment premier, mais sans sa marge ;
- renonce  : le vrai part, l'ombre n'est pas partie au dernier instant avant le contact ; « perdu » si, de sa place, à cet
             instant, un attaquant toucherait le ballon avant elle et avant tout partenaire, alors que le vrai y est premier
             (compte strict) ;
- décalé   : les deux partent, à plus de 0,1 s d'écart ; pareil : même instant.
Exclus et comptés : ballon sur lequel il sort par caprice (Eccentricity), ballon qui commence alors qu'il est déjà dehors,
instants en « intervention » (passe lue ou pour lui : il y va quoi que dise la course).
Origine du ballon, donnée à côté : « relâché » (le gardien est le dernier à l'avoir touché) ou « passe adverse » ou « autre ».

  python l200_sonde.py DEBUT N SORTIE.json [--processus 18]     python l200_sonde.py --lire SORTIE.json
  python l200_sonde.py --neutre N        (empreintes avec et sans sonde)
"""
import hashlib
import json
import math
import os
import random
import sys
from statistics import NormalDist

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src")]
import scripts.processus  # noqa: E402,F401
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from dataclasses import replace  # noqa: E402

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from v2engine import anticipation, decision, gardien, match  # noqa: E402
from v2engine.geometry import Vec2  # noqa: E402

AUDIT_SEED, DRAWS, GAP_S, SHIFT_S, SEARCH_S = 20260923, 200, 0.15, 0.1, 30.0
Z = [NormalDist().inv_cdf((i + 0.5) / DRAWS) for i in range(DRAWS)]
NOTES, K55 = (40, 55, 70, 85), (0.13, 0.22)


def error(note: float) -> float:
    """`decision.perception_error` sans gêne, pour une note donnée (test : égal au moteur)."""
    points = decision._ERROR_POINTS
    note = min(max(note, points[0][0]), points[-1][0])
    (n0, e0), (n1, e1) = next(p for p in zip(points, points[1:]) if note <= p[1][0])
    return e0 + (note - n0) / (n1 - n0) * (e1 - e0)


def profiles(keeper) -> dict:
    ks = {f"{note}@{k}": k * error(note) / error(55) for k in K55 for note in NOTES}
    ks |= {f"sienne@{k}": k * decision.perception_error(keeper, 0.0) / error(55) for k in K55}
    return ks | {"nulle": 0.0}


class Probe:
    def __init__(self, race):
        self.race, self.open, self.done, self.asked, self.whims = race, {}, [], {}, set()
        self.count = {"caprice": 0, "déjà dehors": 0, "instants en intervention": 0, "vrais départs lus en intervention": 0}

    def __call__(self, player, ball, players, engaged=False, rival_lead_s=0.0, now_s=math.inf):
        result = self.race(player, ball, players, engaged, rival_lead_s, now_s)
        self.asked[player.name] = (ball, players, engaged, now_s, result)
        return result

    def whim(self, real):
        """Relais de `gardien.whim`, sans appel ajouté : ballon sur lequel il est sorti par caprice."""
        def relay(player, course, ball):
            out = real(player, course, ball)
            if out:
                self.whims.add(player.name)
            return out
        return relay

    def state(self, real):
        """Relais de `gardien.state` : la course ne décide que si l'état n'est pas « intervention » (passe lue ou pour lui)."""
        def relay(player, *args):
            out, asked = real(player, *args), self.asked.pop(player.name, None)
            if asked is not None:
                self.watch(player, *asked, out)
            self.whims.discard(player.name)
            return out
        return relay

    def same_ball(self, e, ball, now_s) -> bool:
        """Le même ballon libre, touché par personne depuis le pas précédent : même passeur, même dernier contact, et la place
        que son vol prévoyait."""
        return now_s - e["last"] <= GAP_S and e["key"] == (ball.last_toucher, ball.released_by) \
            and (now_s - e["last"] < 1e-6 or ball.position.distance_to(e["next"]) < 0.3)

    def watch(self, player, ball, players, engaged, now_s, result, state=gardien.SORTIE) -> None:
        e = self.open.get(player.name)
        if e is None or not self.same_ball(e, ball, now_s):
            self.close(player.name)
            e = self.open[player.name] = {"k": profiles(player), "go": {}, "real": None, "ghost": None, "first": now_s,
                                          "engaged": engaged, "origine": "relâché" if ball.last_toucher == player.name else "passe adverse"
                                          if ball.released_by is not None and ball.last_pass_team != player.team else "autre", "key": (ball.last_toucher, ball.released_by)}
            e["go"] = {name: [None] * DRAWS for name in e["k"]}
        points = anticipation.ball_track(ball).points
        e["last"], e["next"] = now_s, (points[1] if len(points) > 1 else points[0])[1]
        if player.name in self.whims:
            e["caprice"] = True
        if state == gardien.INTERVENTION:  # il va au ballon quoi que dise la course : ni vrai départ, ni ombre
            self.count["instants en intervention"] += 1
            self.count["vrais départs lus en intervention"] += result.rush and not engaged and e["real"] is None
            return
        if e["engaged"]:  # déjà sorti sur le ballon d'avant (dévié) : ce n'est pas un départ
            return
        if e["real"] is None and result.rush and not engaged:
            e["real"] = now_s
        judge = player
        if e["real"] is not None and now_s > e["real"]:
            judge = e["ghost"]
        elif e["real"] is not None:
            e["ghost"] = replace(player, velocity=Vec2(0.0, 0.0))
        seen = [judge if p.name == player.name else p for p in players]
        true = self.race(judge, ball, seen, False, SEARCH_S, now_s)
        note = gardien.rushing_out(judge)
        margin = gardien.rush_margin_s(note)
        possible = math.isfinite(true.keeper_s) and not true.mate_first \
            and true.point.distance_to(gardien.own_goal(player.team)) <= gardien.rush_max_from_goal_m(note)
        lead = true.keeper_s - true.rival_s if math.isfinite(true.keeper_s) else math.inf  # > 0 : l'attaquant est devant
        e["perdu"] = False  # le vrai a le ballon, et de sa place l'ombre verrait un attaquant y être le premier de tous
        if e["real"] is not None and lead > 0.0 and result.keeper_s < result.rival_s:
            track, first = anticipation.ball_track(ball), math.inf
            for rival in players:  # `race` ne cherche pas les adversaires quand l'ombre n'atteint plus le ballon
                if rival.team != player.team and rival.poste != "GK":
                    hit = anticipation.first_touch(rival, ball, track, first, now_s)
                    first = first if hit is None else hit[0]
            e["perdu"] = math.isfinite(first) and all(anticipation.first_touch(m, ball, track, first, now_s) is None
                                                      for m in players if m.team == player.team and m.poste != "GK")
        if not possible:
            return
        # il part si keeper_s + marge <= rival_s x exp(k z), donc si z >= seuil : z croissants, un seul seuil par k
        for name, k in e["k"].items():
            if k == 0.0:
                bar = -math.inf if true.keeper_s + margin <= true.rival_s else math.inf
            elif math.isinf(true.rival_s):
                bar = -math.inf
            elif true.rival_s <= 0.0:
                bar = math.inf
            else:
                bar = math.log((true.keeper_s + margin) / true.rival_s) / k if true.keeper_s + margin > 0.0 else -math.inf
            went = e["go"][name]
            for i in range(DRAWS - 1, -1, -1):
                if Z[i] < bar:
                    break
                if went[i] is None:
                    went[i] = (now_s, lead)

    def close(self, name) -> None:
        e = self.open.pop(name, None)
        if e is None:
            return
        if e["engaged"] or e.get("caprice"):
            self.count["déjà dehors" if e["engaged"] else "caprice"] += 1
            return
        out = {}
        for profile, went in e["go"].items():
            c = {"battu": 0, "battu 0,3": 0, "hardi": 0, "renonce": 0, "perdu": 0, "decale": 0, "pareil": 0}
            for hit in went:
                if e["real"] is None:
                    if hit is not None:
                        c["battu" if hit[1] > 0.0 else "hardi"] += 1
                        c["battu 0,3"] += 0.0 < hit[1] <= 0.3
                elif hit is None:
                    c["renonce"] += 1
                    c["perdu"] += e["perdu"]
                else:
                    c["pareil" if abs(hit[0] - e["real"]) <= SHIFT_S + 1e-6 else "decale"] += 1
            out[profile] = {k: v / DRAWS for k, v in c.items() if v}
        if e["real"] is not None or any(out.values()):
            self.done.append({"gardien": name, "debut": round(e["first"], 1), "vrai": e["real"], "origine": e["origine"], "ombre": out})


def play(i: int, bare: bool = False) -> dict:
    clubs, real = load_clubs(CLUBS_PATH, "Ligue 1"), gardien.race
    probe = Probe(real)
    whim, state = gardien.whim, gardien.state
    if not bare:
        gardien.race, gardien.whim, gardien.state = probe, probe.whim(whim), probe.state(state)
    try:
        random.seed(AUDIT_SEED + i)
        trace = match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=90.0)
    finally:
        gardien.race, gardien.whim, gardien.state = real, whim, state
    for name in list(probe.open):
        probe.close(name)
    return {"graine": i, "empreinte": hashlib.sha256(repr(trace).encode()).hexdigest()[:16], "ballons": probe.done, "exclus": probe.count}


def bare(i: int) -> str:
    return play(i, True)["empreinte"]


def read(rows: list[dict]) -> None:
    n, rng = len(rows), random.Random(1)
    names = list(rows[0]["profils"])
    kinds = ("battu", "battu 0,3", "hardi", "renonce", "perdu", "decale", "pareil")
    table = {p: [[sum(b["ombre"][p].get(k, 0.0) for b in r["ballons"]) for k in kinds] for r in rows] for p in names}
    real = [sum(b["vrai"] is not None for b in r["ballons"]) for r in rows]
    print(f"{n} matchs ; vrais départs par match : {sum(real) / n:.2f}")
    print("exclus, par match : " + " ; ".join(f"{k} {sum(r['exclus'][k] for r in rows) / n:.2f}" for k in rows[0]["exclus"]))
    print(f"{'par match':<14}" + "".join(f"{k:>11}" for k in kinds))
    for p in names:
        print(f"{p:<14}" + "".join(f"{sum(r[j] for r in table[p]) / n:>11.3f}" for j in range(len(kinds))))
    for origin in ("passe adverse", "relâché", "autre"):
        balls = [b for r in rows for b in r["ballons"] if b["origine"] == origin]
        got = {k: sum(b["ombre"]["55@0.13"].get(k, 0.0) for b in balls) / n for k in kinds}
        print(f"  à 55, {origin:<14} vrais départs {sum(b['vrai'] is not None for b in balls) / n:.2f} ; "
              + " ; ".join(f"{k} {got[k]:.3f}" for k in kinds[:5]))
    samples = [[rng.randrange(n) for _ in range(n)] for _ in range(4000)]

    def ratio(label, num, den, bar, above):
        def value(idx):
            d = sum(den(i) for i in idx)
            return 100.0 * sum(num(i) for i in idx) / d if d else math.nan
        point, boots = value(range(n)), sorted(v for v in map(value, samples) if not math.isnan(v))
        low, high = (boots[int(0.025 * len(boots))], boots[int(0.975 * len(boots)) - 1]) if boots else (math.nan, math.nan)
        ok, no = (low >= bar, high < bar) if above else (high <= bar, low > bar)
        verdict = "TENU" if ok else "MANQUÉ" if no else "incertain"
        print(f"  {label:<62}{point:6.1f} % [{low:.1f} ; {high:.1f}] seuil {'>=' if above else '<='} {bar} : {verdict}")
    for k in K55:
        t, weak, strong = table[f"55@{k}"], table[f"40@{k}"], table[f"85@{k}"]
        print(f"k(55) = {k}" + ("" if k == K55[0] else "  (donné à côté, jamais pour choisir)"))
        ratio("C1 sorties changées / vrais départs", lambda i: t[i][0] + t[i][2] + t[i][3], lambda i: real[i], 5.0, True)
        ratio("C2 battus de 0,3 s ou moins / battus", lambda i: t[i][1], lambda i: t[i][0], 50.0, True)
        ratio("C3 renoncements / (battus + renoncements)", lambda i: t[i][3], lambda i: t[i][0] + t[i][3], 20.0, True)
        ratio("C3 strict, ballon perdu / (battus + perdus)", lambda i: t[i][4], lambda i: t[i][0] + t[i][4], 20.0, True)
        ratio("C4 erreurs à 85 / erreurs à 40", lambda i: strong[i][0] + strong[i][3], lambda i: weak[i][0] + weak[i][3], 60.0, False)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    workers = int(sys.argv[sys.argv.index("--processus") + 1]) if "--processus" in sys.argv else 18
    if "--lire" in sys.argv:
        read(json.load(open(args[0], encoding="utf-8")))
    elif "--neutre" in sys.argv:
        seeds = list(range(9200, 9200 + int(args[0])))
        with ProcessPoolExecutor(workers) as pool:
            with_probe, without = pool.map(play, seeds), pool.map(bare, seeds)
            pairs = [(a["empreinte"], b) for a, b in zip(with_probe, without)]
        print("empreintes égales avec et sans sonde :", sum(a == b for a, b in pairs), "sur", len(pairs))
    else:
        start, count, path = int(args[0]), int(args[1]), args[2]
        with ProcessPoolExecutor(min(workers, count)) as pool:
            rows = list(pool.map(play, range(start, start + count)))
        for r in rows:
            r["profils"] = [f"{x}@{k}" for k in K55 for x in (*NOTES, "sienne")] + ["nulle"]
        json.dump(rows, open(path, "w", encoding="utf-8"), ensure_ascii=False)
        read(rows)
