r"""Trace du déplacement sans ballon, couche par couche (V2, ticket v2-realisme/L112, audit), moteur inchangé.

Lecture seule, à chaque pas de jeu, pour les joueurs de champ de l'équipe sans ballon (situation perçue sans
ballon) : intention (rôle, action, cible, allure, vitesse de cible) par les enveloppes de `scripts.sonde_bloc.Probe`,
attributions de l'équipe (`DefensiveRoles.update`), erreur de Positioning et point tenu du bloc (`Bloc.errors`,
`Bloc.holds`), phase du ballon (tenu, passe en vol, libre, arrêté). Chaque événement est rapporté à la couche qui l'a
précédé dans le même pas :
- changement de rôle : situation perçue changée ; phase du ballon changée ; attribution de l'équipe changée (rôle
  attribué gagné, perdu ou changé : marquage, presseur, couverture, compensation, zone, suiveur), avec, pour le
  marquage, l'attaquant entré ou sorti des 25 m du but (`DANGER_M`), ou resté dans les 25 m mais marqué ou non par
  l'équipe (candidats, couverture), ou repris par un autre marqueur ; tête tournée
  (intention gardée) ; sinon règle locale du cerveau (rayon de chasse, sortie du bloc, lecture de passe) ;
  allers-retours (rôle quitté repris en 2 s ou moins) par cause ;
- saut de cible d'un pas (plus de 1 m, même rôle) : nouveau tirage de l'erreur de Positioning, point tenu ré-ancré,
  situation changée, cible attribuée déplacée (marquage, couverture, presseur), sinon autre ;
- arrêt (vitesse sous 0,5 m/s, puis départ au-dessus de 1 m/s) : rôle et action, et ce qui le précède : arrivé à sa
  cible (à 1 m), « tenir sa place », changement de rôle ou saut de cible dans la dernière demi-seconde, sinon autre ;
- écart cible-place (rôle replacement, « se replacer ») : distance cible-place, part due à l'erreur de Positioning
  (sa norme) et au point tenu.
Une trace détaillée (chaque pas) est gardée pour quelques joueurs sur quelques minutes, pour lecture.

Usage (PC) :
  relevé : .venv\Scripts\python.exe -m scripts.sonde_trace_sans_ballon 100 --processus 19 --json f.json
  analyse : .venv\Scripts\python.exe -m scripts.sonde_trace_sans_ballon --analyse f.json
  trace : .venv\Scripts\python.exe -m scripts.sonde_trace_sans_ballon --trace f.json"""

from __future__ import annotations

import argparse
import json
import random
import statistics
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts.graines_validation import check_series
from scripts.mesure_conduite_surface import _print
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint
from scripts.sonde_bloc import Probe as BlocProbe
from v2engine import bloc as bloc_module
from v2engine import defense as defense_module
from v2engine import match
from v2engine.situation import DEFENSE_PLACEE, TRANSITION_DEFENSIVE

WITHOUT_BALL = (DEFENSE_PLACEE, TRANSITION_DEFENSIVE)
REVERSAL_S = 2.0
JUMP_M = 1.0
ARRIVED_M = 1.0
STOP_MPS, START_MPS = 0.5, 1.0
RECENT_S = 0.5
TRACE_PLAYERS = 4  # joueurs tracés pas à pas (match 0 seulement)
TRACE_FROM_S, TRACE_TO_S = 600.0, 780.0  # trois minutes de jeu
SECONDS_PER_MATCH = 95.0
PARALLEL_EFFICIENCY = 0.65


def _phase(ball) -> str:
    if ball.restart is not None:
        return "arrêté"
    if ball.holder is not None:
        return "tenu"
    return "passe" if ball.receiver is not None else "libre"


