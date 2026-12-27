# L100b: Face-à-face : fermeture d'angle et volume de blocage du gardien

**Lot créé le 09/12/2026**, par découpage du `L100` (cahier des charges du propriétaire et sa revue, 09/12/2026). Le gardien « prend un maximum de place pour gêner l'attaquant ».

**Ce qui existe déjà, lu dans le code (09/12/2026) :** placement sur la bissectrice et avancée en face-à-face (`03b`, `03e`, `L35`) ; portée du gardien sur un tir (réaction, portée debout, plongeon : `shooting.keeper_profile`, `03b1`, `03d`) ; hauteur visée du tir (`L33`, livré).

**What to build :**

1. **Fermeture d'angle** : Positioning et Anticipation déterminent la réduction d'angle offerte au tireur, avec un effet direct sur la précision du tir (`L33`).
2. **Volume de blocage 3D** : largeur x hauteur x allonge du gardien avancé, selon la hauteur du tir (`L33`) ; un tir bas et un tir haut ne rencontrent pas le même volume.
3. **Le tir à angle fermé est fortement pénalisé** : c'est de là que doit émerger la feinte (`L100c`), pas d'une règle.

**Attributs, par rôle :**

| Rôle | Attributs |
|---|---|
| angle fermé | Positioning, Anticipation |
| volume de blocage | Jumping Reach, Agility |
| hauteur du tir rencontrée | `L33` (lien explicite) |

Le `L100a1` donne Aerial Reach et Agility à l'allonge du plongeon dans les pieds : aligner les deux lots à cette vérification (remarque A3 de l'expert, 09/12/2026). Vérifier le double comptage avec `keeper_profile` (Reflexes, Agility déjà dans la portée sur un tir) : `docs/CARTE_ATTRIBUTS_V2.md`.

**Constantes :** à figer dans ce ticket après la série du `L100a1`, **avant le code et avant le `L106`** (qui les mesure).

**Blocked by :** `L100a1`, `L33` (livré : hauteur du tir).

**Lien :** `L106`, `L100c`.

**Bloque :** `L100c`.

**Status:** livré (27/12/2026), validé expert + QC

## Analyse avant tout code (27/12/2026, moteur `8868a8da`)

Calculs hors match : tireur neutre seul, gardien à 65 partout, arrêté sur la bissectrice ; chance de but par la loi du moteur (`shooting.physical_shot_chance`).

| Tireur, axe | place du face-à-face | placement normal |
|---|---|---|
| 8 m | 2,0 m : 0,383 | 1,5 m : 0,410 |
| 11 m | 2,75 m : 0,349 | 1,5 m : 0,384 |
| 14 m | 3,5 m : 0,275 | 1,96 m : 0,238 |
| 16 m | 4,0 m : 0,190 | 2,43 m : 0,161 |
| 20 m | 5,0 m : 0,067 | 3,36 m : 0,048 |

