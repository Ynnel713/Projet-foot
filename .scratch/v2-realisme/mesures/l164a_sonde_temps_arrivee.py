r"""Sonde du `L164a` (diagnostic, mesure seule ; contrat DEC-207, écrit à la fiche avant la série).

Enveloppes sans tirage (l'original est appelé une fois, son résultat rendu tel quel ; les variantes sont calculées à part) :
- `match.pass_readers` : par adversaire du couloir (`READING_LANE_M`), filtre « y être avant le ballon » sous quatre
  variantes : V0 actuelle (distance / vitesse de pointe contre avancée / vitesse constante du ballon), VJ joueur réel
  (`movement.time_to_reach_s`), VB ballon freiné (`freinage.travel_time_s`), VJB les deux ;
- `anticipation.meeting_point` (lu par `receiving_point`) : point recalculé sur la même grille avec `time_to_reach_s` ;
- `anticipation.aerial_attack` et `jeu_aerien.aerial_attack` : `on_time` et point recalculés avec `time_to_reach_s` ;
- `occasion.reach_probability` (instrument, lecture seule) : recalculée avec `_arrival_s` sur `time_to_reach_s` ;
- `defense.time_to_reach_s` et `reception.time_to_reach_s` (appelants du `L163`) : échantillon pour H2 seulement.
Référence physique (échantillon déterministe, un appel sur N) : avance d'une copie du joueur par `movement.step` vers le
point prolongé de 40 m, jusqu'au franchissement du plan perpendiculaire au point (ou moins que son rayon), instant
interpolé dans le pas.

Usage (PC, à la racine) :
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l164a_sonde_temps_arrivee.py 100 --processus 18 \
      --json .scratch\v2-realisme\mesures\L164a-sonde-100.json \
      --empreintes .scratch\v2-realisme\mesures\L152-apres-sonde-100.json
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l164a_sonde_temps_arrivee.py --autotest"""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
sys.path.insert(1, os.path.abspath(os.path.join(HERE, "..", "..", "..", "src")))

import scripts.processus  # noqa: E402,F401  (en premier : un seul fil de calcul numérique, L159)

import argparse  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import random  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from dataclasses import replace  # noqa: E402

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import anticipation, defense, freinage, hauteur, jeu_aerien, match, movement, occasion, reception  # noqa: E402
from v2engine.anticipation import ARRIVAL_EPSILON_S, AERIAL_SAMPLE_S, READING_LANE_M  # noqa: E402
from v2engine.condition import effective_rating  # noqa: E402
from v2engine.geometry import Vec2  # noqa: E402
from v2engine.movement import max_speed_mps, time_to_reach_s  # noqa: E402
from v2engine.geometry import clamp_to_pitch  # noqa: E402
from v2engine.portee import first_reachable_s, player_ceiling_m  # noqa: E402

TICK = match.TICK_SECONDS
EXTEND_M = 40.0  # prolongement de la cible de la référence : la loi d'arrivée ne freine pas au point
REF_HORIZON_S = 8.0
AWAY_MPS = 1.0  # H2 : composante de vitesse qui s'éloigne du point (seuil d'instrument, DEC-207)
LATERAL_MPS = 1.0  # H2 : vitesse latérale (seuil d'instrument, même valeur)
SAMPLE_EVERY = {"lecture": 1, "rencontre": 100, "aerien": 1, "defense": 500, "reception": 50}  # échantillon de la référence
# (correction d'instrument avant la série, après l'essai de 2 matchs : volume ; points de rencontre et occasions agrégés)
OCC_BINS = (0.0, 0.01, 0.05, 0.1, 0.2, 0.5, 1.01)  # classes de chance de toucher (rapportées seulement)


# --- référence physique ------------------------------------------------------------------------------------------------

def reference_s(player, point: Vec2) -> float | None:
    """Temps pour que `player` atteigne `point` en courant par `movement.step` vers le point prolongé (`EXTEND_M`)."""
    to_point = point - player.position
    d = to_point.length()
    if d < 1e-9:
        return 0.0
    u = to_point * (1.0 / d)
    target = point + u * EXTEND_M
    state, t = player, 0.0
    prev_s = -d  # avancée signée le long de u, relative au point (négative avant le plan)
    while t < REF_HORIZON_S:
        state = movement.step(state, TICK, target, 0.0)
        t += TICK
        rel = state.position - point
        s = rel.x * u.x + rel.y * u.y
        if s >= 0.0:
            return t - TICK + TICK * (-prev_s) / (s - prev_s) if s > prev_s else t
        if rel.length() <= player.radius_m:
            return t
        prev_s = s
    return None


def kinematics(player, point: Vec2) -> tuple[float, float]:
    """(composante de vitesse qui s'éloigne du point, vitesse latérale), en m/s."""
    to_point = point - player.position
    d = to_point.length()
    if d < 1e-9:
        return 0.0, 0.0
    u = to_point * (1.0 / d)
    v = player.velocity
    along = v.x * u.x + v.y * u.y
    return max(0.0, -along), abs(v.x * u.y - v.y * u.x)


