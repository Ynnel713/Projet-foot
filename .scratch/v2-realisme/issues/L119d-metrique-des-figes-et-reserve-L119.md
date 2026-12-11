# L119d: Métrique des joueurs figés corrigée et réserve du `L119` (thème A, avant le `L105`)

**Origine :** diagnostic `L119c` (11/12/2026) : 80 % des « joueurs figés » de la sonde du bloc sont des démarrages dans la seconde après le départ de la place (artefact de la définition) ; vrais figés 8,4 -> 14,9 par match (+ 78 %), dont + 4 à + 6 dus à la loi proportionnelle du `L119`, surtout sur les DC. Décision du propriétaire du 11/12/2026 : « GO pour la métrique (1) et GO pour l'option B (2), avec quatre conditions ».

**What to build :**
1. **Métrique** (outillage, `scripts/sonde_bloc.py`) : un joueur n'est compté figé que s'il reste sous 1 m/s **plus de 1 s après le départ de sa place** (place écartée de 2 m depuis le début de son immobilité), en plus des conditions existantes (immobile depuis 3 s, place écartée de plus de 5 m). Même place (`Bloc.reference`), mêmes relevés toutes les 0,5 s. **Honnêteté de mesure, pas contournement** (mots du propriétaire) : la correction retire les 80 % de faux positifs ; elle ne cache rien, le rouge persiste à + 78 % sur les vrais figés.
2. **Réserve écrite** dans le ticket `L119` et dans le contrat de la porte A (ticket `L121`, en attendant `docs/agents/portes.md`) : « + 78 % de figés réels, surtout sur les DC, causés par la loi proportionnelle du `L119`, acceptés comme prix des gains validés ».
3. **Base de la porte A** pour cette métrique = état après le `L119` (environ 14,9 par match, mesuré ici avec la nouvelle définition), régression de + 78 % documentée ; la porte A mesure si le bloc est en état d'avancer, pas le coût du `L119`.
4. **Condition du `L105`** : avant sa clôture, mesurer que ses bascules d'état n'amplifient pas les figés des DC (nouvelle métrique, avant / après) ; amplification -> arrêt et diagnostic ciblé (leçon `L108` / `L111` : effet aval d'un changement sur un défaut connu).
5. **`L119` non fusionné** jusqu'à la porte A ; dégradation visible à la porte A (couverture, placement des DC) -> diagnostic ciblé de la loi du `L119`, pas de rustine. Option C (allure minimale quand la place s'éloigne vite) refusée : constante sans attribut, et retouche avant la porte A (anti-modèle du `L115`).

**Blocked by :** `L119c`. **Débloque :** `L105`.

**Status:** livré (11/12/2026), validé expert + QC (métrique des figés corrigée : 14,1 par match au moteur `L119`, base de la porte A ; rouge maintenu, + 75 % ; réserve nommée du `L119` acceptée ; condition des figés des DC au `L105`)

## Estimation

**1 h 35** de travail : sonde et test 25 min, vérification sur les relevés du `L119c` 15 min, réserve et conditions (`L119`, `L121`, `L105`, plan) 15 min, clôture allégée 40 min (aucun fichier de `v2engine/`). Temps machine à part : une série de la sonde du bloc, 100 matchs, environ 20 min ; suite complète environ 4 min. Confiance : élevée.

## Acceptance criteria

- **Classification** : local (outillage de mesure, aucun code moteur).
- **Critère d'arrêt** : la nouvelle métrique rejoue, sur les relevés du `L119c`, les vrais figés du diagnostic (8,4 et 14,9 par match, à 0,3 près : la sonde du bloc compte en ligne ce que le `L119c` classait après coup) ; sinon, écart expliqué avant la clôture.
- [x] `sonde_bloc` : définition corrigée, test (démarrage dans la seconde non compté, joueur qui traîne compté) ; `sonde_figes` adaptée (son contrôle)
- [x] Rejeu sur les relevés du `L119c` (moteurs `L119` et `3c6913c`)
- [x] Série de 100 matchs, graines 0 à 99, PC, moteur `L119` : base de la porte A pour les figés, par poste
- [x] Réserve écrite dans `L119` et `L121` ; condition écrite dans `L105` ; plan à jour
- [x] Moteur inchangé (`v2engine/` hors diff)

## Résultat (11/12/2026, PC)

