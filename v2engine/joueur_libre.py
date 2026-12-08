"""Joueur libre : options offensives évidentes ignorées par le porteur (lot v2-realisme/L42a, ticket 30a), mesure seule.

Une **option offensive évidente** se lit sur le monde réel du pas, pas sur la perception du porteur : un coéquipier de
champ libre au sens du bloc (aucun adversaire à moins de `bloc.FREE_M`, une seule définition de « libre » dans le moteur),
plus près du but adverse que le porteur ou dans un couloir extérieur (`couloirs.EXTERIEURS`, 09a), vers qui une passe au
sol réussit au moins avec la chance `off_ball.OPEN_LANE_PROBABILITY`, et qui n'est pas en position de hors-jeu (tolérance
de l'arbitre). Pour chaque option évidente non jouée, sa cause, dans l'ordre où la décision l'écarte : hors portée de
Vision ; passe clé non repérée au tirage ; hors-jeu perçu ; écartée en contre-attaque ; envisagée seulement en relance
longue en l'air (15a) ; écartée par le geste (coup franc, jeu de première) ; envisagée mais moins bien notée (écart de
valeur réelle rapporté) ; mieux notée mais perdue à la perception des adversaires (08d) ; mieux notée mais perdue à
l'erreur de perception (Decisions, Composure, goût du risque).

Tout est lu sans tirage : `decision.choose_action` transmet ce qu'elle a déjà calculé (`Action.audit`), les fonctions
appelées ici sont pures. Le jeu n'en dépend pas (journal des décisions, ADR 0001)."""

from __future__ import annotations

from dataclasses import dataclass

from ligue1sim.players import ATTACKER, DEFENDER, GOALKEEPER, position_group
from v2engine.bloc import FREE_M
from v2engine.condition import effective_rating
from v2engine.couloirs import EXTERIEURS, lane
from v2engine.decision import vision_range_m
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2
from v2engine.movement import PlayerState
from v2engine.off_ball import OPEN_LANE_PROBABILITY
from v2engine.offside import is_offside_position, progress, second_last_defender_progress
from v2engine.possession import pass_success_probability

__all__ = ["CAUSES", "CROWD_RADII_M", "FreePlayerAudit", "LONG_PASS_MEASURE_M", "PROGRESSIVE_M", "SWITCH_WIDTH_M",
           "audit_decision", "obvious_options", "played_kind", "zone_of"]

# Causes, dans l'ordre où la décision écarte l'option.
HORS_PORTEE = "hors portée de Vision"
NON_REPEREE = "passe clé non repérée au tirage"
HORS_JEU_PERCU = "hors-jeu perçu"
CONTRE_ATTAQUE = "écartée en contre-attaque"
RELANCE_LONGUE = "envisagée en relance longue seulement"
GESTE = "écartée par le geste (coup franc, première)"
MOINS_BIEN_NOTEE = "envisagée, moins bien notée"
PERCEPTION_08 = "mieux notée, perdue à la perception des adversaires (08)"
ERREUR_DECISIONS = "mieux notée, perdue à l'erreur de perception (Decisions)"
CAUSES = (HORS_PORTEE, NON_REPEREE, HORS_JEU_PERCU, CONTRE_ATTAQUE, RELANCE_LONGUE, GESTE, MOINS_BIEN_NOTEE,
          PERCEPTION_08, ERREUR_DECISIONS)

# Lecture de la saturation de la zone visée (mesure seule, fonde la constante du 30b) : adversaires perçus à ces rayons.
CROWD_RADII_M = (6.0, 9.0, 12.0, 15.0)
# Signature de Vision (mesure seule, demande du propriétaire du 21/11/2026).
LONG_PASS_MEASURE_M = 30.0  # passe longue
PROGRESSIVE_M = 10.0  # passe progressive : au moins 10 m gagnés vers le but
SWITCH_WIDTH_M = 25.0  # changement de côté : receveur de l'autre côté de l'axe, plus de 25 m en largeur


