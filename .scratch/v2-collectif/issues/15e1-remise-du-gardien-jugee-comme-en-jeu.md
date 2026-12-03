# 15e1: Remise du gardien jugée comme une relance en jeu

**Découpé le 03/12/2026** du `15e` (décision du propriétaire : « Découper 15e1 + 15e2 »), priorité n° 1 du diagnostic `v2-realisme/44`. **Chantier :** `v2-collectif`. **Priorité :** P1. **Catégorie :** décision.

**Constat vérifié (03/12/2026, code de `main`) :** le receveur d'une remise est choisi par `restart.restart_target`, qui juge toute passe comme une passe au sol (`pass_success_probability` sans `lofted`, coupe en vol comprise), même au-delà de `restart.LONG_RESTART_M` (25 m), où la remise part en l'air (`restart.is_aerial`) et se joue en vol aérien (exécution déjà réglée par Kicking, `v2-attributs-restants/03c1`). En jeu, la relance longue (`decision`, ticket `15a`) est jugée en l'air, multipliée par `decision.LONG_BALL_WON` (retombée disputée), réservée aux postes hauts (`LONG_BALL_POSTES`) et à la portée de frappe du gardien (`keeper_kick_reach_m`). Le duel aérien existe désormais (`v2-realisme/15b1`, livré). Diagnostic `44` (100 matchs, PC) : sorties de but interceptées, 10 % des pertes près de son but ; relances longues perdues, 0,50 but par match.

**What to build :** pour une sortie de but tirée par le gardien, chaque receveur au-delà de `LONG_RESTART_M` est valorisé comme la relance longue en jeu : réussite de la passe en l'air (Kicking) × `LONG_BALL_WON`, seulement s'il est d'un poste haut et à portée de frappe du gardien ; les receveurs proches restent jugés au sol, comme aujourd'hui. Ajouter à la série l'indicateur « longs ballons du gardien gardés par son équipe » (retombée gagnée ou ballon gardé 3 s après), sorties de but et relances en jeu séparées.

**Attributs :** aucun nouveau (Kicking, Decisions déjà lus).

**Blocked by :** rien (`v2-realisme/15b1` et `v2-attributs-restants/03c1` livrés). **Bloque :** `15e2`, `v2-collectif/22a`.

**Status:** livré (03/12/2026), validé expert + QC (réserves A1 et A2 acceptées par le propriétaire) ; indicateur seul, changement du moteur retiré (décision du propriétaire du 03/12/2026 : « Retirer, garder l'indicateur »)

## Repères réels (cherchés le 03/12/2026)

- Ligue 1 : non trouvé.
- Premier League (Opta Analyst, 31/03/2025, https://theanalyst.com/articles/premier-league-goalkeeper-passing-habits-evolution-stats) : sorties de but gardées dans sa surface, 44,6 % en 2023-24, 50,7 % en 2024-25 ; longueur moyenne d'une sortie de but, 36,1 m en 2023-24, 33,3 m en 2024-25 (56 m en 2013-14).
- Premier League (Opta Analyst, 12/09/2025, https://theanalyst.com/articles/premier-league-2025-26-trends-tactics-long-throws-long-balls-kick-offs) : passes du gardien de 32 m ou plus, 46,6 % en 2023-24, 47,0 % en 2024-25.
- Part des longs ballons du gardien gardés par son équipe : non trouvé.

## Critères chiffrés proposés (à valider)

| Mesure | Critère |
|---|---|
| Scène | même receveur long, même valeur au choix d'une sortie de but et à la relance en jeu (passe en l'air × `LONG_BALL_WON`) ; receveur hors de portée (Kicking faible) jamais visé ; receveur à moins de 25 m inchangé |
| Part longue des sorties de but (au-delà de 25 m) | de 35 à 55 % (repère : environ 47 à 50 % en Premier League) ; environ 62 % avant (`03c1`, à remesurer) |
| Longs ballons du gardien gardés par son équipe | mesuré avant et après, sans fourchette (repère non trouvé) ; suite au `15e2` |
| Buts par match | pas de hausse : borne haute de l'intervalle à 95 % de l'écart (après − avant) sous + 0,3 |
| Déterminisme, suites | mêmes empreintes sur deux exécutions à graine fixée ; suite complète au compte attendu ; V1 inchangée |

Séries : 50 matchs appariés avant/après (`bench_series --processus 19`, PC).

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 15 min |
| Développement (choix du receveur, indicateur) | 35 min |
| Tests (scènes, indicateur) | 25 min |
| Intégration et vérifications (séries, rapport) | 30 min |
| **Total (travail effectif)** | **1 h 45** |

Confiance : moyenne. Hypothèses : `LONG_BALL_WON` inchangé (0,5) ; seules les sorties de but tirées par le gardien changent. Temps machine, non compté : deux séries de 50 matchs (environ 10 min chacune), suite complète (environ 2 min), PC.

Critères validés par le propriétaire le 03/12/2026 (« Je valide »).

## Réalisé (03/12/2026, PC)

**Essai du changement (retiré).** Dans `restart.restart_target`, sur une sortie de but du gardien, un receveur au-delà de 25 m était jugé comme la relance longue en jeu : passe en l'air (Kicking) × `LONG_BALL_WON`, poste haut (`LONG_BALL_POSTES`), à portée de frappe (`keeper_kick_reach_m`) ; scènes vertes (même jugement qu'en jeu, receveur hors de portée jamais visé, poste non haut jamais visé en long, remises courtes, touches et corners inchangés). Note : sur la base, la portée de frappe vaut 71,7 m à Kicking 35, 77,5 m à 60 et 81,9 m à 80 (et non 52,9 à 65,4 m comme au `03c1`, avant son report sur `portee`).

**Livré.** Indicateur de la série (`scripts/v2_indicators.py`, `long_ball_kept` et `Collector._keeper_long_balls` ; `scripts/measure_v2.py`) : longs ballons du gardien par match et part gardée par son équipe, sorties de but jouées long (au-delà de 25 m, rapprochées de leur événement du journal dans l'ordre) et relances longues en jeu séparées ; gardé si la première action qui tranche la possession (passe, tir, dégagement, touche longue en conduite, remise, but, ou perte de l'adversaire) revient à son équipe ; contrôle raté, duel, faute et hors-jeu ne tranchent pas. Tests : `tests/test_v2_indicators_longs_ballons_gardien.py` (2).

**Séries** (`bench_series --processus 19`, PC ; mesures dans `.scratch/v2-collectif/mesures/15e1-*.txt`, JSON locaux) :

| Mesure | Avant (100) | Après, version A (100) | Écart [IC 95 %] | Essai B, tous postes (50) |
|---|---|---|---|---|
| Buts par match | 6,22 | 5,93 | − 0,29 [− 0,95 ; + 0,37] | 6,68 (avant 6,68 ; écart 0 [− 0,85 ; + 0,85]) |
| Sorties de but jouées long | 60 % | 23 % | − 35 points [− 39 ; − 30] | 28 % |
| Longs ballons du gardien gardés, sortie de but | 64 % | 38 % | − 29 points [− 36 ; − 22] | 55 % |
| Longs ballons du gardien gardés, en jeu | 23 % (2,5 par match) | 25 % | + 2 points [− 6 ; + 10] | 24 % |
| Tirs par équipe | | | − 0,22 [− 0,94 ; + 0,50] | |

Sur 50 matchs, la version A donnait − 1,26 [− 2,08 ; − 0,44] but par match ; sur 100, l'écart n'est plus significatif : il venait surtout du hasard. L'essai B (tous les joueurs de champ à portée, même jugement en l'air) montre que la chute de la part longue ne vient pas de la limite de poste mais du jugement : une passe courte au sol vaut environ 0,9, une longue est comptée à moitié (`LONG_BALL_WON`), le gardien ne joue long que si la solution courte est pressée.

