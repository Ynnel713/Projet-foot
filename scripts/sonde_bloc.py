r"""Bloc : joueurs décrochés de leur place et bascule à la perte (V2, ticket v2-realisme/L98, diagnostic), moteur inchangé.

Lecture seule. Enveloppes qui rendent le résultat du moteur tel quel : `Bloc.update` (garde l'instance du bloc du match)
et `match.think` (rôle, action, allure et situation perçue décidés par chaque joueur). La place du joueur est
`Bloc.reference` (sa place du bloc sans l'erreur de Positioning, lecture sans tirage), avec la situation qu'il perçoit.

Relevés (joueurs de champ) :
- échantillon toutes les 0,5 s : distance à sa place par poste et par situation, part à plus de 8 m et de 15 m, rôle tenu
  quand il est à plus de 15 m ;
- joueur figé : moins de 1 m/s pendant 3 s ou plus alors que sa place s'éloigne de plus de 5 m, et encore immobile plus
  de 1 s après le départ de sa place (écartée de 2 m depuis le début de son immobilité) : celui qui démarre dans la
  seconde réagit, il n'est pas figé (ticket v2-realisme/L119d, après le diagnostic L119c : l'ancienne définition
  comptait 80 % de démarrages normaux) ;
- à chaque perte dans le jeu (le porteur change d'équipe, hors remise en jeu), pour l'équipe qui perd : délai jusqu'au
  premier rôle défensif (rôle hors des rôles offensifs du cerveau) et jusqu'au premier pas vers sa place (vitesse vers
  elle de plus de 2 m/s), pour les joueurs à plus de 5 m de leur place sans ballon ; dispersion de ces délais dans
  l'équipe ; distance moyenne à la place et joueurs derrière le ballon à + 0, 1, 2, 3, 5 s ; bascule des seuls joueurs
  dont le premier rôle défensif est de revenir (replacement, repli ; ticket v2-realisme/L105 : les marqueurs, presseurs et couvreurs,
  qui ne doivent pas revenir, faisaient l'essentiel de la dispersion de l'autre mesure) : dispersion de la prise de ce
  rôle dans l'équipe (perception) ; et, pour ceux dont la cible visée (erreur de Positioning comprise) est au-delà de
  leur tolérance de Teamwork quand ils le prennent (la loi du L119 leur demande la pleine allure), premier pas de plus
  de 2 m/s vers elle et sa dispersion ; part du temps de décision en replacement, sans ballon, jugé urgent (course
  contre la menace, `ThreatRead.sprinting` ; un pas de décision par pas de cerveau), par poste (ticket v2-realisme/L121a, A3 de l'expert du L105) ;
- coulissement : déplacement en largeur du ballon et du centre de l'équipe qui défend, sur 2 s.

Usage (PC) :
  relevé : .venv\Scripts\python.exe -m scripts.sonde_bloc 100 --processus 19 --json f.json
  analyse : .venv\Scripts\python.exe -m scripts.sonde_bloc --analyse f.json"""

from __future__ import annotations

import argparse
import json
import math
import random
import statistics
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts.graines_validation import check_series
from scripts.mesure_conduite_surface import _print
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint
from v2engine import bloc as bloc_module
from v2engine.bloc import teamwork_tolerance_m
from v2engine import match
from v2engine.cerveau import _OFFENSIVE_ROLES, REPLACEMENT, REPLI
from v2engine.situation import DEFENSE_PLACEE, TRANSITION_DEFENSIVE

WITHOUT_BALL = (DEFENSE_PLACEE, TRANSITION_DEFENSIVE)  # comme la sonde des traces (A2 de l'expert, L121a)

SAMPLE_S = 0.5
FAR_M, VERY_FAR_M = 8.0, 15.0
FROZEN_SPEED_MPS, FROZEN_S, FROZEN_DRIFT_M = 1.0, 3.0, 5.0
FROZEN_LEAVE_M, FROZEN_REACT_S = 2.0, 1.0  # départ de la place, puis délai de réaction toléré (ticket L119d)
LOSS_WINDOW_S = 6.0
LOSS_MARKS_S = (0.0, 1.0, 2.0, 3.0, 5.0)
MOVE_TOWARD_MPS = 2.0
OUT_OF_PLACE_M = 5.0
SHIFT_S = 2.0
SECONDS_PER_MATCH = 90.0
PARALLEL_EFFICIENCY = 0.65
PLACE_TRIGGER_DT = 0.05


