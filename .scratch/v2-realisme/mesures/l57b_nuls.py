"""L57b : relevé des dégagements de la tête à vitesse nulle (anomalie A1 de l'expert) : ballon reçu, élan, orientation.

Rejoue seulement les matchs où la sonde « après » en compte ; lecture seule, aucun tirage. Usage : l57b_nuls.py RELEVE.json
"""
import json
import math
import random
import sys
from concurrent.futures import ProcessPoolExecutor

import l57_sonde as s


def play(i):
    m, rows, real = s.match, [], s.match.header_clearance_launch

    def wrapped(twin, direction, incoming, z, opponents):
        out = real(twin, direction, incoming, z, opponents)
        sign = direction.x
        rows.append({"match": i, "V": math.hypot(out[0].length(), out[1]), "ballon_avant": incoming.x * sign,
                     "ballon_cote": abs(incoming.y), "elan_avant": twin.velocity.x * sign, "elan_cote": abs(twin.velocity.y),
                     "corps": math.degrees(math.acos(max(-1.0, min(1.0, twin.facing.x * sign / max(twin.facing.length(), 1e-9))))),
                     "cou": twin.neck_share})
        return out
    m.header_clearance_launch = wrapped
    clubs = s.load_clubs(s.CLUBS_PATH, "Ligue 1")
    random.seed(s.AUDIT_SEED + i)
    m.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=90.0)
    return rows


if __name__ == "__main__":
    ms = json.load(open(sys.argv[1], encoding="utf-8"))["matchs"]
    ids = [m["match"] for m in ms if any(r["tete"] and r["v"] == 0.0 for r in m["clear"])]
    with ProcessPoolExecutor(min(18, len(ids))) as pool:
        rows = [r for got in pool.map(play, ids) for r in got]
    print(len(ids), "matchs ;", len(rows), "dégagements de la tête ;", sum(r["V"] < 1e-9 for r in rows), "nuls")
    for r in sorted(rows, key=lambda r: r["V"])[:26]:
        print("V {V:5.2f} | ballon vers l'avant {ballon_avant:6.2f}, de côté {ballon_cote:5.2f} | élan vers l'avant {elan_avant:6.2f}, "
              "de côté {elan_cote:5.2f} | corps à {corps:4.0f}° de l'avant | cou {cou:.2f}".format(**r))
