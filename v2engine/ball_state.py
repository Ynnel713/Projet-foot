"""État du ballon pendant une simulation (Phase 2, docs/PLAN_V2.md) : position/vitesse comme en
Phase 1, plus la possession (quel joueur le contrôle, le cas échéant). Distinct de
`trace.BallSnapshot` (instantané figé destiné au rendu, pas d'état de simulation)."""

from __future__ import annotations

from dataclasses import dataclass, field

from typing import TYPE_CHECKING

from v2engine.geometry import Vec2

if TYPE_CHECKING:
    from v2engine.attaque_surface import BoxAttacker, BoxGuard, BoxTrigger
    from v2engine.conduite import Touch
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
    keeper_line_m: float | None = None  # distance jusqu'à la ligne, où il peut encore jouer un tir qui le lobe (`format-court/03h`)
    keeper_moves_s: float = 0.0  # instant du vol où il part vers `keeper_from`, s'il recule (`format-court/03j`)
    keeper_from: Vec2 | None = None  # position du gardien adverse à la frappe : il y reste pendant le vol (réserve A1, 05h)
    keeper_velocity: Vec2 | None = None  # sa vitesse à la frappe : son élan pendant la réaction (ticket v2-realisme/03f)
    keeper_profile: tuple[float, float, float] | None = None  # réaction (s), portée debout (m), plongeon (m/s) : 03b1, 03d
    screens: tuple[Vec2, ...] = ()  # joueurs qui lui masquent le tir à la frappe (ticket v2-realisme/05k)
    speed_mps: float = 30.0  # vitesse au départ (`shooting.shot_speed_mps`, `format-court/03h`)
    keeper_read: bool | None = None  # parti tôt (03l) : du bon côté (True), à contre-pied (False) ; None : il attend
    tried: set[str] = field(default_factory=set)  # défenseurs qui ont déjà tenté de contrer ce tir (ticket 05c)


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
    # Lecture de la menace par chaque défenseur sans ballon (ticket v2-realisme/L108b, `defense.ThreatRead`) : son
    # erreur de jugement tirée une fois par épisode sans ballon, la passe qu'il a vue partir, s'il est parti au sprint
    threat_reads: dict[str, object] = field(default_factory=dict)
    last_pass_team: str | None = None  # équipe de la dernière passe, pour repérer une interception
    receiver: str | None = None  # coéquipier visé par la passe en cours, qui vient au-devant du ballon (v2-socle/01)
    # Receveur pris dans le dos (ticket v2-realisme/L20a1, seconde version) : (receveur, instant du départ de la passe,
    # décision), lue au départ de la passe puis à chacun de ses tours de tête (08c) ; effacée à chaque nouvelle passe.
    receiver_pinned: tuple[str, float, bool] | None = None
    # Rendez-vous du receveur (`format-court/03a`, `rendez_vous.waiting_point`) : (receveur, point où il laisse venir le ballon),
    # relu à chaque pas ; `None` : il va au premier contact. Effacé à chaque nouvelle passe.
    waiting: tuple[str, Vec2] | None = None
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
    # Touche lâchée après un contact perdu (ticket v2-attributs-contextes/06, lot L15) : porteur -> fin de validité ; sa
    # prochaine touche de conduite est allongée (`conduite.LOOSE_TOUCH_STRETCH`)
    loose_touch: dict[str, float] = field(default_factory=dict)
    # Défenseur battu sur un geste du duel (ticket v2-realisme/04r, lot L18b) : fin du déséquilibre initial (il garde sa
    # course dans la direction donnée, sans nouvelle cible), direction, et fin du passage du porteur (jusque-là ni
    # tacle, ni contact du ballon, ni nouveau contournement ; aussi dans `unsettled_until_s`). Un seul état pour tous
    # les gestes du duel.
    beaten: dict[str, tuple[float, Vec2, float]] = field(default_factory=dict)
    # Au sol après un tacle glissé raté (ticket v2-realisme/04j, lot L19) : instant jusqu'auquel il freine sur sa lancée,
    # sans nouvelle course (ni tacle ni contact du ballon : aussi dans `unsettled_until_s` et `tackle_ban_until_s`).
    down_until_s: dict[str, float] = field(default_factory=dict)
    # Duel d'épaule (ticket v2-realisme/11c) : instant jusqu'auquel une paire (noms triés) ne peut pas en rejouer un.
    shoulder_until_s: dict[tuple[str, str], float] = field(default_factory=dict)
    # Décalage restant du perdant d'un duel d'épaule : vecteur par pas et nombre de pas restants (réserve A2 du 11c).
    shoulder_push: dict[str, tuple[Vec2, int]] = field(default_factory=dict)
    released_by: str | None = None  # passeur de la passe en cours : il ne la touche pas en la lâchant (ticket 25)
    # Relance lâchée des mains par le gardien (ticket v2-collectif/15e2b, Loi 12) : (équipe du gardien, point de lâcher) ;
    # aucun adversaire ne la touche à moins de `match.HANDS_RELEASE_PROTECTED_M` de ce point. Vidé au premier contact.
    hands_release: tuple[str, Vec2] | None = None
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
    # Chasseur désigné de chaque équipe sur le ballon libre en cours (ticket v2-realisme/11l, lot L22) : équipe -> nom,
    # posé une fois par pas par `cerveau.designate_chasers` ; vide quand le ballon est tenu ou mort.
    chasers: dict[str, str] = field(default_factory=dict)
    # Sortie inattendue (ticket v2-attributs-restants/03b3b, Eccentricity) : gardien -> réponse du tirage sur le ballon
    # libre en cours ; un tirage par action, retiré quand le ballon n'est plus libre à sa portée.
    keeper_whims: dict[str, bool] = field(default_factory=dict)
    # Sortie engagée (ticket v2-realisme/L35b) : gardiens sortis sur le ballon libre en cours (course accordée) ; retirés
    # quand ils y renoncent ou que le ballon n'est plus libre à leur portée.
    keeper_rushes: set[str] = field(default_factory=set)
    # Passe adverse vue par le gardien (ticket v2-realisme/L101) : gardien -> (passeur, instant où il l'a vue partir) ; il la
    # juge une fois son temps de réaction écoulé (`gardien.has_read_pass`). Retirée quand la passe est finie.
    keeper_reads: dict[str, tuple[str, float]] = field(default_factory=dict)
    # Justesse du placement (ticket v2-realisme/L35c, Positioning) : gardien -> (erreur, prochain tirage).
    keeper_errors: dict[str, tuple[Vec2, float]] = field(default_factory=dict)
    # Tir qui finira au fond (tirage déjà fait au départ) : équipe du tireur tant que le ballon est en route vers le but.
    # Le but ne compte qu'à l'arrivée du ballon sur la ligne, jamais au départ du tir.
    shot_for: str | None = None
    # Tir « à côté » en route vers la ligne de but, hors du cadre (ticket v2-realisme/03k) : vrai tant que le ballon suit la
    # trajectoire du tir ; effacé dès qu'il change d'état (touché, sorti, ballon mort, nouvelle action).
    shot_wide: bool = False
    # Geste en attente de la rotation du porteur (ticket v2-realisme/07e) : (porteur, action décidée, instant où elle
    # part). Oublié dès qu'un autre joueur a le ballon ou que le ballon est mort.
    pending: tuple[str, object, float] | None = None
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
    # Touche en cours du porteur (lot v2-realisme/L17, ticket 04e, `conduite.Touch`) : None, ballon au pied ou libre.
    touch: Touch | None = None
    felt: tuple[str, dict[int, float]] | None = None  # erreur du porteur par direction de conduite (ticket 33)
    # Hauteur du bas du ballon (m) et vitesse verticale (m/s), ticket v2-hauteur-ballon/02a1 (`v2engine/hauteur.py`).
    z: float = 0.0
    vz: float = 0.0
    # Le ballon a touché le sol depuis son lancement (ticket v2-hauteur-ballon/02c) : remis à faux à chaque lancement ou
    # ballon posé (`_launch_aerial`, `_ground`), vrai au premier contact au sol. Un ballon qui redescend sans avoir encore
    # touché le sol est reçu « en l'air » (centre) ; en montée ou après un rebond, comme une passe ordinaire.
    landed: bool = False
    # Effet du ballon (lot v2-realisme/L29, `v2engine/effet.py`), rad/s : rotation latérale (> 0 : il tourne vers la
    # gauche de sa course) et rotation avant (> 0 : lift ; < 0 : rétro), données par `spin_by`. Elles ne vivent que
    # pendant le premier vol et tant que `spin_by` est le dernier à avoir touché le ballon ; remises à zéro au ballon posé.
    side_spin: float = 0.0
    top_spin: float = 0.0
    spin_by: str | None = None
    # Centre de coup de pied arrêté dans la surface (corner, coup franc lobé vers la surface), ticket v2-realisme/15a1 :
    # le receveur visé attaque le ballon de la tête, sans le laisser descendre à sa poitrine. Posé au lancement, remis à
    # faux au ballon posé (`_ground`).
    set_piece_cross: bool = False
    # Ballon aérien (ticket v2-realisme/15a2, report fusion-sur-main/04a2) : joueurs retenus de chaque équipe, par nom
    # (`jeu_aerien.AerialAttacker`), choisis au lancement par `jeu_aerien.select_attackers` et tenus jusqu'au premier
    # contact (sol ou joueur) ; `aerial_from` le joueur qui l'a lancé ; `aerial_contested` un adversaire au moins est retenu
    # (le receveur visé garde alors sa tête, ballon disputé).
    aerial_attackers: dict = field(default_factory=dict)
    aerial_from: str | None = None
    aerial_contested: bool = False
    aerial_seq: int = 0  # numéro de la dernière sélection (trace, une fois par ballon lancé)
    aerial_kind: str | None = None  # origine du ballon aérien : relance longue, centre, coup franc lobé, remise (trace)

    @property
    def head_for_receiver(self) -> bool:
        """Le receveur visé attaque le ballon de la tête au lieu de le laisser descendre à sa poitrine : centre dans la
        surface (coup de pied arrêté, option 2 du propriétaire du 28/11/2026 ; centre du jeu, réserve A1 du
        fusion-sur-main/03) ou ballon disputé (ticket v2-realisme/15a2)."""
        return self.set_piece_cross or self.aerial_contested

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
    # Passe en cours jouée en profondeur, dans la course d'un appel dans le dos (lot v2-collectif/L40a) : posé à chaque
    # passe, lu par le receveur visé (raison de son intention, à l'écran).
    through_pass: bool = False
    # Passe d'anticipation non lue (lot v2-collectif/L40b) : (receveur, instant où il réagit enfin) ; posé à chaque passe,
    # lu par le receveur visé, qui attend le ballon dans les pieds jusque-là (raison de son intention, à l'écran).
    misread: tuple[str, float] | None = None
    rebound: bool = False
    # Ballon libre qui entre dans le but (ticket v2-realisme/L205), effacés dès qu'un autre joueur touche le ballon :
    # `deflected` tir cadré contré (tireur, rang du tir dans la trace), le but est le sien ; `direct` genre de la remise
    # d'où vient le ballon, d'où l'on ne marque pas toujours directement (Lois 8, 13, 15 à 17). `goal_by` : buteur du but
    # qui vient d'être marqué quand ce n'est pas le dernier toucheur, lu et effacé par `simulate_match`.
    deflected: tuple[str, int] | None = None
    direct: str | None = None
    goal_by: str | None = None
    came_from: tuple[str, str, Vec2] | None = None
    # Attaque de la surface (ticket v2-realisme/31b1) : désignés de chaque équipe, par nom, posés à chaque pas par
    # `attaque_surface.select_box_attackers` ; déclenchement de chaque équipe ; tirage « il respecte la ligne », un par
    # désignation (posé à sa première décision, retiré avec la désignation).
    box_attack: dict[str, BoxAttacker] = field(default_factory=dict)
    box_triggers: dict[str, BoxTrigger] = field(default_factory=dict)
    box_onside: dict[str, bool] = field(default_factory=dict)
    # Laisser descendre (ticket v2-realisme/43i) : joueurs de champ qui, seuls sous le ballon dans la tranche de la tête,
    # ne le touchent pas et le contrôlent plus bas, à la poitrine ; vidé au premier contact (joueur ou sol)
    let_drop: set[str] = field(default_factory=set)
    # Timing du saut (ticket v2-realisme/L55c) : écart (s) tiré une fois par joueur et par vol (`match._draw_timing`),
    # vidé au premier contact (joueur ou sol)
    jump_timing: dict[str, float] = field(default_factory=dict)
    box_restart_taker: str | None = None  # tireur d'une touche ou d'un corner, tant qu'il garde le ballon (31b1)
    # Garde derrière le ballon pendant l'attaque de la surface (ticket v2-realisme/31e), par nom, posée à chaque pas par
    # `attaque_surface.select_box_guard`.
    box_guard: dict[str, BoxGuard] = field(default_factory=dict)
    # dernier instant où chaque joueur était attaquant de surface désigné (reprise après un effort, ticket 31d)
    box_runs: dict[str, float] = field(default_factory=dict)
    # Journal des événements du match (ticket v2-realisme/19b) : None hors match tracé (scènes de test qui n'en ont pas besoin).
    log: EventLog | None = None

    @property
    def shot_in_flight(self) -> bool:
        """Vrai pour un tir en vol que personne ne peut prendre : tir qui entre (`shot_for`) ou tir à côté (`shot_wide`)."""
        return self.shot_for is not None or self.shot_wide or self.shot_flight is not None
