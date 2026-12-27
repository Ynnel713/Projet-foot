"""Tirs de l'adversaire dans les 15 s d'une perte (`L100c`, alerte de la batterie) : leur part dans tous les tirs change-t-elle ?
Lecture après coup, 200 matchs par moteur (graines 0 à 199). Usage : python .scratch/v2-realisme/mesures/l100c_apres_perte.py"""
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path[:0] = [str(HERE.parents[2])]
from scripts import porte  # noqa: E402

PERTE = "tirs de l'adversaire dans les 15 s d'une perte, par match"
lignes = []
for paire in (("L100b-banc-100.json", "L100c-banc-100.json"),
              ("L100c-rejeu-avant-banc-100.json", "L100c-rejeu-apres-banc-100.json")):
    docs = [json.loads((HERE / nom).read_text(encoding="utf-8")) for nom in paire]
    v = [porte.values(d, cle) for d in docs for cle in (PERTE, "tirs par équipe")]
    lignes += [(v[0][g], 2 * v[1][g], v[2][g], 2 * v[3][g]) for g in v[0]]
n, rng = len(lignes), random.Random(1)
stats = lambda r: [sum(x[i] for x in r) / len(r) for i in range(4)]  # noqa: E731
s = stats(lignes)
boot = [stats(rng.choices(lignes, k=n)) for _ in range(4000)]
ic = lambda f: "[%.3f ; %.3f]" % tuple(sorted(map(f, boot))[k] for k in (100, 3900))  # noqa: E731
nombre, part = (lambda q: q[2] - q[0]), (lambda q: q[2] / q[3] - q[0] / q[1])
print(f"{n} matchs par moteur")
print(f"tirs dans les 15 s d'une perte, par match : {s[0]:.2f} -> {s[2]:.2f} ; écart {nombre(s):+.2f} {ic(nombre)}")
print(f"tous les tirs, par match : {s[1]:.2f} -> {s[3]:.2f}")
print(f"leur part dans tous les tirs : {s[0] / s[1]:.3f} -> {s[2] / s[3]:.3f} ; écart {part(s):+.3f} {ic(part)}")
