r"""Sonde du L140a (hors dépôt du moteur, lecture seule) : poids en match de R5 (`carry_loss_point`) et de l'exception
du dernier défenseur (`carry_mode`), lot v2-realisme/L94.

Joue les matchs de `scripts.diagnostic_prudence_defenseurs` (mêmes graines, même relevé par famille de postes) dans
une variante :
- base : moteur tel quel ;
- sans_r5 : `decision.carry_loss_point` rend la place du porteur (comme pour tout joueur de champ) ;
- sans_carry_mode : `decision.carry_mode` rend la transition de l'équipe pour tous.
La règle est neutralisée en mémoire, dans chaque processus de la sonde ; aucun fichier de `v2engine/` n'est modifié.

Usage (PC, depuis C:\simulafoot) :
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L140a-sonde.py base 100 --processus 19 --json f.json"""

from __future__ import annotations

import argparse
import functools
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from scripts import diagnostic_prudence_defenseurs as diag  # noqa: E402
from v2engine import decision  # noqa: E402

VARIANTS = ("base", "sans_r5", "sans_carry_mode")
# après le retrait des deux règles (L140a), seule la variante « base » a un sens : les fonctions n'existent plus
_ORIGINAL = {name: getattr(decision, name, None) for name in ("carry_loss_point", "carry_mode")}


def _apply(variant: str) -> None:
    if variant != "base" and None in _ORIGINAL.values():
        raise SystemExit("règles déjà retirées du moteur : seule la variante « base » est jouable")
    for name, fn in _ORIGINAL.items():
        if fn is not None:
            setattr(decision, name, fn)
    if variant == "sans_r5":
        decision.carry_loss_point = lambda holder, point: holder.position
    elif variant == "sans_carry_mode":
        decision.carry_mode = lambda holder, players, mode: mode


def play_variant(i: int, variant: str) -> dict:
    _apply(variant)
    return diag.play(i)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("variante", choices=VARIANTS)
    parser.add_argument("matchs", type=int)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--json")
    args = parser.parse_args()
    started = time.perf_counter()
    indices = range(args.debut, args.debut + args.matchs)
    run = functools.partial(play_variant, variant=args.variante)
    if args.processus <= 1:
        results = [run(i) for i in indices]
    else:
        with ProcessPoolExecutor(args.processus) as pool:
            results = list(pool.map(run, indices))
    out = {"variante": args.variante, **diag.aggregate(results)}
    out["durée (min)"] = round((time.perf_counter() - started) / 60.0, 1)
    for k, v in out.items():
        if k == "empreintes":
            continue
        if isinstance(v, dict):
            print(f"{k} :")
            for kk, vv in v.items():
                print(f"    {kk} : {vv}")
        else:
            print(f"{k} : {v}")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(out, fh, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