def _bin(p: float) -> int:
    return next(k for k in range(len(OCC_BINS) - 1) if p < OCC_BINS[k + 1])


def band(d: float) -> str:
    return "<5" if d < 5.0 else ("5-15" if d <= 15.0 else ">15")


class Probe:
    def __init__(self, i: int):
        self.i = i
        self.calls = {k: 0 for k in SAMPLE_EVERY}
        self.lecture = []  # (bande, v0, vj, vb, vjb, lecteur réel)
        self.rencontre = {}  # bande de la distance initiale -> [appels, déplacés > 1 m, somme des écarts]
        self.aerien = []  # (on_time actuel, on_time réel, écart des points)
        self.occasion = {"n": 0, "somme_actuelle": 0.0, "somme_reelle": 0.0, "ecart_005": 0, "classes": {}}
        self.ref = []  # (lecteur, bande, estimation actuelle, time_to_reach_s, référence, éloignement, latéral)
        self.in_wrapper = False

    def _sample(self, kind: str) -> bool:
        self.calls[kind] += 1
        return self.calls[kind] % SAMPLE_EVERY[kind] == 0

    def _ref(self, kind, player, point, current):
        r = reference_s(player, point)
        away, lat = kinematics(player, point)
        self.ref.append((kind, band(player.position.distance_to(point)), current, time_to_reach_s(player, point), r,
                         away, lat))

    # pass_readers -----------------------------------------------------------------------------------------------------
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
                dist = o.position.distance_to(point)
                if dist > READING_LANE_M:
                    continue
                vmax = max_speed_mps(effective_rating(o, "Pace"))
                t_const = along / speed
                tb = freinage.travel_time_s(along, speed) if along > 0.0 else 0.0
                t_brake = math.inf if tb is None else tb
                est, real_t = dist / vmax, time_to_reach_s(o, point)
                v0, vj = not (est > t_const), not (real_t > t_const)
                vb, vjb = not (est > t_brake), not (real_t > t_brake)
                self.lecture.append((band(dist), v0, vj, vb, vjb, o.name in out))
                if self._sample("lecture"):
                    self._ref("lecture", o, point, est)
            return out
        return pass_readers

    # meeting_point ----------------------------------------------------------------------------------------------------
    def meeting(self, real):
        def meeting_point(player, ball_position, ball_velocity):
            out = real(player, ball_position, ball_velocity)
            horizon = freinage.time_to_slow(ball_velocity.length(), 0.0)
            t, alt = 0.0, None
            while t < horizon:
                point = freinage.position_after(ball_position, ball_velocity, t)
                if time_to_reach_s(player, point) <= t:
                    alt = clamp_to_pitch(point)
                    break
                t += 0.1
            if alt is None:
                alt = clamp_to_pitch(freinage.stop_position(ball_position, ball_velocity))
            gap = out.distance_to(alt)
            row = self.rencontre.setdefault(band(player.position.distance_to(ball_position)), [0, 0, 0.0])
            row[0] += 1
            row[1] += gap > 1.0
            row[2] += gap
            if self._sample("rencontre"):
                est = player.position.distance_to(out) / max_speed_mps(effective_rating(player, "Pace"))
                self._ref("rencontre", player, out, est)
            return out
        return meeting_point

    # aerial_attack ----------------------------------------------------------------------------------------------------
    def aerial(self, real):
        def aerial_attack(player, position, velocity, z, vz, ceiling=None):
            out = real(player, position, velocity, z, vz, ceiling)
            if self.in_wrapper:
                return out
            alt = _aerial_real(player, position, velocity, z, vz, ceiling)
            self.aerien.append((out.on_time, alt[1], out.point.distance_to(alt[0])))
            if self._sample("aerien"):
                self._ref("aerien", player, out.point, out.arrival_s)
            return out
        return aerial_attack

    # occasion (instrument) --------------------------------------------------------------------------------------------
    def reach(self, real):
        def reach_probability(player, ball, opponents):
            out = real(player, ball, opponents)
            saved = occasion._arrival_s
            occasion._arrival_s = _arrival_real
            try:
                alt = real(player, ball, opponents)
            finally:
                occasion._arrival_s = saved
            occ = self.occasion
            occ["n"] += 1
            occ["somme_actuelle"] += out[0]
            occ["somme_reelle"] += alt[0]
            occ["ecart_005"] += abs(out[0] - alt[0]) > 0.05
            key = f"{_bin(out[0])}->{_bin(alt[0])}"
            occ["classes"][key] = occ["classes"].get(key, 0) + 1
            return out
        return reach_probability

    # appelants du L163 (H2) -------------------------------------------------------------------------------------------
    def l163(self, kind):
        def tts(state, point, delay_s=0.0):
            out = time_to_reach_s(state, point, delay_s)
            if delay_s == 0.0 and self._sample(kind):
                self._ref(kind, state, point, out)
            return out
        return tts


