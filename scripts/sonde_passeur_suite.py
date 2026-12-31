r"""Calcul à blanc : si le passeur imaginait la meilleure suite de chaque partenaire, passer ou avancer, qui servirait-il ? (V2, ticket
v2-realisme/L190f, DEC-348). Moteur inchangé, lecture seule.

Chaque décision du porteur, ballon en jeu, est rejugée avec les mêmes options et les mêmes tirages (`sonde_passeur_a_blanc`) : valeurs du moteur
(témoin), valeurs de la règle, et, sans vote, règle avec le centre imaginé. La suite du match n'est pas rejouée : le calcul sert à refuser,
jamais à valider. Contrat et seuils : fiche du ticket.

Usage :
  uv run python -m scripts.sonde_passeur_suite jouer 36 --debut 12488 --processus 4 --json suite.json
  uv run python -m scripts.sonde_passeur_suite reunir a.json b.json --json suite.json
  uv run python -m scripts.sonde_passeur_suite lire --json suite.json"""

from __future__ import annotations

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)

import argparse
import math
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace

import numpy as np

from scripts import sonde_choix_passeur as cp
from scripts import sonde_espace_receveur as se
from scripts import sonde_offre_choix as oc
from scripts import sonde_passeur_a_blanc as blank
from scripts.graines_validation import check_series
from v2engine import decision as dec
from v2engine import match
from v2engine.bloc import FREE_M
from v2engine.condition import effective_rating
from v2engine.couloirs import EXTERIEURS, lane
from v2engine.danger import danger
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2, in_penalty_area
from v2engine.joueur_libre import zone_of
from v2engine.movement import max_speed_mps
from v2engine.off_ball import OPEN_LANE_PROBABILITY
from v2engine.offside import is_clearly_offside, is_offside_position
from v2engine.possession import IDEAL_ARRIVAL_MPS, MAX_PASS_MPS, pass_success_probability, pass_travel_s, pressure

SIDE_POSTES = frozenset({"AG", "AD", "LB", "RB", "LWB", "RWB"})
SIDES = ("moteur", "règle", "règle et centre")  # la dernière sans vote
FIGURES = ("décisions", "passes", "conduites", "P", "P servie", "au sol", "au sol vers une aile", "au sol, retrait de 10 m ou plus", "avance de liberté",
           "vers l'avant", "contre-attaque, P", "contre-attaque, P servie", "poche", "poche, libre")
F = {n: k for k, n in enumerate(FIGURES)}
RATIOS = {"B1, ailier ou latéral libre servi": ("P servie", "P"), "B2, passes au sol vers une aile": ("au sol vers une aile", "au sol"),
          "B3, passes au sol qui reculent de 10 m ou plus": ("au sol, retrait de 10 m ou plus", "au sol"), "B4, avance de liberté du visé (m)": ("avance de liberté", "au sol"),
          "B5, part de passes": ("passes", "décisions"), "B5, part de conduites": ("conduites", "décisions"),
          "passes au sol vers l'avant": ("vers l'avant", "au sol"), "contre-attaque, ailier ou latéral libre servi": ("contre-attaque, P servie", "contre-attaque, P"),
          "D-59, visé devant la surface libre à 5 m, au départ": ("poche, libre", "poche")}
VOTING = tuple(RATIOS)[:6]
BACK_M, POCKET_FREE_M = 10.0, 5.0
B1_MIN, B2_MIN, MIN_P, COPY_TOL = 0.010, 0.011, 10_000, 1e-12
BASES, BASE_TOL = {"B1, ailier ou latéral libre servi": 0.175, "B2, passes au sol vers une aile": 0.235}, 0.02  # L189, L190e ; côté moteur
SEEDS = range(12488, 12524)
WAYS, LANES, NEAR_M = ("devant", "à côté", "derrière"), oc.ZONE_NAMES, (5.0, 9.0)
RUN_OR_PASS = ("aucune suite", "passe suivante", *(f"course à {a:g}°" for a in dec.DRIBBLE_DIRECTIONS_DEG))
GOAL_Y = PITCH_WIDTH_M / 2.0


