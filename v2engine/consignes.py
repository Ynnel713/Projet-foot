"""Consignes d'équipe : lecture des styles et de la note de l'entraîneur (ticket v2-realisme/13a, lot L01), répartition
par phase de jeu et arbitrage des styles (ticket v2-realisme/13j, lot L07).

Le moteur V2 lit les styles déclarés de l'entraîneur (`ligue1sim.coaches.coach_styles`, en lecture seule, D-V02) et sa
note /100 (`coaches.coach_note`), et en tire une fiche de consignes par équipe : pour chacune des quatre phases de jeu
(`PHASES`), six leviers, chacun un modulateur autour de 1 (1 = neutre, le jeu d'aujourd'hui).

Arbitrage (13j) :
- un style n'agit que dans les phases et sur les leviers où il a un sens (`STYLE_PHASES`), avec une dose (multiplicateur
  de son écart : la Possession contre-presse à moitié, sur la seule transition défensive) ;
- budget : dans une phase, l'écart d'un levier est la moyenne des écarts des styles qui agissent sur ce levier, borné à
  `PHASE_BUDGET`. Un coach à quatre croix n'est jamais plus extrême que le plus extrême de ses styles : il est plus
  polyvalent ;
- couples contradictoires (`ARBITRATIONS`) : sur un levier où leurs écarts sont de signes opposés, le couple compte pour
  la moitié de l'écart du style retenu par défaut ; l'autre style garde la moitié du sien, sous une condition tracée
  (zone déclencheur, espace devant le porteur). Jamais une annulation à zéro, jamais une addition ; dans la moyenne
  du levier, le couple compte pour ses deux styles (un troisième style ne l'annule pas à lui seul) ;
- latéraux projetés en même temps (`fullbacks_projected`) : donnée lue par le style Défensif (13c).

**Aucun effet sur le jeu** : `STYLE_LEVERS` est vide, toutes les consignes valent 1, et aucun module du moteur ne les lit
encore. Elles sont tracées (`MatchTrace.instructions`). Les tickets des styles (13b à 13g, lots L08 à L12) remplissent
la table des écarts et branchent chaque levier sur son mécanisme, phase par phase ; la note du coach est au 13k (L12).

Constantes proposées par Claude et validées par délégation du propriétaire (« Considéré que je valide toujours tes
recommandations », 03/12/2026) : six leviers sans dimension, neutres à 1 (13a, 04/12/2026) ; phases, table phase × style,
budget à la moyenne borné au plafond de la V1 (± 0,15, `simulation._STYLE_MODIFIER_BOUNDS`, recopié ici : pas d'import
d'un nom privé, ticket 19), arbitrage des couples, zone déclencheur et latéraux projetés (13j, 05/12/2026, détail dans
`.scratch/v2-realisme/issues/L07-arbitrage-des-styles-et-roles-coherents.md`). Chiffres réels : sans objet (structure)."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from ligue1sim import coaches

# leviers, dans l'ordre de la fiche : hauteur du bloc, intensité du pressing, largeur, tempo, part de jeu direct,
# joueurs projetés vers l'avant
LEVERS: tuple[str, ...] = ("block_height", "pressing", "width", "tempo", "direct_play", "projected_players")
NEUTRAL = 1.0
PHASE_BUDGET = 0.15  # écart maximal d'un levier dans une phase, tous styles confondus (plafond de la V1)
STYLE_BOUNDS = (NEUTRAL - PHASE_BUDGET, NEUTRAL + PHASE_BUDGET)
# style -> {levier: écart au neutre}. Vide jusqu'aux tickets des styles (13b à 13g).
STYLE_LEVERS: dict[str, dict[str, float]] = {}

# phases de jeu (situations du ticket v2-collectif/03) : possession installée et dernier tiers ensemble
POSSESSION = "possession"
TRANSITION_OFFENSIVE = "transition offensive"
DEFENSE_PLACEE = "défense placée"
TRANSITION_DEFENSIVE = "transition défensive"
PHASES: tuple[str, ...] = (POSSESSION, TRANSITION_OFFENSIVE, DEFENSE_PLACEE, TRANSITION_DEFENSIVE)

# styles de la base (`coaches.STYLE_COLUMNS`)
CONTRE_ATTAQUE = "Contre attaque"
PRESSING = "Pressing"
DEFENSIF = "Défensif"
OFFENSIF = "Offensif"
POSSESSION_STYLE = "Possession"

_WITH_BALL = {"width": 1.0, "tempo": 1.0, "direct_play": 1.0, "projected_players": 1.0}
_TRANSITION = {"tempo": 1.0, "direct_play": 1.0, "projected_players": 1.0}
_WITHOUT_BALL = {"block_height": 1.0, "pressing": 1.0}
# style -> phase -> {levier: dose}. Une phase absente : le style n'y agit pas ; un levier absent : idem.
STYLE_PHASES: dict[str, dict[str, dict[str, float]]] = {
    POSSESSION_STYLE: {POSSESSION: _WITH_BALL, TRANSITION_OFFENSIVE: _TRANSITION,
                       TRANSITION_DEFENSIVE: {"pressing": 0.5}},  # contre-pressing réduit, hauteur du bloc intacte
    OFFENSIF: {POSSESSION: _WITH_BALL},
    CONTRE_ATTAQUE: {POSSESSION: _WITH_BALL, TRANSITION_OFFENSIVE: _TRANSITION},
    DEFENSIF: {POSSESSION: {"direct_play": 1.0, "projected_players": 1.0},  # les deux leviers du 13c avec ballon
               DEFENSE_PLACEE: _WITHOUT_BALL, TRANSITION_DEFENSIVE: _WITHOUT_BALL},
    PRESSING: {DEFENSE_PLACEE: _WITHOUT_BALL, TRANSITION_DEFENSIVE: _WITHOUT_BALL},
}

# conditions des couples contradictoires (tracées ; branchées par les tickets des styles)
ZONE_DECLENCHEUR = "zone déclencheur"
ESPACE_DEVANT = "espace devant le porteur"
# zone déclencheur du pressing d'un bloc Défensif + Pressing (lue par 13b)
PRESS_TRIGGERS: tuple[str, ...] = ("ballon dans sa moitié de terrain", "ballon dans un couloir",
                                   "passe en retrait adverse")
PRESS_TRIGGER_LANE_M = 12.0  # « couloir » : ballon à moins de 12 m de la touche

# latéraux projetés en même temps, avec ballon (lu par 13c) : sans plafond, les deux, le jeu d'aujourd'hui
FULLBACKS_FREE = 2
FULLBACKS_DEFENSIF = 0


@dataclass(frozen=True)
class Arbitration:
    """Couple contradictoire : sur un levier de signes opposés, la moitié de l'écart de `default` ; `conditional`
    garde la moitié du sien sous `condition` (None : pas de levier conditionnel). `fullbacks` : plafond des latéraux
    projetés en même temps, côté ballon (None : pas de plafond propre au couple)."""
    styles: frozenset[str]
    phases: tuple[str, ...]
    default: str
    conditional: str | None = None
    condition: str | None = None
    fullbacks: int | None = None


ARBITRATIONS: tuple[Arbitration, ...] = (
    Arbitration(frozenset({DEFENSIF, PRESSING}), (DEFENSE_PLACEE, TRANSITION_DEFENSIVE), default=DEFENSIF,
                conditional=PRESSING, condition=ZONE_DECLENCHEUR),
    Arbitration(frozenset({CONTRE_ATTAQUE, POSSESSION_STYLE}), (POSSESSION, TRANSITION_OFFENSIVE),
                default=POSSESSION_STYLE, conditional=CONTRE_ATTAQUE, condition=ESPACE_DEVANT),
    Arbitration(frozenset({DEFENSIF, OFFENSIF}), (POSSESSION,), default=OFFENSIF, fullbacks=1),
)
ARBITRATION_SHARE = 0.5  # part de l'écart gardée par chaque style d'un couple contradictoire


@dataclass(frozen=True)
class ConditionalLever:
    """Levier qui prend la valeur `value` seulement sous `condition` (couple contradictoire)."""
    condition: str
    lever: str
    value: float


@dataclass(frozen=True)
class PhaseInstructions:
    """Consignes d'une phase : styles qui y agissent, leviers (hors condition), leviers sous condition, plafond des
    latéraux projetés (possession), zone déclencheur du pressing (vide sans couple Défensif + Pressing)."""
    phase: str
    styles: tuple[str, ...] = ()
    block_height: float = NEUTRAL
    pressing: float = NEUTRAL
    width: float = NEUTRAL
    tempo: float = NEUTRAL
    direct_play: float = NEUTRAL
    projected_players: float = NEUTRAL
    conditional: tuple[ConditionalLever, ...] = ()
    fullbacks_projected: int = FULLBACKS_FREE
    press_triggers: tuple[str, ...] = ()


def _neutral_phases() -> tuple[PhaseInstructions, ...]:
    return tuple(PhaseInstructions(phase=p) for p in PHASES)


@dataclass(frozen=True)
class TeamInstructions:
    """Fiche de consignes d'une équipe : styles lus, note du coach (None sans coach ou note inconnue), consignes de
    chaque phase (dans l'ordre de `PHASES`)."""
    styles: tuple[str, ...] = ()
    coach_note: float | None = None
    phases: tuple[PhaseInstructions, ...] = _neutral_phases()

    def phase(self, name: str) -> PhaseInstructions:
        """Consignes de la phase `name` (une de `PHASES`)."""
        return next(p for p in self.phases if p.phase == name)


def _bounded(offset: float) -> float:
    low, high = STYLE_BOUNDS
    return min(high, max(low, NEUTRAL + offset))


def _phase(phase: str, styles: tuple[str, ...], table: Mapping[str, Mapping[str, float]]) -> PhaseInstructions:
    """Consignes de `phase` pour ces styles (triés) : moyenne par levier, arbitrage des couples, budget."""
    active = tuple(s for s in styles if phase in STYLE_PHASES.get(s, {}))
    couples = [a for a in ARBITRATIONS if phase in a.phases and a.styles <= set(active)]
    levers: dict[str, float] = {}
    conditional: list[ConditionalLever] = []
    for lever in LEVERS:
        offsets = {s: STYLE_PHASES[s][phase][lever] * table.get(s, {}).get(lever, 0.0)
                   for s in active if lever in STYLE_PHASES[s][phase]}
        contributions: list[float] = []  # écart d'un couple compté pour ses deux styles (réserve A2 de l'expert)
        settled: set[str] = set()
        for couple in couples:
            a, b = sorted(couple.styles)
            if a in offsets and b in offsets and offsets[a] * offsets[b] < 0.0:
                contributions += [ARBITRATION_SHARE * offsets[couple.default]] * len(couple.styles)
                if couple.conditional is not None and couple.condition is not None:
                    conditional.append(ConditionalLever(couple.condition, lever,
                                                        _bounded(ARBITRATION_SHARE * offsets[couple.conditional])))
                settled |= couple.styles
        contributions += [o for s, o in offsets.items() if s not in settled]
        levers[lever] = _bounded(sum(contributions) / len(contributions)) if contributions else NEUTRAL
    fullbacks = FULLBACKS_FREE
    if phase == POSSESSION and DEFENSIF in active:
        fullbacks = next((a.fullbacks for a in couples if a.fullbacks is not None), FULLBACKS_DEFENSIF)
    triggers = PRESS_TRIGGERS if any(a.condition == ZONE_DECLENCHEUR for a in couples) else ()
    return PhaseInstructions(phase=phase, styles=active, conditional=tuple(conditional),
                             fullbacks_projected=fullbacks, press_triggers=triggers, **levers)


def combine(styles: frozenset[str] | set[str] | tuple[str, ...], note: float | None = None,
            table: Mapping[str, Mapping[str, float]] | None = None) -> TeamInstructions:
    """Fiche de consignes pour ces styles, phase par phase. `table` : table des écarts (par défaut `STYLE_LEVERS`) ;
    un style absent de la table est sans effet sur les leviers. Les styles sont triés : la fiche ne dépend pas de
    l'ordre de lecture."""
    table = STYLE_LEVERS if table is None else table
    ordered = tuple(sorted(styles))
    return TeamInstructions(styles=ordered, coach_note=note, phases=tuple(_phase(p, ordered, table) for p in PHASES))


def team_instructions(club_name: str) -> TeamInstructions:
    """Consignes de l'équipe `club_name`, lues dans le fichier des entraîneurs. Club inconnu ou sans entraîneur :
    aucun style, pas de note, consignes neutres."""
    return combine(coaches.coach_styles(club_name), coaches.coach_note(club_name))
