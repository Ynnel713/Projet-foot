"""Entente passeur-receveur (lot v2-collectif/L40b) : chance que le receveur lise une passe d'anticipation.

Une **passe d'anticipation** part dans l'espace derrière la ligne vers un coéquipier qui n'a pas encore lancé son appel :
le passeur parie qu'il va partir. Au départ du ballon, un tirage décide si le receveur lit l'intention ; non lue
(**mésentente**), il attendait le ballon dans les pieds et ne part qu'après son délai de réaction plus
`MISREAD_TURN_S` (`match._execute`, `cerveau.decide`).

Note d'entente du duo : `RECEIVER_SHARE` x la note du receveur dans le contexte « lire l'intention du passeur »
(`contextes.LIRE_L_INTENTION` : Anticipation 0,4, Off the Ball 0,4, Teamwork 0,2), plus `TEAM_SHARE` x les automatismes
de l'équipe (moyenne du même contexte sur ses joueurs de champ), plus `NEIGHBOUR_BONUS` pour deux postes voisins
(latéral et ailier du même côté, meneur et avant-centre, deux milieux axiaux). Chance de lire : 20 % à 45, 85 % à 80,
linéaire, bornée entre 10 et 95 % (décision du propriétaire du 08/12/2026, « Courbe plus raide » : la première courbe,
25 % à 11, 55 % à 55, 85 % à 99, ne séparait pas les équipes de Ligue 1, dont les automatismes vont de 54 à 76 : 56 %
contre 66 % de passes lues). Le passeur connaît ses partenaires : la valeur de l'option lit cette chance
(`decision.evaluate_options`), perçue avec l'erreur de Decisions déjà en place.

Constantes proposées par Claude, validées par le propriétaire le 08/12/2026 ; chiffres réels non trouvés. Aucune donnée
de cohésion d'équipe dans la base (attributs FMInside seuls). Fonctions pures, sans tirage."""

from __future__ import annotations

from v2engine.contextes import LIRE_L_INTENTION, contextual_rating
from v2engine.movement import PlayerState

__all__ = ["MISREAD_TURN_S", "NEIGHBOUR_BONUS", "READ_BOUNDS", "RECEIVER_SHARE", "TEAM_SHARE", "neighbours",
           "intention_note", "read_probability", "team_automatisms", "understanding_note"]

MISREAD_TURN_S = 0.5  # retard en plus du délai de réaction quand la passe d'anticipation n'est pas lue
NEIGHBOUR_BONUS = 8.0  # points d'entente en plus pour deux postes voisins
RECEIVER_SHARE = 0.6
TEAM_SHARE = 0.4
_READ_CHANCE = ((45.0, 0.20), (80.0, 0.85))  # (note d'entente, chance de lire), linéaire sur la plage réelle
READ_BOUNDS = (0.10, 0.95)

# paires de postes voisins (ordre indifférent)
_NEIGHBOURS = frozenset(frozenset(pair) for pair in (
    ("LB", "AG"), ("RB", "AD"),  # latéral et ailier du même côté
    ("MOC", "BU"), ("MOC", "ATT"),  # meneur et avant-centre
    ("MC", "MC"), ("MC", "MDC"), ("MDC", "MDC"),  # deux milieux axiaux
))


def neighbours(poste_a: str, poste_b: str) -> bool:
    """Deux postes voisins, qui jouent ensemble et se connaissent (voir `_NEIGHBOURS`)."""
    return frozenset((poste_a, poste_b)) in _NEIGHBOURS


def intention_note(player: PlayerState) -> float:
    """Note de `player` dans le contexte « lire l'intention du passeur » (seule lecture du contexte, règle R1)."""
    return contextual_rating(player, LIRE_L_INTENTION)


def team_automatisms(team: list[PlayerState]) -> float:
    """Automatismes d'une équipe : moyenne du contexte « lire l'intention du passeur » sur ses joueurs de champ."""
    field = [p for p in team if p.poste != "GK"]
    if not field:
        return 0.0
    return sum(intention_note(p) for p in field) / len(field)


def understanding_note(passer: PlayerState, receiver: PlayerState, team: list[PlayerState]) -> float:
    """Note d'entente du duo `passer` -> `receiver` ; `team` : les joueurs de leur équipe sur le terrain."""
    note = RECEIVER_SHARE * intention_note(receiver) + TEAM_SHARE * team_automatisms(team)
    return note + (NEIGHBOUR_BONUS if neighbours(passer.poste, receiver.poste) else 0.0)


def read_probability(note: float) -> float:
    """Chance que le receveur lise la passe d'anticipation, selon la note d'entente du duo (linéaire, bornée)."""
    (n0, p0), (n1, p1) = _READ_CHANCE
    low, high = READ_BOUNDS
    return min(max(p0 + (note - n0) / (n1 - n0) * (p1 - p0), low), high)
