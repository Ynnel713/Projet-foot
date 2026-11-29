"""État du ballon pendant une simulation (Phase 2, docs/PLAN_V2.md) : position/vitesse comme en
Phase 1, plus la possession (quel joueur le contrôle, le cas échéant). Distinct de
`trace.BallSnapshot` (instantané figé destiné au rendu, pas d'état de simulation)."""

from __future__ import annotations

from dataclasses import dataclass, field

from typing import TYPE_CHECKING

from v2engine.geometry import Vec2

if TYPE_CHECKING:
    from v2engine.restart import Restart
    from v2engine.trace import EventLog, FoulEvent


@dataclass
class ShotFlight:
    """Tir en vol (tickets v2-realisme/05a et 05b) : `team` du tireur, `origin` le point de départ, `slope` la pente
    verticale (tangente de l'écart en hauteur), `rank` le rang du tir dans la trace (-1 sans trace), `chance` sa chance de
    but au départ (sert à l'issue d'un arrêt, ticket 28b), `on_target` s'il finira dans le cadre (le gardien ne va que
    sur ceux-là), `keeper_at_m` la distance parcourue quand il passe au plus près du gardien (`None` : déjà jugé ou pas
    de gardien), `elapsed_s` le temps de vol."""
    team: str
    origin: Vec2
    slope: float
    rank: int
    chance: float = 0.0
    on_target: bool = False
    keeper_at_m: float | None = None
    elapsed_s: float = 0.0
    keeper_from: Vec2 | None = None  # position du gardien adverse à la frappe : il y reste pendant le vol (réserve A1, 05h)
    tried: set[str] = field(default_factory=set)  # défenseurs qui ont déjà tenté de contrer ce tir (ticket 05c)
    speed_mps: float = 30.0  # vitesse de départ (`match.SHOT_SPEED_MPS`, tête : `tete.header_speed_mps`, ticket 15c)


