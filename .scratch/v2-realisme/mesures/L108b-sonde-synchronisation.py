r"""Sonde du ticket L108b (critère visuel du propriétaire : plus de départ groupé robotique). Sur 12 matchs, trace
complète : un « départ » = un joueur de champ en repli ou en replacement dont l'intensité visée monte de plus de 0,1 d'un
pas au suivant. Compte les départs, et la part de ceux qui se font au même pas qu'au moins 2 coéquipiers (3 joueurs ou
plus à la fois). Lancer depuis la racine de la copie à mesurer :
`C:\simulafoot\.venv\Scripts\python.exe C:\simulafoot\.scratch\v2-realisme\mesures\L108b-sonde-synchronisation.py`."""
import random
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, ".")
ROLES = ("repli", "replacement")


def one(i):
    from v2engine import match
    from scripts.mesure_passes_contrees import AUDIT_SEED, CLUBS_PATH, load_clubs

    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    random.seed(AUDIT_SEED + i)
    trace = match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=90.0,
                                 record_every=1)
    c = Counter()
    before = {}
    for tick in trace.ticks:
        starts = Counter()
        now = {}
        for p in tick.players:
            it = p.intention
            if it is None or p.poste == "GK":
                continue
            now[p.name] = (it.role, it.intensity)
            q = before.get(p.name)
            if it.role in ROLES and q is not None and q[0] in ROLES and it.intensity - q[1] > 0.1:
                starts[p.team] += 1
        for team, n in starts.items():
            c["départs"] += n
            c["départs groupés (3 ou plus au même pas)"] += n if n >= 3 else 0
            c["pas avec 3 départs ou plus"] += n >= 3
        before = now
    return c


if __name__ == "__main__":
    total = Counter()
    with ProcessPoolExecutor(12) as pool:
        for c in pool.map(one, range(12)):
            total.update(c)
    n = 12
    print(f"départs au sprint par match : {total['départs'] / n:.1f}")
    print(f"départs groupés (3 joueurs ou plus d'une équipe au même pas) par match : "
          f"{total['départs groupés (3 ou plus au même pas)'] / n:.1f} "
          f"({total['départs groupés (3 ou plus au même pas)'] / max(1, total['départs']):.1%} des départs)")
    print(f"pas avec 3 départs ou plus par match : {total['pas avec 3 départs ou plus'] / n:.1f}")
