r"""Sonde du ticket fatigue (prérequis du L08a) : distance au-dessus de 19,8 km/h par poste, répartie selon le rôle que
le joueur jouait (intention du cerveau), et énergie restante par poste en fin de match. Trace complète (un tick sur un),
vitesse tirée de deux ticks successifs. Aussi : distance totale et course au-dessus de 14,4 km/h (seuil de Bradley 2009),
par rôle et en 0-15 / 75-90. Utilisation : `.venv\Scripts\python.exe .scratch\v2-realisme\mesures\L08a-sonde-charge.py`."""
import random
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, ".")
HSR_MPS = 19.8 / 3.6
HIR_MPS = 14.4 / 3.6  # seuil de la course à haute intensité de Bradley 2009


def one(i):
    from v2engine import match
    from scripts.mesure_passes_contrees import AUDIT_SEED, CLUBS_PATH, load_clubs

    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    random.seed(AUDIT_SEED + i)
    trace = match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=90.0,
                                 record_every=1)
    hsr = defaultdict(float)
    players = defaultdict(set)
    energy = defaultdict(list)
    previous = None
    for tick in trace.ticks:
        if previous is not None:
            dt = (tick.minute - previous.minute) * 60.0
            if 0.0 < dt < 0.5:
                before = {p.name: p for p in previous.players}
                for p in tick.players:
                    q = before.get(p.name)
                    if q is None or p.poste == "GK":
                        continue
                    d = p.position.distance_to(q.position)
                    hsr[(p.poste, "distance")] += d
                    if d / dt > HIR_MPS:
                        hsr[(p.poste, "haute intensité")] += d
                        hsr[(p.poste, "hi " + (q.intention.role if q.intention is not None else "aucun"))] += d
                        first = tick.minute < 15.0
                        last = 75.0 <= tick.minute < 90.0
                        if first or last:
                            hsr[(p.poste, "hi 0-15" if first else "hi 75-90")] += d
                    if d / dt > HSR_MPS:
                        role = q.intention.role if q.intention is not None else "aucun"
                        hsr[(p.poste, role)] += d
                        hsr[(p.poste, "total")] += d
        for p in tick.players:
            if p.poste != "GK":
                players[p.poste].add(p.name)
        previous = tick
    for p in trace.ticks[-1].players:
        energy[p.poste].append(p.energy)
    return dict(hsr), {k: len(v) for k, v in players.items()}, dict(energy)


if __name__ == "__main__":
    hsr, count, energy = defaultdict(float), defaultdict(int), defaultdict(list)
    with ProcessPoolExecutor(12) as pool:
        for h, c, e in pool.map(one, range(12)):
            for k, v in h.items():
                hsr[k] += v
            for k, v in c.items():
                count[k] += v
            for k, v in e.items():
                energy[k] += v
    for poste in sorted(count):
        n = count[poste]
        total = hsr[(poste, "total")] / n
        mean_energy = sum(energy[poste]) / max(1, len(energy[poste]))
        hi = hsr[(poste, "haute intensité")] / n
        print(f"{poste} ({n} joueurs-match) : distance {hsr[(poste, 'distance')] / n:.0f} m, au-dessus de 14,4 km/h {hi:.0f} m "
              f"(0-15 : {hsr[(poste, 'hi 0-15')] / n:.0f} m, 75-90 : {hsr[(poste, 'hi 75-90')] / n:.0f} m), "
              f"au-dessus de 19,8 km/h {total:.0f} m, énergie finale {mean_energy:.2f}")
        his = sorted(((v / n, r[3:]) for (p, r), v in hsr.items() if p == poste and r.startswith("hi ")
                      and r not in ("hi 0-15", "hi 75-90")), reverse=True)
        print("    au-dessus de 14,4 km/h : " + ", ".join(f"{r} {v:.0f} m ({v / hi:.0%})" for v, r in his[:5]))
        roles = sorted(((v / n, r) for (p, r), v in hsr.items() if p == poste and r not in ("total", "distance", "haute intensité")
                        and not r.startswith("hi ")), reverse=True)
        for v, r in roles[:6]:
            print(f"    {r} : {v:.0f} m ({v / total:.0%})")