@dataclass(frozen=True)
class FreePlayerAudit:
    """Diagnostic d'une décision du porteur (lot L42a)."""
    vision: float
    flair: float  # croisement Vision x Flair, à titre d'information
    group: str  # « défenseur », « milieu », « attaquant », « gardien »
    zone: str  # tiers du terrain où est le ballon, vu par le porteur
    played: str  # ce qui est joué (`played_kind`)
    obvious: int  # options offensives évidentes à cette décision
    obvious_played: bool  # l'une d'elles est jouée
    # (cause, écart de valeur réelle : choix moins option, en part de la plus grande des deux) par option ignorée
    ignored: tuple[tuple[str, float], ...]
    crowd: tuple[int, ...] | None  # adversaires perçus autour du point visé, par rayon de `CROWD_RADII_M`
    pass_length_m: float | None = None  # passe décidée : longueur
    pass_gain_m: float = 0.0  # passe décidée : mètres gagnés vers le but
    switch: bool = False  # passe décidée : changement de côté
    between_lines: bool = False  # passe décidée : receveur entre les milieux et les défenseurs adverses


def zone_of(team: str, x: float) -> str:
    """Tiers du terrain du point `x`, vu par `team` (domicile attaque vers x croissant)."""
    ahead = progress(team, x)
    return "tiers défensif" if ahead < PITCH_LENGTH_M / 3.0 else "tiers médian" \
        if ahead < 2.0 * PITCH_LENGTH_M / 3.0 else "tiers offensif"


def _group(poste: str) -> str:
    group = position_group(poste)
    return {GOALKEEPER: "gardien", DEFENDER: "défenseur", ATTACKER: "attaquant"}.get(group, "milieu")


def obvious_options(holder: PlayerState, players: list[PlayerState], goal: Vec2) -> list[PlayerState]:
    """Options offensives évidentes du porteur sur le monde réel (voir le module)."""
    opponents = [p for p in players if p.team != holder.team]
    holder_to_goal = holder.position.distance_to(goal)
    found = []
    for mate in players:
        if mate.team != holder.team or mate.name == holder.name or mate.poste == "GK":
            continue
        if any(o.position.distance_to(mate.position) < FREE_M for o in opponents):
            continue
        if not (mate.position.distance_to(goal) < holder_to_goal or lane(mate.team, mate.position.y) in EXTERIEURS):
            continue
        if is_offside_position(holder.team, mate.position, holder.position, opponents):
            continue
        if pass_success_probability(holder, mate, opponents) < OPEN_LANE_PROBABILITY:
            continue
        found.append(mate)
    return found


def played_kind(holder: PlayerState, action, goal: Vec2) -> str:
    """Ce que le porteur joue : passe vers l'avant (au moins 5 m gagnés vers le but), latérale, en retrait (au moins 5 m
    perdus), relance longue, centre, conduite, tir, geste du duel, dégagement."""
    if action.kind == "pass":
        if getattr(action, "cross", False):
            return "centre"
        if getattr(action, "lofted", False):
            return "relance longue"
        gain = holder.position.distance_to(goal) - _aimed_point(action).distance_to(goal)
        return "passe vers l'avant" if gain >= 5.0 else "passe en retrait" if gain <= -5.0 else "passe latérale"
    return {"dribble": "conduite", "shot": "tir", "take_on": "geste du duel", "hook": "geste du duel",
            "clearance": "dégagement"}.get(action.kind, action.kind)


def _aimed_point(action) -> Vec2:
    spot = getattr(action, "spot", None)
    return spot if spot is not None else action.target.position


def _between_lines(team: str, point: Vec2, opponents: list[PlayerState]) -> bool:
    """Receveur entre les lignes (09e) : plus avancé que la ligne des milieux adverses (leur hauteur moyenne), moins que
    leur avant-dernier joueur (la ligne du hors-jeu), dans la largeur de leurs défenseurs."""
    mids = [progress(team, o.position.x) for o in opponents if _group(o.poste) == "milieu"]
    backs = [o.position.y for o in opponents if _group(o.poste) == "défenseur"]
    line = second_last_defender_progress(team, opponents)
    if not mids or not backs or line is None:
        return False
    ahead = progress(team, point.x)
    return sum(mids) / len(mids) < ahead < line and min(backs) <= point.y <= max(backs)


