r"""Prudence du porteur selon le coût de la perte (V2, ticket v2-realisme/L148a, diagnostic, mesure seule).

Contrat de Fred (niveau 2, seuils validés par le propriétaire le 22/12/2026, DEC-237) :

- I1 : part des décisions risquées (conduite, contournement, crochet) par famille de postes et par tiers du terrain ;
- I2 : part des décisions risquées où une passe évaluée valait au moins l'option choisie (valeurs réelles du moteur) ;
- I3 (cause 1) : perte prévue (1 - garde de `decision.keep_ball_probability`) contre perte réalisée en conduite
  (règle `mesure_valeur_conduites.Track.carry`, tacles compris), par tranche de gêne et par tiers ;
- I4 (cause 2) : `danger.loss_cost` à l'endroit de la perte contre le coût réalisé (but, et tir, encaissés dans les
  15 s), par tiers, gardien dans sa surface ou non, défenseurs de champ derrière le ballon (0, 1, 2 ou plus) ;
- attribution : chaque décision en jeu est rejouée avec une cause corrigée (rejeu exact : l'état de tous les flux
  aléatoires est relevé avant la décision, rétabli pour chaque rejeu, puis remis tel qu'après la vraie décision ;
  le match n'en est pas changé, test `tests/test_diagnostic_prudence_porteur.py`). Variantes : c1 garde de la
  conduite ramenée à la perte réalisée (table I3) ; c2 coût de la perte remplacé par le coût réalisé (table I4) ;
  c3a erreur de perception proportionnelle à la valeur de chaque option ; c3b sans erreur ; c4 sans goût du risque ;
  c12 ; tout (c1 + c2 + c3a + c4). La réplique sans correction doit retrouver le vrai choix (critère d'arrêt).
- témoins : retraits de 10 m ou plus sans gêne alors qu'une passe vers l'avant valait au moins autant ; buts
  encaissés dans les 15 s après une perte en conduite ou sur un geste.

Jeu de variantes `L148b` (réserve A1 du L148a, `--variantes L148b`) : c2 multiplicatif limité au tiers défensif
(`c2 déf`), aux pertes gardien sorti de ce tiers (`c2 sorti`) ou de partout (`c2 sorti partout`) ; la même table avec
le but encaissé avant la perte suivante ou le ballon mort au lieu de 15 s (`c2 action`, `c2 déf action`) ; `c12 déf`.
La baisse est lue aussi sur les décisions prises gardien sorti de sa surface.

Jeu `L148b-geo` (DEC-240) : `c2 géo`, grille du moteur multipliée par la part du but laissée ouverte par le gardien de
l'équipe qui perd (`shooting.keeper_position_factor`, loi du tir), partout et pour tout porteur ; `c12 géo`, avec la perte
en conduite corrigée (D-69). S'y ajoutent le coût prévu par ce modèle contre le coût réalisé, et l'origine des décisions
du gardien hors de sa surface.

Deux passes (PC) : la première mesure les tables I3 et I4 (sans rejeu), la seconde rejoue avec elles :
  .venv\Scripts\python.exe -m scripts.diagnostic_prudence_porteur 100 --processus 18 --json passe1.json
  .venv\Scripts\python.exe -m scripts.diagnostic_prudence_porteur 100 --processus 18 --tables passe1.json --json passe2.json
"""

from __future__ import annotations

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)

import argparse
import json
import random
import statistics
import time
from bisect import bisect_left, bisect_right
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts.diagnostic_prudence_defenseurs import family, in_own_box
from scripts.graines_validation import check_series
from scripts.mesure_valeur_conduites import AUDIT_SEED, CARRY_S, RESOLVE_S, Track, fingerprint
from v2engine import decision, flux, match
from v2engine.cerveau import OPPONENT_GOAL
from v2engine.danger import loss_cost as engine_loss_cost
from v2engine.geometry import PITCH_LENGTH_M, Vec2, in_penalty_area
from v2engine.possession import pressure
from v2engine.shooting import keeper_position_factor
from v2engine.trace import BUT, TIR

FAMILIES = ("GK", "DC", "LAT", "MIL", "ATT")
THIRDS = ("déf", "méd", "off")
GENES = ("libre", "faible", "forte")
RISKY = ("dribble", "take_on", "hook")
VARIANTS = ("c1", "c2", "c2 brut", "c2 témoin", "c3a", "c3b", "c4", "c12", "tout")
_ALL = {"c1": dict(c1=True), "c2": dict(c2="mult"), "c2 brut": dict(c2="brut"), "c2 témoin": dict(c2="témoin"),
        "c3a": dict(sigma_mode="option"), "c3b": dict(sigma_mode="zero"), "c4": dict(appetite_on=False),
        "c12": dict(c1=True, c2="mult"), "tout": dict(c1=True, c2="mult", sigma_mode="option", appetite_on=False),
        "c2 déf": dict(c2="mult", scope="déf"), "c2 sorti": dict(c2="mult", scope="sorti"),
        "c2 sorti partout": dict(c2="mult", scope="sorti partout"), "c2 action": dict(c2="action"),
        "c2 déf action": dict(c2="action", scope="déf"), "c12 déf": dict(c1=True, c2="mult", scope="déf"),
        "c2 géo": dict(c2="géo"), "c12 géo": dict(c1=True, c2="géo")}
