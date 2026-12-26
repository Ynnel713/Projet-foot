r"""`L199` (dette D-82) : qui la règle « ballon à portée de jambe » ferait-elle partir couper une passe, et que donne-t-elle en match ?
Un seul passage par match, sans tirage ajouté (empreintes comparées) :
- partage : adversaires que la loi du moteur refuse et que la portée de jambe admettrait (avant le tirage d'Anticipation), selon la
  distance du passeur à la coupe, l'écart à la ligne au départ et le temps de passage du ballon ;
- T (D-76) : passes au sol du jeu courant touchées d'abord par un adversaire de champ, sonde du `L193` ;
- récupérations dans les 5 s d'un pressing, par cause, sonde du `L187a`.
Se lance depuis le dossier du moteur à mesurer :
  ... l199_sonde.py jouer 100 --debut 2300 --sortie F.json [--empreintes E.json] ; partage F.json ; comparer AVANT.json APRES.json
(plusieurs séries : fichiers séparés par une virgule, sans espace)"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src")]
import scripts.processus  # noqa: E402,F401  (en premier : un seul fil de calcul)

import argparse  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import random  # noqa: E402
import statistics  # noqa: E402
import time  # noqa: E402
from collections import Counter  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

import scripts.measure_v2 as banc  # noqa: E402
from scripts.mesure_valeur_conduites import fingerprint  # noqa: E402
from v2engine import anticipation, freinage, match  # noqa: E402
from v2engine.portee import LEG_REACH_M  # noqa: E402

sys.path.append(HERE)
import l187a_pressings as pressings  # noqa: E402  (moteur déjà chargé : celui du dossier courant)
import l193_sonde as passes  # noqa: E402

T_LIMIT = 10.8  # passes touchées d'abord par un adversaire (%), DEC-292
NEAR_PASSER_M = 3.0  # `possession._NEAR_PASSER_M`


class Probe(pressings.Probe):
    def __init__(self):
        self.flight, self.loss, self.count, self.cuts, self.last, self.extra = {}, None, Counter(), [], None, []

    def readers(self, real):
        def pass_readers(start, velocity, aim, opponents):
            out = real(start, velocity, aim, opponents)
            self.flight = {}
            self.count["lecteurs"] += len(out)
            path = aim - start
            length, speed = path.length(), velocity.length()
            if length < 1e-9 or speed < 1e-9:
                return out
            u = path * (1.0 / length)
            for p in opponents:
                rel = p.position - start
                along = min(length, max(0.0, rel.x * u.x + rel.y * u.y))
                point = start + u * along
                gap = p.position.distance_to(point)
                if gap > anticipation.READING_LANE_M:
                    continue
                ball_s = freinage.travel_time_s(along, speed)
                body = ball_s is None or anticipation.time_to_reach_s(p, point) <= ball_s
                leg = ball_s is None or anticipation._in_reach_by(p, point, ball_s)
                self.count["admis, corps sur la ligne"] += body
                self.count["admis, à portée de jambe"] += leg
                self.count["admis par le moteur"] += anticipation.reading_point(start, velocity, aim, p) is not None
                self.count["admis par le corps, refusés par la jambe"] += body and not leg
                if leg and not body:
                    self.extra.append([round(along, 2), round(gap, 2), round(ball_s, 3), p.poste == "GK", round(length, 1)])
            return out
        return pass_readers


def play(i: int) -> dict:
    probe, walk, prints, real_match = Probe(), passes.Probe(), [], match.simulate_match
    wraps = (walk.execute, walk.contacts, walk.control, walk.play_restart)
    saved = [(match, n, getattr(match, n)) for n in (*passes.NAMES, "pass_readers", "_log", "simulate_match")]
    saved.append((banc, "Collector", banc.Collector))

    def simulate_match(*args, observer=None, **kwargs):
        def both(now_s, players, ball, scoring_team):
            observer(now_s, players, ball, scoring_team)
            walk.observe(now_s, players, ball, scoring_team)
        trace = real_match(*args, observer=both, **kwargs)
        walk.close("fin")
        prints.append(fingerprint(trace))
        return trace
    for name, wrap in zip(passes.NAMES, wraps):
        setattr(match, name, wrap(getattr(match, name)))
    match.pass_readers, match._log = probe.readers(match.pass_readers), probe.log(match._log)
    match.simulate_match, banc.Collector = simulate_match, probe.collector(banc.Collector)
    try:
        k = banc.run(1, start=i).count
    finally:
        for where, name, real in saved:
            setattr(where, name, real)
    rows = [row for row in walk.rows if not row["mains"]]  # comme `l193_analyse.moteur` : relances à la main exclues
    ends = Counter(row["issue"] for row in rows)
    cuts = [round(row["contact_m"], 2) for row in rows if row["issue"] == "adversaire" and row["contact_m"] is not None]
    return {"match": i, "empreinte": prints[0], "pressings": k["pressings"], "comptes": dict(probe.count),
            "récupérations": int(k["pressings suivis d'une récupération en 5 s"]), "admis en plus": probe.extra,
            "passes au sol": len(rows), "issues": dict(ends), "coupes": cuts}


def share(games: list, top, bottom) -> tuple[float, float, float]:
    """Part (%) et intervalle à 95 % par rééchantillonnage des matchs."""
    a, b, rng = [top(g) for g in games], [bottom(g) for g in games], random.Random(199)
    draws = []
    for _ in range(2000):
        pick = rng.choices(range(len(games)), k=len(games))
        draws.append(100.0 * sum(a[j] for j in pick) / sum(b[j] for j in pick))
    draws.sort()
    return 100.0 * sum(a) / sum(b), draws[50], draws[1949]


def touched(g: dict) -> int:
    return g["issues"].get("adversaire", 0)


def split(path: str) -> None:
    with open(path, encoding="utf-8") as f:
        games = json.load(f)
    n = len(games)
    print(f"{n} matchs ; par match : " + " ; ".join(f"{k} {sum(g['comptes'].get(k, 0) for g in games) / n:.0f}" for k in (
        "admis par le moteur", "admis, corps sur la ligne", "admis, à portée de jambe", "admis par le corps, refusés par la jambe", "lecteurs")))
    rows = [e for g in games for e in g["admis en plus"]]
    print(f"admis en plus : {len(rows) / n:.0f} par match ; gardiens {100 * sum(e[3] for e in rows) / len(rows):.0f} %")
    tests = {"déjà à 1 m de la ligne": lambda e: e[1] <= LEG_REACH_M, "coupe à moins de 3 m du passeur": lambda e: e[0] < NEAR_PASSER_M,
             "les deux (hypothèse)": lambda e: e[1] <= LEG_REACH_M and e[0] < NEAR_PASSER_M,
             "derrière ou à côté du passeur (avancée 0)": lambda e: e[0] == 0.0,
             "ballon passé en moins de 0,3 s": lambda e: e[2] < 0.3, "à plus de 1 m de la ligne": lambda e: e[1] > LEG_REACH_M,
             "à 1 m, coupe à 3 m ou plus du passeur": lambda e: e[1] <= LEG_REACH_M and e[0] >= NEAR_PASSER_M}
    for name, test in tests.items():
        p, low, high = share(games, lambda g, t=test: sum(map(t, g["admis en plus"])), lambda g: len(g["admis en plus"]))
        print(f"  {name:42s} {p:5.1f} % [{low:.1f} ; {high:.1f}], {sum(map(test, rows)) / n:.0f} par match")
    for name, k in (("distance du passeur à la coupe (m)", 0), ("écart à la ligne (m)", 1), ("temps de passage (s)", 2)):
        v = sorted(e[k] for e in rows)
        print(f"  {name:42s} " + " ".join(f"{q}e {v[int(q / 100 * len(v))]:.2f}" for q in (10, 25, 50, 75, 90)))


def compare(before: str, after: str) -> None:
    a, b = ([m for path in paths.split(",") for m in json.load(open(path, encoding="utf-8"))] for paths in (before, after))
    assert [m["match"] for m in a] == [m["match"] for m in b]
    n = len(a)

    def line(label, value):
        gaps = [value(v) - value(u) for u, v in zip(a, b)]
        mean, half = statistics.mean(gaps), 1.96 * statistics.stdev(gaps) / math.sqrt(n)
        print(f"  {label:46s} {statistics.mean(map(value, a)):8.1f} -> {statistics.mean(map(value, b)):8.1f}  ({mean:+.1f} ± {half:.1f})")
        return mean, half
    print(f"par match, {n} matchs appariés")
    for label in ("admis par le moteur", "lecteurs"):
        line(label, lambda m: m["comptes"].get(label, 0))
    line("pressings", lambda m: m["pressings"])
    line("récupérations en 5 s", lambda m: m["récupérations"])
    gain = {c: line("  par " + c, lambda m: m["comptes"].get("récupérations : " + c, 0)) for c in pressings.CAUSES}["lecteur"]
    for name, games in (("avant", a), ("après", b)):
        print(f"  part des pressings suivis d'une récupération, {name} : {sum(g['récupérations'] for g in games) / sum(g['pressings'] for g in games):.4f}")
    line("passes au sol du jeu courant", lambda m: m["passes au sol"])
    line("  touchées d'abord par un adversaire de champ", touched)
    for low, high in ((0.0, 0.5), (0.5, 1.0), (1.0, NEAR_PASSER_M), (NEAR_PASSER_M, 10.0), (10.0, math.inf)):
        line(f"    à {low:g}-{high:g} m du départ", lambda m, a=low, b=high: sum(a <= c < b for c in m["coupes"]))
    (x, low0, high0), (t, low, high) = (share(games, touched, lambda g: g["passes au sol"]) for games in (a, b))
    print(f"T, passes au sol touchées d'abord par un adversaire : {x:.2f} % [{low0:.2f} ; {high0:.2f}] -> {t:.2f} % [{low:.2f} ; {high:.2f}] ; limite {T_LIMIT}")
    if high <= T_LIMIT and gain[0] - gain[1] > 0.0:
        word = "POSITIF"
    elif low > T_LIMIT:
        word = "NÉGATIF"
    else:
        word = "AMBIGU"
    print(f"essai : récupérations par lecteur {gain[0]:+.1f} ± {gain[1]:.1f} par match : {word}")


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="action", required=True)
    p = sub.add_parser("jouer")
    p.add_argument("matchs", type=int)
    p.add_argument("--debut", type=int, default=2300)
    p.add_argument("--processus", type=int, default=18)
    p.add_argument("--sortie", required=True)
    p.add_argument("--empreintes")
    sub.add_parser("partage").add_argument("serie")
    p = sub.add_parser("comparer")
    p.add_argument("avant")
    p.add_argument("apres")
    args = parser.parse_args()
    if args.action == "partage":
        split(args.serie)
        return 0
    if args.action == "comparer":
        compare(args.avant, args.apres)
        return 0
    assert os.path.abspath(match.__file__).startswith(os.getcwd()), "moteur du dossier courant"
    t0 = time.time()
    with ProcessPoolExecutor(min(args.processus, args.matchs)) as pool:
        games = list(pool.map(play, range(args.debut, args.debut + args.matchs)))
    with open(args.sortie, "w", encoding="utf-8") as f:
        json.dump(games, f, ensure_ascii=False)
    print(f"{len(games)} matchs en {time.time() - t0:.0f} s, moteur {os.getcwd()}")
    if args.empreintes:
        with open(args.empreintes, encoding="utf-8") as f:
            known = {m["match"]: m["empreinte"] for m in json.load(f)}
        same = sum(known.get(g["match"]) == g["empreinte"] for g in games)
        print(f"empreintes identiques {same} sur {len(games)}")
        return 0 if same == len(games) else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
