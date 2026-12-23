"""L57b, M4 lecture c (Fred) : directions rejouées hors match sur les photos des dégagements du moteur, prix de la perte
remplacé par l'xG adverse réel dans les 10 s (`L57b-m4-reel.log`), touche à 0 ; chance de garder 0,4 (L0). Règle écrite
avant : positive si 40 % ou plus à plus de 30° ET 2 m ou plus vers sa touche, tête et pied séparés. Variante déclarée
« touche seule » : prix de la grille, touche à 0 (sépare les deux causes possibles)."""
import pickle
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor

from l57_m2_directions import analyse
from v2engine.danger import danger, loss_cost
from v2engine.decision import LAUNCH_BLOCK_PROBABILITY

XG = ((16.5, (0.083, 0.019, 0.006)), (25, (0.029, 0.009, 0.004)), (35, (0.007, 0.003, 0.004)), (50, (0.009, 0.001, 0.001)),
      (106, (0.0, 0.0, 0.0)))


def real_cost(p, team):
    x, off = (p.x if team == "home" else 105 - p.x), abs(p.y - 34)
    return next(c for lim, c in XG if x < lim)[0 if off < 9.16 else 1 if off < 20.16 else 2]


def pick(a, price):
    me, best = a["me"], None
    here = danger(me.position, me.team)
    for ang, point, out, _, blocked, d in a["opts"]:
        goal_line = out and not 0.01 < point.x < 104.99
        cost = 0.0 if out and not goal_line else price(point, me.team)
        keep = 0.0 if out else 0.4
        val = keep * (here + danger(point, me.team) - here) - (1 - keep) * cost
        if blocked:
            val = (1 - LAUNCH_BLOCK_PROBABILITY) * val - LAUNCH_BLOCK_PROBABILITY * price(me.position, me.team)
        if best is None or val > best[0]:
            best = (val, ang, point, out and not goal_line, d)
    return best


if __name__ == "__main__":
    with open(sys.argv[1], "rb") as f:
        rows = [r for m in pickle.load(f) for r in m["clear"] if r["x"] <= 35]
    with ProcessPoolExecutor(2) as pool:
        got = list(pool.map(analyse, rows, chunksize=8))
    for name, head in (("tête", True), ("pied", False)):
        mine = [a for a in got if a["tete"] == head]
        for label, price in (("H2, prix réel", real_cost), ("touche à 0 seule, grille", loss_cost)):
            res = [(a["me"], pick(a, price)) for a in mine]
            angle = [abs((b[1] - (0 if m.team == "home" else 180) + 180) % 360 - 180) for m, b in res]
            side = [(b[2].y - m.position.y) * (1 if m.position.y >= 34 else -1) for m, b in res]
            axis = [abs(b[2].y - 34) <= 9.16 for m, b in res if abs(m.position.y - 34) <= 9.16]
            print(f"{name}, {label} (n = {len(res)}) : plus de 30° {100 * statistics.mean(x > 30 for x in angle):.0f} % ; "
                  f"vers sa touche {statistics.mean(side):.1f} m ; dans l'axe {100 * statistics.mean(axis):.0f} % ; touche "
                  f"{100 * statistics.mean(b[3] for _, b in res):.0f} % ; vers l'arrière {100 * statistics.mean(x > 90 for x in angle):.0f} %")
