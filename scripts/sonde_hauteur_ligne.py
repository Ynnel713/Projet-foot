r"""Sauts de la hauteur de la dernière ligne sans ballon (V2, ticket v2-realisme/L120), moteur inchangé.

Lecture seule : `Bloc.update` est enveloppé ; après chaque mise à jour, la hauteur de ligne de chaque équipe est
décomposée avec les mêmes termes que le moteur (`bloc.py`, `Bloc.update`) :
- terme du ballon (hauteur de base plus décalage du bloc avec le ballon) ;
- terme de pression (± `PRESSURE_STEP_M` selon que le porteur adverse est pressé ou libre ; pendant une passe adverse
  en vol, la lecture du passeur tenue depuis le `L51b`, 0 avant ; 0 sinon : ballon libre ou porteur de l'équipe) ;
- plafond de l'attaquant le plus avancé (tel que le défenseur le plus bas le perçoit), ou du ballon s'il est plus près du
  but (`BALL_CAP`, borne du ticket v2-realisme/L191, ajoutée ici au L196), s'il s'applique.
La décomposition est vérifiée contre la ligne du moteur (écarts comptés).

Relevés, équipe sans ballon (porteur adverse, ou ballon en vol ou libre), jeu en cours :
- sauts de ligne de plus de 0,5 m en un pas (part des pas, par minute) et leur cause : ballon, pression (dont pression
  qui retombe à 0 ou revient au début et à la fin d'une passe), plafond (autre attaquant, plafond qui s'applique ou
  cesse, même attaquant déplacé) ;
- effet visible : retournements en profondeur des défenseurs de la dernière ligne sans ballon (vitesse en longueur
  au-dessus de 1 m/s, de signe opposé en 1 s ou moins), par joueur et par minute.

Usage (PC) :
  relevé : .venv\Scripts\python.exe -m scripts.sonde_hauteur_ligne 100 --processus 19 --json f.json
  analyse : .venv\Scripts\python.exe -m scripts.sonde_hauteur_ligne --analyse f.json
  comparaison : .venv\Scripts\python.exe -m scripts.sonde_hauteur_ligne --comparer avant.json apres.json"""

from __future__ import annotations

import argparse
import json
import random
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)
from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts.graines_validation import check_series
from scripts.mesure_conduite_surface import _print
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint
from v2engine import bloc as bloc_module
from v2engine import match
from v2engine.movement import reachable_speed_mps
from v2engine.offside import TRAP_DEPTH_M

JUMP_M = 0.5  # saut de ligne en un pas (L112)
BIG_JUMP_M = 2.0  # saut franc : 20 m/s, au-delà de tout déplacement du ballon au sol ou d'un attaquant
REVERSAL_MPS, REVERSAL_S = 1.0, 1.0  # retournement : vitesse en longueur au-dessus de 1 m/s, sens opposé en 1 s
CHECK_M = 1e-6
SECONDS_PER_MATCH = 95.0
PARALLEL_EFFICIENCY = 0.65
BALL_CAP = "ballon"  # nom du plafond quand c'est le ballon qui borne la ligne (ticket v2-realisme/L191)


def ball_term(team: str, ball_x: float, ball_y: float = 34.0) -> float:
    """Terme du ballon de `Bloc.update` : hauteur de la ligne sans ballon, porteur ni pressé ni libre, sans plafond."""
    return bloc_module.LINE_HEIGHT_M + (bloc_module._progress(team, ball_x) - bloc_module._CENTER.x) * bloc_module.BLOCK_SHIFT[0] \
        + bloc_module.LINE_TOUCHLINE_M * abs(ball_y - bloc_module._CENTER.y) / bloc_module._CENTER.y


def _sign(team: str) -> float:
    return 1.0 if team == "home" else -1.0


