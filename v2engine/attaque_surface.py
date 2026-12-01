"""Attaque de la surface quand un coéquipier peut centrer (ticket v2-realisme/31b1 ; constantes et précisions validées
par le propriétaire le 30/11/2026, après les mesures des tickets 31a et 31b0 : la défense recule devant le porteur
entré dans la zone de centre, mais personne n'entre dans la surface qui s'ouvre).

Une fois par pas, avant les joueurs (comme `jeu_aerien.select_attackers`), chaque équipe désigne ses attaquants de
surface, sans tirage :
- déclenchement : un coéquipier porte le ballon dans la zone de centre (`decision.in_cross_zone`), ou y va en conduite
  (direction de conduite décidée qui le rapproche de la zone) à `APPROACH_M` ou moins, ou une passe de son équipe part
  vers un receveur dont le point de réception est dans la zone ; tenu `HOLD_S` après la fin du déclenchement, rendu
  tout de suite à la perte du ballon ou au ballon mort ; le tireur d'une touche ou d'un corner qui garde le ballon ne
  déclenche pas (décision du propriétaire du 30/11/2026 : touche ou corner joués courts vers la zone, oui ; coup franc
  excentré, oui) ;
- nombre, fixé au déclenchement : `BASE_COUNT`, ou `BASE_COUNT + 1` quand l'équipe a plus de joueurs de champ dans la
  surface adverse ou à sa lisière (`EDGE_DEPTH_M` ou moins de la ligne de but, dans la largeur de la surface) que
  l'adversaire n'a de joueurs de champ dans cette surface ;
- priorité : avant-centre (postes BU et ATT, puis SA), puis ailier du côté opposé au ballon, puis milieu offensif
  (poste MOC, puis rôles mezzala et box to box) ; dans chaque rang, le plus proche de la surface ; un poste manquant
  laisse la place au suivant ; jamais le porteur, le receveur, le gardien ni un joueur écarté pour hors-jeu. Un désigné
  garde sa place tant que le déclenchement dure et qu'il reste éligible.

Le rôle et la course sont dans `cerveau` (« attaque de la surface »), comptés à part des appelants (`CALLER_CAP`).

Cibles de course (ticket v2-realisme/31c ; constantes proposées par Claude, validées par délégation du propriétaire le
30/11/2026) : chaque désigné reçoit à sa désignation une zone de la surface, distincte de celles de ses coéquipiers et
gardée tant qu'il reste désigné. Les zones sont celles que la défense tient (`defense.BOX_ZONES`, ticket 10f : premier
poteau, point de penalty, second poteau, retrait), placées selon le côté du centreur (`BoxTrigger.side`, côté du porteur
ou du point de réception tant que le déclenchement est vrai, gardé pendant le vol du centre). Préférences, dans l'ordre :
avant-centre : premier poteau, point de penalty, second poteau, retrait ; second attaquant et ailier opposé : second
poteau (dans le dos du défenseur), point de penalty, premier poteau, retrait (deux attaquants axiaux se partagent les
deux poteaux) ; milieu : point de penalty, retrait, second
poteau, premier poteau ; il prend la première zone libre. La cible reste ramenée à la ligne du hors-jeu pour qui la
respecte, tant que le centre n'est pas parti (31b1).

Garde derrière le ballon (ticket v2-realisme/31e ; constantes proposées par Claude, validées par délégation du
propriétaire le 30/11/2026 ; chiffres réels non trouvés, repère d'expertise : deux défenseurs centraux et un milieu
défensif restent derrière une attaque de la surface) : tant que le déclenchement dure, l'équipe désigne aussi, sans
tirage de sélection, `GUARD_DEFENDERS` défenseurs (centraux d'abord, puis latéral du côté opposé au ballon, puis l'autre
latéral ; le plus reculé d'abord) et `GUARD_MIDFIELDERS` milieu (MDC ou MC de rôle défensif ou relayeur d'abord, puis
tout MDC ou MC ; le plus reculé d'abord) ; un emplacement sans candidat est pris par le joueur de champ le plus reculé
qui reste. Jamais un attaquant de surface, le porteur, le receveur, le gardien ni un joueur écarté pour hors-jeu. Un
gardé reste désigné tant que le déclenchement dure et qu'il reste éligible. Teamwork : un tirage par désignation
(`defense.leave_probability`, courbe de l'équilibre du ticket v2-collectif/06) ; l'indiscipliné monte quand même, sa
place n'est pas reprise. Sa place (`guard_place`) : sa place dans le bloc, jamais à moins de `GUARD_BEHIND_BALL_M`
derrière le ballon ; un défenseur de la garde reste en plus à `GUARD_CUSHION_M` côté but du joueur de champ adverse le
plus avancé, et le défenseur de la garde le plus proche d'un adversaire resté dans sa moitié se place entre lui et son
but, à `GUARD_CUSHION_M`. Le latéral qui n'est pas de la garde ne fait pas d'appel pendant le déclenchement (`cerveau`)."""