# --- la règle ---------------------------------------------------------------------------------------------------------------------

def reached_by_run(mate, opponents, heading: Vec2, delay_s: float, racing: bool = True) -> Vec2 | None:
    """`decision.free_point`, dont l'adversaire monte en vitesse (`decision.race_arrival_s`) si `racing`."""
    speed, reached = max_speed_mps(effective_rating(mate, "Pace")) * dec.dribble_speed_factor(mate, 0.0), None
    for k in range(1, int(dec.DRIBBLE_REACH_M / dec.DRIBBLE_STEP_M) + 1):
        point = mate.position + heading * (k * dec.DRIBBLE_STEP_M)
        if not (0.0 <= point.x <= PITCH_LENGTH_M and 0.0 <= point.y <= PITCH_WIDTH_M):
            break
        limit = delay_s + k * dec.DRIBBLE_STEP_M / speed + dec.DRIBBLE_MARGIN_S
        if any(arrives_before(o, point, limit) if racing else dec.arrival_s(o, point, 1.0) < limit for o in opponents):
            break
        reached = point
    return reached


def arrives_before(o, point: Vec2, limit: float) -> bool:
    """`race_arrival_s(o, point) < limit` ; la vitesse maximale tenue d'emblée minore ce temps et évite le calcul long."""
    top = max_speed_mps(effective_rating(o, "Pace"))
    if o.velocity.length() <= top and dec.arrival_s(o, point, 1.0) >= limit:
        return False
    return dec.race_arrival_s(o, point) < limit


def best_run(mate, opponents, flight_s: float) -> tuple[float, int] | None:
    """Meilleure course balle au pied parmi les cinq directions du dribbleur : chance de garder x danger atteint, et la direction."""
    keep, forward, best = dec.keep_ball_probability(mate, 0.0), 1.0 if mate.team == "home" else -1.0, None
    for k, angle in enumerate(dec.DRIBBLE_DIRECTIONS_DEG):
        rad = math.radians(angle)
        end = reached_by_run(mate, opponents, Vec2(forward * math.cos(rad) if abs(angle) < 90.0 else 0.0, math.sin(rad)), flight_s)
        if end is not None:
            v = keep * danger(end, mate.team)
            best = (v, k) if best is None or v > best[0] else best
    return best


def best_cross(mate, opponents, seen_full, margin, seen_line) -> float:
    """Centre imaginé du receveur, sans vote : meilleur coéquipier de champ vu dans la surface ; 0 s'il n'est pas en place de centrer."""
    goal = Vec2(PITCH_LENGTH_M if mate.team == "home" else 0.0, GOAL_Y)
    if not dec.in_cross_zone(mate.position, goal):
        return 0.0
    return max((pass_success_probability(mate, n, opponents, lofted=True, cross=True) * dec.LONG_BALL_WON * danger(n.position, mate.team)
                for n in seen_full if n.name != mate.name and n.poste != "GK" and in_penalty_area(mate.team, n.position)
                and not is_clearly_offside(mate.team, n.position, mate.position, opponents, margin, seen_line)), default=0.0)