def components(bloc, team, players, ball, now_s, memory):
    """(ballon, pression, plafond, plafond appliqué, attaquant le plus avancé ou `BALL_CAP`, état du porteur), mêmes termes que
    `Bloc.update`, ou None si l'équipe n'a pas de ligne."""
    progress = bloc_module._progress
    own = [p for p in players if p.team == team and p.poste != "GK"]
    rivals = [p for p in players if p.team != team and p.poste != "GK"]
    if not own or not rivals:
        return None
    holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
    base = ball_term(team, ball.position.x, ball.position.y)
    press = 0.0
    state = "sans porteur adverse"
    receiver = next((p for p in players if p.name == ball.receiver), None) if ball.receiver else None
    if holder is not None and holder.team != team:
        state = "porteur adverse"
    elif holder is None and receiver is not None and receiver.team != team and ball.last_pass_team == receiver.team:
        state = "passe adverse"
    if hasattr(bloc, "pressure"):  # variante essayée au L120 (terme gardé dans le moteur), retirée : relevés d'essai
        press = bloc.pressure.get(team, 0.0)
    elif state == "porteur adverse":  # porteur adverse : lu sur lui
        gap = min(p.position.distance_to(holder.position) for p in own)
        free = min(max((gap - bloc_module.PRESSED_M) / (bloc_module.FREE_M - bloc_module.PRESSED_M), 0.0), 1.0)
        press = bloc_module.PRESSURE_STEP_M * (1.0 - 2.0 * free)
    elif state == "passe adverse":  # ticket v2-realisme/L51b : lecture du passeur tenue pendant le vol (0 avant le L51b)
        press = getattr(bloc, "release_pressure", {}).get(team, 0.0)
    if memory is None:
        deepest = max(rivals, key=lambda p: -progress(team, p.position.x))
        deepest_x = deepest.position.x
    else:
        anchor = min(own, key=lambda p: progress(team, p.position.x))
        where = {p.name: memory.perceived_position(anchor, p.name, now_s).x for p in rivals}
        deepest = max(rivals, key=lambda p: -progress(team, where[p.name]))
        deepest_x = where[deepest.name]
    back = min(progress(team, p.home_target.x) for p in own)
    slowest = min(reachable_speed_mps(p) for p in own if progress(team, p.home_target.x) <= back + 1.0)
    gain = max(0.0, 1.0 - slowest / reachable_speed_mps(deepest)) * bloc_module.CUSHION_RUN_M
    cap = progress(team, deepest_x) + TRAP_DEPTH_M - gain
    name, ball_cap = deepest.name, progress(team, ball.position.x)
    if ball_cap < cap:  # ticket v2-realisme/L191 : la ligne ne se tient jamais plus loin de son but que le ballon
        name, cap = BALL_CAP, ball_cap
    return base, press, cap, cap < base + press, name, state


def cause(before, after) -> str:
    """Cause d'un saut de ligne entre deux décompositions."""
    b_base, b_press, b_cap, b_bind, b_name, b_state = before
    a_base, a_press, a_cap, a_bind, a_name, a_state = after
    if b_bind or a_bind:
        if b_bind != a_bind:
            return "plafond : s'applique ou cesse"
        if b_name != a_name:
            return "plafond : passe de l'attaquant au ballon" if BALL_CAP in (b_name, a_name) else "plafond : autre attaquant"
        if a_name == BALL_CAP:
            return "plafond : ballon déplacé"
        return "plafond : même attaquant déplacé"
    if abs(a_press - b_press) >= abs(a_base - b_base):
        if b_state != a_state:
            return "pression : passe (porteur adverse perdu ou retrouvé)"
        return "pression : porteur pressé ou libéré"
    return "ballon"


class Probe:
    def __init__(self) -> None:
        self.bloc = None
        self.memory = None
        self.parts: dict[str, tuple] = {}  # équipe -> décomposition au pas précédent
        self.lines: dict[str, float] = {}  # équipe -> ligne au pas précédent
        self.steps = 0
        self.jumps: Counter = Counter()
        self.big: Counter = Counter()
        self.amplitude: Counter = Counter()  # somme des sauts (m) par cause
        self.mismatch = 0
        self.without_ball_s = 0.0
        self.last_t: float | None = None
        self.longitudinal: dict[str, tuple[int, float]] = {}  # défenseur -> (sens, instant)
        self.reversals = 0
        self.last_line_s = 0.0  # temps-joueur des défenseurs de la dernière ligne sans ballon

    def bloc_update(self, real):
        probe = self

        def wrapped(self, players, ball, now_s=0.0, memory=None):
            probe.bloc = self
            out = real(self, players, ball, now_s, memory)
            probe._after_update(self, players, ball, now_s, memory)
            return out
        return wrapped

    def _after_update(self, bloc, players, ball, now_s, memory) -> None:
        live = ball.restart is None and ball.set_piece is None
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        for team in list(bloc.shapes):
            parts = components(bloc, team, players, ball, now_s, memory)
            line = bloc.lines.get(team)
            if parts is None or line is None:
                self.parts.pop(team, None)
                self.lines.pop(team, None)
                continue
            base, press, cap, _, _, _ = parts
            if abs(max(min(base + press, cap), bloc_module._DEPTH_MARGIN_M) - line) > CHECK_M:
                self.mismatch += 1
            without = holder is None or holder.team != team
            if live and without and team in self.lines:
                self.steps += 1
                jump = abs(line - self.lines[team])
                if jump > JUMP_M:
                    why = cause(self.parts[team], parts)
                    self.jumps[why] += 1
                    self.amplitude[why] += jump
                    if jump > BIG_JUMP_M:
                        self.big[why] += 1
            self.parts[team] = parts
            self.lines[team] = line

    def __call__(self, now_s: float, players, ball, scoring_team) -> None:
        dt = 0.0 if self.last_t is None else now_s - self.last_t
        self.last_t = now_s
        if self.bloc is None:
            return
        live = ball.restart is None and ball.set_piece is None
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        for team in self.bloc.shapes:
            own = [p for p in players if p.team == team and p.poste != "GK"]
            if not own:
                continue
            without = live and (holder is None or holder.team != team)
            back = min(bloc_module._progress(team, p.home_target.x) for p in own)
            for p in own:
                if not without or bloc_module._progress(team, p.home_target.x) > back + 1.0:
                    self.longitudinal.pop(p.name, None)
                    continue
                self.last_line_s += dt
                vx = p.velocity.x * _sign(team)
                if abs(vx) <= REVERSAL_MPS:
                    continue
                sign = 1 if vx > 0 else -1
                before = self.longitudinal.get(p.name)
                if before is not None and before[0] != sign and now_s - before[1] <= REVERSAL_S:
                    self.reversals += 1
                self.longitudinal[p.name] = (sign, now_s)
        if live:
            self.without_ball_s += dt

    def result(self) -> dict:
        return {"pas": self.steps, "sauts": dict(self.jumps), "sauts francs": dict(self.big),
                "amplitude (m)": dict(self.amplitude), "écarts de décomposition": self.mismatch,
                "temps sans ballon (s)": self.without_ball_s, "retournements": self.reversals,
                "temps dernière ligne (s)": self.last_line_s}


