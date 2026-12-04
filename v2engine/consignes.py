"""Consignes d'équipe (ticket v2-realisme/13a, lot L01) : lecture des styles et de la note de l'entraîneur, structure
neutre.

Le moteur V2 lit les styles déclarés de l'entraîneur (`ligue1sim.coaches.coach_styles`, en lecture seule, D-V02) et sa
note /100 (`coaches.coach_note`), et en tire une fiche de consignes par équipe : six leviers, chacun un modulateur autour
de 1 (1 = neutre, le jeu d'aujourd'hui). Chaque style ajoute ses écarts (`STYLE_LEVERS`), la somme est bornée par
`STYLE_BOUNDS`, le plafond de cumul de la V1 (`simulation._STYLE_MODIFIER_BOUNDS`, 0,85-1,15, recopié ici : pas
d'import d'un nom privé, ticket 19).

**Aucun effet sur le jeu dans ce ticket** : `STYLE_LEVERS` est vide, toutes les consignes valent 1, et aucun module du
moteur ne les lit encore. Elles sont tracées (`MatchTrace.instructions`). Les tickets des styles (13b à 13g, lots L08 à
L12) remplissent la table et branchent chaque levier sur son mécanisme ; la répartition par phase de jeu et l'arbitrage
des styles contradictoires sont au ticket 13j (lot L07), la note du coach au 13k (lot L12).

Constantes proposées par Claude et validées par délégation du propriétaire le 04/12/2026 (« Considéré que je valide
toujours tes recommandations », 03/12/2026) : six leviers sans dimension, neutres à 1 ; cumul additif des styles, comme
la V1 ; bornes de la V1. Chiffres réels : sans objet (structure)."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from ligue1sim import coaches

# leviers, dans l'ordre de la fiche : hauteur du bloc, intensité du pressing, largeur, tempo, part de jeu direct,
# joueurs projetés vers l'avant
LEVERS: tuple[str, ...] = ("block_height", "pressing", "width", "tempo", "direct_play", "projected_players")
NEUTRAL = 1.0
STYLE_BOUNDS = (0.85, 1.15)  # plafond de cumul de la V1, tous styles confondus, par levier
# style -> {levier: écart au neutre}. Vide au ticket 13a : rempli par les tickets des styles (13b à 13g).
STYLE_LEVERS: dict[str, dict[str, float]] = {}


@dataclass(frozen=True)
class TeamInstructions:
    """Fiche de consignes d'une équipe : styles lus, note du coach (None sans coach ou note inconnue), leviers."""
    styles: tuple[str, ...] = ()
    coach_note: float | None = None
    block_height: float = NEUTRAL
    pressing: float = NEUTRAL
    width: float = NEUTRAL
    tempo: float = NEUTRAL
    direct_play: float = NEUTRAL
    projected_players: float = NEUTRAL


def combine(styles: frozenset[str] | set[str] | tuple[str, ...], note: float | None = None,
            table: Mapping[str, Mapping[str, float]] | None = None) -> TeamInstructions:
    """Fiche de consignes pour ces styles : pour chaque levier, 1 + somme des écarts des styles, bornée par
    `STYLE_BOUNDS`. `table` : table des écarts (par défaut `STYLE_LEVERS`) ; un style absent de la table est sans
    effet. Les styles sont triés : la fiche ne dépend pas de l'ordre de lecture."""
    table = STYLE_LEVERS if table is None else table
    ordered = tuple(sorted(styles))
    low, high = STYLE_BOUNDS
    levers = {lever: min(high, max(low, NEUTRAL + sum(table.get(s, {}).get(lever, 0.0) for s in ordered)))
              for lever in LEVERS}
    return TeamInstructions(styles=ordered, coach_note=note, **levers)


def team_instructions(club_name: str) -> TeamInstructions:
    """Consignes de l'équipe `club_name`, lues dans le fichier des entraîneurs. Club inconnu ou sans entraîneur :
    aucun style, pas de note, consignes neutres."""
    return combine(coaches.coach_styles(club_name), coaches.coach_note(club_name))