def values(holder, mate, opponents, seen_full, team, mode, share, held, margin, seen_line, gene, turn, backheel, one_touch=False, lofted=False, third_man=False,
           cross=False, arrival_mps=IDEAL_ARRIVAL_MPS, through=False, read=1.0, header_cap_mps=None, header_spread=1.0) -> tuple[float, float, float, int]:
    """(formule du moteur, règle, règle et centre, `RUN_OR_PASS` de la règle) d'une passe : copie de `decision._pass_option`."""
    success = pass_success_probability(holder, mate, opponents, lofted=True, cross=cross) * dec.LONG_BALL_WON if lofted \
        else pass_success_probability(holder, mate, opponents, backheel, one_touch, arrival_mps=arrival_mps, through=through, header_cap_mps=header_cap_mps,
                                      header_spread=header_spread) * read
    if lofted and not cross and dec.launch_blocked(holder, mate.position, opponents):
        success *= 1.0 - dec.LAUNCH_BLOCK_PROBABILITY
    keep = success * (1.0 - dec.PRESSURE_KEEP_SHARE * pressure(mate, opponents))
    case, here = danger(mate.position, team), danger(holder.position, team)
    flight = pass_travel_s(holder.position.distance_to(mate.position), MAX_PASS_MPS if header_cap_mps is None else header_cap_mps, arrival_mps)
    ahead = dec._from_own_goal(team, mate.position.x) > dec._from_own_goal(team, holder.position.x)
    now = dec.receiver_space_danger(mate, opponents, flight) if ahead and not lofted and not through else case
    follow = 0.0
    if share:
        line = dec.first_pressing_line(team, opponents) if third_man else None
        if line is not None and dec._from_own_goal(team, mate.position.x) > line:
            line = None
        follow = max((pass_success_probability(mate, n, opponents) * danger(n.position, team)
                      * (1.0 + dec.THIRD_MAN_BONUS if line is not None and dec._from_own_goal(team, n.position.x) > line else 1.0)
                      for n in seen_full if n.name != mate.name and not is_clearly_offside(team, n.position, mate.position, opponents, margin, seen_line)), default=0.0)
    lost_at = mate.position if lofted else Vec2((holder.position.x + mate.position.x) / 2.0, (holder.position.y + mate.position.y) / 2.0)
    crowd = dec.SATURATED_EXTRA_LOSS_PASS if not (lofted or cross) and pressure(mate, opponents) == 0.0 else 0.0
    rotation = dec.rotation_keep_probability(holder, gene, turn)

    def worth(reached: float) -> float:
        if mate.name == held and success >= OPEN_LANE_PROBABILITY:
            reached *= 1.0 + dec.PLAN_BONUS
        return dec.with_rotation(dec.option_value(holder, mode, keep, reached, lost_at) - dec.zone_penalty(holder, mode, keep, reached, mate.position, opponents, crowd),
                                 holder, mode, rotation)
    engine = worth((1.0 - share) * now + share * (follow if follow > now else now))
    if lofted or cross or through:
        return engine, engine, engine, 0
    run = best_run(mate, opponents, flight)
    by_pass, by_run = max(0.0, follow - case), 0.0 if run is None else max(0.0, run[0] - max(case, here))
    by_cross = max(0.0, best_cross(mate, opponents, seen_full, margin, seen_line) - case)

    def imagined(gain: float) -> float:
        weight = dec._FOLLOW_UP_SHARE if gain > 0.0 else share  # sans suite : même calcul que le moteur, au bit près
        return worth((1.0 - weight) * case + weight * (case + gain))
    why = 0 if by_pass == by_run == 0.0 else 1 if by_pass >= by_run else 2 + run[1]
    return engine, imagined(max(by_pass, by_run)), imagined(max(by_pass, by_run, by_cross)), why


class Three(blank.Both):
    """Valeur du moteur ; `new` : avec la règle ; `cross` : avec la règle et le centre."""
    cross: float


def cross_value(v: float) -> float:
    return getattr(v, "cross", v)


# --- sonde ------------------------------------------------------------------------------------------------------------------------

def side_options(holder, players, opponents) -> set[str]:
    """Ailiers et latéraux libres du porteur : population P de la fiche (définition I1 du L189) ; vide hors de P."""
    if holder.poste == "GK" or lane(holder.team, holder.position.y) in EXTERIEURS or zone_of(holder.team, holder.position.x) == "tiers défensif":
        return set()
    return {m.name for m in players if m.team == holder.team and m.name != holder.name and m.poste in SIDE_POSTES and lane(m.team, m.position.y) in EXTERIEURS
            and all(o.position.distance_to(m.position) >= FREE_M for o in opponents)
            and pass_success_probability(holder, m, opponents) >= OPEN_LANE_PROBABILITY
            and not is_offside_position(m.team, m.position, holder.position, opponents)}


