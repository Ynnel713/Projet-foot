# L151: Ballon pris au contact : un seul calcul, le tacle ; la perte en conduite devient une touche lâchée

**Status:** livré (15/12/2026), validé expert + QC ; phase 0, ajouté à la fin, avant le `L141` (règle 2) ; correctif moteur.

**Origine :** `L145` (diagnostic, livré le 15/12/2026) : double modèle du ballon pris au contact confirmé ; la dépossession après une perte en conduite (`decision.lost_carry_outcome`, ballon donné au plus proche, sans attribut) fait 85 % des ballons pris au contact et ne varie pas avec le Tackling du défenseur (rapport 1,02) ; le tacle (`duel.resolve_tackle`) varie (rapport 11). Décision du propriétaire du 15/12/2026 sur Q-L145 : « A : seul le tacle (Recommandé) » (DEC-045).

**Ce que verra le spectateur :** un défenseur collé au porteur ne récupère le ballon que s'il le tacle (un bon tacleur en prend plus, un porteur puissant le garde mieux) ; quand le porteur perd le ballon par maladresse, le ballon lui échappe d'une touche trop longue et le premier joueur qui l'atteint sur le terrain le récupère ; un contournement ou un crochet raté laisse le ballon au défenseur visé.

**What to build :**
- Supprimer la branche d'attribution de `decision.lost_carry_outcome` (ballon donné au plus proche sans attribut) ; la perte sous gêne (Dribbling) reste.
- En conduite, la perte devient une touche lâchée jouée sur le terrain, avec l'allongement existant `LOOSE_TOUCH_STRETCH` (2,0, validé le 07/12/2026 pour la touche lâchée après un contact perdu ; réutilisation acceptée par le propriétaire avec l'option A) ; pendant la rotation qui précède la passe ou le tir, touche trop longue.
- Contournement ou crochet raté : ballon au défenseur visé, maîtrisé ou contré sur le même tirage (modèle du `11u`).
- Registre des couches (`docs/REGISTRE_COUCHES_V2.md`), carte des attributs et test « attribut 99 contre 11 » mis à jour ; la réserve A1 du `04b` disparaît avec la branche.

