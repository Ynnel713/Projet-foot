# L184b: Déclencheurs du pressing d'équipe sur porteur : atteinte du receveur (étape 2 du `L184`, porteur de D-37 volet temps)

**Status:** livré (19/12/2026), validé expert + QC ; 2a mesurée : issue « négatif », hypothèse non confirmée, 2b non créée, clos en mesure seule (DEC-170). Historique : phase 2 (défense), à la suite du `L184` (étape 2 de ce lot), après `L184` et avant la porte 2 (`L54`) ; lot porteur du volet temps de D-37 (DEC-162, DEC-169) ; créé le 19/12/2026 à la clôture de l'étape 1 du `L184`, à partir de son résultat (règle à quatre issues écrite avant la série, issue « lancements initiaux dominants » ; avis de Fred niveau 3, décisions du propriétaire du 19/12/2026, DEC-169 ; DEC-108 point 1). **2a : diagnostic, mesure seule** (aucun fichier de `v2engine/`) ; **2b : correctif conditionnel**, seulement si 2a est positif. Ordre avec le lot de hauteur de ligne « ballon couvert » (porteur de D-36, créé à la reprise après `L184`, DEC-167) : à fixer par le propriétaire à la reprise ; la porte 2 attend les deux.

**Origine :** `L184`, étape 1 (100 matchs, PC, sonde neutre, `.scratch/v2-realisme/mesures/L184-cycle-100.log`) :
- l'équipe passe 75,6 % [75,2 ; 76,0] de son temps de défense face à un porteur dans une fenêtre de pressing, contre une borne basse réelle de 17 % (DEC-168) ;
- ce temps actif vient à 75,8 % des lancements initiaux, à 17,2 % des relances et à 7,0 % du temps mort ;
- 508 lancements par équipe et par match. Les deux déclencheurs sur porteur en ouvrent 69,7 % du temps actif : la passe en retrait d'au moins `BACKWARD_PASS_M` = 3 m (199 lancements, 40,8 %) et la réception en reculant à plus de `BACKWARD_MPS` = 0,5 m/s (164,8 lancements, 28,9 %). Ces déclencheurs ne tiennent compte ni de la position des défenseurs, ni de l'orientation du receveur, ni de la zone (`v2engine/defense.py:557-559`).