from __future__ import annotations

import math
from dataclasses import dataclass

from ligue1sim.pitch_geometry import PENALTY_AREA_DEPTH_M, PENALTY_AREA_WIDTH_M
from v2engine.anticipation import meeting_point
from v2engine.ball_state import BallState
from v2engine.decision import CROSS_ZONE_DEPTH_M, in_cross_zone
from v2engine.defense import BOX_ZONES, leave_probability
from v2engine.flux import DEFENSE
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2, in_penalty_area
from v2engine.movement import PlayerState
from v2engine.off_ball import player_call_delay_s
from v2engine.possession import BALL_FRICTION_PER_S
from v2engine.restart import CORNER, THROW_IN
from v2engine.roles import DEFAULT_ROLE

APPROACH_M = 15.0  # conduite vers la zone de centre, à cette distance ou moins
HOLD_S = 2.0  # maintien après la fin du déclenchement
BASE_COUNT = 2  # attaquants de surface ; un de plus quand l'équipe a le nombre près de la surface
EDGE_DEPTH_M = 22.0  # lisière : jusqu'à 22 m de la ligne de but, dans la largeur de la surface
# Zones de course (ticket 31c), mêmes noms et mêmes points que la défense (`defense.BOX_ZONES`, ticket 10f)
NEAR_POST, PENALTY_SPOT, FAR_POST, CUT_BACK = "premier poteau", "point de penalty", "second poteau", "retrait"
ZONE_PREFERENCES = {0: (NEAR_POST, PENALTY_SPOT, FAR_POST, CUT_BACK), 1: (FAR_POST, PENALTY_SPOT, NEAR_POST, CUT_BACK),
                    2: (FAR_POST, PENALTY_SPOT, NEAR_POST, CUT_BACK), 3: (PENALTY_SPOT, CUT_BACK, FAR_POST, NEAR_POST),
                    4: (PENALTY_SPOT, CUT_BACK, FAR_POST, NEAR_POST)}  # rang de priorité (`_priority`) -> zones
ZONE_REACHED_M = 3.0  # zone occupée : un attaquant à 3 m ou moins de son point (mesure)

GUARD_DEFENDERS = 2  # garde derrière le ballon (ticket 31e) : deux défenseurs et un milieu
GUARD_MIDFIELDERS = 1
GUARD_BEHIND_BALL_M = 10.0  # un gardé se tient au moins 10 m derrière le ballon
GUARD_CUSHION_M = 3.0  # et un défenseur de la garde 3 m côté but de l'adversaire le plus avancé
GUARD_FLOOR_M = 15.0  # jamais plus près de son but que la dernière ligne la plus basse avec ballon (`bloc`, 09j)
DEFENSE_SLOT, MIDFIELD_SLOT = "défense", "milieu"
HOLDING_ROLES = ("sentinelle", "récupérateur", "regista", "milieu relayeur")

