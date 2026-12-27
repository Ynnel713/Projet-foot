# 06: Trajectoire du ballon juste avant un but

**Chantier :** `v2-correctifs-ecran`. **Priorité :** P1 (défaut visible sur plus d'un but sur deux). **Catégorie :** affichage (moteur inchangé, résultat inchangé). **Classification :** local. Hors de l'ordre des phases (écran).

**Demande du propriétaire (27/12/2026) :** « j'ai vu quelques petites incohérences dans certaines frappes, celles ci sont parfois déviées sans contact avec des joueurs, leur trajectoire est bizarre . Est ce normal ? » ; accord du même jour : « Oui, crée le ticket et corrige après le L100c ».

**Status:** à faire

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
