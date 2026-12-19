# L158: Contrôle « un attribut, deux chemins sur une même grandeur »

**Status:** retiré (17/12/2026) — décision du propriétaire du 17/12/2026, reporté après calibration sous condition de volume stabilisé (DEC-081) ; statut précédent : à faire ; phase 1, ajouté à la fin de la phase, avant la porte 1 (`L142`) (règle 2) ; créé le 16/12/2026 sur l'angle mort accepté par DEC-067 (ticket `L53b2`), point facultatif A1 de l'expert du `L53b2` ; création décidée par le propriétaire le 16/12/2026 : « Oui go ».

**Origine :** depuis le `L53b2`, le contrôle « attribut 99 contre 11 » fige les contextes communs aux deux attributs d'une paire : il ne signale plus un attribut lu **directement** et **par un contexte** sur une même grandeur (double lecture d'un seul attribut, hors de la portée d'un test par paires ; limite écrite dans `tests/test_attribut_99_contre_11.py`). Exemple relevé au `L53b1` : Positioning agit sur la cible de « tenir sa place » par l'erreur de placement (`bloc.positioning_error_m`, bloc.py:298) et par la lecture de la ligne de passe (contexte LIGNE_DE_PASSE, bloc.py:325). Le contrôle des lectures (`undeclared_reads`) vérifie qu'une lecture est déclarée dans la carte, pas qu'un même attribut ne compte pas deux fois sur un même effet.

**Ce que verra le spectateur :** rien directement (outil de contrôle). Si un double chemin est trouvé et n'est pas justifié par deux effets distincts, un joueur fort dans cet attribut est aujourd'hui avantagé deux fois sur le même geste ; le défaut sera rangé dans sa phase pour être corrigé à la cause.

**Questions d'entrée (mesure, sans code moteur) :**
1. Inventaire : pour chaque attribut, les grandeurs du rejeu (`think` : cible, allure, choix ; résolution) où il agit à la fois par une lecture directe et par un contexte du registre (`contextes.CONTEXTES`), sur les graines de scène 0 à 31.
2. Pour chaque cas : deux effets distincts qui se composent légitimement (R1 de la carte des attributs : par exemple une erreur de placement et une décision de lecture) ou un même effet compté deux fois.

**Périmètre :** `tests/test_attribut_99_contre_11.py` (nouvelle vérification, rejeu d'un seul attribut : contexte figé contre lecture directe figée) et carte des attributs (`docs/CARTE_ATTRIBUTS_V2.md`) pour déclarer les doubles chemins acceptés, au même format que la table « Paires déclarées » (décision datée du propriétaire). Aucun fichier de `v2engine/`. Tout double comptage avéré : ticket de correction créé dans sa phase, jamais de liste blanche ni de rustine.

**Classification :** local (outil de contrôle, aucun code moteur). **Critère d'arrêt :** à poser au lancement, avant le code ; repères : le cas Positioning de « tenir sa place » est trouvé ; cas négatif (mutation : un attribut lu deux fois dans le même calcul) détecté ; durée du contrôle d'intégration sous 26 min (23 min 25 au `L53b2`) ; taux de sondes inconcluantes relu.

**Blocked by :** aucun (après le `L53b2`). **Bloque :** porte 1 (`L142`).

## Estimation

Analyse 40 min ; inventaire et classement 1 h ; vérification dans le test et cas négatif 1 h 10 ; documentation (carte, décisions) 20 min ; clôture normale 1 h 20. **Total ≈ 4 h 30** (au-delà du seuil de 4 h : découpage à examiner au lancement, par exemple inventaire seul puis vérification), confiance faible. Temps machine à part : contrôle d'intégration environ 25 min, deux fois ; suite complète environ 6 min.

## Acceptance criteria

- [ ] Critères chiffrés et critère d'arrêt posés avant le code
- [ ] Inventaire des doubles chemins sur les graines 0 à 31, chaque cas classé (deux effets distincts / même effet compté deux fois)
- [ ] Vérification ajoutée au contrôle, cas négatif détecté, cas Positioning de « tenir sa place » trouvé
- [ ] Doubles chemins acceptés déclarés dans la carte avec décision datée du propriétaire ; tickets de correction créés dans leur phase pour les autres
- [ ] Suite complète passée, compte comparé à l'attendu

## Comments
