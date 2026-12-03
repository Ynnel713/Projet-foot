# 49: Relevé des passes contrées : classer l'adversaire senti comme perçu

**Chantier :** `v2-realisme` (réserve A2 de l'expert au `48`, acceptée par le propriétaire ; demande du 03/12/2026 : « Oui, corrige-le »). **Priorité :** P2. **Catégorie :** mesure (outil de relevé, sans effet sur le moteur).

**Constat :** le relevé `scripts/mesure_passes_contrees.py` (ticket `45`) range une passe contrée dans l'hypothèse « perception » dès que l'adversaire qui contre est hors du champ de vision du passeur (`vision.unseen`), même s'il le percevait à sa vraie place. Depuis le `48`, le porteur sent à sa vraie place tout adversaire à 2 m ou moins : ces cas sont encore comptés « perception ». Au relevé du `48`, la part « perception » est de 45,3 % ; celle des adversaires vraiment mal perçus (coût perçu sous la moitié du coût réel) de 14,0 % (calculée depuis le JSON local, non reproductible depuis le texte).

**What to build :**
- **M1** : `misperceived` ne lit plus la vue ; un adversaire est mal perçu s'il est absent de la perception du passeur ou perçu à moins de la moitié de son coût réel (`PERCEIVED_SHARE`, inchangé). Un adversaire hors du champ mais senti (`48`) ou bien mémorisé passe dans les hypothèses suivantes (bruit de décision, valorisation). L'hypothèse s'appelle « adversaire mal perçu (perception) ».
- La mesure « non vu à la décision » (champ de vision) reste relevée à part, inchangée.
- Aucun changement du moteur ; aucune constante produit.

**Attributs :** aucun.

**Blocked by :** `48` (livré). **Bloque :** tout nouveau diagnostic de la répartition des passes contrées (condition de la réserve A2).

**Status:** livré (03/12/2026), validé expert + QC

## Critères chiffrés

| Mesure | Avant (relevé du `48`) | Critère |
|---|---|---|
| Classement : adversaire hors du champ, perçu à son coût réel | « perception » | hypothèse suivante (bruit ou valorisation) |
| Classement : adversaire perçu à moins de la moitié de son coût, ou absent de la perception | « perception » | « perception » (inchangé) |
| Part « perception » au relevé relancé sur `main` (100 matchs, PC) | 45,3 % | 14 % ± 1 point (valeur du JSON du `48`) |
| Passes contrées, buts, autres mesures du relevé | relevé du `48` | identiques (moteur inchangé) |
| Moteur inchangé, suite | — | mêmes empreintes avec et sans relevé ; suite au compte attendu |

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 5 min, faite |
| Développement (M1, libellé) | 10 min |
| Tests (classement adapté et cas nouveau) | 10 min |
| Intégration et vérifications (relevé, rapport) | 20 min |
| **Total (travail effectif)** | **45 min** |

Confiance : élevée. Temps machine, non compté : relevé de 100 matchs (environ 13 min), suite (environ 2 min), PC.

## Réalisé (03/12/2026, PC)

- M1 dans `scripts/mesure_passes_contrees.py` : `misperceived` ne lit plus `non vu` ; libellé « adversaire mal perçu (perception) ». Tests adaptés dans `tests/test_mesure_passes_contrees.py` (adversaire hors du champ mais perçu à son coût : valorisation ; hors du champ et mal perçu : perception ; cas cumulé).
- Relevé relancé sur `main` `9c17c22` : `.scratch/v2-realisme/mesures/49-releve.txt` (JSON local).

## Résultats (100 matchs, PC)

| Mesure | Avant (relevé du `48`) | Après | Critère |
|---|---|---|---|
| Part « perception » | 45,3 % | **14,0 %** (733 / 5 253) | 14 % ± 1 point : tenu |
| Bruit de décision / valorisation / chiffrage / entré dans l'axe | 33,2 / 10,1 / 11,3 / 0,1 % | **61,6** / 13,1 / 11,3 / 0,1 % | (reclassement) |
| Passes contrées, buts, autres mesures | 4,3 %, 5,46 buts par match, … | identiques | identiques : tenu |
| Moteur inchangé, suite | — | test d'empreinte avec et sans relevé vert ; 3 921 passés, 5 ignorés (NLG), 1 min 45, PC (même compte : tests adaptés, aucun ajouté) | tenu |

**Lecture.** Une fois l'adversaire senti compté comme perçu, la perception ne pèse plus que 14 % des passes contrées ; **le bruit de décision en fait 62 %** : le porteur voit le risque mais choisit une option qui n'est pas la meilleure. C'est la prochaine cause à instruire si l'on veut encore réduire les passes contrées.

**Durée :** estimée 45 min ; réelle environ 40 min (− 11 %). Temps machine : relevé 13 min, suite 1 min 45.

## Comments

- 03/12/2026, passage 1 : expert APPROVED ; QC VALIDÉ ; clôture VALIDÉ. Flux de reclassement vérifié par l'expert (2 381 − 733 = 1 490 vers le bruit + 158 vers la valorisation).
  - A1 (facultatif) : la docstring du module dit encore « le passeur ne le voyait pas (perception) » ; à reprendre à la prochaine retouche du script.
  - À surveiller (expert) : la part du bruit de décision (62 %) dépend du seuil `PERCEIVED_SHARE` (0,5) ; mesurer la sensibilité à 0,3 et 0,7 avant d'instruire le bruit de décision.
  - QC, réserves non bloquantes : relevé texte et JSON non relus directement.