class SuiteProbe(blank.BlankProbe):
    def __init__(self, seed: int, keep_cases: bool = False) -> None:
        super().__init__(seed, keep_cases)
        self.table = np.zeros((len(SIDES), len(FIGURES)))
        self.tranches = np.zeros((len(SIDES), 3, 3, 3), int)  # passes au sol : sens x couloir x adversaire du visé
        self.copied = {"options": 0, "copie identique": 0}
        self.whys = np.zeros(len(RUN_OR_PASS), int)
        self.seconds = [0.0, 0.0]  # moteur, copie et règle
        self.mode: str | None = None

    def twice(self, real_option):
        def option(*args, **kwargs):
            t0 = time.perf_counter()
            out = real_option(*args, **kwargs)
            t1 = time.perf_counter()
            engine, rule, cross, why = values(*args, **kwargs)
            self.seconds = [self.seconds[0] + t1 - t0, self.seconds[1] + time.perf_counter() - t1]
            self.copied["options"] += 1
            self.copied["copie identique"] += abs(engine - out.value) <= COPY_TOL
            if not (out.lofted or out.cross or kwargs.get("through")):
                self.whys[why] += 1
            v = Three(out.value, rule)
            v.cross = cross
            return replace(out, value=v)
        return option

    def install(self):
        restore, real_choose, real_execute = super().install(), match.choose_action, match._execute

        def choose(holder, players, goal, keeper, mode=None, *args, **kwargs):
            self.mode = mode
            return real_choose(holder, players, goal, keeper, mode, *args, **kwargs)

        def execute(ball, holder, action, players, rivals, goal, keeper, now_s, *args, **kwargs):
            if action.kind == "shot":  # D-140 : la passe suivie d'un tir de son équipe est écartée, comme au L43a
                for one, team, since, *_ in self.follow:
                    if holder.team == team and now_s - since <= cp.LOST_S + 1e-9:
                        one["tir"] = True
            return real_execute(ball, holder, action, players, rivals, goal, keeper, now_s, *args, **kwargs)
        match.choose_action, match._execute = choose, execute

        def undo() -> None:
            match.choose_action, match._execute = real_choose, real_execute
            restore()
        return undo

    def judge(self, call, real, seen, action, players, one_touch) -> None:
        super().judge(call, real, seen, action, players, one_touch)
        holder = call["holder"]
        rivals = [p for p in players if p.team != holder.team]
        wide, men = side_options(holder, players, rivals), se.photo(players)
        mates = blank.mates_of(holder.name, men)
        level = sum(m[4] for m in mates.values()) / max(len(mates), 1)
        for row, cells, read in zip(self.table, self.tranches, (blank.engine_value, blank.rule_value, cross_value)):
            self.count(row, cells, blank.choice(call, read), holder, wide, men, mates, level, one_touch)

    def count(self, row, cells, chosen, holder, wide, men, mates, level: float, one_touch: bool) -> None:
        kind = blank.kind(chosen, one_touch)
        passed = kind in (blank.GROUND, blank.AIR, blank.THROUGH)
        counter = self.mode == dec.CONTRE_ATTAQUE
        row[F["décisions"]] += 1
        row[F["passes"]] += passed
        row[F["conduites"]] += kind == blank.CARRY
        served = passed and chosen.target.name in wide
        played = bool(wide) and kind != blank.CONTROL  # il contrôle puis rejuge : pas une décision jouée, comme au journal du L189
        for name, there in (("P", True), ("contre-attaque, P", counter)):
            row[F[name]] += played and there
            row[F[f"{name} servie"]] += served and there
        if kind != blank.GROUND or chosen.target.name not in mates:  # passe au gardien : hors du compte, comme au L190e
            return
        target, m = men[chosen.target.name], mates[chosen.target.name]
        gained = (target.x - holder.position.x) * (1.0 if holder.team == "home" else -1.0)
        zone = int(oc.zones(np.array([target.y - GOAL_Y]))[0])
        row[F["au sol"]] += 1
        row[F["au sol vers une aile"]] += zone == oc.WIDE
        row[F["au sol, retrait de 10 m ou plus"]] += gained <= -BACK_M
        row[F["avance de liberté"]] += m[4] - level
        row[F["vers l'avant"]] += m[1] < cp.AHEAD_DEG
        if se.in_pocket(target):
            row[F["poche"]] += 1
            row[F["poche, libre"]] += m[4] > POCKET_FREE_M
        cells[0 if m[1] < cp.AHEAD_DEG else 1 if m[1] <= cp.BACK_DEG else 2, zone, int(np.searchsorted(NEAR_M, m[4], side="right"))] += 1


