"""Sonde du ticket v2-realisme/L189 : jeu trop axial, ailiers et latéraux démarqués non servis, mesure seule.

Contrat : fiche `L189`, DEC-220 (Fred, niveau 1), écrit avant la série. Gabarit : `l52a_sonde_retrait.py` (lancement,
empreintes, bootstrap par match). Lecture seule, aucun tirage ajouté :
- enveloppe de `match.choose_action` : pendant l'appel, `decision.PERCEPTION` est remplacé par un relais qui rend les
  tirages du vrai générateur et note les `gauss` ; `decision.evaluate_options` est enveloppée pour garder les options
  évaluées. Après l'appel, le choix est **reconstitué** (même code que `choose_action`, fonctions pures) en quatre
  étapes : S0 valeur réelle (marge de frappe comprise), S1 valeur perçue (08d, conduites selon l'Anticipation, sans
  erreur gardée), S2 = S1 + goût du risque, S3 = S2 + tirages notés (erreur gardée des conduites et erreur fraîche) ;
  S3 doit égaler le choix du moteur (contrôle de reconstitution) ;
- enveloppes de `match._record_decision` (drapeau coup franc) et `match._audit_free_player` (décisions écrites au
  journal, au pied : jeu de première et décision normale) ;
- observateur par pas : entrées du porteur dans le dernier tiers, par couloir.

Population (calculée à l'analyse, sur un relevé plus large) : voir le contrat. Une option de côté est un coéquipier de
champ (poste AG, AD, LB, RB, LWB, RWB, ou tout poste en sensibilité S1) dans un couloir extérieur, sans adversaire à
moins de 9 m (5 m en S2), passe au sol réussie à au moins 0,7, pas en position de hors-jeu (`joueur_libre`).

Lancement (PC) :
  .venv\\Scripts\\python.exe .scratch\\v2-realisme\\mesures\\l189_sonde_axial.py 100 --debut 0 --processus 18 \\
      --json .scratch\\v2-realisme\\mesures\\L189-base-100.json --empreintes .scratch\\v2-realisme\\mesures\\L188-l99-sonde-100.json
  analyse seule : ... --analyse f.json [--empreintes ...] ; autotest : ... --autotest ;
  exemples à vérifier à la main : ... --exemples 100 --nombre 10 --processus 10
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
sys.path.insert(1, os.path.abspath(os.path.join(HERE, "..", "..", "..", "src")))
sys.path.insert(2, HERE)

import scripts.processus  # noqa: E402,F401  (en premier : un seul fil de calcul numérique, L159)

import argparse  # noqa: E402
import json  # noqa: E402
import random  # noqa: E402
import statistics  # noqa: E402
import time  # noqa: E402
from collections import Counter, defaultdict  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import decision as dec  # noqa: E402
from v2engine import match  # noqa: E402
from v2engine.condition import effective_rating  # noqa: E402
from v2engine.couloirs import EXTERIEURS, lane  # noqa: E402
from v2engine.danger import danger, loss_cost  # noqa: E402
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2, in_penalty_area  # noqa: E402
from v2engine.joueur_libre import played_kind, zone_of  # noqa: E402
from v2engine.offside import is_clearly_offside, is_offside_position, pass_margin_m  # noqa: E402
from v2engine.offside import progress  # noqa: E402
from v2engine.possession import pass_success_probability, pass_travel_s, pressure  # noqa: E402

# --- seuils d'instrument (DEC-220 ; aucun n'est une constante produit) ---------------------------------------------
WIDE_POSTES = frozenset({"AG", "AD", "LB", "RB", "LWB", "RWB"})
FULLBACKS = frozenset({"LB", "RB", "LWB", "RWB"})
FREE_M = 9.0          # libre (bloc.FREE_M)
FREE_S2_M = 5.0       # sensibilité S2
OPEN_LANE = 0.7       # off_ball.OPEN_LANE_PROBABILITY
LANE_FREE_M = 5.0     # relevé large : libre à 5 m
BOOT = 2000
BOOT_SEED = 20261221
H1_POS, H1_POS_LOW, H1_NEG_HIGH = 0.20, 0.15, 0.10
H2_POS, H2_POS_LOW, H2_NEG_HIGH = 0.50, 0.45, 0.30
H3_POS, H3_NEG_BAND = -0.03, 0.02
TERM_MIN, TERM_SHARE = 0.02, 0.40
H2A_SHARE, H2A_MEDIAN = 0.50, 0.25
COMPONENTS = ("chance et keep", "danger de la case", "espace", "suite", "plan", "perte", "zone saturée", "rotation")
EPS = 1e-9


def _r(v, k=6):
    return None if v is None else round(v, k)


class _Relay:
    """Relais de `decision.PERCEPTION` : mêmes tirages, `gauss` notés."""

    def __init__(self, real) -> None:
        self._real, self.draws = real, []

    def gauss(self, mu, sigma):
        v = self._real.gauss(mu, sigma)
        self.draws.append(v)
        return v

    def __getattr__(self, name):
        return getattr(self._real, name)


# --- reconstitution du choix (copie de `decision.choose_action`, fonctions pures) -------------------------------------

def ladder(holder, players, goal, kw, options_eval, felt, draws, action):
    """Choix aux étapes S0 à S3 et contrôle S3 = choix du moteur. `options_eval` : retour de `evaluate_options`."""
    mode = kw["mode"]
    set_piece, one_touch, header = kw["set_piece"], kw["one_touch"], kw["header"]
    options = list(options_eval)
    if header:
        return None
    if not (set_piece or one_touch):
        options = options + dec.foot_clearance_options(holder, players, mode)
    if set_piece:
        options = [o for o in options if o.kind not in ("dribble", "take_on", "hook") and not o.anticipation] or options
    margin = 0.0 if set_piece or in_penalty_area(holder.team, holder.position) else dec.LONG_SHOT_MARGIN

    def cv(o):
        return o.value - margin if o.kind == "shot" else o.value
    best = max(options, key=cv)
    if len(options) == 1:
        return {"s": [best] * 4, "ok": _same(best, action), "sigma": 0.0, "appetite": 0.0, "options": options,
                "seen": {id(best): cv(best)}}
    opponents = [p for p in players if p.team != holder.team]
    gene = pressure(holder, opponents)
    share = dec.anticipation_share(holder)
    seen_opp = kw["seen_opponents"]
    real_dribbles = dec.dribble_options(holder, opponents, gene, mode, 1.0)
    direction = {real.point: i for i, real in enumerate(real_dribbles)}
    seen_world = opponents if seen_opp is None else seen_opp
    seen_as = {} if share >= 1.0 and seen_opp is None else {
        real.point: seen for real, seen in zip(real_dribbles, dec.dribble_options(holder, seen_world, gene, mode, share))}
    sigma = dec.perception_error(holder, gene) * max(abs(cv(best)), 1e-3)
    dribbles = [o for o in options if o.kind == "dribble"]
    others = [o for o in options if o.kind != "dribble"]
    appetite = dec.risk_appetite(holder) * max(abs(cv(best)), 1e-3)

    def seen_value(o):
        s = seen_as.get(o.point, o) if o.kind == "dribble" else o
        return s.value if s.seen_value is None else s.seen_value

    def pick(with_risk, with_noise, fresh):
        if dribbles:
            drive = max(dribbles, key=lambda o: seen_value(o)
                        + (felt[direction[o.point]] * sigma if with_noise else 0.0))
        else:
            drive = None
        cands = ([drive] if drive is not None else []) + others
        scored = []
        for k, o in enumerate(cands):
            v = seen_value(o)
            if with_risk and appetite and dec.is_risky_option(holder, o, goal):
                v += appetite
            if o.kind == "shot":
                v -= margin
            if with_noise:
                v += fresh[k]
            scored.append((v, k, o))
        return max(scored, key=lambda t: t[0])[2], len(cands)
    s1, n = pick(False, False, None)
    s2, _ = pick(True, False, None)
    fresh = draws[-n:] if len(draws) >= n else None
    s3 = pick(True, True, fresh)[0] if fresh is not None else None
    seen_map = {id(o): seen_value(o) - (margin if o.kind == "shot" else 0.0) for o in options}
    return {"s": [best, s1, s2, s3], "ok": s3 is not None and _same(s3, action), "sigma": sigma,
            "appetite": appetite, "options": options, "seen": seen_map}


def _same(option, action) -> bool:
    if option is None or option.kind != action.kind:
        return False
    t1, t2 = getattr(option, "target", None), getattr(action, "target", None)
    if (t1 is None) != (t2 is None) or (t1 is not None and t1.name != t2.name):
        return False
    return option.lofted == action.lofted and option.cross == action.cross and option.through == action.through \
        and option.spot == action.spot and option.backheel == action.backheel \
        and (option.kind != "dribble" or option.value == action.value)


# --- décomposition de la valeur d'une passe au sol (copie de `decision._pass_option`) ----------------------------------

def pass_parts(holder, option, opponents, seen_full, mode, held, margin, seen_line, gene, third_man):
    """Composantes d'une passe au sol (ni en l'air, ni centre, ni en profondeur) ; None si la copie ne retrouve pas la
    valeur du moteur à 1e-9 près."""
    mate, team = option.target, holder.team
    share = 0.0 if mode == dec.CONTRE_ATTAQUE else dec._FOLLOW_UP_SHARE
    success = pass_success_probability(holder, mate, opponents, option.backheel, option.one_touch)
    keep = success * (1.0 - dec.PRESSURE_KEEP_SHARE * pressure(mate, opponents))
    ahead = dec._from_own_goal(team, mate.position.x) > dec._from_own_goal(team, holder.position.x)
    cell = danger(mate.position, team)
    now = dec.receiver_space_danger(mate, opponents, pass_travel_s(holder.position.distance_to(mate.position))) \
        if ahead else cell
    future = now
    if share:
        line = dec.first_pressing_line(team, opponents) if third_man else None
        if line is not None and dec._from_own_goal(team, mate.position.x) > line:
            line = None

        def broken(n):
            return 1.0 + dec.THIRD_MAN_BONUS if line is not None and dec._from_own_goal(team, n.position.x) > line \
                else 1.0
        best_next = max((pass_success_probability(mate, n, opponents) * danger(n.position, team) * broken(n)
                         for n in seen_full if n.name != mate.name
                         and not is_clearly_offside(team, n.position, mate.position, opponents, margin, seen_line)),
                        default=0.0)
        if best_next > now:
            future = best_next
    plan = 1.0 + dec.PLAN_BONUS if mate.name == held and success >= OPEN_LANE else 1.0
    lost_at = Vec2((holder.position.x + mate.position.x) / 2.0, (holder.position.y + mate.position.y) / 2.0)
    reached = ((1.0 - share) * now + share * future) * plan
    crowd = dec.SATURATED_EXTRA_LOSS_PASS if pressure(mate, opponents) == 0.0 else 0.0
    zp = dec.zone_penalty(holder, mode, keep, reached, mate.position, opponents, crowd)
    rotk = dec.rotation_keep_probability(holder, gene, option.rotation_s)
    x = {"keep": keep, "cell": cell, "space": now - cell, "future": future, "plan": plan,
         "loss": loss_cost(lost_at, team), "zp": zp, "rotk": rotk, "share": share}
    return x if abs(compose(holder, mode, x) - option.value) <= EPS else None


def compose(holder, mode, x) -> float:
    here = danger(holder.position, holder.team)
    gw, lw = dec._TRANSITION_WEIGHTS[mode]
    reached = ((1.0 - x["share"]) * (x["cell"] + x["space"]) + x["share"] * x["future"]) * x["plan"]
    inner = x["keep"] * (here + gw * (reached - here)) - (1.0 - x["keep"]) * lw * x["loss"] - x["zp"]
    if x["rotk"] >= 1.0:
        return inner
    return x["rotk"] * inner - (1.0 - x["rotk"]) * lw * loss_cost(holder.position, holder.team)


def decompose(holder, mode, side, chosen) -> list[float]:
    """Écart choisi − côté en composantes additives (substitution dans l'ordre de `COMPONENTS`)."""
    keys = (("keep",), ("cell",), ("space",), ("future",), ("plan",), ("loss",), ("zp",), ("rotk",))
    cur = dict(side)
    if side["share"] != chosen["share"]:
        return []
    prev, out = compose(holder, mode, cur), []
    for group in keys:
        for k in group:
            cur[k] = chosen[k]
        v = compose(holder, mode, cur)
        out.append(v - prev)
        prev = v
    return out


def is_plain_ground(o) -> bool:
    return o.kind == "pass" and o.target is not None and not o.lofted and not o.cross and not o.through


# --- sonde ---------------------------------------------------------------------------------------------------------

class Probe:
    def __init__(self, dump: bool = False) -> None:
        self.set_piece = False
        self.now = 0.0
        self.last: dict[int, tuple] = {}  # id(action) -> (kw, options évaluées, felt, tirages, action)
        self.decisions: list[list] = []
        self.entries: list[list] = []
        self.passes: list[list] = []  # [équipe, couloir visé, tiers de largeur visé, poste visé, coup franc]
        self.last_third: dict[str, bool] = {}
        self.dump = dump
        self.snaps: list[dict] = []
        self.check = Counter()

    def install(self):
        real_choose, real_eval = match.choose_action, dec.evaluate_options
        real_record, real_audit = match._record_decision, match._audit_free_player
        probe = self
        captured: list = []

        def evaluate(*a, **k):
            out = real_eval(*a, **k)
            captured.append(out)
            return out

        def choose(holder, players, goal, keeper, mode=None, planned=None, felt=None, set_piece=False,
                   seen_opponents=None, one_touch=False, build_up=False, pressed=False, header=False, **kw):
            relay = _Relay(dec.PERCEPTION)
            real_p, real_line = dec.PERCEPTION, dec.perceived_defence_line
            lines: list = []

            def line_rec(*a, **k):  # ligne de hors-jeu perçue : tirée par le moteur, relevée telle quelle
                v = real_line(*a, **k)
                lines.append(v)
                return v
            dec.PERCEPTION, dec.evaluate_options, dec.perceived_defence_line = relay, evaluate, line_rec
            captured.clear()
            felt_in = felt if felt is not None else None
            try:
                action = real_choose(holder, players, goal, keeper, mode, planned, felt_in, set_piece, seen_opponents,
                                     one_touch, build_up, pressed, header, **kw)
            finally:
                dec.PERCEPTION, dec.evaluate_options, dec.perceived_defence_line = real_p, real_eval, real_line
            if captured and felt is not None:
                probe.last = {id(action): (dict(mode=mode, planned=planned, set_piece=set_piece,
                                                seen_opponents=seen_opponents, one_touch=one_touch, header=header,
                                                seen_line=lines[0] if lines else None),
                                           captured[-1], felt, list(relay.draws), action)}
            return action

        def record(decisions, memory, holder, rivals, action, now_s, set_piece):
            probe.set_piece, probe.now = set_piece, now_s
            return real_record(decisions, memory, holder, rivals, action, now_s, set_piece)

        def audit(decisions, holder, players, goal, action, seen_opponents):
            real_audit(decisions, holder, players, goal, action, seen_opponents)
            probe.on_decision(holder, players, goal, action)
            probe.set_piece = False

        match.choose_action, match._record_decision, match._audit_free_player = choose, record, audit

        def restore():
            match.choose_action, match._record_decision, match._audit_free_player = real_choose, real_record, real_audit
        return restore

    def on_decision(self, holder, players, goal, action) -> None:
        if holder.poste == "GK":
            return
        self.check["décisions"] += 1
        got = self.last.pop(id(action), None)
        audit = getattr(action, "audit", ())
        if got is None or not audit:
            self.check["sans capture"] += 1
            return
        kw, options_eval, felt, draws, _ = got
        lad = ladder(holder, players, goal, kw, options_eval, felt, draws, action)
        if lad is None:
            self.check["tête"] += 1
            return
        self.check["reconstitution identique"] += lad["ok"]
        if not lad["ok"]:
            self.check["reconstitution différente"] += 1
        target = getattr(action, "target", None)
        is_pass = action.kind == "pass" and target is not None
        aimed = (action.spot if action.spot is not None else target.position) if is_pass else None
        if is_pass:
            self.passes.append([holder.team, lane(holder.team, aimed.y), min(2, int(aimed.y / (PITCH_WIDTH_M / 3.0))),
                                target.poste, self.set_piece])
        hlane = lane(holder.team, holder.position.y)
        base = [round(self.now, 2), holder.name, holder.team, holder.poste, hlane,
                zone_of(holder.team, holder.position.x), self.set_piece, kw["one_touch"],
                played_kind(holder, action, goal), target.name if is_pass else None]
        detail = None
        if hlane not in EXTERIEURS and not self.set_piece:
            detail = self.detail(holder, players, goal, action, kw, lad, audit)
        self.decisions.append(base + [detail])
        if self.dump and detail is not None and detail["côté"]:
            self.snaps.append({"décision": len(self.decisions) - 1,
                               "porteur": [holder.name, holder.team, holder.poste, round(holder.position.x, 2),
                                           round(holder.position.y, 2)],
                               "joué": [action.kind, target.name if is_pass else None],
                               "joueurs": [[q.name, q.team, q.poste, round(q.position.x, 2), round(q.position.y, 2)]
                                           for q in players]})

    def detail(self, holder, players, goal, action, kw, lad, audit) -> dict | None:
        opponents = [p for p in players if p.team != holder.team]
        seen, onside, cand = audit[0], audit[1], audit[2]
        options = lad["options"]
        vision = effective_rating(holder, "Vision")
        reach = dec.vision_range_m(vision)
        sides = []
        for mate in players:
            if mate.team != holder.team or mate.name == holder.name or mate.poste == "GK":
                continue
            mlane = lane(mate.team, mate.position.y)
            if mlane not in EXTERIEURS:
                continue
            dmin = min((o.position.distance_to(mate.position) for o in opponents), default=99.0)
            if dmin < LANE_FREE_M and mate.poste not in WIDE_POSTES:
                continue
            chance = pass_success_probability(holder, mate, opponents)
            offside = is_offside_position(holder.team, mate.position, holder.position, opponents)
            passes = [o for o in options if o.kind == "pass" and o.target is not None and o.target.name == mate.name]
            ground = [o for o in passes if is_plain_ground(o) and not o.anticipation]
            best = max(ground, key=lambda o: o.value) if ground else None
            same_side = (mate.position.y - PITCH_WIDTH_M / 2.0) * (holder.position.y - PITCH_WIDTH_M / 2.0) > 0.0
            sides.append({"nom": mate.name, "poste": mate.poste, "dmin": _r(dmin, 2), "chance": _r(chance, 4),
                          "hj": offside, "vu": mate.name in seen, "loin": holder.position.distance_to(mate.position) > reach,
                          "nonhj": mate.name in onside, "cand": mate.name in cand, "val": _r(best.value if best else None),
                          "vue": _r(lad["seen"].get(id(best)) if best else None), "air": bool(passes) and not ground,
                          "dist": _r(holder.position.distance_to(mate.position), 2), "même": same_side,
                          "_opt": best})
        if not sides:
            return None
        axial = []
        h_goal = holder.position.distance_to(goal)
        for mate in players:
            if mate.team != holder.team or mate.name == holder.name or mate.poste == "GK" \
                    or lane(mate.team, mate.position.y) in EXTERIEURS or mate.position.distance_to(goal) >= h_goal:
                continue
            if min((o.position.distance_to(mate.position) for o in opponents), default=99.0) < FREE_M \
                    or is_offside_position(holder.team, mate.position, holder.position, opponents) \
                    or pass_success_probability(holder, mate, opponents) < OPEN_LANE:
                continue
            axial.append(mate.name)
        s = lad["s"]
        levels = [None if o is None else [o.kind, getattr(o.target, "name", None) if o.kind == "pass" else None,
                                          bool(o.kind == "pass" and (o.lofted or o.through))] for o in s]
        # décomposition : option de côté principale (meilleure passe au sol vers un ailier ou latéral évident) contre S0
        mode = kw["mode"]
        gene = pressure(holder, opponents)
        margin = pass_margin_m(vision)
        seen_line = kw["seen_line"]  # tirée par le moteur à cette décision (relevée, jamais retirée)
        seen_full = [p for p in players if p.name in onside]
        held = None
        if kw["planned"] is not None and mode != dec.CONTRE_ATTAQUE and options:
            plans = {o.plan for o in options if o.plan is not None}
            held = None if dec.PLAN_REFUSED in plans else kw["planned"]

        def parts(o):
            for tm in (False, True):
                x = pass_parts(holder, o, opponents, seen_full, mode, held, margin, seen_line, gene, tm)
                if x is not None:
                    return x
            return None
        for sd in sides:
            o = sd.pop("_opt")
            sd["parts"] = None
            if o is not None and sd["poste"] in WIDE_POSTES and is_plain_ground(s[0]) and s[0] is not o:
                xs, xc = parts(o), parts(s[0])
                if xs is None or xc is None:
                    self.check["décomposition introuvable"] += 1
                else:
                    self.check["décomposition retrouvée"] += 1
                    sd["parts"] = [_r(v, 9) for v in decompose(holder, mode, xs, xc)]
        return {"côté": sides, "axiales": axial, "étapes": levels, "ok": lad["ok"], "s0val": _r(s[0].value),
                "gene": gene > 0.0, "mode": mode, "decisions": round(effective_rating(holder, "Decisions"), 1),
                "risque_s1": dec.is_risky_option(holder, s[1], goal), "risque_s2": dec.is_risky_option(holder, s[2], goal),
                "appétit": _r(lad["appetite"]), "sigma": _r(lad["sigma"])}

    def observer(self, now_s, players, ball, scoring_team) -> None:
        name = ball.holder
        holder = next((p for p in players if p.name == name), None) if name is not None else None
        if holder is None or holder.poste == "GK":
            return
        inside = progress(holder.team, holder.position.x) >= 2.0 * PITCH_LENGTH_M / 3.0
        if inside and not self.last_third.get(holder.team, False):
            self.entries.append([round(now_s, 2), holder.team, lane(holder.team, holder.position.y),
                                 min(2, int(holder.position.y / (PITCH_WIDTH_M / 3.0)))])
        self.last_third[holder.team] = inside
        self.last_third["away" if holder.team == "home" else "home"] = False


def play(i: int, dump: bool = False) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe(dump)
    restore = probe.install()
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=90.0, observer=probe.observer)
    finally:
        restore()
    out = {"match": i, "empreinte": fingerprint(trace), "décisions": probe.decisions, "entrées": probe.entries,
           "passes": probe.passes, "contrôle": dict(probe.check),
           "témoins": {"buts": trace.home_goals + trace.away_goals, "tirs": len(trace.shots)}}
    if dump:
        out["instantanés"] = probe.snaps
    return out


