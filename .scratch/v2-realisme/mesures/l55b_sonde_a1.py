"""Sonde de la réserve A1 du ticket v2-realisme/L55b (DEC-232) : gagnant d'un duel aérien qui a perdu le contact et ne
joue pas de la tête (contrôle ou prise, gardien surtout) ; mesure seule.

Règle déclarée avant la mesure (Fred, DEC-232, décision du propriétaire du 22/12/2026 : « Oui, comme Fred ») : au plus
1 cas par match → dette nommée portée par la phase 3 ; plus de 1 → correction à la cause dans le `L55b`, après accord.

Lecture seule, aucun tirage : sonde du `L55b` (enveloppes de `resolve_aerial_duel`, `_head`, `_step_ball`) ; après
chaque pas, un duel du pas dont le gagnant est dans `contact_loser` et n'a pas joué de tête est compté : pris (porteur
après le pas) ou raté ; excédent de délai perdu = délai après contact (Balance) − `LANDING_S` s'il a sauté, borné à 0.

Lancement (PC) : .venv\\Scripts\\python.exe .scratch\\v2-realisme\\mesures\\l55b_sonde_a1.py 100 --processus 18 \\
    --json .scratch\\v2-realisme\\mesures\\L55b-a1-100.json --empreintes .scratch\\v2-realisme\\mesures\\L55b-sonde-apres-100.json
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
sys.path.insert(2, os.path.abspath(os.path.join(HERE, "..", "..", "..", "src")))

import scripts.processus  # noqa: E402,F401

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
from v2engine.duel import after_contact_delay_s  # noqa: E402
from v2engine.duel_aerien import LANDING_S, jumped  # noqa: E402


class Probe:
    def __init__(self) -> None:
        self.now = 0.0
        self.duel = None  # (now, gagnant, perdants du contact, z)
        self.headed: set[tuple[float, str]] = set()
        self.cases: list[dict] = []
        self.duels = 0

    def resolve(self, real):
        def wrapped(a, b, *args, **kwargs):
            out = real(a, b, *args, **kwargs)
            self.duels += 1
            self.duel = (self.now, out.winner, frozenset(p.name for p in out.contact_loser))
            return out
        return wrapped

    def head(self, real):
        def wrapped(ball, player, *args, **kwargs):
            self.headed.add((self.now, player.name))
            return real(ball, player, *args, **kwargs)
        return wrapped

    def step(self, real):
        def wrapped(ball, dt, players, now_s=0.0, *args, **kwargs):
            self.now = now_s
            self.duel = None
            z = ball.z
            out = real(ball, dt, players, now_s, *args, **kwargs)
            d = self.duel
            if d is not None and d[1].name in d[2] and (now_s, d[1].name) not in self.headed:
                w = d[1]
                delay = after_contact_delay_s(w)
                excess = max(0.0, delay - (LANDING_S if jumped(w, max(z, 0.0)) else 0.0))
                self.cases.append({"t": round(now_s, 3), "joueur": w.name, "poste": w.poste,
                                   "pris": ball.holder == w.name, "délai": round(delay, 3),
                                   "excédent": round(excess, 3)})
            return out
        return wrapped


def play(i: int) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    real = (match._step_ball, match.resolve_aerial_duel, match._head)
    match._step_ball = probe.step(real[0])
    match.resolve_aerial_duel = probe.resolve(real[1])
    match._head = probe.head(real[2])
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=90.0)
    finally:
        match._step_ball, match.resolve_aerial_duel, match._head = real
    return {"match": i, "empreinte": fingerprint(trace), "cas": probe.cases, "duels": probe.duels}


def analyse(results, prints=None) -> None:
    n = len(results)
    print(f"matchs : {n}")
    if prints:
        with open(prints, encoding="utf-8") as f:
            ref = {m["match"]: m["empreinte"] for m in json.load(f)["matchs"]}
        print(f"empreintes identiques à {os.path.basename(prints)} : "
              f"{sum(ref.get(r['match']) == r['empreinte'] for r in results)}/{n}")
    cases = [c for r in results for c in r["cas"]]
    duels = sum(r["duels"] for r in results)
    print(f"duels aériens : {duels} ; gagnant perdant du contact sans tête : {len(cases)} ({len(cases) / n:.2f} par match)")
    if not cases:
        return
    by = {}
    for c in cases:
        by[c["poste"]] = by.get(c["poste"], 0) + 1
    print("par poste : " + " ; ".join(f"{k} {v}" for k, v in sorted(by.items())))
    print(f"pris : {sum(c['pris'] for c in cases)} ; ratés : {sum(not c['pris'] for c in cases)}")
    ex = [c["excédent"] for c in cases]
    print(f"excédent de délai perdu : médiane {statistics.median(ex):.3f} s ; moyenne {statistics.mean(ex):.3f} s ; "
          f"max {max(ex):.3f} s")
    verdict = "dette nommée portée par la phase 3" if len(cases) / n <= 1.0 else "correction à la cause dans le L55b"
    print(f"règle déclarée : {verdict}")


def main(argv) -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("matchs", type=int, nargs="?", default=2)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--json")
    parser.add_argument("--empreintes")
    args = parser.parse_args(argv)
    seeds = list(range(args.matchs))
    start = time.time()
    with ProcessPoolExecutor(max_workers=min(args.processus, len(seeds))) as pool:
        results = list(pool.map(play, seeds))
    print(f"durée : {(time.time() - start) / 60.0:.1f} min")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump({"matchs": results}, f, ensure_ascii=False)
    analyse(results, args.empreintes)


if __name__ == "__main__":
    main(sys.argv[1:])
