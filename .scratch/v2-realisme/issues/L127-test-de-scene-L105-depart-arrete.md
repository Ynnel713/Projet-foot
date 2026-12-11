# L127: Test de scène du `L105` : départ arrêté (limite de l'accélération)

**Origine :** remarque du QC du `L105`, consignée comme limite connue par décision du propriétaire du 11/12/2026 (« A1 corrige la vitesse, pas l'accélération ») ; dette n° 9 du tableau des dettes (`docs/agents/portes.md`), ticket demandé le 12/12/2026. Le test de scène du `L105` (`test_the_urgency_estimate_matches_his_simulated_return`) part d'un joueur déjà en route ; parti arrêté, le temps de retour estimé (`bloc.return_time_s`) est trop court de 12 à 46 % (accélération ignorée).

**What to build :** outillage de mesure seul, **aucun code moteur** : un cas « joueur arrêté » ajouté aux tests de scène (`tests/test_v2engine_bloc.py`), qui mesure et borne la sous-estimation (Teamwork 11, 55, 99 à 5 m, et Teamwork 11 à 15 m), pour que la limite reste visible et qu'un changement de l'accélération ou de l'estimation la fasse bouger ; limite rappelée dans `docs/agents/portes.md` (tableau des dettes). Corriger l'estimation (prendre en compte l'accélération) serait un autre ticket, sur décision du propriétaire.

**Blocked by :** — **Bloque :** —

**Status:** à faire

## Estimation

**1 h 10** = travail 30 min (test 20, documentation 10) + clôture allégée 40 min (aucun fichier de `v2engine/`). Confiance : élevée. Temps machine à part : suite complète.

## Acceptance criteria

- **Classification** : local (outillage, test seulement).
- **Critère d'arrêt** : le cas arrêté ne peut pas être borné sans toucher au moteur -> limite documentée seulement, retour au propriétaire.
- [ ] Test « joueur arrêté » : sous-estimation mesurée et bornée (12 à 46 % au `L105`)
- [ ] Limite rappelée dans le tableau des dettes
- [ ] Suite complète passée

## Comments
