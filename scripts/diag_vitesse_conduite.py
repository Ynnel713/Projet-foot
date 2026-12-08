r"""Décomposition de la vitesse de conduite (V2, ticket v2-realisme/04d2) : sans changer le moteur, à chaque pas où le
porteur conduit (même population que l'indicateur `conduite au pied, … : part de la vitesse max` de
`scripts.v2_indicators` : ni réception, ni rotation 07e, ni ballon en main, ni tireur de coup franc), relève sa vitesse
rapportée à sa vitesse max (Pace) et ce qui la limite :

- plafond voulu : part balle au pied (`decision.dribble_speed_factor`, avec la gêne) x fatigue (énergie, sprint) x
  évitement des coéquipiers (intensité réduite) x cap (de côté, à reculons, 07b) ;
- phase du pas : croisière (au moins 95 % du plafond), freinage d'arrivée (la loi d'arrivée vers la cible plafonne sous
  le plafond voulu), montée en vitesse (il accélère, sous le plafond), ralenti (il freine sans être limité par
  l'arrivée : virage, baisse d'intensité) ;
- cible : point de conduite (ballon arrêté, départ), rendez-vous de la touche (ballon qui roule), ballon à rejoindre ;
- temps depuis le début de la possession (départ arrêté après la réception).

Branchements sur `match.think` et `match.step`, sans tirage : mêmes empreintes que sans eux.

Usage (PC) : .venv\Scripts\python.exe -m scripts.diag_vitesse_conduite 20 --processus 19 [--json f.json]"""

from __future__ import annotations

import argparse
import json
import math
import random
import sys
import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts.v2_indicators import CARRY_DRIBBLING_BINS, carry_tranche
from v2engine import match, movement
from v2engine.attributes import player_attribute
from v2engine.condition import effective_rating
from v2engine.decision import dribble_speed_factor
from v2engine.possession import pressure

AUDIT_SEED = 20260923
SINCE_BINS = (0.5, 1.0, 2.0, 4.0)  # temps depuis le début de la possession (s)


def _since_bin(s: float) -> str:
    for b in SINCE_BINS:
        if s < b:
            return f"< {b:g} s"
    return f">= {SINCE_BINS[-1]:g} s"


class Probe:
    def __init__(self, profile: bool = False) -> None:
        self.profile = profile
        self.ctx = None
        self.owner: tuple[str | None, float] = (None, 0.0)
        self.acc: dict[str, list[float]] = defaultdict(lambda: [0, 0.0])  # clé -> [n, somme des parts]

    def add(self, key: str, value: float) -> None:
        cell = self.acc[key]
        cell[0] += 1
        cell[1] += value

    def install(self):
        real_think, real_step = match.think, match.step

        def think(player, ball, players, minute, *args, **kwargs):
            intention = real_think(player, ball, players, minute, *args, **kwargs)
            now = minute * 60.0
            if ball.holder != self.owner[0]:
                self.owner = (ball.holder, now)
            set_piece = getattr(ball, "set_piece", None)
            if (ball.holder == player.name and intention.action == "conduire" and not ball.receiving
                    and not getattr(player, "in_hands", False)
                    and not (ball.pending is not None and ball.pending[0] == player.name)
                    and not (set_piece is not None and set_piece.taker == player.name)):
                gene = pressure(player, [p for p in players if p.team != player.team])
                rolling = intention.target_velocity.length() > 1e-9
                kind = ("rendez-vous de la touche" if rolling and intention.target != ball.position
                        else "ballon à rejoindre" if intention.target == ball.position
                        else "point de conduite")
                self.ctx = (player.name, gene, intention.intensity, kind, now - self.owner[1])
            else:
                self.ctx = None
            return intention

        def step(state, dt, target, minute, speed_factor=1.0, target_velocity=movement.Vec2(0.0, 0.0), **kw):
            new = real_step(state, dt, target, minute, speed_factor, target_velocity, **kw)
            if self.ctx is not None and self.ctx[0] == state.name:
                self.record(state, new, dt, target, speed_factor, target_velocity)
                self.ctx = None
            return new

        match.think, match.step = think, step

        def restore() -> None:
            match.think, match.step = real_think, real_step
        return restore

    def record(self, state, new, dt, target, speed_factor, target_velocity) -> None:
        _, gene, wanted, kind, since = self.ctx
        top = movement.max_speed_mps(state.pace)
        ratio = new.velocity.length() / top
        dribbling = player_attribute(state, "Dribbling")
        free = dribble_speed_factor(state, 0.0)
        tired = movement.sprint_cap_mps(top * movement.energy_factor(state.condition.energy),
                                        state.condition.sprint_energy) / top
        to_target = target - state.position
        distance = to_target.length()
        desired = to_target if distance > 1e-9 else new.velocity
        direction = movement.direction_speed_factor(state.facing, desired) if desired.length() > 1e-9 else 1.0
        cap = tired * speed_factor * direction  # plafond voulu, en part de la vitesse max
        decel = movement.decel_max_mps2(effective_rating(state, "Agility"))
        relative = state.velocity - target_velocity
        closing = max(0.0, (relative.x * to_target.x + relative.y * to_target.y) / distance) if distance > 1e-9 else 0.0
        half = 0.5 * decel * dt
        room = max(0.0, distance - 0.5 * closing * dt)
        stopping = math.sqrt(half * half + 2.0 * decel * room) - half
        arrival = (target_velocity + to_target * (stopping / distance)).length() / top if distance > 1e-9 else 0.0
        speed0, speed1 = state.velocity.length() / top, ratio
        if speed1 >= 0.95 * cap:
            phase = "croisière"
        elif arrival < cap and speed1 >= 0.9 * arrival - 1e-9 or distance <= movement.ARRIVAL_DEADZONE_M:
            phase = "freinage d'arrivée"
        elif speed1 > speed0:
            phase = "montée en vitesse"
        else:
            phase = "ralenti (virage, intensité)"
        tranche = carry_tranche("Dribbling", dribbling, CARRY_DRIBBLING_BINS)
        if self.profile:  # banc de profils : la note forcée (99 ou 11) se lit par `effective_rating`
            tranche = "Dribbling 99" if effective_rating(state, "Dribbling") >= 55.0 else "Dribbling 11"
        gened = "sous gêne" if gene > 0.0 else "sans gêne"
        for group in ("toutes", tranche):
            self.add(f"{group} | part", ratio)
            self.add(f"{group} | part sans adversaire voulue (04d)", free)
            self.add(f"{group} | part balle au pied avec gêne", wanted)
            self.add(f"{group} | intensité après évitement", speed_factor)
            self.add(f"{group} | fatigue (énergie, sprint)", tired)
            self.add(f"{group} | cap (07b)", direction)
            self.add(f"{group} | plafond voulu", cap)
            self.add(f"{group} | distance à la cible (m)", distance)
            self.add(f"{group} | phase {phase}", ratio)
            self.add(f"{group} | cible {kind}", ratio)
            self.add(f"{group} | {gened}", ratio)
            self.add(f"{group} | possession {_since_bin(since)}", ratio)
            self.add(f"{group} | phase {phase} / cible {kind}", ratio)


