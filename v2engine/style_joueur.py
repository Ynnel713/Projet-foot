"""Style de joueur calculé depuis les attributs (chantier `v2-styles-joueurs`, ticket 01 ; demande et décisions du
propriétaire du 05/12/2026, `.scratch/v2-styles-joueurs/spec.md`).

Le style dit QUI EST le joueur : ses zones d'influence préférées, ses mouvements naturels, ses choix balle au pied.
Ce n'est ni une consigne d'équipe ni un rôle tactique (« Un attaquant Pivot doit être un Pivot, qu'il soit dans une
équipe qui presse ou qui défend bas », propriétaire, 05/12/2026) : la tactique de l'équipe le module, plus tard.

Calcul : chaque note est ramenée à son écart à la moyenne de la famille de postes (en écarts-types, table figée
`style_reference.REFERENCE`), puis l'écart moyen du joueur est retiré (profil relatif : ses points forts, pas son
niveau ; la taille n'est pas recentrée). Score d'un style = moyenne pondérée de ces écarts (poids négatifs : ce qui
écarte le style ; une faiblesse compte à moitié), plus un bonus par geste préféré ou pied qui le confirme. Le joueur
reçoit TOUJOURS le style de meilleur score parmi ceux de son poste ; son intensité suit la netteté de ses points forts
(« si pas de point fort l'effet du style sera juste amoindri. Inversement si les points forts sont très marqués cela
devra aussi se ressentir », propriétaire, 05/12/2026). Aucun hasard : même fiche, même style.

Ticket 01 : le style est calculé et tracé (`MatchTrace.player_styles`). Ticket 02 : il donne le rôle joué
(`roles.STYLE_ROLE`, `roles.team_roles_from_styles`) et son intensité règle l'ampleur des décalages de place du rôle
(`bloc.style_expression`). Note manquante ou taille inconnue : écart nul ; pied
inconnu : profil seul. Constantes (poids, bonus, intensité) proposées par Claude le 05/12/2026 et retenues par
délégation du propriétaire (« Considéré que je valide toujours tes recommandations », 03/12/2026) ; chiffres réels
non trouvés, choix tactiques."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from v2engine.condition import intrinsic_rating
from v2engine.style_reference import REFERENCE

TAILLE = "Taille"  # pseudo-attribut : taille en cm (`Player.taille_fm`)

# poste -> famille de postes (une table de référence et une liste de styles par famille)
FAMILLE: dict[str, str] = {
    "GK": "gardiens", "LB": "latéraux", "RB": "latéraux", "DC": "défenseurs centraux", "MDC": "milieux défensifs",
    "MC": "milieux centraux", "MOC": "milieux offensifs", "AG": "ailiers", "AD": "ailiers",
    "BU": "attaquants", "ATT": "attaquants", "SA": "attaquants",
}

# un geste préféré qui confirme le style (une fois, quel que soit le nombre de gestes reconnus) ; 0,2 et non 0,4 : seuls
# 25 % des joueurs ont un geste renseigné, l'intensité ne doit pas suivre la couverture des données (réserve A3, 05/12/2026)
BONUS_GESTE = 0.2
BONUS_PIED = 0.4  # style inversé : pied fort opposé à son côté
CENTRAGE = True  # profil relatif : l'écart moyen du joueur sur les attributs de sa famille est retiré
PART_FAIBLESSE = 0.5  # points forts d'abord (remarque du propriétaire du 05/12/2026) : une faiblesse compte à moitié
# Intensité du style, linéaire par morceaux entre trois repères de score de la famille (10e centile, médiane, 90e
# centile ; calcul du 05/12/2026 sur les 7 473 joueurs, `scripts.banc_styles`, `score_reperes`) : INTENSITE_MIN au 10e
# centile et en dessous, 1 à la médiane, INTENSITE_MAX au 90e centile et au-dessus. Ainsi, dans chaque famille, un
# joueur sur dix exprime son style au minimum et un sur dix au maximum (réserve A1 de l'expert, acceptée par le
# propriétaire le 05/12/2026, corrigée au ticket 02). Repères par famille : le meilleur de cinq styles (MC) est en
# moyenne plus haut que le meilleur de trois. À recalculer si les poids ou la table de référence changent.
SCORE_REPERES: dict[str, tuple[float, float, float]] = {
    "latéraux": (0.098, 0.313, 0.623), "défenseurs centraux": (0.141, 0.369, 0.702),
    "milieux défensifs": (0.013, 0.295, 0.660), "milieux centraux": (0.192, 0.438, 0.788),
    "milieux offensifs": (0.084, 0.349, 0.688), "ailiers": (0.076, 0.362, 0.756), "attaquants": (0.147, 0.422, 0.846),
}
INTENSITE_MIN = 0.25  # même sans point fort, le style s'exprime un peu
INTENSITE_MAX = 2.0


@dataclass(frozen=True)
class Style:
    nom: str
    poids: Mapping[str, float]  # attribut -> poids (négatif : le style préfère une note basse)
    gestes: tuple[str, ...] = ()  # gestes préférés qui le confirment (sous-chaîne, sans casse)
    taille_min_cm: float | None = None  # taille connue en dessous : style exclu (« Difficile d'être un pivot quand on
    # mesure 1m68 », propriétaire, 05/12/2026)
    # style inversé : le joueur joue du côté de son mauvais pied. Pied connu du côté de son pied fort : style fermé
    # (« S'il joue du côté de son pied fort il n'aura plus le style latéral inversé ») ; pied inconnu : profil seul
    # (décision du 05/12/2026) ; pied connu du bon côté : bonus `BONUS_PIED`.
    inverse: bool = False


GARDIEN = Style("gardien", {})  # style unique des gardiens (décision du 05/12/2026)

LATERAUX = (
    Style("latéral défensif", {"Marking": 2, "Tackling": 2, "Positioning": 2, "Strength": 1, "Off the Ball": -1,
                               "Crossing": -1}, ("Stays Back At All Times", "Does Not Dive Into Tackles")),
    Style("piston", {"Pace": 1, "Acceleration": 1, "Stamina": 1, "Work Rate": 1, "Crossing": 2, "Off the Ball": 2,
                     "Dribbling": 1, "Marking": -1}, ("Gets Forward Whenever Possible", "Runs With Ball Down")),
    Style("latéral inversé", {"Passing": 2, "Vision": 2, "Technique": 1, "Decisions": 1, "First Touch": 1,
                              "Crossing": -1, "Pace": -1}, ("Cuts Inside From",), inverse=True),
)

DEFENSEURS = (
    Style("stoppeur", {"Strength": 2, "Aggression": 2, "Tackling": 1, "Jumping Reach": 1, "Bravery": 1,
                       "Positioning": -1}, ("Dives Into Tackles",)),
    Style("libéro relanceur", {"Passing": 2, "Vision": 2, "Composure": 1, "First Touch": 1, "Technique": 1,
                               "Strength": -1}, ("Bring Ball Out of Defence", "Tries Long Range Passes")),
    Style("défenseur de zone", {"Positioning": 2, "Anticipation": 2, "Concentration": 1, "Decisions": 1,
                                "Aggression": -1}, ("Does Not Dive Into Tackles",)),
)

# milieux : cinq styles, chaque poste n'en garde que certains (décision du 05/12/2026)
SENTINELLE = Style("sentinelle", {"Positioning": 2, "Anticipation": 1, "Tackling": 1, "Concentration": 1,
                                  "Teamwork": 1, "Off the Ball": -1, "Dribbling": -1}, ("Plays Short Simple Passes",))
REGISTA = Style("regista", {"Passing": 2, "Vision": 2, "Composure": 1, "Decisions": 1, "Technique": 1,
                            "Off the Ball": -1}, ("Dictates Tempo", "Tries Long Range Passes",
                                                  "Likes To Switch Ball To Wide Areas"))
BOX_TO_BOX = Style("box to box", {"Stamina": 2, "Work Rate": 2, "Off the Ball": 1, "Tackling": 1, "Pace": 1,
                                  "Strength": 1, "Flair": -1}, ("Gets Into Opposition Area", "Gets Forward Whenever Possible"))
MEZZALA = Style("mezzala", {"Dribbling": 2, "Off the Ball": 2, "Technique": 1, "Agility": 1, "Finishing": 1,
                            "Positioning": -1}, ("Arrives Late In Opposition Area", "Runs With Ball Through The Centre"))
MENEUR = Style("meneur de jeu", {"Vision": 2, "Technique": 2, "Flair": 2, "Passing": 1, "First Touch": 1,
                                 "Work Rate": -1, "Tackling": -1}, ("Tries Killer Balls Often", "Tries Tricks"))

AILIERS = (
    Style("ailier classique", {"Crossing": 2, "Pace": 1, "Acceleration": 1, "Dribbling": 1, "Finishing": -1,
                               "Long Shots": -1}, ("Runs With Ball Down", "Hugs Line")),
    Style("ailier inversé", {"Finishing": 2, "Long Shots": 1, "Dribbling": 1, "Technique": 1, "Crossing": -2},
          ("Cuts Inside From",), inverse=True),
    Style("meneur excentré", {"Vision": 2, "Passing": 2, "Technique": 1, "Decisions": 1, "Pace": -1},
          ("Tries Killer Balls Often", "Likes To Switch Ball To Wide Areas")),
)

ATTAQUANTS = (
    Style("pivot", {TAILLE: 2, "Strength": 2, "Heading": 1, "Jumping Reach": 1, "Balance": 1, "Pace": -1,
                    "Acceleration": -1}, ("Plays With Back To Goal", "Likes Ball Played Into Feet"),
          taille_min_cm=180.0),
    Style("faux neuf", {"Vision": 2, "Passing": 2, "Technique": 1, "First Touch": 1, "Dribbling": 1,
                        "Off the Ball": -1, "Finishing": -1}, ("Comes Deep To Get Ball",)),
    Style("attaquant de profondeur", {"Pace": 2, "Acceleration": 2, "Off the Ball": 2, "Strength": -1,
                                      "Heading": -1}, ("Likes To Try To Break Offside Trap", "Moves Into Channels")),
    Style("renard des surfaces", {"Finishing": 2, "Anticipation": 2, "Composure": 1, "Off the Ball": 1,
                                  "Work Rate": -1, "Passing": -1}, ("Places Shots", "Tries First Time Shots")),
)

# famille -> styles possibles (19 styles : catalogue du propriétaire du 05/12/2026)
CATALOGUE: dict[str, tuple[Style, ...]] = {
    "gardiens": (GARDIEN,),
    "latéraux": LATERAUX,
    "défenseurs centraux": DEFENSEURS,
    "milieux défensifs": (SENTINELLE, REGISTA, BOX_TO_BOX),
    "milieux centraux": (BOX_TO_BOX, MEZZALA, REGISTA, SENTINELLE, MENEUR),
    "milieux offensifs": (MENEUR, MEZZALA, BOX_TO_BOX),
    "ailiers": AILIERS,
    "attaquants": ATTAQUANTS,
}


def attributs_de_famille(famille: str) -> tuple[str, ...]:
    """Attributs lus par au moins un style de la famille (triés) : ceux de la table de référence."""
    return tuple(sorted({a for s in CATALOGUE[famille] for a in s.poids}))


@dataclass(frozen=True)
class StyleResult:
    style: str  # style retenu : toujours le meilleur score parmi les styles possibles du poste ("" : poste inconnu)
    score: float  # son score (écarts-types)
    intensite: float  # force d'expression du style, entre `INTENSITE_MIN` et `INTENSITE_MAX` (1 : médiane de la famille)
    second: str  # deuxième style possible, ou "" s'il n'y en a pas
    second_score: float
    raisons: tuple[str, ...]  # au plus trois attributs qui portent le plus le style retenu (vide : aucun point fort)


def _ecarts(famille: str, notes: Mapping[str, float]) -> dict[str, float]:
    """Écart de chaque note à la moyenne de la famille, en écarts-types, moins l'écart moyen du joueur sur les notes
    connues (profil relatif : ses points forts, pas son niveau ; la taille n'est pas recentrée). Note absente : écart
    nul."""
    ref = REFERENCE.get(famille, {})
    brut = {a: (notes[a] - ref[a][0]) / ref[a][1] for a in attributs_de_famille(famille)
            if a in notes and a in ref and ref[a][1] > 0.0}
    niveau = [e for a, e in brut.items() if a != TAILLE]  # la taille n'est pas un niveau : jamais recentrée
    if not niveau or not CENTRAGE:
        return brut
    centre = sum(niveau) / len(niveau)
    return {a: e if a == TAILLE else e - centre for a, e in brut.items()}


def _pese(attribut: str, ecart: float) -> float:
    """Points forts d'abord : une faiblesse (écart négatif) ne compte que pour `PART_FAIBLESSE`, qu'elle éloigne du
    style (attribut qui le porte) ou qu'elle en rapproche (attribut qui l'écarte : être lent ne fait pas un regista,
    réserve A4 de l'expert, 05/12/2026). La taille compte toujours en entier : un petit gabarit ne se compense pas
    (remarque du propriétaire, 05/12/2026)."""
    return ecart * PART_FAIBLESSE if ecart < 0 and attribut != TAILLE else ecart


def _cote_pied(poste: str, pied: str | None) -> bool | None:
    """Le joueur joue-t-il du côté de son mauvais pied (gauche : AG, LB ; droite : AD, RB) ? None : pied inconnu ou
    poste axial."""
    if pied not in ("D", "G") or poste not in ("AD", "RB", "AG", "LB"):
        return None
    return (poste in ("AD", "RB")) == (pied == "G")


def _admis(style: Style, notes: Mapping[str, float], poste: str, pied: str | None) -> bool:
    """Style possible pour ce gabarit et ce pied : taille inconnue ou au moins `taille_min_cm` ; style inversé fermé
    si le pied connu est du côté du poste."""
    if style.inverse and _cote_pied(poste, pied) is False:
        return False
    return style.taille_min_cm is None or TAILLE not in notes or notes[TAILLE] >= style.taille_min_cm


def _score(style: Style, ecarts: Mapping[str, float], poste: str, pied: str | None, gestes: str) -> float:
    total = sum(abs(w) for w in style.poids.values())
    s = sum(w * _pese(a, ecarts.get(a, 0.0)) for a, w in style.poids.items()) / total if total else 0.0
    if any(g.lower() in gestes for g in style.gestes):
        s += BONUS_GESTE
    if style.inverse and _cote_pied(poste, pied):
        s += BONUS_PIED
    return s


def intensite_of(famille: str, score: float) -> float:
    """Intensité d'expression d'un style de score `score` dans `famille`, entre `INTENSITE_MIN` (10e centile de la
    famille) et `INTENSITE_MAX` (90e centile), 1 à la médiane (`SCORE_REPERES`)."""
    bas, median, haut = SCORE_REPERES[famille]
    if score <= median:
        return max(INTENSITE_MIN, INTENSITE_MIN + (1.0 - INTENSITE_MIN) * (score - bas) / (median - bas))
    return min(INTENSITE_MAX, 1.0 + (INTENSITE_MAX - 1.0) * (score - median) / (haut - median))


def style_of(poste: str, notes: Mapping[str, float], pied: str | None = None, gestes: str | None = None) -> StyleResult:
    """Style d'un joueur aligné à `poste`. `notes` : attribut -> note (et `TAILLE` -> taille en cm), notes connues
    seulement ; `pied` : « D » ou « G » ; `gestes` : colonne « Preferred moves ». Poste inconnu : style vide."""
    famille = FAMILLE.get(poste)
    if famille is None:
        return StyleResult("", 0.0, 0.0, "", 0.0, ())
    styles = CATALOGUE[famille]
    if len(styles) == 1 and not styles[0].poids:  # style unique sans calcul (gardien) : intensité neutre
        return StyleResult(styles[0].nom, 0.0, 1.0, "", 0.0, ())
    ecarts = _ecarts(famille, notes)
    texte = (gestes or "").lower()
    scores = sorted(((_score(s, ecarts, poste, pied, texte), i, s) for i, s in enumerate(styles)
                     if _admis(s, notes, poste, pied)), key=lambda t: (-t[0], t[1]))
    best_score, _, best = scores[0]
    second_score, _, second = scores[1] if len(scores) > 1 else (0.0, 0, None)
    contributions = sorted(((w * ecarts.get(a, 0.0), a) for a, w in best.poids.items() if w > 0),
                           key=lambda t: (-t[0], t[1]))
    raisons = tuple(a for c, a in contributions[:3] if c > 0.0)
    return StyleResult(best.nom, best_score, intensite_of(famille, best_score), second.nom if second else "", second_score,
                       raisons)


def player_notes(player, famille: str) -> dict[str, float]:
    """Notes du joueur utiles à la famille, lues par la façade (R6, note intrinsèque : le style ne change pas pendant
    le match). Seules les notes présentes sur la fiche comptent (absente : écart nul, pas la valeur de repli 60)."""
    fiche = getattr(player, "attributes", None) or {}
    notes: dict[str, float] = {a: float(intrinsic_rating(player, a)) for a in attributs_de_famille(famille)
                               if a != TAILLE and a in fiche}
    taille = getattr(player, "taille_fm", None)
    if taille is not None and TAILLE in attributs_de_famille(famille):
        notes[TAILLE] = float(taille)
    return notes


def player_style(player, poste: str | None = None) -> StyleResult:
    """Style du joueur `player` (objet `Player`) aligné à `poste` (par défaut son poste principal)."""
    poste = poste or player.poste
    famille = FAMILLE.get(poste)
    if famille is None:
        return StyleResult("", 0.0, 0.0, "", 0.0, ())
    return style_of(poste, player_notes(player, famille), getattr(player, "pied", None),
                    getattr(player, "preferred_moves", None))
