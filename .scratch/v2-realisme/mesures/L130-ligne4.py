r"""Ligne 4 de la porte A rejouée avec la sonde corrigée (ticket v2-realisme/L130) : relevés appariés par graine, même
calcul que `scripts.porte` (ligne 4, approximation normale), sans correction de Holm (une seule ligne, déclarée avant
les relevés). Lecture seule des relevés.

Usage (racine du dépôt) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L130-ligne4.py
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.getcwd())

from scripts.bench_series import p_value  # noqa: E402
from scripts.porte import PORTE_A, _load, paired, values, wrong_side  # noqa: E402

M = ".scratch/v2-realisme/mesures/"
LIGNE = PORTE_A[4]
assert LIGNE.nom.startswith("4. ")

COMPARAISONS = (
    ("ancienne sonde : L128 (d35176f -> a8f0f34), relevés du L128", "L121b-cand-trace-100.json", "L128-apres-trace-100.json"),
    ("sonde corrigée : L128 (d35176f -> a8f0f34)", "L130-d35176f-trace-100.json", "L130-a8f0f34-trace-100.json"),
    ("sonde corrigée : d35176f -> main (1ba1979)", "L130-d35176f-trace-100.json", "L130-main-trace-100.json"),
    ("sonde corrigée : a8f0f34 -> main (1ba1979, L133 compris)", "L130-a8f0f34-trace-100.json", "L130-main-trace-100.json"),
    ("même moteur d35176f : ancienne -> corrigée", "L121b-cand-trace-100.json", "L130-d35176f-trace-100.json"),
    ("même moteur a8f0f34 : ancienne -> corrigée", "L128-apres-trace-100.json", "L130-a8f0f34-trace-100.json"),
)


def main() -> None:
    print(LIGNE.nom)
    cache: dict[str, dict[int, float]] = {}
    for titre, ref, cand in COMPARAISONS:
        for f in (ref, cand):
            if f not in cache:
                cache[f] = values(_load(M + f), LIGNE.extract) if os.path.exists(M + f) else {}
        if not cache[ref] or not cache[cand]:
            print(f"- {titre} : relevé absent")
            continue
        r, c, s = paired(cache[ref], cache[cand])
        lo, hi = s["ic95"]
        rel = s["moyenne"] / r if r else float("nan")
        verdict = "hors bande (hausse)" if wrong_side(LIGNE, r, s["moyenne"]) else "dans la bande"
        print(f"- {titre} : {r:.4f} -> {c:.4f} par joueur et par minute ; écart {s['moyenne']:+.4f} "
              f"(IC95 {lo:+.4f} à {hi:+.4f}), {rel:+.1%}, p = {p_value(s):.3f}, n = {s['n']} ; {verdict}")


if __name__ == "__main__":
    main()