def zone_rows(passes: list[dict]) -> list[list[int]]:
    """D-140 : passes au sol reçues, receveur sans adversaire à 5 m au départ : [zone saturée, perdue dans les 5 s, suivie d'un tir]."""
    out = []
    for one in passes:
        near = next(r for r in one["candidats"] if r[0] == 1.0)[cp.C["adversaire"]]
        if one["reçue"] and near >= POCKET_FREE_M:
            out.append([int(one["zone"]), int(one["perdue"] is not False), int(one.get("tir", False))])
    return out


def play(i: int, duration_minutes: float = 28.8) -> dict:
    probe = SuiteProbe(i)
    out = se.play(i, duration_minutes, collector=probe)
    return {k: out[k] for k in ("graine", "affiche", "score", "empreinte")} | {
        "contrôle": probe.checked, "copie": probe.copied, "décisions": probe.decisions, "jouées": blank.lines(probe.passes), "table": probe.table.tolist(),
        "tranches": probe.tranches.tolist(), "suites": probe.whys.tolist(), "secondes": probe.seconds, "zone": zone_rows(probe.passes)}


# --- lecture ------------------------------------------------------------------------------------------------------------------------

def compared(rows: list[dict], side: int = 1) -> dict[str, dict]:
    """Par grandeur : moteur, règle, écart et son intervalle, bande de garde. Tirages par matchs, les deux côtés ensemble."""
    s = np.tensordot(np.vstack([np.ones(len(rows)), cp.resampled(len(rows))]), np.array([r["table"] for r in rows], float), 1)
    out = {}
    with np.errstate(invalid="ignore", divide="ignore"):
        for name, (top, base) in RATIOS.items():
            v = s[:, :, F[top]] / s[:, :, F[base]]
            gap = v[:, side] - v[:, 0]
            out[name] = {"moteur": float(v[0, 0]), "règle": float(v[0, side]), "écart": se.interval(gap), "bande": max(blank.BAND * abs(float(v[0, 0])), 1.96 * float(np.std(gap[1:])))}
    return out


def refusals(c: dict[str, dict]) -> list[str]:
    """Les points du contrat qui manquent ; vide : pas de refus."""
    b1, b2, b3, b4, passes, carries = (c[n] for n in VOTING)
    out = []
    if not b1["écart"][1] > 0.0:
        out.append("B1 : hausse non établie")
    if not b1["écart"][2] >= B1_MIN:
        out.append("B1 : effet trop petit pour être jugé en série")
    if not b2["écart"][2] >= B2_MIN:
        out.append("B2 : effet trop petit pour être jugé en série")
    if not b3["écart"][1] <= 0.0:
        out.append("B3 : hausse établie des passes qui reculent")
    if not b4["écart"][2] >= 0.0:
        out.append("B4 : baisse établie de l'avance de liberté")
    out += [f"B5 : {name} hors de la bande" for name, v in (("passes", passes), ("conduites", carries)) if not abs(v["écart"][0]) <= v["bande"]]
    return out


