# 15e: Seconds ballons après un duel aérien

**Chantier :** `v2-realisme` (audit de réalisme du 05/11/2026, `spec.md`). **Priorité :** P2 (beaucoup d'actions naissent du ballon qui retombe). **Catégorie :** placement.

**Constat vérifié :** voir 15a ; aucun placement pour le second ballon.

**What to build:** Les joueurs non sélectionnés (15a) se placent autour de la zone probable de retombée ; un ballon dévié par le duel part selon la déviation physique (05d).

**Attributs :** aucun

**Note du 27/11/2026** : le placement des joueurs non retenus par le 15a pour le second ballon est fait ici, pas au 15a (décision du propriétaire, découpage du 15a).

**Blocked by:** 15a (Qui attaque la trajectoire aérienne, par le `15a2`); 05d (Déviation du ballon au contact d'un corps).

**Bloque :** 15f.

**Décisions du propriétaire (29/11/2026, avant le code, par délégation : « Considère que je valide automatiquement toutes tes recommandations ainsi que tous les conseils d'experts. Allez dans le sens d'un réalisme optimal »)** :

| Constante | Valeur | Source |
|---|---|---|
| Quand | au lancement d'un ballon aérien que les deux équipes attaquent (au moins un retenu de chaque côté au 15a2) | conception |
| Qui | par équipe, le joueur de champ le plus proche de la zone, ni retenu, ni receveur, ni passeur, ni gardien, à 25 m au plus (`SECOND_BALL_MAX_RUN_M`) ; rôle « second ballon », il court vers la zone (intensité de l'attaque aérienne), tenu jusqu'au premier contact | conception |
| Zone de retombée probable | 10 m en deçà du point du duel (milieu des deux premiers points d'attaque), côté passeur (`SECOND_BALL_BACK_M`) : la tête du défenseur renvoie le ballon d'où il vient | non trouvé (consigne d'entraînement courante : milieux à 8-12 m du duel, ordre de grandeur) |
| Ballon dévié par le duel | le gagnant ne joue pas toujours un ballon propre : dévié avec la chance 0,5 × serrage, serrage = 1 − \|2p − 1\| (50 % à 50/50, 25 % à 75/25, 10 % à 90/10, `duel.AERIAL_DEFLECTION_MAX`) ; déviation physique du 05d (`possession.deflect`, corps de rayon 0,41 m, `CONTROL_RADIUS_M`, flux DUEL), vitesse verticale renvoyée vers le haut avec la même restitution 0,4 ; ballon libre ; Heading n'y entre pas | part réelle des duels qui finissent en ballon dévié : non trouvée |
| Second ballon gagné (mesure) | premier contrôle réussi dans les 6 s après le duel : équipe du gagnant, du perdant, ou personne ; et par un joueur envoyé | conception |

**Réestimation annoncée avant le code (29/11/2026)** : 2 h 30 (série de 50 matchs et documentation, sous-estimées aux 15a1-15c).

**Status:** livré (29/11/2026), validé expert + QC (réserve A2 du passage 1 et réserve A1 du passage 2 acceptées par délégation du propriétaire, « Considère que je valide automatiquement toutes tes recommandations ainsi que tous les conseils d'experts », renvoyées au 15f)

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 15 min |
| Développement | 40 min |
| Tests unitaires et comportementaux | 25 min |
| Intégration et vérifications | 20 min |
| **Total (travail effectif)** | **1 h 40** |

Confiance : moyenne. Hypothèses : zone de retombée estimée par la direction du duel.
Temps machine, non compté : suite complète (environ 40 min).

## Tests

- **Unitaires (scène contrôlée) :** duel au milieu : un joueur de chaque équipe dans la zone de retombée

## Acceptance criteria

- [x] Constantes produit et chiffres réels (sourcés ou « non trouvé ») validés par le propriétaire avant le code
- [x] Seconds ballons gagnés rapportés
- [x] Durée réelle relevée, comparée à l'estimation et expliquée si l'écart dépasse 30 % (rapport de clôture et `docs/agents/suivi-estimations.md`)
- [x] Déterminisme à graine fixée : mêmes empreintes sur deux exécutions
- [x] Suite V2 verte ; V1 inchangée ; compte de la suite complète comparé à l'attendu de `CLAUDE.md`

## Comments

**29/11/2026, implémentation.**

*Code* : `anticipation.second_ball_point` (10 m en deçà du point du duel, côté passeur, ramené dans le terrain) et `second_ball_player` (le plus proche, hors exclus, à 25 m au plus) ; `match._select_aerial` : quand les deux équipes ont au moins un retenu (15a2), point du duel = milieu des deux premiers points d'attaque, un joueur par équipe dans `ball.second_ball` (oublié au premier contact, `_end_aerial_selection`), tracé dans `AerialSelectionEvent.second_ball` ; `cerveau` : rôle `SECOND_BALLON` (après l'attaque aérienne), action « se placer au second ballon » vers la zone, intensité par défaut comme l'attaque aérienne. Déviation : `duel.aerial_deflection_probability` (0,5 × serrage) et `deflected_in_duel` (flux DUEL) ; chance du dernier duel tranché gardée dans `ball.aerial_duel_probability` (jusqu'au rebond, comme les battus) ; au contact du gagnant à la tranche tête, `match._deflect_in_duel` au lieu de `_play_header` : `possession.deflect` (05d) sur la tête du gagnant, vitesse verticale renvoyée vers le haut × 0,4, ballon libre, le dévieur ne le rejoue pas pendant 0,5 s ; tracé `HeaderEvent` (`tete.DEVIEE`), au journal comme un contrôle raté précisé « tête déviée dans le duel ». Indicateurs : joueurs envoyés par match, seconds ballons (premier contrôle réussi dans les 6 s) par l'équipe du gagnant, du perdant, personne, et par un joueur envoyé ; part des têtes déviées.

*Rayon* : aucun attribut lu (ticket « Attributs : aucun ») ; la déviation ne lit pas Heading (test).

*Tests* : `tests/test_v2_seconds_ballons.py`, 8 tests : zone en deçà du duel ; un joueur non retenu de chaque équipe envoyé, le plus proche, rôle et cible ; pas de second ballon sans adversaire retenu ; **duel au milieu (scène complète jusqu'au premier contact) : un joueur de chaque équipe à moins de 6 m de la zone de retombée** ; courbe de déviation (50 / 25 / 10 %, symétrique) ; duel à 50/50 dévié 38 à 62 % du temps à Heading 99 comme à 11, ballon libre, renvoyé vers le haut, jamais plus vite qu'à l'arrivée ; indicateur ; déterminisme. `tests/test_v2_tete.py` (15c) : la déviation y est neutralisée par une fixture (les tests du 15c mesurent la tête jouée).

*Série de 50 matchs* (graines 0 à 49, `bench_series 50 --processus 3`) ; avant = `15c-apres` (code `b496775`) ; série du passage 1 (`15e-apres1`, comparaison `15e-comparaison1.txt`) ; chiffres ci-dessous : passage 1, puis corrigés après A1 (voir plus bas).

| Indicateur (par match) | Avant | Après |
|---|---|---|
| Joueurs envoyés au second ballon | — | **38,0** (deux par ballon disputé) |
| Têtes jouées | 8,3 (remises 83 %, dégagements 16 %) | 8,4 (remises 53 %, dégagements 17 %, **déviées 30 %**) |
| **Seconds ballons** (premier contrôle dans les 6 s après le duel) | — | équipe du gagnant **37 %**, du perdant **49 %**, personne 14 % ; par un joueur envoyé 6 % |
| Contacts francs | | + 14 (significatif) |
| Distance au-dessus de 19,8 km/h, MC et MOC | | + 57 m par joueur (significatif) |
| Duels aériens, buts, tirs, passes, possession, touches, corners | | dans le bruit |

170 des 2 995 indicateurs (5,7 %) hors de l'intervalle à 95 %, l'ordre du hasard. Écarts expliqués :
- **contacts francs + 14, sprints des milieux + 57 m** : deux joueurs de plus convergent vers chaque zone de retombée ;
- **remises 83 → 53 %** : 30 % des têtes disputées sont déviées (serrage moyen des duels : chance du plus haut 66 %).

*Constats* (pas de changement ce ticket) :
- le second ballon va plus souvent à l'équipe du perdant (49 %) qu'à celle du gagnant (37 %) ; repère réel non trouvé. Hypothèse, non vérifiée : la remise de la tête (15c) vise le coéquipier le plus avancé, souvent coupé ou disputé, et le dégagement du défenseur gagnant part à plat et loin (réserve A1 du 15c, au 15d) ; à reprendre au 15d et au 15f ;
- un joueur envoyé ne récupère lui-même le ballon que dans 6 % des duels : la zone fixe (10 m côté passeur) ne couvre qu'une partie des retombées ; la direction réelle des seconds ballons est à mesurer au 15f.

*Déterminisme* (passage 1) : empreintes complètes (`15e-empreinte.py`, graines 0 et 1) identiques sur deux exécutions : `c880223cc2c45dda`, `230b18569e2fc958` (`15e-empreintes1-1.txt`, `-2.txt`). V1 : aucun fichier touché.

*Suite complète* : **3 706 passés, 0 échoué, 0 ignoré, 14 désélectionnés** (18 min) : 3 698 attendus après le 15c + 8. `CLAUDE.md` : compte attendu mis à jour (3 706).

*Durée* : estimée 1 h 40, réestimée 2 h 30 (annoncée) ; réelle environ 1 h 50, non chronométrée (horloge de la session hors attentes machine) : analyse 20 min, développement 40 min, tests 25 min, intégration 25 min. − 27 % sur la réestimation (sous 30 %), + 10 % sur l'estimation initiale. Temps machine hors total : une série de 50 matchs, les tests V2, une suite complète, empreintes.

**Points à vérifier à l'écran** : sur une relance longue disputée, un milieu de chaque équipe se place une dizaine de mètres en deçà du duel ; certaines têtes au contact partent de travers, en cloche courte.

**29/11/2026, clôture (passage 1)** : expert `APPROVED_WITH_RESERVATIONS` (A1 ballon dévié reparti du sol au lieu de la hauteur de la tête, `_ground` avant `_deflect_in_duel` ; A2 zone « côté passeur » appliquée aux corners et centres ; A3 registre des estimations et plan non mis à jour ; facultatifs A4 comparaison stricte de l'indicateur, A5 fixture mal placée) ; QC `VALIDÉ`. Pas de clôture journalisée : conseils de l'expert suivis (délégation du propriétaire du 29/11/2026 : « Considère que je valide automatiquement toutes tes recommandations ainsi que tous les conseils d'experts. Allez dans le sens d'un réalisme optimal »).

**29/11/2026, corrections** :
- A1 corrigée (correctif local recommandé par l'expert) : `_deflect_in_duel` reçoit la hauteur du contact et pose `ball.z` à cette hauteur, vitesse verticale vers le haut inchangée ; test : après une déviation, bas du ballon au-dessus de l'épaule du dévieur (en échec sans la correction : z = 0).
- A2 acceptée, renvoyée au 15f (recommandation de l'expert) : zone à l'entrée de la surface sur un centre ou un coup de pied arrêté.
- A3 : ligne ajoutée au registre des estimations, `docs/PLAN_V2.md` mis à jour.
- A4 notée au 15f (interprétation) ; A5 : fixture déplacée après les constantes.

*Série de contrôle après A1* (`15e-apres`, 50 matchs ; comparaisons `15e-comparaison.txt` contre le 15c, `15e-comparaison-a1.txt` contre le passage 1) :

| Indicateur (par match) | 15c | 15e passage 1 | 15e après A1 |
|---|---|---|---|
| Joueurs envoyés au second ballon | — | 38,0 | **34,7** |
| Têtes déviées (part des têtes jouées) | — | 30 % | **31 %** |
| Seconds ballons : équipe du gagnant / du perdant / personne | — | 37 / 49 / 14 % | **35 / 50 / 15 %** |
| Récupérés par un joueur envoyé | — | 6 % | **9 %** |
| Contacts francs | | + 14 (significatif) | + 9 (bruit) |
| Distance au-dessus de 19,8 km/h, MC | | + 57 m | + 57 m (significatif) |
| Buts, tirs, duels, passes longues, possession, touches, corners | | bruit | bruit |

198 des 2 992 indicateurs (6,6 %) hors de l'intervalle à 95 % contre le 15c, un peu au-dessus de l'ordre du hasard (5 %), surtout des indicateurs de course et de contacts liés aux joueurs envoyés. **Hypothèse de l'expert réfutée** : le ballon dévié reparti du sol n'expliquait pas que le second ballon aille plus souvent à l'équipe du perdant (35 / 50 % après la correction) ; la cause reste à chercher au 15d (remise vers le coéquipier le plus avancé, dégagement à plat, réserve A1 du 15c) et au 15f (direction des retombées).

*Déterminisme* (après A1) : empreintes identiques sur deux exécutions : `c880223cc2c45dda`, `e4fbf8d9f0091b5a` (`15e-empreintes-1.txt`, `-2.txt`) ; la graine 0 ne change pas (pas de déviation qui compte sur ce match), la graine 1 change.

*Suite complète* (après A1) : **3 706 passés, 0 échoué, 0 ignoré, 14 désélectionnés** (18 min).

*Durée* : + 20 min pour les corrections (A1, A3, A5, documentation), soit environ 2 h 10 réelles contre 2 h 30 réestimées (− 13 %) ; temps machine en plus : une série, une suite complète, empreintes.

**29/11/2026, clôture (passage 2)** : expert `APPROVED_WITH_RESERVATIONS` (A1 du passage 1 corrigée et testée) ; QC `VALIDÉ` ; clôture journalisée `VALIDÉ`.
- A1 [réserve, nouvelle] : le battu du duel est libéré dès la déviation (`_ground` vide `ball.aerial_beaten` avant `_deflect_in_duel`) et peut rejouer le ballon dévié au pas suivant, contre la règle du 15b ; biais de 7,5 points au plus sur la part « équipe du perdant » ; correctif recommandé : rétablir les battus dans `_deflect_in_duel` ; à traiter au 15f, avant son analyse du second ballon (conseil de l'expert suivi).
- A2 [facultatif] : documentation (registre, plan) hors de la liste revue : suivi documentaire, commité avec le ticket.
- Réserves acceptées par le propriétaire (délégation du 29/11/2026, dans cette conversation : « Considère que je valide automatiquement toutes tes recommandations ainsi que tous les conseils d'experts »).

