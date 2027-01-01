"""Format de trace de match (D-V04, docs/TRD_V2.md) : position de chaque joueur et du ballon à
chaque instant échantillonné, calculée une fois côté serveur (voir `match.py`) puis destinée à
être rejouée par un rendu -- même principe calcul-puis-rejeu que la V1, mais contenu physique et
continu au lieu de narratif. Le rendu lui-même n'est pas construit en Phase 1 (voir
docs/PLAN_V2.md) : ce module ne fait que produire et porter les données."""

from __future__ import annotations

from dataclasses import dataclass, field

from v2engine.added_time import display_minute
from v2engine.cerveau import Intention
from v2engine.consignes import TeamInstructions
from v2engine.geometry import Vec2


@dataclass(frozen=True)
class PlayerSnapshot:
    name: str
    team: str  # "home" / "away"
    poste: str
    position: Vec2
    intention: Intention | None = None  # ce que le joueur cherche à faire à cet instant (ADR 0001)
    role: str = ""  # rôle du joueur (mezzala, pivot, latéral...), ticket v2-realisme/02c ; sans effet sur le jeu
    energy: float = 1.0  # part de sa réserve d'énergie restante (ticket v2-realisme/12e)
    facing: Vec2 = Vec2(1.0, 0.0)  # cap du corps, vecteur unitaire (ticket v2-realisme/07a)


@dataclass(frozen=True)
class BallSnapshot:
    position: Vec2
    holder: str | None = None  # porteur du ballon à cet instant (None = ballon en l'air ou libre), pour afficher son nom
    mode: str = "sol"  # "sol" ou "aérien" (ticket v2-collectif/29), pour le rendu
    dead: bool = False  # ballon mort, en attente d'une remise en jeu (ticket v2-collectif/29)
    z: float = 0.0  # hauteur du bas du ballon, m (ticket v2-hauteur-ballon/02a1 ; affichée par le 02b)


@dataclass(frozen=True, slots=True)
class BallPoint:
    """Point de la piste du ballon (ticket v2-correctifs-ecran/04a), relevé à chaque pas du moteur : l'écran suit le
    ballon plus finement que les joueurs, sans voir un virage ou un ralentissement coupé entre deux images."""
    minute: float
    position: Vec2
    mode: str = "sol"
    holder: str | None = None
    dead: bool = False  # ballon mort : l'écran ne lisse pas la piste, le moteur le pose au point de remise (ticket 04b)
    z: float = 0.0  # hauteur du bas du ballon, m (ticket v2-hauteur-ballon/02a1)
    # ballon tenu : écart à son porteur, m (lot v2-realisme/L17, ballon devant le porteur) ; None, ballon libre
    lead: Vec2 | None = None


@dataclass(frozen=True)
class Tick:
    minute: float  # minute de match simulée
    players: tuple[PlayerSnapshot, ...]
    ball: BallSnapshot
    # secondes affichées depuis le début de la période (`horloge`, format-court/01) ; None : trace d'avant
    clock: float | None = None


@dataclass(frozen=True)
class DecisionRecord:
    """Une décision du porteur (journal des décisions, ADR 0001)."""
    minute: float
    player: str
    team: str
    action: str  # "shot" | "pass" | "dribble"
    target: str | None  # coéquipier visé, pour une passe
    considered: int  # options envisagées
    best: bool  # meilleure option prise
    best_kind: str | None = None  # meilleur choix factuel (ticket v2-collectif/33)
    gap: float = 0.0  # valeur réelle perdue par rapport au meilleur choix factuel, en part de celui-ci
    rotation_s: float = 0.0  # rotation avant que la passe ou le tir parte (ticket v2-realisme/07e)
    backheel: bool = False  # passe en talonnade (ticket v2-realisme/07e)
    # adversaires hors de son champ de vision à la décision (ticket v2-realisme/08a) : tous, et à 5 m au plus
    unseen_opponents: int = 0
    unseen_near: int = 0
    # mémoire du porteur sur les adversaires qu'il ne voit pas (ticket v2-realisme/08b) : âge moyen de leur dernière vue,
    # erreur moyenne et maximale de leur position perçue (extrapolée) contre leur position réelle
    memory_age_s: float = 0.0
    memory_error_mean_m: float = 0.0
    memory_error_max_m: float = 0.0
    memory_stale: int = 0  # adversaires perçus avec plus de 4 s de retard et plus de 10 m d'erreur (ticket v2-realisme/08d, mesure)
    near_opponents: int = 0  # adversaires à 5 m au plus, vus ou non : dénominateur de `unseen_near` (ticket v2-realisme/08f)
    one_touch: bool = False  # passe jouée de première, sans contrôle (ticket v2-collectif/31a)
    # relance longue en l'air (ticket v2-collectif/15a) et pourquoi : meilleures valeurs réelles d'une passe au sol et
    # d'une relance longue quand une relance longue était envisagée (zone de construction), sinon None
    lofted: bool = False
    best_short_value: float | None = None
    best_long_value: float | None = None
    # diagnostic du joueur libre (lot v2-realisme/L42a) : `joueur_libre.FreePlayerAudit`, mesure seule
    free_player: object | None = None


