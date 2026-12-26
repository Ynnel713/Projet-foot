r"""Sonde du ticket L108a : appels DÉCIDÉS par les joueurs (intention « se démarquer », rôle appel), quelle que soit leur
vitesse, par match : nombre de débuts d'appel, part des appels dans le dos (raison ou plongée), temps passé en appel,
vitesse moyenne pendant l'appel. Le banc (`v2_indicators`) ne compte un appel qu'au-dessus de 15 km/h : un appel plus
lent n'y est plus vu. Lancer depuis la racine de la copie à mesurer :
`<racine>\.venv\Scripts\python.exe C:\simulafoot\.scratch\v2-realisme\mesures\L108a-sonde-appels.py`."""
import random
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, ".")


def one(i):
    from v2engine import match
    from scripts.mesure_passes_contrees import AUDIT_SEED, CLUBS_PATH, load_clubs

    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    random.seed(AUDIT_SEED + i)
    trace = match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=90.0,
                                 record_every=1)
    c = Counter()
    calling = set()
    previous = None
    for tick in trace.ticks:
        now = set()
        before = {p.name: p for p in previous.players} if previous is not None else {}
        dt = (tick.minute - previous.minute) * 60.0 if previous is not None else 0.0
        for p in tick.players:
            it = p.intention
            if it is None or it.action != "se démarquer":
                continue
            now.add(p.name)
            if p.name not in calling:
                c["appels décidés"] += 1
            q = before.get(p.name)
            if q is not None and 0.0 < dt < 0.5:
                c["temps en appel (s)"] += dt
                c["distance en appel (m)"] += p.position.distance_to(q.position)
        calling = now
        previous = tick
    return c


if __name__ == "__main__":
    total = Counter()
    with ProcessPoolExecutor(12) as pool:
        for c in pool.map(one, range(12)):
            total.update(c)
    n = 12
    print(f"appels décidés par match : {total['appels décidés'] / n:.1f}")
    print(f"temps en appel par match (min, tous joueurs) : {total['temps en appel (s)'] / n / 60.0:.1f}")
    print(f"vitesse moyenne en appel (km/h) : {3.6 * total['distance en appel (m)'] / max(1.0, total['temps en appel (s)']):.1f}")
