"""Registre des contextes d'attributs (ADR 0002, ticket v2-attributs-contextes/01).

Un **contexte** est une situation de jeu qui combine plusieurs attributs avec des poids sommant à 1 ; il appartient à
un temps du cerveau (perception, décision, exécution, ADR 0001). Les poids sont des constantes produit, validées par le
propriétaire, et ne s'écrivent qu'ici : un module du moteur qui veut une note composée appelle
`contextual_rating(joueur, CONTEXTE)`, qui lit chaque note par la façade `condition.effective_rating` (règle R6 : la
condition du joueur s'applique une fois, partout). Chaque contexte est documenté dans la section « Contextes » de
`docs/CARTE_ATTRIBUTS_V2.md`.

Au ticket 01, le registre reprend à l'identique les deux cumuls existants (mêmes poids, mêmes valeurs, mêmes empreintes
à graine fixée). Les cumuls d'une autre forme restent hors du registre, listés dans la carte : ballon dur à orienter
(First Touch x Technique, un produit, A17), temps d'arrivée Pace + Acceleration (capacités en secondes, R5) ; la note
mélangée du gardien (A8) est levée au ticket v2-attributs-restants/03b1.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from types import MappingProxyType

from v2engine.condition import effective_rating

PERCEPTION, DECISION, EXECUTION = "perception", "décision", "exécution"
TEMPS = (PERCEPTION, DECISION, EXECUTION)


@dataclass(frozen=True)
class Contexte:
    """Situation de jeu : nom, temps du cerveau, (attribut, poids) dans l'ordre de calcul, ticket qui l'a branchée, et
    effet calculé, identifié par la fonction qui le porte (« module.fonction ») : un effet n'a qu'un contexte (R1)."""

    nom: str
    temps: str
    poids: tuple[tuple[str, float], ...]
    ticket: str
    effet: str

    def __post_init__(self) -> None:
        if self.temps not in TEMPS:
            raise ValueError(f"contexte {self.nom!r} : temps inconnu {self.temps!r}")
        attributes = [attribute for attribute, _ in self.poids]
        if len(attributes) < 2 or len(set(attributes)) != len(attributes):
            raise ValueError(f"contexte {self.nom!r} : au moins deux attributs, chacun une fois")
        if any(weight <= 0.0 for _, weight in self.poids) or not math.isclose(sum(w for _, w in self.poids), 1.0):
            raise ValueError(f"contexte {self.nom!r} : poids positifs sommant à 1")

    @property
    def attributs(self) -> tuple[str, ...]:
        return tuple(attribute for attribute, _ in self.poids)


# Porteur tête haute (ticket v2-realisme/08c, A15) : plus il est à l'aise balle au pied, moins il regarde le ballon,
# donc plus il peut scanner (`scan.head_up_share`). Poids validés le 13/11/2026 ; source : non trouvé.
PORTEUR_TETE_HAUTE = Contexte("porteur tête haute", PERCEPTION, (("Dribbling", 0.6), ("Technique", 0.4)),
                              "v2-realisme/08c", "scan.head_up_share")
# Idée de jouer de première (ticket v2-collectif/31a, A16) : le receveur y pense d'autant plus qu'il a le contrôle et la
# technique du geste (`decision.one_touch_idea_probability`). Moyenne validée le 13/11/2026 ; source : non trouvé.
IDEE_DE_PREMIERE = Contexte("idée de jouer de première", DECISION, (("First Touch", 0.5), ("Technique", 0.5)),
                            "v2-collectif/31a", "decision.one_touch_idea_probability")

# Lecture du pressing (ticket v2-collectif/15b1) : en construction sous pressing, le porteur lit la structure du
# pressing et repère un coéquipier libre derrière la première ligne, accessible par une remise (troisième homme)
# (`decision.reads_third_man_probability`). Poids validés le 17/11/2026 ; source : non trouvé.
LECTURE_DU_PRESSING = Contexte("lecture du pressing", PERCEPTION,
                               (("Vision", 0.5), ("Anticipation", 0.3), ("Decisions", 0.2)), "v2-collectif/15b1",
                               "decision.reads_third_man_probability")

# Repli après la perte (ticket v2-attributs-contextes/03) : contexte retiré au ticket v2-realisme/L138b (DEC-035,
# propriétaire, 13/12/2026) ; l'allure du repli suit Work Rate seul (`defense.retreat_intensity`), Teamwork y agissait
# déjà par le retard de sa ligne (double comptage).

# Choix défensif (ticket v2-attributs-contextes/04a, réduit le 17/11/2026) : le défenseur au contact choisit quand
# tacler ; le discernement du ticket v2-realisme/11h (renoncer au tacle par derrière ou de côté hors urgence) et le
# tacle plongé, lancé à plus de 2 m/s (`duel.tackle_attempt_factor`). Decisions choisit, Anticipation lit l'action qui
# vient. Poids validés le 17/11/2026 ; source : non trouvé.
CHOIX_DEFENSIF = Contexte("choix défensif", DECISION, (("Decisions", 0.7), ("Anticipation", 0.3)),
                          "v2-attributs-contextes/04a", "duel.tackle_attempt_factor")

# Lire le geste du porteur (ticket v2-realisme/04r, lot L18b) : face au dribble, le défenseur voit venir le geste
# (Anticipation) et ne mord pas (Decisions) ; un seul contexte pour tous les gestes du duel, partagé avec la feinte
# (`04k`) ; Concentration s'y ajoutera quand elle sera livrée (`duel.take_on_vulnerability`). Poids proposés le
# 07/12/2026, validés par délégation du propriétaire ; source : non trouvé.
LIRE_LE_GESTE = Contexte("lire le geste du porteur", PERCEPTION, (("Anticipation", 0.6), ("Decisions", 0.4)),
                         "v2-realisme/04r", "duel.take_on_vulnerability")

# Goût du risque (ticket v2-attributs-contextes/05, lot L14) : le porteur surestime les options risquées à fort gain
# (contournement, crochet, frappe de loin, passe qui fait gagner 15 m vers le but) s'il aime tenter l'inattendu (Flair),
# un peu plus s'il a le pied pour l'oser (Technique) ; temps de la décision, distinct de l'erreur de perception
# (Decisions) et de la réussite du geste (`decision.risk_appetite`). Poids proposés le 07/12/2026, validés par délégation
# du propriétaire ; source : non trouvé.
GOUT_DU_RISQUE = Contexte("goût du risque", DECISION, (("Flair", 0.8), ("Technique", 0.2)),
                          "v2-attributs-contextes/05", "decision.risk_appetite")

# Couverture de la profondeur (ticket v2-attributs-contextes/04b, lot L15) : le défenseur désigné pour couvrir la
# profondeur (ticket v2-realisme/10c) lit la menace dans son dos et recule sous sa ligne s'il sait où se placer
# (Positioning) et voit venir la passe (Anticipation) (`bloc.depth_read_probability`). Poids proposés le 07/12/2026,
# validés par délégation du propriétaire ; source : non trouvé.
COUVERTURE_DE_LA_PROFONDEUR = Contexte("couverture de la profondeur", PERCEPTION,
                                       (("Positioning", 0.6), ("Anticipation", 0.4)), "v2-attributs-contextes/04b",
                                       "bloc.depth_read_probability")
# Placement sur une ligne de passe (ticket v2-attributs-contextes/04b, lot L15) : un défenseur sans rôle, près de la
# ligne entre le porteur et un receveur, va s'y placer avant la passe ; même partage que la couverture de la profondeur,
# lecture de la passe en vol (`anticipation.pass_readers`, Anticipation seule) distincte (`bloc.lane_read_probability`).
# Poids proposés le 07/12/2026, validés par délégation du propriétaire ; source : non trouvé.
LIGNE_DE_PASSE = Contexte("placement sur une ligne de passe", PERCEPTION,
                          (("Positioning", 0.6), ("Anticipation", 0.4)), "v2-attributs-contextes/04b",
                          "bloc.lane_read_probability")

# Garder le ballon après un contact (ticket v2-attributs-contextes/06, lot L15) : le porteur qui vient de perdre un
# contact (ticket v2-realisme/12c) reste sur ses appuis (Balance) et garde le ballon près du pied (Dribbling), sinon sa
# touche suivante lui échappe (`duel.loose_touch_probability`). Poids proposés le 07/12/2026, validés par délégation du
# propriétaire ; source : non trouvé.
GARDER_LE_BALLON = Contexte("garder le ballon après un contact", EXECUTION, (("Balance", 0.6), ("Dribbling", 0.4)),
                            "v2-attributs-contextes/06", "duel.loose_touch_probability")
# Geste en déséquilibre (ticket v2-attributs-contextes/06, lot L15) : juste après un contact perdu, contrôle et frappe
# se font sur des appuis instables : le joueur reste stable (Balance) et a le pied pour le geste difficile (Technique)
# (`duel.off_balance_penalty`). Poids proposés le 07/12/2026, validés par délégation du propriétaire ; source : non
# trouvé.
GESTE_EN_DESEQUILIBRE = Contexte("geste en déséquilibre", EXECUTION, (("Balance", 0.6), ("Technique", 0.4)),
                                 "v2-attributs-contextes/06", "duel.off_balance_penalty")

# Timing de la passe en profondeur (lot v2-collectif/L40a) : le passeur lit le départ de l'appel dans le dos (Vision),
# sait quand frapper (Passing) et choisit l'instant (Decisions) ; il juge la course et la ligne du hors-jeu avec un
# retard de lecture (`decision.through_read_lag_s`). Poids proposés par Claude, validés par le propriétaire le
# 08/12/2026 (« les excellents passeurs font la différence sur le timing ») ; source : non trouvé.
TIMING_DE_LA_PROFONDEUR = Contexte("timing de la passe en profondeur", PERCEPTION,
                                   (("Vision", 0.4), ("Passing", 0.3), ("Decisions", 0.3)), "v2-collectif/L40a",
                                   "decision.through_read_lag_s")

# Lire l'intention du passeur (lot v2-collectif/L40b) : le receveur sent la passe d'anticipation partir (Anticipation),
# sait qu'elle est pour lui parce qu'il cherche l'espace (Off the Ball) et connaît le jeu de son équipe (Teamwork). Note
# du receveur dans la note d'entente du duo (`entente.understanding_note`). Poids proposés par Claude, validés par le
# propriétaire le 08/12/2026 ; source : non trouvé.
LIRE_L_INTENTION = Contexte("lire l'intention du passeur", PERCEPTION,
                            (("Anticipation", 0.4), ("Off the Ball", 0.4), ("Teamwork", 0.2)), "v2-collectif/L40b",
                            "entente.intention_note")

# Remise de la tête (ticket v2-realisme/L55a, DEC-229) : précision d'une passe jouée de la tête vers un coéquipier : la
# qualité du geste de la tête (Heading) et le sens de la passe (Passing) (`possession.header_pass_note`) ; le dosage dans
# la course reste à Passing seul (`possession.dosage_quality`, autre effet). Poids proposés au lot
# v2-attributs-contextes/L14 (0,6 / 0,4), fixés par le propriétaire le 22/12/2026 (« 2. b) je vois plus passing comme la
# passe au pied mais 30% me semblent correct ») ; source : non trouvé.
REMISE_DE_LA_TETE = Contexte("remise de la tête", EXECUTION, (("Heading", 0.7), ("Passing", 0.3)), "v2-realisme/L55a",
                             "possession.header_pass_note")

# Choix du côté visé au tir (ticket v2-realisme/L100c, DEC-310) : au pied dans la surface, le tireur se trompe d'autant
# moins de côté qu'il décide bien (Decisions) et qu'il est bon finisseur (Finishing) (`shooting.aim_note`). Poids proposés
# par Fred, validés par le propriétaire le 27/12/2026 (« Oui, la finition compte pour 30 % ») ; source : non trouvé.
CHOIX_DU_COTE = Contexte("choix du côté du tir", DECISION, (("Decisions", 0.7), ("Finishing", 0.3)), "v2-realisme/L100c",
                         "shooting.aim_note")

# Lecture seule : un contexte ne s'ajoute qu'ici, par une déclaration revue (réserve A1 de l'expert, ticket 01).
CONTEXTES = MappingProxyType({c.nom: c for c in (PORTEUR_TETE_HAUTE, IDEE_DE_PREMIERE, LECTURE_DU_PRESSING,
                                                  CHOIX_DEFENSIF, LIRE_LE_GESTE,
                                                  GOUT_DU_RISQUE, COUVERTURE_DE_LA_PROFONDEUR, LIGNE_DE_PASSE,
                                                  GARDER_LE_BALLON, GESTE_EN_DESEQUILIBRE, TIMING_DE_LA_PROFONDEUR,
                                                  LIRE_L_INTENTION, REMISE_DE_LA_TETE, CHOIX_DU_COTE)})


def contextual_rating(player, contexte: Contexte | str) -> float:
    """Note composée de `player` dans `contexte` (objet du registre ou son nom) : somme pondérée des notes exprimées,
    lues par la façade. Bornée par construction entre la plus basse et la plus haute des notes lues."""
    if isinstance(contexte, str):
        contexte = CONTEXTES[contexte]
    note = 0.0
    for attribute, weight in contexte.poids:
        note += weight * effective_rating(player, attribute)
    return note
