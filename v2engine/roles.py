"""Rôle de chaque joueur (ticket v2-realisme/02c) : un rôle par défaut pour chaque poste, remplacé par un rôle
dédié quand la colonne « Catégorie » de la base le prévoit (mezzala, box to box, pivot...). Table de données
uniquement : le rôle est porté par `PlayerState`, écrit dans la trace, et n'a AUCUN effet sur le jeu ici (les effets
arrivent en 02d, 02e, 09). Le choix du rôle par le coach est le ticket 13i ; le rôle par défaut selon la formation,
le 13h (`team_roles`).

Intention footballistique de chaque rôle (`ROLES`). Un même rôle peut venir de plusieurs postes (une mezzala est
MDC, MC ou MOC dans la base) : le poste donne la hauteur de départ, le rôle donne le comportement.

Règles : la catégorie est lue sans tenir compte de la casse, des accents ni des espaces de fin (la base contient
« Mezzala » et « mezzala », « pivot » et « pivot  »). Une catégorie absente, ou non prévue pour ce poste (un DC dit
« lateral defensif », un BU dit « ailier inverse »), donne le rôle par défaut du poste. Les noms de rôles et la
table sont des choix produit proposés par Claude et validés par délégation du propriétaire (06/11/2026)."""

from __future__ import annotations

import unicodedata

# rôle -> intention footballistique (documentation, vérifiée par un test : chaque rôle utilisé y figure)
ROLES: dict[str, str] = {
    "gardien": "protège le but, relance derrière la défense",
    "défenseur central": "garde l'axe de la défense, couvre et intercepte",
    "latéral": "tient son couloir, monte en soutien quand le jeu le permet",
    "latéral défensif": "reste derrière le ballon, ne monte que si la défense est couverte",
    "piston": "occupe tout le couloir, monte très haut, centre",
    "sentinelle": "se tient devant la défense, récupère et distribue simplement",
    "récupérateur": "presse et récupère les ballons, joue court après la récupération",
    "regista": "organise depuis une position reculée, passes longues et changements d'aile",
    "milieu relayeur": "relie défense et attaque, va-et-vient équilibré dans l'axe",
    "box to box": "couvre tout le terrain, porte le ballon et arrive dans la surface",
    "mezzala": "décroche dans le demi-espace, se projette vers le but depuis le côté de l'axe",
    "meneur": "crée le jeu entre les lignes, dernière passe",
    "milieu offensif": "joue entre les lignes dans l'axe, soutient l'avant-centre",
    "ailier de couloir": "reste large, déborde et centre",
    "ailier intérieur": "part du côté et rentre vers l'axe, frappe ou combine",
    "meneur excentré": "crée le jeu depuis le côté, repique dans l'axe pour la dernière passe",
    "second attaquant": "décroche derrière l'avant-centre, combine et se projette",
    "avant-centre": "attaque la profondeur et finit les actions",
    "buteur axial": "reste dans la surface et sur la ligne du hors-jeu, cherche la finition",
    "pivot": "se fait remiser le ballon dos au but, fait jouer les autres",
}

# poste -> rôle par défaut (le rôle standard de ceux qui n'ont pas de catégorie)
DEFAULT_ROLE: dict[str, str] = {
    "GK": "gardien",
    "DC": "défenseur central",
    "LB": "latéral",
    "RB": "latéral",
    "MDC": "sentinelle",
    "MC": "milieu relayeur",
    "MOC": "milieu offensif",
    "AG": "ailier de couloir",
    "AD": "ailier de couloir",
    "SA": "second attaquant",
    "BU": "avant-centre",
    "ATT": "avant-centre",
}

# (poste, catégorie normalisée) -> rôle dédié. Hors de cette table : rôle par défaut du poste.
_CATEGORY_ROLE: dict[tuple[str, str], str] = {
    ("LB", "piston"): "piston", ("RB", "piston"): "piston",
    ("LB", "lateral defensif"): "latéral défensif", ("RB", "lateral defensif"): "latéral défensif",
    ("MDC", "milieu recuperateur"): "récupérateur", ("MC", "milieu recuperateur"): "récupérateur",
    ("MDC", "regista"): "regista", ("MC", "regista"): "regista",
    ("MDC", "mezzala"): "mezzala", ("MC", "mezzala"): "mezzala", ("MOC", "mezzala"): "mezzala",
    ("MDC", "box to box"): "box to box", ("MC", "box to box"): "box to box", ("MOC", "box to box"): "box to box",
    ("MC", "meneur"): "meneur", ("MOC", "meneur"): "meneur",
    ("MOC", "second attaquant"): "second attaquant",
    ("AG", "ailier inverse"): "ailier intérieur", ("AD", "ailier inverse"): "ailier intérieur",
    ("SA", "ailier inverse"): "ailier intérieur",
    ("AG", "meneur"): "meneur excentré", ("AD", "meneur"): "meneur excentré",
    ("AG", "piston"): "piston", ("AD", "piston"): "piston",
    ("AG", "second attaquant"): "second attaquant", ("AD", "second attaquant"): "second attaquant",
    ("SA", "second attaquant"): "second attaquant",
    ("BU", "buteur axial"): "buteur axial", ("ATT", "buteur axial"): "buteur axial",
    ("BU", "pivot"): "pivot", ("ATT", "pivot"): "pivot",
    ("BU", "second attaquant"): "second attaquant", ("ATT", "second attaquant"): "second attaquant",
}


