# 04a1: Préalables du 15a2 de main : passes longues réussies (A2) et touches par match (A4)

**Découpé du 04 le 29/11/2026** (décision du propriétaire : « 04a1 puis 04a2 »).

**What to build:** lever les deux préalables du `v2-realisme/15a2` (réserves A2 et A4 du `15a1`, acceptées par le propriétaire le 28/11/2026) : (A2) sourcer le repère réel de réussite des passes longues (environ 50 %, avancé de mémoire au 15a1), à en faire un critère chiffré de la série du 04a2 ; (A4) expliquer, chiffres en main, l'écart des touches par match au réel (base : 11,96 ; repère ≈ 42, fourchette 30 à 55, `docs/INDICATEURS_V2.md`), sans correction ici : une cause chiffrée et le ticket qui la traitera.

**Blocked by:** 03.

**Bloque :** 04a2.

**Estimation** (29/11/2026) : A2 recherche et lecture des sources 25 min ; A4 analyse des séries existantes et mesure ciblée 35 min ; rédaction et clôture 15 min ; total 1 h 15 ; confiance faible (cause des touches inconnue). Temps machine à part : une mesure ciblée de 20 matchs au plus si les séries ne suffisent pas.

**Status:** livré (29/11/2026), validé expert + QC

## Acceptance criteria