STRIKER_POSTES = ("BU", "ATT")
WINGER_POSTES = ("AG", "AD")
MIDFIELD_ROLES = ("mezzala", "box to box")
OPPONENT_GOAL_X = {"home": PITCH_LENGTH_M, "away": 0.0}


@dataclass(frozen=True)
class BoxAttacker:
    """Désigné pour attaquer la surface : `team`, instant de la désignation (`since_s`, son délai d'appel court à partir de
    là), `rank` dans l'équipe, et `was_caller` s'il appelait déjà (il part sans nouveau délai)."""
    team: str
    since_s: float
    rank: int
    was_caller: bool = False
    zone: str = PENALTY_SPOT  # zone de course (ticket 31c)


@dataclass(frozen=True)
class BoxGuard:
    """Gardé derrière le ballon (ticket 31e) : `team`, emplacement (`slot` : défense ou milieu), et `stays` : il tient la
    garde (Teamwork, un tirage à la désignation) ; sinon il monte quand même et joue comme sans garde."""
    team: str
    slot: str
    stays: bool


@dataclass
class BoxTrigger:
    """Déclenchement d'une équipe : début, dernier instant où il était vrai, nombre fixé à son début, et côté du centreur
    (+1 : y au-dessus de l'axe ; ticket 31c), relu tant que le déclenchement est vrai."""
    start_s: float
    last_s: float
    count: int
    side: float = 1.0


def depth(team: str, position: Vec2) -> float:
    """Distance à la ligne du but que `team` attaque."""
    return abs(OPPONENT_GOAL_X[team] - position.x)


def cross_zone_distance(team: str, position: Vec2) -> float:
    """Distance (m) à la zone de centre que `team` attaque (0 dedans) : `CROSS_ZONE_DEPTH_M` derniers mètres, hors de la
    largeur de la surface (même zone que `decision.in_cross_zone`)."""
    if in_cross_zone(position, Vec2(OPPONENT_GOAL_X[team], PITCH_WIDTH_M / 2.0)):
        return 0.0
    deep = max(0.0, depth(team, position) - CROSS_ZONE_DEPTH_M)
    wide = max(0.0, PENALTY_AREA_WIDTH_M / 2.0 - abs(position.y - PITCH_WIDTH_M / 2.0))
    return math.hypot(deep, wide)


def box_distance(team: str, position: Vec2) -> float:
    """Distance (m) à la surface que `team` attaque (0 dedans)."""
    deep = max(0.0, depth(team, position) - PENALTY_AREA_DEPTH_M)
    wide = max(0.0, abs(position.y - PITCH_WIDTH_M / 2.0) - PENALTY_AREA_WIDTH_M / 2.0)
    return math.hypot(deep, wide)


def zone_spot(team: str, zone: str, side: float) -> Vec2:
    """Point de la zone `zone` de la surface que `team` attaque, le centreur du côté `side` (ticket 31c) : même géométrie
    que les zones que la défense tient (`defense.BOX_ZONES`, ticket 10f : distance à la ligne de but, décalage côté
    ballon)."""
    zone_depth, offset = next((d, o) for name, d, o in BOX_ZONES if name == zone)
    x = OPPONENT_GOAL_X[team] - zone_depth if team == "home" else zone_depth
    return Vec2(x, PITCH_WIDTH_M / 2.0 + (1.0 if side >= 0.0 else -1.0) * offset)


def near_box(team: str, position: Vec2) -> bool:
    """Dans la surface que `team` attaque ou à sa lisière (`EDGE_DEPTH_M` ou moins, dans la largeur de la surface)."""
    return depth(team, position) <= EDGE_DEPTH_M and abs(position.y - PITCH_WIDTH_M / 2.0) <= PENALTY_AREA_WIDTH_M / 2.0