VARIANT_SETS = {"L148a": VARIANTS, "L148b": ("c2", "c2 déf", "c2 sorti", "c2 sorti partout", "c2 action",
                                             "c2 déf action", "c12", "c12 déf"),
                "L148b-geo": ("c2 géo", "c12 géo")}
AFTER_S = 15.0
GOAL_LAG_S = 1.0  # le but est journalisé au pas où le ballon devient mort, ou juste après
BACK_M = 10.0
MIN_CELL = 30  # pertes au moins par case d'une table, sinon la case regroupe les défenseurs derrière (I4)
SECONDS_PER_MATCH = 75.0
PARALLEL_EFFICIENCY = 0.65


def own_goal_distance(team: str, x: float) -> float:
    return x if team == "home" else PITCH_LENGTH_M - x


def third(team: str, x: float) -> str:
    d = own_goal_distance(team, x)
    return "déf" if d < PITCH_LENGTH_M / 3 else ("méd" if d < 2 * PITCH_LENGTH_M / 3 else "off")


def gene_band(gene: float) -> str:
    return "libre" if gene <= 0.0 else ("faible" if gene < 0.3 else "forte")


def behind_band(n: int) -> str:
    return "2+" if n >= 2 else str(n)


def loss_context(team: str, point: Vec2, players) -> tuple[str, bool, str]:
    """Tiers, gardien de `team` dans sa surface, défenseurs de champ de `team` derrière `point` (plus près de son but)."""
    mine = [p for p in players if p.team == team]
    keeper_in = any(p.poste == "GK" and in_own_box(team, p.position.x, p.position.y) for p in mine)
    ball_d = own_goal_distance(team, point.x)
    behind = sum(p.poste != "GK" and own_goal_distance(team, p.position.x) < ball_d for p in mine)
    return third(team, point.x), keeper_in, behind_band(behind)


def open_goal_factor(team: str, point: Vec2, players) -> float:
    """Part du but de `team` laissée ouverte par son gardien, vue de `point`, rapportée à un gardien bien placé."""
    keeper = next((p for p in players if p.team == team and p.poste == "GK"), None)
    return keeper_position_factor(point, OPPONENT_GOAL["away" if team == "home" else "home"], keeper)


def in_scope(scope: str | None, t: str, keeper_in: bool) -> bool:
    """Pertes auxquelles une variante c2 s'applique (L148b) ; ailleurs, la grille du moteur reste telle quelle."""
    return {None: True, "déf": t == "déf", "sorti": t == "déf" and not keeper_in,
            "sorti partout": not keeper_in}[scope]


def cost_key(t: str, keeper_in: bool, behind: str) -> str:
    return f"{t}|{'gardien' if keeper_in else 'sans gardien'}|{behind}"


# --- rejeu exact -------------------------------------------------------------------------------------------------

STREAMS = [v for v in vars(flux).values() if isinstance(v, random.Random)]


def snapshot():
    return [s.getstate() for s in STREAMS], random.getstate()


def restore(state) -> None:
    states, glob = state
    for s, st in zip(STREAMS, states):
        s.setstate(st)
    random.setstate(glob)


class Patches:
    """Corrections c1 (garde de la conduite) et c2 (coût de la perte), posées le temps d'un rejeu seulement. c2, trois
    formes (DEC-238) : `mult`, la grille du moteur multipliée par réalisé / prévu de la case (variante qui compte) ;
    `brut`, la table du coût réalisé en marches ; `témoin`, la même table sans les défenseurs derrière."""

    def __init__(self, tables: dict) -> None:
        self.ratio = tables["ratio de perte"]
        self.cost = tables["coût réalisé"]
        self.factor = tables.get("facteur de coût", {})
        self.factor_action = tables.get("facteur de coût, action complète", {})
        self.mode = None
        self.scope = None
        self.players = ()
        self.real_keep = decision.keep_ball_probability
        self.real_cost = decision.loss_cost

    def keep(self, holder, gene: float) -> float:
        k = self.real_keep(holder, gene)
        r = self.ratio.get(f"{gene_band(gene)}|{third(holder.team, holder.position.x)}")
        return k if r is None else max(0.0, 1.0 - (1.0 - k) * r)

    def loss(self, point: Vec2, team: str) -> float:
        if self.mode == "géo":
            return self.real_cost(point, team) * open_goal_factor(team, point, self.players)
        t, keeper_in, behind = loss_context(team, point, self.players)
        if not in_scope(self.scope, t, keeper_in):
            return self.real_cost(point, team)
        table = {"mult": self.factor, "action": self.factor_action}.get(self.mode, self.cost)
        v = None if self.mode == "témoin" else table.get(cost_key(t, keeper_in, behind))
        if v is None:
            v = table.get(cost_key(t, keeper_in, "tous"))
        real = self.real_cost(point, team)
        if v is None:
            return real
        return real * v if self.mode in ("mult", "action") else v

    def apply(self, c1: bool, c2: str | None, scope: str | None = None):
        if c1:
            decision.keep_ball_probability = self.keep
        self.mode, self.scope = c2, scope
        if c2:
            decision.loss_cost = self.loss

        def undo() -> None:
            decision.keep_ball_probability = self.real_keep
            decision.loss_cost = self.real_cost
        return undo