# --- lecture -------------------------------------------------------------------------------------------------------
(B_T, B_NAME, B_TEAM, B_POSTE, B_LANE, B_TIERS, B_SETP, B_FIRST, B_PLAYED, B_TARGET, B_DETAIL) = range(11)
TIERS_P = ("tiers médian", "tiers offensif")
HORS_PORTEE, NON_REPEREE, RELANCE, HJ, CA, GESTE = ("hors portée", "non repérée", "relance longue seule",
                                                    "hors-jeu perçu", "contre-attaque", "geste")
MOINS, PERC, RISQUE, BRUIT = "moins bien notée", "perception 08", "goût du risque", "bruit de Decisions"
CAUSES = (HORS_PORTEE, NON_REPEREE, RELANCE, HJ, CA, GESTE, MOINS, PERC, RISQUE, BRUIT)


def evident(sd: dict, free: float = FREE_M, any_poste: bool = False) -> bool:
    return (any_poste or sd["poste"] in WIDE_POSTES) and sd["dmin"] >= free and sd["chance"] >= OPEN_LANE \
        and not sd["hj"]


def in_p(row: list, free: float = FREE_M, any_poste: bool = False, all_tiers: bool = False) -> list[dict]:
    """Options de côté évidentes de la décision si elle est dans P (variante), sinon liste vide."""
    d = row[B_DETAIL]
    if d is None or row[B_SETP] or (not all_tiers and row[B_TIERS] not in TIERS_P):
        return []
    return [sd for sd in d["côté"] if evident(sd, free, any_poste)]


