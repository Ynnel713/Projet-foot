# 57e: Tirs après une récupération haute : lieu, délai, défense en place ; mesure préalable du 10m1

**Chantier :** `v2-realisme` (demande du propriétaire du 04/12/2026 : « go et lance le 57e » ; « On fait beaucoup de diagnostics là mais il faut prendre en compte qu'on a encore bcp de ticket à traiter »). **Priorité :** P2. **Catégorie :** mesure (outil de relevé, moteur inchangé). **Dernier diagnostic de la série `55`-`57`** : il conclut sur un ticket de correction **déjà prévu** à la feuille de route, sans nouveau diagnostic.

**Constat (`57c`, `57d`, PC, 100 matchs) :**
- les tirs non servis au sens strict (récupération, rebond, conduite après une récupération) convertissent 20,2 %, 3,01 fois le repère indicatif de 6,71 % ; ils portent environ 0,86 but de trop par match ;
- 74 % des tirs pris juste après une récupération partent sans défenseur dans le cône (`57c`) ;
- les conduites après une passe convertissent comme le réel (14,1 %) : le duel passif (`57d`) n'est pas le levier.

**Tickets de correction déjà prévus qui pourraient porter la correction :**
- `10m1` (hauteur de repli à la perte) : à la perte, le bloc suit le ballon vers l'avant au lieu de reculer. Ce ticket est bloqué par une mesure préalable de 20 matchs, que ce ticket fait (volet 3).
- `10m2` (resserrement en largeur à la perte) ;
- `10n` (validation des transitions).

Côté duel, sans lien direct avec l'excès de buts (`57d`) : `04p` (pression cumulée), `10o` (cadrage et temporisation), `04r` (état du défenseur face au dribble), `11n` (ballon échappé après contact), `11t` (ballon disputé au sol), `04j` (tacle glissé), `08g` (posture du défenseur).

**Repère réel (R-turnover), Opta Analyst, extraits du moteur de recherche (pages non lues en entier) :**
- une récupération haute (« high turnover ») est une possession gagnée en jeu à 40 m ou moins du but adverse ;
- Premier League : 16,7 par match en 2023-24, 11,5 en 2025-26 (saison en cours à la date de l'article) ;
- part terminée par un tir : 17 % (2023-24), 16,4 % (2024-25), 14,9 à 16,1 % (2025-26) ;
- 2,5 récupérations hautes terminées par un tir par match en 2024-25, dont 0,3 but ;
- conversion de ces tirs : 13,0 %, la plus haute jamais relevée (point d'étape de 2024-25).
- Sources : https://theanalyst.com/articles/premier-league-pressing-stats-too-good et https://www.premierleague.com/en/news/4426039/opta-analyst-on-long-balls-long-throws-key-tactical-trends-spotted-in-2025-26-season.
- « Par match » peut se lire pour les deux équipes réunies ou par équipe : les volumes sont informatifs. Le verdict (h) porte sur une part, qui ne dépend pas de cette lecture ; le verdict (g) prend la lecture la plus large (0,3 par équipe, soit 0,6 but par match).

**Hypothèses :**
- **(h) La récupération haute mène trop souvent au tir** : à la perte, l'équipe ne se replace pas.
- **(g) Elle rapporte trop de buts.**
- **(c) Défense absente** : au moment du tir qui suit une récupération, peu de défenseurs sont derrière le ballon, moins qu'au moment d'un tir servi.

**What to build :**
1. Relevé `scripts/mesure_recuperations.py`, moteur inchangé. Il lit la trace et l'`observer` prévu par `simulate_match`, en lecture seule, sans enveloppe sur le moteur ; l'empreinte reste la même avec et sans relevé.
   - **Récupération** : un événement `PERTE` du journal (tacle, conduite, rotation, passe interceptée, contrôle, dégagement). Lieu : le ballon à cet instant (piste du ballon). Les ballons libres ramassés sans perte au journal ne sont pas comptés ; c'est une limite.
   - **Séquence** : de la récupération à l'événement suivant parmi un tir de l'équipe qui récupère (séquence terminée par un tir), une perte, une remise en jeu, une faute, un hors-jeu, un tir adverse.
   - **Derrière le ballon** : joueurs de champ de l'équipe qui a perdu le ballon plus près de leur but que le ballon (en x), à la récupération et au tir.
2. Analyse, IC 95 % par match :
   - récupérations hautes par match, part terminée par un tir, buts par match, conversion de ces tirs ;
   - même lecture pour toutes les récupérations, par tranche de distance au but adverse ;
   - délai médian de la récupération au tir ;
   - défenseurs derrière le ballon à la récupération et au tir, comparés aux tirs servis.
3. **Mesure préalable du `10m1`** (prérequis bloquant posé par le propriétaire le 26/11/2026) : du premier instant où un adversaire de champ est à 3 m ou moins du porteur en jeu (`PRESSED_M`), jusqu'à l'issue. Issues possibles :
   - récupération (le ballon passe à l'adversaire) ;
   - ballon joué (passe, tir, ballon lâché) ;
   - pression levée (plus aucun adversaire à 3 m, le porteur garde le ballon ; cela comprend l'élimination du presseur).
   On rapporte la médiane et la distribution de cette durée, et on la compare à `MAX_REACTION_S` = 1,0 s. Sur 100 matchs, au-delà des 20 demandés.
4. Conclusion chiffrée. Le ticket de correction proposé est pris dans la feuille de route (`10m1`, `10m2`), avec ses constantes, ou bien la piste est écartée.

**Attributs :** aucun (mesure).

**Blocked by :** `57d` (livré). **Débloque :** la mesure préalable du `10m1`.

**Status:** livré (04/12/2026), validé expert + QC

## Seuils de mesure (validés par la consigne permanente du propriétaire du 03/12/2026 : « Considéré que je valide toujours tes recommandations et les avis d'expert »)

| Mesure | Seuil |
|---|---|
| (h) récupération haute qui mène au tir | part d'au moins 1,25 fois 17 % (21,3 %), avec IC 95 % par match au-dessus de 17 % |
| (g) buts après une récupération haute | au moins 1,25 fois 0,6 but par match (0,75), avec IC au-dessus de 0,6 |
| (c) défense absente | défenseurs derrière le ballon au tir après une récupération, comparés aux tirs servis : retenue si l'écart est d'au moins 1 joueur en moyenne avec IC de l'écart au-dessus de 0 |
| Volume de récupérations hautes | face à 11,5 à 16,7 par match : informatif |
| Mesure préalable du `10m1` | médiane et distribution de la durée sous pression, par issue : informatif ; proposition de confirmer ou d'ajuster 1,0 s |
| Intervalles | rééchantillonnage des matchs (2 000 tirages, graine sha256 fixe) |
| Échantillon | 100 matchs de Ligue 1, graines d'audit 0 à 99, PC, `--processus 10` |
| Moteur inchangé | mêmes empreintes avec et sans relevé (test sur 8 min de jeu) |

## Estimation

| Poste | Durée |
|---|---|
| Analyse (repère, définitions, lecture du journal) | 25 min |
| Développement (relevé, séquences, mesure préalable, analyse) | 50 min |
| Tests (lignes construites, moteur inchangé) | 20 min |
| Intégration et vérifications (relevé, conclusion, constantes du ticket de correction) | 25 min |
| **Total (travail effectif)** | **2 h** |

Confiance : moyenne. Découpage : examiné. La mesure préalable du `10m1` utilise le même relevé ; la séparer coûterait une seconde série de matchs. Temps machine, non compté : relevé de 100 matchs (environ 25 min, 10 processus), suite complète (environ 3 min).

## Résultats (PC, 04/12/2026)

Relevé `scripts.mesure_recuperations 100 --processus 10` (graines 0 à 99, 20,8 min) : `mesures/57e-releve.json`, sortie `mesures/57e-recuperations.txt`. Moteur inchangé : même empreinte avec et sans relevé sur 8 min de jeu (`tests/test_mesure_recuperations.py`).

**Récupérations hautes** (à 40 m ou moins du but adverse), IC 95 % par match :

| Mesure | Moteur | Repère R-turnover | Rapport |
|---|---|---|---|
| Par match | 24,3 [23,3 ; 25,4] | 11,5 à 16,7 | 1,5 à 2,1 |
| Part terminée par un tir | **30,1 % [28,3 ; 32,0]** | 14,9 à 17 % | 1,77 |
| Buts par match | **1,38 [1,14 ; 1,65]** | 0,3 (0,6 au plus large) | 2,3 à 4,6 |
| Conversion de ces tirs | 18,9 % [15,9 ; 21,8] | 13,0 % | 1,45 |
| Délai médian de la récupération au tir | 4,9 s | — | — |
| Distance moyenne de ces tirs | 14,0 m | — | — |

Toutes les récupérations, par distance au but adverse :

| Distance | Par match | Suivies d'un tir | Suivies d'un but |
|---|---|---|---|
| Moins de 25 m | 4,7 | 62,7 % | 16,1 % |
| 25 à 40 m | 19,4 | 22,6 % | 3,2 % |
| 40 à 70 m | 127,6 | 8,8 % | 1,4 % |
| 70 m et plus | 69,5 | 5,5 % | 0,8 % |

**Défense en place** : l'équipe qui perd le ballon haut n'a que 3,16 joueurs de champ derrière le ballon. Au tir qui suit une récupération, il en reste 1,60 [1,55 ; 1,66], contre 2,03 [1,95 ; 2,11] au tir servi : un écart de 0,43 [0,36 ; 0,50].

**Durée sous pression (mesure préalable du `10m1`)** : 1 177 épisodes par match, où un adversaire de champ arrive à 3 m ou moins du porteur en jeu.

| Issue | Part | Médiane | Quartiles | Résolus en 1 s ou moins |
|---|---|---|---|---|
| Toutes | 100 % | 1,4 s | 0,9 / 2,5 s | 34 % |
| Récupération | 3 % | 1,8 s | 1,0 / 2,7 s | 27 % |
| Ballon joué | 89 % | 1,5 s | 0,9 / 2,5 s | 31 % |
| Pression levée | 8 % | 0,9 s | 0,5 / 1,6 s | 59 % |

### Verdicts

- **(h) retenue** : 30,1 % des récupérations hautes se terminent par un tir, 1,77 fois le repère, IC entièrement au-dessus de 17 %.
- **(g) retenue** : 1,38 but par match après une récupération haute, IC au-dessus de 0,6, même à la lecture la plus large du repère. C'est l'essentiel de l'excès de buts mesuré au `56` (1,83 par match) : entre 0,8 et 1,1 but de trop par match, selon la lecture du repère.
- **(c) non démontrée, comparaison non disjointe** (réserve A1 de l'expert). L'écart mesuré est de 0,43 joueur seulement. Mais les tirs servis de référence comprennent ceux qui suivent une récupération : environ 70 % des tirs suivent une récupération. Les deux groupes se recouvrent, ce qui tire l'écart vers 0. Le constat robuste est ailleurs : la récupération haute est trop fréquente (24,3 par match) et mène trop vite au tir (médiane 4,9 s). Point à surveiller : 2,03 joueurs de champ seulement derrière le ballon au tir servi, ce qui suggère un repli général insuffisant.
- **Mesure préalable du `10m1`** : sur 1 s, seul un épisode sous pression sur trois est résolu. **Proposition : 1,5 s**, environ la médiane de tous les épisodes (1,4 s) et des ballons joués (1,5 s). C'est une **proposition à revérifier** (réserve A2 de l'expert). La mesure porte sur tous les porteurs pressés, sans regarder s'ils progressent. La règle du `10m1` ne vise que le porteur adverse après une récupération, pressé sans progresser ni passer. « Deux épisodes sur trois » est donc une borne haute de sa fréquence de déclenchement. Au lancement du `10m1` : mesurer la fréquence réelle de déclenchement, puis la vérifier par les critères avant/après.

## Conclusion

L'excès de buts du moteur se concentre sur les **pertes de balle dans son propre tiers** : 24,3 récupérations hautes par match, dont 30 % finissent par un tir et 1,38 but. L'équipe qui perd le ballon n'a que 3 joueurs de champ derrière lui, et le tir part 5 s plus tard. Le duel du porteur (`57d`) et le gardien (`57b`) ne sont pas les leviers.

**Correction proposée, prise dans la feuille de route (aucun nouveau diagnostic) :**
1. **`10m1`, hauteur de repli à la perte.** Aujourd'hui, à la perte, le bloc avance avec le ballon. Le ticket le fait reculer vers une hauteur en retrait, jusqu'à ce que le ballon soit contenu. Sa mesure préalable est faite ici, avec la constante proposée de 1,5 s (au lieu de 1,0 s). Les autres constantes (profondeur de repli, vitesse de remontée) restent à proposer au lancement du ticket. Critères ajoutés : récupérations hautes suivies d'un tir de 30 % vers 17 % au plus, buts après une récupération haute de 1,38 vers 0,6 par match au plus.
2. Le volume de récupérations hautes (24,3 contre 11,5 à 16,7 ; surestimé d'environ 10 à 15 %, car « haute » est lue en distance à la ligne de but et non au but comme chez Opta) relève de la relance sous pression. Tickets déjà prévus : `v2-collectif/15b3` (lecture du pressing et délai après le contrôle) et `v2-collectif/15e2c` (choix court ou long des sorties de but). À traiter après le `10m1`, si le volume reste hors repère.
3. Point d'ordre : le `10m1` est placé par le propriétaire (26/11/2026) après `13a` (consignes d'équipe, fondation) et `09f` (attaquant qui reste haut), pour une raison d'ordre et non de technique. Lancer le `10m1` avant ces deux tickets demande l'accord du propriétaire.

## Acceptance criteria

- [x] Seuils de mesure validés avant le code
- [x] Moteur inchangé (mêmes empreintes avec et sans relevé)
- [x] Récupérations hautes : volume, part terminée par un tir, buts, avec IC 95 % par match ; verdicts (h) et (g)
- [x] Défenseurs derrière le ballon, à la récupération et au tir ; verdict (c)
- [x] Mesure préalable du `10m1` : médiane et distribution de la durée sous pression, par issue
- [x] Conclusion chiffrée, ticket de correction pris dans la feuille de route (constantes proposées)
- [x] Suite complète passée, compte comparé à l'attendu (PC, en parallèle, 2 min 31 : 3 971 passés, 5 ignorés, soit 3 966 + 5 tests ajoutés)

## Durée

Estimé 2 h ; réel environ 1 h 45 (− 12 %), non chronométré, estimé après coup. Temps machine hors total : relevé de 100 matchs (20,8 min, 10 processus), essai de 2 matchs (1,2 min), suite complète (2 min 31).

## Comments

- **04/12/2026, passage 1** : expert APPROVED_WITH_RESERVATIONS, QC VALIDÉ, clôture VALIDÉ (base `2e42395`, fichiers `scripts/mesure_recuperations.py`, `tests/test_mesure_recuperations.py`).
  - Réserve A1 : le rejet de (c) reposait sur deux groupes qui se recouvrent (environ 70 % des tirs suivent une récupération). Reformulé en « non démontrée ». Si le `10m1` réutilise ce relevé, le groupe de référence doit être disjoint.
  - Réserve A2 : 1,5 s repose sur une borne haute et sur une autre population que celle de la règle du `10m1`. Marqué comme proposition à revérifier au lancement du `10m1`.
  - Facultatifs : A3, « haute » lue en distance à la ligne et non au but (volume surestimé d'environ 10 à 15 %) : mentionné ; A4, ticket `10m1` contradictoire sur son blocage : corrigé ; A5, `_SHOTS` redondant, sans effet : laissé.
  - À surveiller : 2,03 joueurs de champ seulement derrière le ballon au tir servi, peut-être un défaut de repli général.
  - QC, non bloquants : repères Opta en extraits ; ballons libres hors journal (signalés).
  - Réserves A1 et A2 acceptées par la consigne permanente du propriétaire du 03/12/2026 : « Considéré que je valide toujours tes recommandations et les avis d'expert ainsi que les commit et push si les conditions le permettent donc ne me sollicite pas ».