**Conclusion.** Le changement éloigne le moteur du réel (23 % de sorties de but longues contre environ 47 à 50 %) sans baisse mesurable des buts : retiré sur décision du propriétaire. L'indicateur reste et sert au `15e2` : jugée honnêtement, une sortie de but longue vers un attaquant n'est gardée que dans 38 % des cas, une relance longue du gardien en jeu dans 23 à 25 % (repère réel non trouvé). Pistes pour rapprocher la part longue du réel, hors de ce ticket : placement et pressing de l'adversaire sur les sorties de but, estimation de la retombée gagnée (`LONG_BALL_WON`), à rouvrir avec le `15e2`.

## Acceptance criteria

- [x] Critères chiffrés validés par le propriétaire avant le code
- [~] Même jugement d'une remise longue du gardien au choix qu'en jeu (scènes) — vérifié en scène pendant l'essai, changement retiré
- [x] Indicateur des longs ballons du gardien gardés, sorties de but et jeu séparés
- [ ] Part longue des sorties de but dans sa fourchette — non atteint (23 %, essai B 28 %) : changement retiré ; buts par match avec intervalle : − 0,29 [− 0,95 ; + 0,37] (100 matchs)
- [x] Moteur inchangé (aucune différence avec `main` dans `v2engine/`, empreintes donc identiques) ; suite complète : 3 896 passés, 5 ignorés (NLG), 0 échec, 2 min 19 en parallèle (PC, 03/12/2026) = 3 894 de l'`ecran-avant-match/05` + 2 tests de l'indicateur ; V1 inchangée

**Durée :** estimée 1 h 45 ; réelle environ 2 h 05 de travail effectif (+ 19 %, sous 30 % : essai B et confirmation sur 100 matchs ajoutés en cours de route). Temps machine : 54 min de séries (deux de 50 et une d'essai de 50, environ 6 min chacune ; deux de 100, 17,6 et 18,1 min) pour 20 min prévues : séries ajoutées sur décision du propriétaire.

## Comments

- 03/12/2026, passage 1 : expert APPROVED_WITH_RESERVATIONS ; QC VALIDÉ ; clôture VALIDÉ. Réserves A1 et A2 acceptées par le propriétaire : « J'accepte A1 et A2 ».
  - A1 (réserve) : l'indicateur ne suit pas la phrase « ballon gardé 3 s après » du What to build : il retient la première action qui tranche la possession (ballon reçu puis perdu au premier contact : perdu ; gardé puis perdu à 2 s : gardé). Définition livrée acceptée ; le `15e2` la reprend telle quelle.
  - A2 (réserve) : objectif principal non atteint (part longue des sorties de but hors fourchette, critère de scène `[~]`) ; statut « indicateur seul, changement retiré » ; le `15e2` reprend le critère de part longue.
  - A3 (facultatif) : un coup franc lobé du gardien est journalisé en relance longue et compté « en jeu » ; rare, effet négligeable.
  - QC, réserves non bloquantes : fichiers de mesure non relus ; fins de ligne non contrôlées (diff sans changement de fin de ligne).
