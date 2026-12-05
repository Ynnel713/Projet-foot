# 02: Bascule : le rôle du joueur vient du style calculé

**Chantier :** `v2-styles-joueurs`. **Priorité :** P0. **Catégorie :** comportement (change le jeu).

**Status:** livré (05/12/2026), validé expert + QC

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

### Lancement (05/12/2026, PC)

**Estimation annoncée :** 3 h 15 (analyse 30 min, développement 1 h 15, tests 45 min, séries et vérifications 45 min), confiance moyenne. Branche `claude/v2-styles-joueurs-02`, partie de `main` (`16208f7`, ticket 01 fusionné sur GO du propriétaire). Lancé sur « lance le prochain ticket gameplay ».

**Constantes et règles proposées par Claude, retenues par délégation du propriétaire** (« Considéré que je valide toujours tes recommandations », 03/12/2026) :
- parenté style → rôle du moteur : `roles.STYLE_ROLE` (liste ci-dessus) ; un style qui tombe sur le rôle par défaut de son poste (latéral inversé, défenseurs centraux, attaquant de profondeur) laisse la formation choisir comme un joueur sans catégorie (défense à trois : latéral piston) ;
- expression : décalages de place du rôle (`ROLE_PLACE_WITH_BALL`, `ROLE_PLACE_WITHOUT_BALL`, `ROLE_PLACE_BUILD_UP`) multipliés par 0,5 + 0,5 × intensité (`bloc.STYLE_EXPRESSION_BASE`), soit 0,625 à 1,5, 1 pour le joueur médian (tables inchangées pour lui). Atténué plutôt que l'intensité brute : un piston au maximum monte de 18 m au lieu de 12, pas de 24 ;
- réserve A1 du ticket 01 : intensité linéaire par morceaux entre le 10e centile (0,25), la médiane (1) et le 90e centile (2) des scores de la famille (`style_joueur.SCORE_REPERES`) : 10 % des joueurs à chaque borne dans chaque famille (banc `mesures/02-banc.json` : 9,8 % à 10,3 %) ;
- défense à trois faite de latéraux (moins de trois centraux, Le Mans en 3-1-4-2) : les latéraux y sont les défenseurs excentrés, jamais pistons, même de style (règle du `13h` prolongée ; trouvée par le test de cohérence des compositions de Ligue 1).

**Points du ticket 01 tranchés :** poste — `Lineup` ne porte pas d'autre poste que celui de la fiche, qui est le poste tenu dans la composition : le style est calculé à ce poste ; homonymes — le moteur entier indexe les joueurs par nom (rôles, états) : `player_styles` suit la même règle, sans changement ; `roles.ROLES` garde les 20 rôles du moteur, les 19 styles sont décrits dans `spec.md` et reliés par `STYLE_ROLE`.

### Résultats (05/12/2026, PC)

**Série avant/après, 100 matchs** (`bench_series 100 --processus 19`, avant : worktree de `16208f7` ; `mesures/02-avant-100.json`, `02-apres-100.json`, comparaison appariée `02-comparaison.txt`) :

| Indicateur | Avant | Après | Écart apparié (IC 95 %) |
|---|---|---|---|
| Buts par match | 5,27 | 5,85 | + 0,58 [− 0,08 ; + 1,24], non significatif |
| Tirs par équipe | | | + 0,87 [+ 0,12 ; + 1,61], significatif |
| xG neutre par match | | | + 0,18 [− 0,17 ; + 0,52] |
| Possession d'équipe (s) | | | − 0,08 [− 0,46 ; + 0,31] |
| Centres par équipe | | | − 0,39 [− 0,90 ; + 0,12] |
| Hors-jeu par match | 3,83 | 3,86 | + 0,03 [− 0,56 ; + 0,62] |
| Buts en transition (15 s après récupération) | | | + 0,30 [+ 0,00 ; + 0,60], significatif |

Lecture : le jeu s'ouvre un peu (plus de tirs, plus de buts en transition) : plus de joueurs ont un rôle qui se projette (box to box, mezzala, meneur excentré, piston) à la place des rôles neutres (milieu relayeur, milieu offensif, latéral). L'écart de buts reste dans l'intervalle du bruit à 100 matchs, mais il est large (+ 11 %) ; à remesurer sur 500 matchs à la calibration (`L80`), qui vient après tout ce qui change le jeu.