def _reception_point(ball: BallState, receiver: PlayerState) -> Vec2:
    """Point où le receveur visé recevra la passe en cours : point de contact d'une passe en l'air (15a), sinon point de
    rencontre sur la trajectoire au sol (même calcul que son rôle de receveur)."""
    aerial = ball.aerial_attackers.get(receiver.name)
    if aerial is not None:
        return aerial.point
    return meeting_point(receiver, ball.position, ball.velocity, BALL_FRICTION_PER_S)


def triggered(team: str, ball: BallState, players: list[PlayerState]) -> bool:
    """Un coéquipier peut-il centrer, ou va-t-il le pouvoir (porteur dans la zone, conduite vers elle, passe vers elle) ?"""
    return _crosser_point(team, ball, players) is not None


def _crosser_point(team: str, ball: BallState, players: list[PlayerState]) -> Vec2 | None:
    """Où est (ou sera) le centreur quand le déclenchement est vrai : le porteur, ou le point de réception ; sinon None."""
    goal = Vec2(OPPONENT_GOAL_X[team], PITCH_WIDTH_M / 2.0)
    if ball.holder is not None:
        holder = next((p for p in players if p.name == ball.holder), None)
        if holder is None or holder.team != team or holder.poste == "GK" or holder.name == ball.box_restart_taker:
            return None
        if in_cross_zone(holder.position, goal):
            return holder.position
        here = cross_zone_distance(team, holder.position)
        if ball.dribble is None or ball.dribble[0] != holder.name or here > APPROACH_M:
            return None
        # sa conduite le rapproche de la zone
        return holder.position if cross_zone_distance(team, ball.dribble[1]) < here else None
    if ball.receiver is None or ball.last_pass_team != team:
        return None
    receiver = next((p for p in players if p.name == ball.receiver), None)
    if receiver is None:
        return None
    point = _reception_point(ball, receiver)
    return point if in_cross_zone(point, goal) else None


def _possession(ball: BallState, players: list[PlayerState]) -> str | None:
    """Équipe qui a le ballon (porteur, ou passe en cours de son équipe), sinon None (ballon libre)."""
    if ball.holder is not None:
        holder = next((p for p in players if p.name == ball.holder), None)
        return holder.team if holder is not None else None
    return ball.last_pass_team if ball.receiver is not None else None


def _priority(p: PlayerState, team: str, ball: BallState, kept: bool = False) -> tuple | None:
    """Rang de priorité (plus petit = d'abord), ou None hors de la liste. Le côté de l'ailier ne compte qu'à la
    désignation : un ailier déjà désigné (`kept`) la garde quand le ballon change de côté."""
    role = p.role or DEFAULT_ROLE.get(p.poste, "")
    if p.poste in STRIKER_POSTES:
        tier = 0
    elif p.poste == "SA":
        tier = 1
    elif p.poste in WINGER_POSTES and (kept or (p.position.y - PITCH_WIDTH_M / 2.0)
                                       * (ball.position.y - PITCH_WIDTH_M / 2.0) < 0.0):
        tier = 2  # ailier du côté opposé au ballon
    elif p.poste == "MOC":
        tier = 3
    elif role in MIDFIELD_ROLES:
        tier = 4
    else:
        return None
    return (tier, box_distance(team, p.position), p.name)