@dataclass(frozen=True)
class SituationRecord:
    """Changement de situation de jeu d'une équipe (ticket v2-collectif/03)."""
    minute: float
    team: str
    situation: str


@dataclass(frozen=True)
class PressRecord:
    """Changement de presseur d'une équipe (ticket v2-realisme/10a), trace seulement : qui presse (vide : plus personne),
    si le porteur est dans sa zone de responsabilité (None : pas de bloc ou pas de presseur) et la distance du point
    où il presse à sa place de référence sans ballon. Un presseur court jusqu'au changement suivant de son équipe."""
    minute: float
    team: str
    player: str
    poste: str
    in_zone: bool | None
    reference_distance_m: float | None


@dataclass(frozen=True)
class BoxAttackRecord:
    """Changement des attaquants de surface désignés d'une équipe (ticket v2-realisme/31b1), trace seulement : joueurs
    dans l'ordre de leur rang (vide : fin du déclenchement). Une désignation court jusqu'au changement suivant."""
    minute: float
    team: str
    players: tuple[str, ...]


@dataclass(frozen=True)
class LineExitRecord:
    """Changement d'état d'un défenseur central (ticket v2-realisme/10b), trace seulement : `exit` vrai quand il presse,
    marque ou couvre (`role`) à plus de 10 m de sa place de référence sans ballon sans être plus près de son but
    qu'elle ; `covered` : un partenaire est à 5 m ou moins de cette place ; `threatened` : un adversaire de champ en est
    à 20 m ou moins. Un état court jusqu'au changement suivant du même joueur."""
    minute: float
    team: str
    player: str
    role: str  # vide hors sortie
    exit: bool
    covered: bool
    threatened: bool


@dataclass(frozen=True)
class DepthCoverRecord:
    """Changement du défenseur qui couvre la profondeur d'une équipe (ticket v2-realisme/10c), trace seulement :
    `player` vide quand personne ne couvre. Un état court jusqu'au changement suivant de la même équipe."""
    minute: float
    team: str
    player: str


@dataclass(frozen=True)
class GoalEvent:
    minute: float
    team: str  # "home" / "away"
    # Ticket v2-realisme/19b : buteur = dernier joueur à avoir touché le ballon ; but contre son camp si son équipe n'est
    # pas celle qui marque. Tir cadré contré qui entre : but du tireur, dernier toucheur le défenseur (ticket L205).
    scorer: str | None = None
    last_toucher: str | None = None
    own_goal: bool = False


@dataclass(frozen=True)
class OffsideEvent:
    """Hors-jeu sifflé (ticket v2-collectif/23) : `team` est l'équipe qui le commet (celle de l'attaquant
    signalé), `player` le joueur signalé, `x`/`y` l'endroit où le ballon a été touché (le coup franc est donné
    là, simplifié)."""
    minute: float
    team: str  # "home" / "away"
    player: str
    x: float
    y: float


@dataclass(frozen=True)
class RestartEvent:
    """Remise en jeu jouée (ticket v2-collectif/29) : `minute` de la sortie (ou du but), `kind` touche, sortie de but,
    corner ou engagement, `team` l'équipe qui remet en jeu, `x`/`y` le point de remise, `last_toucher` le dernier
    joueur à avoir touché le ballon, `dead_s` la durée du ballon mort, `long` jouée au-delà de `LONG_RESTART_M`
    (`restart.py`), `target` le receveur visé."""
    minute: float
    kind: str
    team: str
    x: float
    y: float
    last_toucher: str | None
    dead_s: float
    long: bool
    target: str | None = None
    shot: bool = False  # coup franc frappé au but (ticket v2-collectif/30)


