# L183: Bloc trop loin derrière le pressing d'équipe — diagnostic profondeur / largeur, puis correctif tiré du résultat (lot porteur de D-36)

**Status:** livré (19/12/2026), validé expert + QC ; étape 1 (diagnostic, mesure seule) : issue « mixte », étape 2 créée en `L183b` (DEC-165). Ancien statut : à faire ; phase 2 (défense), **en tête de la phase 2, avant les autres lots** (décision écrite du propriétaire du 19/12/2026, citée ci-dessous : dérogation à la règle 2 du `L136`, valable pour ce seul lot, règle 3) ; lot porteur de D-36 (DEC-161, DEC-163) ; **étape 1 : diagnostic, mesure seule** (aucun fichier de `v2engine/`) ; **aucun code avant son résultat** ; étape 2 (correctif) créée à partir du résultat (DEC-108 point 1 : le ticket du correctif ne se crée qu'avec le résultat du diagnostic). Créé à la reprise, sur décision du propriétaire du 19/12/2026.

**Décision du propriétaire (19/12/2026, DEC-163) :** « Prochaine étape pressing : créer à la reprise le lot de phase 2 porteur de D-36, avant les autres lots de phase 2, commençant par un diagnostic mesure seule — décomposer le retard de 1,5 s en profondeur et largeur, hypothèse écrite avant la série ; aucun code avant ce résultat, correctif tiré du résultat, jamais de distance fixe. Créer ensuite le lot porteur de D-37/D-35 (cycle de vie du pressing), après le correctif D-36, avant la porte 2, commençant par diagnostic. Vérifier que D-36 et D-37/D-35 ont un porteur nommé dans DETTES.md. L174 reste en phase 5 ; L175 et L176 retirés. »

**Origine :** D-36 (`docs/DETTES.md`), requalifiée au `L182` (DEC-161) : « le bloc est trop loin derrière le pressing (profondeur ou largeur à établir) » ; réserve A1 de l'expert au `L182`, acceptée par le propriétaire (« Reformuler et conditionner (Recommandé) ») : le lot commence, avant tout code, par décomposer le retard du disponible du bloc le plus rapide en profondeur et en largeur, et choisit son levier sur ce résultat. Mesure de départ (`L182`, 100 matchs, PC, `.scratch/v2-realisme/mesures/L182-sonde-100.log` et `L182-sonde-100-analyse.log`) : pendant le pressing d'équipe en moitié adverse, 39 319 échantillons non couverts ; 6,45 joueurs du bloc libres par échantillon, aucun ne marque un receveur proche ; un disponible à temps dans 1,1 % [1,0 ; 1,3] ; disponible du bloc le plus rapide 2,81 s en médiane (temps vers le point de couverture + délai de réaction) contre 1,26 s pour le porteur : retard 1,12 / 1,53 / 1,97 s (quartiles), 0,57 / 0,97 / 1,40 s sans délai de réaction.

**Ce que fera le joueur (après le correctif, s'il est créé) :** quand l'équipe presse haut, la deuxième ligne accompagne le pressing (en hauteur, en coulissant vers le ballon, ou les deux, selon le diagnostic) et un partenaire peut venir couvrir le presseur avant que le porteur ne le dépasse, sans lâcher un adversaire proche. À l'écran : le presseur n'est plus seul ; un dribble ou une passe dans son dos trouve un deuxième défenseur.

## Étape 1 — Diagnostic (mesure seule)

**Question actionnable :** le retard du disponible du bloc le plus rapide sur le point de couverture (environ 1,5 s en médiane) vient-il surtout de la **profondeur** (bloc trop bas, sur l'axe porteur → but défendu) ou de la **largeur** (bloc mal décalé vers le ballon, perpendiculairement à cet axe) ?

**Mesure (sonde du `L182` étendue aux positions, `l182_sonde_disponibles.py` ; moteur de `main` au lancement, graines 0 à 99, PC, 18 processus, environ 12 min) :** à chaque échantillon pressé non couvert, porteur dans la moitié adverse, pressing d'équipe actif (unité, point de couverture P et échéance T du `L182`, DEC-160) : pour le disponible du bloc le plus rapide (et, en ligne de sensibilité, pour chaque joueur du bloc), décomposition de son écart à P en composante de profondeur (le long de l'axe porteur → but défendu) et composante de largeur (perpendiculaire), et part du retard due à chacune. La définition exacte de cette part (par exemple : retard qui resterait si l'une des deux composantes était nulle, temps d'arrivée commun du `L163`) est fixée au lancement avec Fred, **avant la série**, et écrite dans une section « Lancement ».

**Hypothèse écrite avant la série (DEC-108 point 3) :** le retard vient surtout de la **profondeur** : pendant le pressing d'équipe, la ligne du bloc reste à sa hauteur de référence au lieu de monter avec le presseur ; la largeur (coulissement côté ballon, déjà modélisé par `bloc`) pèse moins.

**Règle de décision (déclarée avant la série ; seuils de lecture, pas des constantes du moteur) :**
- **profondeur dominante** (part du retard due à la profondeur ≥ 2/3, intervalle à 95 % par grappes au-dessus de 1/2) : étape 2 = correctif de la **hauteur du bloc pendant le pressing d'équipe**, dans la couche existante « Revenir à sa place, sans ballon » (`bloc.reference`, registre des couches) ;
- **largeur dominante** (part due à la profondeur ≤ 1/3, intervalle sous 1/2) : étape 2 = correctif du **coulissement côté ballon pendant le pressing d'équipe**, dans la même couche ;
- **mixte** (entre les deux) : étape 2 = correctif de la référence du bloc pendant le pressing d'équipe sur ses deux composantes, dans la même couche, ou retour au propriétaire si l'avis de Fred le juge nécessaire ;
- **retard non expliqué par la position** (la décomposition laisse la majeure partie du retard au délai de réaction ou à la vitesse, hors de toute composante de position) : pas de correctif de position ; clôture en dette nommée (D-36 reformulée), retour au propriétaire.

**Classification :** mesure seule. **Critère d'arrêt de l'étape 1 :** règle appliquée, étape 2 décrite (levier, couche, attributs) ou D-36 reformulée.

### Lancement (19/12/2026, déclaré avant la série de 100 matchs)

Définitions fixées sur l'avis de Fred, **niveau 1** (19/12/2026, DEC-164), appliqué sans solliciter le propriétaire. L'hypothèse (profondeur dominante, bloc trop bas) ne change pas ; la règle à quatre issues est précisée ci-dessous, dans l'ordre où elle s'applique.

- **Base :** moteur `236986c` (dernier commit touchant `v2engine/`, inchangé sur `main` `2ff7ca1`), graines 0 à 99, PC, 18 processus. Sonde `.scratch/v2-realisme/mesures/l183_sonde_profondeur.py` (étend `l182_sonde_disponibles.py`), lecture seule ; neutralité : empreintes identiques à `L173-sonde2-avant-100.json`.
- **Population :** échantillons du `L182` (pressés, non couverts, porteur en moitié adverse, pressing d'équipe actif) ; joueur de lecture : le disponible du bloc le plus rapide (minimum de t + délai, comme au `L182`), à sa position réelle X ; seuls les échantillons où il est **en retard** (R = A + délai − T > 0) sont lus ; les autres sont comptés à part.
- **Décomposition :** u = unitaire (but défendu − porteur) ; e = P − X ; e_prof = (e·u) u ; e_larg = e − e_prof. Positions fictives du même joueur (même vitesse, mêmes attributs, même énergie, `dataclasses.replace`) : X_p = X + e_larg (seule la profondeur reste à couvrir), X_l = X + e_prof (seule la largeur reste). A(Y) = `arrival_time_s(Y, P)` ; A(P) = 0. S_prof = ½ [(A(X) − A(X_l)) + A(X_p)], S_larg = A(X) − S_prof (Shapley exact).
- **Grandeurs de la règle** (ratios de sommes, intervalle à 95 % par grappes match) : **ρ** = Σ min(R, A) / Σ R (part du retard résorbable par la position) ; **π** = Σ S_prof / Σ A (part du temps de course due à la profondeur) ; **σ** = Σ S_prof des échantillons « trop bas » (e·u < 0 : joueur côté but de P) / Σ S_prof.
- **Règle, dans cet ordre (seuils de lecture, pas des constantes du moteur) :**
  1. **retard non expliqué par la position** si l'intervalle de ρ est sous 1/2 : pas de correctif de position, D-36 reformulée, retour au propriétaire ;
  2. **profondeur dominante** si π ≥ 2/3 avec un intervalle au-dessus de 1/2, **et** sens « trop bas » (intervalle de σ au-dessus de 1/2) : étape 2 = hauteur du bloc pendant le pressing d'équipe ; si le sens majoritaire est « dépassé » (course de repli, pas une référence trop basse) ou si σ est à cheval sur 1/2 : pas de correctif désigné, retour au propriétaire ;
  3. **largeur dominante** si π ≤ 1/3 avec un intervalle sous 1/2 : étape 2 = coulissement côté ballon pendant le pressing d'équipe ;
  4. **mixte** sinon (y compris π ≥ 2/3 avec un intervalle à cheval sur 1/2), ou si la ligne (e) ne tombe pas dans la même classe que la ligne principale : étape 2 = référence du bloc sur ses deux composantes, ou retour au propriétaire sur avis de Fred (désaccord de (e) : retour au propriétaire).
- **Lignes de sensibilité**, sans effet sur le verdict sauf (e) : (a) tous les joueurs du bloc en retard ; (b) sans délai de réaction (π identique par construction, ρ = 1 par construction) ; (c) géométrique Σ |e_prof|² / Σ |e|² ; (d) π pondérée par le retard ; (e) même décomposition sur les axes du terrain (longueur x, largeur y), axes sur lesquels agit `bloc.reference`.
- **Rapporté aussi :** part des échantillons où le délai de réaction dépasse T ; part « trop bas » ; quartiles de A, S_prof, S_larg et e·u ; écart du joueur à sa place de référence du bloc (`bloc.reference`, sans l'erreur de Positioning, situation de l'équipe), décomposé sur u, pour distinguer « la référence est trop basse » de « il est en retard sur sa référence » (ligne retirée si elle rompt la neutralité de la sonde).
- **Critère d'arrêt de la sonde** (sinon, règle non lue, sonde corrigée et relancée) : empreintes identiques à la référence, 100 sur 100 ; |S_prof + S_larg − A| < 1e-6 s ; quartiles de R du bloc le plus rapide égaux à ceux du `L182` (1,12 / 1,53 / 1,97 s) à ± 0,01 s.
- **Contrôle (2 matchs, PC) :** deux exécutions, JSON identiques ; empreintes identiques à la référence (2 sur 2).

### Résultats (19/12/2026, 100 matchs, PC, 18 processus, 12,2 min)

Fichiers : `.scratch/v2-realisme/mesures/L183-sonde-100.json` et `.log`. Contrôle (2 matchs) réussi : JSON identiques sur deux exécutions, empreintes 2 sur 2 ; une erreur de signe à l'affichage de la ligne « écart à la référence » corrigée avant la série (affichage seul, données et règle inchangées).

**Critères d'arrêt de la sonde : remplis.** Empreintes identiques à `L173-sonde2-avant-100.json`, 100 sur 100 ; max |S_prof + S_larg − A| = 4e-16 s ; R du bloc le plus rapide 1,12 / 1,53 / 1,97 s, identique au `L182`. 39 319 échantillons non couverts, 39 259 avec le disponible du bloc le plus rapide en retard (59 à temps exclus, 1 sans joueur du bloc).

| Grandeur | Valeur [IC 95 %] | Lecture |
|---|---|---|
| ρ, part du retard résorbable par la position | 100,0 % [100,0 ; 100,0] | issue 4 écartée (délai > T : 0,0 %) |
| **π, part du temps de course due à la profondeur** | **55,4 % [55,0 ; 55,8]** | ni ≥ 2/3, ni ≤ 1/3 : **mixte** |
| σ, part de S_prof « trop bas » | 87,4 % [87,0 ; 87,9] | sens « trop bas » net |
| échantillons « trop bas » (joueur côté but de P) | 79,8 % [79,2 ; 80,4] | |
| (a) tous les joueurs du bloc en retard (253 353) | 51,6 % [51,2 ; 52,1] | mixte |
| (c) géométrique | 60,3 % [59,6 ; 61,0] | mixte |
| (d) pondérée par le retard | 55,4 % [55,0 ; 55,8] | mixte |
| (e) axes du terrain, part de la longueur | 55,2 % [54,8 ; 55,6] | mixte, même classe que la ligne principale |

- Quartiles : A (temps de course) 1,85 / 2,26 / 2,70 s ; S_prof 0,72 / 1,21 / 1,74 s ; S_larg 0,55 / 0,94 / 1,42 s ; e·u −11,5 / −7,2 / −1,9 m.
- **Écart à la place de référence du bloc (ligne rapportée, neutralité tenue)** : joueur → référence 2,3 / 4,5 / 8,4 m ; référence → P 10,7 / 14,1 / 18,2 m ; sur l'axe porteur → but, la référence est 10,4 m sous P en médiane (−14,9 / −10,4 / −6,0 m) et le joueur 2,5 m **au-dessus** de sa référence (0,1 / 2,5 / 6,3 m) ; sur les échantillons « trop bas », la référence porte 129 % de l'écart en profondeur. Le défaut vient de la **place de référence du bloc** pendant le pressing d'équipe, pas d'un retard du joueur sur elle.

**Règle appliquée : mixte** (π = 55,4 %, intervalle entre 1/3 et 2/3 ; ligne (e) dans la même classe). **L'hypothèse écrite (profondeur dominante) n'est pas confirmée** : la profondeur pèse un peu plus que la largeur, dans le sens « trop bas », mais pas assez pour dominer ; les deux composantes de la référence comptent.

**Suite (Fred, niveau 1, 19/12/2026, DEC-165)** : l'issue « mixte » désigne le levier (référence du bloc pendant le pressing d'équipe, sur ses deux composantes, dans la couche existante) ; rien d'ambigu à remonter au propriétaire. L'étape 2 devient le ticket **`L183b`** (`.scratch/v2-realisme/issues/L183b-reference-du-bloc-pendant-le-pressing.md`), fichier séparé (un ticket de mesure seule et un ticket avec code moteur ne partagent pas une clôture allégée), créé dans le diff de cette clôture ; modèle exact du levier fixé à son lancement, avec Fred, avant le code ; diagnostic préalable de la couche qui place déjà le joueur au-dessus de sa référence. `L184` attend `L183b`.

**Décisions de Fred :** niveau 1, définitions de lecture (DEC-164), avant la série ; niveau 1, suite de l'issue « mixte » (DEC-165) ; appliquées sans solliciter le propriétaire.

**Critère d'arrêt de l'étape 1 atteint :** règle appliquée (« mixte »), étape 2 décrite (levier, couche, attributs) dans `L183b`.

**Tests :** suite PC (19/12/2026, en parallèle, 18 processus) : 4 536 passés, 5 ignorés (tests NLG), 5 min 51, comme au `L182` et au `L175`. Aucun fichier de `v2engine/` dans le diff.

**Temps réel (étape 1) :** environ 1 h 35 (contrat et Fred 25 min, sonde et contrôle 35 min, lecture et seconde question à Fred 15 min, documentation et `L183b` 20 min), contre 2 h estimées (− 21 %) : dans la marge. Machine : sonde 12,2 min (annoncé environ 12), contrôle 3 min, suite de tests.

## Étape 2 — Correctif (créé à partir du résultat de l'étape 1 : ticket `L183b`)

Les garde-fous ci-dessous sont repris dans `L183b`.

**Garde-fous écrits dès maintenant (binding) :**
- **jamais de distance fixe** (décision du propriétaire du 19/12/2026) : la hauteur ou le décalage du bloc pendant le pressing se déduit des temps d'arrivée (élan, montée en vitesse, énergie, `L163`) et du délai de réaction, tirés des attributs (Pace, Acceleration, Anticipation par `arrival_time_s` et `reaction_delay_s` seulement, sans seconde lecture : R1, `docs/CARTE_ATTRIBUTS_V2.md`) ; aucune marge « bloc + N m » ;
- **une couche par comportement** : le correctif agit dans la couche « Revenir à sa place, sans ballon » (`bloc.reference`), pas dans un modificateur à part (`docs/REGISTRE_COUCHES_V2.md`, mis à jour) ;
- **aucun rôle prélevé sur un marqueur** (leçon du `L173`, DEC-157) : la couverture naît de la position du bloc, pas d'un rôle ajouté au pressing ;
- test de légitimité au contrat (`docs/AUTHORED_RULES.md`, section 2) ; toute constante produit proposée au propriétaire avant d'être codée ;
- gardes : couverture du presseur (moitié adverse, pendant le pressing) en garde dure « ne baisse pas » et critère principal à la hausse ; receveurs proches marqués (K6 du `L173`) « ne baisse pas » ; profondeur laissée dans le dos de la dernière ligne et courses dans le dos surveillées ; batterie de non-dégradation (12 indicateurs, DEC-155) ; témoins obligatoires (règle 4 du `L136`) : buts, tirs, face-à-face, jamais une cible.
- **Critère d'arrêt de D-36 (mesure, pas règle, DEC-161)** : part des échantillons non couverts avec un disponible du bloc à temps (ligne principale du `L182`), relevée avant et après.

**Classification attendue de l'étape 2 :** systémique (cause : position collective du bloc pendant le pressing d'équipe) ; attend la porte 2 (`L54`).

**Blocked by :** `L182` (livré). **Bloque :** `L183b` (étape 2) ; `L184` (cycle de vie du pressing d'équipe, mesuré après ce correctif) ; porte 2 (`L54`).

## Estimation

Étape 1 : 2 h de travail effectif (contrat et définitions avec Fred 25 min, extension de la sonde aux positions 40 min, lecture et règle 25 min, clôture allégée 30 min). Confiance : moyenne. Machine à part : sonde de 100 matchs, environ 12 min. Étape 2 : estimée à sa création, à partir du résultat (comptée 2 h dans le tableau tant qu'elle n'est pas estimée).

## Comments

- 19/12/2026, Claude : créé sur décision du propriétaire du 19/12/2026 (DEC-163), en tête de la phase 2 ; porteur de D-36.
- 19/12/2026, Claude : étape 1 lancée sur GO du propriétaire (« lancer L183 étape 1 (diagnostic, mesure seule). Définition exacte de la décomposition profondeur/largeur fixée avec Fred avant la série ; hypothèse et règle à quatre issues pré-enregistrées ; aucun code moteur avant le résultat. L184 reste après le correctif L183. ») ; définitions fixées par Fred (DEC-164) ; série de 100 matchs ; issue « mixte » ; `L183b` créé (DEC-165).
- 19/12/2026, clôture, passage 1 : expert APPROVED_WITH_RESERVATIONS ; QC VALIDÉ. A1 (RÉDACTION, commentaire de signe faux à la ligne 255 de la sonde, aussi relevé par le QC) : corrigé (« > 0 : sa référence est côté but de lui (joueur au-dessus de sa référence) »), sortie de la sonde inchangée, à vérifier au passage 2. A2 (facultatif) : `docs/PLAN_V2.md` cite `L183b` pour l'attente de `L184`. Points de vigilance de l'expert pour `L183b` (témoin indépendant du critère d'arrêt, stabilité de la référence, R1, dos de la dernière ligne) reportés dans son ticket.
- 19/12/2026, clôture, passage 2 : expert APPROVED (A1 corrigée, sortie de la sonde inchangée, aucune anomalie) ; QC VALIDÉ ; clôture VALIDÉ.
