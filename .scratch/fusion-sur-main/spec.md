# Fusion de la branche `claude/festive-bohr-1khrhb` sur `main`

**Ouvert le 29/11/2026** (demande du propriétaire : « lance la fusion découpée » ; base choisie : « main »).

**Constat :** depuis `08cd480` (22/11/2026), deux sessions ont avancé en parallèle. Le chantier `v2-hauteur-ballon` (02a1, 02a2, 03a, 03b) a été codé deux fois, avec deux modèles différents : `hauteur.py`, `portee.py`, `freinage.py` sur `main` (26-27/11) ; `vol.py`, `atteinte.py` sur la branche (23/11). Garder les deux ferait deux physiques concurrentes du ballon en l'air. Fusion d'essai : 38 fichiers en conflit, dont 20 dans `v2engine/match.py`.

**Décision du propriétaire (29/11/2026) :** base `main`. Son modèle de hauteur, de portée et de freinage est gardé ; les tickets livrés seulement sur la branche y sont reportés, par lots ; les versions de la branche des tickets `v2-hauteur-ballon` 02a1 à 03b et `v2-ecran-match/22` sont abandonnées (archivées).

**Branche de travail :** `claude/fusion-sur-main`, partie de `claude/22d-couches-terrain` (`main` 6be093c + 22d).

**Tickets de la branche à reporter (livrés et validés sur la branche, absents de main) :**
- gardien : `v2-realisme/03f`, `v2-attributs-restants/03b1`, `03b2`, `03b3a`, `03b3b`, `03c1`, `03c2` → ticket 02 ;
- centre : `v2-attributs-restants/01` (Crossing) → ticket 03 ;
- jeu aérien : `v2-realisme/15a`, `15a4` (livré sous le numéro `15a2`), `15a3`, `15b1`, `15b2`, `15c1`, à concilier avec `15a1` (main) → ticket 04.

**Découpage (29/11/2026) :** 01a fusion mécanique, 01b réconciliation de la feuille de route (écrite deux fois après le 22/11, numéros en double), 02 gardien, 03 centre, 04 jeu aérien.

**Méthode :** ticket 01a, une vraie fusion git (`git merge`) dont le code (`v2engine`, `tests`, `api`, `ui`, `scripts`) est celui de la base, et dont les documents sont réunis ; les tickets suivants reportent le code de la branche, lot par lot, réécrit sur le modèle de `main` quand il en dépend. Chaque lot moteur : suite complète, série de 50 matchs avant / après (`scripts.bench_series --processus 4`), revue expert + QC. Les chiffres livrés sur la branche (séries de ses tickets) servent de repères.

**Série de départ :** une série de 50 matchs sur la base (avant le ticket 02), qui sert de série « avant » au ticket 02 ; la série « après » de chaque lot sert de série « avant » au suivant.

**Clôture (01/12/2026).** Chantier terminé : lots `01a` à `06` livrés, validés expert + QC ; toute la branche `claude/festive-bohr-1khrhb` est reportée (son dernier commit, `bfeaf7d`, est le `31d`, reporté par le `05e`). Lots ajoutés en cours de route : `05` (attaque de la surface, `31a` à `31e` de la branche, `43a` à `43e` de la base) et `06` (rattrapage de `main` : `acceleration-v2`, suite parallèle, poste PC). `claude/fusion-sur-main` fusionnée dans `main` par avance rapide le 01/12/2026 (« GO » du propriétaire), `main` en `4e47a07` ; fiche `.scratch/fusions/2026-12-01-main.md`. Restent hors du chantier, à faire sur `main` : `v2-realisme/43f` (validation de l'attaque de la surface) et `43g` (valeur du centre pour les coureurs qui arrivent, ex-`31g` de la branche), avec les réserves des `05c`, `05d`, `05e` à y reprendre.