def _cause(mate: PlayerState, audit: tuple, chosen, holder: PlayerState) -> tuple[str, float]:
    """Cause d'une option évidente non jouée, lue sur ce que la décision a calculé (`Action.audit`)."""
    seen, onside, candidates, options, seen_chosen = audit
    if mate.name not in seen:
        far = holder.position.distance_to(mate.position) > vision_range_m(effective_rating(holder, "Vision"))
        cause = HORS_PORTEE if far else NON_REPEREE
        if any(o.kind == "pass" and getattr(o, "lofted", False) and o.target is not None and o.target.name == mate.name
               for o in options):
            cause = RELANCE_LONGUE
        return cause, 0.0
    if mate.name not in onside:
        return HORS_JEU_PERCU, 0.0
    if mate.name not in candidates:
        return CONTRE_ATTAQUE, 0.0
    passes = [o for o in options if o.kind == "pass" and o.target is not None and o.target.name == mate.name]
    ground = [o for o in passes if not getattr(o, "lofted", False)]
    if not ground:
        return (RELANCE_LONGUE if passes else GESTE), 0.0
    mine = max(ground, key=lambda o: o.value)
    scale = max(abs(chosen.value), abs(mine.value), 1e-9)  # écart borné : -2 à 2 (négatif : l'option valait plus)
    if mine.value <= chosen.value:
        return MOINS_BIEN_NOTEE, (chosen.value - mine.value) / scale
    seen_mine = mine.value if mine.seen_value is None else mine.seen_value
    return (PERCEPTION_08 if seen_mine < seen_chosen else ERREUR_DECISIONS), (chosen.value - mine.value) / scale


def audit_decision(holder: PlayerState, players: list[PlayerState], goal: Vec2, action,
                   seen_opponents: list[PlayerState] | None) -> FreePlayerAudit:
    """Diagnostic d'une décision : options évidentes, causes de celles qui ne sont pas jouées, ce qui est joué à la place,
    saturation perçue du point visé et nature de la passe décidée. Sans `Action.audit` (scènes de test qui remplacent
    `choose_action`), les causes ne sont pas lues."""
    opponents = [p for p in players if p.team != holder.team]
    obvious = obvious_options(holder, players, goal)
    target = getattr(action, "target", None)
    played_names = {target.name} if action.kind == "pass" and target is not None else set()
    audit = getattr(action, "audit", ())
    ignored = tuple(_cause(m, audit, action, holder) for m in obvious if m.name not in played_names) if audit else ()
    point = _aimed_point(action) if action.kind == "pass" and target is not None else getattr(action, "point", None)
    if action.kind in ("shot", "clearance"):
        point = None
    seen = opponents if seen_opponents is None else seen_opponents
    crowd = None if point is None else tuple(sum(o.position.distance_to(point) <= r for o in seen if o.poste != "GK")
                                             for r in CROWD_RADII_M)
    length = gain = None
    switch = between = False
    if action.kind == "pass" and target is not None and not getattr(action, "cross", False):
        aimed = _aimed_point(action)
        length = holder.position.distance_to(aimed)
        gain = holder.position.distance_to(goal) - aimed.distance_to(goal)
        middle = PITCH_WIDTH_M / 2.0
        switch = (holder.position.y - middle) * (aimed.y - middle) < 0.0 and abs(aimed.y - holder.position.y) > SWITCH_WIDTH_M
        between = _between_lines(holder.team, aimed, opponents)
    return FreePlayerAudit(effective_rating(holder, "Vision"), effective_rating(holder, "Flair"), _group(holder.poste), zone_of(holder.team, holder.position.x),
                           played_kind(holder, action, goal), len(obvious),
                           any(m.name in played_names for m in obvious), ignored, crowd, length, gain or 0.0, switch,
                           between)
