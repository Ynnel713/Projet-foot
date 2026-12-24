r"""Sonde H2 du `L164a` (DEC-208, correction d'instrument écrite à la fiche avant exécution ; second et dernier instrument).

Mêmes appels et même échantillonnage que `l164a_sonde_temps_arrivee.py` (mêmes enveloppes, mêmes compteurs, pas
`SAMPLE_EVERY`), sans les variantes de H1. Pour chaque appel échantillonné : ancienne référence (plan perpendiculaire),
nouvelle référence (cible ré-visée à chaque pas, arrêt à `radius_m` du point, plafond max(tts + 3 s, 8 s) « non
atteint »), `time_to_reach_s`, éloignement et vitesse latérale.

Usage (PC, à la racine) :
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l164a_sonde_h2.py 100 --processus 18 \
      --json .scratch\v2-realisme\mesures\L164a-h2-100.json --empreintes .scratch\v2-realisme\mesures\L152-apres-sonde-100.json
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l164a_sonde_h2.py --autotest"""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import l164a_sonde_temps_arrivee as S  # noqa: E402  (importe scripts.processus en premier)

import argparse  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import random  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from dataclasses import replace  # noqa: E402

from v2engine import anticipation, defense, freinage, jeu_aerien, match, movement, reception  # noqa: E402
from v2engine.geometry import Vec2  # noqa: E402
from v2engine.movement import time_to_reach_s  # noqa: E402

FLOOR_S = 8.0
EXTRA_S = 3.0


def reference2_s(player, point: Vec2, dt: float = S.TICK) -> tuple[float, bool]:
    """Nouvelle référence (DEC-208) : (temps, atteint). Cible ré-visée à chaque pas à 40 m au-delà du point sur la
    droite position courante -> point ; arrêt au plus proche passage dans le pas s'il est à `radius_m` ou moins du point (précision avant la série) ; plafond max(tts + 3 s, 8 s)."""
    r = player.radius_m
    d = player.position.distance_to(point)
    if d <= r:
        return 0.0, True
    cap = max(time_to_reach_s(player, point) + EXTRA_S, FLOOR_S)
    state, t = player, 0.0
    while t < cap:
        to_point = point - state.position
        n = to_point.length()
        u = to_point * (1.0 / n) if n > 1e-9 else Vec2(1.0, 0.0)
        p0 = state.position
        state = movement.step(state, dt, point + u * S.EXTEND_M, 0.0)
        seg = state.position - p0
        L2 = seg.x * seg.x + seg.y * seg.y
        lam = 0.0 if L2 < 1e-18 else max(0.0, min(1.0, ((point.x - p0.x) * seg.x + (point.y - p0.y) * seg.y) / L2))
        closest = p0 + seg * lam
        if closest.distance_to(point) <= r:  # plus proche passage du pas dans le rayon : instant de ce passage
            return t + lam * dt, True
        t += dt
    return cap, False


class Probe:
    def __init__(self, i):
        self.calls = {k: 0 for k in S.SAMPLE_EVERY}
        self.rows = []  # (lecteur, bande, tts, ancienne réf., nouvelle réf., atteint, éloignement, latéral)

    def _sample(self, kind):
        self.calls[kind] += 1
        return self.calls[kind] % S.SAMPLE_EVERY[kind] == 0

    def _ref(self, kind, player, point):
        new, ok = reference2_s(player, point)
        away, lat = S.kinematics(player, point)
        self.rows.append((kind, S.band(player.position.distance_to(point)), time_to_reach_s(player, point),
                          S.reference_s(player, point), new, ok, away, lat))

    def readers(self, real):
        def pass_readers(start, velocity, aim, opponents):
            out = real(start, velocity, aim, opponents)
            path = aim - start
            length, speed = path.length(), velocity.length()
            if length < 1e-9 or speed < 1e-9:
                return out
            direction = path * (1.0 / length)
            for o in opponents:
                rel = o.position - start
                along = min(length, max(0.0, rel.x * direction.x + rel.y * direction.y))
                point = start + direction * along
                if o.position.distance_to(point) > S.READING_LANE_M:
                    continue
                if self._sample("lecture"):
                    self._ref("lecture", o, point)
            return out
        return pass_readers

    def meeting(self, real):
        def meeting_point(player, ball_position, ball_velocity):
            out = real(player, ball_position, ball_velocity)
            if self._sample("rencontre"):
                self._ref("rencontre", player, out)
            return out
        return meeting_point

    def aerial(self, real):
        def aerial_attack(player, position, velocity, z, vz, ceiling=None):
            out = real(player, position, velocity, z, vz, ceiling)
            if self._sample("aerien"):
                self._ref("aerien", player, out.point)
            return out
        return aerial_attack

    def l163(self, kind):
        def tts(state, point, delay_s=0.0):
            out = time_to_reach_s(state, point, delay_s)
            if delay_s == 0.0 and self._sample(kind):
                self._ref(kind, state, point)
            return out
        return tts


