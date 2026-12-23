"""L57, mesure M2 (Fred) : hors match, sur la photo de chaque dégagement de la base (`l57_m1m2.py`), direction que
choisirait la monnaie commune. Lecture seule, aucun tirage.

Tête : vitesse totale du choc (`tete`), 45°, départ à la hauteur du contact. Pied : 30 m, vitesse actuelle, contre au
départ (`launch_blocked`). Sortie du terrain : garder = 0, perte au point de sortie.
L0 : chance de garder 0,4 partout. L1 : table à trois cas (coéquipier premier, les deux à temps, adversaire premier) selon
les temps d'arrivée au point de chute, valeurs mesurées sur les dégagements de la base (touchés après 0,3 s, jeu courant).
Limite : adversaires réels et non perçus.
"""
import math
import os
import pickle
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.abspath(os.path.join(HERE, "..", "..", "..", d)) for d in ("", "src")]

from v2engine import freinage, hauteur, tete  # noqa: E402
from v2engine.danger import danger  # noqa: E402
from v2engine.decision import LAUNCH_BLOCK_PROBABILITY, header_twin, launch_blocked, option_value  # noqa: E402
from v2engine.geometry import Vec2  # noqa: E402
from v2engine.movement import time_to_reach_s  # noqa: E402
from v2engine.possession import launch_speed_mps  # noqa: E402

STEP = 5  # degrés, pas de calcul


def speeds(photo, me):
    """Plus forte vitesse de sortie de la tête par direction (même calcul que `tete.header_max_speed_mps`, une passe)."""
    twin = header_twin(me, photo["cou"])
    u, best = tete.head_speed_mps(twin), {}
    for i in range(720):
        a = 2 * math.pi * i / 720
        n = Vec2(math.cos(a), math.sin(a))
        out = tete.strike(photo["recu"], n, tete.head_velocity(twin, n, u))
        if out is None or out.length() < 1e-9:
            continue
        k = round(math.degrees(math.atan2(out.y, out.x)) / STEP) * STEP % 360
        best[k] = max(best.get(k, 0.0), out.length())
    return best


def landing(p, ang, d):
    """Point de chute, ou de sortie du terrain ; (point, sorti, part du trajet)."""
    dx, dy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    lim = d
    for v, c, hi in ((dx, p.x, 105.0), (dy, p.y, 68.0)):
        if abs(v) > 1e-9:
            lim = min(lim, max(0.0, ((hi if v > 0 else 0.0) - c) / v))
    return Vec2(p.x + dx * lim, p.y + dy * lim), lim < d


def case(me, players, point, t):
    ours = min(time_to_reach_s(p, point) for p in players if p.team == me.team and p.name != me.name and p.poste != "GK")
    theirs = min(time_to_reach_s(p, point) for p in players if p.team != me.team and p.poste != "GK")
    if ours <= t and theirs <= t:
        return 1
    return 0 if ours < theirs else 2


def analyse(r):
    ph = r["photo"]
    me = next(p for p in ph["joueurs"] if p.name == ph["joueur"])
    foes = [p for p in ph["joueurs"] if p.team != me.team]
    v30 = launch_speed_mps(30.0)
    t30 = freinage.travel_time_s(30.0, v30, 0.1, airborne=True)
    now = case(me, ph["joueurs"], landing(me.position, 0 if me.team == "home" else 180, 30.0)[0], t30)
    opts = []
    sp = speeds(ph, me) if ph["tete"] else None
    for ang in range(0, 360, STEP):
        if sp is not None:
            v = sp.get(ang, 0.0) / math.sqrt(2)
            if v < 1.0:
                continue
            t = hauteur.time_to_ground(ph["z"], v)
            d = freinage.distance_after(v, t, airborne=True)
        else:
            t, d = t30, 30.0
        point, out = landing(me.position, ang, d)
        blocked = not ph["tete"] and launch_blocked(me, point, foes)
        opts.append((ang, point, out, None if out else case(me, ph["joueurs"], point, t), blocked, d))
    return {"r": {k: v for k, v in r.items() if k != "photo"}, "me": me, "cas": now, "opts": opts, "tete": ph["tete"]}


def choose(a, table):
    me, best = a["me"], None
    for ang, point, out, c, blocked, d in a["opts"]:
        keep = 0.0 if out else table[c]
        val = option_value(me, None, keep, danger(point, me.team), point)
        if blocked:
            val = (1 - LAUNCH_BLOCK_PROBABILITY) * val + LAUNCH_BLOCK_PROBABILITY * option_value(me, None, 0.0, 0.0, me.position)
        if best is None or val > best[0]:
            best = (val, ang, point, out, c, d)
    return best


def report(rows, label, table):
    got = [(a, choose(a, table)) for a in rows]
    axis = [(a, b) for a, b in got if abs(a["me"].position.y - 34) <= 9.16]
    fwd = [abs(((b[1] - (0 if a["me"].team == "home" else 180) + 180) % 360) - 180) for a, b in got]
    side = [(b[2].y - a["me"].position.y) * (1 if a["me"].position.y >= 34 else -1) for a, b in got]
    print(f"  {label} : dans l'axe {100 * sum(abs(b[2].y - 34) <= 9.16 for _, b in axis) / len(axis):.1f} % (n = {len(axis)}) ; "
          f"écart vers sa touche {statistics.mean(side):.1f} m ; touche {100 * sum(b[3] and 0.01 < b[2].x < 104.99 for _, b in got) / len(got):.1f} % ; "
          f"distance {statistics.mean(b[5] for _, b in got):.1f} m ; angle médian {statistics.median(fwd):.0f}° ; plus de 30° "
          f"{100 * sum(f > 30 for f in fwd) / len(fwd):.0f} % ; vers l'arrière {100 * sum(f > 90 for f in fwd) / len(fwd):.0f} % ; "
          f"cas {[sum(b[4] == c for _, b in got) for c in (0, 1, 2)]}")


if __name__ == "__main__":
    with open(sys.argv[1], "rb") as f:
        ms = pickle.load(f)
    rows = [r for m in ms for r in m["clear"]]
    with ProcessPoolExecutor(16) as pool:
        got = list(pool.map(analyse, rows, chunksize=8))
    live = [a for a in got if a["r"]["fin"]["q"] != "arrêt" and a["r"]["fin"]["dt"] > 0.3]
    table = []
    for c in (0, 1, 2):
        k = [a["r"]["fin"]["nous"] for a in live if a["cas"] == c]
        table.append(sum(k) / max(1, len(k)))
        print("table L1, cas", ("coéquipier premier", "les deux à temps", "adversaire premier")[c],
              f": repris par son équipe {100 * table[-1]:.1f} % (n = {len(k)})")
    for name, head in (("tête", True), ("pied", False)):
        own35 = [a for a in got if a["tete"] == head and a["r"]["x"] <= 35]
        print(f"{name}, 35 m (n = {len(own35)})")
        report(own35, "L0 (0,4)", (0.4, 0.4, 0.4))
        report(own35, "L1 (table)", table)