def select_box_attackers(ball: BallState, players: list[PlayerState], now_s: float) -> dict[str, BoxAttacker]:
    """Désignés de chaque équipe (par nom) à `now_s` ; met à jour `ball.box_triggers`. Sans tirage."""
    from v2engine.cerveau import (
        CALLER_MEMORY_S,  # import local : `cerveau` importe ce module
    )
    previous = ball.box_attack
    if ball.restart is not None:  # tireur d'une touche ou d'un corner : il ne déclenche pas tant qu'il garde le ballon
        ball.box_restart_taker = ball.restart.taker if ball.restart.kind in (THROW_IN, CORNER) else None
    elif ball.box_restart_taker is not None and ball.holder != ball.box_restart_taker:
        ball.box_restart_taker = None
    owner = _possession(ball, players)
    chosen: dict[str, BoxAttacker] = {}
    for team in ("home", "away"):
        trigger = ball.box_triggers.get(team)
        if ball.restart is not None or (owner is not None and owner != team):
            ball.box_triggers.pop(team, None)  # ballon mort ou perdu : rendu tout de suite
            continue
        crosser = _crosser_point(team, ball, players)
        if crosser is not None:
            side = 1.0 if crosser.y >= PITCH_WIDTH_M / 2.0 else -1.0
            if trigger is None or now_s - trigger.last_s > HOLD_S:
                near = sum(1 for p in players if p.team == team and p.poste != "GK" and near_box(team, p.position))
                held = sum(1 for p in players if p.team != team and p.poste != "GK"
                           and in_penalty_area(team, p.position))
                trigger = BoxTrigger(now_s, now_s, BASE_COUNT + (1 if near > held else 0), side)
                ball.box_triggers[team] = trigger
            else:
                trigger.last_s, trigger.side = now_s, side
        elif trigger is None or now_s - trigger.last_s > HOLD_S:
            ball.box_triggers.pop(team, None)
            continue
        candidates = []
        for p in players:
            if p.team != team or p.poste == "GK" or p.name in (ball.holder, ball.receiver) \
                    or now_s < ball.offside_out_until.get(p.name, 0.0):
                continue
            rank = _priority(p, team, ball, p.name in previous)
            if rank is not None:
                candidates.append((p, rank))
        kept = sorted((c for c in candidates if c[0].name in previous), key=lambda c: previous[c[0].name].rank)
        fresh = sorted((c for c in candidates if c[0].name not in previous), key=lambda c: c[1])
        picked = (kept + fresh)[:trigger.count]
        taken = {previous[p.name].zone for p, _ in picked if p.name in previous}  # zones gardées (ticket 31c)
        for p, priority in picked:
            rank = sum(1 for a in chosen.values() if a.team == team)
            if p.name in previous:
                old = previous[p.name]
                chosen[p.name] = BoxAttacker(team, old.since_s, rank, old.was_caller, old.zone)
            else:
                # il appelait déjà (choisi, délai écoulé, encore récent) : il part sans nouveau délai
                call = ball.callers.get(p.name)
                was_caller = call is not None and now_s - call[1] <= CALLER_MEMORY_S \
                    and now_s - call[0] >= player_call_delay_s(p)
                zone = next(z for z in ZONE_PREFERENCES[priority[0]] if z not in taken)  # première zone libre
                taken.add(zone)
                chosen[p.name] = BoxAttacker(team, now_s, rank, was_caller, zone)
    for name in [n for n in ball.box_onside if n not in chosen]:  # tirage du hors-jeu : un par désignation
        del ball.box_onside[name]
    return chosen


def _own_depth(team: str, position: Vec2) -> float:
    """Distance à son propre but (ligne de but que `team` défend)."""
    return PITCH_LENGTH_M - depth(team, position)


def _guard_rank(p: PlayerState, slot: str, ball: BallState) -> tuple | None:
    """Rang d'un joueur pour un emplacement de la garde (plus petit = d'abord), ou None hors de cet emplacement."""
    if slot == DEFENSE_SLOT:
        if p.poste == "DC":
            tier = 0
        elif p.poste in ("LB", "RB"):  # latéral du côté opposé au ballon d'abord
            tier = 1 if (p.position.y - PITCH_WIDTH_M / 2.0) * (ball.position.y - PITCH_WIDTH_M / 2.0) < 0.0 else 2
        else:
            return None
    elif p.poste in ("MDC", "MC"):
        tier = 0 if (p.role or DEFAULT_ROLE.get(p.poste, "")) in HOLDING_ROLES else 1
    else:
        return None
    return (tier, _own_depth(p.team, p.position), p.name)