@dataclass(frozen=True)
class AerialDuelRecord:
    """Duel aérien loyal (ticket v2-realisme/15b1, report fusion-sur-main/04b1), trace seulement : gagnant et perdant,
    équipe du gagnant, leurs tailles (m), la chance qu'avait le gagnant, la hauteur du bas du ballon au contact (m), le
    joueur que le ballon atteignait le premier (`first`), le lieu, et l'origine du ballon aérien en cours (`kind`,
    `BallState.aerial_kind`, `None` hors sélection : rebond, déviation)."""
    minute: float
    winner: str
    loser: str
    team: str
    winner_height_m: float
    loser_height_m: float
    probability: float
    ball_z_m: float
    first: str
    x: float
    y: float
    kind: str | None = None


@dataclass(frozen=True)
class AerialChallengeRecord:
    """Contact d'un duel aérien jugé par l'arbitre (ticket v2-realisme/15b2, report fusion-sur-main/04b2), trace
    seulement : situation (épaule contre épaule, par derrière, bascule), fautif possible (`fouler`, de l'équipe `team`)
    et sa victime, la chance de faute, `foul` si elle est sifflée, sa gravité (vide sans faute) et le lieu (la
    victime)."""
    minute: float
    situation: str
    fouler: str
    victim: str
    team: str
    probability: float
    foul: bool
    severity: str
    x: float
    y: float


@dataclass(frozen=True)
class HeaderRecord:
    """Contact de la tête d'un joueur de champ (ticket v2-realisme/15c1, report fusion-sur-main/04c), trace seulement :
    le geste choisi (`gesture` : remise, tir, dégagement ou amorti), le coéquipier visé d'une remise, la hauteur du
    ballon au contact et le lieu."""
    minute: float
    team: str
    player: str
    gesture: str
    target: str | None
    ball_z_m: float
    x: float
    y: float


@dataclass(frozen=True)
class AerialRecord:
    """Joueurs retenus d'une équipe sur un ballon aérien, à son lancement (ticket v2-realisme/15a2, report
    fusion-sur-main/04a2), trace seulement : `passing` l'équipe qui l'a lancé, joueurs dans l'ordre de leur rang (vide :
    personne d'éligible), leur point d'attaque, leur marge (s) et le receveur visé de la passe."""
    minute: float
    team: str
    passing: bool
    players: tuple[str, ...]
    points: tuple[tuple[float, float], ...]
    margins_s: tuple[float, ...]
    receiver: str | None
    kind: str | None = None  # origine : relance longue, centre, coup franc lobé, corner, sortie de but... (A2 du 04a2)


@dataclass(frozen=True)
class ReceptionEvent:
    """Ballon contrôlé (ticket v2-realisme/07c) : `kind` de face, de profil ou dos au jeu (`reception.reception_type`),
    `facing_goal_deg` l'angle entre le cap du receveur et le but adverse, `ball_facing_deg` l'angle entre son cap et la
    direction d'où vient le ballon (0 : il lui fait face), `origin` comment il le reçoit (vocabulaire du tir : passe au
    sol, en profondeur, en retrait, centre, récupération, rebond), `intended` s'il était le receveur visé de la passe."""
    minute: float
    team: str
    player: str
    poste: str
    kind: str
    facing_goal_deg: float
    ball_facing_deg: float
    origin: str
    intended: bool
    # mémoire du receveur sur les adversaires qu'il ne voit pas à la réception (ticket v2-realisme/08b), comme `DecisionRecord`
    memory_age_s: float = 0.0
    memory_error_mean_m: float = 0.0
    memory_error_max_m: float = 0.0
    oriented: bool = False  # contrôle orienté tiré à la réception (ticket v2-collectif/31b ; sans effet s'il joue de première)
    first_time: bool = False  # il pense à jouer de première (ticket v2-collectif/31a)
    ball_speed_mps: float = 0.0  # vitesse du ballon reçu (ticket v2-collectif/31c : ballon dur, moins souvent orienté)
    blind: bool = False  # contrôle à l'aveugle, ballon dans le dos d'un joueur non lancé, compté dos au jeu (v2-realisme/07d)
    facing_run: bool = False  # corps tourné vers sa course au contact (07b), mesure seule (ticket v2-realisme/07g)
    x: float = 0.0  # place du receveur au contrôle (ticket v2-realisme/10d : passes reçues dans l'axe devant la surface)
    y: float = 0.0
    band: str = "pied"  # tranche du corps qui touche le ballon : pied, corps, tête (03a), mains du gardien (03b)


