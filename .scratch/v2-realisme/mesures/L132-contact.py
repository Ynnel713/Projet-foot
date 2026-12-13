r"""Mesure du ticket v2-realisme/L132 (garde de DEC-027, zone morte) : arrêts des rôles de contact sans ballon (presseur,
marquage, couverture), par écart à leur cible au moment de l'arrêt ; et, dans le même passage, tous les relevés de la
sonde du `L129` (ligne 3b, arrêts à moins de 1 m de sa place, cycles courts).

Dérive la sonde du `L129` (elle-même dérivée de la sonde de la porte, sans la modifier) : même règle d'arrêt (vitesse
sous 0,5 m/s après un mouvement, départ au-dessus de 1 m/s), compte de la sonde de la porte par (camp, rôle).

  relevé  : <dossier>\.venv\Scripts\python.exe C:\simulafoot\.scratch\v2-realisme\mesures\L132-contact.py 100 --processus 19 --json f.json
  analyse : ... L132-contact.py --comparer avant.json apres.json   (puis la lecture du L129 sur les mêmes fichiers)
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, os.getcwd())

_spec = importlib.util.spec_from_file_location("l129", Path(__file__).with_name("L129-arrets.py"))
l129 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(l129)
trace = l129.trace

CONTACT = ("presseur", "marquage", "couverture")
NEAR_M = 1.0


class Probe(l129.Probe):
    def __init__(self) -> None:
        super().__init__()
        self.c_time: Counter = Counter()
        self.c_stops: Counter = Counter()  # (rôle, "< 1 m" ou ">= 1 m")

    def _invariants(self, p, intention, camp, now_s, dt) -> None:
        key = (camp, intention.role)
        before_stops = self.inv_stops[key]
        before_state = self.inv_last.get(p.name)
        counted = before_state is not None and before_state["camp"] == camp
        super()._invariants(p, intention, camp, now_s, dt)
        if camp != "défense" or intention.role not in CONTACT or not counted:
            return
        self.c_time[intention.role] += dt
        if self.inv_stops[key] > before_stops:
            near = p.position.distance_to(intention.target) < NEAR_M
            self.c_stops[f"{intention.role}|{'< 1 m' if near else '>= 1 m'}"] += 1

    def result(self) -> dict:
        out = super().result()
        out["contact temps"] = dict(self.c_time)
        out["contact arrêts"] = dict(self.c_stops)
        return out


KEEP = ("3b arrêts", "3b temps", "temps", "arrêts", "durées", "durée somme", "durée n", "intervalles",
        "cycles courts par écart", "départs par écart", "contact temps", "contact arrêts")


def play(i: int) -> dict:
    real_probe = trace.Probe
    trace.Probe = Probe
    try:
        out = trace.play(i)
    finally:
        trace.Probe = real_probe
    return {k: v for k, v in out.items() if k in ("match", "affiche", "empreinte") or k in KEEP}


def compare(ref_path: str, cand_path: str) -> None:
    ref = sorted(json.load(open(ref_path, encoding="utf-8"))["matchs"], key=lambda m: m["match"])
    cand = sorted(json.load(open(cand_path, encoding="utf-8"))["matchs"], key=lambda m: m["match"])
    assert [m["match"] for m in ref] == [m["match"] for m in cand], "graines différentes"
    print(f"{len(ref)} matchs appariés par graine ; IC95 de l'écart apparié ; avant -> après")
    print("\nRôles de contact sans ballon (garde de DEC-027 : arrêts à moins de 1 m de la cible, bande de 5 %)")
    for role in CONTACT:
        near = lambda m, r=role: m["contact arrêts"].get(f"{r}|< 1 m", 0)  # noqa: E731
        allm = lambda m, r=role: near(m, r) + m["contact arrêts"].get(f"{r}|>= 1 m", 0)  # noqa: E731
        mins = lambda m, r=role: max(1e-9, m["contact temps"].get(r, 0.0) / 60.0)  # noqa: E731
        print(f"  {role:10} arrêts < 1 m par match    ", l129._paired(ref, cand, near))
        print(f"  {'':10} arrêts < 1 m par minute   ", l129._paired(ref, cand, lambda m, n=near, t=mins: n(m) / t(m)))
        print(f"  {'':10} arrêts, tous, par minute  ", l129._paired(ref, cand, lambda m, a=allm, t=mins: a(m) / t(m)))
        print(f"  {'':10} minutes dans le rôle      ", l129._paired(ref, cand, mins))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("matchs", type=int, nargs="?", default=2)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--json")
    parser.add_argument("--comparer", nargs=2)
    args = parser.parse_args()
    if args.comparer:
        compare(*args.comparer)
        print()
        l129.compare(*args.comparer)
        return
    start = time.time()
    seeds = range(args.debut, args.debut + args.matchs)
    with ProcessPoolExecutor(max_workers=args.processus) as pool:
        results = list(pool.map(play, seeds))
    for r in results:
        print(r["match"], r["affiche"], r["empreinte"], "3b", r["3b arrêts"], "contact", sum(r["contact arrêts"].values()))
    print(f"durée {(time.time() - start) / 60:.1f} min")
    if args.json:
        json.dump({"matchs": results}, open(args.json, "w", encoding="utf-8"), ensure_ascii=False)


if __name__ == "__main__":
    main()