def replay_choice(holder, players, goal, keeper, mode=None, planned=None, felt=None, set_piece=False,
                  seen_opponents=None, one_touch=False, build_up=False, pressed=False, header=False,
                  ball_velocity=None, box_runners=None, cushion=True, beaten=frozenset(), deep_runners=frozenset(),
                  sigma_mode: str = "best", appetite_on: bool = True):
    """Copie de `decision.choose_action` hors tête, coup franc et jeu à une touche (cas jamais rejoués), avec deux
    commutateurs : forme de l'erreur de perception (`best` : celle du moteur ; `option` : proportionnelle à la valeur
    de chaque option ; `zero` : sans erreur) et goût du risque. En `best` avec goût du risque, elle doit retrouver le
    choix du moteur (vérifié à chaque décision : réplique)."""
    assert not (header or set_piece or one_touch)
    options = decision.evaluate_options(holder, players, goal, keeper, mode, planned, seen_opponents, one_touch,
                                        build_up, pressed, box_runners, beaten, deep_runners, audit={},
                                        header_ball=None)
    options = options + decision.foot_clearance_options(holder, players, mode)
    margin = 0.0 if in_penalty_area(holder.team, holder.position) else decision.LONG_SHOT_MARGIN

    def choice_value(option) -> float:
        return option.value - margin if option.kind == "shot" else option.value
    best = max(options, key=choice_value)
    if len(options) == 1:
        return best
    opponents = [p for p in players if p.team != holder.team]
    gene = pressure(holder, opponents)
    share = decision.anticipation_share(holder)
    real_dribbles = decision.dribble_options(holder, opponents, gene, mode, 1.0)
    direction = {real.point: i for i, real in enumerate(real_dribbles)}
    seen_world = opponents if seen_opponents is None else seen_opponents
    seen_as = {} if share >= 1.0 and seen_opponents is None else {
        real.point: seen for real, seen in zip(real_dribbles,
                                               decision.dribble_options(holder, seen_world, gene, mode, share))}
    felt = {} if felt is None else felt
    error = decision.perception_error(holder, gene)
    scale_best = max(abs(choice_value(best)), 1e-3)

    def sigma_of(option) -> float:
        if sigma_mode == "zero":
            return 0.0
        if sigma_mode == "option":
            return error * max(abs(choice_value(option)), 1e-3)
        return error * scale_best
    for index in range(len(real_dribbles)):
        if index not in felt:
            felt[index] = decision.PERCEPTION.gauss(0.0, 1.0)
    drive = max((o for o in options if o.kind == "dribble"), default=None,
                key=lambda o: seen_as.get(o.point, o).value + felt[direction[o.point]] * sigma_of(o))
    appetite = decision.risk_appetite(holder) * scale_best if appetite_on else 0.0
    perceived = []
    for option in ([drive] if drive is not None else []) + [o for o in options if o.kind != "dribble"]:
        seen = seen_as.get(option.point, option) if option.kind == "dribble" else option
        seen_value = seen.value if seen.seen_value is None else seen.seen_value
        if appetite and decision.is_risky_option(holder, option, goal):
            seen_value += appetite
        if option.kind == "shot":
            seen_value -= margin
        perceived.append((seen_value + decision.PERCEPTION.gauss(0.0, sigma_of(option)), option, seen.point))
    _, chosen, point = max(perceived, key=lambda t: t[0])
    return replace(chosen, point=point)


