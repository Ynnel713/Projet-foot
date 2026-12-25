r"""Relecture indépendante de cas de match du `L164c1` : la loi de vitesse est réécrite ici (formules des tickets 12a, 12b,
07b et 07f), au pas de 0,005 s, sans appeler `movement.step` ni la bissection de l'instrument.

Pour chaque cas : (1) une direction visée constante passe bien par le point à l'instant de l'instrument ; (2) aucune des
720 directions n'y est passée 0,1 s plus tôt (plus courte distance restante).

  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l164c1_verif_main.py SERIE.pkl.gz [graine_du_choix]"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import l164c1_analyse as an  # noqa: E402  (importe `scripts.processus` en premier)

import gzip  # noqa: E402
import math  # noqa: E402
import pickle  # noqa: E402
import random  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

DT = 0.005


def line(note, points):
    note = min(max(note, points[0][0]), points[-1][0])
    for (a, u), (b, w) in zip(points, points[1:]):
        if note <= b:
            return u + (w - u) * (note - a) / (b - a)
    return points[-1][1]


def closest(p, point, theta, until):
    """(plus courte distance au point avant `until`, instant) de la course à direction visée `theta`."""
    tau = line(p.acceleration, ((11, 1.5), (55, 1.2), (99, 1.0)))
    agility = p.attributes["Agility"]
    brake, side = line(agility, ((11, 6.0), (55, 7.0), (99, 8.0))), line(agility, ((11, 4.5), (55, 5.5), (99, 6.5)))
    turn = math.radians(line(agility, ((11, 270.0), (55, 360.0), (99, 450.0))))
    top = line(p.pace, ((10, 25.0), (50, 30.0), (99, 36.5))) / 3.6 * (0.6 + 0.4 * min(1.0, p.condition.energy / 0.9))
    if top > 25 / 3.6:
        top = 25 / 3.6 + (top - 25 / 3.6) * min(1.0, math.sqrt(p.condition.sprint_energy / 0.8))
    x, y, vx, vy = p.position.x - point.x, p.position.y - point.y, p.velocity.x, p.velocity.y
    cap, ux, uy, t, best = math.atan2(p.facing.y, p.facing.x), math.cos(theta), math.sin(theta), 0.0, (math.hypot(x, y), 0.0)
    while t < until:
        angle = abs((theta - cap + math.pi) % (2 * math.pi) - math.pi)
        goal = top * line(math.degrees(angle), ((0, 1.0), (45, 1.0), (90, 0.8), (180, 0.65)))
        speed = math.hypot(vx, vy)
        k = math.exp(-DT / tau)
        nx, ny = goal * ux + (vx - goal * ux) * k, goal * uy + (vy - goal * uy) * k
        if math.hypot(nx, ny) < speed:  # il ralentit : freinage borné vers la vitesse visée
            dx, dy = goal * ux - vx, goal * uy - vy
            f = min(1.0, brake * DT / max(1e-12, math.hypot(dx, dy)))
            nx, ny = vx + dx * f, vy + dy * f
        if speed >= 2.0:  # virage borné
            ex, ey = vx / speed, vy / speed
            along = (nx - vx) * ex + (ny - vy) * ey
            lx, ly = nx - vx - along * ex, ny - vy - along * ey
            f = min(1.0, side * DT / max(1e-12, math.hypot(lx, ly)))
            nx, ny = vx + along * ex + lx * f, vy + along * ey + ly * f
        x, y, t = x + (vx + nx) * DT / 2, y + (vy + ny) * DT / 2, t + DT
        vx, vy = nx, ny
        if math.hypot(vx, vy) > 0.0:  # le corps tourne vers la course
            gap = (math.atan2(vy, vx) - cap + math.pi) % (2 * math.pi) - math.pi
            cap += max(-turn * DT, min(turn * DT, gap))
        best = min(best, (math.hypot(x, y), t))
    return best


def check(job):
    d, r = job
    actor = next(p for p in ([j for j, *_ in d["rivaux"]] if "rivaux" in d else d["joueurs"]) if p.name == r["nom"])
    point = next(s for j, s, _ in d["rivaux"] if j.name == r["nom"]) if "rivaux" in d else d["point"]
    ref = r["référence"]
    coarse = [2 * math.pi * k / 720 for k in range(720)]
    late = min((closest(actor, point, th, ref + 0.05), th) for th in coarse)
    for width in (0.004, 0.0004):  # affinage autour de la meilleure direction
        late = min((closest(actor, point, late[1] + width * k / 5, ref + 0.05), late[1] + width * k / 5) for k in range(-10, 11))
    early = min(closest(actor, point, th, ref - 0.1)[0] for th in coarse)
    ok = late[0][0] < 0.05 and abs(late[0][1] - ref) < 0.05 and early > 0.05
    return (f"match {r['match']} t {r['t']:.1f} {r['famille']}, {r['distance']:.1f} m, côté {r['côté']:.1f}, contraire "
            f"{r['contraire']:.1f} : loi {ref - r['erreur']:.2f}, instrument {ref:.2f} ; second calcul : passe à "
            f"{100 * late[0][0]:.1f} cm à {late[0][1]:.2f} s ; 0,1 s plus tôt, encore à {early:.2f} m", ok)


def main() -> int:
    with gzip.open(sys.argv[1], "rb") as f:
        jobs = [d | {"match": m["match"]} for m in pickle.load(f) for d in m["décisions"]]
    random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 1).shuffle(jobs)
    with ProcessPoolExecutor(18) as pool:
        rows = [(d, r) for d, r in zip(jobs, pool.map(an.judge, jobs[:900], chunksize=10)) if r.get("distance", 0) > 1.0]
        side = [x for x in rows if x[1]["côté"] > 2.0 and x[1]["contraire"] < 0.5][:4]
        back = [x for x in rows if x[1]["contraire"] > 2.0][:4]
        rest = [x for x in rows if not x[1]["écarté"]][:2]
        results = list(pool.map(check, side + back + rest))
    for text, ok in results:
        print("OK   " if ok else "ÉCART", text)
    print(f"{sum(ok for _, ok in results)} cas sur {len(results)} confirmés")
    return 0 if all(ok for _, ok in results) else 1


if __name__ == "__main__":
    sys.exit(main())