@dataclass
class BallState:
    position: Vec2
    velocity: Vec2
    holder: str | None = None  # nom du joueur en contrôle du ballon, None = ballon libre
    # Instant (s de match) avant lequel le porteur garde son choix en cours -- conduite de balle
    # entre deux réévaluations (`decision.DECISION_INTERVAL_S`).
    next_decision_s: float = 0.0
    # Adversaires qui ont lu la passe en cours et le point où ils courent la couper (Anticipation,
    # `anticipation.pass_readers`) ; vidé dès que quelqu'un contrôle le ballon.
    readers: dict[str, Vec2] = field(default_factory=dict)
    last_pass_team: str | None = None  # équipe de la dernière passe, pour repérer une interception
    receiver: str | None = None  # coéquipier visé par la passe en cours, qui vient au-devant du ballon (v2-socle/01)
    receiving: bool = False  # porteur encore dans son temps de réception, avant sa première décision (v2-socle/06)
    # Duels (v2-socle/03) : défenseurs ayant déjà tenté leur tacle dans la confrontation en cours avec
    # `engaged_holder`, et instant jusqu'auquel un défenseur au tacle raté ne peut plus tacler.
    engaged: set[str] = field(default_factory=set)
    engaged_holder: str | None = None
    tackle_ban_until_s: dict[str, float] = field(default_factory=dict)
    # Contrôle raté (ticket v2-collectif/25) : instant jusqu'auquel le joueur qui l'a raté ne peut pas retenter.
    control_ban_until_s: dict[str, float] = field(default_factory=dict)
    # Contact perdu (ticket v2-realisme/12c) : instant jusqu'auquel un joueur sans ballon déséquilibré ne peut ni
    # contrôler ni tacler. Champ propre : `control_ban_until_s` est lu par la défense comme un contrôle raté (pressing).
    unsettled_until_s: dict[str, float] = field(default_factory=dict)
    # Duel d'épaule (ticket v2-realisme/11c) : instant jusqu'auquel une paire (noms triés) ne peut pas en rejouer un.
    shoulder_until_s: dict[tuple[str, str], float] = field(default_factory=dict)
    # Décalage restant du perdant d'un duel d'épaule : vecteur par pas et nombre de pas restants (réserve A2 du 11c).
    shoulder_push: dict[str, tuple[Vec2, int]] = field(default_factory=dict)
    released_by: str | None = None  # passeur de la passe en cours : il ne la touche pas en la lâchant (ticket 25)
    # Hors-jeu (ticket v2-collectif/23) : joueurs signalés au départ de la passe en cours. Vidé dès que quelqu'un
    # contrôle le ballon, qu'il meurt ou qu'un coup franc est donné.
    offside_watch: set[str] = field(default_factory=set)
    # Défenseurs qui lèvent la main et attendent le sifflet (Anticipation, directive « play the whistle ») :
    # nom -> instant jusqu'auquel ils relâchent leur effort. Survit à la fin de la passe : il expire tout seul, et
    # le joueur qui récupère le ballon en sort (il joue, lui).
    hesitation: dict[str, float] = field(default_factory=dict)
    # Attaquant fautif écarté de l'action après le coup franc : nom -> instant jusqu'auquel il recule.
    offside_out_until: dict[str, float] = field(default_factory=dict)
    # Plan de passe (ticket v2-collectif/14) : (receveur, suite prévue par le passeur, instant de la passe). Lu par le
    # receveur à sa première décision, puis effacé à toute décision d'un porteur.
    plan: tuple[str, str, float] | None = None
    # Jeu à une touche (ticket v2-collectif/31a) : (receveur qui pense à jouer de première, instant limite, contrôle
    # orienté tiré à la réception (31b), vitesse du ballon reçu, type de réception au contact (v2-realisme/07d)). Posé à
    # la réception d'une passe au sol qui lui est destinée, lu à sa décision du tick suivant, puis effacé.
    one_touch: tuple[str, float, bool, Vec2, str] | None = None
    # Appelants choisis (ticket v2-realisme/02g) : nom -> (instant du choix, dernier instant où il l'était encore). Sert
    # au délai avant l'appel (Off the Ball) et à la stabilité du choix : un appelant garde sa place tant qu'il reste
    # éligible, sans nouveau délai (`cerveau.CALLER_MEMORY_S`).
    callers: dict[str, tuple[float, float]] = field(default_factory=dict)
    # Tir qui finira au fond (tirage déjà fait au départ) : équipe du tireur tant que le ballon est en route vers le but.
    # Le but ne compte qu'à l'arrivée du ballon sur la ligne, jamais au départ du tir.
    shot_for: str | None = None
    # Tir « à côté » en route vers la ligne de but, hors du cadre (ticket v2-realisme/03k) : vrai tant que le ballon suit la
    # trajectoire du tir ; effacé dès qu'il change d'état (touché, sorti, ballon mort, nouvelle action).
    shot_wide: bool = False
    # Geste en attente de la rotation du porteur (ticket v2-realisme/07e) : (porteur, action décidée, instant où elle
    # part, chance de réussite de la passe à la décision). Oublié dès qu'un autre joueur a le ballon ou que le ballon
    # est mort.
    pending: tuple[str, object, float, float] | None = None
    # Tir en vol dont l'issue se lit sur son trajet (tickets v2-realisme/05a et 05b, allumé au 05h).
    shot_flight: ShotFlight | None = None
    # Ballon mort (ticket v2-collectif/29) : dernier joueur à l'avoir touché (il décide de la remise en jeu), remise en
    # attente tant que le ballon est mort, mode du ballon (« aérien » au-dessus du seuil de hauteur, ticket
    # v2-hauteur-ballon/02a1).
    last_toucher: str | None = None
    restart: Restart | None = None
    mode: str = "sol"
    # Conduite en cours (ticket v2-collectif/33) : (porteur, point visé), tenue jusqu'à sa décision suivante.
    dribble: tuple[str, Vec2] | None = None
    felt: tuple[str, dict[int, float]] | None = None  # erreur du porteur par direction de conduite (ticket 33)
    # Hauteur du bas du ballon (m) et vitesse verticale (m/s), ticket v2-hauteur-ballon/02a1 (`v2engine/hauteur.py`).
    z: float = 0.0
    vz: float = 0.0
    # Le ballon a touché le sol depuis son lancement (ticket v2-hauteur-ballon/02c) : remis à faux à chaque lancement ou
    # ballon posé (`_launch_aerial`, `_ground`), vrai au premier contact au sol. Un ballon qui redescend sans avoir encore
    # touché le sol est reçu « en l'air » (centre) ; en montée ou après un rebond, comme une passe ordinaire.
    landed: bool = False
    # Centre de coup de pied arrêté dans la surface (corner, coup franc lobé vers la surface), ticket v2-realisme/15a1 :
    # le receveur visé attaque le ballon de la tête, sans le laisser descendre à sa poitrine. Posé au lancement, remis à
    # faux au ballon posé (`_ground`).
    set_piece_cross: bool = False
    # Sélection sur ballon aérien (ticket v2-realisme/15a2), posée au lancement et tenue jusqu'au premier contact (sol ou
    # joueur) : coéquipiers du receveur retenus et leur point d'attaque (les défenseurs retenus sont dans `readers`),
    # et ballon disputé (un adversaire retenu y arrive au plus tard avec le receveur : il l'attaque de la tête).
    aerial_support: dict[str, Vec2] = field(default_factory=dict)
    aerial_contested: bool = False
    # Sélections tracées (`trace.AerialSelectionEvent`), mesure seule ; None hors trace.
    aerial_log: list | None = None
    # Duel aérien (ticket v2-realisme/15b) : joueurs qui ont perdu un duel sur ce ballon et le laissent passer, jusqu'au
    # premier contact (sol ou joueur) ; duels tracés (`trace.AerialDuelEvent`), mesure seule, None hors trace.
    aerial_beaten: set[str] = field(default_factory=set)
    aerial_duel_log: list | None = None
    # Seconds ballons (ticket v2-realisme/15e) : joueur de chaque équipe envoyé vers la zone de retombée probable, et ce
    # point ; tenu comme la sélection, jusqu'au premier contact. Chance du dernier duel aérien tranché sur ce ballon (premier
    # arrivé), pour la déviation du duel ; None sans duel.
    second_ball: dict[str, Vec2] = field(default_factory=dict)
    aerial_duel_probability: float | None = None
    header_log: list | None = None  # têtes jouées (`trace.HeaderEvent`, ticket v2-realisme/15c), mesure seule

    @property
    def first_drop(self) -> bool:
        """Ballon qui redescend et n'a pas encore touché le sol depuis son lancement (première retombée, ticket 02c ;
        en montée, il est reçu comme une passe ordinaire, décision du propriétaire du 27/11/2026)."""
        return self.vz < 0.0 and not self.landed
    # Faute (ticket v2-collectif/30) : avantage en cours (faute, instant où il est acquis) ; coup franc dont le preneur
    # a le ballon et n'a pas encore joué (il frappe ou passe, jamais ne conduit).
    advantage: tuple[FoulEvent, float] | None = None
    set_piece: Restart | None = None
    # Origine d'un tir (ticket v2-collectif/28b) : départ de la passe en cours, ballon qui vient d'un tir contré ou
    # repoussé, et (joueur, façon dont il a eu le ballon, endroit) à son dernier contrôle.
    pass_from: Vec2 | None = None
    rebound: bool = False
    came_from: tuple[str, str, Vec2] | None = None
    # Journal des événements du match (ticket v2-realisme/19b) : None hors match tracé (scènes de test qui n'en ont pas besoin).
    log: EventLog | None = None

    @property
    def shot_in_flight(self) -> bool:
        """Vrai pour un tir en vol que personne ne peut prendre : tir qui entre (`shot_for`) ou tir à côté (`shot_wide`)."""
        return self.shot_for is not None or self.shot_wide or self.shot_flight is not None