**Critères (déclarés avant la série ; sonde du `L145` rejouée, graines 0 à 99, PC) :**
- **C1** : ballons pris au contact par pas d'exposition, quintile haut contre bas du Tackling du défenseur : rapport > 1, IC disjoints ; lu sur le total et sur chaque canal séparé, ballons gagnés par le tacle d'un côté, ramassés sur une touche lâchée de l'autre (réserve A1 de l'expert du `L145`).
- **C2** : même mesure selon la Strength du porteur : rapport < 1, IC disjoints.
- **C3** : aucune attribution du ballon sans attribut ni sans jeu sur le terrain.
- **Témoins** (lus, jamais visés) : buts, tirs, face-à-face, tacles tentés et gagnés, fautes, métriques de la porte `L141`.
- Neutralité de la sonde vérifiée sur quelques matchs complets (réserve A2 de l'expert du `L145`).

**Interdit :** ajouter Tackling ou Strength à la dépossession (deux calculs) ; seuil ou marge sans attribut ni repère ; cible de volume (règle d'or).

**Classification :** systémique (deux couches, conduite et duel ; cause commune) ; attend la porte 0 (`L141`) pour fusionner. **Critère d'arrêt :** échec de C1 ou C2, ou témoin hors de sa bande sans explication : arrêt et retour au propriétaire (avis de Fred d'abord).

**Blocked by :** `L145`. **Bloque :** `L141`.

## Estimation

Contrat et lecture du code 40 min ; développement 90 ; tests (unitaires, registre, carte, test 99 contre 11) 60 ; série avant/après, sonde et rapport 50 ; clôture complète 80. **Total 5 h 20**, confiance moyenne. Au-dessus du seuil indicatif de 4 h : examiné pour découpage, non découpé (un seul mécanisme : à qui va le ballon après la perte au contact ; séparer conduite et contournement laisserait un état intermédiaire à deux règles). Temps machine, hors total : séries avant/après (2 × 10 min), sonde (environ 25 min), suite complète (environ 7 min).

## Comments
- 15/12/2026, création (session du `L145`) sur décision du propriétaire : « A : seul le tacle (Recommandé) ».

## Lancement (15/12/2026)

Sous la délégation du propriétaire du 14/12/2026 (« Enchaine les tickets assainissement de manière automatique sans me consulter. Je valide automatiquement tous les avis d'expert donc continue sans me solliciter jusqu'à ce que je te dises stop »). Branche `claude/v2-realisme-L151`, depuis la branche du `L145` (`41ea664`, dont il dépend ; aucun code moteur de plus que `main` `9353cc5`). Estimation inchangée : 5 h 20, confiance moyenne.

**Décisions de Fred (niveau 2, 15/12/2026), soumises au propriétaire avant application (restriction transitoire, DEC-020)** : d'abord en une question (« Valider (Recommandé) ») ; écart de forme relevé par le propriétaire, régularisé (« Oui, trace les trois et poursuis le L151 ») : trois décisions tracées séparément, **DEC-048** (conduite), **DEC-049** (contournement ou crochet raté), **DEC-050** (rotation) ; compte 3 sur 3, réévaluation de la restriction au rapport de fin de ticket. Remarques du propriétaire du 15/12/2026 : le multiplicateur 2,0 est à justifier (gardé comme dette, à calibrer au `L80`) ; le ballon libre doit se résoudre avec les attributs de celui qui le récupère (vérifié dans le code : interception puis contrôle au pas suivant, First Touch ; critère C-récupération ajouté) ; « nettement dominé » s'appuie sur la marge du duel existant (vérifié : part maîtrisée q², sans seuil).
- **Conduite** : la perte (tirage `dribble_lost`, Dribbling sous gêne, inchangé) allonge tout de suite la touche du pas de `conduite.LOOSE_TOUCH_STRETCH` (2,0 ; réutilisation acceptée par le propriétaire avec l'option A), jouée ensuite sur le terrain (`_touch_intercepted`) ; sans fenêtre (`OFF_BALANCE_S` est la durée d'un déséquilibre après un contact, hors de sa cause ici) ; conduite sans point : la touche suivante est lâchée, jusqu'à la décision suivante (`ball.loose_touch[porteur] = ball.next_decision_s`, échéance du jeu, pas une constante).
- **Contournement ou crochet raté** : ballon au défenseur visé, sur le même tirage que le duel (modèle du `11u`) : p = chance du geste (`take_on_probability` ou `hook_probability`, qui lisent déjà Dribbling du porteur contre Tackling du défenseur), q = 1 − p ; raté si u ≥ p ; maîtrisé si (1 − u) < q × `clean_tackle_share(q)` = q², sinon contré (déviation de la jambe du 11u, `tackle_deflection`) ; traitement commun avec le tacle gagné (une seule fonction appelée par le tacle et par le contournement raté) ; aucune lecture d'attribut, aucun tirage, aucune constante en plus.
- **Rotation** : touche longue tirée (`LONG_TOUCH_M`, `LONG_TOUCH_DEG`, inchangées), sans attribution.
- Supprimés : la branche d'attribution de `decision.lost_carry_outcome` et `DISPOSSESSION_RADIUS_M`.
- Dette : `LOOSE_TOUCH_STRETCH` 2,0 sans repère réel, à calibrer au `L80` (remarque du propriétaire du 15/12/2026).
- Signalé par Fred, sans changement ici : `LONG_TOUCH_M` et `LONG_TOUCH_DEG` « validées d'office » le 08/11/2026 sans chiffre réel (rustines possibles, à relire à la porte 0).

**Critères déclarés avant la série** (sonde `mesures/L151-sonde-canaux.py`, graines 0 à 99, PC ; tranches extrêmes en quintiles de l'exposition, IC à 95 % par rééchantillonnage des matchs, comme au `L145`) :
- **C1-tacle** : ballons gagnés par le tacle (maîtrisés et contrés) par pas d'exposition, quintile haut contre bas du Tackling du tacleur : rapport > 1, IC disjoints.
- **C2-tacle** : même mesure selon la Strength du porteur : rapport < 1, IC disjoints.
- **C1-contournement** : contournements et crochets ratés au profit du défenseur, quintile haut contre bas du Tackling du défenseur visé : rapport > 1, IC disjoints (pas de critère Strength : elle n'y joue pas, voulu) ; part maîtrisée croissante avec q (contrôle de cohérence).
- **C-conduite** : pertes effectives en conduite (touche lâchée atteinte par un adversaire), rapportées aux tirages de conduite, plus nombreuses dans le quintile bas de Dribbling du porteur que dans le haut, IC disjoints (précisé avant la série : le tirage seul lit déjà Dribbling, seule la perte effective prouve le canal).
- **C-récupération** (ajouté le 15/12/2026 sur demande du propriétaire) : parmi les touches lâchées en conduite atteintes par un adversaire, part reprise au contrôle par lui, quintile haut contre bas de ses notes de contrôle (First Touch) et de vitesse (Pace) : rapport > 1 pour au moins l'une des deux, IC disjoints ; sinon le ballon libre irait au plus proche quel que soit son niveau.
- **C3 (structure, test unitaire et journal)** : zéro perte « conduite » ou « rotation » attribuée à un adversaire ; même gagnant du contournement à graine égale.
- **Garde** : au moins 1 perte effective (touche lâchée atteinte par un adversaire) par match par le canal de conduite (sinon la perte en conduite aurait disparu au lieu d'être déplacée).
- **Témoins** (règle 4, lus, jamais visés ; `bench_series --comparer`, 100 matchs avant et après sur le PC) : buts, tirs, face-à-face, tacles tentés et gagnés, fautes, pertes de balle du porteur ; la garde du risque de passe (P1 du `L139a`) est rejouée à la porte 0.

**Critère d'arrêt :** échec d'un critère par canal, ou garde de la conduite sous 1 perte par match : arrêt et retour au propriétaire (avis de Fred d'abord) ; aucune retouche de constante pour forcer un critère.

**Classification :** systémique (cause sur deux couches, conduite et duel) ; fusion après la porte 0 (`L141`), sur GO du propriétaire.

## Résultats (15/12/2026, PC)

**Code** : `duel.gesture_outcome` (un tirage : réussi si u < p, raté maîtrisé si (1 − u) < q × `clean_tackle_share(q)`) ; `match._ball_won_at_contact` (issue commune du tacle gagné et du geste raté) ; perte en conduite : touche du pas allongée de `LOOSE_TOUCH_STRETCH` (ou `ball.loose_touch` sans point), aucune attribution ; rotation : `decision.long_touch_velocity` ; `decision.lost_carry_outcome` et `DISPOSSESSION_RADIUS_M` supprimés. Scripts `measure_v2`, `mesure_duels` et `v2_indicators` adaptés (le banc comptait les ballons contrés d'un geste raté comme tacles gagnés : séparés, indicateurs « gestes ratés »). Ligne du `L145` du registre des estimations complétée (7 colonnes au lieu de 10, test `test_analyse_estimations` en échec).

**Sonde** (`mesures/L151-sonde-100.log`, graines 0 à 99 ; neutralité vérifiée, match 0 sur 10 min, mêmes empreintes) :
- C1-tacle : rapport 3,83 (0,026 % contre 0,100 % par pas d'exposition), IC disjoints : **tenu**.
- C2-tacle : rapport 0,39, IC disjoints : **tenu**.
- C1-contournement : rapport 2,51 (19,8 % contre 49,8 % de ratés), IC disjoints : **tenu** ; part maîtrisée par tiers de q : 21,4 / 40,3 / 57,1 %, croissante.
- C-conduite : pertes effectives par tirage, rapport 0,16 (0,50 % contre 0,08 %), IC disjoints : **tenu**.
- C-récupération : **échoue** ; touche lâchée reprise au contrôle par l'adversaire qui l'atteint : 95,0 % (First Touch bas) contre 95,2 % (haut) ; Pace 100 % contre 93,5 %. L'adversaire qui atteint la touche est choisi par la géométrie seule (`match._touch_intercepted`), puis le contrôle d'un ballon lent réussit presque toujours.
- C3 : **échoue à la lettre** : 9,85 pertes « conduite » attribuées par match, toutes par la règle 19b (adversaire qui touche le ballon libre après une touche longue, `_LOST_BY`) : jeu sur le terrain, même libellé que l'ancienne dépossession ; 0 « rotation ».
- Garde : 1,55 perte effective en conduite par match (24,48 tirées) : **tenue**.

**Témoins** (`mesures/L151-comparaison.log`, 100 matchs avant et après) : pertes de balle 239 → 222 par match (− 7 %, significatif) ; tirs par équipe 19,6 → 20,7 (+ 5,5 %, significatif) ; face-à-face 13,7 → 15,1 par match (+ 10 %, significatif) ; buts 6,44 → 7,11 (IC touchant 0) ; tacles tentés (43,1 → 43,7) et fautes stables ; tacles gagnés stables selon la sonde (8,68 par match, contre 8,37 avant) : le « + 5,89 » de la comparaison est un artefact du banc d'avant sa correction (contrés des gestes ratés comptés comme tacles gagnés), réserve A3 de l'expert.

**Critère d'arrêt atteint** (C-récupération) : arrêt ; avis de Fred demandé, puis retour au propriétaire. Suite complète (avant la correction du registre) : 4 469 passés, 1 échec (registre, corrigé), 5 ignorés.

**Avis de Fred (15/12/2026, niveau 3, DEC-051 proposée)** : arrêt et retour au propriétaire ; correctif gardé sans retouche ; C-récupération mesure le contrôle d'un ballon déjà atteint, saturé comme dans la réalité, au lieu de la course jusqu'au ballon ; C3 tenu sur le fond (pertes « conduite » = règle 19b, ballon touché sur le terrain après une touche longue), libellé partagé ; mesures seules proposées : M1 (course au ballon lâché selon Pace et Acceleration), M2 (origine des pertes « conduite »), M3 (origine des tirs en plus). Options : A garder et mesurer (recommandée), B retirer, C compléter maintenant. Question Q-L151 posée au propriétaire.

## Décision Q-L151 et mesures M1 à M3 (15/12/2026)

**Décision du propriétaire du 15/12/2026 sur Q-L151** : « A : garder, mesurer (Recommandé) » (DEC-051 validée) : le correctif reste tel quel (aucune constante touchée) ; trois mesures seules (sonde `mesures/L151-sonde-mesures.py`, aucun fichier de `v2engine/`) ; C-récupération remplacé par M1 ; C3 lu par M2 ; témoins tranchés par M3 (sinon dette inscrite à la porte `L141`). Nouvelle estimation annoncée : + 1 h 15 de travail (contrat et sonde 45 min, lecture 15, documents 15), soit 6 h 35 ; temps machine en plus : sonde 100 matchs (environ 25 min).

**Critères déclarés avant la série** (graines 0 à 99, PC ; IC à 95 % par rééchantillonnage des matchs) :
- **M1 (remplace C-récupération)** : pour chaque perte tirée en conduite (touche lâchée), adversaire le plus proche au tirage, sa distance d au porteur et l'écart de vitesse Δ = moyenne (Pace, Acceleration) de l'adversaire moins celle du porteur (notes effectives) ; issue « adversaire d'abord » si un adversaire atteint la touche (`_touch_intercepted`) avant la décision suivante du porteur ; strates d < 1,5 m, 1,5 à 3 m, 3 m et plus ; quintile haut contre bas de Δ (bornes sur l'ensemble des tirages) : **tenu** si rapport > 1 avec IC disjoints dans au moins une strate (course pilotée par les attributs) ; rapport proche de 1 partout : course géométrique, nouvelle question au propriétaire, sans correctif ici. Lu aussi : toutes strates ensemble, part des touches atteintes par l'adversaire le plus proche.
- **M2 (lecture de C3)** : chaque perte « conduite » ventilée par origine : ballon touché sur le terrain après une touche longue (règle 19b, appel depuis la fonction du contact du ballon libre) : interception d'une touche (touche lâchée ou ordinaire) ou touche longue de rotation ; **tenu** si zéro perte « conduite » ne vient d'ailleurs que de ce contact sur le terrain. Référence « avant » : `L145` (dépossessions d'office : conduite 14,71, rotation 2,78 par match).
- **M3 (témoins)** : tirs (et face-à-face) des possessions qui ont survécu à une perte tirée en conduite avec un adversaire à moins de 1,5 m (portée de l'ancienne dépossession) ; chaque tir pondéré par la chance que l'ancien modèle ait arrêté la possession avant lui, 1 − Π (1 − gêne) sur ces tirages (gêne = `possession.pressure`, ancienne chance de dépossession) ; **tenu** si ces tirs estimés atteignent au moins 50 % de la hausse observée des tirs (2,18 par match, 2 × 1,09) ; lu aussi pour les face-à-face (hausse 1,35) et la part des tirages dans le tiers adverse. Sinon : alerte rejouée sur les graines 100 à 199, puis le propriétaire tranche.

**Mesures M1 à M3, graines 0 à 99** (`mesures/L151-mesures-100.log` ; neutralité vérifiée, match 0 sur 10 min, mêmes empreintes) :
- M1 : **non tenu** : « adversaire d'abord » 6,09 % [3,93 ; 8,80] (Δ ≤ − 14) contre 11,08 % [7,92 ; 14,02] (Δ ≥ 12) au contact (< 1,5 m), rapport 1,82, IC recouvrants de 0,9 point ; 1,5 à 3 m : rapport 1,03 ; 3 m et plus : 1,60 (52 tirages) ; toutes strates : 1,77, IC [3,53 ; 7,00] contre [6,67 ; 11,75]. Sens attendu, puissance faible (1,55 touche atteinte par match sur 24,48 tirées).
- M2 : **tenu** : 9,85 pertes « conduite » par match, toutes tracées par le contact du ballon libre (`_step_loose_ball`, règle 19b) après une touche longue : interception d'une touche ordinaire 7,22, rotation 1,50, touche lâchée 1,13 ; aucune autre origine.
- M3 : **tenu** : tirs estimés en plus 3,89 par match (178 % de la hausse observée, 2,18) ; face-à-face 1,33 (99 % de 1,35) ; 34 % des pertes tirées au contact dans le tiers adverse.

**Rejeu de M1 (déclaré avant, 15/12/2026)** : M1 en alerte (rapport 1,8, IC presque disjoints) : rejoué sur les graines 100 à 199, même critère, lu seul ; le cumul 0 à 199 est donné pour information, pas comme critère ; puis le propriétaire tranche.

**Rejeu de M1, graines 100 à 199** (`mesures/L151-mesures-100-199.log`) : **non tenu** : au contact, 6,80 % [4,59 ; 9,27] contre 8,40 % [5,85 ; 11,44], rapport 1,23 ; 1,5 à 3 m : 3,05 % contre 0 % ; 3 m et plus : 0,88 ; toutes strates : 1,11. Cumul 0 à 199 (information) : au contact 1,51, IC recouvrants ; toutes strates 1,43 [4,27 ; 6,89] contre [6,11 ; 9,40]. M3 rejoué : 3,60 tirs estimés en plus (165 %), 1,07 face-à-face (79 %). Lecture : la course à la touche lâchée dépend peu de la vitesse ; l'adversaire qui l'atteint est surtout celui qui se trouve sur sa trajectoire (géométrie). Conformément au critère déclaré : nouvelle question au propriétaire (Q-L151b), sans correctif dans ce ticket.

**Décision du propriétaire du 15/12/2026 sur Q-L151b** : « Clore, diagnostic en phase 0 (Recommandé) » : le `L151` se clôt avec le correctif ; M1 reste non tenu (noté) ; diagnostic `L154` (course au ballon lâché, qui l'atteint et selon quels attributs ; tacles inchangés malgré 24 dépossessions retirées) créé en fin de phase 0, avant le `L141` (Blocked by du `L141` et Comments du `L136` mis à jour).

## Rapport de fin

- **Fait** : le tacle seul prend le ballon au contact ; plus aucune attribution d'office ; issue commune du tacle gagné et du geste raté ; banc et scripts adaptés (indicateurs « gestes ratés » séparés des tacles gagnés).
- **Tests** : suite complète (PC, 15 processus, 15/12/2026) **4 471 passés, 5 ignorés** (`mesures/L151-suite.txt`) ; nouveaux tests : tirage unique du geste (même gagnant, part maîtrisée q), perte en conduite et en rotation sans attribution (conduite, rotation, perception), touche lâchée allongée, geste raté compté hors des tacles gagnés ; contrôle complet du test « attribut 99 contre 11 » (32 graines, `-m integration`) : **2 passés** en 19 min (`mesures/L151-integration-99-11.txt`) ; aucune paire nouvelle, aucune acceptation à ajouter.
- **Critères** : C1-tacle, C2-tacle, C1-contournement, C-conduite, garde, M2 (C3 sur le fond), M3 : tenus ; C-récupération (remplacé par M1, DEC-051) et M1 : non tenus (deux séries), suite au `L154`.
- **Déterminisme** : la sonde ne change pas le match (empreintes identiques avec et sans elle, deux sondes) ; séries reproductibles par graine.
- **Points à vérifier à l'écran** : défenseur collé au porteur qui ne récupère qu'en taclant ; touche lâchée qui roule devant le porteur ; geste raté où le défenseur repart avec le ballon ou le contre.
- **Décisions de Fred** : DEC-048, DEC-049, DEC-050 (niveau 2, soumises au propriétaire avant application, validées) ; DEC-051 (niveau 3, validée, option A). Restriction DEC-020 : compte 3 sur 3, réévaluation due au propriétaire.
- **Dettes** : `LOOSE_TOUCH_STRETCH` 2,0 sans repère (à calibrer au `L80`) ; `LONG_TOUCH_M`, `LONG_TOUCH_DEG` « validées d'office » (à relire à la porte 0).
- **Durée** : estimée 5 h 20, réestimée 6 h 35 après la décision Q-L151 (mesures M1 à M3) ; réelle environ 6 h 50 (+ 28 % sur l'estimation initiale, + 4 % sur la réestimation) ; cause : critère d'arrêt atteint, avis de Fred, deux questions au propriétaire, sonde et rejeu de M1. Temps machine à part : séries avant et après (2 × 12 min), sonde des canaux (22 min), sonde M1 à M3 et rejeu (2 × 21 min), suite complète (2 × 6 min 20), contrôle 99 contre 11.

## Comments
- 15/12/2026, implémentation ; critère d'arrêt atteint (C-récupération), avis de Fred niveau 3 (DEC-051), décisions du propriétaire Q-L151 « A : garder, mesurer (Recommandé) » et Q-L151b « Clore, diagnostic en phase 0 (Recommandé) ».
- 15/12/2026, clôture, passage 1 : expert **APPROVED_WITH_RESERVATIONS** ; QC **VALIDÉ** ; décision de clôture : VALIDÉ (réserves acceptées).
  - A1 [réserve] : un contournement ou crochet raté peut donner le ballon à un défenseur au sol ou déséquilibré (le tacle l'exclut) ; correctif local proposé (déséquilibrés ajoutés aux battus transmis à la décision, match.py:1183), sous condition d'une mesure de fréquence : **acceptée** sous la délégation du propriétaire du 14/12/2026 (« Enchaine les tickets assainissement de manière automatique sans me consulter. Je valide automatiquement tous les avis d'expert donc continue sans me solliciter jusqu'à ce que je te dises stop ») ; mesure inscrite au `L154`.
  - A2 (facultatif, fait) : ligne en double du `L151` retirée de `docs/PLAN_V2.md`. A3 (facultatif, fait) : « tacles stables » cité depuis la sonde (artefact du banc nommé). A4 (facultatif, non fait) : test de scène d'un geste raté par `_step_ball`.
- 15/12/2026, après la clôture : réévaluation de la restriction DEC-020 (compte 3 sur 3) ; décision du propriétaire : « Oui, garde la soumission préalable pour 3 décisions » (compte remis à 0 sur 3, DECISION_LOG).
