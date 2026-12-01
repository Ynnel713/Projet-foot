# 43e: Garde de sécurité derrière le ballon pendant l'attaque de la surface

**Report sur la base (01/12/2026).** Ticket codé et livré sur la branche `claude/festive-bohr-1khrhb` sous le numéro `v2-realisme/31e` (renuméroté `43` à la fusion, `fusion-sur-main/01a`), reporté sur la base par `fusion-sur-main/05c` : texte, critères et commentaires repris de la branche ; les chiffres des commentaires, les fichiers de mesure et les renvois aux paragraphes de `docs/INDICATEURS_V2.md` sont ceux de la branche (cloud) ; mesures de la base (PC) : ticket `fusion-sur-main/05c` et `docs/INDICATEURS_V2.md`.

**Chantier :** `v2-realisme` (demande du propriétaire du 24/11/2026 : « il n'y a pas beaucoup de centres pour le moment dans le moteur et j'aimerais corriger ça avant de continuer le chantier des têtes »). **Priorité :** P1. **Catégorie :** décision.

**What to build:** pendant l'attaque de la surface (`43b`), l'équipe garde derrière le ballon un nombre minimal de joueurs de champ (défenseurs centraux et un milieu récupérateur), qui ne partent jamais dans la surface et tiennent une position qui couvre les attaquants adverses restés haut (contre après un centre contré, dégagé ou capté). Le latéral opposé ne monte pas en même temps que le latéral du côté du ballon. Lien : `defense.REST_DEFENDERS` (2, fixe, aujourd'hui en possession installée seulement) ; le `09g` (à faire) remplacera ce nombre fixe par « attaquants adverses restés haut plus un » : ce ticket s'y branche sans le devancer.

**Constantes à proposer avant le code :** nombre minimal de joueurs gardés (indicatif : deux défenseurs plus un milieu), postes prioritaires, position (distance derrière le ballon, couverture de l'attaquant adverse le plus avancé).

**Attributs :** Teamwork (rôle existant : tenir sa place ; l'indiscipliné peut monter quand même).

**Blocked by:** `43b`. **Bloque :** `43f`.

**Status:** livré par report (01/12/2026, `fusion-sur-main/05c`) ; sur la branche : livré (01/12/2026), validé expert + QC (réserves A1 à A3 acceptées par le propriétaire)

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 20 min |
| Développement | 35 min |
| Tests unitaires et comportementaux | 25 min |
| Intégration et vérifications | 20 min |
| **Total (travail effectif)** | **1 h 40** |

Confiance : moyenne. Temps machine, non compté : série de 50 matchs (environ 45 min), suite complète (environ 23 min).

## Acceptance criteria

- [x] Constantes validées avant le code (30/11/2026, délégation du propriétaire)
- [x] Scène : attaque de la surface déclenchée : jamais moins que le minimum validé derrière le ballon ; contre adverse après un dégagement : la garde couvre l'attaquant le plus avancé
- [x] Série : buts et tirs encaissés dans les 15 s après un centre (avant / après le `43b`), sans hausse significative
- [x] Déterminisme à graine fixée (scène complète jouée deux fois, mêmes empreintes) ; suite complète : 3 706 passés, 14 désélectionnés (3 698 attendus + 8 cas ajoutés) ; durée réelle relevée

## Comments

**Ajout du 30/11/2026 (décision du propriétaire à la clôture du `43b2`, réserve A3 de l'expert)** : ajouter au banc un indicateur direct des buts encaissés en transition (après une perte), absent jusque-là ; le `43b2` a rapporté à la place les tirs de contre et la garde derrière le ballon (dans le bruit sur 50 matchs).


**Constantes (proposées par Claude, validées par délégation du propriétaire le 30/11/2026 : « je valide automatiquement toutes tes recommandations et conseils d'experts » ; chiffres réels non trouvés, repère d'expertise : deux centraux et un milieu défensif derrière une attaque de la surface ; règle « attaquants restés haut plus un » laissée au `09g`).** Mesure de départ (sonde d'un match, graine du banc 0, et 20 min de `measure_v2`) : pendant l'attaque de la surface, 5 à 9 joueurs de champ derrière le ballon le plus souvent, 2 ou 3 dans 2 % des instants ; moins de 2 joueurs côté but de l'adversaire le plus avancé dans 35 % des instants.
- garde : 2 défenseurs (`GUARD_DEFENDERS` ; centraux d'abord, puis latéral du côté opposé au ballon, puis l'autre ; le plus reculé d'abord) et 1 milieu (`GUARD_MIDFIELDERS` ; MDC ou MC de rôle sentinelle, récupérateur, regista ou relayeur d'abord, puis tout MDC ou MC) ; emplacement sans candidat : le joueur de champ le plus reculé qui reste ; jamais un attaquant de surface, le porteur, le receveur, le gardien ni un joueur écarté pour hors-jeu ; désignation gardée tant que le déclenchement dure ;
- place : sa place dans le bloc, à 10 m au moins derrière le ballon (`GUARD_BEHIND_BALL_M`) ; un défenseur de la garde reste à 3 m côté but de l'adversaire de champ le plus avancé (`GUARD_CUSHION_M`, même valeur que la couverture derrière le presseur du `11g`) ; le défenseur de la garde le plus proche d'un adversaire resté dans sa moitié se place entre lui et son but, à 3 m, à l'allure de la couverture (`follow_intensity`, ticket `18d`) ; jamais à moins de 15 m de son but (`GUARD_FLOOR_M`, ligne la plus basse avec ballon du `09j`) ;
- Teamwork : un tirage par désignation (courbe de l'équilibre du `v2-collectif/06`, `leave_probability`) ; l'indiscipliné monte quand même, sa place n'est pas reprise ;
- latéral : celui qui n'est pas de la garde ne fait pas d'appel pendant le déclenchement (le latéral du côté du ballon n'appelait déjà pas, règle du `02g`).

**Implémentation (30/11/2026).**
- `v2engine/attaque_surface.py` : `BoxGuard`, `select_box_guard` (après `select_box_attackers`, une fois par pas, dans la boucle de match et `tests/scenes.py::run`), `guard_place` ; `BallState.box_guard`.
- `v2engine/cerveau.py` : rôle `GARDE` (« garde derrière le ballon »), pris avant l'attaque de la surface dans `_runs_or_holds`, exclu du classement des appelants ; latéral retiré du classement pendant le déclenchement ; branche de `decide` : place de garde (« se replacer », « tenir sa place » si rien à corriger, avec la tolérance de Teamwork du `02f`, ou « couvrir » l'attaquant resté haut).
- Banc (`scripts/v2_indicators.py`, `scripts/measure_v2.py`), réserve A3 de l'expert au `43b2` : buts en transition (15 s ou moins après la récupération), buts et tirs encaissés dans les 15 s après un centre, garde pendant l'attaque de la surface (joueurs derrière le ballon, joueurs côté but de l'adversaire le plus avancé, parts d'instants sous 3 et sous 2).
- `GLOSSARY.md` : le rôle.
- Tests : `tests/test_v2_indicators.py::test_guard_transition_goals_and_counters_after_a_cross_are_counted` ; `tests/test_v2engine_garde_surface.py` (7 cas : sélection, repli de poste, maintien et perte, Teamwork, rôles et latéral, place, scène complète déterministe ; la scène complète échoue sans la règle).

**Série de 50 matchs** (`bench_series --processus 4`, 36,9 et 38,0 min ; « avant » rejouée dans un worktree de `b2145f9` avec le banc de ce ticket, valeurs du `43b2` retrouvées ; comparaison `.scratch/v2-realisme/mesures/43e-comparaison.txt`, valeurs absolues `43e-avant-agrege.json` et `43e-apres-agrege.json`, `docs/INDICATEURS_V2.md` § 85) :
- garde : joueurs côté but de l'adversaire le plus avancé 1,64 → 2,16 (+ 0,51 [+ 0,44 ; + 0,57], significatif) ; instants sous deux 53,9 → 29,6 % (significatif) ; moins de 3 derrière le ballon 1,0 → 0,8 % des instants ;
- transitions : buts en transition (15 s ou moins après la récupération) 2,14 → 2,06 par match (− 0,08 [− 0,62 ; + 0,46]) ; tirs et buts encaissés dans les 15 s après un centre : 0 dans les deux séries (environ 250 centres chacune ; indicateur vérifié par un test unitaire et un relevé de 2 matchs : 5 centres, aucun tir adverse dans les 15 s) ; tirs de contre 1,10 → 1,08 et 8,78 → 9,26 (dans le bruit) ;
- jeu : centres par équipe 2,52 → 2,70, buts 5,68 → 5,70, tirs par équipe 15,7 → 16,3, hors-jeu 1,94 → 1,90, têtes 18,8 → 18,1 : dans le bruit ; 188 indicateurs significatifs sur environ 2 890 lignes (environ 145 par hasard).

**Lecture.** La garde couvre mieux l'attaquant resté haut sans coûter d'attaquants (attaquants de surface et appelants en dernier tiers inchangés) et sans hausse des transitions encaissées. Il reste 30 % d'instants sous deux joueurs couvrants (indiscipline, retour à l'allure de couverture, adversaire qui recule en même temps) : la règle « attaquants restés haut plus un » est au `09g`.

## Clôture

Durée réelle : 1 h 50 de travail effectif (analyse et sonde 25 min, développement 35, tests 30, intégration, lecture de la série et documentation 20), pour 1 h 40 estimées (+ 10 %, sous le seuil de 30 %) ; le surplus vient de la vérification de l'indicateur « après un centre » resté à zéro (test unitaire et relevé de 2 matchs). Durée à l'horloge de la session hors attentes machine, non chronométrée. Temps machine hors total : deux séries de 50 matchs (36,9 et 38,0 min ; la série « avant » a dû être rejouée pour porter les nouveaux indicateurs), suite complète (17,7 min), sonde d'un match, relevé de 2 matchs.

**Revue de clôture, passage 1 (01/12/2026)** : expert APPROVED_WITH_RESERVATIONS. A1 (indicateur « encaissé après un centre » nul dans les deux séries, sans pouvoir statistique) : réserve acceptée, diagnostic hors dépôt (qui récupère après chaque centre, où, délai jusqu'au premier tir adverse) à faire avant le `43f`. A2 (contre après un dégagement non joué en scène) : réserve acceptée, scène à ajouter au `43f` ou au `09g`. A3 (durée réelle absente) : corrigé ci-dessus et au registre. A4 (facultatif) : le marqueur lit la position réelle de l'adversaire et non sa position perçue (`08e`), à aligner au `09g`. Réserves A1 à A3 acceptées par le propriétaire par délégation : « Considére que je valide automatiquement toutes tes recommandations et conseils d'experts » (message du 30/11/2026).
QC VALIDÉ (réserve non bloquante : marqueur sur la position réelle, A4) ; clôture VALIDÉ.