def select_box_guard(ball: BallState, players: list[PlayerState], now_s: float) -> dict[str, BoxGuard]:
    """Garde de chaque équipe dont l'attaque de la surface est déclenchée (par nom), après `select_box_attackers`
    (ticket v2-realisme/31e). Sélection sans tirage ; un tirage de Teamwork par nouvelle désignation (flux DEFENSE)."""
    previous = ball.box_guard
    chosen: dict[str, BoxGuard] = {}
    for team in ("home", "away"):
        if team not in ball.box_triggers:
            continue
        pool = [p for p in players if p.team == team and p.poste != "GK" and p.name not in ball.box_attack
                and p.name not in (ball.holder, ball.receiver) and now_s >= ball.offside_out_until.get(p.name, 0.0)]
        for slot, count in ((DEFENSE_SLOT, GUARD_DEFENDERS), (MIDFIELD_SLOT, GUARD_MIDFIELDERS)):
            ranked = []
            for p in pool:
                rank = _guard_rank(p, slot, ball)
                if p.name in chosen or rank is None:
                    continue
                kept = p.name in previous and previous[p.name].slot == slot
                ranked.append(((0 if kept else 1,) + rank, p))
            picks = [p for _, p in sorted(ranked, key=lambda r: r[0])[:count]]
            if len(picks) < count:  # emplacement sans candidat : le plus reculé de ceux qui restent
                rest = sorted((p for p in pool if p.name not in chosen and p not in picks),
                              key=lambda p: (0 if p.name in previous else 1, _own_depth(team, p.position), p.name))
                picks += rest[:count - len(picks)]
            for p in picks:
                old = previous.get(p.name)
                stays = old.stays if old is not None else DEFENSE.random() >= leave_probability(p)
                chosen[p.name] = BoxGuard(team, slot, stays)
    return chosen


def guard_place(player: PlayerState, base: Vec2, ball: BallState, players: list[PlayerState]) -> tuple[Vec2, str | None]:
    """Place d'un gardé (ticket 31e) à partir de sa place dans le bloc `base`, et nom de l'adversaire qu'il couvre (ou
    None) : au moins `GUARD_BEHIND_BALL_M` derrière le ballon ; un défenseur de la garde aussi à `GUARD_CUSHION_M` côté
    but de l'adversaire de champ le plus avancé ; le défenseur de la garde le plus proche d'un adversaire resté dans sa
    moitié se place entre lui et son but. Jamais plus près de son but que `GUARD_FLOOR_M`."""
    team, guard = player.team, ball.box_guard[player.name]
    home = team == "home"
    cap = _own_depth(team, ball.position) - GUARD_BEHIND_BALL_M
    covered = None
    target = base
    if guard.slot == DEFENSE_SLOT:
        rivals = [p for p in players if p.team != team and p.poste != "GK"]
        if rivals:
            deepest = min(rivals, key=lambda p: (_own_depth(team, p.position), p.name))
            cap = min(cap, _own_depth(team, deepest.position) - GUARD_CUSHION_M)
            if _own_depth(team, deepest.position) <= PITCH_LENGTH_M / 2.0:  # resté haut, dans sa moitié
                defenders = [p for p in players if ball.box_guard.get(p.name) is not None
                             and ball.box_guard[p.name].team == team and ball.box_guard[p.name].slot == DEFENSE_SLOT
                             and ball.box_guard[p.name].stays]
                marker = min(defenders, key=lambda p: (p.position.distance_to(deepest.position), p.name))
                if marker is player:  # entre lui et son but, à la distance de garde
                    goal = Vec2(0.0 if home else PITCH_LENGTH_M, PITCH_WIDTH_M / 2.0)
                    to_goal = goal - deepest.position
                    step = to_goal.normalized() * min(GUARD_CUSHION_M, to_goal.length()) \
                        if to_goal.length() > 1e-9 else Vec2(0.0, 0.0)
                    target, covered = deepest.position + step, deepest.name
    cap = max(cap, GUARD_FLOOR_M)
    if _own_depth(team, target) > cap:
        target = Vec2(cap if home else PITCH_LENGTH_M - cap, target.y)
    return target, covered
