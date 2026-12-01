# 43b1: Règle de déclenchement et rôle « attaque de la surface »

**Report sur la base (01/12/2026).** Ticket codé et livré sur la branche `claude/festive-bohr-1khrhb` sous le numéro `v2-realisme/31b1` (renuméroté `43` à la fusion, `fusion-sur-main/01a`), reporté sur la base par `fusion-sur-main/05b` : texte, critères et commentaires repris de la branche ; les chiffres des commentaires, les fichiers de mesure et les renvois aux paragraphes de `docs/INDICATEURS_V2.md` sont ceux de la branche (cloud) ; mesures de la base (PC) : ticket `fusion-sur-main/05b` et `docs/INDICATEURS_V2.md`. Adaptation au report : le point de réception d'une passe en cours (`_reception_point`) est celui du rôle de receveur de la base (`anticipation.receiving_point`) ; le test de la relance à la main garde la version de la base (déjà plus robuste que la correction du `43b1`).

**Chantier :** `v2-realisme` (découpé du `43b` le 30/11/2026, décision du propriétaire). **Priorité :** P1. **Catégorie :** décision.

**What to build:** les constantes et précisions validées au `43b` (30/11/2026), branchées comme le recommande l'architecte (30/11/2026) :
- module `v2engine/attaque_surface.py` : sélection par équipe, une fois par pas, dans la boucle de match (sur le modèle de `select_attackers`), sans tirage ; désignation stable, état sur `BallState`, remis à zéro à la perte ; trace des désignations ; même appel dans `tests/scenes.py::run` ;
- `decision.py` : distance à la zone de centre (fonction moteur) ;
- `cerveau.py` : rôle `ATTAQUE_SURFACE` (« attaque de la surface »), ajouté aux rôles offensifs ; pris par le désigné dans `_runs_or_holds` après son délai d'appel (Off the Ball, `player_call_delay_s`, sans délai s'il appelait déjà ou en contre-attaque), désignés exclus du classement des appelants (`CALLER_CAP` inchangé, comptés à part) ; branche de `decide` : cible recalculée à chaque pas, un seul tirage `respects_the_line` par désignation, intensité `run_intensity` (sprint en contre-attaque), sans écrire dans `runs` ;
- `GLOSSARY.md` : le rôle.