def play(i: int, duration_minutes: float = 28.8) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    real_update = bloc_module.Bloc.update
    bloc_module.Bloc.update = probe.bloc_update(real_update)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes, observer=probe)
    finally:
        bloc_module.Bloc.update = real_update
    out = {"match": i, "affiche": f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}",
           "empreinte": fingerprint(trace), **probe.result()}
    del trace
    return out


def analyse(results: list[dict]) -> dict:
    steps = sum(r["pas"] for r in results)
    jumps, big, amplitude = Counter(), Counter(), Counter()
    for r in results:
        jumps.update(r["sauts"])
        big.update(r["sauts francs"])
        amplitude.update(r["amplitude (m)"])
    total = sum(jumps.values())
    minutes = sum(r["pas"] for r in results) * 0.1 / 60.0  # pas d'équipe sans ballon (tick de 0,1 s)
    line_min = sum(r["temps dernière ligne (s)"] for r in results) / 60.0
    out = {
        "matchs": len(results),
        "écarts de décomposition (pas)": sum(r["écarts de décomposition"] for r in results),
        f"sauts de plus de {JUMP_M} m en un pas (part des pas sans ballon)": round(total / steps, 4) if steps else 0.0,
        "sauts par minute d'équipe sans ballon": round(total / minutes, 2) if minutes else 0.0,
        "causes (part des sauts)": {k: round(v / total, 3) for k, v in jumps.most_common()} if total else {},
        "causes (par minute d'équipe sans ballon)": {k: round(v / minutes, 2) for k, v in jumps.most_common()}
        if minutes else {},
        f"sauts francs de plus de {BIG_JUMP_M} m en un pas, par minute d'équipe sans ballon":
            {k: round(v / minutes, 2) for k, v in big.most_common()} if minutes else {},
        "taille moyenne des sauts (m)": {k: round(amplitude[k] / v, 2) for k, v in jumps.most_common()},
        "retournements en profondeur, dernière ligne (par joueur et par minute sans ballon)":
            round(sum(r["retournements"] for r in results) / line_min, 3) if line_min else 0.0,
    }
    return out


def compare(before: list[dict], after: list[dict]) -> dict:
    return {"avant": analyse(before), "après": analyse(after)}


def _load(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)["matchs"]


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=10)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--json")
    parser.add_argument("--analyse")
    parser.add_argument("--comparer", nargs=2)
    args = parser.parse_args(argv)
    if args.analyse:
        _print(analyse(_load(args.analyse)))
        return
    if args.comparer:
        _print(compare(_load(args.comparer[0]), _load(args.comparer[1])))
        return
    check_series(args.debut, args.matchs)
    workers = max(1, min(args.processus, args.matchs))
    expected = args.matchs * SECONDS_PER_MATCH / (1 if workers == 1 else workers * PARALLEL_EFFICIENCY) / 60.0
    print(f"{args.matchs} matchs, {workers} processus : environ {expected:.0f} min", flush=True)
    started = time.perf_counter()
    indices = range(args.debut, args.debut + args.matchs)
    if workers == 1:
        results = [play(i) for i in indices]
    else:
        with ProcessPoolExecutor(workers) as pool:
            results = list(pool.map(play, indices))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump({"matchs": results}, f, ensure_ascii=False)
    out = analyse(results)
    out["durée (min)"] = round((time.perf_counter() - started) / 60.0, 1)
    _print(out)


if __name__ == "__main__":
    main(sys.argv[1:])
