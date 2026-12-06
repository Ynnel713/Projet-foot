"""Empreintes de déterminisme du lot L37 (hors moteur) : trois matchs de 15 min à graine fixée, sha256 des positions,
rôles et raisons des joueurs et du ballon à chaque instant tracé. Deux exécutions doivent donner les mêmes empreintes.

Utilisation (PowerShell, à la racine) : `$env:PYTHONHASHSEED=0; .venv\\Scripts\\python.exe .scratch\\v2-attributs-restants\\mesures\\L37-empreintes.py`."""
import hashlib
import random
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, ".")


def one(i):
    from ligue1sim.clubs import load_clubs
    from scripts.measure_v2 import AUDIT_SEED, CLUBS_PATH, TICK_S
    from v2engine import match

    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    random.seed(AUDIT_SEED + i)
    home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
    trace = match.simulate_match(home, away, duration_minutes=15.0, tick_seconds=TICK_S)
    digest = hashlib.sha256()
    for tick in trace.ticks:
        for p in tick.players:
            reason = p.intention.reason if p.intention is not None else ""
            digest.update(f"{p.name}|{p.position.x:.6f}|{p.position.y:.6f}|{p.role}|{reason}".encode())
        digest.update(f"{tick.ball.position.x:.6f}|{tick.ball.position.y:.6f}|{tick.ball.holder}".encode())
    for b in trace.ball_track:
        digest.update(f"{b.minute:.4f}|{b.position.x:.6f}|{b.holder}|{b.dead}".encode())
    return i, digest.hexdigest()[:16], len(trace.goals)


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as pool:
        runs = list(pool.map(one, [0, 1, 2, 0, 1, 2]))
    for row in runs:
        print(*row)
    first, second = runs[:3], runs[3:]
    print("déterministe" if first == second else "DIFFÉRENT")
