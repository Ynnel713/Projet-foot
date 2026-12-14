# L138d: Lignes rares de la table des paires : preuve par une scène dédiée (DEC-037, né du L138b)

**Status:** livré (14/12/2026), validé expert + QC ; phase 0, **en tête** (règle 2 : il bloque le `L138b`, ticket en cours) ; lancé sur la décision du propriétaire du 13/12/2026 (Q2 du `L138b` : « A : ticket d'outillage (Recommandé) »).

**Origine :** `L138b` (13/12/2026). Après le correctif du repli, le contrôle complet du test « attribut 99 contre 11 » (graines de scène 0 à 31) signale la ligne déclarée Decisions + Work Rate, allure de « se replier » (Q4 du `L138a`), comme inutilisée : Decisions n'agit qu'au premier pas d'un épisode sans ballon (erreur de jugement tirée une fois, `defense.retreat_urgent`, defense.py:352-353), la ligne est rare par construction (1 graine sur 32 sur `main`, 0 sur `main` + `L134`, `L138a`). Avis de Fred, niveau 3 ; décision du propriétaire (DEC-037).

**Classification :** mesure seule, outillage (aucun fichier de `v2engine/` ; le test change) ; clôture allégée. **Critère d'arrêt :** arrêt et retour au propriétaire si (1) la scène ne peut pas montrer la paire sans toucher au moteur ; (2) une mutation (Decisions ou Work Rate neutralisé dans son mécanisme) laisse la scène montrer la paire ; (3) le test courant dépasse le repère de 6 min en série (DEC-036) ; (4) le contrôle complet de `main` change de résultat (autre chose que la règle nouvelle).

**What to build :** dans `tests/test_attribut_99_contre_11.py`, une ligne **permanente** de la table « Paires déclarées » est employée si un cas des graines 0 à 31 l'emploie **ou** si sa scène dédiée (`RARE_SCENES`) la montre : scène construite et déterministe, rejeu 99 contre 11 des deux attributs, paire confirmée (DEC-034) sur la grandeur et l'action déclarées. Les acceptations provisoires (`ACCEPTED_PAIRS`) n'ont pas de scène : inutilisées, elles échouent toujours. Chaque scène a son cas négatif par mutation (attribut lu à la note moyenne dans les modules de son mécanisme). Première scène : Decisions + Work Rate, allure de « se replier » (perte, milieu devant le ballon, porteur qui repart vers son but, premier pas d'épisode).

**Blocked by :** — **Bloque :** `L138b`.

## Critères d'acceptation

- [x] `test_scene_rare_montre_sa_ligne_et_echoue_sous_mutation` : la scène montre Decisions + Work Rate sur `think.allure@se replier` ; Decisions neutralisé (module `decision`), puis Work Rate neutralisé (modules `defense`, `contextes`) : elle ne la montre plus.
- [x] La ligne de la scène existe dans la carte ; une acceptation provisoire ne peut pas avoir de scène (assertion).
- [x] Contrôle complet (`-m integration`) vert sur `main` (2 passés, 18 min 49, PC) ; rejoué sur le moteur du `L138b` (dans le `L138b`, après fusion de ce ticket).
- [x] Suite courante au compte attendu (+ 1 test) ; test courant sous 6 min en série.
- [x] Carte : section « Paires déclarées », règle des lignes rares (DEC-037).

## Estimation

Analyse 25 min ; scène et règle 45 ; contrôle 15 ; documents 10 ; clôture allégée 40. **Total 2 h 15**, confiance moyenne (scène à construire). Temps machine, hors total : contrôle complet (environ 20 min), suite complète (environ 6 min).

## Comments
- 13/12/2026, création (session du `L138b`), après l'avis de Fred (niveau 3) et la décision du propriétaire (Q2, option A, DEC-037).
- 13/12/2026, scène trouvée sans toucher au moteur (prototype hors dépôt, 32 géométries essayées) : milieu à x = 80, porteur adverse à x = 55 repartant à 3 m/s vers le but, instant figé 1 s après la perte ; Decisions 11 → sprint à tort (allure 0,78), 99 → retour calme (0,62) ; Work Rate 11 → 0,56, 99 → 1,0.
- 13/12/2026, délégation du propriétaire (citée) : « Continue automatiquement les prochains tickets sans me solliciter jusqu'à ce que je te dise de stopper. Considéré que je valide de maniere automatique les avis des experts donc enchaine seul. » Lue pour les tickets de la phase 0 dans l'ordre (`L138d`, `L138b`, `L138c`, `L139`, `L140`) ; fusion dans `main` toujours sur GO ; constantes produit et niveaux 3 de Fred toujours au propriétaire.
- 14/12/2026, fin de la délégation, message du propriétaire : « je reprends le controle des décisions ». Toute réserve de l'expert et toute décision lui reviennent de nouveau, une par une.
- 14/12/2026, contrôles (PC, worktree `C:\simulafoot-series\L138d`, base `main` `b6f578a`) : contrôle complet 2 passés en 18 min 49 (`.scratch/v2-realisme/mesures/L138d-controle-complet.txt`) ; suite complète 4 469 passés, 5 ignorés en 6 min 32 (`L138d-suite.txt`, + 1 test sur 4 468) ; fichier du test en série (`-n 0`) 5 min 24 selon pytest, 5 min 26 avec le lancement (`L138d-test-serie.txt`), sous le repère de 6 min (DEC-036) ; scène et mutations : 3 constructions par cas, déterministes (graine de scène 0). Rejeu du contrôle complet sur le moteur du `L138b` : dans le `L138b`, après fusion de ce ticket. Aucun fichier de `v2engine/` dans le diff (clôture allégée).
- 14/12/2026, clôture (passage 1, allégée) : expert APPROVED (aucune réserve ; A1 et A2 facultatives : une seule graine de scène, faux échec possible si les flux changent ; la règle affaiblit le signal « ligne inutilisée en match », risque nommé par DEC-037) ; QC VALIDÉ ; clôture VALIDÉ.