**Ce que fera le joueur (après 2b, s'il est créé) :** l'équipe ne lance plus le pressing collectif sur une passe en retrait ou une réception dos au jeu si personne ne peut arriver sur le receveur avant qu'il ne joue ou ne se retourne. À l'écran : un défenseur central qui reçoit une passe en retrait face au jeu, l'attaquant le plus proche à 30 m, ne déclenche plus rien et le bloc reste en place ; la même passe vers un receveur à portée d'un attaquant déclenche toujours.

## 2a — Diagnostic (mesure seule)

**Mesure :** sonde de `L184` étendue (`l184_sonde_cycle_pressing.py`) ; sonde neutre, empreintes identiques au `L183b` (100 sur 100) ; graines 0 à 99 ; PC ; 18 processus ; environ 14 min, délai de la tâche de fond 30 min. Pour chaque lancement « passe en retrait » ou « réception en reculant », relances comprises :
- **A. Atteinte.** Marge = temps d'arrivée du défenseur le plus rapide de l'équipe qui presse vers le receveur (`arrival_time_s`, `defense.py:257`), plus son délai de réaction (`reaction_delay_s`, `anticipation.py:36`), moins le temps que le receveur garde le ballon (observé : de la réception jusqu'à ce que le ballon quitte ses pieds ou qu'il soit dépossédé). Le lancement est atteignable si la marge est ≤ 0. Sensibilité rapportée sans délai de réaction (leçon du `L182`).
- **B. Orientation** (réception en reculant) : part des receveurs qui ne sont pas dos au jeu, par le signe du produit scalaire entre `facing` et la direction de leur but.
- **C. Information.**
  - Passes en retrait de 3 m ou plus de l'adversaire, et part qui déclenche.
  - Tiers du terrain du lancement.
  - Récupération pendant l'épisode, selon que le lancement est atteignable ou non.
  - Rayon de pression (`possession.pressure`), en information seulement.
  - Existence d'un temps de décision du porteur calculé à l'avance pour un receveur face au jeu (`cerveau.py`, `decision.py`) : oui ou non, avec fichier:ligne.

**Hypothèse écrite avant la série (DEC-108 point 3) :** la condition qui manque est l'atteinte. Au moins la moitié du temps actif ouvert par ces deux déclencheurs vient de lancements où personne ne peut atteindre le receveur avant qu'il ne joue.

**Règle de décision (seuils de lecture, jamais des constantes du moteur) :**
- **positif** (part non atteignable ≥ 50 %, intervalle par grappes entièrement au-dessus) : 2b pose la condition d'atteinte. Si B ≥ 50 %, la réception en reculant se lit en plus par l'orientation. Si aucun temps du porteur n'est calculable à l'avance pour un receveur face au jeu : retour au propriétaire avant le code ;
- **négatif** (intervalle entièrement sous 50 %) : la condition qui manque n'est pas l'atteinte (zone, hauteur, soutien). Les déclencheurs restent tels quels, D-37 est reformulée avec la mesure, retour au propriétaire, et la frontière avec `L174` est rediscutée ;
- **ambigu** (intervalle qui chevauche 50 %) : série étendue aux graines 100 à 199, puis le propriétaire tranche.

**Validité de l'instrument :** neutralité 100 sur 100 ; lancements classés ≥ 99,5 % ; temps observé du receveur défini pour ≥ 99 % des lancements, sinon on corrige la sonde. Autotest de la marge sur deux scènes construites : receveur seul à 30 m, non atteignable ; attaquant à 3 m, atteignable.

**Classification de 2a :** mesure seule. **Critère d'arrêt :** règle appliquée.

### Résultat de 2a (19/12/2026, 100 matchs, graines 0 à 99, PC, 18 processus, 12,1 min)

Sonde `.scratch/v2-realisme/mesures/l184b_sonde_atteinte.py` (sous-classe de la sonde du `L184`), journal `L184b-atteinte-100.log`, données `L184b-atteinte-100.json`.

**Validité :** empreintes identiques au `L183b` 100 sur 100 (neutre) ; lancements classés 100 % ; fenêtre reconstruite 99,999 % ; garde observée définie pour 99,934 % des lancements mesurés (48 non définis, coupés par la mi-temps ou la fin du match) ; autotest de la marge : receveur seul à 30 m + 3,48 s (non atteignable), attaquant à 3 m − 0,16 s (atteignable), garde de scène 2 s. Lectures du `L184` reproduites à l'identique (P 75,6 %, partition 75,8 / 17,2 / 7,0).

**Définition retenue du temps actif d'un lancement :** pas de T_act pendant lesquels ce lancement est le dernier de l'équipe (celui qui tient la fenêtre ouverte). Ces deux déclencheurs tiennent ainsi 76,0 % de T_act (le `L184` attribuait le temps initial à la classe du premier lancement et les relances à celle de la relance : 69,7 %).

**A. Atteinte (critère déclaré) :**

| Lecture | Part non atteignable du temps actif |
|---|---|
| **Les deux déclencheurs, délai de réaction compris** | **31,7 % [31,2 ; 32,3]** |
| Sans délai de réaction (sensibilité) | 15,0 % [14,6 ; 15,3] |
| En nombre de lancements (information) | 42,2 % [41,7 ; 42,8] |
| Passe en retrait | 33,5 % [32,8 ; 34,1] (sans réaction 16,5 %) |
| Réception en reculant | 29,7 % [29,1 ; 30,4] (sans réaction 13,2 %) |

Garde observée : médiane 1,70 s (moyenne 2,06 s) ; arrivée du plus rapide, réaction comprise : médiane 1,59 s ; marge : médiane − 0,20 s, 1er décile − 2,25 s, 9e décile + 1,44 s. Biais connu, qui renforce l'issue : un receveur atteint perd ou joue le ballon plus tôt, ce qui raccourcit sa garde observée et le classe plus souvent « non atteignable » ; la part de 31,7 % est donc plutôt surestimée.

**B. Orientation :** réception en reculant : receveur pas dos au jeu dans 85,8 % [85,4 ; 86,3] des lancements (86,0 % du temps actif) ; passe en retrait : 98,5 %. Lecture conditionnée à une issue positive : sans objet ici, gardée en information.

**C. Information :** passes en retrait de 3 m ou plus : 199,0 par équipe et par match, toutes déclenchent (100,0 %, par construction : la sonde applique la même détection que le moteur, ce n'est pas un constat indépendant) ; tiers du terrain (vu de l'équipe qui presse) : haut 12,2 % des lancements (non atteignables 38,4 %), médian 75,1 % (43,4 %), bas 12,7 % (38,8 %) ; récupération pendant la fenêtre : 15,9 % des lancements atteignables, 13,8 % des non atteignables ; pression au lancement : moyenne 0,193, receveur sous pression (moins de 5 m) dans 49,3 % ; temps de décision du receveur : **oui, calculé à l'avance** à la réception (`v2engine/match.py:1720`, `possession.reception_delay_s`, `v2engine/possession.py:494`), restant au lancement : médiane 0,77 s, corrélé à la garde observée (0,53).

**Règle appliquée :** intervalle entièrement sous 50 % : **issue « négatif »**. Hypothèse (« la condition qui manque est l'atteinte ») **non confirmée** : deux lancements sur trois (en temps actif) visent un receveur que le plus rapide atteint avant qu'il ne joue. Selon la règle : les déclencheurs restent tels quels, 2b n'est pas créée, D-37 est reformulée avec la mesure, retour au propriétaire, frontière avec `L174` rediscutée.

**Limites à reprendre au contrat du lot « ballon couvert »** (A2 de l'expert, facultatif, repris) : (a) la garde observée (médiane 1,70 s, jusqu'à ce que le ballon quitte les pieds du receveur) n'est pas son temps de décision calculé à l'avance (restant médian 0,77 s) ; (b) l'arrivée est calculée jusqu'au point exact du receveur à la réception, pas à distance d'engagement. Le contrat déclare aussi avant sa série le dénominateur et l'attribution du temps actif (dernier lancement ou partition Init/Rel) et son calcul de puissance (DEC-148).

## 2b — Correctif conditionnel (créé seulement si 2a est positif ; contrat complété au lancement)

**Non créée** (issue « négatif » de 2a, DEC-170) : le contrat ci-dessous reste pour mémoire.

**Levier :** une condition d'atteinte au lancement, dans `_watch_triggers` (une seule couche décide d'un lancement ; registre `docs/REGISTRE_COUCHES_V2.md` mis à jour). Les seuils de 3 m et 0,5 m/s restent la détection de l'événement (décision du propriétaire). La réception en reculant passe à l'orientation du receveur si B ≥ 50 %. Le contre-pressing et le contrôle raté ne sont pas touchés. Teamwork décide toujours qui suit, inchangé. Aucune durée, marge ni distance nouvelle (D-19). Aucun levier de style ni dose (DEC-131, DEC-073 ; le style reste à `L174`, qui modulera cette loi de base en phase 5).

**Attributs :** Pace, Acceleration et énergie, par `arrival_time_s` ; Anticipation, par `reaction_delay_s` (« lire tôt, déclencher plus tôt », `docs/CARTE_ATTRIBUTS_V2.md:172` ; décision du propriétaire, l'expert vérifie l'effet cumulé sur le joueur) ; Agility du receveur, par le temps de retournement (`turn_rate_rad_s`, comme `duel.py:668-671`).

**Garde-fous (binding, repris du `L184`) :**
- gardes dures : couverture du presseur et PPDA « ne baissent pas » (intervalle à 95 % de l'écart apparié pas entièrement sous 0) ; compacité dans sa bande ; batterie de 12 indicateurs et gardes des dettes (DEC-155) ;
- mécanisme : sonde rejouée, part non atteignable du temps actif ouvert par ces déclencheurs ≤ 10 % (seuil de lecture, à confirmer au contrat de 2b) ;
- témoins, jamais des cibles : buts, tirs, face-à-face, récupérations hautes, P et durée des épisodes ;
- aucune cible de minutes de pressing (DEC-168) ;
- critère d'arrêt : une garde ou une alerte de batterie échoue, ou le mécanisme n'atteint pas son seuil. Pas de seconde version : retour au propriétaire.

**Tests de 2b :**
- scènes : une passe en retrait vers un central isolé ne lance pas le pressing ; une passe vers un receveur à portée le lance ;
- attributs 99 contre 11 : Pace de l'attaquant le plus proche, Anticipation, Agility du receveur dos au jeu ;
- `test_registre_couches_v2.py` et la suite complète ;
- série appariée `bench_series --comparer --criteres` (couverture du presseur, PPDA, compacité), 100 matchs, graines 0 à 99, alerte rejouée sur 100 à 199.

**Classification de 2b :** systémique (cause : cycle de vie du pressing d'équipe) ; attend la porte 2 (`L54`).

**Hors de ce ticket :** le temps mort (7,0 % du temps actif, extinction E3, terrain repris après une passe en retrait) est remesuré après 2b et décidé à la porte 2 ; D-35 reste ouverte avec ce chiffre (décision du propriétaire du 19/12/2026).

**Blocked by :** `L184` (étape 1, livré à sa validation). **Bloque :** porte 2 (`L54`) ; `L174` (phase 5).

## Estimation

- **2a :** 2 h de travail effectif (contrat 20 min ; sonde et autotest 1 h ; lecture et règle 20 min ; clôture allégée 20 min). Confiance : moyenne. Machine à part : sonde d'environ 14 min, suite complète.
- **2b,** si elle est créée : environ 3 h 30 (code de 40 à 80 lignes, tests, série appariée, clôture). Confiance : faible. Machine : séries avant et après de 100 matchs (environ 10 min chacune), rejeu éventuel.

## Comments

- 19/12/2026, Claude (DEC-169) : créé à la clôture de l'étape 1 du `L184`. Décisions du propriétaire du 19/12/2026, sur les trois points de niveau 3 de Fred :
  - seuils : « Avis de Fred (Recommandé) » ;
  - Anticipation : « Oui, Anticipation (Recommandé) » ;
  - temps mort : « Après 2b, porte 2 (Recommandé) ».
- 19/12/2026, Claude : lancé sur demande du propriétaire (« lancer L184b : diagnostic 2a, mesure seule ») ; branche `claude/v2-realisme-staging`, `main` déjà contenue ; moteur inchangé.
- 19/12/2026, Claude (DEC-170) : issue « négatif » (31,7 % [31,2 ; 32,3] du temps actif hors d'atteinte) ; Fred, niveau 3 : clore en mesure seule, D-37 reformulée (déclencheur sur l'événement, pas sur la difficulté du receveur), volet temps porté par le lot « ballon couvert » avec l'hypothèse « ballon découvert » écrite avant sa série, frontière avec `L174` (la phase 2 décide quand, `L174` avec quelle facilité) ; décision du propriétaire du 19/12/2026 : « A. Ballon couvert (Recommandé) ».
- 19/12/2026, revue de clôture, passage 1 : expert APPROVED_WITH_RESERVATIONS ; QC VALIDÉ. A1 (RÉDACTION) : attribution du temps actif au `L184` mal décrite (ticket, libellé de la sonde) ; corrigée sans solliciter le propriétaire (DEC-148). A2 et A3 (facultatifs) repris : limites de la mesure à reprendre au contrat du lot « ballon couvert » ; « part qui déclenche 100 % » précisée « par construction ». Point à surveiller repris : D-37 présentée comme hypothèse de cause (DETTES, DEC-170, NEXT_ACTIONS). Journal régénéré par `--analyse` sur le même JSON (chiffres identiques).
- 19/12/2026, revue de clôture, passage 2 : expert APPROVED (A1 vérifiée corrigée, aucune anomalie) ; QC VALIDÉ ; clôture VALIDÉ. À surveiller au lancement du lot « ballon couvert » (expert) : dénominateur, attribution du temps actif et calcul de puissance déclarés avant la série ; D-37 (« déclencheur sur l'événement ») reste une hypothèse que ce lot teste.

## Clôture (19/12/2026)

- **Estimation (2a) :** 2 h de travail effectif. **Réel : 1 h 35 environ** (contrat et lecture du code 20 min, sonde, autotest et essai 35 min, lecture et règle 10 min, Fred et question au propriétaire 10 min, documentation 20 min) ; écart − 21 %, dans la marge. Machine : sonde 12,1 min (annoncé environ 14), essai sur 2 matchs 1,4 min, suite PC.
- **Classification :** mesure seule (aucun fichier de `v2engine/`). **Critère d'arrêt atteint :** règle appliquée (issue « négatif »), retour au propriétaire, décision DEC-170.
- **Décisions de Fred :** une, niveau 3 (suite après l'issue négative), soumise au propriétaire et validée (DEC-170).
- **Témoins (jamais une cible), moteur inchangé :** buts 5,78 et tirs 35,5 par match, identiques au `L184` par neutralité (empreintes identiques).
