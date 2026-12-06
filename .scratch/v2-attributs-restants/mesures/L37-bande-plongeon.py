r"""Sonde du L37 (avant le code, hors moteur) : tirs cadrés jugés par le gardien sur 38 matchs (graines d'audit) ; part
de ceux qui passent dans la bande 2,72-2,95 m (au bout du plongeon) avec le temps de finir le plongeon, et part de ceux
qui se jouent pendant le plongeon (écart au-delà de la portée debout, après la réaction).

Utilisation (PowerShell, à la racine) : `$env:PYTHONHASHSEED=0; .venv\Scripts\python.exe .scratch\v2-attributs-restants\mesures\L37-bande-plongeon.py`."""
import random
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, ".")
JUDGED = ("but", "capté", "repoussé", "claqué")


def one(i):
    from ligue1sim.clubs import load_clubs
    from scripts.measure_v2 import AUDIT_SEED, CLUBS_PATH, TICK_S
    from v2engine import match

    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    random.seed(AUDIT_SEED + i)
    home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
    trace = match.simulate_match(home, away, duration_minutes=90.0, tick_seconds=TICK_S)
    return [(s.keeper_gap_m, s.keeper_time_s, s.outcome) for s in trace.shots
            if s.keeper_time_s is not None and s.outcome in JUDGED]


if __name__ == "__main__":
    from v2engine.shooting import KEEPER_DIVE_MPS, KEEPER_DIVE_REACH_M, KEEPER_REACTION_S, KEEPER_STANDING_REACH_M
    with ProcessPoolExecutor(19) as pool:
        shots = [s for rows in pool.map(one, range(38)) for s in rows]
    n = len(shots)
    full = KEEPER_REACTION_S + (KEEPER_DIVE_REACH_M - KEEPER_STANDING_REACH_M) / KEEPER_DIVE_MPS
    band = [s for s in shots if 2.72 <= s[0] <= 2.95 and s[1] >= full]
    band_any = [s for s in shots if 2.72 <= s[0] <= 2.95]
    dive = [s for s in shots if s[0] > KEEPER_STANDING_REACH_M and s[1] > KEEPER_REACTION_S]
    contested = [s for s in dive if abs(s[0] - (KEEPER_STANDING_REACH_M + KEEPER_DIVE_MPS * (min(s[1], full) - KEEPER_REACTION_S))) < 0.3]
    print(f"tirs cadrés jugés : {n} (38 matchs)")
    print(f"bande 2,72-2,95 m, plongeon fini (vol >= {full:.2f} s) : {len(band)} ({len(band) / n:.1%}), buts {sum(s[2] == 'but' for s in band)}")
    print(f"bande 2,72-2,95 m, tout temps de vol : {len(band_any)} ({len(band_any) / n:.1%})")
    print(f"pendant le plongeon (écart > portée debout, après la réaction) : {len(dive)} ({len(dive) / n:.1%}), buts {sum(s[2] == 'but' for s in dive)}")
    print(f"dont à moins de 0,3 m du bord de la portée (sensibles à sa vitesse) : {len(contested)} ({len(contested) / n:.1%})")
