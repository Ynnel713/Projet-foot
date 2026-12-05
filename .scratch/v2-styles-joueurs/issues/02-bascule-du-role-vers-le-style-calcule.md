# 02: Bascule : le rôle du joueur vient du style calculé

**Chantier :** `v2-styles-joueurs`. **Priorité :** P0. **Catégorie :** comportement (change le jeu).

**Status:** ouvert (05/12/2026, chantier validé par le propriétaire)

**Catalogue redéfini par le propriétaire le 05/12/2026** (19 styles, qui est le joueur et non une consigne d'équipe, `spec.md`) : ce ticket est mis à jour en conséquence.

**En clair :** les styles calculés au ticket 01 prennent la place de la colonne « Catégorie ». Aujourd'hui, 88 % des joueurs jouent le rôle standard de leur poste ; après ce ticket, environ la moitié joue un style marqué (un latéral défensif reste derrière, un box to box se projette, un regista décroche). Les styles sans comportement propre empruntent provisoirement celui du rôle existant le plus proche, jusqu'à leur ticket. Chaque joueur a toujours un style ; son **intensité** (ticket 01) règle l'ampleur de ses décalages.

**What to build :**
- `roles.team_roles` prend le rôle dans `style_joueur.style_of` (poste de la composition) au lieu de la catégorie. Règles de formation du `13h` conservées : un piston en défense à quatre au plus, piston par défaut en défense à trois.
- Parenté provisoire style → rôle du moteur (une ligne par style, dans `roles.py`) : gardien → gardien ; latéral défensif, piston → mêmes rôles ; latéral inversé → latéral ; stoppeur, libéro relanceur, défenseur de zone → défenseur central ; sentinelle, regista, box to box, mezzala → mêmes rôles ; meneur de jeu → meneur ; ailier classique → ailier de couloir ; ailier inversé → ailier intérieur ; meneur excentré → même rôle ; pivot → pivot ; faux neuf → second attaquant ; attaquant de profondeur → avant-centre ; renard des surfaces → buteur axial.
- Intensité : les décalages de place propres au rôle (`ROLE_PLACE_*`) multipliés par l'intensité du style (0,25 à 1,5, ticket 01). Règle **à proposer** au propriétaire avant le code. Les tables de `bloc.py`, `cerveau.py`, `off_ball.py`, `attaque_surface.py` passent par cette parenté (un test vérifie que chaque style a une place dans chaque table).
- `roles.ROLES` documente les 19 styles.
- La « Catégorie » n'est plus lue par le moteur (décision du propriétaire du 05/12/2026) ; elle reste dans la base pour le banc du ticket 01.

**Repris de la clôture du ticket 01 (05/12/2026) :**
- réserve A1 acceptée par le propriétaire : avant que l'intensité agisse, ramener la part de joueurs à la borne haute à environ 10 % dans chaque famille (borne calée sur un quantile par famille), corriger le commentaire de `INTENSITE_MAX`, mesurer aussi la borne basse ;
- style calculé au poste de la composition (principe 4) plutôt qu'au poste de la fiche ; `MatchTrace.player_styles` indexé par nom (homonymes) ;
- styles fréquents à surveiller : box to box 41 % des milieux défensifs, piston 43 % des latéraux.

**Attributs :** aucun nouveau.

## Acceptance criteria
- [ ] Série avant/après 100 matchs (`bench_series --processus 19`, même machine) : buts, tirs, xG, possession, centres, hors-jeu par match ; écart attendu dans le bruit sur les buts (seuil posé au lancement), écarts de placement et d'appels attendus et rapportés par style
- [ ] Indicateurs par style au banc (positions moyennes avec et sans ballon), cohérents avec `spec.md` (le latéral défensif plus bas que le piston, etc.)
- [ ] Déterminisme : deux séries à graine fixée, mêmes empreintes
- [ ] Suite complète passée, compte comparé à l'attendu

## Estimation
Analyse 30 min, développement 1 h, tests 30 min, intégration et vérifications 30 min. **Total 2 h 30.** Confiance moyenne. Temps machine : deux séries de 100 matchs, environ 10 min chacune, une à la fois.

**Blocked by :** 01.

**Bloque :** 04 à 12.

## Comments