class Probe:
    """Enveloppe `match.choose_action` : relève chaque décision en jeu (hors coup franc, tête, jeu à une touche) et,
    avec des tables, la rejoue par variante. Lecture seule : les flux sont remis tels qu'après la vraie décision."""

    def __init__(self, tables: dict | None, variants: tuple[str, ...] = VARIANTS) -> None:
        self.variants = variants
        self.records: list[dict] = []
        self.pending: dict[int, dict] = {}  # action rendue -> relevé, en attente de son instant (`Clock`)
        self.patches = Patches(tables) if tables else None

    def install(self):
        real = match.choose_action

        def wrapped(holder, players, goal, keeper, *args, **kwargs):
            names = ("mode", "planned", "felt", "set_piece", "seen_opponents", "one_touch", "build_up", "pressed")
            call = dict(zip(names, args), **kwargs)
            main = not (call.get("set_piece") or call.get("one_touch") or call.get("header"))
            if not main:
                return real(holder, players, goal, keeper, *args, **kwargs)
            felt_before = dict(call.get("felt") or {})
            before = snapshot()
            action = real(holder, players, goal, keeper, *args, **kwargs)
            after = snapshot()
            try:
                self._record(holder, players, goal, keeper, call, felt_before, before, action)
            finally:
                restore(after)
            return action

        match.choose_action = wrapped

        def undo() -> None:
            match.choose_action = real
        return undo

    def _replay(self, holder, players, goal, keeper, call, felt_before, before, c1=False, c2=None,
                scope=None, sigma_mode="best", appetite_on=True):
        restore(before)
        kwargs = dict(call, felt=dict(felt_before))
        undo = self.patches.apply(c1, c2, scope)
        self.patches.players = players
        try:
            return replay_choice(holder, players, goal, keeper, sigma_mode=sigma_mode, appetite_on=appetite_on,
                                 **kwargs)
        finally:
            undo()

    def _record(self, holder, players, goal, keeper, call, felt_before, before, action) -> None:
        opponents = [p for p in players if p.team != holder.team]
        gene = pressure(holder, opponents)
        evaluated = action.audit[3] if len(action.audit) > 3 else ()
        passes = [o for o in evaluated if o.kind == "pass" and o.target is not None]
        hd = own_goal_distance(holder.team, holder.position.x)
        _, keeper_in, behind = loss_context(holder.team, holder.position, players)
        rec = {"gardien": keeper_in, "derrière": behind, "instant": None,
               "joueur": holder.name, "équipe": holder.team, "famille": family(holder.poste),
               "tiers": third(holder.team, holder.position.x), "gêne": gene_band(gene), "type": action.kind,
               "dans sa surface": in_own_box(holder.team, holder.position.x, holder.position.y),
               "passe au moins égale": any(o.value >= action.value for o in passes),
               "perte prévue": 1.0 - decision.keep_ball_probability(holder, gene) if action.kind == "dribble"
               else None}
        if action.kind == "pass" and action.target is not None:
            back = hd - own_goal_distance(holder.team, action.target.position.x)
            forward_better = any(own_goal_distance(holder.team, o.target.position.x) > hd and o.value >= action.value
                                 for o in passes)
            rec["retrait à contre-sens"] = back >= BACK_M and gene <= 0.0 and forward_better
            rec["retrait 10 m"] = back >= BACK_M
        if self.patches is not None:
            replica = self._replay(holder, players, goal, keeper, call, felt_before, before)
            rec["réplique"] = replica.kind == action.kind and replica.point == action.point \
                and getattr(replica.target, "name", None) == getattr(action.target, "name", None)
            rec["variantes"] = {v: self._replay(holder, players, goal, keeper, call, felt_before, before,
                                                **_ALL[v]).kind in RISKY for v in self.variants}
        self.records.append(rec)
        self.pending[id(action)] = rec


# --- relevés sur la piste -------------------------------------------------------------------------------------------

def losses(trace) -> list[dict]:
    """Pertes en jeu : dernier porteur d'une équipe, puis premier porteur adverse, sans ballon mort entre les deux."""
    track = trace.ball_track
    team = {pl.name: pl.team for tick in trace.ticks for pl in tick.players}
    keepers = {pl.name for tick in trace.ticks for pl in tick.players if pl.poste == "GK"}
    tick_t = [tk.minute * 60.0 for tk in trace.ticks]
    goals = [(e.minute * 60.0, e.team) for e in trace.events if e.kind == BUT]
    shots = [(e.minute * 60.0, e.team) for e in trace.events if e.kind == TIR]
    out, last, dead = [], None, False
    pending = None  # dernière perte, tant que le gagnant n'a ni reperdu le ballon ni vu le ballon mort

    def close(end: float) -> None:
        if pending is not None:
            loss, t0, winner = pending
            loss["but action"] = any(t0 < tg <= end + GOAL_LAG_S and tm == winner for tg, tm in goals)
    for p in track:
        if pending is not None and (p.dead or (p.holder is not None and team.get(p.holder) not in (None, pending[2]))):
            close(p.minute * 60.0)
            pending = None
        if p.dead:
            dead = True
            continue
        if p.holder is None:
            continue
        t = team.get(p.holder)
        if last is not None and t is not None and t != last[1] and not dead:
            t0, loser, pos = last[0], last[1], last[2]
            k = min(max(bisect_left(tick_t, t0), 0), len(trace.ticks) - 1)
            th, keeper_in, behind = loss_context(loser, pos, trace.ticks[k].players)
            winner = t
            out.append({"tiers": th, "gardien": keeper_in, "derrière": behind,
                        "coût prévu": engine_loss_cost(pos, loser), "porteur gardien": last[3] in keepers,
                        "coût géo": engine_loss_cost(pos, loser)
                        * open_goal_factor(loser, pos, trace.ticks[k].players),
                        "but 15 s": any(t0 < tg <= t0 + AFTER_S and tm == winner for tg, tm in goals),
                        "tir 15 s": any(t0 < ts <= t0 + AFTER_S and tm == winner for ts, tm in shots)})
            pending = (out[-1], t0, winner)
        last, dead = (p.minute * 60.0, t, p.position, p.holder), False
    close(track[-1].minute * 60.0 if track else 0.0)
    return out


