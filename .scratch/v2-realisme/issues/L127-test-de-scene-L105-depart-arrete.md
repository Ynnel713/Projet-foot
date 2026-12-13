# L127: Test de scène du `L105` : départ arrêté (limite de l'accélération)

**Origine :** remarque du QC du `L105`, consignée comme limite connue par décision du propriétaire du 11/12/2026 (« A1 corrige la vitesse, pas l'accélération ») ; dette n° 9 du tableau des dettes (`docs/agents/portes.md`), ticket demandé le 12/12/2026. Le test de scène du `L105` (`test_the_urgency_estimate_matches_his_simulated_return`) part d'un joueur déjà en route ; parti arrêté, le temps de retour estimé (`bloc.return_time_s`) est trop court de 12 à 46 % (accélération ignorée).

**What to build :** outillage de mesure seul, **aucun code moteur** : un cas « joueur arrêté » ajouté aux tests de scène (`tests/test_v2engine_bloc.py`), qui mesure et borne la sous-estimation (Teamwork 11, 55, 99 à 5 m, et Teamwork 11 à 15 m), pour que la limite reste visible et qu'un changement de l'accélération ou de l'estimation la fasse bouger ; limite rappelée dans `docs/agents/portes.md` (tableau des dettes). Corriger l'estimation (prendre en compte l'accélération) serait un autre ticket, sur décision du propriétaire.

**Blocked by :** — **Bloque :** —

**Status:** livré (13/12/2026), validé expert + QC

## Estimation

**1 h 10** = travail 30 min (test 20, documentation 10) + clôture allégée 40 min (aucun fichier de `v2engine/`). Confiance : élevée. Temps machine à part : suite complète.

## Acceptance criteria

- **Classification** : local (outillage, test seulement).
- **Critère d'arrêt** : le cas arrêté ne peut pas être borné sans toucher au moteur -> limite documentée seulement, retour au propriétaire.
- [x] Test « joueur arrêté » : sous-estimation mesurée et bornée (12 à 46 % au `L105` ; remesurée au `L127` : 45 à 53 % à 5 m, 29 % à 15 m, cas variés par Acceleration, voir Comments)
- [x] Limite rappelée dans le tableau des dettes
- [x] Suite complète passée (PC, 13/12/2026, en parallèle, 4 min 56 : 4 466 passés, 5 ignorés NLG ; 4 465 au `L130`, + 1 test)

## Comments

- 13/12/2026, Claude : **prémisse démentie par la mesure de départ** (PC, `main` `dacd497`). Depuis le `L128`, Teamwork ne règle plus l'allure de retour : les cas Teamwork 11, 55 et 99 à 5 m donnent tous 48,2 % de sous-estimation (hors de la plage 12 à 46 % du `L105`), à 15 m 24,4 %. L'attribut qui règle la montée en vitesse est Acceleration : à 5 m, 52,9 % / 50,6 % / 45,4 % pour Acceleration 11 / 55 / 99 ; à 15 m, 28,9 % (11), 26,0 % (55), 22,8 % (99). Le cas ne se règle pas par un pas plus fin (0,1 s et 0,05 s donnent la même valeur). Critère d'arrêt non atteint : la limite se borne sans toucher au moteur.
- 13/12/2026, propriétaire : « Oui, Acceleration » (faire varier Acceleration au lieu de Teamwork dans le test). Cas retenus : Acceleration 11, 55, 99 à 5 m et Acceleration 11 à 15 m.
- 13/12/2026, Claude : test `test_the_urgency_estimate_ignores_acceleration_from_a_standing_start` (`tests/test_v2engine_bloc.py`) : chaque cas borné à 3 points de sa mesure, ordre Acceleration 11 > 55 > 99 > 0 à 5 m, écart plus faible à 15 m qu'à 5 m. Dette n° 9 de `docs/agents/portes.md` mise à jour (limite connue, bornée). Aucun fichier de `v2engine/` modifié ; aucun comportement changé, donc registre des couches inchangé.
- 13/12/2026, clôture (passage 1, clôture allégée) : expert **APPROVED** ; QC **VALIDÉ** ; décision de clôture **VALIDÉ** (base `dacd497`, empreinte `e09e61ba…`). Aucune anomalie bloquante, aucune réserve. Facultatif A1 (expert) : le temps simulé s'arrête en fin de pas de 0,1 s (jusqu'à environ 5 points à 5 m) ; à reprendre (interpoler le passage sous `ARRIVAL_M`) si l'estimation est corrigée un jour. À surveiller (expert) : le test échouera dès qu'un ticket touchera la montée en vitesse, l'arrivée, le freinage ou `return_time_s` ; le remettre alors à jour avec la nouvelle mesure, dans la dette n° 9. Une correction de l'estimation devrait réutiliser le calcul de `step` (`distance_covered_m`), sans seconde lecture d'Acceleration (R1).
- 13/12/2026, durée : estimé 1 h 10 (30 min de travail, 40 min de clôture allégée) ; réel environ 50 min (mesure de départ et question au propriétaire 15, test 10, documentation 10, clôture 15) ; écart − 29 %, sous le seuil de 30 %.
