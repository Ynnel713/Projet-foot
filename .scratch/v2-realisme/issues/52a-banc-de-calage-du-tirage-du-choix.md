# 52a: Banc de calage du tirage du choix du porteur

**Chantier :** `v2-realisme` (demande du propriétaire du 03/12/2026 : « Lance le 52 » ; ticket de correction proposé à la conclusion du `51`). Ticket `52` découpé (estimation au-delà de 2 h) : **`52a`** banc hors match et proposition de structure et de constantes ; **`52b`** correction du moteur et vérification en match. **Priorité :** P2. **Catégorie :** calibration (proposition chiffrée, moteur inchangé dans ce ticket).

**Constat (`51`, 100 matchs, PC, `main` `42b1540`) :** sans tirage frais, le porteur prend le meilleur choix dans 93 à 98 % des cas ; le tirage frais porte 88,6 % des mauvais choix. Deux défauts du tirage (`decision.choose_action`) :
- **Structure (C)** : une seule conduite, retenue parmi cinq, reçoit une erreur fraîche contre une dizaine de passes qui reçoivent chacune la leur ; le maximum des passes profite de leur nombre. Conduites choisies 40 % (41 % simulé) pour 55 % de conduites meilleur choix réel. L'autre extrême (une erreur par option, conduites comprises) en donne 71 % : les cinq directions ont souvent la même valeur (pas d'espace : garder le ballon), cinq tickets.
- **Amplitude (D)** : le tirage seul, structure actuelle, donne 55 / 58 / 60 / 60 / 66 % de meilleur choix par tranche de Decisions pour une courbe validée de 49 / 59 / 68 / 79 / 88 % (`_ERROR_POINTS`, réglé le 04/11/2026, avant la multiplication des options).