def served(level, names: set) -> bool:
    return level is not None and level[0] == "pass" and level[1] in names


def principal(sides: list[dict]) -> dict:
    valued = [sd for sd in sides if sd["val"] is not None]
    return max(valued, key=lambda sd: sd["val"]) if valued else min(sides, key=lambda sd: sd["dist"])


def cause_of(row: list, sides: list[dict]) -> str:
    sd = principal(sides)
    names, lv = {s["nom"] for s in sides}, row[B_DETAIL]["étapes"]
    if not sd["vu"]:
        return RELANCE if sd["air"] else HORS_PORTEE if sd["loin"] else NON_REPEREE
    if not sd["nonhj"]:
        return HJ
    if not sd["cand"]:
        return CA
    if sd["val"] is None:
        return RELANCE if sd["air"] else GESTE
    if not served(lv[0], names):
        return MOINS
    if not served(lv[1], names):
        return PERC
    if not served(lv[2], names):
        return RISQUE
    return BRUIT


def episodes(decisions: list[list]) -> list[int]:
    out, ep, prev = [], 0, None
    for r in decisions:
        if r[B_NAME] != prev:
            ep += 1
        prev = r[B_NAME]
        out.append(ep)
    return out


def boot(per_match: list, stat, seed: int = BOOT_SEED) -> tuple[float, float, float]:
    """Statistique et IC à 95 % par bootstrap par match."""
    rng = random.Random(seed)
    n, vals = len(per_match), []
    for _ in range(BOOT):
        vals.append(stat([per_match[rng.randrange(n)] for _ in range(n)]))
    vals.sort()
    return stat(per_match), vals[int(0.025 * BOOT)], vals[int(0.975 * BOOT) - 1]