@dataclass(frozen=True)
class ScanEvent:
    """Début d'un scan, tour de tête qui rafraîchit la mémoire de perception (ticket v2-realisme/08c) : `has_ball` si le
    joueur portait le ballon."""
    minute: float
    team: str
    player: str
    has_ball: bool
    defending: bool = False  # son équipe n'a pas le ballon (ticket v2-realisme/08e : il ne suit plus le ballon le temps du scan)


@dataclass(frozen=True)
class ShotEvent:
    """Tir (ticket v2-collectif/28b) : `team` et `player` le tireur, `x`/`y` le lieu du tir, `quality` la qualité de
    l'occasion (ticket 28a, chance de but s'il n'est pas contré, contre compris), `outcome` l'issue tirée au départ (but,
    à côté, contré, capté, repoussé, claqué ; un tir « à côté » peut encore être dévié en route), `origin` comment le
    tireur a eu le ballon (passe au sol, passe en retrait, passe en profondeur, centre, dribble, rebond, récupération,
    coup franc, penalty). Le rendu rejoue l'issue enregistrée."""
    minute: float
    team: str
    player: str
    x: float
    y: float
    quality: float
    outcome: str
    origin: str
    # Tir en vol (ticket v2-realisme/05b) : temps de vol (s) et écart au gardien (m) quand le ballon passe au plus près de
    # lui ; `None` si le gardien n'a pas eu à juger le tir (hors cadre, tir tiré au départ).
    keeper_time_s: float | None = None
    keeper_gap_m: float | None = None
    keeper_speed_mps: float | None = None  # vitesse du ballon quand il passe au gardien (réserve A4 du 05h)
    keeper_toward_mps: float | None = None  # élan du gardien à la frappe vers le ballon, négatif à contre-pied (ticket 03f)
    # Contre physique (ticket v2-realisme/05c) : point de contact du tir contré.
    block_x: float | None = None
    block_y: float | None = None
    block_exit_deg: float | None = None  # angle de sortie du ballon contré avec la direction du tir (0 : il continue ; ticket 05d)
    # xG (ticket v2-realisme/06a) : neutre (tireur et gardien moyens, `shooting.neutral_xg`) ; après frappe, pour un tir non
    # contré (`shooting.post_shot_xg`, 0 hors du cadre) ; `None` si non défini (tir contré, penalty).
    xg: float | None = None
    post_shot_xg: float | None = None
    # Hauteur (ticket v2-hauteur-ballon/02a2) : bas du ballon (m) quand le tir en vol franchit la ligne de but ; `None` s'il
    # ne l'a pas franchie (arrêté, contré, dévissé, penalty).
    line_z_m: float | None = None
    fumbled: bool = False  # arrêt « repoussé » qui était une prise relâchée par le gardien (ticket v2-attributs-restants/03b2)
    # Lot v2-realisme/L36 : retard (s) avec lequel le gardien a vu le ballon, tir masqué (05k ; 0 sans écran) ; sa
    # réaction (`KEEPER_REACTIONS` : plongeon, pas, figé, contre-pied ; 03l), pour l'écran. `None` : tir non jugé.
    screen_delay_s: float | None = None
    keeper_reaction: str | None = None
    keeper_read: str | None = None  # parti tôt (03l) : « bon côté » ou « contre-pied » ; None : il a attendu le ballon
    # Lot v2-collectif/L33 (ticket 35c) : montant touché par le tir en vol, « poteau » ou « barre », et sa suite :
    # « rentré », « sortie de but » (directe, ballon parti au-dessus ou sur le côté), « en jeu au sol » ou « en jeu en
    # l'air » (renvoyé dans le terrain) ; None : aucun.
    woodwork: str | None = None
    woodwork_exit: str | None = None
    keeper_z_m: float | None = None  # bas du ballon (m) quand il passe au gardien (D-172, format-court/1.02) ; `None` : tir non jugé


