"""Sonde du ticket v2-realisme/L65a : base des situations de hors-jeu serrées au départ des passes ; mesure seule.

Contrat : fiche `L65a`, section « Base », écrit avant la série (DEC-226). Lecture seule, aucun tirage, aucun flux :
enveloppes de `match._log` (cible de la dernière passe écrite au journal) et de `match.offside_at_pass` (appel réel à
l'identique, puis calculs purs sur les positions réelles). Empreintes identiques à `L188-l99-sonde-100.json` exigées.

Unité : départ d'une passe, receveur visé dans la moitié adverse. e = progression du receveur - ligne (le plus avancé
du ballon et de l'avant-dernier adversaire), positif = au-delà ; v = vitesse du receveur vers le but adverse.
S : |e| <= 1 m. B1 par match ; B2 distribution de v ; B3 part 0 < e <= 0,3 ; B4 part dont la décision change entre
« e > 0,3 » et « e + v.L > 0 » (L = 0,08 s ; sensibilités 0,05, 0,10, 0,15).

Lancement (PC) :
  .venv\\Scripts\\python.exe .scratch\\v2-realisme\\mesures\\l65a_sonde.py 100 --processus 18 \\
      --json .scratch\\v2-realisme\\mesures\\L65a-base-100.json --empreintes .scratch\\v2-realisme\\mesures\\L188-l99-sonde-100.json
  analyse seule : ... --analyse f.json [--empreintes ...] ; autotest : ... --autotest
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
sys.path.insert(1, os.path.abspath(os.path.join(HERE, "..", "..", "..", "src")))

import scripts.processus  # noqa: E402,F401  (en premier : un seul fil de calcul numérique, L159)

import argparse  # noqa: E402
import json  # noqa: E402
import random  # noqa: E402
import statistics  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import match  # noqa: E402
from v2engine.geometry import PITCH_LENGTH_M, Vec2  # noqa: E402
from v2engine.movement import PlayerState  # noqa: E402
from v2engine.offside import OFFSIDE_TOLERANCE_M, offside_line, progress  # noqa: E402
from v2engine.trace import PASSE  # noqa: E402

# --- seuils d'instrument (contrat L65a ; aucun n'est une constante produit) -----------------------------------------
CLOSE_M = 1.0
LATENCY_S = 0.08
LATENCY_SENS = (0.05, 0.10, 0.15)
B4_POS, B4_AMB = 0.05, 0.03
B1_MIN = 1.0
BOOT, BOOT_SEED = 2000, 20261222


class Probe:
    def __init__(self) -> None:
        self.target: str | None = None
        self.cases: list[dict] = []

    def log(self, real):
        def wrapped(ball, now_s, kind, team, player, detail=None, other=None, *args, **kwargs):
            if kind == PASSE:
                self.target = other
            return real(ball, now_s, kind, team, player, detail, other, *args, **kwargs)
        return wrapped

    def offside(self, real):
        def wrapped(team, ball, mates, opponents, *args, **kwargs):
            flagged = real(team, ball, mates, opponents, *args, **kwargs)
            target = next((p for p in mates if p.name == self.target), None)
            self.target = None
            if target is not None:
                case = measure(team, ball, target, opponents)
                if case is not None:
                    case["signalé"] = target.name in flagged
                    self.cases.append(case)
            return flagged
        return wrapped


def measure(team: str, ball: Vec2, target: PlayerState, opponents) -> dict | None:
    """Écart à la ligne et vitesse vers le but du receveur visé ; None hors de la moitié adverse."""
    ahead = progress(team, target.position.x)
    line = offside_line(team, ball, opponents)
    if line is None or ahead <= PITCH_LENGTH_M / 2.0:
        return None
    forward = 1.0 if team == "home" else -1.0
    return {"e": round(ahead - line, 4), "v": round(target.velocity.x * forward, 4)}


def play(i: int) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    real = (match._log, match.offside_at_pass)
    match._log = probe.log(real[0])
    match.offside_at_pass = probe.offside(real[1])
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=90.0)
    finally:
        match._log, match.offside_at_pass = real
    return {"match": i, "empreinte": fingerprint(trace), "cas": probe.cases,
            "témoins": {"buts": trace.home_goals + trace.away_goals, "tirs": len(trace.shots),
                        "hors-jeu": len(trace.offsides)}}


# --- lecture -------------------------------------------------------------------------------------------------------

def ratio_ci(pm):
    num, den = sum(a for a, _ in pm), sum(b for _, b in pm)
    if not den:
        return 0.0, 0.0, 0.0
    rng = random.Random(BOOT_SEED)
    n, vals = len(pm), []
    for _ in range(BOOT):
        pick = [pm[rng.randrange(n)] for _ in range(n)]
        d = sum(b for _, b in pick)
        vals.append(sum(a for a, _ in pick) / d if d else 0.0)
    vals.sort()
    return num / den, vals[int(0.025 * BOOT)], vals[int(0.975 * BOOT) - 1]


def fmt(ci):
    return f"{100 * ci[0]:.1f} % [{100 * ci[1]:.1f} ; {100 * ci[2]:.1f}]"


def close(c) -> bool:
    return abs(c["e"]) <= CLOSE_M


def now_flag(c) -> bool:
    return c["e"] > OFFSIDE_TOLERANCE_M


def new_flag(c, lat) -> bool:
    return c["e"] + c["v"] * lat > 0.0


def analyse(results: list[dict], prints: str | None = None) -> None:
    n = len(results)
    print(f"matchs : {n}")
    if prints:
        with open(prints, encoding="utf-8") as f:
            d = json.load(f)
        ref = {m["match"]: m["empreinte"] for m in (d["matchs"] if isinstance(d, dict) else d)}
        same = sum(1 for r in results if ref.get(r["match"]) == r["empreinte"])
        print(f"empreintes identiques à {os.path.basename(prints)} : {same}/{n}")
    allc = [c for r in results for c in r["cas"]]
    s = [c for c in allc if close(c)]
    print(f"passes vers un receveur dans la moitié adverse : {len(allc)} ({len(allc) / n:.1f} par match)")
    b1 = len(s) / n
    print(f"B1 situations serrées (|e| <= {CLOSE_M} m) : {len(s)} ({b1:.2f} par match)")
    if s:
        vs = sorted(c["v"] for c in s)
        print(f"B2 vitesse vers le but : médiane {statistics.median(vs):.2f} m/s ; >= 3 m/s "
              f"{100 * sum(v >= 3.0 for v in vs) / len(vs):.1f} % ; >= 5,5 m/s {100 * sum(v >= 5.5 for v in vs) / len(vs):.1f} %")
    pm = lambda hit: [(sum(1 for c in r["cas"] if close(c) and hit(c)), sum(1 for c in r["cas"] if close(c)))  # noqa: E731
                      for r in results]
    print(f"B3 tranchées par la tolérance (0 < e <= 0,3) : {fmt(ratio_ci(pm(lambda c: 0.0 < c['e'] <= OFFSIDE_TOLERANCE_M)))}")
    print(f"    signalées aujourd'hui (contrôle : e > 0,3) : {fmt(ratio_ci(pm(lambda c: c['signalé'])))} ; "
          f"écart à la règle recalculée : {sum(c['signalé'] != now_flag(c) for c in s)}")
    b4 = None
    for lat in (LATENCY_S,) + LATENCY_SENS:
        ch = ratio_ci(pm(lambda c, lat=lat: now_flag(c) != new_flag(c, lat)))
        wrong = ratio_ci(pm(lambda c, lat=lat: c["e"] <= 0.0 and new_flag(c, lat)))
        miss = ratio_ci(pm(lambda c, lat=lat: c["e"] > 0.0 and not new_flag(c, lat)))
        tag = " (décisif)" if lat == LATENCY_S else ""
        print(f"B4 L = {lat:.2f} s{tag} : décision changée {fmt(ch)} ; drapeau à tort {fmt(wrong)} ; "
              f"hors-jeu non signalé {fmt(miss)}")
        if lat == LATENCY_S:
            b4 = ch
    t = [r["témoins"] for r in results]
    print("témoins par match : " + " ; ".join(f"{k} {statistics.mean(x[k] for x in t):.2f}" for k in t[0]))
    if b1 < B1_MIN:
        issue = "NÉGATIVE (B1 < 1 par match)"
    elif b4[1] >= B4_POS:
        issue = "POSITIVE"
    elif b4[2] < B4_AMB:
        issue = "hors des issues écrites (B4 < 3 %) : au propriétaire"
    else:
        issue = "AMBIGUË (graines 100 à 199)"
    print(f"issue : {issue}")


def autotest() -> None:
    def p(name, team, x, y, vx=0.0):
        return PlayerState(name, team, "MC", Vec2(x, y), Vec2(vx, 0.0), 70, 70, 70, Vec2(x, y))
    opp = [p("G", "away", 104.0, 34.0), p("D1", "away", 80.0, 30.0), p("D2", "away", 78.0, 40.0)]
    c = measure("home", Vec2(60.0, 34.0), p("A", "home", 80.5, 34.0, vx=6.0), opp)
    assert c == {"e": 0.5, "v": 6.0}, c
    assert measure("home", Vec2(30.0, 34.0), p("A", "home", 40.0, 34.0), opp) is None
    opp2 = [p("G", "home", 1.0, 34.0), p("D1", "home", 25.0, 30.0), p("D2", "home", 27.0, 40.0)]
    c = measure("away", Vec2(45.0, 34.0), p("A", "away", 25.4, 34.0, vx=-5.0), opp2)
    assert c == {"e": -0.4, "v": 5.0}, c
    assert new_flag(c, 0.10) and not now_flag(c)
    print("  autotest : OK")


def main(argv: list[str]) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=2)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--json")
    parser.add_argument("--analyse")
    parser.add_argument("--empreintes")
    parser.add_argument("--autotest", action="store_true")
    args = parser.parse_args(argv)
    autotest()
    if args.autotest:
        return
    if args.analyse:
        with open(args.analyse, encoding="utf-8") as f:
            analyse(json.load(f), args.empreintes)
        return
    started = time.perf_counter()
    indices = list(range(args.debut, args.debut + args.matchs))
    workers = max(1, min(args.processus, args.matchs))
    if workers == 1:
        results = [play(i) for i in indices]
    else:
        with ProcessPoolExecutor(workers) as pool:
            results = list(pool.map(play, indices))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False)
    analyse(results, args.empreintes)
    print(f"durée : {(time.perf_counter() - started) / 60.0:.1f} min")


if __name__ == "__main__":
    main(sys.argv[1:])