TARGETS = [(match, "pass_readers", "readers"), (anticipation, "meeting_point", "meeting"),
           (anticipation, "aerial_attack", "aerial"), (jeu_aerien, "aerial_attack", "aerial")]


def play(i: int) -> dict:
    clubs = S.load_clubs(S.CLUBS_PATH, "Ligue 1")
    probe = Probe(i)
    saved = [(mod, name, getattr(mod, name)) for mod, name, _ in TARGETS]
    saved += [(defense, "time_to_reach_s", defense.time_to_reach_s), (reception, "time_to_reach_s", reception.time_to_reach_s)]
    for mod, name, wrap in TARGETS:
        setattr(mod, name, getattr(probe, wrap)(getattr(mod, name)))
    defense.time_to_reach_s = probe.l163("defense")
    reception.time_to_reach_s = probe.l163("reception")
    try:
        random.seed(S.AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=90.0)
    finally:
        for mod, name, fn in saved:
            setattr(mod, name, fn)
    return {"match": i, "empreinte": S.fingerprint(trace), "appels": probe.calls, "ref": probe.rows}


def autotest() -> int:
    base = movement.PlayerState(name="t", team="A", poste="DC", position=Vec2(0.0, 0.0), velocity=Vec2(0.0, 0.0),
                                pace=70.0, acceleration=70.0, stamina=70.0, home_target=Vec2(0.0, 0.0))
    fails = 0
    print("distance | arrêté : ancienne / nouvelle | latéral 3 m/s : tts / nouvelle | opposé 6 m/s : tts / nouvelle")
    for d in (2.0, 5.0, 10.0, 20.0, 30.0):
        p = Vec2(d, 0.0)
        old, (new, ok) = S.reference_s(base, p), reference2_s(base, p)
        lat = replace(base, velocity=Vec2(0.0, 3.0), facing=Vec2(0.0, 1.0))
        opp = replace(base, velocity=Vec2(-6.0, 0.0), facing=Vec2(-1.0, 0.0))
        lt, (ln, lok) = time_to_reach_s(lat, p), reference2_s(lat, p)
        ot, (on, ook) = time_to_reach_s(opp, p), reference2_s(opp, p)
        print(f"{d:5.0f} m | {old:.3f} / {new:.3f} | {lt:.3f} / {ln:.3f} | {ot:.3f} / {on:.3f}")
        if not ok or abs(old - new) > 0.05:
            print(f"  ÉCHEC arrêté {d} m")
            fails += 1
        if not lok or ln <= lt:
            print(f"  ÉCHEC latéral {d} m")
            fails += 1
        if not ook or on <= ot:
            print(f"  ÉCHEC opposé {d} m")
            fails += 1
    print("autotest :", "OK" if fails == 0 else f"{fails} échec(s)")
    return fails


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("matchs", type=int, nargs="?", default=0)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--json")
    parser.add_argument("--empreintes")
    parser.add_argument("--autotest", action="store_true")
    args = parser.parse_args()
    if args.autotest:
        sys.exit(1 if autotest() else 0)
    jobs = list(range(args.debut, args.debut + args.matchs))
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=max(1, min(args.processus, len(jobs)))) as pool:
        results = list(pool.map(play, jobs))
    print(f"{len(results)} matchs en {time.time() - t0:.0f} s")
    if args.empreintes:
        with open(args.empreintes, encoding="utf-8") as f:
            data = json.load(f)
        ref = {m["match"]: m["empreinte"] for m in (data["matchs"] if isinstance(data, dict) else data)}
        print(f"empreintes identiques à la référence : {sum(1 for m in results if ref.get(m['match']) == m['empreinte'])}"
              f" sur {len(results)}")
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump({"matchs": results}, f)


if __name__ == "__main__":
    main()