class Probe(BlocProbe):
    def __init__(self) -> None:
        super().__init__()
        self.intentions: dict = {}
        self.scan_kept: set[str] = set()
        self.defense = None
        self.assigned: dict[str, tuple[str, str]] = {}  # joueur -> (rôle attribué, attaquant ou porteur)
        self.prev_assigned: dict[str, tuple[str, str]] = {}
        self.dangerous: set[str] = set()
        self.marked: set[str] = set()
        self.prev_marked: set[str] = set()
        self.prev_dangerous: set[str] = set()
        self.last: dict[str, dict] = {}  # joueur -> état du pas précédent
        self.left: dict[str, tuple[str, float]] = {}
        self.role_causes: Counter = Counter()
        self.reversal_causes: Counter = Counter()
        self.role_pairs_by_cause: Counter = Counter()
        self.jump_causes: Counter = Counter()
        self.stop_causes: Counter = Counter()
        self.stop_roles: Counter = Counter()
        self.gaps: list[tuple[float, float, int]] = []  # (cible-place, erreur de Positioning, point tenu)
        self.player_s = 0.0
        self.prev_phase: str | None = None
        self.phase_changed = False
        self.last_t: float | None = None
        self.trace: list = []
        self.traced: list[str] = []
        self.next_gap = 0.0
        self.prev_ball = None

    def think(self, real):
        probe = self

        def keep(player, ball, players, minute, runs, situation=None, bloc=None, defense=None, transition=None,
                 previous=None, scanning=False):
            intention = real(player, ball, players, minute, runs, situation, bloc, defense, transition, previous,
                             scanning)
            probe.intentions[player.name] = intention
            if scanning and previous is not None and intention is previous:
                probe.scan_kept.add(player.name)
            else:
                probe.scan_kept.discard(player.name)
            return intention
        return super().think(keep)

    def defense_update(self, real):
        probe = self

        def wrapped(self, players, ball, *args, **kwargs):
            out = real(self, players, ball, *args, **kwargs)
            probe.defense = self
            probe.prev_assigned, probe.assigned = probe.assigned, {
                name: (a.role, a.mate) for name, a in self.assignments.items()}
            probe.prev_dangerous = probe.dangerous
            probe.prev_marked = probe.marked
            probe.marked = {a.mate for a in self.assignments.values() if a.role == defense_module.MARQUAGE}
            # dangereux au sens de `DefensiveRoles.update` : à `DANGER_M` ou moins du but de l'équipe sans ballon
            carrier = ball.holder or ball.receiver
            owner = next((p for p in players if p.name == carrier), None)
            if owner is None:
                probe.dangerous = set()
            else:
                goal = defense_module.own_goal("away" if owner.team == "home" else "home")
                probe.dangerous = {p.name for p in players if p.team == owner.team and p.name != owner.name
                                   and p.poste != "GK" and p.position.distance_to(goal) <= defense_module.DANGER_M}
            return out
        return wrapped

    def __call__(self, now_s: float, players, ball, scoring_team) -> None:
        super().__call__(now_s, players, ball, scoring_team)
        if self.bloc is None:
            return
        dt = 0.0 if self.last_t is None else now_s - self.last_t
        self.last_t = now_s
        phase = _phase(ball)
        self.phase_changed = self.prev_phase is not None and phase != self.prev_phase
        self.prev_phase = phase
        field = [p for p in players if p.poste != "GK"]
        if not self.traced and now_s >= TRACE_FROM_S:
            self.traced = sorted(p.name for p in field)[::5][:TRACE_PLAYERS]
        for p in field:
            intention = self.intentions.get(p.name)
            if intention is None or intention.situation not in WITHOUT_BALL:
                self.last.pop(p.name, None)
                continue
            self.player_s += dt
            self._player(p, intention, now_s, ball)
        self.prev_ball = (ball.position, now_s)
        if now_s + 1e-9 >= self.next_gap:
            self.next_gap = now_s + 0.5
            self._gaps(field, ball, now_s)

    def _player(self, p, intention, now_s, ball) -> None:
        errors = self.bloc.errors.get(p.name)
        hold = self.bloc.holds.get(p.name)
        speed = p.velocity.length()
        state = {"role": intention.role, "action": intention.action, "situation": intention.situation,
                 "target": intention.target, "error": errors[1] if errors else None,
                 "hold": hold[1] if hold else None, "moving": None, "role_t": now_s, "jump_t": -1e9}
        before = self.last.get(p.name)
        if before is None:
            state["moving"] = speed >= START_MPS
            self.last[p.name] = state
            return
        cause_role = None
        if intention.role != before["role"]:
            cause_role = self._role_cause(p.name, intention, before)
            self.role_causes[cause_role] += 1
            self.role_pairs_by_cause[(cause_role, before["role"], intention.role)] += 1
            back = self.left.get(p.name)
            if back is not None and back[0] == intention.role and now_s - back[1] <= REVERSAL_S + 1e-9:
                self.reversal_causes[cause_role] += 1
            self.left[p.name] = (before["role"], now_s)
            state["role_t"] = now_s
        else:
            state["role_t"] = before["role_t"]
            jump = intention.target.distance_to(before["target"])
            if jump > JUMP_M:
                self.jump_causes[self._jump_cause(p, intention, before, state, ball, now_s)] += 1
                state["jump_t"] = now_s
        if state["jump_t"] < 0.0:
            state["jump_t"] = before["jump_t"]
        moving = before["moving"]
        if moving and speed < STOP_MPS:
            moving = False
            self.stop_roles[(intention.role, intention.action)] += 1
            self.stop_causes[self._stop_cause(p, intention, state, now_s)] += 1
        elif not moving and speed > START_MPS:
            moving = True
        state["moving"] = moving
        self.last[p.name] = state
        if p.name in self.traced and TRACE_FROM_S <= now_s <= TRACE_TO_S:
            self.trace.append((round(now_s, 1), p.name, intention.role, intention.action, intention.situation,
                               round(intention.target.x, 1), round(intention.target.y, 1),
                               round(intention.intensity, 2), round(p.position.x, 1), round(p.position.y, 1),
                               round(speed, 2), cause_role or ""))

    def _role_cause(self, name, intention, before) -> str:
        if name in self.scan_kept:
            return "tête tournée (intention gardée)"
        if intention.situation != before["situation"]:
            return "situation perçue changée"
        if self.phase_changed:
            return f"ballon : {self.prev_phase}"
        now, was = self.assigned.get(name), self.prev_assigned.get(name)
        if now != was:
            if now is not None and was is not None and now[0] == was[0]:
                return f"attribution : {now[0]}, autre adversaire"
            for role, mate in (x for x in (now, was) if x is not None):
                if role == defense_module.MARQUAGE and ((mate in self.dangerous) != (mate in self.prev_dangerous)):
                    return "attribution : marquage, attaquant entré ou sorti des 25 m"
            for role, mate in (x for x in (now, was) if x is not None):
                if role == defense_module.MARQUAGE and ((mate in self.marked) != (mate in self.prev_marked)):
                    return "attribution : marquage, attaquant (non) marqué par l'équipe, dans les 25 m"
            if now is not None and now[0] == defense_module.MARQUAGE:
                return "attribution : marquage gagné"
            if was is not None and was[0] == defense_module.MARQUAGE:
                return "attribution : marquage perdu"
            return f"attribution : {(now or was)[0]} {'gagné' if now else 'perdu'}"
        return f"règle locale : {before['role']} → {intention.role}"

    def _jump_cause(self, p, intention, before, state, ball, now_s) -> str:
        if intention.situation != before["situation"]:
            return "situation perçue changée"
        if state["error"] is not None and before["error"] is not None and state["error"] != before["error"]:
            return "nouveau tirage de l'erreur de Positioning"
        if intention.role in (defense_module.MARQUAGE, defense_module.COUVERTURE, defense_module.PRESSEUR):
            return f"cible attribuée déplacée ({intention.role})"
        if state["hold"] is not None and before["hold"] is not None and state["hold"].distance_to(before["hold"]) > 1e-6:
            return "point tenu ré-ancré"
        if intention.action != before["action"]:
            return f"action : {before['action']} → {intention.action}"
        if self.phase_changed:
            return f"ballon : {self.prev_phase}"
        if self.prev_ball is not None:  # la place elle-même a sauté : ballon déplacé, ou hauteur de ligne
            jump = intention.target.distance_to(before["target"])
            here = self.bloc.reference(p, ball.position, intention.situation, now_s)
            same_line = self.bloc.reference(p, self.prev_ball[0], intention.situation, now_s)
            before_line = self.bloc.reference(p, self.prev_ball[0], intention.situation, self.prev_ball[1])
            if here.distance_to(same_line) >= 0.5 * jump:
                return f"place déplacée par le ballon ({intention.action})"
            if same_line.distance_to(before_line) >= 0.5 * jump:
                return f"place : hauteur de ligne ({intention.action})"
        return f"autre ({intention.action})"

    def _stop_cause(self, p, intention, state, now_s) -> str:
        if intention.action == "tenir sa place":
            return "tenir sa place"
        if now_s - state["role_t"] <= RECENT_S + 1e-9:
            return "changement de rôle récent"
        if now_s - state["jump_t"] <= RECENT_S + 1e-9:
            return "saut de cible récent"
        if p.position.distance_to(intention.target) <= ARRIVED_M:
            return "arrivé à sa cible"
        return "autre"

    def _gaps(self, field, ball, now_s) -> None:
        for p in field:
            intention = self.intentions.get(p.name)
            if intention is None or intention.role != "replacement" or intention.action != "se replacer" \
                    or intention.situation not in WITHOUT_BALL:
                continue
            place = self.bloc.reference(p, ball.position, intention.situation, now_s)
            error = self.bloc.errors.get(p.name)
            self.gaps.append((round(intention.target.distance_to(place), 2),
                              round(error[0].length(), 2) if error else 0.0, int(p.name in self.bloc.holds)))

    def result(self) -> dict:
        return {"secondes": round(self.player_s, 1),
                "rôles par cause": dict(self.role_causes),
                "allers-retours par cause": dict(self.reversal_causes),
                "paires par cause": {"|".join(k): v for k, v in self.role_pairs_by_cause.items()},
                "sauts de cible par cause": dict(self.jump_causes),
                "arrêts par cause": dict(self.stop_causes),
                "arrêts par rôle": {"|".join(k): v for k, v in self.stop_roles.items()},
                "écarts": self.gaps, "trace": self.trace}