def carry_survival(track: Track, t0: float, player: str) -> tuple[float, bool]:
    """Conduite de `player` depuis `t0`, pour la courbe de survie (DEC-238) : (durée observée, perte). Perte : un
    adversaire prend le ballon pendant qu'il le tient, ou juste après une touche trop longue (règle `Track.carry`) ;
    lâché volontaire (passe, tir) : sortie d'observation à cet instant ; sinon observée jusqu'à `CARRY_S`."""
    start, stop = bisect_left(track.t, t0), bisect_right(track.t, t0 + CARRY_S)
    for k in range(start, stop):
        h = track.holder[k]
        if h == player:
            continue
        dt = track.t[k] - t0
        if h is None:
            nxt = track.next_holder(track.t[k], track.t[k] + RESOLVE_S)
            took = nxt is not None and track.team.get(track.holder[nxt]) != track.team.get(player)
            lost, _, _ = track.carry(t0, player)
            return dt, bool(took and lost)
        return dt, track.team.get(h) != track.team.get(player)
    return CARRY_S, False


def kaplan_meier_loss(observations: list[tuple[float, bool]], horizon: float) -> float:
    """1 - survie de Kaplan-Meier à `horizon` : les sorties d'observation quittent le risque sans compter comme perte."""
    survival, at_risk = 1.0, len(observations)
    for duration, lost in sorted(observations, key=lambda o: (o[0], not o[1])):
        if duration > horizon or at_risk == 0:
            break
        if lost:
            survival *= 1.0 - 1.0 / at_risk
        at_risk -= 1
    return 1.0 - survival


def carry_outcomes(trace, probe_records: list[dict]) -> None:
    """Perte réalisée de chaque conduite (règle `Track.carry`) et but encaissé dans les 15 s après une perte en
    conduite ou sur un geste."""
    track = Track(trace)
    goals = [(e.minute * 60.0, e.team) for e in trace.events if e.kind == BUT]
    for rec in probe_records:
        t0 = rec["instant"]
        if rec["type"] not in RISKY:
            continue
        lost, _, _ = track.carry(t0, rec["joueur"])
        rec["perdue"] = lost
        if rec["type"] == "dribble":
            rec["survie"] = carry_survival(track, t0, rec["joueur"])
        rival = "away" if rec["équipe"] == "home" else "home"
        rec["but encaissé 15 s"] = lost and any(t0 < tg <= t0 + AFTER_S and tm == rival for tg, tm in goals)


def ball_origin(track: Track, dead: list[bool], t0: float, player: str) -> str:
    """D'où le gardien `player`, hors de sa surface à `t0`, tient son ballon : sorti en le conduisant (il l'avait dans sa
    surface), ou eu dehors (passe d'un coéquipier, ballon de l'adversaire, remise en jeu)."""
    k = first = min(max(bisect_right(track.t, t0) - 1, 0), len(track.t) - 1)
    while k >= 0 and not dead[k] and track.holder[k] in (player, None):
        if track.holder[k] == player:
            first = k
        k -= 1
    if in_own_box(track.team[player], track.pos[first].x, track.pos[first].y):
        return "sorti en conduisant"
    if k < 0 or dead[k]:
        return "remise en jeu"
    return "passe reçue dehors" if track.team.get(track.holder[k]) == track.team[player] else "ballon gagné dehors"


class Clock:
    """Instant de chaque décision relevée : `match._record_decision` reçoit l'action rendue par `choose_action` ; une
    décision relevée sans entrée de journal (jamais : seules les décisions en jeu sont relevées) reste sans instant."""

    def __init__(self, probe: Probe) -> None:
        self.probe = probe

    def install(self):
        real = match._record_decision

        def record(decisions, memory, holder, rivals, action, now_s, set_piece):
            real(decisions, memory, holder, rivals, action, now_s, set_piece)
            rec = self.probe.pending.pop(id(action), None)
            if rec is not None:
                rec["instant"] = now_s
        match._record_decision = record

        def undo() -> None:
            match._record_decision = real
        return undo