def ratio(pm, i=0, j=1) -> float:
    den = sum(p[j] for p in pm)
    return sum(p[i] for p in pm) / den if den else 0.0


def fmt(v) -> str:
    return f"{v[0]:.3f} [{v[1]:.3f} ; {v[2]:.3f}] (demi-largeur {(v[2] - v[1]) / 2:.3f})"


def p_rows(r: dict, **variant):
    for row in r["décisions"]:
        sides = in_p(row, **variant)
        if sides:
            yield row, sides


def i1_per_match(results, level: int = 3, **variant) -> list[tuple[int, int]]:
    out = []
    for r in results:
        a = b = 0
        for row, sides in p_rows(r, **variant):
            b += 1
            a += served(row[B_DETAIL]["étapes"][level], {s["nom"] for s in sides})
        out.append((a, b))
    return out


def ladder_report(results, label: str, filt=lambda row, sides: True) -> dict:
    pm = []
    for r in results:
        c = [0, 0, 0, 0, 0]
        for row, sides in p_rows(r):
            if not filt(row, sides):
                continue
            names = {s["nom"] for s in sides}
            c[4] += 1
            for k in range(4):
                c[k] += served(row[B_DETAIL]["étapes"][k], names)
        pm.append(c)
    out = {}
    for k, name in enumerate(("S0", "S1", "S2", "S3")):
        out[name] = ratio(pm, k, 4)
    diffs = {"Δ08": (1, 0), "Δrisque": (2, 1), "Δbruit": (3, 2), "Δtotal": (3, 0)}
    print(f"  {label} : n = {sum(c[4] for c in pm)} ; I1 S0 {out['S0']:.3f}, S1 {out['S1']:.3f}, S2 {out['S2']:.3f}, "
          f"S3 {out['S3']:.3f}")
    for name, (a, b) in diffs.items():
        v = boot(pm, lambda p, a=a, b=b: ratio(p, a, 4) - ratio(p, b, 4), BOOT_SEED + 7)
        out[name] = v
        print(f"    {name} : {fmt(v)}")
    return out