- **Définition** (`scripts/sonde_bloc.py`, constantes de mesure `FROZEN_LEAVE_M` = 2 m et `FROZEN_REACT_S` = 1 s, les seuils de l'option validée au `L119c`) : compté figé à l'instant où il est immobile depuis 3 s, sa place à plus de 5 m de plus qu'au début, et encore immobile 1 s après le départ de sa place. `sonde_figes` rejoue cette règle sur ses séries (`counted_now`) ; tests (`tests/test_sonde_figes.py`) : règle en ligne de la sonde du bloc sur un joueur synthétique (qui traîne : compté ; qui démarre dans la seconde : non ; place revenue avant la seconde de réaction : non) ; les deux sondes comptent les mêmes épisodes sur 20 min de match (4 figés, comparaison non triviale).
- **Rejeu sur les relevés du `L119c`** (`mesures/L119d-rejeu.py` et `.log`) : 8,01 (moteur `3c6913c`) -> 14,04 (moteur `L119`) par match, + 6,03 ± 1,41, **+ 75 %**, p = 5,9e-17. Le rouge persiste : la correction retire les faux positifs, elle ne cache rien.
- **Critère d'arrêt** : écart de 0,89 par match (0,39 avant le `L119`) avec les vrais figés du `L119c` (14,93 et 8,40), au-delà des 0,3 visés, **expliqué** : épisodes où la place, partie, revient sous 5 m d'écart avant que la seconde de réaction soit écoulée (0,88 sur 0,89 par match ; 0,39 avant le `L119` : `mesures/L119d-ecart.py` et `.log`). Le joueur n'y reste pas derrière une place qui s'éloigne : la nouvelle définition ne les compte pas, à raison ; le `L119c` les classait d'après l'attente seule.
- **Série officielle, base de la porte A** (`mesures/L119d-bloc-100.log`, sonde du bloc, moteur `L119`, graines 0 à 99, 18,6 min) : **14,1 figés par match** ; par poste DC 3,81, LB 2,00, MC 1,71, AD 1,56, MDC 1,31, BU 1,25, AG 1,17, RB 0,88, MOC 0,42 (avant le `L119`, rejeu : DC 2,70, + 41 %) ; en tête DC en replacement 1,61 et DC en lecture de passe 1,36. Concorde avec le rejeu (14,04, DC 3,81).
- **Réserve et conditions écrites** : ticket `L119` (réserve nommée, mots du propriétaire et chiffres exacts : la formule « + 78 % sur DC » du propriétaire vise la hausse des figés réels, + 75 % tous postes avec la définition du `L119d` ; les DC, + 41 %, sont le premier poste touché) ; ticket `L121` (contrat de la porte A : base = état après le `L119`, 14,1) ; ticket `L105` (critère : figés des DC non amplifiés, sinon arrêt et diagnostic) ; `PLAN_V2`.
- Suite complète (PC) : **4 416 passés** (après le test unitaire du passage 2), 5 ignorés (NLG).

## Comments

**Passage 1 (11/12/2026)** : expert APPROVED (`mesures/L119d-expert-1.md` ; facultatifs A1 décomposition de l'écart non tracée -> `mesures/L119d-ecart.py` et `.log` ; A2 ligne du plan qui mêlait rejeu et série -> corrigée ; A3 docstring elliptique -> reformulée) ; QC VALIDÉ avec une réserve non bloquante juste : le test de cohérence tournait sur 8 min de match, où la sonde du bloc ne compte aucun figé (0 = 0), et la règle en ligne n'avait pas de test direct. Corrigé : test unitaire de la règle de `sonde_bloc` et test de cohérence sur 20 min (4 figés). Code des tests et docstring modifiés : revue rouverte (passage 2).

**Passage 2 (11/12/2026)** : expert APPROVED (`mesures/L119d-expert-2.md`, facultatif : compte des tests à mettre à jour, fait) ; QC VALIDÉ (réserve du passage 1 levée) ; clôture `cloture.py decision` VALIDÉ.

**Durée** : estimée 1 h 35 ; réelle environ 50 min de travail (sonde et tests 15 min, rejeu et explication de l'écart 10 min, réserve et conditions 10 min, clôture en deux passages 15 min), − 47 %. Cause : règle simple, rejeu sur les relevés du `L119c` sans nouvelle série de diagnostic ; le second passage (test direct demandé par le QC) a coûté 10 min. Temps machine à part : environ 30 min (série de la sonde du bloc 18,6 min, deux suites complètes).