def play(i: int, duration_minutes: float = 90.0, probe: bool = True, tables: dict | None = None,
         variants: tuple[str, ...] = VARIANTS) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    collector = Probe(tables, variants)
    clock = Clock(collector)
    undo = [collector.install(), clock.install()] if probe else []
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes)
    finally:
        for u in reversed(undo):
            u()
    out = {"match": i, "empreinte": fingerprint(trace),
           "affiche": f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}"}
    if probe:
        records = [r for r in collector.records if r["instant"] is not None]
        carry_outcomes(trace, records)
        track, stopped = Track(trace), [p.dead for p in trace.ball_track]
        for r in records:
            if r["famille"] == "GK" and not r["dans sa surface"]:
                r["origine"] = ball_origin(track, stopped, r["instant"], r["joueur"])
        out["décisions"] = records
        out["pertes"] = losses(trace)
    return out


def _play_star(args) -> dict:
    return play(*args)


# --- agrégation ---------------------------------------------------------------------------------------------------

def tables_from(results: list[dict]) -> dict:
    """Tables des contrefactuels c1 et c2, mesurées sur la série. c1 (DEC-238) : ratio perte réalisée / prévue des
    conduites par gêne et tiers, la perte réalisée lue sur la courbe de survie de Kaplan-Meier à `CARRY_S` (le lâché
    volontaire sort de l'observation) ; le ratio brut (`Track.carry`) et le contrôle « Kaplan-Meier au moins égal au
    brut » sont rapportés. c2 : part des pertes suivies d'un but encaissé dans les 15 s par tiers, gardien, défenseurs
    derrière (table brute) et son rapport au coût prévu par la grille (facteur, forme multiplicative)."""
    ratio, raw, check = {}, {}, {}
    carries = [d for r in results for d in r["décisions"] if d["type"] == "dribble" and d.get("perte prévue")]
    for g in GENES:
        for t in THIRDS:
            cell = [d for d in carries if d["gêne"] == g and d["tiers"] == t]
            pred = statistics.fmean(d["perte prévue"] for d in cell) if cell else 0.0
            if len(cell) >= MIN_CELL and pred > 0:
                brut = statistics.fmean(d["perdue"] for d in cell)
                km = kaplan_meier_loss([tuple(d["survie"]) for d in cell], CARRY_S)
                ratio[f"{g}|{t}"], raw[f"{g}|{t}"] = km / pred, brut / pred
                check[f"{g}|{t}"] = {"prévue": round(pred, 4), "brute": round(brut, 4),
                                     "Kaplan-Meier": round(km, 4), "contrôle tenu": km >= brut - 1e-12}
    cost, factor, action, factor_action = {}, {}, {}, {}
    all_losses = [x for r in results for x in r["pertes"]]
    for t in THIRDS:
        for k in (True, False):
            pooled = [x for x in all_losses if x["tiers"] == t and x["gardien"] == k]
            for b, cell in [("tous", pooled)] + [(b, [x for x in pooled if x["derrière"] == b])
                                                  for b in ("0", "1", "2+")]:
                if len(cell) >= MIN_CELL:
                    real = statistics.fmean(x["but 15 s"] for x in cell)
                    cost[cost_key(t, k, b)] = real
                    grid = max(statistics.fmean(x["coût prévu"] for x in cell), 1e-9)
                    factor[cost_key(t, k, b)] = real / grid
                    action[cost_key(t, k, b)] = statistics.fmean(x["but action"] for x in cell)
                    factor_action[cost_key(t, k, b)] = action[cost_key(t, k, b)] / grid
    return {"ratio de perte": ratio, "ratio de perte brut": raw, "contrôle de la survie": check,
            "coût réalisé": cost, "facteur de coût": factor,
            "coût réalisé, action complète": action, "facteur de coût, action complète": factor_action}


def _ratio(rows, pred) -> float | None:
    return sum(map(pred, rows)) / len(rows) if rows else None


def _boot(results: list[dict], stat, n: int = 1000) -> tuple[float | None, float | None, float | None]:
    """Statistique sur la série et intervalle à 95 % par rééchantillonnage des matchs (graine fixe)."""
    point = stat(results)
    rng = random.Random(148)
    draws = []
    for _ in range(n):
        v = stat([results[rng.randrange(len(results))] for _ in results])
        if v is not None:
            draws.append(v)
    if point is None or len(draws) < n // 2:
        return point, None, None
    draws.sort()
    return point, draws[int(0.025 * len(draws))], draws[int(0.975 * len(draws)) - 1]


def _fmt(t, pct=True) -> str:
    p, lo, hi = t
    if p is None:
        return "n/a"
    f = (lambda v: f"{100 * v:.1f} %") if pct else (lambda v: f"{v:.3f}")
    return f"{f(p)} [{f(lo)} ; {f(hi)}]" if lo is not None else f(p)


