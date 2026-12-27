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

**Status:** en cours (27/12/2026), **attend la réponse du propriétaire** (troisième avis de Fred), aucun code moteur ; mesures M1 (« mesure le L100b d'abord ») et M2 (« vérifie le L100b d'abord ») faites, citations du 27/12/2026, session d'origine, vérifiées dans sa transcription ; lancé par lui le 27/12/2026 : « classe le L200 en dette et lance le L100b » (session d'origine, vérifié dans sa transcription)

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