**What to build :** un banc hors match, sans changer le moteur :
1. **Export des situations** : le relevé du `51` (`scripts/mesure_ecart_meilleur_choix.py`) écrit, pour chaque décision, ce dont le tirage a besoin : type et valeur réelle de chaque option, point de chaque conduite, valeur perçue (couches (p)), Decisions et écart-type relatif de l'erreur (`perception_error`, Composure et gêne comprises). Deux échantillons : **calage** matchs 0-19, **contrôle** matchs 20-39 (graines d'audit).
2. **Structures candidates** (toutes gardent l'erreur par direction tenue pendant la possession, `felt`) :
   - **S0** actuelle : une conduite retenue avec `felt`, puis une erreur fraîche par option ;
   - **S1** une erreur par option, conduites comprises (la conduite garde son erreur `felt`, pas de second tirage) ;
   - **S2** comme S1, mais les directions de conduite qui aboutissent à la même valeur (moins de 1 % d'écart) ne comptent qu'une fois ;
   - **S3** comparaison par famille : la meilleure conduite perçue contre la meilleure passe perçue, chacune avec la même règle de maximum (même nombre de tirages effectifs : chaque famille réduite à ses options distinctes), puis le tir.
3. **Critère de structure** sur le calage : part des conduites choisies sous tirage, comparée à la part des conduites meilleur choix réel.
4. **Amplitude** : pour la structure retenue, nouveaux repères de `_ERROR_POINTS` (mêmes notes 11 / 40 / 55 / 75 / 99) cherchés par dichotomie pour que le taux simulé tienne la courbe validée ; vérifiés sur l'échantillon de contrôle.
5. **Proposition au propriétaire** : structure et valeurs de `_ERROR_POINTS`, avec leurs effets attendus ; aucune valeur codée dans le moteur ici (`52b`).

**Attributs :** Decisions (amplitude), Composure (multiplicateur sous pression, inchangé), Anticipation (inchangée).

**Blocked by :** `51` (livré). **Bloque :** `52b`.

**Status:** livré (03/12/2026), validé expert + QC (réserves A1 à A3 acceptées par le propriétaire)

## Seuils de mesure (validés par le propriétaire le 03/12/2026 : « Je valide »)

| Mesure | Seuil proposé |
|---|---|
| Structure acceptable | part des conduites choisies sous tirage à ± 5 points de la part des conduites meilleur choix réel, en tout et dans chaque tranche de Decisions (calage) |
| Choix entre structures acceptables | la plus simple (ordre S1, S2, S3) ; S0 seulement si elle passe le critère |
| Amplitude calée | taux simulé de meilleur choix à ± 3 points de la courbe validée dans chaque tranche (calage), ± 5 points sur le contrôle |
| Tranches de Decisions | 0-40, 40-55, 55-65, 65-75, 75-100 (comme aux `50` et `51`) |
| Repères de `_ERROR_POINTS` | mêmes notes (11, 40, 55, 75, 99), décroissants avec la note |
| Échantillon | calage : matchs 0-19 ; contrôle : matchs 20-39 ; Ligue 1, graines d'audit, PC ; 200 tirages par décision |
| Moteur inchangé | mêmes empreintes avec et sans relevé (test du `51`) |

## Estimation

| Poste | Durée |
|---|---|
| Analyse (structures, dichotomie par repère) | 20 min |
| Développement (export des situations, banc des quatre structures, calage) | 1 h |
| Tests (structures sur situations construites, export) | 20 min |
| Intégration et vérifications (calage, contrôle, proposition) | 30 min |
| **Total (travail effectif)** | **2 h 10** |

Confiance : moyenne (le calage peut ne pas converger si une structure plafonne sous la courbe chez les meilleurs joueurs ; la proposition le dirait). Temps machine, non compté : export de 40 matchs (environ 6 min, PC), calage hors match (quelques minutes), suite complète (environ 2 min).

## Acceptance criteria

- [x] Seuils de mesure validés par le propriétaire avant le code
- [x] Moteur inchangé (mêmes empreintes avec et sans relevé : test du `51` inchangé et vert ; export : 0 incohérence du recalcul sur 99 952 décisions)
- [x] Part des conduites choisies par structure (S0 à S3), en tout et par tranche de Decisions, comparée à la part réelle
- [x] Repères de `_ERROR_POINTS` calés pour la structure retenue, taux par tranche sur calage et contrôle (S2 : aucune structure ne passe tous les critères, voir Résultats)
- [x] Proposition chiffrée au propriétaire (structure, constantes, effets attendus)
- [x] Suite complète au compte attendu : 3 939 passés, 5 ignorés (NLG), 2 min 34, PC = 3 928 + 11 tests du banc

## Réalisé (03/12/2026, PC)

- Relevé du `51` (`scripts/mesure_ecart_meilleur_choix.py`) : option `--export` ; pour chaque décision, types des options, valeurs réelles en part de la meilleure, multiplicateur de l'erreur sous pression (`perception_error` avec et sans gêne), échelle de l'écart-type, Decisions et meilleur type. Sans `--export`, rien ne change.
- Banc `scripts/banc_tirage_choix.py` : structures S0 à S3 vectorisées. Pour chaque situation, le taux de meilleur choix et la part des conduites sont calculés sur une grille de 48 écarts-types (200 tirages, mêmes tirages pour toutes les structures, générateur semé par sha256 du match et du rang). Calage des repères par descente par coordonnée et section dorée, dans des bornes 0,002 à 3,0, repères décroissants.
- **Précision sur S3** (sans changer les seuils) : « même règle de maximum » est réalisée en retirant au meilleur tirage de chaque famille ce que le maximum de k erreurs ajoute en moyenne (σ × E[max de k normales]). Sans cette correction, S3 serait identique à S2.
- Tests : `tests/test_banc_tirage_choix.py`, 11 tests (repères égaux à ceux du moteur, espérance du maximum, regroupement des conduites, structures sur des options égales, lecture et calage, export).
- Machine : export de 40 matchs en 6,6 min (99 952 décisions, `52a-export.txt`, situations dans `52a-situations.json`, local) ; banc en 8,1 min (`52a-banc.txt`) ; essai de repères à pente stricte (`52a-essai-reperes.py`, environ 2 min par passage).

## Résultats (`main` `cde9b7c`, PC ; calage : matchs 0-19, 50 618 décisions ; contrôle : matchs 20-39, 49 334)

**1. Part des conduites choisies, repères actuels (calage)** : conduites meilleur choix réel 55,7 %.

| Structure | 0-40 | 40-55 | 55-65 | 65-75 | 75-100 | Tout |
|---|---|---|---|---|---|---|
| Part réelle | 59,1 | 45,1 | 59,1 | 51,8 | 66,2 | 55,7 |
| S0 actuelle | 40,7 | 37,2 | 43,3 | 38,2 | 49,3 | 41,4 |
| S1 | 73,5 | 68,8 | 74,0 | 68,9 | 76,2 | 71,5 |
| S2 | 52,9 | 49,1 | 56,3 | 50,4 | 61,9 | 53,8 |
| S3 | 69,8 | 67,4 | 72,7 | 71,7 | 77,6 | 72,7 |

**2. Après calage de l'amplitude, structure par structure** (taux de meilleur choix ; écart à la courbe en points, calage / contrôle) :

| Structure | Repères calés (11 / 40 / 55 / 75 / 99) | Courbe ± 3 (calage) | Courbe ± 5 (contrôle) | Conduites ± 5, chaque tranche | Conduites, tout (calage) |
|---|---|---|---|---|---|
| S0 | 1,425 / 0,541 / 0,287 / 0,099 / 0,099 | oui | oui | **non** (− 6 à − 22) | 47,9 % |
| S1 | 3,0 / 1,334 / 0,351 / 0,109 / 0,109 | non | non | non (+ 6 à + 22) | 70,1 % |
| **S2** | 3,0 / 0,658 / 0,329 / 0,107 / 0,107 | **oui** | **oui** | **non, seulement 0-40** (− 13,4 calage, − 14,7 contrôle) ; autres tranches − 1,0 à + 3,0 (calage), − 1,4 à + 2,5 (contrôle) | **56,4 %** |
| S3 | 3,0 / 0,897 / 0,324 / 0,103 / 0,103 | non | non | non (+ 3 à + 21) | 71,2 % |

**Aucune structure ne passe tous les critères validés** (`structure retenue : None`). S2 en est très près. Elle tient la courbe sur le calage et le contrôle, et équilibre conduites et passes au total (56,4 % pour 55,7 %, contrôle 55,7 % pour 55,0 %) et dans quatre tranches sur cinq. Elle n'échoue que dans la tranche Decisions 0-40 (3,5 % des décisions) : avec une erreur aussi forte, le joueur choisit presque au hasard parmi ses options distinctes, et les passes sont plus nombreuses que les directions de conduite distinctes.

**3. Repères à pente stricte pour S2.** Le calage laisse les repères 75 et 99 égaux : un joueur à 99 ne déciderait pas mieux qu'un joueur à 75. Essai de repères décroissants jusqu'à 99 (calage / contrôle, écart à la courbe en points) :

| Repères (11 / 40 / 55 / 75 / 99) | 0-40 | 40-55 | 55-65 | 65-75 | 75-100 |
|---|---|---|---|---|---|
| calés : 3,0 / 0,658 / 0,329 / 0,107 / 0,107 | + 0,9 / + 3,2 | − 0,5 / − 1,3 | + 1,7 / + 1,9 | − 2,1 / − 2,3 | + 0,8 / + 1,0 |
| A : 3,0 / 0,66 / 0,33 / 0,12 / 0,06 | + 0,9 / + 3,2 | − 0,6 / − 1,4 | + 1,4 / + 1,6 | − 3,3 / − 3,6 | 0,0 / + 0,2 |
| **D : 3,0 / 0,66 / 0,33 / 0,11 / 0,06** | + 0,9 / + 3,2 | − 0,6 / − 1,4 | + 1,6 / + 1,8 | − 2,4 / − 2,6 | + 1,4 / + 1,6 |

D tient les deux critères de courbe (± 3 au calage, ± 5 au contrôle). Les conduites sont inchangées par rapport aux repères calés (56,4 % au calage).

## Proposition au propriétaire (rien n'est codé dans le moteur ici)

1. **Structure S2** : une erreur par option, chaque direction de conduite gardant son erreur pendant la possession (`felt`), sans second tirage. Les directions de conduite dont la valeur diffère de moins de 1 % de la meilleure ne comptent qu'une fois. **Exception à accepter** : critère « conduites à ± 5 points » manqué dans la tranche Decisions 0-40 (− 13 à − 15 points : les joueurs qui décident le plus mal passent un peu trop). Comportement jugé défendable (choix presque au hasard), 3,5 % des décisions.
2. **Amplitude `_ERROR_POINTS`** : (11 : 3,0), (40 : 0,66), (55 : 0,33), (75 : 0,11), (99 : 0,06), au lieu de (11 : 1,1), (40 : 0,42), (55 : 0,36), (75 : 0,26), (99 : 0,08). Erreur plus forte chez les faibles (40 et moins), nettement plus faible à partir de 75.
3. **Effets attendus en match** (`52b`), à vérifier :
   - meilleur choix suivi d'environ 50 / 58 / 69 / 77 / 89 % par tranche, contre 53 / 56 / 59 / 59 / 65 % aujourd'hui ;
   - conduites choisies d'environ 56 % au lieu de 40 %, donc moins de passes (environ − 25 % de décisions de passe).

     C'est un changement fort du jeu : passes réussies, possession, pertes au contact et tirs sont à surveiller dans la série appariée du `52b`. La perception en match (adversaires perçus, Anticipation) retire encore 1 à 3 points de meilleur choix (`51`).

Limites : banc sur valeurs réelles (le jeu décide sur valeurs perçues) ; situations figées (en match, plus de conduites changent les situations suivantes) ; « meilleur choix réel » au sens du moteur.

**Durée :** estimée 2 h 10 ; réelle environ 1 h 50 (− 15 %). Temps machine : export 6,6 min, banc 8,1 min, deux essais de repères (environ 4 min), suite 2 min 34.

## Comments

- 03/12/2026, passage 1 : expert APPROVED_WITH_RESERVATIONS ; QC VALIDÉ ; clôture VALIDÉ. Réserves A1, A2 et A3 acceptées par le propriétaire (« J'accepte A1, A2, A3 »).
  - A1 (réserve) : le repère 11 = 3,0 est la borne haute de la recherche, pas une valeur calée ; à ce niveau le choix est presque au hasard ; courbe tenue dans la tranche.
  - A2 (réserve) : règle de regroupement des conduites à fixer avant le `52b`, sur les valeurs perçues ; reportée dans le ticket `52b`.
  - A3 (réserve) : aucune structure ne passe tous les critères ; le `52b` ne démarre pas sans l'accord explicite du propriétaire sur l'exception de la tranche 0-40 et sur les cinq repères.
  - A4 (facultatif) : S3 n'a pas été construite exactement comme le ticket l'annonçait (passes non regroupées, biais du maximum retiré) ; sans conséquence, S3 n'est pas retenue.
  - A5 (facultatif) : marge étroite sur la tranche 65-75 (− 2,4 / − 2,6 avec D) ; envisager 0,10 au repère 75 si la série du `52b` le confirme.
  - QC, réserves non bloquantes : sortie de l'essai des repères D non archivée (chiffres dans le tableau 3) ; mesures non relancées par le QC.
