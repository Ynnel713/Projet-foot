# 06: Trajectoire du ballon juste avant un but

**Chantier :** `v2-correctifs-ecran`. **Priorité :** P1 (défaut visible sur plus d'un but sur deux). **Catégorie :** affichage (moteur inchangé, résultat inchangé). **Classification :** local. Hors de l'ordre des phases (écran).

**Demande du propriétaire (27/12/2026) :** « j'ai vu quelques petites incohérences dans certaines frappes, celles ci sont parfois déviées sans contact avec des joueurs, leur trajectoire est bizarre . Est ce normal ? » ; accord du même jour : « Oui, crée le ticket et corrige après le L100c ».

**Status:** livré (27/12/2026), validé expert + QC

**Blocked by:** `v2-realisme/L100c` (ordre demandé par le propriétaire).

## Constat vérifié (27/12/2026)

- 4 matchs (graines 9 500 à 9 503, cloud), écran comparé à la piste du moteur, `mesures/06-avant.log` : sur 14 buts sur 26, le ballon affiché s'écarte de plus de 0,5 m de la piste (2,6 m au plus, médiane des 26 buts 0,93 m) dans la dernière demi-seconde, puis revient d'un coup au bon endroit environ 0,1 s avant la ligne.
- **Cause** : `interpolatedTick` (`ui/src/components/match/trace.js`) appelle `goalBall` (`ui/src/utils/v2GoalBall.js`) dès qu'un but tombe entre deux images (0,5 s). Ce calcul mène le ballon en ligne droite vers le centre du but. Il date d'avant la piste fine (`ball_track`, 0,1 s) et n'est prévu que pour une trace sans piste (commentaire du code), mais il s'applique aussi quand la piste existe.
- Le dernier pas, jusqu'au filet, vient de `v2DeadBall.js` (ticket 05) : correct.

## What to build (écran seulement)

Quand la piste couvre l'instant, le ballon la suit jusqu'au relais du ticket 05, but compris. `goalBall` reste le repli d'une trace sans piste.

## Critères d'acceptation (posés avant le code)

1. Mêmes 4 matchs, `mesures/06_buts.mjs` : aucun but avec un écart de plus de 0,05 m avant le relais du ticket 05.
2. Aucun retour en arrière ni saut au relais : pas affiché sur 0,02 s compatible avec la vitesse du ballon.
3. Trace sans piste : affichage inchangé (test).
4. Hauteur du ballon et passage sous la barre inchangés (tests existants).
5. `node --test`, `npm run build` et `npm run lint` passés ; suite Python inchangée, `v2engine/` absent du diff.

**Critère d'arrêt :** si l'écart persiste après ce changement, la cause est ailleurs : retour au diagnostic, aucun lissage ajouté.

**Constantes :** aucune. **Attributs :** aucun.

**Hors de ce ticket :** plongeon du gardien et jambe tendue du défenseur non dessinés (contact à distance : arrêt vu à 2,3 m, contre jusqu'à 1 m) ; courbe apparente d'un ballon qui monte, due à la caméra inclinée.

## Estimation

| Poste | Durée |
|---|---|
| Analyse (cause déjà trouvée) | 5 min |
| Développement | 10 min |
| Tests (`node --test`) | 15 min |
| Intégration, vérification à l'écran, clôture | 30 min |
| **Total (travail effectif)** | **1 h** |

Confiance : élevée. Temps machine à part : 4 matchs, environ 6 min ; suite complète, environ 24 à 30 min.

**Mesure :** `06_trace.py GRAINE DOSSIER` (un match, `PYTHONHASHSEED=0`), puis `node --import ./.scratch/v2-correctifs-ecran/mesures/06_chargeur.mjs .scratch/v2-correctifs-ecran/mesures/06_buts.mjs DOSSIER`.

## Comments

- **27/12/2026, implémentation.** `interpolatedTick` n'appelle plus `goalBall` que si la piste ne couvre pas l'instant (trace sans piste, ou direct en avance sur elle). Moteur, trace et API inchangés.
- **Mesure, mêmes 4 matchs, 26 buts** (`mesures/06-avant.log`, `mesures/06-apres.log`) :

| Critère | Avant | Après | Lecture |
|---|---|---|---|
| 1. Écart à la piste avant le relais | plus de 0,5 m sur 14 buts, 2,60 m au plus | 0,01 m au plus | tenu |
| 2. Pas affiché sur 0,02 s, du relais à la suite (dernière colonne du relevé) | non relevé à part (2,82 m au plus toutes phases) | 0,74 m au plus, soit la vitesse d'un tir à 30 m/s (0,60 m) plus l'irrégularité de la courbe ci-dessous | tenu |
| 3. Trace sans piste | centre du but | identique | tenu (test) |
| 4. Hauteur, passage sous la barre | piste | piste | tenu (tests existants et nouveau) |
| 5. Tests, build, lint | 145 tests | 148 tests passés, build passé, lint 0 erreur (5 avertissements connus) | tenu |

- Après correction, le plus grand pas de tout le relevé (1,40 m et 1,38 m, deux buts) n'est plus au but mais au départ du ballon : voir la dette D-117.
- **Trois tests** (`ui/src/components/match/trace.test.js`, ajouté à `npm test`) sur la vraie fonction d'affichage : ligne de tir et points du moteur respectés, ni saut ni retour en arrière, repli inchangé. Les deux premiers échouent sur le code d'avant (`mesures/06-tests.log` ; 0,14 m hors de la ligne dès le début du tir ; saut de 2,32 m), le troisième passe sur les deux.
- **Vu en chemin, non traité** : (a) quand le ballon quitte le pied, il saute de 0,38 m en médiane, plus de 0,5 m dans 12 % des 5 554 départs (`mesures/06-depart.log`) : dette **D-117** ; (b) entre deux points du moteur, la courbe du ticket 04b peut avancer ou retarder le ballon le long de sa ligne (0,42 m au plus dans la scène de test), sans l'en écarter : même dette.
- **À vérifier à l'écran** : les frappes qui finissent au fond doivent aller tout droit (ou suivre leur courbe) jusqu'au filet, sans virage dans les derniers mètres.
- **Durée** : estimée 1 h, réelle environ 40 min (− 33 %) : cause déjà trouvée au diagnostic. Machine : suite complète.
- **27/12/2026, revue, passage 1** : contrôle qualité `VALIDÉ` (non bloquant : but de l'équipe à l'extérieur et ballon porté dans le but sans test propre ; retour en arrière vérifié sur la scène de test et par le calcul, pas relevé sur les 26 buts). Expert `APPROVED_WITH_RESERVATIONS`, aucune réserve de fond, deux de rédaction, corrigées : A1, les plus grands sauts au départ du ballon sont maintenant dans `mesures/06-depart.log` avec leur minute (23,76 et 15,78 m à 50,000, début de la 2e période) ; A2, commentaire de `ui/src/utils/v2Spline.js` mis à jour. A3 et A4 (facultatives) faites : D-117 complétée, citée dans `v2-modele-de-frappe/01`.
- **27/12/2026, expert, passage 2 : `APPROVED`**, réserves levées. Clôture `VALIDÉ`.
