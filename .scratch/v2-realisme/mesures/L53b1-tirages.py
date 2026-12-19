r"""Diagnostic du ticket v2-realisme/L53b1 (mesure seule) : pour chaque cas signalé par le contrôle « attribut 99 contre
11 », rejeu de l'instant figé (`L53b-instants.pkl`, produit par `L53b-figer.py`) avec un seul attribut du joueur à 11
puis à 99, comme le test (`replay`). Relevé de chaque tirage des flux (flux, valeur, appelant fichier:ligne) et des
intermédiaires (situation, chasseurs, rôle défensif, lignes de passe lues, couverture de la profondeur, cible).
Première divergence des suites de tirages entre les deux profils.
Usage (racine) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L53b1-tirages.py <instants.pkl>"""
import os
import pickle
import sys

sys.path.insert(0, os.getcwd())
from v2engine import flux  # noqa: E402
from tests import test_attribut_99_contre_11 as T  # noqa: E402

CASES = [(110, "Takumi Minamino", ("Acceleration", "Positioning")),
         (110, "Mathys Detourbet", ("Acceleration", "Pace", "Teamwork")),
         (479, "Fredrik Oppegård", ("Anticipation", "Positioning"))]
LOG = []


def _caller():
    f = sys._getframe(2)
    while f is not None:
        fn = f.f_code.co_filename.replace("\\", "/")
        if "/v2engine/" in fn and not fn.endswith("flux.py"):
            return f"{fn.split('/v2engine/')[1]}:{f.f_lineno} {f.f_code.co_name}"
        f = f.f_back
    return "?"


def install():
    for name, rng in flux.STREAMS.items():
        for meth in ("random", "getrandbits"):
            original = getattr(type(rng), meth).__get__(rng)

            def wrapped(*a, _o=original, _n=name):
                v = _o(*a)
                LOG.append((_n, round(v, 6) if isinstance(v, float) else v, _caller()))
                return v
            setattr(rng, meth, wrapped)


def snapshot(blob, name, attribute, high):
    LOG.clear()
    intention = T.replay(blob, name, ((attribute, T._value(attribute, high)),))
    scene = pickle.loads(blob)[0]
    return intention, list(LOG)


def main():
    install()
    blobs = pickle.load(open(sys.argv[1], "rb"))
    for index, name, attributes in CASES:
        blob = blobs[index]
        print(f"=== instant {index}, {name}")
        for attribute in attributes:
            lo, log_lo = snapshot(blob, name, attribute, False)
            hi, log_hi = snapshot(blob, name, attribute, True)
            print(f"  {attribute} : 11 -> {lo.role} / {lo.action} / cible ({lo.target.x:.3f}, {lo.target.y:.3f}) mate {lo.mate}"
                  f" ; 99 -> {hi.role} / {hi.action} / cible ({hi.target.x:.3f}, {hi.target.y:.3f}) mate {hi.mate}")
            print(f"    tirages : 11 -> {len(log_lo)}, 99 -> {len(log_hi)}")
            first = next((i for i, (a, b) in enumerate(zip(log_lo, log_hi)) if a != b), None)
            if first is None and len(log_lo) == len(log_hi):
                print("    suites de tirages identiques")
            else:
                first = min(len(log_lo), len(log_hi)) if first is None else first
                print(f"    première divergence au tirage {first} :")
                for i in range(max(0, first - 2), first + 4):
                    a = log_lo[i] if i < len(log_lo) else None
                    b = log_hi[i] if i < len(log_hi) else None
                    print(f"      {i}: 11 {a} | 99 {b}")


main()
