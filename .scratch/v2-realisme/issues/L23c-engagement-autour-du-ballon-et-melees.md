# L23c: Engagement autour du ballon et fin des mêlées

**Status:** livré (21/12/2026), validé expert + QC ; clos en mesure seule (aucun fichier de `v2engine/` ni de `tests/`), DEC-202

**Origine :** découpage du lot `L23` au lancement, décision du propriétaire du 20/12/2026 : « Oui au découpage en trois tickets, dans l'ordre L23a → L23b → L23c, chacun avec une seule série avant/après. » Phase 2 (défense), rang du lot `L23` ; troisième des trois. Reprend `v2-realisme/28b` (`.scratch/v2-realisme/issues/28b-plafond-d-engagement-autour-du-ballon.md`, fusionné dans `L23`), le diagnostic `28a` (excès local de 35 % à 10 m du ballon, 21/11/2026, à remesurer sur le moteur actuel) et le visionnage du propriétaire du 09/12/2026 (mêlées de surface, porteur qu'on ne voit plus).

**Blocked by :** `L23b`.

**Ce que fera le joueur :** autour du ballon, seuls les joueurs les mieux placés pour arriver vite restent engagés ; les autres gardent leur place, couvrent ou vont dans un espace libre, au lieu de s'agglutiner. Une mêlée se dénoue par le jeu (passe, dégagement, ballon gagné ou perdu) selon les attributs du duel.

## Conditions du propriétaire (20/12/2026), avant tout code