@dataclass(frozen=True)
class ChanceEvent:
    """Grosse occasion (ticket v2-collectif/28c) : séquence dangereuse de `team` dont le pic de danger atteint le seuil
    (`occasion.BIG_CHANCE_DANGER`), avec ou sans tir. `start`, `peak_minute`, `end` : début, pic et fin de la séquence
    (minutes) ; `player`, `x`/`y` : l'attaquant de la meilleure occasion au pic et sa position ; `danger` : le pic
    (qualité de l'occasion x chance que le ballon lui parvienne) ; `outcome` : « tir : <issue du tir> », tacle,
    interception, gardien, dégagement, ballon non repris, danger retombé, « ballon mort : <remise> » ou fin de période ;
    `origin` : comment la situation est née, même vocabulaire que le tir (`ShotEvent.origin`)."""
    start: float
    peak_minute: float
    end: float
    team: str
    player: str
    x: float
    y: float
    danger: float
    outcome: str
    origin: str
    shot: bool


@dataclass(frozen=True)
class FoulEvent:
    """Faute (ticket v2-collectif/30) : `team` et `player` le fautif, `victim` le joueur fauté, `x`/`y` le lieu,
    `severity` la gravité (`duel.foul_severity`), `outcome` ce qu'en a fait l'arbitre : coup franc, penalty ou
    avantage (laissé jouer et acquis)."""
    minute: float
    team: str
    player: str
    victim: str
    x: float
    y: float
    severity: str
    outcome: str


# Journal des événements (ticket v2-realisme/19b) : types d'événements.
PASSE, CONTROLE_RATE, PERTE, TOUCHE_LONGUE = "passe", "contrôle raté", "perte", "touche longue"
DEGAGEMENT = "dégagement"  # dégagement de la tête (ticket v2-realisme/15c1)
# gestes de la tête (ticket v2-realisme/15c1), `HeaderRecord.gesture`
TETE_REMISE, TETE_TIR, TETE_DEGAGEMENT, TETE_AMORTI = "remise", "tir", "dégagement", "amorti"
TIR, CONTRE, ARRET, BUT = "tir", "contre", "arrêt", "but"
REMISE, FAUTE, HORS_JEU = "remise", "faute", "hors-jeu"
DUEL_EPAULE = "duel d'épaule"  # ticket v2-realisme/11c : `player` le gagnant, `other` le perdant
# contournement (ticket v2-realisme/04g) : `player` le porteur, `other` le défenseur ; `detail` « réussi » ou « raté »,
# suivi de « , dans sa surface » quand le porteur le tente dans la surface qu'il défend
CONTOURNEMENT = "contournement"
CROCHET = "crochet"  # crochet (ticket v2-realisme/04h, lot L19) : mêmes champs et même `detail` que le contournement
# tacle glissé (ticket v2-realisme/04j, lot L19) : `player` le porteur, `other` le tacleur ; `detail` « gagné », « raté »
# ou « faute »
TACLE_GLISSE = "tacle glissé"
# tacle gagné, ballon contré, libre (ticket v2-realisme/11u, lot L22) : `player` le porteur, `other` le tacleur ;
# `detail` « debout » ou « glissé ». Le ballon n'a pas encore changé d'équipe : l'événement suivant le dit.
TACLE_CONTRE = "tacle contré"
# plongeon du gardien dans les pieds (ticket v2-realisme/L100a1, DEC-303) : `player` le gardien, `other` le porteur ;
# `detail` « raté », « repoussé », « relâché » ou « capté » (`shooting`, mêmes issues qu'un arrêt). Repoussé ou relâché,
# le ballon n'a pas encore changé d'équipe.
PLONGEON = "plongeon"


