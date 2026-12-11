r"""L119c : exposition au comptage des figés (hors moteur, lecture seule).

Pour chaque joueur de champ, relevé toutes les 0,5 s (même place et même immobilité que `scripts.sonde_bloc`) :
- temps passé immobile (moins de 1 m/s) depuis 3 s ou plus : la fenêtre où un départ de la place le fait compter figé ;
- vitesse médiane dans cette fenêtre (arrêt net ou suivi lent) ;
- sauts de place (3 m ou plus en 0,5 s), et part de ces sauts qui tombent dans la fenêtre.
Hypothèse testée : le `L119` (suivi lent et continu de la place) allonge la fenêtre, pas le nombre de sauts.

Usage, depuis la racine de la copie du moteur à mesurer (le moteur est lu dans le dossier courant) :
  C:\simulafoot\.venv\Scripts\python.exe C:\simulafoot\.scratch\v2-realisme\mesures\L119c-exposition.py 20 19"""

from __future__ import annotations

import os
import random
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.getcwd())

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED  # noqa: E402
from scripts.sonde_bloc import FROZEN_S, FROZEN_SPEED_MPS, SAMPLE_S, Probe  # noqa: E402
from v2engine import bloc as bloc_module  # noqa: E402
from v2engine import match  # noqa: E402

JUMP_M = 3.0


class Exposure(Probe):
    def __init__(self) -> None:
        super().__init__()
        self.since: dict[str, float] = {}
        self.prev: dict[str, float] = {}
        self.window_s = 0.0
        self.window_speeds: list[float] = []
        self.jumps = 0
        self.jumps_in_window = 0

    def _sample(self, now_s, field, ball) -> None:
        super()._sample(now_s, field, ball)
        for p in field:
            situation = self.intent.get(p.name, (None,) * 4)[3]
            if situation is None:
                continue
            d = p.position.distance_to(self._place(p, ball, now_s, situation))
            speed = p.velocity.length()
            still = speed < FROZEN_SPEED_MPS
            in_window = still and p.name in self.since and now_s - self.since[p.name] >= FROZEN_S - 1e-9
            if in_window:
                self.window_s += SAMPLE_S
                self.window_speeds.append(round(speed, 2))
            prev = self.prev.get(p.name)
            if prev is not None and d - prev >= JUMP_M:
                self.jumps += 1
                self.jumps_in_window += in_window
            self.prev[p.name] = d
            if still:
                self.since.setdefault(p.name, now_s)
            else:
                self.since.pop(p.name, None)


def play(i: int) -> tuple:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Exposure()
    real_think, real_update = match.think, bloc_module.Bloc.update
    match.think = probe.think(real_think)
    bloc_module.Bloc.update = probe.bloc_update(real_update)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        match.simulate_match(home, away, duration_minutes=90.0, observer=probe)
    finally:
        match.think, bloc_module.Bloc.update = real_think, real_update
    return (probe.window_s, probe.jumps, probe.jumps_in_window, sum(probe.frozen.values()),
            statistics.median(probe.window_speeds) if probe.window_speeds else 0.0,
            sum(s < 0.2 for s in probe.window_speeds) / max(len(probe.window_speeds), 1))


def main() -> None:
    n, workers = int(sys.argv[1]), int(sys.argv[2])
    with ProcessPoolExecutor(workers) as pool:
        rows = list(pool.map(play, range(n)))
    print(f"moteur lu dans {os.getcwd()}, {n} matchs (graines 0 à {n - 1})")
    print(f"fenêtre (immobile depuis 3 s ou plus), par match : {statistics.fmean(r[0] for r in rows) / 60:.1f} min-joueur")
    print(f"vitesse médiane dans la fenêtre : {statistics.fmean(r[4] for r in rows):.2f} m/s ; "
          f"part sous 0,2 m/s : {statistics.fmean(r[5] for r in rows):.0%}")
    print(f"sauts de place (3 m ou plus en 0,5 s), par match : {statistics.fmean(r[1] for r in rows):.1f}")
    print(f"dont dans la fenêtre : {statistics.fmean(r[2] for r in rows):.1f} "
          f"({sum(r[2] for r in rows) / max(sum(r[1] for r in rows), 1):.1%})")
    print(f"figés de la sonde du bloc, par match : {statistics.fmean(r[3] for r in rows):.1f}")


if __name__ == "__main__":
    main()