- [x] A2 : repère sourcé (source, compétition, saison, définition de « passe longue ») ou « non trouvé » avec les recherches faites ; critère chiffré proposé pour le 04a2
- [x] A4 : décomposition chiffrée des sorties en touche par geste (événement du journal qui précède la remise ; le dernier joueur à toucher n'est pas mesuré, une passe effleurée reste comptée « passe ») et cause de l'écart ; ticket de suite nommé. Libellé corrigé au passage 2 (« qui touche en dernier » n'était pas mesuré) ; cause : deux hypothèses chiffrées, la part de chacune dans l'écart n'est pas établie (voir Résultats)
- [x] Aucun code moteur modifié

## Résultats (29/11/2026)

**A2, passes longues réussies (repère réel).** Définition Opta : passe longue = passe de plus de 35 yards (32 m), la même borne que le banc du moteur (`passes longues`, plus de 32 m). Repères trouvés :
- Premier League, analyse de données Opta (2018, saison partielle, 35 yards et plus) : 47,3 % des passes longues réussies en moyenne par équipe (Chelsea 61,2 %) ; sources : [Sports Illustrated](https://www.si.com/soccer/2018/11/23/surprising-statistics-reveal-chelsea-and-manchester-city-best-long-ball-premier-league-sides), [Planet Football](https://www.planetfootball.com/quick-reads/chelsea-man-city-liverpool-revealed-as-premier-leagues-best-long-passers) ;
- Premier League, données de type Opta compilées par Squawka : 2024-25, 656 réussies pour 1 274,1 tentées par 90 minutes (toutes équipes), soit 51,5 % ; 2025-26 (partielle), 689,5 pour 1 395,4, soit 49,4 % (calculs de la session à partir des totaux ; [Squawka](https://www.squawka.com/en/?p=1403224)) ;
- fbref, tables des cinq grands championnats (lignes d'équipes, borne de « long » à vérifier sur fbref) : de l'ordre de 50 % (lignes lues à 50,1 % et 51,9 % en 2022-23) ; [fbref](https://aws.fbref.com/en/comps/Big5/2022-2023/passing/squads/2022-2023-Big-5-European-Leagues-Stats).
Repère retenu : **environ 50 % (47 à 52 %)**, passes de plus de 32 m, Premier League, saisons 2018 à 2025-26. Moteur (séries de la fusion) : 69 à 72 % (`passes longues réussies (part)` : 69,0 % sur la base `4178d8c`, 72,4 % après le `fusion-sur-main/03`). **Critère proposé pour le 04a2** (au propriétaire, avant son code) : part des passes longues réussies rapportée avant / après ; la sélection ne doit pas l'éloigner du repère (écart apparié ≤ + 2 points, sinon expliqué) ; le niveau (environ 70 % contre 50 %) relève de la calibration `v2-collectif/22a`.

**A4, touches par match.** Banc (séries de la fusion) : 11,7 à 12,4 touches par match, repère ≈ 42 (fourchette 30 à 55). Décomposition par cause (journal du moteur, événement qui précède la remise « touche » ; 12 matchs du banc, état `d7c9c17` ; script `.scratch/fusion-sur-main/mesures/04a1-touches.py`, sortie `04a1-touches-12.txt`) :

| Cause de la sortie en touche | Par match | Part |
|---|---|---|
| Passe (toute passe du jeu, relance longue à part ; ratée et trop longue non distinguées) | 9,17 | 74 % |
| Tir contré | 1,17 | 9 % |
| Contrôle raté | 0,58 | 5 % |
| Duel d'épaule | 0,67 | 5 % |
| Tir (en vol) | 0,33 | 3 % |
| Relance longue, remises, touche trop longue | 0,50 | 4 % |
| **Tacle, perte de balle au contact** | **0** | **0 %** |

Remises par match sur les mêmes 12 matchs : touches 12,4, sorties de but 10,3, coups francs 14,1, corners 5,0, engagements 6,8.

**Causes de l'écart (corrigé au passage 2, refus du QC : la cause n'était pas démontrée).** L'écart est d'environ 30 touches par match. La mesure ne permet pas d'en attribuer la part à chaque cause : aucune répartition réelle des touches par geste n'a été trouvée (« non trouvé » : recherche à refaire au `11u`). Deux hypothèses, chiffrées autant que la mesure le permet :

1. **Aucune touche après un tacle gagné ou une perte au contact (certain, structurel).** La ligne « tacle, perte au contact » est à 0 sur 149 touches (le duel d'épaule, lui, en produit 8 sur 149, ballon libre), et le code l'explique : un tacle gagné donne le ballon arrêté au tacleur (`match.py`, branche du tacle gagné ; c'est le constat du `v2-realisme/11u`, qui ne parle pas des touches mais du ballon toujours maîtrisé), une perte en conduite le donne au preneur, ballon arrêté (sauf la touche trop longue, 0,08 touche par match), et seul un ballon libre peut sortir (le porteur reste dans le terrain). Environ 42 tacles par match au banc (série de départ `4178d8c` : 42,0 ; 40 à 42 sur les séries de la fusion). Le dégagement de la tête n'existe pas encore (`15d`) ; un dégagement au pied est une passe, comptée dans l'hypothèse 2. Combien de touches réelles viennent des tacles, des ballons contrés et des dégagements : non mesuré, non trouvé.
2. **Trop peu de passes sortent (plausible, non démontrée).** 9,3 touches après passe (9,17 après une passe du jeu et 0,17 après une relance longue) pour 1 320 passes par match, soit 0,71 % des passes ; volume de passes déjà élevé (environ 900 à 1 000 en réalité), à noter au `v2-collectif/22a`. Indice convergent : le moteur réussit trop de passes longues (69 à 72 % contre environ 50 % en réalité, A2 ci-dessus), et une passe longue ratée est un candidat naturel à la sortie. Taux réel de passes sortant en touche : non trouvé.

**Tickets de suite** : pour l'hypothèse 1, `v2-realisme/11u` (issues communes des duels : ballon contré, qui part selon la déviation du `05d`), avec un gain attendu en touches par match fixé **avant son code** (réserve A2 de l'expert, reportée au ticket) et la remesure par ce script ; `v2-realisme/15d` (dégagement de la tête) ensuite. Pour l'hypothèse 2, `v2-collectif/22a` (calibration de la réussite des passes, dont les longues). **Effet du 15a2** : il ne touche ni aux tacles ni aux pertes au contact ; son effet sur les sorties après passe (74 % des touches) est mesuré au `04a2`, décomposition par cause avant / après (réserve A1 de l'expert, critère ajouté au `04a2`).

## Comments

**29/11/2026, clôture.** Passage 1 : expert APPROVED_WITH_RESERVATIONS (A1 « le 15a2 n'aggrave pas » trop affirmatif ; A2 cause principale en partie hypothétique) ; QC REFUSÉ (cause de l'écart non chiffrée, hypothèse concurrente non examinée, renvoi au 11u inexact, critère « qui touche en dernier » non mesuré). Corrections : deux hypothèses chiffrées à statut explicite, critères ajoutés au 04a2 (touches par cause avant / après ; passes longues), condition « gain attendu » au 11u, libellés corrigés. Passage 2 : expert APPROVED_WITH_RESERVATIONS (A1 « aucune touche après un duel au sol » inexact : le duel d'épaule en produit 8 sur 149) ; corrigé en « après un tacle gagné ou une perte au contact » au 04a1, au 11u et au 15a2. Passage 3 : expert APPROVED (empreinte `3e55a741…`). QC passage 2 : VALIDÉ. Clôture : VALIDÉ.
- Facultatif : note du 15a2 « implémenté au 04a2 » à lire « porté par le 04a2 » (le 04a2 est à faire).
- À faire avant le code du 04a2 : faire valider par le propriétaire le critère des passes longues (écart apparié au plus + 2 points).
- Durée : estimée 1 h 15 ; réelle environ 1 h 35 avec les deux reprises (registre : 60 min écrites avant les reprises, à corriger au 04a2), + 27 %.
