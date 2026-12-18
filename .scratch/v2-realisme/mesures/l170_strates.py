"""Sonde de décomposition du ticket v2-realisme/L170 (DEC-126, mesure seule, aucun fichier de `v2engine/`).

M1 : compacité autour du ballon et couverture du presseur, relevées aux échantillons du banc (`Collector._geometry`,
mêmes fonctions `local_compactness` et `pressing_cover`), découpées par strate : pressing d'équipe de l'équipe qui défend
actif ou non (base : `trigger_until` dans le futur ; L170 : `pressing_since`) × situation de l'équipe qui défend ×
moitié du ballon (propre ou adverse, vue de l'équipe qui défend).
M2 (moteur à sortie par condition) : pas où un pressing d'équipe reste ouvert après la mise à jour des rôles alors que
le ballon était déjà mort au début de cette mise à jour.
M3 (idem) : écart temps d'arrivée - vol de la passe des courses perdues, tranches de 0,25 s.

Lancement depuis la racine de la copie à mesurer (le moteur est importé depuis le dossier courant) :
    C:\\simulafoot\\.venv\\Scripts\\python.exe C:\\simulafoot\\.scratch\\v2-realisme\\mesures\\l170_strates.py 100 --processus 18 --json SORTIE
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.getcwd())  # le moteur de la copie courante, pas celui du dossier de la sonde

import scripts.processus  # noqa: E402,F401  (en premier : un seul fil de calcul numérique, ticket L159)

import argparse  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import time  # noqa: E402
from collections import Counter, defaultdict  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

from scripts import measure_v2  # noqa: E402
from scripts.v2_indicators import Collector, local_compactness, outfield, pressing_cover  # noqa: E402
from v2engine import defense as defense_module  # noqa: E402
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2  # noqa: E402

STATE: dict = {}
_PATCHED = False


def _reset() -> None:
    STATE.update(defense=None, m2=0, m2_steps=0, m3=Counter(), races=0,
                 rec={"compacité": defaultdict(lambda: [0.0, 0]), "couverture": defaultdict(lambda: [0.0, 0])})


def _patch() -> None:
    global _PATCHED
    if _PATCHED:
        return
    _PATCHED = True
    cls = defense_module.DefensiveRoles
    real_update = cls.update

    def update(self, players, ball, *args, **kwargs):
        STATE["defense"] = self
        dead = ball.restart is not None
        result = real_update(self, players, ball, *args, **kwargs)
        if dead and hasattr(self, "pressing_since"):
            STATE["m2_steps"] += 1
            STATE["m2"] += bool(self.pressing_since)
        return result

    cls.update = update

    if hasattr(defense_module, "wins_follow_race"):
        real_race = defense_module.wins_follow_race
        from v2engine.freinage import travel_time_s
        from v2engine.possession import launch_speed_mps

        def race(follower, receiver, holder):
            won = real_race(follower, receiver, holder)
            STATE["races"] += 1
            if not won:
                pass_m = holder.position.distance_to(receiver.position)
                flight = travel_time_s(pass_m, launch_speed_mps(pass_m))
                spot = defense_module._goal_side(receiver.position, holder.position,
                                                 defense_module.marking_distance_m(follower))
                margin = defense_module.arrival_time_s(follower, spot) - flight
                STATE["m3"][min(40, math.floor(margin / 0.25))] += 1
            return won

        defense_module.wins_follow_race = race

    real_geometry = Collector._geometry

    def geometry(self, now_s, players, ball, by_name):
        real_geometry(self, now_s, players, ball, by_name)
        d = STATE["defense"]
        if self.team is None or d is None:
            return
        dfd = "away" if self.team == "home" else "home"
        if hasattr(d, "pressing_since"):
            active = dfd in d.pressing_since
        else:
            active = d.trigger_until.get(dfd, 0.0) > now_s
        own = ball.position.x < PITCH_LENGTH_M / 2.0 if dfd == "home" else ball.position.x > PITCH_LENGTH_M / 2.0
        key = f"{'pressing' if active else 'sans pressing'} | {self.situations.current[dfd]} | " \
              f"{'moitié propre' if own else 'moitié adverse'}"
        defenders = outfield(players, dfd)
        cell = STATE["rec"]["compacité"][key]
        cell[0] += local_compactness(ball.position, defenders)
        cell[1] += 1
        holder = by_name.get(ball.holder) if ball.holder else None
        if holder is not None:
            goal = Vec2(0.0 if dfd == "home" else PITCH_LENGTH_M, PITCH_WIDTH_M / 2.0)
            cover = pressing_cover(holder, defenders, goal)
            if cover is not None:
                cell = STATE["rec"]["couverture"][key]
                cell[0] += 1.0 if cover else 0.0
                cell[1] += 1

    Collector._geometry = geometry


def one_match(i: int) -> dict:
    _patch()
    _reset()
    measure_v2.run(1, start=i)
    return {"match": i, "strates": {k: dict(v) for k, v in STATE["rec"].items()},
            "M2 pas de jeu arrêté au début de la mise à jour": STATE["m2_steps"],
            "M2 pressing encore ouvert": STATE["m2"],
            "M3 courses jouées": STATE["races"],
            "M3 courses perdues par tranche de 0,25 s": {str(k): v for k, v in sorted(STATE["m3"].items())}}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--json", required=True)
    args = parser.parse_args()
    started = time.perf_counter()
    indices = list(range(args.debut, args.debut + args.matchs))
    print(f"{args.matchs} matchs, {args.processus} processus, moteur de {os.getcwd()}", flush=True)
    with ProcessPoolExecutor(max_workers=args.processus) as pool:
        results = list(pool.map(one_match, indices))
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False)
    print(f"terminé en {(time.perf_counter() - started) / 60:.1f} min -> {args.json}", flush=True)


if __name__ == "__main__":
    main()