def _goal_side(team: str, x: float, ball_x: float) -> bool:
    return x < ball_x if team == "home" else x > ball_x


class Probe:
    def __init__(self) -> None:
        self.bloc = None
        self.intent: dict[str, tuple] = {}  # joueur -> (rôle, action, allure, situation perçue)
        self.target: dict = {}  # joueur -> cible visée (`Intention.target`, ticket L105)
        self.next_sample = 0.0
        self.holder_team: str | None = None
        self.restart_seen = False
        # agrégats
        self.place = defaultdict(lambda: [0, 0.0, 0, 0])  # (poste, situation) -> [n, somme distance, > 8 m, > 15 m]
        self.far_roles: Counter = Counter()  # (situation, rôle, action) à plus de 8 m
        self.frozen: Counter = Counter()  # (poste, rôle) des épisodes figés
        self.still: dict[str, list] = {}  # joueur -> [début, distance à la place au début, compté, départ de la place]
        self.losses: list[dict] = []
        self.open_losses: list[dict] = []
        self.shift: list[tuple[float, float]] = []  # (déplacement du ballon en largeur, du centre de l'équipe) sur 2 s
        self.shift_prev: tuple | None = None
        self.urgent: Counter = Counter()  # poste -> [décisions de replacement, dont jugées urgentes] (ticket L121a)

    # --- enveloppes --------------------------------------------------------------------------------------------------
    def bloc_update(self, real):
        probe = self

        def wrapped(self, *args, **kwargs):
            probe.bloc = self
            return real(self, *args, **kwargs)
        return wrapped

    def think(self, real):
        def wrapped(player, *args, **kwargs):
            intention = real(player, *args, **kwargs)
            self.intent[player.name] = (intention.role, intention.action, round(intention.intensity, 2),
                                        intention.situation)
            self.target[player.name] = intention.target
            if intention.role == REPLACEMENT and args and intention.situation in WITHOUT_BALL:  # part jugée urgente
                # (L121a, A3 de l'expert du L105) ; sans ballon seulement : en possession, jamais urgente (A2, L121a)
                read = args[0].threat_reads.get(player.name)  # args[0] : le ballon
                self.urgent[f"{player.poste}|décisions"] += 1
                self.urgent[f"{player.poste}|urgentes"] += bool(read is not None and read.sprinting)
            return intention
        return wrapped

    def _place(self, player, ball, now_s, situation=None):
        situation = situation or (self.intent.get(player.name, (None,) * 4)[3]) or DEFENSE_PLACEE
        return self.bloc.reference(player, ball.position, situation, now_s)

    # --- observateur -------------------------------------------------------------------------------------------------
    def __call__(self, now_s: float, players, ball, scoring_team) -> None:
        if self.bloc is None:
            return
        field = [p for p in players if p.poste != "GK"]
        live = ball.restart is None and ball.set_piece is None
        holder = next((p for p in players if p.name == ball.holder), None)
        if scoring_team is not None:
            self.holder_team, self.open_losses = None, []
        elif holder is not None:
            if self.holder_team is not None and holder.team != self.holder_team and live and not self.restart_seen:
                self._open_loss(now_s, self.holder_team, field, ball)
            self.holder_team = holder.team
            self.restart_seen = False
        if not live:
            self.restart_seen = True
        if self.open_losses:
            self._follow_losses(now_s, field, ball, holder)
        if now_s + 1e-9 >= self.next_sample:
            self.next_sample = now_s + SAMPLE_S
            self._sample(now_s, field, ball)

    def _sample(self, now_s, field, ball) -> None:
        for p in field:
            role, action, _, situation = self.intent.get(p.name, ("", "", 0.0, None))
            if situation is None:
                continue
            place = self._place(p, ball, now_s, situation)
            d = p.position.distance_to(place)
            cell = self.place[(p.poste, situation)]
            cell[0] += 1
            cell[1] += d
            cell[2] += d > FAR_M
            cell[3] += d > VERY_FAR_M
            if d > FAR_M:
                self.far_roles[(situation, role, action, d > VERY_FAR_M)] += 1
            # figé
            speed = p.velocity.length()
            state = self.still.get(p.name)
            if speed < FROZEN_SPEED_MPS:
                if state is None:
                    self.still[p.name] = [now_s, d, False, None]
                else:
                    if state[3] is None and d - state[1] > FROZEN_LEAVE_M:
                        state[3] = now_s  # sa place est partie : le délai de réaction court
                    if not state[2] and now_s - state[0] >= FROZEN_S - 1e-9 and d - state[1] > FROZEN_DRIFT_M \
                            and state[3] is not None and now_s - state[3] >= FROZEN_REACT_S - 1e-9:
                        state[2] = True
                        self.frozen[(p.poste, role)] += 1
            else:
                self.still.pop(p.name, None)
        # coulissement de l'équipe qui défend
        if self.holder_team is not None:
            defending = "away" if self.holder_team == "home" else "home"
            cy = statistics.fmean(p.position.y for p in field if p.team == defending)
            prev = self.shift_prev
            if prev is not None and prev[0] == defending and now_s - prev[1] >= SHIFT_S - 1e-9:
                self.shift.append((round(ball.position.y - prev[2], 2), round(cy - prev[3], 2)))
                self.shift_prev = (defending, now_s, ball.position.y, cy)
            elif prev is None or prev[0] != defending:
                self.shift_prev = (defending, now_s, ball.position.y, cy)
        else:
            self.shift_prev = None

    def _open_loss(self, now_s, team, field, ball) -> None:
        own = [p for p in field if p.team == team]
        far = {p.name: p.poste for p in own
               if p.position.distance_to(self._place(p, ball, now_s, TRANSITION_DEFENSIVE)) > OUT_OF_PLACE_M}
        loss = {"t": round(now_s, 1), "équipe": team, "loin": far, "rôle défensif": {}, "pas vers sa place": {},
                "revient": {}, "loin de sa cible": set(), "pas vers sa cible": {},
                "rôle à la perte": {p.name: self.intent.get(p.name, ("",))[0] for p in own}, "marques": {}}
        self.open_losses.append(loss)

    def _follow_losses(self, now_s, field, ball, holder) -> None:
        for loss in list(self.open_losses):
            dt = now_s - loss["t"]
            team = loss["équipe"]
            if dt > LOSS_WINDOW_S + 1e-9 or (holder is not None and holder.team == team and dt > 0.3):
                loss["reprise"] = holder is not None and holder.team == team and dt <= LOSS_WINDOW_S
                loss["durée"] = round(min(dt, LOSS_WINDOW_S), 1)
                self.losses.append(loss)
                self.open_losses.remove(loss)
                continue
            own = [p for p in field if p.team == team]
            for p in own:
                if p.name not in loss["loin"]:
                    continue
                role = self.intent.get(p.name, ("",))[0]
                if p.name not in loss["rôle défensif"] and role not in _OFFENSIVE_ROLES:
                    loss["rôle défensif"][p.name] = round(dt, 1)
                    if role in (REPLACEMENT, REPLI):  # son premier rôle défensif est de revenir (L105)
                        loss["revient"][p.name] = round(dt, 1)
                        if p.position.distance_to(self.target.get(p.name, p.position)) > teamwork_tolerance_m(p):
                            loss["loin de sa cible"].add(p.name)  # pleine allure demandée
                if p.name in loss["loin de sa cible"] and p.name not in loss["pas vers sa cible"]:
                    to = self.target.get(p.name, p.position) - p.position
                    n = to.length()
                    if n > 1e-6 and (p.velocity.x * to.x + p.velocity.y * to.y) / n > MOVE_TOWARD_MPS:
                        loss["pas vers sa cible"][p.name] = round(dt, 1)
                if p.name not in loss["pas vers sa place"]:
                    place = self._place(p, ball, now_s, TRANSITION_DEFENSIVE)
                    to = place - p.position
                    n = to.length()
                    if n > 1e-6 and (p.velocity.x * to.x + p.velocity.y * to.y) / n > MOVE_TOWARD_MPS:
                        loss["pas vers sa place"][p.name] = round(dt, 1)
            for mark in LOSS_MARKS_S:
                key = f"{mark:g}"
                if key not in loss["marques"] and dt >= mark - 1e-9:
                    dist = statistics.fmean(p.position.distance_to(self._place(p, ball, now_s, TRANSITION_DEFENSIVE))
                                            for p in own)
                    behind = sum(_goal_side(team, p.position.x, ball.position.x) for p in own)
                    loss["marques"][key] = (round(dist, 1), behind)

    def result(self) -> dict:
        return {"place": {f"{k[0]}|{k[1]}": v for k, v in self.place.items()},
                "loin, rôle": {f"{k[0]}|{k[1]}|{k[2]}|{int(k[3])}": v for k, v in self.far_roles.items()},
                "figés": {f"{k[0]}|{k[1]}": v for k, v in self.frozen.items()},
                "pertes": [{"t": x["t"], "loin": x["loin"], "rôle défensif": x["rôle défensif"],
                            "pas vers sa place": x["pas vers sa place"], "rôle à la perte": x["rôle à la perte"],
                            "revient": x["revient"], "loin de sa cible": sorted(x["loin de sa cible"]),
                            "pas vers sa cible": x["pas vers sa cible"],
                            "marques": x["marques"], "reprise": x.get("reprise"), "durée": x.get("durée")}
                           for x in self.losses],
                "coulissement": self.shift, "replacements urgents": dict(self.urgent)}