def play(i: int, duration_minutes: float = 90.0) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    real_think, real_update = match.think, bloc_module.Bloc.update
    real_defense = defense_module.DefensiveRoles.update
    match.think = probe.think(real_think)
    bloc_module.Bloc.update = probe.bloc_update(real_update)
    defense_module.DefensiveRoles.update = probe.defense_update(real_defense)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes, observer=probe)
    finally:
        match.think, bloc_module.Bloc.update = real_think, real_update
        defense_module.DefensiveRoles.update = real_defense
    out = {"match": i, "affiche": f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}",
           "empreinte": fingerprint(trace), **probe.result()}
    if i != 0:
        out["trace"] = []
    del trace
    return out


def _share(counter: Counter, minutes: float) -> dict:
    total = sum(counter.values()) or 1
    return {k: f"{v / total:.1%} ({v / minutes:.2f}/min)" for k, v in counter.most_common()}


def analyse(results: list[dict]) -> dict:
    out: dict = {"matchs": len(results)}
    minutes = sum(m["secondes"] for m in results) / 60.0 or 1.0
    out["minutes-joueur sans ballon"] = round(minutes)
    for key, label in (("rôles par cause", "changements de rôle, par cause (part, par joueur et par minute)"),
                       ("allers-retours par cause", "allers-retours en 2 s, par cause"),
                       ("sauts de cible par cause", "sauts de cible de plus de 1 m en un pas, même rôle, par cause"),
                       ("arrêts par cause", "arrêts, par ce qui les précède"),
                       ("arrêts par rôle", "arrêts, par rôle et action")):
        total = Counter()
        for m in results:
            total.update(m[key])
        out[label] = _share(total, minutes)
    pairs = Counter()
    for m in results:
        pairs.update(m["paires par cause"])
    out["changements de rôle les plus fréquents (cause | rôle quitté | rôle pris)"] = {
        k: v for k, v in pairs.most_common(15)}
    gaps = [g for m in results for g in m["écarts"]]
    if gaps:
        out["écart cible-place en replacement (m)"] = {
            "relevés": len(gaps), "moyenne": round(statistics.fmean(g[0] for g in gaps), 2),
            "erreur de Positioning (norme moyenne)": round(statistics.fmean(g[1] for g in gaps), 2),
            "part avec point tenu": f"{sum(g[2] for g in gaps) / len(gaps):.1%}",
            "moyenne sans point tenu": round(statistics.fmean([g[0] for g in gaps if not g[2]] or [0.0]), 2),
            "moyenne avec point tenu": round(statistics.fmean([g[0] for g in gaps if g[2]] or [0.0]), 2)}
    return out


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
    parser.add_argument("--trace")
    args = parser.parse_args(argv)
    if args.analyse:
        _print(analyse(_load(args.analyse)))
        return
    if args.trace:
        for row in next((m["trace"] for m in _load(args.trace) if m["trace"]), []):
            print(*row, sep="\t")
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