def classify(v, pos, pos_low, neg_high) -> str:
    if v[0] >= pos and v[1] >= pos_low:
        return "positive"
    if v[2] < neg_high:
        return "négative"
    return "ambiguë"


def analyse(results: list[dict], prints: str | None = None) -> None:
    results = sorted(results, key=lambda r: r["match"])
    n = len(results)
    print(f"matchs : {n}")
    if prints:
        with open(prints, encoding="utf-8") as f:
            d = json.load(f)
        ref = {m["match"]: m["empreinte"] for m in (d["matchs"] if isinstance(d, dict) else d)}
        print(f"empreintes identiques à {os.path.basename(prints)} : "
              f"{sum(1 for r in results if ref.get(r['match']) == r['empreinte'])}/{n}")
    chk = Counter()
    for r in results:
        chk.update(r["contrôle"])
    print("contrôle : " + ", ".join(f"{k} {v}" for k, v in sorted(chk.items())))
    ok = chk["reconstitution identique"] == chk["décisions"] - chk["sans capture"] - chk["tête"]
    print(f"reconstitution du choix : {'100,0 %' if ok and not chk['reconstitution différente'] else 'ÉCART'}")
    print(f"témoins : buts {sum(r['témoins']['buts'] for r in results) / n:.2f}, "
          f"tirs {sum(r['témoins']['tirs'] for r in results) / n:.2f} par match")

    # I1 et I1e
    pm = i1_per_match(results)
    n_p = sum(b for _, b in pm)
    print(f"\nP : {n_p} décisions ({n_p / n:.1f} par match)")
    print(f"I1 servie (décision) : {fmt(boot(pm, ratio))}")
    pe = []
    for r in results:
        eps = episodes(r["décisions"])
        hit: dict[int, bool] = {}
        for row, ep in zip(r["décisions"], eps):
            sides = in_p(row)
            if sides:
                hit[ep] = hit.get(ep, False) or served(row[B_DETAIL]["étapes"][3], {s["nom"] for s in sides})
        pe.append((sum(hit.values()), len(hit)))
    print(f"I1e servie (épisode) : {fmt(boot(pe, ratio))} ; {sum(b for _, b in pe)} épisodes")

    # échelle
    print("\néchelle contrefactuelle (I1 à chaque étape, points) :")
    lad = ladder_report(results, "P")

    # causes
    causes_pm, unserved = [], 0
    gaps, rels, covered = [], [], 0
    played = Counter()
    for r in results:
        c = Counter()
        for row, sides in p_rows(r):
            names = {s["nom"] for s in sides}
            if served(row[B_DETAIL]["étapes"][3], names):
                continue
            cause = cause_of(row, sides)
            c[cause] += 1
            c["_n"] += 1
            played[(row[B_TIERS], row[B_PLAYED])] += 1
            if cause == MOINS:
                sd = principal(sides)
                if sd["parts"]:
                    covered += 1
                    gaps.append(sd["parts"])
                    s0, sv = row[B_DETAIL]["s0val"], sd["val"]
                    rels.append((s0 - sv) / max(abs(s0), abs(sv), 1e-12))
        causes_pm.append(c)
        unserved += c["_n"]
    print(f"\ncauses de l'option principale, décisions non servies : {unserved} ({unserved / n:.1f} par match)")
    shares = {}
    for cause in CAUSES:
        v = boot(causes_pm, lambda p, cause=cause: sum(x[cause] for x in p) / max(1, sum(x["_n"] for x in p)),
                 BOOT_SEED + 3)
        shares[cause] = v
        print(f"  {cause:<22} {fmt(v)}")
    h1 = boot(causes_pm, lambda p: sum(x[HORS_PORTEE] + x[NON_REPEREE] for x in p) / max(1, sum(x["_n"] for x in p)),
              BOOT_SEED + 3)
    h2 = shares[MOINS]
    print(f"  H1 (hors portée + non repérée) : {fmt(h1)}")
    print("\nce qui est joué à la place (décisions non servies) :")
    for (tiers, kind), k in sorted(played.items(), key=lambda kv: -kv[1])[:14]:
        print(f"  {tiers:<15} {kind:<20} {k / max(1, unserved):.3f}")

    # I4
    moins = sum(c[MOINS] for c in causes_pm)
    print(f"\nI4 décomposition (« moins bien notée » dont le choix S0 est une passe au sol) : {covered} sur {moins} "
          f"({covered / max(1, moins):.3f})")
    sub = "sans objet"
    if gaps:
        tot = sum(sum(g) for g in gaps)
        comp = [sum(g[k] for g in gaps) / tot for k in range(len(COMPONENTS))] if tot else [0.0] * len(COMPONENTS)
        for name, sh in zip(COMPONENTS, comp):
            print(f"  {name:<18} {sh:+.3f}")
        med = statistics.median(rels)
        print(f"  écart relatif médian : {med:.3f} ; écart moyen {tot / len(gaps):.6f}")
        model = comp[1] + comp[2] + comp[3]
        safe = comp[0] + comp[5]
        sub = "H2a" if model >= H2A_SHARE and med <= H2A_MEDIAN else "H2b" if safe >= H2A_SHARE else "mixte"
        print(f"  espace + suite + case {model:.3f} ; chance et keep + perte {safe:.3f} -> sous-lecture {sub}")

    # strates
    print("\nstrates (I1 servie ; part « moins bien notée » parmi les non servies) :")
    strata = {
        "tiers": lambda row, sides: row[B_TIERS],
        "côté": lambda row, sides: "côté du ballon" if principal(sides)["même"] else "côté opposé",
        "poste": lambda row, sides: "latéral" if principal(sides)["poste"] in FULLBACKS else "ailier",
        "mode": lambda row, sides: str(row[B_DETAIL]["mode"]),
        "gêné": lambda row, sides: "gêné" if row[B_DETAIL]["gene"] else "libre",
        "Decisions": lambda row, sides: "< 55" if row[B_DETAIL]["decisions"] < 55 else "55-75"
        if row[B_DETAIL]["decisions"] <= 75 else "> 75",
    }
    for label, key in strata.items():
        agg = defaultdict(lambda: [0, 0, 0, 0])
        for r in results:
            for row, sides in p_rows(r):
                k = key(row, sides)
                s = served(row[B_DETAIL]["étapes"][3], {x["nom"] for x in sides})
                agg[k][0] += s
                agg[k][1] += 1
                if not s:
                    agg[k][2] += 1
                    agg[k][3] += cause_of(row, sides) == MOINS
        print(f"  {label} : " + " ; ".join(f"{k} {a / b:.3f} (n {b}, moins {m / max(1, u):.2f})"
                                          for k, (a, b, u, m) in sorted(agg.items())))
    print("\nsignatures de H3 :")
    for band, f in (("Decisions < 55", lambda row, s: row[B_DETAIL]["decisions"] < 55),
                    ("Decisions 55-75", lambda row, s: 55 <= row[B_DETAIL]["decisions"] <= 75),
                    ("Decisions > 75", lambda row, s: row[B_DETAIL]["decisions"] > 75),
                    ("choix S2 risqué", lambda row, s: row[B_DETAIL]["risque_s2"]),
                    ("choix S2 non risqué", lambda row, s: not row[B_DETAIL]["risque_s2"])):
        ladder_report(results, band, f)

    # sensibilités
    print("\nsensibilités (I1 servie) :")
    for label, variant in (("S1 tout poste en couloir extérieur", {"any_poste": True}),
                           ("S2 libre à 5 m", {"free": FREE_S2_M}), ("S3 tiers défensif compris", {"all_tiers": True})):
        v = boot(i1_per_match(results, **variant), ratio)
        print(f"  {label} : {fmt(v)} ; n {sum(b for _, b in i1_per_match(results, **variant))}")
    s4 = []
    for r in results:
        a = b = 0
        prev_name, prev_sides = None, set()
        for row in r["décisions"]:
            sides = in_p(row)
            names = {s["nom"] for s in sides}
            if sides and row[B_NAME] == prev_name and names & prev_sides:
                b += 1
                a += served(row[B_DETAIL]["étapes"][3], names)
            prev_name, prev_sides = row[B_NAME], names
        s4.append((a, b))
    print(f"  S4 option évidente deux décisions de suite : {fmt(boot(s4, ratio))} ; n {sum(b for _, b in s4)}")
    bands = Counter()
    served5 = Counter()
    for r in results:
        for row in r["décisions"]:
            d = row[B_DETAIL]
            if d is None or row[B_SETP] or row[B_TIERS] not in TIERS_P:
                continue
            for sd in d["côté"]:
                if sd["poste"] in WIDE_POSTES and sd["dmin"] >= FREE_M and not sd["hj"] and sd["chance"] < OPEN_LANE:
                    band = "< 20 m" if sd["dist"] < 20 else "20-30 m" if sd["dist"] < 30 else "30-40 m" \
                        if sd["dist"] < 40 else "> 40 m"
                    bands[band] += 1
                    served5[band] += d["étapes"][3] is not None and d["étapes"][3][1] == sd["nom"]
    print("  S5 ailier ou latéral libre à 9 m, passe au sol < 0,7 (par match ; servi) : "
          + " ; ".join(f"{b} {bands[b] / n:.1f} ({served5[b] / max(1, bands[b]):.3f})"
                       for b in ("< 20 m", "20-30 m", "30-40 m", "> 40 m")))
    ax = [0, 0, 0]
    for r in results:
        for row, sides in p_rows(r):
            axn = set(row[B_DETAIL]["axiales"])
            if not axn:
                continue
            ax[0] += 1
            ax[1] += served(row[B_DETAIL]["étapes"][3], {s["nom"] for s in sides})
            ax[2] += served(row[B_DETAIL]["étapes"][3], axn)
    print(f"  P_ax décisions de P avec une option axiale évidente : {ax[0]} ; côté servi {ax[1] / max(1, ax[0]):.3f}, "
          f"axe servi {ax[2] / max(1, ax[0]):.3f}")

    # structure
    lanes, thirds, entries_l, entries_t = Counter(), Counter(), Counter(), Counter()
    wide_rx = total_rx = 0
    for r in results:
        for team, ln, third, poste, setp in r["passes"]:
            if setp:
                continue
            lanes[ln] += 1
            thirds[third] += 1
            total_rx += 1
            wide_rx += poste in WIDE_POSTES
        for _, team, ln, third in r["entrées"]:
            entries_l[ln] += 1
            entries_t[third] += 1
    tl, te = sum(lanes.values()) or 1, sum(entries_l.values()) or 1
    print("\nstructure (jeu ouvert) :")
    print("  passes par couloir visé (extérieur, demi-espace, axe, demi-espace, extérieur) : "
          + " / ".join(f"{lanes[k] / tl:.3f}" for k in range(5)))
    print("  passes par tiers de largeur : " + " / ".join(f"{thirds[k] / tl:.3f}" for k in range(3))
          + f" ; reçues par ailiers et latéraux {wide_rx / max(1, total_rx):.3f}")
    print("  entrées dans le dernier tiers par couloir : " + " / ".join(f"{entries_l[k] / te:.3f}" for k in range(5))
          + " ; par tiers de largeur : " + " / ".join(f"{entries_t[k] / te:.3f}" for k in range(3))
          + f" ({te / n:.1f} par match)")

    # puissance et issues
    half = max((v[2] - v[1]) / 2 for v in shares.values())
    half_d = max((lad[k][2] - lad[k][1]) / 2 for k in ("Δ08", "Δrisque", "Δbruit", "Δtotal"))
    power = n_p >= 3000 and unserved >= 2000 and half <= 0.03 and half_d <= 0.015
    print(f"\npuissance : P {n_p} (>= 3 000), non servies {unserved} (>= 2 000), demi-largeur max des causes "
          f"{half:.3f} (<= 0,030), des Δ {half_d:.3f} (<= 0,015) -> {'tenue' if power else 'NON TENUE'}")
    v = lad["Δtotal"]
    h3 = "positive" if v[0] <= H3_POS and v[2] < 0.0 else "négative" \
        if (v[1] >= -H3_NEG_BAND and v[2] <= H3_NEG_BAND) or v[0] > 0.0 else "ambiguë"
    print(f"H1 : {classify(h1, H1_POS, H1_POS_LOW, H1_NEG_HIGH)} ; H2 : {classify(h2, H2_POS, H2_POS_LOW, H2_NEG_HIGH)}"
          f" (sous-lecture {sub}) ; H3 : {h3}")
    if h3 == "positive":
        for k in ("Δ08", "Δrisque", "Δbruit"):
            t = lad[k]
            carrier = abs(t[0]) >= TERM_MIN and (t[2] < 0.0 or t[1] > 0.0) and abs(t[0]) >= TERM_SHARE * abs(v[0])
            print(f"  terme {k} porteur : {carrier}")