def _normalize(categorie: str | None) -> str:
    """Catégorie sans casse, sans accents, sans espaces de fin ni doublons d'espaces ; « _ » vaut une espace."""
    if not categorie:
        return ""
    plain = unicodedata.normalize("NFKD", categorie).encode("ascii", "ignore").decode("ascii")
    return " ".join(plain.lower().replace("_", " ").split())


def role_of(poste: str, categorie: str | None = None) -> str:
    """Rôle du joueur : celui de sa catégorie si la table le prévoit pour ce poste, sinon le rôle par défaut du poste.
    Poste inconnu : chaîne vide (aucun rôle), jamais d'exception."""
    return _CATEGORY_ROLE.get((poste, _normalize(categorie))) or DEFAULT_ROLE.get(poste, "")


# Rôles selon la formation (ticket v2-realisme/13h, lot L07 ; constantes proposées par Claude le 05/12/2026, validées par
# délégation du propriétaire, « Considéré que je valide toujours tes recommandations », 03/12/2026 ; chiffres réels non
# trouvés, choix tactiques). La catégorie de la base prime toujours : la formation ne change que le rôle par défaut.
# Défense à trois (ou à cinq) : les latéraux sont les pistons du système. Défense à quatre : rôles par défaut du poste.
# L'ailier rentré dans le demi-espace (« ailier intérieur » par défaut en défense à trois) est sorti du lot après la
# revue de l'expert (réserve A1, + 0,95 but par match pour les équipes touchées, xG neutre inchangé) : ticket
# `v2-realisme/L07b`.
BACK_THREE_DEFAULT_ROLE: dict[str, str] = {"LB": "piston", "RB": "piston"}
BACK_THREE_SIZES = frozenset({3, 5})
BACK_THREE_CENTRE_BACKS = 3
FULLBACK_POSTES = ("LB", "RB")
# Cohérence, au moins un rôle de couverture par côté : en défense à trois, les centraux excentrés couvrent les côtés
# (sans trois centraux dans la composition, pas de pistons) ; en défense à quatre, au plus un latéral piston (l'autre
# latéral couvre, la ligne passe à trois avec ballon).
MAX_FULLBACK_PISTONS_BACK_FOUR = 1
LANE_HOLDER_ROLES = frozenset({"ailier de couloir", "piston"})  # rôles d'ailier qui tiennent le couloir
_SIDE = {"LB": "gauche", "AG": "gauche", "RB": "droite", "AD": "droite"}


def defenders_in(formation: str, postes: list[str]) -> int:
    """Nombre de défenseurs de la formation : premier nombre de la notation à tirets (« 3-4-2-1 », « 4-3-3 Attacking ») ;
    notation illisible : défenseurs centraux plus latéraux de la composition."""
    head = formation.strip().split("-", 1)[0]
    if head.isdigit() and "-" in formation:
        return int(head)
    return sum(1 for p in postes if p in ("DC",) + FULLBACK_POSTES)


def team_roles(formation: str, players: list[tuple[str, str, str | None]]) -> dict[str, str]:
    """{nom: rôle} des titulaires `players` (nom, poste, catégorie), dans l'ordre de la composition, selon la
    formation : rôle de la catégorie s'il existe, sinon rôle par défaut de la formation, puis règle de cohérence des
    latéraux en défense à quatre. Ne dépend jamais du nom du joueur, seulement du poste, de la catégorie et de l'ordre."""
    postes = [poste for _, poste, _ in players]
    # les pistons supposent trois centraux derrière eux : une défense à trois faite de LB-DC-RB (composition par
    # quotas, dispositif absent de l'onglet) garde ses latéraux, qui y sont les défenseurs excentrés
    back_three = defenders_in(formation, postes) in BACK_THREE_SIZES and postes.count("DC") >= BACK_THREE_CENTRE_BACKS
    defaults = BACK_THREE_DEFAULT_ROLE if back_three else {}
    roles: dict[str, str] = {}
    for name, poste, categorie in players:
        roles[name] = (_CATEGORY_ROLE.get((poste, _normalize(categorie))) or defaults.get(poste)
                       or DEFAULT_ROLE.get(poste, ""))
    if back_three:
        return roles
    pistons = [(i, name, poste) for i, (name, poste, _) in enumerate(players)
               if poste in FULLBACK_POSTES and roles[name] == "piston"]
    if len(pistons) > MAX_FULLBACK_PISTONS_BACK_FOUR:
        def lane_held(side: str) -> bool:
            return any(roles[n] in LANE_HOLDER_ROLES for n, p, _ in players
                       if p not in FULLBACK_POSTES and _SIDE.get(p) == side)
        # garde le piston dont le couloir est libre devant lui ; à égalité, le premier de la composition
        kept = sorted(pistons, key=lambda t: (lane_held(_SIDE[t[2]]), t[0]))[:MAX_FULLBACK_PISTONS_BACK_FOUR]
        for entry in pistons:
            if entry not in kept:
                roles[entry[1]] = DEFAULT_ROLE[entry[2]]
    return roles