def wilson(k: int, n: int) -> tuple[float, float]:
    """Intervalle de Wilson à 95 % d'une proportion."""
    z, p = 1.96, k / n
    centre, half = p + z * z / (2 * n), z * (p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5
    return (centre - half) / (1 + z * z / n), (centre + half) / (1 + z * z / n)


def _calibration(cell: list[dict]) -> dict:
    if not cell:
        return {"n": 0}
    goals = sum(x["but 15 s"] for x in cell)
    low, high = wilson(goals, len(cell))
    model = statistics.fmean(x["coût géo"] for x in cell)
    return {"n": len(cell), "grille": round(statistics.fmean(x["coût prévu"] for x in cell), 4), "modèle": round(model, 4),
            "but 15 s": round(goals / len(cell), 4), "intervalle à 95 %": [round(low, 4), round(high, 4)],
            "but, action complète": round(statistics.fmean(x["but action"] for x in cell), 4),
            "modèle dans l'intervalle": low <= model <= high}


def _falls(results: list[dict], picked, variants: tuple[str, ...]) -> dict:
    """Baisse relative du nombre de décisions risquées par variante, sur les décisions retenues par `picked` (comptes
    par match, rééchantillonnés par match)."""
    counts = []
    for r in results:
        dec = [d for d in r["décisions"] if picked(d)]
        counts.append({"moteur": sum(d["type"] in RISKY for d in dec),
                       **{v: sum(d["variantes"][v] for d in dec) for v in variants}})

    def fall(rs, v):
        base = sum(c["moteur"] for c in rs)
        return (base - sum(c[v] for c in rs)) / base if base else None
    return {v: _fmt(_boot(counts, lambda rs, v=v: fall(rs, v))) for v in variants}


def aggregate(results: list[dict], replays: bool, variants: tuple[str, ...] = VARIANTS) -> dict:
    n = len(results)
    out: dict = {"matchs": n}

    def rows(rs, f=None, t=None):
        return [d for r in rs for d in r["décisions"]
                if (f is None or d["famille"] == f) and (t is None or d["tiers"] == t)]

    def risky_share(f, t, variant=None):
        def stat(rs):
            dec = rows(rs, f, t)
            if not dec:
                return None
            if variant is None:
                return sum(d["type"] in RISKY for d in dec) / len(dec)
            return sum(d["variantes"][variant] for d in dec) / len(dec)
        return stat

    i1 = {}
    for f in FAMILIES:
        line = {}
        for t in THIRDS:
            dec = rows(results, f, t)
            line[t] = f"{_fmt(_boot(results, risky_share(f, t)))} ({len(dec) / n:.1f} décisions par match)"

        def gradient(rs, f=f):
            d, o = risky_share(f, "déf")(rs), risky_share(f, "off")(rs) or risky_share(f, "méd")(rs)
            return None if d is None or not o else d / o
        line["rapport déf / off (méd pour GK)"] = _fmt(_boot(results, gradient), pct=False)
        i1[f] = line
    out["I1 part des décisions risquées"] = i1
    gk = rows(results, "GK")
    out["gardien (descriptif, sans vote)"] = {
        "I1 dans sa surface": _fmt(_boot(results, lambda rs: _ratio(
            [d for d in rows(rs, "GK") if d.get("dans sa surface")], lambda d: d["type"] in RISKY))),
        "I1 hors de sa surface": _fmt(_boot(results, lambda rs: _ratio(
            [d for d in rows(rs, "GK") if not d.get("dans sa surface")], lambda d: d["type"] in RISKY))),
        "décisions hors de sa surface par match": round(sum(not d.get("dans sa surface") for d in gk) / n, 1),
        "I1 gardien / I1 DC, tiers défensif": _fmt(_boot(results, lambda rs: (lambda g, c: None if not c or g is None
                                                     else g / c)(risky_share("GK", "déf")(rs),
                                                                 risky_share("DC", "déf")(rs))), pct=False)}
    out["I2 passe au moins égale à l'option risquée choisie"] = {
        f: {t: _fmt(_boot(results, lambda rs, f=f, t=t: _ratio(
            [d for d in rows(rs, f, t) if d["type"] in RISKY], lambda d: d["passe au moins égale"])))
            for t in THIRDS} for f in FAMILIES}
    carries = [d for d in rows(results) if d["type"] == "dribble" and d.get("perte prévue") is not None]
    out["I3 perte des conduites, prévue / réalisée"] = {
        f"{g}|{t}": (lambda c: f"n {len(c)} : prévue {100 * statistics.fmean(d['perte prévue'] for d in c):.1f} %, "
                     f"réalisée {100 * statistics.fmean(d['perdue'] for d in c):.1f} %" if c else "n 0")(
            [d for d in carries if d["gêne"] == g and d["tiers"] == t]) for g in GENES for t in THIRDS}
    all_losses = [x for r in results for x in r["pertes"]]
    i4 = {}
    for t in THIRDS:
        for k in (True, False):
            for b in ("0", "1", "2+"):
                c = [x for x in all_losses if x["tiers"] == t and x["gardien"] == k and x["derrière"] == b]
                if c:
                    i4[cost_key(t, k, b)] = (f"n {len(c)} : coût prévu {statistics.fmean(x['coût prévu'] for x in c):.3f}"
                                             f", but 15 s {statistics.fmean(x['but 15 s'] for x in c):.3f}"
                                             f", tir 15 s {statistics.fmean(x['tir 15 s'] for x in c):.3f}")
    out["I4 coût de la perte, prévu / réalisé"] = i4
    out["coût prévu par le but ouvert contre réalisé (DEC-240)"] = {
        name: _calibration([x for x in all_losses if pick(x)]) for name, pick in (
            ("tiers défensif, gardien hors de sa surface", lambda x: x["tiers"] == "déf" and not x["gardien"]),
            ("gardien porteur dans sa surface", lambda x: x["porteur gardien"] and x["gardien"]),
            ("gardien porteur hors de sa surface", lambda x: x["porteur gardien"] and not x["gardien"]),
            ("tiers défensif, gardien dans sa surface", lambda x: x["tiers"] == "déf" and x["gardien"]))}
    outside = [d for d in rows(results, "GK") if "origine" in d]
    out["origine des décisions du gardien hors de sa surface"] = {
        o: f"{sum(d['origine'] == o for d in outside) / n:.1f} par match, dont risquées "
           f"{_ratio([d for d in outside if d['origine'] == o], lambda d: d['type'] in RISKY):.1%}"
        for o in sorted({d["origine"] for d in outside})}
    passes = [d for d in rows(results) if "retrait 10 m" in d]
    out["témoins"] = {
        "passes reculant de 10 m ou plus, part des passes": f"{_ratio(passes, lambda d: d['retrait 10 m']):.1%}",
        "retraits à contre-sens (10 m+, sans gêne, passe vers l'avant au moins égale), part des passes":
            f"{_ratio(passes, lambda d: d['retrait à contre-sens']):.1%}",
        "buts encaissés dans les 15 s après une perte en conduite ou geste (total), par famille":
            {f: sum(bool(d.get("but encaissé 15 s")) for d in rows(results, f)) for f in FAMILIES}}
    if replays:
        reps = [d["réplique"] for d in rows(results)]
        out["réplique : vrai choix retrouvé"] = f"{sum(reps) / len(reps):.4%} ({len(reps)} décisions)"
        out["baisse relative d'I1 par variante"] = {
            f: {t: _falls(results, lambda d, f=f, t=t: d["famille"] == f and d["tiers"] == t, variants)
                for t in THIRDS} for f in FAMILIES}
        exposed = {}
        for f in FAMILIES:
            def picked(d, f=f):
                return d["famille"] == f and d["tiers"] == "déf" and not d["gardien"]
            dec = [d for d in rows(results) if picked(d)]
            exposed[f] = {"décisions par match": round(len(dec) / n, 1),
                          "décisions risquées, part": _ratio(dec, lambda d: d["type"] in RISKY),
                          **_falls(results, picked, variants)}
        out["tiers défensif, gardien sorti : I1 et baisse par variante"] = exposed
    out["empreintes"] = [r["empreinte"] for r in results]
    return out


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=10)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--tables", help="JSON de la première passe : rejoue chaque décision par variante")
    parser.add_argument("--variantes", choices=sorted(VARIANT_SETS), default="L148a")
    parser.add_argument("--json")
    args = parser.parse_args(argv)
    check_series(args.debut, args.matchs)
    tables = None
    if args.tables:
        with open(args.tables, encoding="utf-8") as fh:
            tables = json.load(fh)["tables"]
    workers = max(1, min(args.processus, args.matchs))
    factor = 4.0 if tables else 1.0
    expected = factor * args.matchs * SECONDS_PER_MATCH / (1 if workers == 1 else workers * PARALLEL_EFFICIENCY) / 60
    print(f"{args.matchs} matchs, {workers} processus : environ {expected:.0f} min", flush=True)
    started = time.perf_counter()
    variants = VARIANT_SETS[args.variantes]
    jobs = [(i, 90.0, True, tables, variants) for i in range(args.debut, args.debut + args.matchs)]
    if workers == 1:
        results = [_play_star(j) for j in jobs]
    else:
        with ProcessPoolExecutor(workers) as pool:
            results = list(pool.map(_play_star, jobs))
    out = aggregate(results, replays=tables is not None, variants=variants)
    out["tables"] = tables if tables else tables_from(results)
    out["durée (min)"] = round((time.perf_counter() - started) / 60.0, 1)
    for k, v in out.items():
        if k == "empreintes":
            continue
        print(f"{k} : {json.dumps(v, ensure_ascii=False, indent=1) if isinstance(v, dict) else v}", flush=True)
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(out, fh, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