# --- autotest et exemples ------------------------------------------------------------------------------------------

def autotest() -> None:
    from dataclasses import replace
    from tests.scenes import player
    from v2engine import flux
    goal = Vec2(PITCH_LENGTH_M, 34.0)

    def scene(vision, wing):
        holder = replace(player("H", x=40.0, y=34.0, poste="MC", Vision=vision, Decisions=55), facing=Vec2(1.0, 0.0))
        rivals = [player("R1", "away", x=46.0, y=36.0), player("R2", "away", x=90.0, y=50.0, poste="DC"),
                  player("R3", "away", x=92.0, y=60.0, poste="DC"), player("G", "away", x=103.0, y=34.0, poste="GK")]
        return holder, [holder, player("N", x=34.0, y=40.0, poste="MDC"), player("AG", x=wing[0], y=wing[1], poste="AG"),
                        *rivals]
    for vision, wing, expect in ((55, (65.0, 10.0), HORS_PORTEE), (95, (55.0, 6.0), None)):
        holder, players = scene(vision, wing)
        probe = Probe()
        restore = probe.install()
        try:
            flux.seed_streams(1)
            action = match.choose_action(holder, players, goal, None, None, None, {}, False, None)
            probe.on_decision(holder, players, goal, action)
        finally:
            restore()
        assert probe.check["reconstitution identique"] == 1, probe.check
        row = probe.decisions[-1]
        assert row[B_TIERS] == "tiers médian" and row[B_LANE] not in EXTERIEURS, row
        sides = in_p(row)
        assert [s["nom"] for s in sides] == ["AG"], row[B_DETAIL]
        if expect is not None:
            assert not served(row[B_DETAIL]["étapes"][3], {"AG"}) and cause_of(row, sides) == expect, row[B_DETAIL]
        else:
            assert sides[0]["vu"] and sides[0]["val"] is not None, sides
            got = cause_of(row, sides) if not served(row[B_DETAIL]["étapes"][3], {"AG"}) else "servie"
            print(f"  ailier vu (Vision 95) : {got} ; étapes {row[B_DETAIL]['étapes']}")
    # ailier marqué : hors de P
    holder, players = scene(95, (55.0, 6.0))
    players.append(player("R4", "away", x=56.0, y=8.0, poste="DD"))
    probe = Probe()
    restore = probe.install()
    try:
        flux.seed_streams(1)
        action = match.choose_action(holder, players, goal, None, None, None, {}, False, None)
        probe.on_decision(holder, players, goal, action)
    finally:
        restore()
    assert not in_p(probe.decisions[-1]), probe.decisions[-1][B_DETAIL]
    # décomposition : somme des composantes = écart
    x1 = {"keep": 0.8, "cell": 0.02, "space": 0.005, "future": 0.03, "plan": 1.0, "loss": 0.01, "zp": 0.0, "rotk": 1.0,
          "share": 0.4}
    x2 = dict(x1, keep=0.95, cell=0.03, space=0.0, future=0.02, rotk=0.9)
    h = player("H", x=40.0, y=34.0)
    assert abs(sum(decompose(h, None, x1, x2)) - (compose(h, None, x2) - compose(h, None, x1))) < 1e-12
    print("  OK")