def play(i: int, duration_minutes: float = 90.0) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    real_think, real_update = match.think, bloc_module.Bloc.update
    match.think = probe.think(real_think)
    bloc_module.Bloc.update = probe.bloc_update(real_update)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes, observer=probe)
    finally:
        match.think, bloc_module.Bloc.update = real_think, real_update
    out = {"match": i, "affiche": f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}",
           "empreinte": fingerprint(trace), "buts": trace.home_goals + trace.away_goals, **probe.result()}
    del trace
    return out


# --- analyse ----------------------------------------------------------------------------------------------------------

def _ratio(a: float, b: float) -> float:
    return a / b if b else math.nan


def _quantiles(values: list[float]) -> str:
    if len(values) < 4:
        return "n < 4"
    q = statistics.quantiles(values, n=4)
    return f"médiane {statistics.median(values):.1f} s, quartiles {q[0]:.1f} / {q[2]:.1f} s (n = {len(values)})"


def analyse(results: list[dict]) -> dict:
    n = max(1, len(results))
    out: dict = {"matchs": len(results)}
    place = defaultdict(lambda: [0, 0.0, 0, 0])
    for m in results:
        for k, v in m["place"].items():
            cell = place[tuple(k.split("|"))]
            for j in range(4):
                cell[j] += v[j]
    for situation in sorted({k[1] for k in place}):
        rows = {poste: v for (poste, s), v in place.items() if s == situation}
        total = [sum(v[j] for v in rows.values()) for j in range(4)]
        block = {"toutes": f"{_ratio(total[1], total[0]):.1f} m, > 8 m {_ratio(total[2], total[0]):.0%}, "
                           f"> 15 m {_ratio(total[3], total[0]):.0%}"}
        for poste, v in sorted(rows.items(), key=lambda kv: -_ratio(kv[1][3], kv[1][0])):
            block[poste] = f"{_ratio(v[1], v[0]):.1f} m, > 8 m {_ratio(v[2], v[0]):.0%}, > 15 m {_ratio(v[3], v[0]):.0%}"
        out[f"distance à sa place, {situation}"] = block
    for situation in sorted({k.split("|")[0] for m in results for k in m["loin, rôle"]}):
        for very, label in ((False, "plus de 8 m"), (True, "plus de 15 m")):
            far = Counter()
            for m in results:
                for k, v in m["loin, rôle"].items():
                    s, role, action, v15 = k.split("|")
                    if s == situation and (not very or v15 == "1"):
                        far[f"{role} / {action}"] += v
            total = sum(far.values())
            out[f"à {label} de sa place, {situation} : rôle / action"] = {
                r: f"{_ratio(c, total):.0%}" for r, c in far.most_common(8)}
    frozen = Counter()
    for m in results:
        for k, v in m["figés"].items():
            frozen[k] += v
    out["joueurs figés par match"] = round(sum(frozen.values()) / n, 1)
    out["figés : poste | rôle"] = {k: round(v / n, 2) for k, v in frozen.most_common(8)}
    urgent = Counter()
    for m in results:
        urgent.update(m.get("replacements urgents", {}))
    if urgent:  # ticket L121a (A3 de l'expert du L105) : part du temps de décision en replacement, sans ballon, jugé urgent
        postes = sorted({k.split("|")[0] for k in urgent})
        total = sum(urgent[f"{q}|décisions"] for q in postes)
        out["replacements sans ballon jugés urgents (part du temps de décision)"] = (
            f"{_ratio(sum(urgent[f'{q}|urgentes'] for q in postes), total):.1%} ; " + ", ".join(
                f"{q} {_ratio(urgent[f'{q}|urgentes'], urgent[f'{q}|décisions']):.1%}" for q in postes))
    losses = [x for m in results for x in m["pertes"]]
    out["pertes dans le jeu par match"] = round(len(losses) / n, 1)
    role_delays = [d for x in losses for d in x["rôle défensif"].values()]
    move_delays = [d for x in losses for d in x["pas vers sa place"].values()]
    concerned = sum(len(x["loin"]) for x in losses)
    full = [x for x in losses if x["durée"] is not None and x["durée"] >= 3.0]
    out["joueurs à plus de 5 m de leur place à la perte (par perte)"] = round(_ratio(concerned, len(losses)), 1)
    out["délai jusqu'au rôle défensif"] = (_quantiles(role_delays) +
                                           f" ; jamais en 6 s : {1 - _ratio(len(role_delays), concerned):.0%}")
    out["délai jusqu'au premier pas vers sa place"] = (_quantiles(move_delays) +
                                                      f" ; jamais en 6 s : {1 - _ratio(len(move_delays), concerned):.0%}")
    spreads = []
    for x in full:
        ds = list(x["pas vers sa place"].values())
        if len(ds) >= 3:
            spreads.append(max(ds) - min(ds))
    out["dispersion dans l'équipe (dernier moins premier pas, pertes de 3 s ou plus)"] = _quantiles(spreads)
    returners = sum(len(x.get("revient", {})) for x in losses)
    if returners:  # ticket L105 : seuls ceux dont le rôle est de revenir
        taken = []
        for x in full:
            ds = list(x["revient"].values())
            if len(ds) >= 3:
                taken.append(max(ds) - min(ds))
        out["revenants (replacement, repli) : dispersion de la prise de rôle (perception), pertes de 3 s ou plus"] = (
            _quantiles(taken) + f" ; revenants par perte {_ratio(returners, len(losses)):.1f}")
        far = sum(len(x["loin de sa cible"]) for x in losses)
        steps = [v for x in losses for v in x["pas vers sa cible"].values()]
        out["revenants loin de leur cible (pleine allure) : premier pas vers elle"] = (
            _quantiles(steps) + f" ; jamais en 6 s : {1 - _ratio(len(steps), far):.0%} (par perte "
            f"{_ratio(far, len(losses)):.1f})")
        back = []
        for x in full:
            ds = list(x["pas vers sa cible"].values())
            if len(ds) >= 3:
                back.append(max(ds) - min(ds))
        out["revenants loin de leur cible : dispersion du premier pas (pertes de 3 s ou plus)"] = _quantiles(back)
    by_role = defaultdict(list)
    never = Counter()
    for x in losses:
        for name in x["loin"]:
            role = x["rôle à la perte"].get(name, "")
            if name in x["pas vers sa place"]:
                by_role[role].append(x["pas vers sa place"][name])
            elif x["durée"] is not None and x["durée"] >= 3.0:
                never[role] += 1
    out["premier pas vers sa place, par rôle à la perte"] = {
        r: f"{statistics.median(v):.1f} s (n = {len(v)}), sans pas en 3 s ou plus : {never[r]}"
        for r, v in sorted(by_role.items(), key=lambda kv: -len(kv[1]))[:10]}
    marks = {}
    for mark in LOSS_MARKS_S:
        key = f"{mark:g}"
        rows = [x["marques"][key] for x in losses if key in x["marques"]]
        if rows:
            marks[f"+ {key} s"] = (f"distance moyenne à sa place {statistics.fmean(r[0] for r in rows):.1f} m, "
                                   f"derrière le ballon {statistics.fmean(r[1] for r in rows):.2f} (n = {len(rows)})")
    out["après la perte (équipe qui perd, joueurs de champ)"] = marks
    shift = [s for m in results for s in m["coulissement"] if abs(s[0]) >= 5.0]
    if len(shift) > 2:
        xs, ys = [s[0] for s in shift], [s[1] for s in shift]
        out["coulissement : ballon déplacé de 5 m ou plus en largeur sur 2 s"] = (
            f"corrélation {statistics.correlation(xs, ys):.2f}, centre de l'équipe / ballon "
            f"{statistics.fmean(abs(b) for b in ys) / statistics.fmean(abs(a) for a in xs):.2f} (n = {len(shift)})")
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
    args = parser.parse_args(argv)
    if args.analyse:
        _print(analyse(_load(args.analyse)))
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