**Placement par style** (profondeur moyenne avec ballon, m depuis son but) : LB latéral défensif 42,5, latéral 45,4, piston 53,7 ; RB 42,9, 47,4, 51,9 ; MDC sentinelle 50,7 et regista 50,3 sous box to box 53,1 ; MC sentinelle 50,4, regista 50,5, meneur 52,9, box to box 55,7, mezzala 55,9 : ordre attendu (`spec.md`).

**Critères :**
- [x] série avant/après 100 matchs : buts dans le bruit (IC 95 % contenant 0 ; aucun seuil chiffré posé au lancement, écart large signalé), écarts de placement rapportés par style
- [x] indicateurs par style cohérents (latéral défensif plus bas que le piston, sentinelle et regista plus bas que le box to box)
- [x] déterminisme : trois matchs de 15 min à graine fixée, deux exécutions, mêmes empreintes
- [x] suite complète : **4 119 passés, 5 ignorés** (PC, en parallèle, 2 min 57 ; 4 113 après le ticket 01, + 6 cas)

**Test adapté :** `test_v2engine_garde_attributs` — Jumping Reach ne diverge plus dans la scène de la relance du gardien sur 20 graines de 30 s (rôles changés dans la scène ; divergence à la graine 58) : scène du mini-match de 120 s, divergence à la graine 1 (comme Taille).

**Fichiers :** `v2engine/roles.py` (`STYLE_ROLE`, `team_roles_from_styles`, règle de la défense à trois faite de latéraux), `v2engine/style_joueur.py` (`SCORE_REPERES`, `intensite_of`), `v2engine/bloc.py` (`style_expression`), `v2engine/movement.py` (`PlayerState.style_intensity`), `v2engine/match.py`, `v2engine/trace.py`, `scripts/banc_styles.py`, `tests/test_v2engine_roles.py`, `tests/test_v2engine_style_joueur.py`, `tests/test_v2engine_garde_attributs.py`, `docs/PLAN_V2.md`, `docs/CARTE_ATTRIBUTS_V2.md`.

**Durée réelle :** environ 2 h 45 (analyse 30 min, développement 1 h, tests et scène 40 min, séries et vérifications 35 min), − 15 % ; durée non chronométrée, estimée après coup. Temps machine hors total : deux séries de 100 matchs (environ 19 min chacune), deux suites complètes (environ 3 min), recherche de scène (environ 5 min), empreintes (environ 2 min).

### Clôture, passage 1 (05/12/2026)

**Expert : REJECTED** (empreinte `f732abe7…`). **Contrôle qualité : VALIDÉ** (journal).
- A1 [bloquant] l'intensité du style est perdue au premier pas : `movement.step` reconstruit `PlayerState` sans `style_intensity` (retour à 1,0) ; la série « après » ne mesurait que le changement de rôle ;
- A2 [réserve] l'intensité du latéral inversé (rôle « latéral » emprunté) élargit des décalages contraires à son profil ;
- A3 [réserve] pas de seuil chiffré sur les buts au lancement ; appels par style non rapportés ;
- A4 [facultatif] couverture des tables de place par les rôles des styles non testée ; lignes vides ; A5 [facultatif] scène de Jumping Reach, justifiée.

**Corrections :** A1 — `step` recopie `style_intensity` ; tests `test_step_keeps_the_style_intensity` et `test_the_style_intensity_lasts_the_whole_match` (2 min, mi-temps comprise). A2 — l'intensité ne s'exprime que si le joueur joue le rôle propre de son style (`roles.style_plays_its_role`) : rôle emprunté par défaut du poste (latéral inversé, défenseurs centraux, attaquant de profondeur) ou remplacé par la formation : expression neutre (1). A4 — test de présence de chaque rôle des styles dans les tables avec et sans ballon ; lignes vides retirées.

**Seuil posé avant la nouvelle série (A3, 05/12/2026) :** écart apparié de buts par match ≤ + 0,6 (environ 11 % de 5,27) **et** intervalle de confiance à 95 % contenant 0 ; au-delà, le ticket s'arrête et l'écart est soumis au propriétaire. Rapport des placements par rôle avec et sans ballon, et des appels par rôle au départ.

### Résultats, passage 2 (05/12/2026, PC, code corrigé)

**Série « après » refaite** sur le code corrigé (`mesures/02-apres2-100.json`, comparaison appariée avec `02-avant-100.json` : `02-comparaison2.txt` ; la série `02-apres-100` est obsolète, intensité perdue au premier pas).