def invalid(rows: list[dict]) -> list[str]:
    """Ce qui rend la mesure illisible ; vide : valide."""
    check, copy = ({k: sum(r[part][k] for r in rows) for k in rows[0][part]} for part in ("contrôle", "copie"))
    known, count = blank.known(rows), sum(r["table"][0][F["P"]] for r in rows)
    out = []
    if check["témoin identique"] < blank.REBUILT * check["décisions"]:
        out.append(f"choix du moteur redonné dans {check['témoin identique']} décisions sur {check['décisions']}")
    if copy["copie identique"] != copy["options"]:
        out.append(f"copie de la formule du moteur fausse sur {copy['options'] - copy['copie identique']} options")
    if not blank.valid(known, 1.0):
        out.append(f"chiffres connus non retrouvés : {known}")
    table = np.sum([r["table"][0] for r in rows], axis=0)
    for name, base in BASES.items():
        got = table[F[RATIOS[name][0]]] / max(table[F[RATIOS[name][1]]], 1)
        if abs(got - base) > BASE_TOL:
            out.append(f"base non retrouvée, {name} : {got:.4f} (connu {base:g})")
    if count < MIN_P:
        out.append(f"population P trop petite : {count:.0f}")
    return out


def zone_extra(rows: list[dict]) -> tuple[float, float, float]:
    """D-140 : part perdue dans les 5 s en zone saturée moins ailleurs, passes suivies d'un tir écartées."""
    s = np.array([[[sum(1 for z, _, shot in r["zone"] if z == k and not shot), sum(lost for z, lost, shot in r["zone"] if z == k and not shot)] for k in (0, 1)] for r in rows], float)
    a = np.tensordot(np.vstack([np.ones(len(rows)), cp.resampled(len(rows))]), s, 1)
    with np.errstate(invalid="ignore", divide="ignore"):
        rate = a[:, :, 1] / a[:, :, 0]
    return se.interval(rate[:, 1] - rate[:, 0])


def zone_verdict(v: tuple[float, float, float]) -> str:
    if v[2] < dec.SATURATED_EXTRA_LOSS_PASS:
        return "constante non appuyée, retrait à proposer à part"
    return "constante appuyée" if 0.0 < v[1] <= dec.SATURATED_EXTRA_LOSS_PASS else "non tranchée"


def _taste(job: tuple[list[dict], int, int]) -> str:
    """Préférence du moteur (0) ou de la règle (1) pour un partenaire très libre, sans vote : `draws` tirages, le calcul est long."""
    rows, side, draws = job
    kept, cp.DRAWS = cp.DRAWS, draws
    try:
        return cp.shown(se.interval(cp.preference(blank.as_choices(rows, side), "0", 191)))
    finally:
        cp.DRAWS = kept