**Attributs :** aucun nouveau (délai d'appel, intensité et respect de la ligne existants : Off the Ball).

**Blocked by:** `43b0`. **Bloque :** `43b2`.

**Status:** livré par report (01/12/2026, `fusion-sur-main/05b`) ; sur la branche : livré (30/11/2026), validé expert + QC

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 20 min |
| Développement | 55 min |
| Tests unitaires et comportementaux | 35 min |
| Intégration et vérifications | 20 min |
| **Total (travail effectif)** | **2 h 10** |

Confiance : moyenne (plan détaillé de l'architecte). Hypothèses : analyse en grande partie faite avec l'architecte ; tests existants peu touchés (sélection dans la boucle, pas dans `interpret`). Temps machine, non compté : suite complète (environ 17 min).

## Acceptance criteria

- [ ] Scène : ailier droit avec le ballon dans la zone de centre : après le délai d'Off the Ball, exactement 2 désignés (avant-centre, ailier gauche) prennent « attaque de la surface » ; 3 en surnombre près de la surface ; jamais le porteur, le gardien ni un défenseur
- [ ] Scène : porteur au centre à plus de 15 m de la zone : personne ; conduite vers la zone à 15 m ou moins : déclenché ; conduite qui s'en éloigne : non ; passe vers un receveur dans la zone : déclenché avant la réception
- [ ] Scène : porteur sorti de la zone : rôle tenu 2 s puis rendu ; ligne haute : cible ramenée à la ligne pour qui la respecte ; en dernier tiers, encore jusqu'à 3 appelants en plus des désignés
- [ ] Déterminisme : mêmes empreintes sur deux exécutions à graine fixée ; aucun tirage dans le module global `random` ; aucune note lue hors du registre
- [ ] Suite complète passée, compte rapporté ; durée réelle relevée

## Comments

**Implémentation (30/11/2026).**
- `v2engine/attaque_surface.py` (nouveau) : `select_box_attackers` (sélection par équipe, une fois par pas, sans tirage), `triggered`, `cross_zone_distance`, `box_target` (cible provisoire, 2 m à l'intérieur de la surface). Écart au plan : la distance à la zone de centre est dans ce module et non dans `decision.py`, qui reste inchangé.
- `BallState` : `box_attack`, `box_triggers`, `box_onside`, `box_restart_taker`. Trace : `BoxAttackRecord` (`MatchTrace.box_attacks`). Boucle de match et `tests/scenes.py::run` : sélection juste après celle du ballon aérien. Sur la base (`fusion-sur-main/05b`) : sélection après la couverture de la profondeur (la base choisit les joueurs du ballon aérien au lancement, pas à chaque pas).
- `cerveau` : rôle `ATTAQUE_SURFACE`, entrée en tête de `_runs_or_holds` (délai d'appel d'Off the Ball, sauf s'il appelait déjà ou hors construction), désignés exclus du classement des appelants ; branche de `decide` : cible recalculée à chaque pas, ramenée à la ligne du hors-jeu s'il la respecte (un tirage par désignation), ancien appel retiré de `runs`.
- `GLOSSARY.md` : le rôle.

**Décisions du propriétaire pendant l'implémentation (30/11/2026)**, sur des points relevés par le relecteur de code :
- remises en jeu : « Pas sur touche ni corner direct » : le tireur d'une touche ou d'un corner qui garde le ballon ne déclenche pas ; une touche ou un corner joués courts vers un coéquipier dans la zone déclenchent ; le coup franc excentré déclenche ;
- sprint en contre-attaque : « Oui, même règle » : seulement pour un désigné devant le ballon, comme un appel.

**Revue de code (`simulafoot-reviewer`, 30/11/2026)** : aucun défaut bloquant dans le moteur ; trois tests passaient même sans la règle visée (exclusion des appelants, nombre fixé, scène complète) : renforcés, et vérifiés par mutation (chaque test échoue quand sa règle est retirée). Autres points traités : commentaire déplacé, glossaire, sprint devant le ballon, ancien appel retiré de `runs`, remises en jeu, couverture ajoutée (tirage du hors-jeu par désignation, joueur écarté pour hors-jeu, ordre de priorité, ballon mort, trace, passe hors de la zone).

**Test existant adapté** (sur la branche ; sur la base, `fusion-sur-main/05b`, le test garde sa version de la base, déjà plus robuste) : `tests/test_v2engine_relance_a_la_main.py::test_the_ball_stays_in_his_hands_from_one_step_to_the_next_and_leaves_with_the_ball` cherchait un ballon en main sur une seule graine de 15 min ; la règle change les tirages et le seul arrêt capté de cette graine disparaît. Vérifié sur 4 matchs de 30 min : ballon en main dans 2 matchs sur 4, avec ou sans la règle (événement rare, pas une régression). Le test essaie désormais jusqu'à 6 graines et vérifie l'invariant « jamais en main sans le ballon » sur tous les matchs joués (93 s au lieu d'environ 15 s).

**Contrôle sur un match de 90 min** (graine du banc 0, `scripts/mesure_centres.py`) : coéquipiers dans la surface à l'entrée dans la zone 0,23 → 0,44, à 2 s 0,33 → 0,71, au départ du centre 1,33 → 2,5 ; décisions sans cible 77,7 % → 74,5 % ; centres 3 → 1 par équipe sur ce match. Un seul match : indicatif ; série au `43b2`.

## Clôture

Durée réelle : 2 h 40 de travail effectif (analyse 25 min, développement 60, tests 45, vérifications et documentation 30), pour 2 h 10 estimées (+ 23 %, sous le seuil de 30 %) ; le surplus vient des tests renforcés après la revue de code (vérification par mutation) et de l'enquête sur le test du gardien (ballon en main), qui s'est révélée une fausse alerte. Temps machine hors total : deux suites complètes (17 min chacune), match de contrôle de 90 min, quatre matchs de 30 min (comparaison du ballon en main).

**Revue de clôture, passage 1 (30/11/2026)** : expert APPROVED, sans réserve. Points facultatifs pour la suite : un désigné déjà dans la surface reste à sa place (cible provisoire, `43c`) ; `tests/scenes.py::run` n'appelle pas encore la sélection du ballon aérien (antérieur, à aligner au `43c`) ; à surveiller au `43b2` : centres par équipe, présence dans la surface au départ du centre, buts encaissés en transition, hors-jeu des désignés.
QC VALIDÉ (réserves non bloquantes : import local de `cerveau`, imports non triés) ; clôture VALIDÉ.