def _play_dump(i: int) -> dict:
    return play(i, dump=True)


def exemples(start: int, count: int, workers: int) -> None:
    """Cinq décisions de P servies et cinq non servies, positions et étapes, pour la vérification à la main."""
    with ProcessPoolExecutor(max(1, min(workers, count))) as pool:
        results = list(pool.map(_play_dump, range(start, start + count)))
    print("empreintes : " + ", ".join(f"{r['match']} {r['empreinte'][:12]}" for r in results))
    chk = Counter()
    for r in results:
        chk.update(r["contrôle"])
    print("contrôle : " + ", ".join(f"{k} {v}" for k, v in sorted(chk.items())))
    for label, want in (("servies", True), ("non servies", False)):
        picked = []
        for r in results:
            snaps = {s["décision"]: s for s in r["instantanés"]}
            for k, row in enumerate(r["décisions"]):
                sides = in_p(row)
                if sides and served(row[B_DETAIL]["étapes"][3], {s["nom"] for s in sides}) == want and k in snaps:
                    picked.append((r, row, sides, snaps[k]))
        print(f"\n== {label} : {len(picked)} décisions, 5 premières (une sur {max(1, len(picked) // 5)})")
        for r, row, sides, s in picked[::max(1, len(picked) // 5)][:5]:
            d = row[B_DETAIL]
            cause = "" if want else cause_of(row, sides)
            print(f"match {r['match']} t={row[B_T]} {row[B_POSTE]} couloir {row[B_LANE]} {row[B_TIERS]} joué "
                  f"{row[B_PLAYED]} -> {row[B_TARGET]} ; étapes {d['étapes']} ; cause {cause}")
            print(f"   S0 val {d['s0val']} sigma {d['sigma']} appétit {d['appétit']} Decisions {d['decisions']}")
            for sd in sides:
                print(f"   côté {sd}")
            print(f"   porteur {s['porteur']}")
            for q in s["joueurs"]:
                if q[2] != "GK":
                    print(f"     {'ATT' if q[1] == s['porteur'][1] else 'DEF'} {q[0][:18]:<18} {q[2]:<4} "
                          f"({q[3]:6.2f}, {q[4]:5.2f})")


def main(argv: list[str]) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=2)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--json")
    parser.add_argument("--analyse")
    parser.add_argument("--empreintes")
    parser.add_argument("--autotest", action="store_true")
    parser.add_argument("--exemples", type=int)
    parser.add_argument("--nombre", type=int, default=1)
    args = parser.parse_args(argv)
    print("autotest (scènes et décomposition) :")
    autotest()
    if args.autotest:
        return
    if args.exemples is not None:
        exemples(args.exemples, args.nombre, args.processus)
        return
    if args.analyse:
        with open(args.analyse, encoding="utf-8") as f:
            analyse(json.load(f), args.empreintes)
        return
    started = time.perf_counter()
    indices = list(range(args.debut, args.debut + args.matchs))
    workers = max(1, min(args.processus, args.matchs))
    if workers == 1:
        results = [play(i) for i in indices]
    else:
        with ProcessPoolExecutor(workers) as pool:
            results = list(pool.map(play, indices))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False)
    analyse(results, args.empreintes)
    print(f"durée : {(time.perf_counter() - started) / 60.0:.1f} min")


if __name__ == "__main__":
    main(sys.argv[1:])