def play(i: int) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    restore = probe.install()
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away)
    finally:
        restore()
    return {"match": i, "score": f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}",
            "acc": {k: list(v) for k, v in probe.acc.items()}}


def play_profile(i: int) -> dict:
    """Banc de profils (`scripts.measure_v2.run`, profil Dribbling) : Dribbling 99 pour une équipe, 11 pour l'autre,
    chaque affiche jouée deux fois (matchs 2k et 2k + 1), rôles inversés : seul Dribbling diffère entre les deux."""
    from scripts.measure_v2 import run
    probe = Probe(profile=True)
    restore = probe.install()
    try:
        run(1, "Dribbling", start=i)
    finally:
        restore()
    return {"match": i, "score": "profil Dribbling 99 / 11", "acc": {k: list(v) for k, v in probe.acc.items()}}


def paired_gap(results: list[dict]) -> str:
    """Banc de profils : écart par match de la part de la vitesse max (Dribbling 99 - Dribbling 11), moyenne et IC95."""
    gaps = []
    for r in results:
        a, b = r["acc"].get("Dribbling 99 | part"), r["acc"].get("Dribbling 11 | part")
        if a and b and a[0] and b[0]:
            gaps.append(a[1] / a[0] - b[1] / b[0])
    if len(gaps) < 2:
        return "pas assez de matchs"
    mean = sum(gaps) / len(gaps)
    sd = math.sqrt(sum((g - mean) ** 2 for g in gaps) / (len(gaps) - 1))
    half = 1.96 * sd / math.sqrt(len(gaps))
    return f"{mean:+.4f} ± {half:.4f} [{mean - half:+.4f} ; {mean + half:+.4f}] (n = {len(gaps)})"


def report(results: list[dict]) -> dict:
    acc: dict[str, list[float]] = defaultdict(lambda: [0, 0.0])
    for r in results:
        for k, (n, s) in r["acc"].items():
            acc[k][0] += n
            acc[k][1] += s
    out: dict[str, dict[str, str]] = {}
    for k in sorted(acc):
        group, label = k.split(" | ", 1)
        n, s = acc[k]
        total = acc[f"{group} | part"][0]
        share = "" if label in ("part",) or not (label.startswith(("phase", "cible", "sous", "sans", "possession")))\
            else f" ; {n / total:.1%} du temps"
        out.setdefault(group, {})[label] = f"{s / n:.3f} (n = {int(n)}){share}"
    return out


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=10)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--json")
    parser.add_argument("--profil", action="store_true", help="banc de profils Dribbling 99 / 11 (matchs appariés)")
    args = parser.parse_args(argv)
    started = time.perf_counter()
    indices = range(args.debut, args.debut + args.matchs)
    workers = max(1, min(args.processus, args.matchs))
    job = play_profile if args.profil else play
    if workers == 1:
        results = [job(i) for i in indices]
    else:
        with ProcessPoolExecutor(workers) as pool:
            results = list(pool.map(job, indices))
    out = report(results)
    if args.profil:
        out["écart apparié"] = {"part de la vitesse max, Dribbling 99 - 11 (par match)": paired_gap(results)}
    for group, rows in out.items():
        print(f"{group} :")
        for label, value in rows.items():
            print(f"    {label} : {value}")
    print(f"durée : {(time.perf_counter() - started) / 60.0:.1f} min")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump({"série": out, "matchs": [r["score"] for r in results]}, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main(sys.argv[1:])