- Existe déjà : avance sur la bissectrice, tir pénalisé par l'angle couvert (même loi pour décider et résoudre).
- Positioning n'est pas lu en face-à-face (`placement_error` : état `placement` seulement ; choix écrit du `L35c`). À 14 m, 60 → 85 : aucun effet.
- Hauteur : mains réputées à 2,87 m dès la frappe, avant la réaction ; même portée en largeur au sol et sous la barre. Touche tous les tirs.
- En match (`L100a1-banc-100.json`, 100 matchs, cloud) : 2,01 tirs en face-à-face par match, tireur à 14,5 m, gardien à 5,3 m de sa ligne (2,0 m d'écart à la profondeur visée, en valeur absolue).

### Avis de Fred (27/12/2026, niveau 3, confiance moyenne) : soumis au propriétaire

- Un face-à-face dure environ 0,56 s (calcul à la main, non mesuré) : le gardien parcourt environ 0,5 m à petits pas, il en faudrait 1,6 à 2. Changer la place visée ne se verrait presque pas.
- Rejetés : place tirée de la chance de but (elle le colle à sa ligne à 16-18 m), volume 3D maintenant (tous les arrêts à recaler avant `L80`), allure relevée (constante sans repère).
- Recommandé : mesure M1, 300 matchs, jeu inchangé ; au plus, garder en face-à-face l'erreur de placement déjà tirée ; place et volume en une dette (porteurs proposés : `L100c`, `v2-attributs-restants/03a`). Aucune constante neuve.
- **Q1**, place : écart signé et cas utiles par match (place atteignable à 1 m ou plus, chance réduite d'au moins 0,05). Intervalle sous 0,5 : dette ; au-dessus de 1 : retour au propriétaire ; entre : propriétaire.
- **Q2**, Positioning : part de l'erreur encore présente au tir. Intervalle au-dessus de 0,5 : aucun code ; en dessous : correctif ; entre : dette.
- **Q3**, hauteur : arrêts en plongeon au-dessus de l'épaule, par match ; dimensionne la dette, aucun code.
- Attendu par Fred : Q1 sous 0,5, Q2 au-dessus de 0,5 (confiance faible), donc probablement aucun code.
- Aussi à trancher : la carte donne « fermer l'angle » à One on Ones, cette fiche à Positioning et Anticipation (avis de Fred : Positioning).

### Mesure M1 : protocole et seuils, écrits avant la série (27/12/2026)

- **Classification** (si correctif) : systémique ; fusion après la porte 3, sur GO du propriétaire. **Critère d'arrêt** : un seul correctif au plus, soumis au propriétaire avant le code ; retiré au premier critère manqué, sans seconde version.
- **Base** : 2,01 tirs en face-à-face par match (100 matchs, cloud).
- **Série** : jeu inchangé, 300 matchs, graines 5 000 à 5 299 (neuves, hors réserve), GitHub Actions, moteur `3ef2a32aca0b7703…`. Sonde `mesures/l100b_sonde.py`, contrôles `mesures/l100b_controle.py` (relevé `mesures/L100b-controle.log`). Intervalles à 95 % par tirage des matchs (4 000). Valide seulement si 8 matchs sur 8 ont la même empreinte avec et sans sonde.
- **Tir en face-à-face** : définition de la frappe (`shooting.one_on_one`), dévissés compris. **Durée** : du premier instant du gardien en face-à-face devant ce porteur jusqu'au tir, coupures comprises tant qu'aucun autre joueur n'a eu le ballon ; 0 s'il n'y était pas encore.
- **Q1**, cas utiles par match (place atteignable à 1 m ou plus de la vraie, chance de but réduite d'au moins 0,05 ; grille de 0,5 m) : intervalle entier sous 0,5 : dette ; entier au-dessus de 1 : retour à Fred et au propriétaire ; sinon : propriétaire. La borne est **optimiste** : elle suppose que le gardien connaît d'avance le lieu et l'instant du tir, et qu'il arrive arrêté. Un « sous 0,5 » est donc solide ; un « au-dessus » ne l'est pas.
- **Q2**, pente de l'écart de côté réel sur l'erreur de placement de côté gardée en mémoire, sur tous ces tirs : intervalle entier au-dessus de 0,5 : aucun code ; entier en dessous : correctif à soumettre ; sinon : aucun code, dette. Témoin sans verdict : la même pente sur les autres tirs à 25 m ou moins. Lue aussi à part, sans verdict : le gardien en face-à-face sans coupure depuis 0,5 s ou plus.
- **Q3**, arrêts en plongeon avec le bas du ballon au-dessus de l'épaule (0,818 × taille), tous tirs, par match : intervalle entier sous 1 : dette ordinaire ; sinon : signalée en tête à la porte 3. Aucun code.
- **Lecture valide** seulement si chaque écart avec la base (100 matchs) reste dans le bruit des deux séries, à 99 % : tirs en face-à-face par match 2,01 ± 0,5 ; tireur à 14,5 ± 1,3 m ; gardien à 5,3 ± 0,9 m de sa ligne ; écart de profondeur 2,0 ± 0,9 m.
- **Précision attendue** (calcul grossier) : Q1 environ ± 0,1 par match (comptage, 300 matchs) ; Q2 environ ± 0,3 (600 tirs, écart de côté d'environ 1,2 m autour de la pente, erreur de côté d'environ 0,35 m) ; Q3 environ ± 0,1 par match.
- **Relecture de sonde** (`simulafoot-test-advisor`, 27/12/2026) : À CORRIGER ; chemin de la série, fenêtre de Q1 coupée au moindre pas hors de l'état, Q3 sans contrôle : corrigés, relus et levés ; règle de lecture valide récrite avec les tolérances de la relecture. SÉRIE POSSIBLE.
- Les seuils sont de Fred (seuils de lecture, pas des repères réels). Tout le reste du relevé est descriptif.
- **Suite** (DEC-108) : Q1 et Q2 négatifs : clôture en dette ; Q2 sous 0,5 : correctif sans constante neuve soumis au propriétaire ; ambigu : propriétaire, sans seconde série d'office.

### Mesure M1 : résultat (27/12/2026, cloud, GitHub, 300 matchs, graines 5 000 à 5 299, moteur `3ef2a32aca0b7703…`)

Relevé : `mesures/L100b-m1-cloud.log` et `.json`. Lecture valide : 8 empreintes sur 8 égales ; base retrouvée (2,20 tirs par match, tireur à 14,4 m, gardien à 5,4 m de sa ligne, écart 2,2 m).

| Question | Résultat | Lecture écrite avant |
|---|---|---|
| Q1, cas utiles par match | **1,22** [1,10 ; 1,34] | retour à Fred et au propriétaire |
| Q2, part de l'erreur de Positioning encore là | 0,54 [0,26 ; 0,80] | aucun code, dette |
| Q3, arrêts en plongeon au-dessus de l'épaule, par match | 0,89 [0,78 ; 1,000] | signalée en tête à la porte 3 (borne à 1, pas sous 1) |

- **Prémisse de Fred démentie** : un épisode dure bien 0,60 s en moyenne, mais ceux qui finissent par un tir laissent 1,09 s (médiane 0,80 ; plus de 1 s : 40 %).
- Chance de but au tir : 0,288 à la vraie place, 0,118 à la meilleure place atteignable (borne optimiste : lieu et instant du tir connus d'avance).
- Descriptif, non déclaré avant la série : au tir, le gardien est à plus de 1 m au-delà de la profondeur visée dans 205 tirs sur 659 (9,5 m de sa ligne pour 3,5 m visés, chance de but 0,434) ; sur 365 cas utiles, la meilleure place est plus près de sa ligne dans 216 et plus sortie dans 149 (d'au moins 0,5 m : 203 et 135) ; 0,86 par match à plus de 2 m du tireur. Les chiffres sur ces 205 tirs et ceux de M2a sont calculés après coup depuis `L100b-m1-cloud.json` (champ « tirs lus »), aucun script livré ne les produit ; recalculés et confirmés le 27/12/2026.

### Second avis de Fred (27/12/2026, niveau 3, confiance moyenne) : soumis au propriétaire

- **M2a** (données de M1, après coup) : sur les 205 tirs où il est trop sorti, 61 avec le gardien déjà dépassé (chance de but 0,655), 144 encore devant le tireur (0,340 ; 6,0 m de sa ligne en médiane, tireur à 15,2 m).
- **Cause lue dans le code** : `gardien.face_intensity` ne lit que la distance au porteur (16 m ou moins : petits pas), jamais la distance à sa place ; en placement, il court puis ne ralentit qu'à 1,5 m de sa place. Mal placé, il est donc plus lent devant un attaquant seul que devant un attaquant gêné.
- **Loi proposée** : en face-à-face, allure et erreur de placement (Positioning) de l'état `placement` ; profondeur visée inchangée. Aucune constante neuve, deux retirées (`FACE_INTENSITY`, `FACE_SET_DISTANCE_M`). S'écarte de la lecture écrite de Q2 (ambigu : aucun code) : à accepter par le propriétaire.
- **Avant tout code, M2** (300 matchs, graines neuves, jeu inchangé) : origine du gardien haut (au sol, sortie, avait le ballon, placement en retard ; au sol dans plus de 50 % des cas : dette) ; puis loi rejouée en ombre, sans connaître le tir (loi actuelle retrouvée à 0,1 m près dans 95 % des cas, sinon sonde refusée). On code seulement si la place finale change de 1 m ou plus dans plus d'un face-à-face par match **et** si la chance de but baisse ; l'inverse : dette ; sinon : propriétaire.
- Limite de M1 relevée par Fred : la sonde ignorait le temps au sol après un plongeon raté ; une partie des cas utiles peut être fausse.
- Profondeur visée, attaque du ballon et hauteur : une dette.

### Mesure M2 : protocole et seuils, écrits avant la série (27/12/2026)

- **Décision du propriétaire** (27/12/2026, session d'origine, vérifiée dans sa transcription) : « vérifie le L100b d'abord ». Le correctif n'est pas autorisé d'avance : même favorable, M2 lui revient avant tout code.
- **Série** : jeu inchangé, 300 matchs, graines 5 300 à 5 599 (neuves, hors réserve), GitHub Actions, moteur `3ef2a32aca0b7703…`. Sonde `mesures/l100b_ombre.py`, contrôles `mesures/l100b_ombre_controle.py` (relevé `mesures/L100b-ombre-controle.log`). Intervalles à 95 % par tirage des matchs (4 000).
- **Valide seulement si** : 8 empreintes sur 8 égales avec et sans sonde ; l'ombre de la loi actuelle à 0,1 m ou moins de la vraie place dans au moins 95 % des fins de fenêtre, et, compté à part, dans au moins 95 % des tirs suivis (tirs seuls en défaut : G illisible, V et origine gardés, retour au propriétaire ; fenêtres en défaut : sonde refusée) ; base de M1 retrouvée à 99 % (bruit des deux séries) : 2,20 ± 0,32 tirs en face-à-face par match, tireur à 14,4 ± 0,7 m, gardien à 5,4 ± 0,6 m de sa ligne.
- **Origine** : tirs en face-à-face où il est à plus de 1 m au-delà de la profondeur visée ; cause = ce qui s'est passé depuis le dernier instant où, debout et sans tir en vol, il était à 1,5 m ou moins de sa place demandée, dans l'ordre : au sol, sortie, avait le ballon, placement en retard ; à part : à sa place demandée. Part « au sol » dont l'intervalle est entier au-dessus de 50 % : dette, pas de code ; sinon l'ombre décide.
- **Ombre** : deux gardiens rejoués depuis le premier instant du face-à-face, sur le vrai ballon, sans connaître le tir, immobiles au sol. **V** : fenêtres par match où la place finale change de 1 m ou plus. **G** : chance de but au tir, loi proposée moins loi actuelle, élan et temps au sol compris, contres non compris.
  - V entier au-dessus de 1 **et** G entier sous 0 : correctif proposé au propriétaire ;
  - V entier sous 1 **ou** G entier au-dessus de 0 : dette ;
  - sinon : propriétaire, avec les chiffres, sans seconde série d'office.
- **Précision attendue** (essai de 2 matchs et calcul grossier) : V environ ± 0,15 par match ; G environ ± 0,02 par tir ; part au sol environ ± 7 points (200 tirs).
- **Contrôle de sonde** (DEC-260), premier passage : `À CORRIGER` (« au sol » effacé parce que la cible du gardien au sol est sa propre position ; contrôle des tirs noyé dans celui des fenêtres). Corrigé ; second passage, avant l'envoi de la série : `SÉRIE POSSIBLE`.
- **Limites** : l'attaquant ne réagit pas à l'ombre, et ses tirs ont été décidés face au vrai gardien (G peut en être biaisé) ; l'ombre ne subit aucun contact ; l'erreur de placement est celle en mémoire (aucun nouveau tirage) ; pas de décalage vers le premier poteau en face-à-face. Scène à la main, gardien dans l'axe à 9 m, tireur à 14 m : revenir **augmente** la chance de but (0,099 → 0,225) ; G peut donc être défavorable.
- Descriptif, sans verdict : G selon que le gardien est trop sorti devant le tireur, dépassé, ou non ; part de gardiens arrêtés au tir.

### Mesure M2 : résultat (27/12/2026, cloud GitHub, 300 matchs, graines 5 300 à 5 599)

Relevés `mesures/L100b-m2-cloud.{json,log}`. Série valide : empreintes 8 sur 8, ombre admise (fenêtres 97,4 %, tirs 98,6 %), base retrouvée (2,25 tirs par match, tireur à 14,3 m, gardien à 5,5 m).

| Question | Résultat | Lecture |
|---|---|---|
| Origine : part « au sol » (seuil de dette : entière au-dessus de 50 %) | 20 % [15 ; 25] | l'ombre décide |
| V : fenêtres par match où la place change de 1 m ou plus (seuil 1) | 1,64 [1,50 ; 1,79] | au-dessus |
| G : chance de but, loi proposée moins actuelle, par tir suivi (seuil 0) | - 0,052 [- 0,064 ; - 0,040] (0,285 → 0,233) | sous 0 |

**Lecture selon les seuils : correctif proposé au propriétaire, aucun code avant son accord.**

- Autres origines : il avait le ballon ou jouait une passe 38 % [31 ; 45], placement en retard 32 % [26 ; 39], place visée qui vient de changer 7 %, ballon mort ou autre 3 %, sortie 0,5 %.
- G selon la situation (descriptif) : trop sorti devant le tireur - 0,093 [- 0,119 ; - 0,068] (141 tirs) ; trop sorti et dépassé - 0,224 [- 0,300 ; - 0,155] (64 tirs) ; les autres - 0,011 [- 0,018 ; - 0,006] (419 tirs).
- Contrepartie : gardien arrêté au tir 97 % → 68 % [64 ; 72] (au-dessus du critère d'arrêt de 50 %).
- Sur les tirs suivis (2,08 par match), - 0,052 par tir fait au plus environ 0,11 but de moins par match, contres et réaction de l'attaquant non compris : ordre de grandeur, pas une prévision. Tirs dont la place du gardien change de 1 m ou plus : 0,42 par match [0,35 ; 0,51].

### Troisième avis de Fred, après M2 (27/12/2026, niveau 3 : soumis au propriétaire, sans réponse à ce jour)

- **Loi maintenue telle que M2 l'a rejouée** : en face-à-face, allure et erreur de placement (Positioning) du placement, aucune constante neuve.
- **G en partie flatté** : environ 45 % du gain vient des 64 tirs où le gardien est déjà dépassé, or l'arrêt ne lit pas l'orientation du corps (il pourrait arrêter dos au ballon). Sans eux, environ - 0,03 par tir. Limite à inscrire en dette.
- **Erreur de Positioning en face-à-face** : à garder, comme exception écrite à la règle de Q2 (« ambigu : aucun code ») ; si le propriétaire refuse, l'ombre est rejouée avec l'allure seule avant tout code.
- **« Fermer l'angle »** : Positioning (être à la bonne place) ; One on Ones reste au duel, pour ne pas compter deux fois sur le même tir. Carte des attributs à modifier : propriétaire.
- **Critères d'arrêt après code** (300 avant, 300 après, même machine) : écart à la profondeur visée retiré (bruit trop fort), simple témoin ; remplaçant : vitesse moyenne du gardien debout, en face-à-face, à plus de 1,5 m de sa place, hausse établie ; gardien arrêté au tir plus de 50 % ; pente de Positioning sans baisse établie (garde faible, ± 0,27) ; One on Ones visible ; passages d'un seul pas sans hausse établie ; tirs et buts en bande. À part : buts et arrêts du gardien déjà dépassé.
- La baisse des buts (au plus 0,11 par match) sera invisible dans le bruit.

### Reprise dans un nouveau fil (27/12/2026)

- **Si le propriétaire accepte** : changer l'état `FACE_A_FACE` de `cerveau._keeper` (allure et erreur de placement de l'état `PLACEMENT`, profondeur visée inchangée), retirer `FACE_INTENSITY` et `FACE_SET_DISTANCE_M` de `gardien.py` ; adapter `tests/test_v2engine_gardien.py` (lignes 325 à 327 et 567 à 569) ; scène gardien à 9 m, porteur à 14 m ; registre des couches, carte des attributs, registre des constantes ; puis série 300 avant et 300 après sur les mêmes graines, neuves, critères du troisième avis.
- **S'il refuse** : dette unique (allure, profondeur visée, attaque du ballon, hauteur de Q3), clôture sans code, `docs/CAL_01_PROTOCOLE.md` (lignes 83 et 104) à mettre à jour. S'il refuse seulement l'erreur de placement : ombre rejouée avec l'allure seule, avant tout code.
- À trancher au contrat : le tireur voit-il l'erreur de placement en face-à-face ? Aujourd'hui il lit le gardien sans son erreur, en placement seulement (`ball.keeper_misplaced`, `gardien.as_read_by_shooter`) ; l'ombre ne le dit pas.
- Classification : systémique ; fusion après la porte 3.

## Contrat du correctif (27/12/2026, écrit avant le code)

**Accord du propriétaire** (27/12/2026, session `session_0133RSMZQij8NYKywPeG4uoX`, vérifié dans sa transcription ; vaut pour le `L100b` seulement) : « oui aux trois, ouvre la session dans projet-foot », en réponse à : (1) coder la correction ; (2) garder l'effet de Positioning en face-à-face, par exception à la règle de Q2 écrite avant M1 (« ambigu : aucun code ») ; (3) rattacher « fermer l'angle » à Positioning, pas à One on Ones.

- **Loi** : en face-à-face, allure du placement (pleine allure ; petits pas quand le porteur arme et que le gardien est à `SET_RADIUS_M` ou moins de sa place) et erreur de placement (Positioning) ; profondeur visée inchangée. Aucune constante neuve ; `FACE_INTENSITY` et `FACE_SET_DISTANCE_M` retirées.
- **Classification** : systémique ; fusion après la porte 3, sur GO du propriétaire.
- **Critère d'arrêt** : un seul des critères 1 à 5 manqué : correctif retiré en entier, sans seconde version.
- **Effet attendu à l'écran** : le gardien loin de sa place y court quand un attaquant arrive seul, au lieu de marcher.

**Réponse du propriétaire (27/12/2026, cette session) : A**, et les trois précisions de lecture ci-dessous acceptées : « non, et j'accepte les trois précisions. Par contre si l'attaquant ignore un but ouvert ce sera un défaut a corriger dans une optique de réalisme poussé ». Dette D-114, à corriger ; DEC-308.

**Question posée (quatrième avis de Fred, niveau 3, confiance moyenne) : le porteur voit-il l'erreur de placement en face-à-face ?**
- **A, conseillée** : non, comme en placement (`keeper_misplaced` rempli aussi en face-à-face) ; la frappe se joue sur la vraie place. Lecture continue entre les deux états ; Positioning compté une fois. Change aussi la décision du porteur, qui lit aujourd'hui la vraie place en face-à-face.
- **B** : oui. Il tirerait plus, sans viser le côté ouvert : le côté est tiré à pile ou face, sans lire le gardien (`shooting._aimed`, vérifié). Positioning compterait deux fois (nombre de tirs et issue).
- Limite de A, déjà vraie en placement : l'erreur entière (1,9 m au plus) est retirée même si le gardien est encore en route ; témoin T2 et dette.
- Dettes inscrites : D-114 (le tireur ne lit ni le décalage du gardien, ni le côté ouvert), D-115 (gardien dépassé qui arrête dos au ballon).

**Série** : 300 matchs avant (`af7e5581`), 300 après, mêmes graines 5 600 à 5 899 (neuves), GitHub Actions, même sonde sur les deux moteurs, 8 témoins sans sonde par moteur. Intervalles à 95 % par tirage des graines (4 000), les deux matchs d'une graine ensemble, moyennes et pentes recalculées sur tous les événements. Écart = après − avant.

| # | Mesure | Manqué si | Rôle |
|---|---|---|---|
| 1 | Vitesse moyenne du gardien debout, en face-à-face, à plus de 1,5 m de sa place sans erreur | borne basse de l'écart ≤ 0 | arrêt |
| 2 | Part des tirs en face-à-face avec le gardien sous 1,5 m/s, moteur d'après | borne basse de la part ≤ 50 % | arrêt |
| 3 | Pente de l'écart de côté réel sur l'erreur de côté en mémoire (calcul de M1) | borne haute de l'écart de pente < 0 | arrêt |
| 4 | One on Ones (réécrit avant la série, voir contrôle de sonde) : E = chance de but contre un gardien à 60 moins contre le même à 85, moyenne sur tous les tirs en face-à-face ; R = E après / E avant − 1 | intervalle de R entier sous − 15 % ; à cheval sur − 15 % : propriétaire ; entier au-dessus : tenu | arrêt |
| 5 | Passages d'un seul pas X-Y-X entre placement et face-à-face, même porteur, sans ballon mort, par match | borne basse de l'écart > 0 | arrêt |
| 6 | `tirs par équipe`, `buts par match` (banc) | hausse au-delà de max(5 % ; 1,96·SE appariée) : alerte, rejeu sur les graines 100 à 199, puis propriétaire | garde |

- (4) : sonde refusée si la vraie note ne redonne pas le profil et l'arrêt du tir joué. (3) est une garde faible (environ ± 0,4) ; l'effet de Positioning est prouvé par le test unitaire.
- **Précisions de Fred par rapport à son troisième avis**, acceptées par le propriétaire : « plus de 50 % » se lit sur l'intervalle entier (plus strict) ; tirs et buts deviennent une alerte rejouée et non un retrait d'office ; seule une hausse alerte.
- Témoins sans verdict : tirs en face-à-face et part des décisions qui sont un tir (T1) ; écart entre place lue et vraie place (T2) ; vitesse vers sa place (T3) ; écart à la profondeur visée (T4) ; buts et arrêts du gardien dépassé (T5) ; bascules d'allure par épisode (T6). Batterie, `ECRAN-01` et gardes des dettes selon leurs règles.

**Sonde** : `mesures/l100b_apres.py` (relais de `l100b_sonde.py`). **Batterie, `ECRAN-01`, gardes** : `l100a1_trois_releves.py`, graines 0 à 99, moteur d'après ; « avant » : relevés `L100a1-*-100` (même moteur `3ef2a32a…`, cloud).

**Contrôle de sonde (DEC-260), premier passage (27/12/2026) : À CORRIGER.** Bloquant : critère 4. L'ancienne mesure, (part arrêtée à 85 − à 60) / moyenne des deux, sous 15 % = manqué, baissait dès que le gardien, mieux placé, arrêtait plus aux deux notes : un bon correctif pouvait être retiré.
- **Réécrit par Fred (niveau 1, 27/12/2026, avant toute série)** : règle du tableau ; 15 % est le seuil « visible » d'`ATT-02`, appliqué à une perte (convention du projet). Signalé au propriétaire avant le lancement. Précision mesurée sur les 659 tirs de M1 (tireur et gardien neutres, gardien à l'arrêt) : dispersion 1,31 fois la moyenne, R à ± 14 points sans aucun effet : « à cheval » près d'une fois sur deux ; il revient alors au propriétaire.
- Repris avec lui : empreintes des deux moteurs exigées à la lecture ; penaltys exclus des tirs (définition du banc) ; gardien au sol hors des bascules (T6) ; choix en une touche hors de T1 et T2.
- **Second passage** : critère 4 et envoi admis ; un point à corriger, SÉRIE POSSIBLE sans troisième passage une fois fait : arrondi d'instant qui pouvait refuser à tort la sonde (gardien au sol). Corrigé avec T6, contrôles et essai de 10 min relancés : bons.
- **Validation** : ancien moteur, 4 matchs entiers (graines 5 300 à 5 303), empreintes et tirs identiques à M2 ; essai de 10 min sur les deux moteurs, empreintes égales avec et sans sonde ; cas à la main (`L100b-apres-controle.log`), chaque critère peut être tenu et manqué.
- **Précision attendue** : (1) large, plus de 10 pas lus par match ; (2) ± 4 points autour de 68 % ; (3) ± 0,4 ; (5) événement rare, environ 1 en 4 matchs à la validation : garde faible, et presque insensible au correctif (l'état ne dépend pas de l'allure) ; un tremblement d'allure se lirait dans T6.
- **« Avant » valable seulement si** il redonne M1 et M2 dans le bruit à 99 % : 2,20 ± 0,32 tirs en face-à-face par match, tireur à 14,4 ± 0,7 m, gardien à 5,4 ± 0,6 m de sa ligne ; arrêté au tir environ 95 à 97 %.
- **(2)** : le verdict se lit sur tous les tirs, gardiens au sol compris (arrêtés par construction) ; la part hors gardiens au sol est rapportée, et signalée au propriétaire si elle passe sous 50 %.
- **(1)** : la place de référence est sans erreur ; un gardien posé près de sa place erronée peut compter comme loin et lent, ce qui joue contre le correctif.

**Critères d'acceptation**
- [x] Scène : gardien à 9 m, porteur à 14 m : il court vers sa place, puis se pose
- [x] Positioning 11 contre 99 en face-à-face : écart à la place plus grand à 11 ; sans note : aucune erreur
- [x] Lecture du porteur conforme à la réponse du propriétaire ; pas de saut au passage placement / face-à-face (si A)
- [x] Critères 1 à 5 tenus, 6 sans alerte ou tranché
- [x] Déterminisme ; suite complète passée ; registre des couches, carte des attributs, registre des constantes à jour

**Estimation (reste, à partir du 27/12/2026)** : analyse et contrat 30 min, développement 25 min, tests 25 min, sonde et vérifications 40 min, total 2 h, confiance moyenne ; machine à part : suite 25 min, série environ 1 h 10 (600 matchs, d'après 300 matchs en 35 min), en partie en parallèle du reste.

## Résultats (27/12/2026, cloud)

**Série** : GitHub, 300 matchs par moteur, graines 5 600 à 5 899, run 52132958616 ; moteurs `3ef2a32a…` et `fe2e6d66…`, empreintes vérifiées ; 8 témoins sans sonde sur 8 égaux pour chaque moteur. « Avant » valable : 2,20 tirs en face-à-face par match, tireur à 14,3 m, gardien à 5,4 m de sa ligne, arrêté au tir 95 %. Relevé : `mesures/L100b-comparaison.log`.

| # | Avant | Après | Écart [IC 95 %] | Lecture |
|---|---|---|---|---|
| 1. vitesse du gardien loin de sa place (m/s) | 1,71 | 3,15 | + 1,45 [+ 1,35 ; + 1,54] | tenu |
| 2. gardien arrêté au tir | 95,0 % | 67,3 % [63,4 ; 71,1] | − 27,8 points | tenu (plus de 50 %) ; hors gardiens au sol 66,5 % [62,6 ; 70,4] |
| 3. pente de Positioning | 0,35 | 0,78 | + 0,43 [+ 0,09 ; + 0,77] | tenu |
| 4. One on Ones, R | | | + 20 % [+ 4 ; + 39] | tenu (seuil − 15 %) ; 0 arrêt ou profil non retrouvé sur 361 et 344 tirs |
| 5. passages d'un seul pas par match | 0,71 | 0,69 | − 0,02 [− 0,14 ; + 0,11] | tenu (garde faible) |
| 6. tirs par équipe | 16,04 | 15,94 | − 0,10, bande 0,80 | dans la bande |
| 6. buts par match | 5,90 | 5,98 | + 0,08, bande 0,34 | dans la bande |

- **Critère 4, ancienne version** (remplacée avant la série ; réserve A1 de l'expert) : (part arrêtée à 85 − à 60) / moyenne des deux, sous 15 % = manqué. Recalculée sur la série : 11,6 % avant, **14,6 % après** : elle aurait été manquée de peu, et le correctif retiré. Le moteur d'avant la manquait déjà, et de plus loin : elle ne jugeait pas le correctif.
- **Témoins, sans verdict** : chance de but au tir en face-à-face 0,292 → 0,242 (− 0,049 [− 0,072 ; − 0,027]), proche de l'ombre M2 (− 0,052) ; part arrêtée des tirs jugés 46 → 54 % (+ 8 points [+ 1 ; + 16]) ; buts en face-à-face 0,62 → 0,52 par match, **non établi** (− 0,11 [− 0,22 ; + 0,01]) ; écart à la profondeur visée 2,25 → 1,75 m (T4) ; vitesse vers sa place 1,30 → 2,60 m/s (T3).
- **Gardien dépassé (T5)** : tirs 0,23 → 0,12 par match, buts 0,14 → 0,07 (− 0,08 [− 0,13 ; − 0,02]). La baisse des buts se concentre donc surtout là ; captés et repoussés dans ce cas ne montent pas (0,007 → 0,007 par match) : l'arrêt dos au ballon (D-115) ne l'explique pas.
- **Contreparties** : l'attaquant tire un peu moins (part de ses décisions 38,0 → 34,5 %, T1, − 3,5 points [− 6,4 ; − 0,7]) ; il décide sur une place du gardien fausse de 0,46 m en moyenne, contre 0,06 (T2, voulu, D-114) ; bascules d'allure par épisode 0,14 → 0,33 (T6, hausse établie, environ 5 par match). Une course suivie d'une pose compte pour une bascule ; la part due à un vrai va-et-vient n'est pas mesurée : à regarder à l'écran.
- **Buts du match** : aucun effet lisible, comme annoncé.

**Contrôles habituels, 100 matchs, graines 0 à 99, contre le moteur d'avant** : batterie 12 indicateurs sur 12 verts (`L100b-batterie.log`) ; `ECRAN-01` : course inutile 1 521 → 1 535 m, attaquant seul 20,0 → 20,0 %, dans la bande (`L100b-ecran.log`) ; trois gardes des dettes dans leur bande (`L100b-gardes.log`).

**Suite complète** (cloud, 29 min 56, `L100b-suite.txt`) : 5 344 passés, 1 échec, `test_gardes_dettes.py::test_current_series_matches_the_engine` (la série courante du registre était celle de l'ancien moteur). Registre mis à jour avec la série du nouveau moteur, fichiers de tests concernés rejoués : 79 passés, 0 échec. Soit 5 345 tests bons, code du moteur inchangé entre les deux.

**Déterminisme** : 8 matchs sur 8 rejoués à l'identique pour chaque moteur (témoins de la série).

**Non vérifié** : rendu à l'écran d'un face-à-face, à regarder par le propriétaire.

**Reste en dette** : D-114 (tireur qui ne voit ni le décalage du gardien ni le côté ouvert), D-115 (arrêt dos au ballon), D-116 (place visée, volume et hauteur, dont Q3 à lire en tête à la porte 3).

**Durée** : estimée 2 h de travail effectif (reste, depuis le contrat) ; réelle environ 1 h, clôture comprise (horloge de la session, confiance faible) ; écart − 50 % : code court, déjà décrit par l'ombre de M2, et écriture plus rapide que prévu. Machine, à part : suite 30 min, série environ 40 min (1 h 10 prévues). Les mesures M1 et M2, faites avant le contrat, ne sont pas comptées.

## Estimation

**Périmé (27/12/2026)** : estimation et critères ci-dessous datent de la création du lot (géométrie 3D, 100 matchs, PC). En vigueur : « Troisième avis de Fred » et « Reprise » ci-dessus ; reste, si le code est accepté : environ 3 h, temps machine compris.

| Poste | Durée |
|---|---|
| Analyse | 30 min |
| Développement | 1 h 15 |
| Tests | 30 min |
| Intégration et vérifications | 40 min |
| **Total** | **2 h 55** |

Confiance : faible (géométrie 3D à brancher sur le tir existant). Temps machine à part : série avant/après de 100 matchs, suite complète.

## Acceptance criteria (périmés, voir Estimation ; à réécrire au contrat avant le code)

- [ ] Constantes figées dans le ticket avant le code
- [ ] Scène : même tir, gardien avancé bien placé contre mal placé : précision et chance de but plus faibles face au bien placé ; tir bas et tir haut face au même gardien : volumes différents
- [ ] En match (100 matchs, PC, avant/après) : les 8 métriques du `L106` ; conversion dans les repères ; buts dans le bruit ou écart expliqué
- [ ] Déterminisme ; suite complète passée

## Comments

- **27/12/2026, premier passage.** Expert : `APPROVED_WITH_RESERVATIONS`. Contrôle qualité : `VALIDÉ`.
  - A1 [FOND] : critère 4 réécrit avant la série ; l'ancienne version aurait été manquée de peu (14,6 % pour 15 %). Chiffres inscrits aux Résultats ; **acceptée par le propriétaire le 27/12/2026** : « j'accepte la réserve, garde la correction ».
  - Facultatif : commentaire inexact de `gardien.py` (lignes 134 à 136) et intitulé d'un test, à reprendre au prochain ticket qui touche ces fichiers.
  - Contrôle qualité, non bloquant : gardien au sol lu à une place décalée (ajouté à D-114) ; appel de `in_area` non testé (depuis le `L35c`) ; `l100b_ombre.py` ne tourne que sur le moteur d'avant.
  - Décision de clôture : `VALIDÉ` (27/12/2026). Fusion après la porte 3, sur GO du propriétaire.