def _aerial_real(player, position, velocity, z, vz, ceiling):
    """`anticipation.aerial_attack` avec l'arrivée par `time_to_reach_s` : (point, on_time)."""
    flight = hauteur.time_to_ground(z, vz)
    speed, direction = velocity.length(), velocity.normalized()
    ceiling = player_ceiling_m(player) if ceiling is None else ceiling

    def at(t):
        return position + direction * freinage.distance_after(speed, t, airborne=True)

    times = [i * AERIAL_SAMPLE_S for i in range(int(flight / AERIAL_SAMPLE_S) + 1)]
    back_under = first_reachable_s(z, vz, ceiling, 0.0, flight)
    times = sorted(set(times + ([back_under] if back_under is not None else []) + [flight]))
    for t in times:
        if hauteur.height_at(z, vz, t)[0] > ceiling:
            continue
        point = at(t)
        if time_to_reach_s(player, point) <= t + ARRIVAL_EPSILON_S:
            return clamp_to_pitch(point), True
    return clamp_to_pitch(at(flight)), False


def _arrival_real(player, point):
    """`occasion._arrival_s` sur `time_to_reach_s` : temps pour arriver à `TOUCH_M` du point."""
    to_point = point - player.position
    d = to_point.length()
    if d <= occasion.TOUCH_M:
        return 0.0
    return time_to_reach_s(player, point - to_point * (occasion.TOUCH_M / d))


TARGETS = [(match, "pass_readers", "readers"), (anticipation, "meeting_point", "meeting"),
           (anticipation, "aerial_attack", "aerial"), (jeu_aerien, "aerial_attack", "aerial"),
           (occasion, "reach_probability", "reach")]


def play(i: int) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe(i)
    saved = [(mod, name, getattr(mod, name)) for mod, name, _ in TARGETS]
    saved += [(defense, "time_to_reach_s", defense.time_to_reach_s), (reception, "time_to_reach_s", reception.time_to_reach_s)]
    for mod, name, wrap in TARGETS:
        setattr(mod, name, getattr(probe, wrap)(getattr(mod, name)))
    defense.time_to_reach_s = probe.l163("defense")
    reception.time_to_reach_s = probe.l163("reception")
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=90.0)
    finally:
        for mod, name, fn in saved:
            setattr(mod, name, fn)
    return {"match": i, "empreinte": fingerprint(trace), "appels": probe.calls, "lecture": probe.lecture,
            "rencontre": probe.rencontre, "aerien": probe.aerien, "occasion": probe.occasion, "ref": probe.ref}


# --- autotest ----------------------------------------------------------------------------------------------------------

def autotest() -> int:
    from v2engine.condition import PlayerCondition  # noqa: F401
    base = movement.PlayerState(name="t", team="A", poste="DC", position=Vec2(0.0, 0.0), velocity=Vec2(0.0, 0.0),
                                pace=70.0, acceleration=70.0, stamina=70.0, home_target=Vec2(0.0, 0.0))
    fails = 0
    print("distance  arrêté: tts / réf  |  lancé vers (6 m/s): tts / réf  |  lancé à l'opposé (6 m/s): tts / réf")
    for d in (2.0, 5.0, 10.0, 20.0, 30.0):
        p = Vec2(d, 0.0)
        still = (time_to_reach_s(base, p), reference_s(base, p))
        fwd_state = replace(base, velocity=Vec2(6.0, 0.0), facing=Vec2(1.0, 0.0))
        back_state = replace(base, velocity=Vec2(-6.0, 0.0), facing=Vec2(-1.0, 0.0))
        fwd = (time_to_reach_s(fwd_state, p), reference_s(fwd_state, p))
        back = (time_to_reach_s(back_state, p), reference_s(back_state, p))
        print(f"{d:5.0f} m   {still[0]:.3f} / {still[1]:.3f}   |   {fwd[0]:.3f} / {fwd[1]:.3f}   |   "
              f"{back[0]:.3f} / {back[1]:.3f}")
        if still[1] is None or abs(still[0] - still[1]) > 0.05:
            print(f"  ÉCHEC : arrêté à {d} m, écart {None if still[1] is None else still[0] - still[1]}")
            fails += 1
        if back[1] is None or back[1] <= back[0]:
            print(f"  ÉCHEC : lancé à l'opposé à {d} m, la référence n'est pas plus lente")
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
        same = sum(1 for m in results if ref.get(m["match"]) == m["empreinte"])
        print(f"empreintes identiques à la référence : {same} sur {len(results)}")
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump({"matchs": results}, f)


if __name__ == "__main__":
    main()
