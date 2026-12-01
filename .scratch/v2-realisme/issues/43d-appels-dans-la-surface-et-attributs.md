# 43d: Appels dans la surface nourris par les attributs

**Report sur la base (01/12/2026).** Ticket codé et livré sur la branche `claude/festive-bohr-1khrhb` sous le numéro `v2-realisme/31d` (renuméroté `43` à la fusion, `fusion-sur-main/01a`), reporté sur la base par `fusion-sur-main/05e` : texte, critères et commentaires repris de la branche ; les chiffres des commentaires, les fichiers de mesure et les renvois aux paragraphes de `docs/INDICATEURS_V2.md` sont ceux de la branche (cloud) ; mesures de la base (PC) : ticket `fusion-sur-main/05e` et `docs/INDICATEURS_V2.md`.

**Chantier :** `v2-realisme` (demande du propriétaire du 24/11/2026 : « il n'y a pas beaucoup de centres pour le moment dans le moteur et j'aimerais corriger ça avant de continuer le chantier des têtes »). **Priorité :** P1. **Catégorie :** exécution.

**What to build:** les appels du `43b` et `43c` deviennent pilotés par les attributs, chacun dans son rôle existant (`docs/CARTE_ATTRIBUTS_V2.md`, règle R1 « un effet, un calcul », sans double comptage ; option A choisie par le propriétaire le 24/11/2026, réserve A1 de l'expert) :
- **lire que le centre devient probable** (Anticipation, délai de réaction existant, précédent du ticket v2-collectif/11 : départ de l'appel en profondeur après une récupération) : ce délai **remplace** le délai d'appel provisoire du `43b` (`off_ball.call_delay_s`, Off the Ball) pour ce déclenchement, il ne s'y ajoute pas ;
- **moment, zone et intensité de l'appel** (Off the Ball, rôle existant « volume, moment et qualité des appels offensifs ») : partir pour arriver lancé quand le ballon part ; choisir la zone libre ou celle dans le dos du défenseur plutôt que la zone attribuée par défaut ; un faible Off the Ball suit la zone attribuée ou court vers le ballon ; l'intensité de la course ne lit que Off the Ball (arbitrage du `12d`) ;
- **reprise de la course après un effort** (Work Rate, rôle existant « efforts sans ballon ») : seulement le fait de repartir après une course déjà faite (centre qui ne part pas, porteur qui revient), sans toucher l'intensité de l'appel.
Si deux attributs se combinent sur un même effet, ce sera par un contexte du registre (ADR 0002), documenté dans la carte.

**Constantes à proposer avant le code :** courbes par attribut (repères 11 / 55 / 99), fenêtre de timing, nombre de répétitions.

**Attributs :** Anticipation (lecture : délai de réaction), Off the Ball (moment, zone, intensité), Work Rate (reprise après un effort) ; rôles existants, option A du propriétaire (24/11/2026).

**Blocked by:** `43c`. **Bloque :** `43f`.

**Status:** livré par report (01/12/2026, `fusion-sur-main/05e`) ; sur la branche : livré (01/12/2026), validé expert + QC (réserve A1 du passage 2 acceptée par le propriétaire, suite : `43g`)

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 25 min |
| Développement | 45 min |
| Tests unitaires et comportementaux | 30 min |
| Intégration et vérifications | 25 min |
| **Total (travail effectif)** | **2 h 05** |

Confiance : faible (rayon des attributs à vérifier ; découpage possible timing / zone / répétition). Temps machine, non compté : séries de profils (99 contre 11) et série de 50 matchs (environ 1 h 30), suite complète (environ 23 min).

## Acceptance criteria

- [x] Constantes validées avant le code (01/12/2026, délégation du propriétaire) ; rayon des attributs conforme à la carte (Anticipation, Off the Ball, Work Rate mis à jour), test de rayon passé, courbes ajoutées au registre (`scripts/attribute_curves.py`)
- [x] Scènes A/B : Anticipation 99 lit le centre et part plus tôt que 11 ; Off the Ball 99 arrive lancé au départ du centre et choisit la zone libre plus souvent ; Work Rate 99 repart plus souvent après une course déjà faite, intensité de l'appel inchangée
- [x] Série : centres réussis et tirs sur centre relevés ; indicateurs globaux dans le bruit ou expliqués
- [x] Déterminisme à graine fixée (scène complète jouée deux fois, mêmes empreintes ; tirages sur le flux DECISION) ; suite complète : 3 723 passés, 14 désélectionnés (3 711 + 12 cas ajoutés) ; durée réelle relevée (clôture)

## Comments

**Constantes (proposées par Claude, validées par délégation du propriétaire : « Considére que je valide automatiquement toutes tes recommandations et conseils d'experts », 30/11/2026 ; chiffres réels non trouvés).** Courbes `success_probability` (valeur au centre 62, amplitude, min, max) :
- Anticipation : délai de réaction existant (`anticipation.reaction_delay_s` : 99 → 0,4 s, 11 → 1,0 s), qui remplace pour ce rôle le délai d'appel d'Off the Ball (`off_ball.call_delay_s`), sans s'y ajouter ;
- Off the Ball, moment : régler sa course (`_BOX_TIMING` = 0,55 / 0,35 / 0,2 / 0,9 : 11 → 20 %, 99 → 90 %), un tirage par désignation ; fenêtre de timing : il attend `STAGING_M` = 6 m en retrait de sa zone (vers son but) tant que le centre n'arrive pas (centreur qui conduit encore vers la zone de centre), puis attaque sa zone, à l'intensité de l'appel dans la profondeur, dès que le ballon est dans la zone de centre (même pendant la réception) ou part vers un receveur qui l'y recevra ; sans réglage, il va droit à sa zone à l'intensité de l'appel (`run_intensity`, Off the Ball seul, arbitrage du `12d`) ;
- Off the Ball, zone : lire la zone libre (`_BOX_ZONE_READ` = 0,5 / 0,35 / 0,15 / 0,85 : 11 → 15 %, 99 → 85 %), un tirage par désignation : parmi les zones encore libres, celle dont le défenseur de champ adverse le plus proche est le plus loin ; sinon la zone par défaut de son poste (`43c`) ;
- Work Rate, reprise : un joueur désigné dans les `REPEAT_WINDOW_S` = 10 dernières secondes repart (`_BOX_REPEAT` = 0,75 / 0,25 / 0,5 / 0,95 : 11 → 50 %, 99 → 95 %), un tirage par déclenchement ; s'il ne repart pas, le suivant dans l'ordre prend sa place ; l'intensité de l'appel n'en dépend pas ;
- tirages sur le flux DECISION (celui du respect de la ligne, Off the Ball) ; aucun contexte du registre (chaque effet lit un seul attribut).

**Implémentation (01/12/2026).**
- `v2engine/attaque_surface.py` : courbes `timing_probability`, `zone_read_probability`, `repeat_probability` ; `cross_coming`, `staging_spot`, `_free_zone` ; `BoxAttacker.timed`, `BoxAttacker.launched` (verrou, réserve A1), `BoxTrigger.repeats` ; reprise après un effort dans la sélection.
- `v2engine/ball_state.py` : `box_runs` (dernier instant où chaque joueur était désigné).
- `v2engine/cerveau.py` : départ au délai de réaction d'Anticipation ; attente en retrait puis attaque lancée ; raison tracée (« il règle sa course », « il attaque sa zone lancé »).
- `scripts/attribute_curves.py` (registre des courbes), `docs/CARTE_ATTRIBUTS_V2.md` (Anticipation, Off the Ball, Work Rate), `scripts/mesure_centres.py` (vitesse des attaquants de surface au départ du centre ; zones occupées et vitesse à l'arrivée du centre).
- Défaut trouvé par la scène complète et corrigé avant la série : le tirage « règle sa course » n'était pas recopié quand le désigné restait désigné au pas suivant.
- Tests : `tests/test_mesure_centres.py` (1 cas : zones et vitesse à l'arrivée du centre) ; `tests/test_v2engine_appels_surface.py` (11 cas, dont 3 après le passage 1 de l'expert : centre réellement frappé, centreur qui repique, remise ; courbes, Anticipation 99 / 11, attente puis course lancée, zone libre, Off the Ball 99 / 11 sur 200 tirages, Work Rate 99 / 11 sur 200 tirages et nombre gardé, intensité indépendante de Work Rate, scène complète déterministe : vitesse 1 s après l'entrée du centreur dans la zone) ; `tests/test_v2engine_attaque_surface.py` adapté (historique des courses effacé dans le test du classement ; scène des zones par défaut sans lecture de zone ni réglage de course ; réserve A2 du `43c` : au moins un désigné respecte la ligne et le ballon part).

**Première version écartée (01/12/2026), mesurée avant la série finale.** Le coureur qui règle sa course attendait jusqu'à ce que le centreur ait fini sa réception dans la zone ; le relevé de 10 matchs (`.scratch/v2-realisme/mesures/43d-centres-apres-premiere-version.txt`) a montré l'effet inverse de l'intention : vitesse des attaquants de surface au départ du centre 3,56 → 3,07 m/s, zones occupées 0,66 → 0,32 (le centre part juste après la réception, le coureur repart arrêté). Règle corrigée (le centre « arrive » dès que le ballon est dans la zone ou part vers elle) avant la série finale ; la série de cette première version (35,7 min) n'est pas retenue.

**Revue de clôture, passage 1 (01/12/2026)** : expert REJECTED. A1 [bloquant] : le coureur qui réglait sa course repassait « en attente » dès que le centre était frappé (le receveur est dans la surface, hors de la zone de centre) et faisait demi-tour de 6 m pendant tout le vol ; idem quand le centreur repique vers la surface. Corrigé par un verrou par désignation (`BoxAttacker.launched` : une fois le centre arrivé, il reste lancé jusqu'à la fin de sa désignation), testé par une scène complète où le centre est réellement frappé (graine 1 : les coureurs réglés restent « lancés » et se rapprochent de leur zone pendant le vol ; le test échoue sans le verrou) et par le cas du centreur qui repique. A2 [réserve] : une remise comptait comme une course déjà faite : corrigé (le joueur qui reçoit le ballon sort de l'historique des courses), testé. A3 [facultatif] : docstring de `select_box_attackers` corrigée. Mesure à l'arrivée du centre ajoutée au relevé (zones occupées, vitesse des attaquants de surface) ; relevé, série et suite refaits.

**Série de 50 matchs, après correction** (`bench_series --processus 4`, 35,1 min ; « avant » : la série « après » du `43c`, même banc ; comparaison `.scratch/v2-realisme/mesures/43d-comparaison.txt`, valeurs absolues `43c-apres-agrege.json` et `43d-apres-agrege.json` ; deux séries antérieures du ticket non retenues : première version de la règle, puis version sans verrou) :
- centres par équipe 3,89 → 3,34 (− 0,55 [− 1,09 ; − 0,01], significatif) ; centres réussis 22,6 → 21,0 % ; tirs sur centre 3,5 → 3,4 % des tirs ; têtes par match 20,4 → 19,5 ; grosses occasions nées d'un centre : dans le bruit ;
- buts par match 6,80 → 6,16 (− 0,64 [− 1,60 ; + 0,32]) ; tirs par équipe 17,0 → 16,4 ; hors-jeu 1,93 → 1,98 ; buts en transition 2,40 → 1,96 : dans le bruit ;
- 182 indicateurs significatifs sur environ 2 890 lignes (environ 145 par hasard).

**Relevé des centres, mêmes 10 matchs, après correction** (avant : worktree de `ea76421` avec le relevé de ce ticket ; `.scratch/v2-realisme/mesures/43d-centres-avant.*` et `43d-centres-apres.*` ; 61 puis 60 centres, petit échantillon) : vitesse des attaquants de surface au départ du centre 3,56 → 3,81 m/s, à l'arrivée du centre 3,81 → 4,32 m/s ; zones occupées au départ du centre 0,66 → 0,75 (second poteau 11 → 18 %), à l'arrivée 0,75 → 0,72 ; centres réussis 15 → 27 % ; centres suivis d'un tir en 5 s 10 → 13 % ; buts sur centre 5,0 → 3,2 % des buts ; au-delà de la ligne au départ du centre 3,5 → 3,9 %.

**Lecture.** Les attributs distinguent désormais les attaquants (scènes A/B : Anticipation 99 part au moins 0,4 s plus tôt que 11 ; Off the Ball 99 arrive lancé et lit la zone libre plus de 70 % du temps contre moins de 30 % pour 11 ; Work Rate 99 repart plus de 85 % du temps contre moins de 65 % pour 11). En match, les attaquants de surface arrivent plus vite au départ et à l'arrivée du centre ; les centres réussis montent au relevé de 10 matchs (15 → 27 %, 60 centres seulement) mais pas en série (22,6 → 21,0 %, dans le bruit) : pas de conclusion sur la réussite des centres. Contrepartie : les centres par équipe baissent (3,9 → 3,3) : le porteur ne centre que s'il voit déjà un coéquipier dans la surface, et le coureur qui règle sa course attend 6 m en retrait (lisière pour le point de penalty), donc il n'est pas encore une cible au moment de la décision. Le comportement du coureur est réaliste ; c'est la valeur du centre côté porteur (cibles sur le point d'arriver) qui est à reprendre : diagnostic au `43f`, ticket séparé à proposer.

## Clôture

Durée réelle : 2 h 50 de travail effectif (analyse 25 min, développement 50, tests 50, intégration, lecture des mesures et documentation 45), pour 2 h 05 estimées (+ 36 %). Écart au-delà de 30 % : première version de la règle écartée sur relevé (le coureur repartait arrêté), défaut de recopie du tirage trouvé par la scène complète, puis rejet de l'expert au passage 1 (demi-tour pendant le vol du centre) corrigé avec trois tests et une mesure à l'arrivée du centre. Durée à l'horloge de la session hors attentes machine, non chronométrée. Temps machine hors total : trois séries de 50 matchs (environ 1 h 46, deux non retenues), quatre relevés de 10 matchs (environ 30 min), deux suites complètes (35 min).

**Revue de clôture, passage 2 (01/12/2026)** : expert APPROVED_WITH_RESERVATIONS. A1 du passage 1 corrigé et vérifié (verrou testé, mutation). A1 [réserve] : baisse significative du volume de centres (3,89 → 3,34 par équipe, épisodes d'attaque de la surface − 14 par match), car le centreur ne voit que les cibles déjà dans la surface : réserve acceptée, ticket de suite ouvert, `43g-valeur-du-centre-pour-les-coureurs-qui-arrivent.md` (à faire avant ou dans le `43f`). A2 (facultatif) : une exclusion pour hors-jeu compte comme une course déjà faite, plausible, à documenter au `43g`. A3 (facultatif) : `self_team` sans préfixe `_`. Réserve A1 acceptée par le propriétaire par délégation : « Considére que je valide automatiquement toutes tes recommandations et conseils d'experts » (message du 30/11/2026).
QC VALIDÉ (réserves non bloquantes : réussite des centres sur petit échantillon, excédent modeste d'indicateurs significatifs, ordre des imports, baisse des centres à signaler au propriétaire) ; clôture VALIDÉ.