def report(rows: list[dict], pool=map) -> str:
    wrong, total = invalid(rows), lambda part: np.sum([r[part] for r in rows], axis=0)
    if [r["graine"] for r in rows] != list(SEEDS):
        wrong.append(f"graines attendues : {SEEDS[0]} à {SEEDS[-1]}")
    decisions = sum(r["contrôle"]["décisions"] for r in rows)
    out = [f"{len(rows)} matchs, {decisions} décisions ballon en jeu, {total('table')[0][F['P']]:.0f} avec un ailier ou un latéral libre",
           f"  chiffres connus : {', '.join(f'{k} {v:.3f} ({blank.KNOWN[k]:g})' for k, v in blank.known(rows).items())}", *(f"  ILLISIBLE, {w}" for w in wrong)]
    c = compared(rows)

    def lines(table: dict, names) -> list[str]:
        return [f"  {n} : {v['moteur']:.4f} -> {v['règle']:.4f} ; écart {cp.shown(v['écart'], 4)} ; demi-intervalle {(v['écart'][2] - v['écart'][1]) / 2:.4f} ; bande {v['bande']:.4f}"
                for n, v in table.items() if n in names]
    out += lines(c, VOTING)
    missing = refusals(c)
    out += [f"  REFUS, {m}" for m in missing]
    out.append(f"\n=> VERDICT : {'AUCUNE CONCLUSION' if wrong else 'PAS DE CODE' if missing else 'calcul à blanc tenu'}\n\nSans vote")
    out += lines(c, [n for n in RATIOS if n not in VOTING])
    out.append("Avec le centre imaginé (pour le L39)")
    out += lines(compared(rows, 2), VOTING)
    whys = total("suites")
    out.append("Suite retenue par la règle, passes au sol évaluées (adversaires réels et perçus) : " + " ; ".join(f"{n} {100 * v / max(whys.sum(), 1):.2f} %" for n, v in zip(RUN_OR_PASS, whys)))
    cells = total("tranches")
    for w, way in enumerate(WAYS):
        for z, name in enumerate(LANES):
            out.append(f"  visé {way}, {name} (adversaire à moins de 5 m, 5-9, 9 et plus) : moteur {cells[0, w, z].tolist()} -> règle {cells[1, w, z].tolist()}")
    pairs: dict[str, int] = {}
    for d in (d for r in rows for d in r["décisions"] if d[0] != d[1]):
        pair = f"{blank.KINDS[d[0]]} -> {blank.KINDS[d[1]]}"
        pairs[pair] = pairs.get(pair, 0) + 1
    out += [f"  {k} : {100 * v / decisions:.3f} % des décisions" for k, v in sorted(pairs.items(), key=lambda kv: -kv[1])[:8]]
    slim = [{"décisions": r["décisions"]} for r in rows]
    sides = list(pool(_taste, [(slim, s, min(oc.QUICK_DRAWS, cp.DRAWS)) for s in (0, 1)]))
    out.append(f"  préférence pour 12 m et plus contre 5-8 m (décisions) : moteur {sides[0]} ; règle {sides[1]}")
    seconds, extra = total("secondes"), zone_extra(rows)
    out.append(f"  calcul par décision : passes du moteur {1000 * seconds[0] / decisions:.2f} ms ; copie, règle et centre {1000 * seconds[1] / decisions:.2f} ms")
    out.append(f"D-140, zone saturée moins ailleurs, tirs écartés : {cp.shown(extra, 4)} => {zone_verdict(extra)}")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="commande", required=True)
    playing, joining, reading = (commands.add_parser(n) for n in ("jouer", "reunir", "lire"))
    playing.add_argument("matchs", type=int)
    playing.add_argument("--debut", type=int, required=True)
    playing.add_argument("--minutes", type=float, default=28.8)
    playing.add_argument("--processus", type=int, default=4)
    joining.add_argument("fichiers", nargs="+")
    for p in (playing, joining, reading):
        p.add_argument("--json", required=True)
    args = parser.parse_args(argv)
    start = time.time()
    if args.commande == "reunir":
        matches = sorted(se.load(args.fichiers), key=lambda m: m["graine"])
        se.write(matches, args.json)
        print(f"{len(matches)} matchs réunis")
    elif args.commande == "lire":
        with ProcessPoolExecutor(max_workers=2) as pool:
            print(report(se.load([args.json]), pool.map))
    else:
        check_series(args.debut, args.matchs)
        with ProcessPoolExecutor(max_workers=args.processus) as pool:
            se.write(list(pool.map(play, range(args.debut, args.debut + args.matchs), [args.minutes] * args.matchs)), args.json)
        print(f"{(time.time() - start) / 60.0:.1f} min")


if __name__ == "__main__":
    main()