« L23c : « plafond d'engagement » et « durée minimale d'engagement » ne peuvent pas être des nombres posés à la main — ce serait une rustine (seuil qui force l'issue indépendamment des attributs). Le plafond doit émerger de la compétition des temps d'arrivée et des attributs (Anticipation, Decisions, Positioning), pas d'un « max N joueurs ». La fin de mêlée ne peut pas être une « issue forcée » : l'issue doit suivre les attributs du duel. Test de légitimité avant code, scènes de test d'abord. »

« Systémique : L23c ne fusionne pas avant la porte 2. »

## Contrat à écrire au lancement, avant le code

- Base remesurée (joueurs à moins de 10, 15, 20 m du ballon par équipe, intentions du `28a`, durée des mêlées), sonde validée (DEC-185, DEC-187).
- Aucun nombre maximal de joueurs, aucune durée minimale fixe : l'engagement émerge de la compétition des temps d'arrivée et des attributs (Anticipation, Decisions, Positioning) ; R1 : vérifier que ces attributs ne sont pas déjà lus pour la même décision (registre des couches, `docs/REGISTRE_COUCHES_V2.md`).
- Fin de mêlée : aucune issue forcée ni délai qui tranche ; l'issue suit les attributs du duel (`L23b`).
- Scènes de test d'abord, test de légitimité avant le code ; effet attendu et indicateur en une ligne (DEC-187).
- Classification : **systémique** (collectif, plusieurs intentions) ; ne fusionne pas avant la porte 2 (`L54`). Critère d'arrêt au contrat.

## Acceptance criteria

Clôture en mesure seule (DEC-202, 21/12/2026) : les critères du correctif deviennent sans objet ; critères de l'étape 1 :

- [x] Base remesurée (`L23c-base-100.json`), sonde validée avant lecture (DEC-185 : neutralité 100/100, contrôle contre le banc, témoin, 10 épisodes vérifiés à la main), issues écrites avant la série (DEC-201, DEC-108)
- [x] Aucun « max N joueurs », aucune durée minimale fixe, aucune issue forcée : aucun code moteur (aucun fichier de `v2engine/` ni de `tests/`)
- [x] Référence réelle figée (`L23c-reel.json`, empreinte citée) ; verdict positif, règles d'issue appliquées ; question de niveau 3 tranchée par le propriétaire (DEC-202)
- [x] Dettes : D-49 créée (porte 2, repli `L149`) ; D-43 portée par `L187` avec D-48 ; note de la porte 2 (`L54`) mise à jour
- [x] Registres `CON-01` et des couches : sans objet (aucune constante, aucun comportement changé) ; suite complète ; durée réelle relevée
- [ ] À vérifier à l'écran (porte 2) : grappes collées au ballon, porteur difficile à identifier ; restent visibles jusqu'à leur porteur

## Estimation

Base et diagnostic 50 min ; contrat, scènes, test de légitimité 50 min ; code et tests 1 h ; série, lecture et rapport 30 min ; total **3 h 10**. Confiance : faible (une loi émergente remplace le plafond chiffré prévu au `28b`, 2 h 05). Machine (hors total) : base, une série avant/après, suite complète.

**Réel (21/12/2026) :** environ 3 h 10 de travail effectif (relevé par étapes, non chronométré) : lancement et contrat 50 min, sonde des mêlées et sa validation 1 h 20, lecture, vérification à la main et verdict 40 min, décision et dettes 20 min ; pas de code ni de série avant/après (clôture en mesure seule). Écart : − 17 % contre 3 h 50 revues (sous 30 %). Machine : base 15,1 min, sonde 12,5 min, réel 0,2 min, téléchargement des données réelles (1,9 Go), suite complète.

## Comments

### Lancement (20/12/2026)

- Base : branche à jour de `main` ; série de décision `L23c-base-100.json` (100 matchs, PC, 18 processus, HEAD `bbaf9e68`, copie `C:\simulafoot-series\L23c-avant`). `L20a1-v4-apres-100.json` lu pour information seulement : équipe sans ballon à moins de 10 m, tiers médian 2,87 contre 1,85 réel (+ 55 %) ; à moins de 15 m, marquage 1,35, replacement 1,09, presseur attribué 0,91, couverture 0,50, ballon libre 0,10.
- Estimation revue : **3 h 50** (au lieu de 3 h 10 ; + 40 min pour la sonde des mêlées, neuve, à valider selon DEC-185), confiance faible.

### Contrat de l'étape 1 (Fred, niveau 1, DEC-201), écrit avant la série

- **Classification :** diagnostic, mesure seule (aucun fichier de `v2engine/`). **Critère d'arrêt :** une seule série de sonde (100 matchs, PC), extension 100 à 199 seulement si l'issue est ambiguë ; règles d'issue figées ici ; pas de seconde version de la sonde après lecture ; une correction d'instrument s'écrit au ticket avant la série suivante.
- **Q-A, cause de l'excès à 10 et 15 m :** chaque défenseur (équipe sans ballon) à moins du rayon reçoit une catégorie exclusive : (i) cible = ballon ou porteur, hors pressing ; (ii) pressing attribué (presseur, couverture, 11g) ; (iii) marqueur dont l'homme est dans le rayon ; (iv) marqueur dont l'homme est hors du rayon ; (v) replacement dont la place est dans le rayon (compacité) ; (vi) replacement qui traverse (cible hors du rayon). Témoin : équipe en possession au même instant (attaquants groupés).
- **Q-B, mêlées :** au moins 3 joueurs de champ (deux équipes) à moins de 2 m du ballon en jeu, 10 Hz (`TICK_SECONDS`), épisode = pas strictement consécutifs, sans tolérance de trou ; par épisode : durée, zone (surface ou non), composition, rôle et catégorie (i)-(vi) des joueurs au-delà du porteur et de son adversaire le plus proche, porteur ou ballon libre, tacles tentés, issue. Sensibilité 1,5 m et 2,5 m (verdict identique exigé). Même définition sur le réel (SkillCorner natif 10 Hz, Metrica sous-échantillonné de 25 à 10 Hz). Biais déclaré : ballon au centre du porteur dans le moteur, devant lui dans le réel.
- **Indicateur (DEC-187) :** effet attendu, moins de mêlées et dénouées par le jeu ; indicateur, part du temps de ballon en jeu passée en mêlée, moteur contre réel. Secondaires : durées (médiane, 90e centile), catégorie du 3e joueur et suivants, tacles par épisode. Joueurs à 10 m : substitut déclaré, jamais verdict seul.
- **Validation de la sonde (DEC-185) :** empreintes identiques à `L23c-base` (100/100) ; comptes à 10, 15 et 20 m identiques au collecteur ; 10 épisodes vérifiés à la main (moteur et réel) ; au moins 100 images de mêlée sur Metrica, sinon référence déclarée limitée ; essai de 2 matchs = contrôle technique seulement. **Témoin de sensibilité :** part de mêlée plus forte dans les épisodes disputés du `L23b` que dans les non disputés (intervalle excluant 0), sinon instrument invalide.
- **Issues :**
  - **négatif** (part de mêlée du moteur dans l'intervalle réel ou en dessous ; intervalle réel = de la plus basse à la plus haute des deux sources, bootstrap par match) : clôture en mesure seule ; cause de l'excès à 10 m nommée par Q-A, dette avec porteur (marquage `L149` DEC-082, compacité du bloc ou jeu sans ballon) ; « porteur qu'on ne voit plus » : ticket d'écran ;
  - **positif** (intervalles disjoints, moteur au-dessus) : catégorie dominante des joueurs au-delà du deuxième : (i) contrat de loi de l'étape 2 restreint à la mêlée, sans plafond ni durée ; (ii) rendez-vous porte 2 (DEC-200) ; (iii) à (vi) levier non correspondant, niveau 3 ; mêlées longues avec peu de tacles tentés : cause dans le duel ou la gêne (D-43, D-48 / `L187`), dette, pas de loi d'engagement ;
  - **ambigu** (chevauchement) : une extension graines 100 à 199, puis le propriétaire tranche ; référence réelle inatteignable ou sources contradictoires : « cause non confirmée — instrument limité », sans correctif.
- **Question annoncée au propriétaire (niveau 3, en fin d'étape 1, avec les chiffres) :** le levier de la fiche (« seuls les mieux placés pour arriver vite restent engagés ») ne correspond pas à la cause mesurée à 10-15 m (marquage et replacement, cibles hors du ballon ; pressing hors phase 2, DEC-200) ; options A (L23c traite les mêlées seules, excès à 10 m en dette avec porteur ; avis de Fred) ou B (levier réécrit vers le marquage ou la compacité, lot en phase 2, contraire au report du `L149`).

### Précisions d'instrument (20/12/2026), écrites avant la série de sonde

Sonde `.scratch/v2-realisme/mesures/l23c_sonde_melees.py` (enveloppe de `match.think`, observateur ; sonde du `L23b` jouée dans le même match pour le témoin). Essai technique sur un match (graine 0) : empreinte identique à `L23b-sonde-100.json`, contrôle de fonctionnement seulement, aucune lecture de verdict.

- **Ballon en jeu, réel :** variante principale « ballon suivi » (SkillCorner et Metrica : ballon présent dans l'image) ; variante « possession connue » (SkillCorner seulement, comme au `28a`) rapportée. La variante « possession connue » écarte les images de ballon disputé, donc les mêlées : elle n'est pas retenue en principale. La variante « ballon suivi » garde des arrêts de jeu où le ballon reste suivi (biais vers le haut côté réel, déclaré). Moteur : `ball.restart` nul.
- **Intervalle réel (2 m) :** de la plus basse borne inférieure à la plus haute borne supérieure des intervalles à 95 % (bootstrap par match) des trois lignes : SkillCorner « ballon suivi », SkillCorner « possession connue », Metrica « ballon suivi ». Metrica n'a que 2 matchs : son intervalle est l'étendue des deux. **Positif** : borne basse du moteur au-dessus de la borne haute réelle. **Négatif** : borne haute du moteur au plus égale à la borne haute réelle. **Ambigu** sinon, ou si Metrica compte moins de 100 images de mêlée.
- **Échantillonnage réel :** une image par dixième de seconde (Metrica : première image de chaque dixième) ; épisode = images contiguës de la même période ; une image sans ballon coupe l'épisode.
- **Joueurs au-delà des deux premiers :** avec porteur, le porteur et l'adversaire le plus proche dans la mêlée sont écartés ; sans porteur, les deux joueurs les plus proches du ballon. Catégories (i) à (vi) pour l'équipe sans ballon, rôle de l'intention pour l'équipe avec ballon. Rayon des catégories (iii) à (vi) dans la mêlée : 2 m.
- **Duels :** la trace ne journalise pas le tacle debout manqué ; les « duels tracés » comptent tacle glissé, tacle contré, perte et duel d'épaule. Limite déclarée : « peu de tacles tentés » se lit sur ce compte.
- **Témoin :** épisode du `L23b` hors receveur désigné ; disputé si t_B (référence « tacle ») <= T_A ; « en mêlée » si une mêlée (2 m) est active sur un pas de [t0, t0 + T_A] ; écart disputés moins non disputés, intervalle à 95 % par bootstrap par match ; instrument valide si sa borne basse est au-dessus de 0. Côté réel : pas de témoin (aucun épisode `L23b` dans le suivi réel), déclaré.
- **Contrôle contre le collecteur :** moyennes des joueurs de champ à moins de 10, 15 et 20 m (sonde, une image par seconde) comparées à celles du banc `L23c-base-100.json`.

### Verdict de l'étape 1 (21/12/2026) : POSITIF

Séries (PC) : base `L23c-base-100.json` (banc, 100 matchs, 15,1 min) ; sonde `L23c-sonde-100.json` (100 matchs, 12,5 min) ; réel `L23c-reel.json` (20 matchs SkillCorner, 2 Metrica ; données téléchargées le 21/12/2026 avec l'accord du propriétaire : « Oui, télécharge les données SkillCorner et Metrica ») ; analyse `L23c-verdict.log`.

- **Validation de la sonde (DEC-185) :** empreintes identiques à `L23b-sonde-100.json` sur 100 matchs sur 100 (sonde neutre) ; contrôle contre le banc identique (4,8898 / 7,8085 / 10,8895 joueurs de champ à moins de 10 / 15 / 20 m) ; témoin valide (en mêlée : disputés 35,23 %, n = 22 327, contre non disputés 16,68 %, n = 5 954 ; écart + 18,55 pt [17,50 ; 19,57]) ; 10 épisodes vérifiés à la main (5 moteur, match 0, rejoués pas à pas : comptes à moins de 2 m, durée et issue concordants ; 5 réels, SkillCorner 1886347 : trois joueurs détectés à moins de 2 m, durées de 0,1 à 0,6 s).
- **Mêlées, part du temps en jeu :**

  | Rayon | Moteur | SkillCorner ballon suivi | SkillCorner possession connue | Metrica |
  |---|---|---|---|---|
  | 1,5 m | 3,83 % [3,76 ; 3,90] | 0,29 % [0,25 ; 0,33] | 0,33 % [0,28 ; 0,38] | 0,25 % [0,17 ; 0,34] |
  | **2 m** | **7,95 % [7,83 ; 8,07]** | 0,98 % [0,88 ; 1,09] | 1,14 % [1,00 ; 1,30] | 0,81 % [0,56 ; 1,08] |
  | 2,5 m | 13,0 % [12,82 ; 13,17] | 2,26 % [2,05 ; 2,51] | 2,66 % [2,36 ; 3,00] | 1,68 % [1,35 ; 2,04] |

  Intervalle réel à 2 m : [0,56 ; 1,30] ; Metrica 558 images de mêlée (>= 100) ; borne basse du moteur au-dessus de la borne haute réelle : **positif**, verdict identique à 1,5 et 2,5 m. Le biais déclaré (ballon au centre du porteur dans le moteur, à 0,41 m ; devant lui dans le réel, environ 1 m dans les épisodes vus à la main) ne peut pas l'expliquer : le moteur à 1,5 m (3,83 %) dépasse encore le réel à 2,5 m (3,00 % au plus). Environ huit fois le réel.
- **Épisodes (2 m) :** 506,7 par match ; durée médiane 0,5 s, 90e centile 1,6 s, maximum 14,8 s (réel SkillCorner : 0,3 s et 1,0 s) ; 5,2 % en surface ; porteur présent 73,5 % du temps de mêlée.
- **Joueurs au-delà des deux premiers :** (ii) pressing attribué 41,3 % ; attaque, tenir sa place 19,7 % ; (iv) marqueur, homme hors du rayon 12,6 % ; attaque, appel 10,4 % ; (vi) replacement qui traverse 6,3 % ; (iii) 2,4 % ; (i) ballon ou porteur 0,9 %. **Catégorie dominante : (ii).**
- **Issues :** conservé 48,4 %, passe 30,0 %, ballon libre 13,6 %, changement d'équipe 5,0 %, tir 1,2 %, faute 0,9 %, dégagement 0,8 %. Duels tracés : 0,08 par épisode ; épisodes de 1 s et plus : 13 249, dont 11 782 sans duel tracé (limite déclarée : le tacle debout manqué n'est pas journalisé). Scène vue à la main (match 0, 699,7 s) : un défenseur reste à 0,4 m du porteur pendant 0,8 s sans tacle.
- **Q-A, défenseurs à moins de 10 m (vu de l'équipe qui défend) :** tiers médian 2,87 (réel 1,85, `28a`) dont (ii) 1,30, (iii) 0,49, (iv) 0,29, (vi) 0,25, (v) 0,16, (i) 0,08 ; tiers défensif 3,00 (réel 2,77) dont (ii) 1,52 ; tiers offensif 1,78 (réel 1,31) dont (ii) 0,77. Le pressing attribué est la première catégorie dans les trois tiers ; le levier de la fiche (joueurs qui vont au ballon d'eux-mêmes, (i)) pèse 0,08 à 0,12.
- **Application des règles écrites avant la série :** positif, catégorie dominante (ii) → **rendez-vous porte 2 (DEC-200)** ; mêlées longues avec peu de duels tracés → **cause dans le duel ou la gêne (D-43, D-48 / `L187`), dette, pas de loi d'engagement**. Aucun correctif dans le `L23c` : pas d'étape 2.

### Question de niveau 3 relue par Fred avec les chiffres (21/12/2026)

Fred retire l'alternative A / B annoncée au contrat : la prémisse de B (excès à 10 m dû au marquage et au replacement) est démentie, le pressing attribué (ii) est la première catégorie dans les trois tiers et dans les mêlées. Réserve de Fred : le réel n'est pas ventilé par rôle, donc « le pressing explique l'excès » reste à diagnostiquer.

Recommandation (niveau 3, soumise au propriétaire) : aucun correctif dans le `L23c` ; excès à 10 m porté par la porte 2 (`L54`, décision binaire sur le pressing, DEC-200), repli nommé `L149` (marquage, après la calibration, DEC-082) si, à la porte 2, la même sonde montre le pressing (ii) en baisse et le total encore au-dessus du réel ; dette nouvelle D-49 (mêlées) : porte 2 pour l'engagement, `L187` pour le duel non tranché (avec D-43 et D-48), journal des tacles debout tentés posé comme condition d'instrument de la fiche `L187` à sa création (DEC-108) ; part attaquante (tenir sa place 19,7 %, appels 10,4 %) notée dans D-49 sans porteur propre. Si Fred se trompe : la décision de la porte 2 ne réduit ni l'excès ni les mêlées, qui restent visibles jusqu'au `L149`.

### Décision du propriétaire (21/12/2026, DEC-202)

« 1. Oui — L23c clos en mesure seule, aucun code moteur. […] 3. D-49 « grappes » créée avec porteur nommé : porte 2, puis L149 en repli après calibration ; rendez-vous porte 2 ; aucune dette orpheline. 4. L187 porte D-43 et D-48 ; mettre à jour la note porte 2 de L54 et nommer L149 comme repli ; inscrire la réserve : « le réel n’est pas découpé par rôle — le pressing est la piste la plus forte, pas une preuve » ; retirer l’argument « banc sans presseurs contre réel avec presseurs ». 5. La décision pressing de la porte 2 (DEC-200) reste inchangée. Si Fred se trompe : même sonde rejouée à la porte 2, puis L149 après calibration ; les grappes restent visibles jusque-là. »

- **Clôture :** mesure seule, aucun code moteur, pas d'étape 2.
- **Condition 2 du propriétaire (avant verdict), remplie avant sa réponse :** 10 épisodes vérifiés à la main (5 moteur rejoués pas à pas sur le match 0 : 1 512,1 s tir, 5 864,1 s passe après 1,7 s, 699,7 s conservé, 2 621,4 s ballon libre après tacle contré, 1 244,1 s dégagement (seuil franchi à 1 244,1 s ; l'épisode est enregistré à 1 244,0 s dans la sonde, un pas d'écart) ; 5 réels, SkillCorner 1886347 : 136,6 s, 1 113,8 s, 2 493,9 s, 200,7 s en 2e période, 1 388,7 s en 2e période) ; **référence réelle figée** : `L23c-reel.json` (sha256 `cb0b1198fd7e9240a43f91014aeaa00dbe0fd4d44f67a2cb498c28dfb39334a6`), produit par la sonde figée sur 20 matchs SkillCorner (`scripts.suivi_reel telecharger`, 21/12/2026) et 2 matchs Metrica (empreintes `METRICA_SHA256` contrôlées au téléchargement) ; sonde moteur `L23c-sonde-100.json` (sha256 `52d5d80c53ac1e4e4afc832d7b38da028cd2d3b8ba2b5a45ca5b585c89f55ead`), base `L23c-base-100.json` (sha256 `a63841c046259400b13e4b2654ed1109391589d7af2512ba3ec9717969f27807`). Aucun temps machine supplémentaire.
- **Réserve inscrite :** « le réel n’est pas découpé par rôle — le pressing est la piste la plus forte, pas une preuve ». L'argument « banc sans presseurs contre réel avec presseurs » (1,57 contre 1,85) est retiré : il comparait un moteur amputé d'une catégorie au réel total.
- **D-49 « grappes »** créée (`docs/DETTES.md`) : porteur porte 2 (`L54`), repli `L149` après la calibration ; rendez-vous porte 2 ; part « duel non tranché » relue par `L187` ; aucune dette orpheline.
- **`L187`** porte D-43 et D-48 ; journal des tacles debout tentés posé comme condition d'instrument de sa fiche.
- **Porte 2 :** note de la fiche `L54` mise à jour, `L149` nommé en repli ; décision pressing (DEC-200) inchangée. Si Fred se trompe : même sonde rejouée à la porte 2, puis `L149` après la calibration ; les grappes restent visibles jusque-là.


### Clôture, passage 1 (21/12/2026)

- Expert : `APPROVED_WITH_RESERVATIONS` (empreinte `8d3fa726`) ; QC : `VALIDÉ`.
- A1 [FOND] : la branche « le pressing attribué (ii) ne baisse pas à la porte 2 » n'a pas de suite écrite dans D-49, DEC-202 et la note du `L54` ; soumise au propriétaire.
- A2 [RÉDACTION], corrigée : la neutralité a été vérifiée contre `L23b-sonde-100.json` (mêmes graines, même moteur `bbaf9e68`) et non contre `L23c-base`, comme prévu au contrat : le banc ne stocke pas d'empreinte de match (`L23c-base-100.json` : paramètres, agrégé, valeurs par match) ; l'identité avec la base est établie par le contrôle contre le banc (4,8898 / 7,8085 / 10,8895, identique à six décimales).
- A3 [RÉDACTION], corrigée : sorties des scripts de vérification à la main archivées (`L23c-verif-main.log`, moteur, 5 épisodes du match 0, rejoués le 21/12/2026 ; `L23c-verif-main-reel.log`, SkillCorner 1886347).
- A4 et A5 (facultatifs) : à la porte 2, séparer (ii) en « presseur » et « couverture » (un couvreur à moins de 2 m du ballon est un contresens tactique) ; le biais de la variante « ballon suivi » (arrêts de jeu dans le dénominateur) pousse plutôt le réel vers le bas, sans effet sur le verdict.
- A1, réponse du propriétaire (21/12/2026) : « Je choisis a : à la porte 2, la sonde sépare presseur et couverture, la question sur l’engagement du presseur vous revient à part, et L149 ne garde que la part marquage. » Reportée dans D-49, l'amendement de DEC-202, la note de la porte 2 (`L54`) et la fiche `L149`.

### Clôture, passage 2 (21/12/2026)

- Expert : `APPROVED` (empreinte `8d3fa726`) ; A1 tranchée par le propriétaire (choix a), A2 et A3 vérifiées ; A6 et A7 (facultatifs) corrigés (date du dernier épisode moteur, ligne D-49 de `docs/NEXT_ACTIONS.md`).