@dataclass(frozen=True)
class TraceEvent:
    """Événement du journal (ticket v2-realisme/19b), dans l'ordre où le moteur le produit. `cause` : identifiant de
    l'événement du ballon qui le précède (vide pour un engagement, qui ouvre une chaîne). `detail` : précision selon le
    type (type de remise, issue d'un arrêt, façon de perdre le ballon) ; `other` : l'autre joueur (receveur visé, joueur
    qui récupère le ballon, joueur fauté)."""
    id: int
    minute: float
    kind: str
    team: str | None
    player: str | None
    cause: int | None
    detail: str | None = None
    other: str | None = None
    # Perte de balle au contact (tacle, conduite, rotation) : le porteur voyait-il l'adversaire qui l'a pris à cet instant ?
    # None pour tout autre événement (ticket v2-realisme/08f, mesure)
    seen: bool | None = None


class EventLog:
    """Écrit le journal : chaque événement prend pour cause le dernier événement du ballon, puis le devient."""

    def __init__(self, events: list[TraceEvent]) -> None:
        self.events = events
        self.last: int | None = events[-1].id if events else None

    def add(self, minute: float, kind: str, team: str | None, player: str | None, detail: str | None = None,
            other: str | None = None, start: bool = False, seen: bool | None = None) -> TraceEvent:
        event = TraceEvent(len(self.events), minute, kind, team, player, None if start else self.last, detail, other, seen)
        self.events.append(event)
        self.last = event.id
        return event

    def last_event(self) -> TraceEvent | None:
        return None if self.last is None else self.events[self.last]


def chain(events: list[TraceEvent], event_id: int) -> list[TraceEvent]:
    """Chaîne de causes de l'événement `event_id`, de son origine (un engagement) à lui."""
    out = []
    current: int | None = event_id
    while current is not None:
        out.append(events[current])
        current = events[current].cause
    return out[::-1]


