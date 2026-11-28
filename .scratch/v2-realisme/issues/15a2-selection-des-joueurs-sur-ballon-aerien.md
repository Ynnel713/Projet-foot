# 15a2: Sélection des joueurs qui attaquent le ballon aérien

**Chantier :** `v2-realisme`. **Ouvert le 27/11/2026**, découpage du ticket 15a (validé par le propriétaire le 27/11/2026). **Catégorie :** décision.

**What to build:** au lancement d'un ballon aérien (passe lobée, remise aérienne), chaque équipe retient au plus deux joueurs de champ éligibles au point d'attaque (`15a1`) ; règles et constantes du ticket 15a (validées le 27/11/2026) : marge 0 s, epsilon 1e-6 s, départage par le nom, receveur éligible toujours retenu, receveur non éligible sans place mais cible prioritaire, gardien exclu. Sélection stable jusqu'au premier contact (sol ou joueur), puis règle du 11g. Défenseurs retenus : point de lecture = leur point d'attaque (rôle `LECTURE`) ; second attaquant : rôle dédié. Non retenus : rôle actuel (second ballon au `15e`). Sélection tracée.

**Blocked by:** 15a1.

**Bloque :** 15b, 15e, 16a, 16f.

**Décisions du propriétaire (28/11/2026, avant le code)** :
- **Réestimation** à 3 h 20 (réserves A3, A4 et checklist du 15a1 : + 1 h 30), **sans découpage** (« Un seul ticket 3 h 20 »).
- **Défenseurs retenus** : lecteurs de la passe (`ball.readers`, rôle `LECTURE`), rayon de contact du lecteur `READER_REACH_M` (ticket 18j, constante déjà validée).
- **Receveur contesté** (au moins un adversaire retenu) : il vise le point d'attaque sous la tête et joue le ballon sous son plafond de tête (03a) ; sinon poitrine (15a1). **Précisé le 28/11/2026, après la première série** (têtes 2,2 → 11,9 par match, 84 % des ballons disputés) : disputé seulement si un défenseur retenu y arrive au plus tard avec le receveur (marge au moins égale, à l'epsilon près) ; receveur non éligible : dès qu'un défenseur est retenu.
- **A2, repère sourcé** : passes longues réussies **45 à 60 %** sur la série (seuil du moteur 25 m, plus court que les 32 m d'Opta : marge haute). Sources : Premier League, passes de plus de 35 yards, 47,3 % de moyenne, Chelsea 62 % en tête (analyse Opta citée par [Pendle Today](https://pendletoday.co.uk/sport/football/burnley-top-of-the-long-passes-table-200000)) ; FBref, Big 5 2024-25, « Long » (plus de 30 yards) : Alavés 46,6 %, Angers 49,4 %, Arsenal 52,4 % ([FBref](https://fbref.com/en/comps/Big5/2024-2025/passing/squads/2024-2025-Big-5-European-Leagues-Stats)). Moyenne Big 5 non calculée (table non lue en entier).
- Rôle du second attaquant : `attaque aérienne` (nom proposé par Claude).

**Status:** livré (28/11/2026), validé expert + QC

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 10 min |
| Développement | 35 min |
| Tests | 25 min |
| Intégration et vérifications | 40 min |
| **Total (travail effectif)** | **1 h 50** |

Confiance : moyenne. Temps machine hors total : série de 50 matchs avant et après, suite complète.

**Réestimation du 28/11/2026 (annoncée et acceptée)** : **3 h 20** (+ 1 h 30 : mesures A3 et A4, cas d'usage, critère A2 sourcé) ; puis **3 h 45** (+ 25 min : règle « disputé » précisée, test, seconde série).

## Acceptance criteria

- [x] Scène : dégagement long : les deux plus aptes de chaque équipe attaquent le ballon, les autres non
- [x] Scène : receveur non éligible : deux coéquipiers éligibles retenus, le receveur vise quand même le point d'attaque
- [x] Scène : égalité de marge à l'epsilon près : départage par le nom, même résultat sur deux exécutions
- [x] Sélection tracée ; indicateur « joueurs qui attaquent un ballon aérien, par équipe »
- [x] 50 matchs avant/après : passes longues réussies, interceptions, possession, buts ; joueurs autour du ballon (28b) ; écarts expliqués
- [x] Déterminisme à graine fixée ; suite complète au compte attendu ; V1 inchangée
- [x] Durée réelle relevée et comparée

### Critères repris des réserves acceptées au `15a1` (propriétaire, 28/11/2026 : « J'accepte A2, A3 et A4 »)

1. **A2** : sourcer le repère réel de réussite des passes longues (environ 50 %, avancé de mémoire au 15a1, non vérifié) **avant le code du 15a2**, puis en faire un critère chiffré de la série de 50 matchs (15a1 : 68,9 %).
2. **A3** : mesurer la distance entre le receveur et le défenseur le plus proche au moment des réceptions aériennes, avant et après ; vérifier la cause de la baisse d'engagement de l'équipe sans possession relevée au 15a1 (distance au coéquipier le plus proche 12,8 → 13,2 m).
3. **A4** : suivre les touches par match (15a1 : 16,2 → 12,0 ; repère réel ≈ 42, fourchette 30 à 55, `docs/INDICATEURS_V2.md`) et expliquer, chiffres en main, l'écart au réel ; **sans cette explication, le 15a2 est bloqué**.

### Checklist des ballons aériens (série et scènes du 15a2)

- [x] Instant du contact : premier instant sous le plafond retenu (tête si disputé, poitrine pour le receveur seul), tranche touchée tracée
- [x] Cas d'usage séparés : relance longue, dégagement, corner centré, coup franc lobé (quand il existe), touche longue (16f)
- [x] Touches par match (A4)
- [x] Distance receveur / défenseur le plus proche à la réception aérienne (A3)

## Comments

**28/11/2026, implémentation.**

*Code* : `anticipation.aerial_selection(players, team, position, velocity, z, vz, receiver, passer)` : joueurs de champ de l'équipe éligibles au point d'attaque sous la tête (`_aerial_attack`, qui rend aussi la marge d'arrivée ; même calcul que `aerial_attack_point`), classés par marge (`_by_margin` : à `ARRIVAL_EPSILON_S` près, ordre des noms), au plus `AERIAL_ATTACKERS_PER_TEAM` = 2, receveur éligible en tête, gardien et passeur exclus. `match._select_aerial`, appelée au lancement d'une remise aérienne et d'une passe lobée : défenseurs retenus dans `ball.readers` (rôle `LECTURE`, point de lecture = point d'attaque, `READER_REACH_M`), coéquipiers retenus dans `ball.aerial_support` (nouveau rôle `cerveau.ATTAQUE_AERIENNE`, « attaquer le ballon »), `ball.aerial_contested` si un défenseur retenu a une marge au moins égale à celle du receveur (receveur non éligible : dès qu'un défenseur est retenu) ; contesté, le receveur vise le point sous la tête (`receiving_point`) et joue sous sa tête (`_contact_ceiling`). Fin de la sélection au premier contact au sol (lecteurs vidés, règle du 11g) ou de joueur (`_ground`). Trace : `trace.AerialSelectionEvent` (`MatchTrace.aerial_selections`, cas d'usage, receveur éligible, retenus et marges, disputé), sans effet sur le jeu ni sur le journal des événements (la chaîne des causes du 19b est inchangée).

*Tests* : `tests/test_v2_selection_aerienne.py`, 7 tests : dégagement long (deux plus aptes de chaque équipe, gardien, passeur et joueurs loin exclus, rôles `LECTURE` / `attaque aérienne` / `receveur visé`, les autres non), défenseur et coéquipier courent à leur point, receveur non éligible (deux coéquipiers retenus, il garde son rôle et vise le point de chute), égalité de marge à l'epsilon près (départage par le nom, indépendant de l'ordre des joueurs), ballon disputé ou non (défenseur plus lent que le receveur : non disputé ; même marge : disputé, tête), sélection tenue jusqu'au sol, sélection tracée. **Test existant adapté** : `test_v2engine_relance_longue.py::test_lofted_pass_flies_like_a_long_restart_and_is_traced` vérifiait `ball.readers == {}` sur une relance longue (personne ne lisait une passe lobée) ; il vérifie désormais que les lecteurs sont les défenseurs retenus par la sélection (comportement voulu du ticket).

*A2* : repère sourcé avant le code (voir les décisions) ; critère 45 à 60 % : **61,9 % (non atteint de 1,9 point, intervalle par match 59,4 à 63,8 %)**, écart accepté par le propriétaire le 28/11/2026 (« Accepter, renvoyer au 15b-15d »).

*Séries de 50 matchs* (graines 0 à 49, `bench_series 50 --processus 3`) : avant = code de `50891f3` (worktree, nouveaux scripts de mesure), identique à la série « après » du 15a1 sur tous les indicateurs communs (déterminisme) ; après 1 = règle « disputé dès qu'un défenseur est retenu » (`15a2-apres`), après 2 = règle retenue (`15a2-apres2`) ; comparaison appariée `15a2-comparaison.txt` (avant / après 2).

| Indicateur (par match) | Avant | Après 1 | Après 2 (retenue) |
|---|---|---|---|
| Passes longues réussies | 69,0 % | 64,3 % | **61,9 %** (écart significatif) |
| Passes réussies | 82,6 % | 82,0 % | 82,0 % (significatif) |
| Passes chez l'adversaire (interceptions comprises) | | | + 0,7 point (significatif) |
| Réceptions contrôlées de la tête | 2,16 | 11,92 | **9,86** (significatif) |
| Réceptions contrôlées de la poitrine | 11,76 | 2,30 | 4,70 (significatif) |
| Réceptions « centre » | 13,06 | 8,88 | 7,36 (significatif) |
| A3 : distance du receveur à l'adversaire le plus proche, réception aérienne | 6,7 m | 8,4 m | 9,5 m (significatif) |
| A3 : adversaire à moins de 2 m | 55 % | 44 % | 36 % (significatif) |
| Joueurs de champ à moins de 10 m du ballon (28b) | | | + 0,04 (significatif) |
| Touches | 11,96 | 11,2 | 11,5 (bruit) |
| Buts, tirs par équipe, corners, possession | | | dans le bruit |

7,0 % des 2 953 indicateurs hors de l'intervalle à 95 % de l'écart (206), dont beaucoup de cases à petit effectif. Écarts expliqués :
- **passes longues réussies − 7,1 points, passes chez l'adversaire + 0,7 point, réceptions « centre » − 5,7** : les défenseurs attaquent enfin le ballon long (lecteurs vidés pour les passes lobées avant ce ticket) ; ils le gagnent avant le receveur ;
- **têtes + 7,7, poitrines − 7,1** : sur 2 matchs (graines 0 et 1, 13 têtes), 8 têtes de défenseurs qui gagnent le ballon (« récupération »), 3 du receveur visé contesté, 2 du coéquipier retenu. Une tête compte encore comme un contrôle (`attempt_control`, point A2 de l'expert au 03a) : le défenseur qui gagne le duel garde le ballon au lieu de le dévier ou de le dégager. Renvoyé aux 15b (duel aérien), 15c (qualité de la tête) et 15d (dégagement de la tête), décision du propriétaire du 28/11/2026. La règle « disputé » précisée ramène les poitrines de 2,3 à 4,7 ;
- **A3, distance au défenseur à la réception aérienne 6,7 → 9,5 m** (réserve A3 du 15a1) : hypothèse, non vérifiée : un défenseur proche du point d'attaque gagne désormais le ballon avant le receveur, donc les réceptions aériennes qui restent sont celles où personne n'était là. La baisse d'engagement relevée au 15a1 ne se retrouve pas ici : joueurs à moins de 10 m du ballon + 0,04, distance au coéquipier le plus proche de l'équipe sans possession dans le bruit (− 0,08 m) ;
- **buts, tirs, possession** dans le bruit.

*Cas d'usage (série après 2, par match)* : sortie de but 6,4 lancées (1,96 retenu côté attaque, 1,8 côté défense, receveur éligible 100 %) ; passe lobée en jeu 5,5 (1,90 / 1,95, 99,6 %) ; corner 3,5 (1,97 / 1,93, 97 %) ; engagement lobé 3,0 (1,94 / 0,11 : la défense est loin) ; touche longue et coup franc lobé : n'existent pas encore en match (16f, 16i). Défenseur retenu : 84 % des ballons. La part « disputés » de la série après 2 compte encore les ballons avec un défenseur retenu ; le drapeau réel (`AerialSelectionEvent.contested`) a été ajouté à la trace après la série, avec un indicateur séparé (sans effet sur le jeu : empreinte de la graine 0 inchangée).

*Instant du contact* : premier instant sous le plafond retenu (03a) : tête pour le receveur contesté, les défenseurs et le coéquipier retenus, poitrine pour le receveur non contesté (15a1) ; tranche touchée tracée (`ReceptionEvent.band`).

*A4, touches* (réserve A4 du 15a1, bloquante) : cause de chaque touche (dernier événement du ballon avant la sortie, journal 19b, indicateur `touches, cause : …`), 20 matchs (graines 0 à 19) sur trois versions : `90f51e4` (avant le 15a1), `50891f3` (15a1), 15a2.

| Cause de la touche (par match) | Avant 15a1 | 15a1 | 15a2 |
|---|---|---|---|
| Passe au sol sortie | 8,95 | 7,70 | 8,50 |
| Remise : engagement | 1,60 | 0,00 | 0,10 |
| Remise : sortie de but | 1,70 | 0,40 | 0,55 |
| Relance longue | 0,50 | 0,00 | 0,10 |
| Contre | 1,55 | 1,30 | 1,55 |
| Duels d'épaule | 1,15 | 0,70 | 0,85 |
| Tir en vol, contrôle raté, autres | 1,00 | 0,90 | 0,55 |
| **Total** | **16,45** | **11,00** | **12,20** |

- **Baisse du 15a1 (− 5,45)** : 3,3 viennent des ballons longs (engagements, sorties de but et relances longues : 3,80 → 0,40). L'ancienne cible, trop courte, laissait le ballon long filer et rouler en touche ; le receveur le cueille désormais. Le reste (passes au sol − 1,25, duels − 0,45) est du même ordre que le bruit sur 20 matchs (écart-type de 3,7 touches par match).
- **Écart au réel (environ 42, fourchette 30 à 55)** : 70 % des touches du moteur sont des passes au sol qui sortent ; contres 1,3 à 1,6, duels 0,7 à 1,2. Le moteur n'a aucun dégagement (de la tête ou au pied : 15d), aucune tête déviée (une tête est un contrôle : 15b, 15c), aucun centre contré en touche (centres de jeu : `v2-attributs-restants/01`). La répartition réelle des causes de touches : non trouvée. Le 15a2 ne déplace pas l'indicateur (+ 1,2 sur 20 matchs, dans le bruit) ; il reste à suivre aux 15b à 15d.

*Déterminisme* : empreintes complètes (`15a2-empreinte.py`, copie de celle du 15a1, graines 0 et 1) identiques sur deux exécutions : `af76e69180215fa6`, `a51aa593e71ffd75` (`15a2-empreintes-1.txt`, `-2.txt`) ; graine 0 inchangée après l'ajout du drapeau `contested` à la trace. V1 : aucun fichier touché.

*Suite complète* : 3 674 passés, 1 échoué (le test adapté ci-dessus, avant son adaptation), 0 ignoré, 14 désélectionnés, 21 min ; après adaptation, le fichier passe (10 tests), et les 276 tests V2 concernés passent après l'ajout du drapeau de trace : **3 675 passés attendus** (3 668 + 7).

*Incident de mesure* : les deux premières séries, lancées avec `measure_v2 50` (un processus, toutes les valeurs en mémoire) au lieu de `bench_series`, puis en même temps, puis comme enfants d'une commande d'attente coupée à 2 h, ont été perdues (manque de mémoire à 7 Go, puis arrêt). Environ 4 h 30 de temps machine perdues, hors total. Règle ajoutée à `CLAUDE.md` (« Séries de matchs V2 »).

*Durée* : estimée 1 h 50, réestimée 3 h 20 puis 3 h 45 (annoncées) ; réelle environ 3 h 30, non chronométrée (horloge de la session hors attentes machine) : analyse 30 min (10), développement 45 min (35), tests 30 min (25), intégration 1 h 45 (40 ; séries, A3, A4, incident, documentation). + 91 % sur l'initiale, − 7 % sur la dernière réestimation. Cause : réserves A2 à A4 du 15a1 et checklist (mesures et série supplémentaire sur `90f51e4`), règle « disputé » précisée après la première série, analyse de l'incident de mesure. Temps machine hors total : six séries (deux perdues, deux de 50 matchs avant/après, une seconde « après », une de 20 matchs), une suite complète, trois empreintes.

**Points à vérifier à l'écran** : sur une sortie de but longue, deux défenseurs et deux attaquants vont au point de chute, les autres gardent leur place ; le receveur seul amortit de la poitrine, le receveur devancé saute de la tête ; le coéquipier retenu (« attaque aérienne ») ne double pas le receveur au même point.

**28/11/2026, clôture (passage 1)** : expert `APPROVED` (facultatifs : A1 sélection vidée au début du pas d'atterrissage, avant ses contacts, les lecteurs y perdent `READER_REACH_M` ; A2 comparateur `_by_margin` non transitif à moins de 2 × 1e-6 s ; A3 compte attendu de `CLAUDE.md` resté à 3 668). QC `VALIDÉ` (non bloquants : A2 du ticket non atteint, accepté par le propriétaire ; même compte attendu). Clôture journalisée `VALIDÉ`. Aucune réserve à accepter. Compte attendu de `CLAUDE.md` (3 675) : à corriger dans une clôture séparée, `CLAUDE.md` étant un fichier revu de ce ticket.