| Indicateur | Avant | Après | Écart apparié (IC 95 %) |
|---|---|---|---|
| Buts par match | 5,27 | 5,75 | + 0,48 [− 0,18 ; + 1,14], non significatif |
| Tirs par équipe | 14,86 | 15,85 | + 0,99 [+ 0,22 ; + 1,76], significatif |
| xG neutre par match | | | − 0,14 [− 0,45 ; + 0,18] |
| Possession d'équipe (s) | | | − 0,26 [− 0,65 ; + 0,12] |
| Centres par équipe | 6,13 | 5,07 | − 1,07 [− 1,62 ; − 0,51], significatif |
| Hors-jeu par match | 3,83 | 3,70 | − 0,13 [− 0,73 ; + 0,47] |
| Buts en transition (15 s après récupération) | | | + 0,19 [− 0,13 ; + 0,51] |

**Seuil (A3) tenu :** + 0,48 ≤ + 0,6 et IC 95 % contenant 0. Lecture : un peu plus de tirs, de moindre qualité (xG neutre moyen par tir − 0,013, significatif), xG total inchangé. Moins de centres : les latéraux défensifs (bas, peu d'appels) et les latéraux revenus au rôle neutre centrent moins ; à suivre au ticket des choix balle au pied des latéraux, et à remesurer sur 500 matchs à la calibration (`L80`).

**Placement par rôle** (profondeur moyenne, m depuis son but, avec ballon / sans ballon) :
- LB : latéral défensif 42,7 / 34,0, latéral 45,8 / 34,1, piston 51,9 / 37,7 ; RB : 43,3, 47,4, 51,4 avec ballon ;
- MC : regista 50,9, sentinelle 51,4, meneur 53,0, box to box 55,5, mezzala 56,6 avec ballon ; MDC : regista 49,9, sentinelle 50,5, box to box 53,1 ;
- MOC : meneur 61,7, mezzala 63,5, box to box 64,8 ; BU : second attaquant (faux neuf) 69,2 / 56,8, buteur axial 71,1, avant-centre 71,8, pivot 72,2 ;
- ailiers : ailier de couloir 63,8 à 66,4, ailier intérieur 67,3 à 67,4, meneur excentré 67,7 à 69,3.
Ordre attendu (`spec.md`).

**Appels par joueur et par 90 min, par poste (avant → après) :** LB 29,5 → 21,8 et RB 31,8 → 27,9 (significatifs : latéraux défensifs et latéraux inversés neutres) ; MDC 21,6 → 25,7 (box to box) ; MC 33,8 → 32,5 ; DC 14,6 → 15,6 ; ailiers et attaquants inchangés dans le bruit ; total 38,8 → 38,3. Rôle au départ des appels du banc : « appel » + 1,4 point, « receveur visé » − 0,9 point.

**Critères (passage 2) :**
- [x] série avant/après 100 matchs, seuil posé avant la série et tenu ; placements et appels rapportés par rôle
- [x] indicateurs par style cohérents
- [x] déterminisme : trois matchs de 15 min à graine fixée, deux exécutions, mêmes empreintes (`3875b1e4…`, `38fa020a…`, `a8142cf2…`)
- [x] suite complète : **4 123 passés, 5 ignorés** (PC, en parallèle, 2 min 56 ; + 4 cas depuis le passage 1)

**Durée réelle mise à jour :** environ 3 h 30 (passage 1 : 2 h 45 ; corrections A1 à A4 et nouvelle série : 45 min), + 8 % sur l'estimation de 3 h 15. Temps machine hors total : trois séries de 100 matchs (environ 19 min chacune), trois suites complètes, empreintes.

### Clôture, passage 2 (05/12/2026)

**Expert : APPROVED_WITH_RESERVATIONS** (empreinte `7cc661ed…`). **Contrôle qualité : VALIDÉ** (journal). **Décision de clôture : VALIDÉ** (réserves acceptées).
- A1 [réserve] baisse significative des centres (− 1,07 par équipe, − 17 %), attribuée aux profils (latéraux défensifs) ; suivi au ticket des choix balle au pied des latéraux et à la calibration `L80` ;
- A2 [réserve] `docs/PLAN_V2.md` cite encore les chiffres du passage 1 (buts + 0,58, tirs + 0,87) au lieu de + 0,48 et + 0,99 ; à corriger au prochain ticket ;
- A3 [facultatif] `match.py` aligne styles et postes par `zip` (homonymes) ; A4 [facultatif] scène de Jumping Reach, justifiée.

**Réserves acceptées par le propriétaire** (05/12/2026) : « J'accepte A1 et A2 ».