@dataclass
class MatchTrace:
    home: str
    away: str
    tick_seconds: float  # intervalle de temps de match entre deux ticks enregistrés
    ticks: list[Tick] = field(default_factory=list)
    # Score : émerge entièrement du moteur (Phase 4, docs/PLAN_V2.md) -- jamais décidé à
    # l'avance, contrairement à la V1. `goals` horodate chaque but (minute, équipe) pour que le
    # rendu puisse révéler le score au fil du visionnage (US-29), pas avant.
    home_goals: int = 0
    away_goals: int = 0
    goals: list[GoalEvent] = field(default_factory=list)
    decisions: list[DecisionRecord] = field(default_factory=list)
    situations: list[SituationRecord] = field(default_factory=list)
    box_attacks: list[BoxAttackRecord] = field(default_factory=list)  # attaquants de surface (ticket v2-realisme/31b1)
    pressers: list[PressRecord] = field(default_factory=list)  # changements de presseur (ticket v2-realisme/10a)
    line_exits: list[LineExitRecord] = field(default_factory=list)  # sorties des centraux (ticket v2-realisme/10b)
    depth_covers: list[DepthCoverRecord] = field(default_factory=list)  # couverture de la profondeur (v2-realisme/10c)
    offsides: list[OffsideEvent] = field(default_factory=list)  # hors-jeu sifflés (ticket v2-collectif/23)
    restarts: list[RestartEvent] = field(default_factory=list)  # remises en jeu (ticket v2-collectif/29)
    fouls: list[FoulEvent] = field(default_factory=list)  # fautes (ticket v2-collectif/30)
    shots: list[ShotEvent] = field(default_factory=list)  # tirs et leur issue (ticket v2-collectif/28b)
    scans: list[ScanEvent] = field(default_factory=list)  # scans, un événement par début (ticket v2-realisme/08c)
    receptions: list[ReceptionEvent] = field(default_factory=list)  # contrôles et leur type (ticket v2-realisme/07c)
    aerial: list[AerialRecord] = field(default_factory=list)  # retenus sur ballon aérien (ticket v2-realisme/15a2)
    aerial_duels: list[AerialDuelRecord] = field(default_factory=list)  # duels aériens (ticket v2-realisme/15b1)
    aerial_challenges: list[AerialChallengeRecord] = field(default_factory=list)  # fautes aériennes (15b2)
    headers: list[HeaderRecord] = field(default_factory=list)  # gestes de la tête (ticket v2-realisme/15c1, 04c)
    chances: list[ChanceEvent] = field(default_factory=list)  # grosses occasions, avec ou sans tir (ticket 28c)
    reaction_delays_s: dict[str, float] = field(default_factory=dict)  # par joueur (Anticipation, ticket v2-collectif/03)
    # Minute du coup d'envoi de la 2e période (ticket v2-coach-et-gestion-de-match/07) ; None tant qu'elle n'est pas
    # jouée. Le moteur garde son sens de jeu : c'est l'écran qui retourne la scène à partir de cette minute.
    second_half_start_minute: float | None = None
    # Minutes de temps additionnel annoncées à la fin de chaque période (ticket v2-coach-et-gestion-de-match/03).
    added_minutes: list[int] = field(default_factory=list)
    events: list[TraceEvent] = field(default_factory=list)  # journal ordonné, avec les causes (ticket v2-realisme/19b)
    # Piste du ballon à chaque pas du moteur, quel que soit le sous-échantillonnage des ticks (ticket v2-correctifs-ecran/04a).
    ball_track: list[BallPoint] = field(default_factory=list)
    # Consignes d'équipe lues au coup d'envoi, « home » et « away » (ticket v2-realisme/13a) : tracées, sans effet.
    instructions: dict[str, TeamInstructions] = field(default_factory=dict)
    # Style calculé de chaque titulaire à son poste (chantier v2-styles-joueurs, ticket 01) ; il donne le rôle joué
    # depuis le ticket 02 (`roles.team_roles_from_styles`). Indexé par nom, comme les rôles du moteur.
    player_styles: dict[str, str] = field(default_factory=dict)

    def display_minute(self, minute: float) -> str:
        """Minute affichée (`12'`, `45+2'`, `90+4'`) d'un instant de la trace, pour le rendu et la narration."""
        shown = self.clock_at(minute)
        if shown is None:
            return display_minute(minute, self.second_half_start_minute)
        second, seconds = shown
        return display_minute(seconds / 60.0, 0.0 if second else None)

    def clock_at(self, minute: float) -> tuple[bool, float] | None:
        """(2e période ?, secondes affichées depuis le début de la période) à un instant de la trace, entre les deux
        images qui l'encadrent ; None sans image ou pour une trace d'avant l'horloge (format-court/01)."""
        if not self.ticks or self.ticks[0].clock is None:
            return None
        start = self.second_half_start_minute
        second = start is not None and minute >= start
        exact = max(0.0, minute * 60.0 / self.tick_seconds)
        i = min(len(self.ticks) - 1, int(exact + 1e-6))
        a, b = self.ticks[i], self.ticks[min(len(self.ticks) - 1, i + 1)]
        if second and a.minute < start:  # premières images de la 2e période
            return True, 0.0
        if not second and start is not None and b.minute >= start:
            return False, a.clock
        return second, a.clock + (b.clock - a.clock) * min(1.0, max(0.0, exact - i))

    def second_half_minute(self, shown_minute: float) -> float | None:
        """Instant de la trace où le chrono affiche `shown_minute` en 2e période (70.0, par exemple) ; None sans horloge ou si
        la 2e période n'a pas commencé, la fin du match si elle n'y arrive pas."""
        start = self.second_half_start_minute
        if start is None or not self.ticks or self.ticks[0].clock is None:
            return None
        return next((t.minute for t in self.ticks if t.minute >= start and t.clock >= (shown_minute - 45.0) * 60.0), self.ticks[-1].minute)

    def record(self, minute: float, players: list[PlayerSnapshot], ball: BallSnapshot, clock: float | None = None) -> None:
        self.ticks.append(Tick(minute=minute, players=tuple(players), ball=ball, clock=clock))

    def record_ball(self, minute: float, position: Vec2, mode: str, holder: str | None, dead: bool = False,
                    z: float = 0.0, lead: Vec2 | None = None) -> None:
        self.ball_track.append(BallPoint(minute=minute, position=position, mode=mode, holder=holder, dead=dead, z=z,
                                         lead=lead))

    def record_goal(self, team: str, minute: float, scorer: str | None = None, own_goal: bool = False,
                    last_toucher: str | None = None) -> None:
        if team == "home":
            self.home_goals += 1
        elif team == "away":
            self.away_goals += 1
        else:
            raise ValueError(f"équipe inconnue : {team!r} (attendu 'home' ou 'away')")
        self.goals.append(GoalEvent(minute=minute, team=team, scorer=scorer, last_toucher=last_toucher or scorer,
                                    own_goal=own_goal))

