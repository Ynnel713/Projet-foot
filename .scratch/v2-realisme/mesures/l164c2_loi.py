r"""`L164c2` : jugement de la loi B (`l164c_instrument.law_brake_s`) sur les vrais choix relevés par la série du `L164c1`.

  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l164c2_loi.py 0 50     (graines déjà vues : contrôle du script)
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l164c2_loi.py 50 100   (graines réservées : jugement, une seule fois)"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import l164c_instrument as ins  # noqa: E402  (importe `scripts.processus` en premier)

import gzip  # noqa: E402
import math  # noqa: E402
import pickle  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

import l164c1_analyse  # noqa: E402
from l164c1_analyse import judge, quantile  # noqa: E402

l164c1_analyse.RADII_M = ()  # contrôle des rayons de D-54, sans rôle ici
SCAN_S = 0.0002  # pas du balayage de contrôle ; une fenêtre plus courte peut lui échapper


def scan_s(along, side, length, vmax, tau):
    """Contrôle indépendant du premier passage : balayage au pas `SCAN_S`."""
    t = 0.0
    while True:
        g = tau * (1.0 - math.exp(-t / tau))
        if math.hypot(length - along * g, side * g) <= vmax * (t - g):
            return t
        t += SCAN_S


def near_ball() -> bool:
    """Réserve A1 : grille de 0,3 à 2 m, 4 à 8 m/s, 0 à 0,5 m/s de côté. La loi rend le premier passage : jamais plus tard
    que le balayage, et son point est bien dans le disque à cet instant."""
    worst, missed, cases = 0.0, 0, 0
    for k in range(18):
        for along in (4.0, 5.0, 5.3, 6.0, 7.0, 8.0):
            for side in (0.0, 0.05, 0.1, 0.2, 0.33, 0.5):
                for vmax, tau in ((6.5, 1.4), (8.0, 1.2), (9.5, 1.0)):
                    length = 0.3 + 0.1 * k
                    law, seen = ins.first_pass_s(along, side, length, vmax, tau), scan_s(along, side, length, vmax, tau)
                    g = tau * (1.0 - math.exp(-law / tau))
                    outside = math.hypot(length - along * g, side * g) - vmax * (law - g)
                    worst, cases = max(worst, law - seen, outside), cases + 1
                    missed += law < seen - 1.5 * SCAN_S
    print(f"tout près du point : {cases} cas, dépassement au plus {worst:.1e} ; fenêtres plus courtes que le balayage : {missed}")
    return worst < 1e-6


def main() -> int:
    first, last = int(sys.argv[1]), int(sys.argv[2])
    with gzip.open(os.path.join(HERE, "L164c1-serie-100.pkl.gz"), "rb") as f:
        jobs = [d | {"match": m["match"]} for m in pickle.load(f) for d in m["décisions"] if first <= m["match"] < last]
    checks = [("premier passage tout près du point", near_ball())]
    with ProcessPoolExecutor(18) as pool:
        rows = list(pool.map(judge, jobs, chunksize=20))
    solved = [r for r in rows if "non résolu" not in r]
    print(f"graines {first} à {last - 1} : {len({r['match'] for r in rows})} matchs, {len(rows)} décisions, "
          f"{len(rows) - len(solved)} non résolues")
    judged = [r for r in solved if "erreur" in r]
    straight = [r for r in judged if r["contraire"] == 0.0 and r["côté"] < 0.05]
    gap = max(abs(r["erreur"] - r["erreur B"]) for r in straight)
    print(f"arrêté ou lancé droit : {len(straight)} joueurs, écart à la loi actuelle au plus {gap:.5f} s")
    checks.append(("arrêté ou lancé droit, 0,02 s", gap <= 0.02))
    away = [r for r in judged if r["écarté"]]
    low, high = (quantile([r["agility"] for r in away], q) for q in (1 / 3, 2 / 3))
    for label, group in (("tous", away), (f"Agility <= {low:.0f}", [r for r in away if r["agility"] <= low]),
                         ("milieu", [r for r in away if low < r["agility"] <= high]),
                         (f"Agility > {high:.0f}", [r for r in away if r["agility"] > high])):
        middle, tail = (quantile([abs(r["erreur B"]) for r in group], q) for q in (0.5, 0.9))
        now = quantile([abs(r["erreur"]) for r in group], 0.5), quantile([abs(r["erreur"]) for r in group], 0.9)
        print(f"  {label:14s} n {len(group):5d}  loi B |e| médiane {middle:.3f}, p90 {tail:.3f}   (actuelle {now[0]:.3f}, {now[1]:.3f})")
        checks.append((f"erreur, {label}", middle <= 0.1 and tail <= 0.2))
    real = [r for r in solved if r["choix"]]
    for family in [*dict.fromkeys(r["famille"] for r in real), None]:
        mine = [r for r in real if family in (None, r["famille"])]
        changed, left = sum(r["change"] for r in mine), sum(r["B"] for r in mine)
        print(f"  {family or 'ENSEMBLE':15s} n {len(mine):5d}  désaccords {changed:3d} -> {left:3d} "
              f"({100 * (left / changed - 1) if changed else 0:+.0f} %)")
    checks.append(("désaccords réduits d'au moins moitié, ensemble", left <= 0.5 * changed))
    both = [r["erreur B"] for r in away if r["contraire"] > 1.0 and r["côté"] > 1.0]
    print(f"élan de côté et contraire : n {len(both)}, erreur signée médiane {quantile(both, 0.5):+.3f} s, "
          f"p10 {quantile(both, 0.1):+.3f}, p90 {quantile(both, 0.9):+.3f} (négatif : loi trop pessimiste)")
    slow = [r for r in judged if r["erreur B"] < -0.1]
    print(f"loi B trop pessimiste de plus de 0,1 s : {len(slow)} joueurs sur {len(judged)}, au pire "
          f"{min(r['erreur B'] for r in judged):+.2f} s, dont élan de côté et contraire {sum(r['contraire'] > 1 and r['côté'] > 1 for r in slow)}")
    for label, passed in checks:
        print(f"{'TENU  ' if passed else 'MANQUÉ'} {label}")
    print("LOI B :", "TENUE" if all(p for _, p in checks) else "MANQUÉE")
    return 0


if __name__ == "__main__":
    sys.exit(main())
