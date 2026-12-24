# Chantier « méthode » : instruments de mesure de la feuille de route

Créé le 17/12/2026 (revue de la feuille de route, partie 2 ; DEC-090 à DEC-098 ; complété à la partie 3, DEC-100 et DEC-102 ; enchaînement : `docs/NEXT_ACTIONS.md`). Section « Outillage et méthode » du tableau `tickets-restants-2026.xlsx`.

Instruments qui transforment l'œil du connaisseur en mesure : aucun code moteur. Une porte reste verte ou rouge sur ses critères de phase ; un checkpoint de calibration n'est jamais bloquant ; un volume hors bande est un témoin, pas un refus.

| Lot | Estimation | Document | Prérequis | Décision |
|---|---|---|---|---|
| CON-01 | 1 h | `docs/REGISTRE_CONSTANTES.md` | aucun | DEC-095 |
| AUTHORED-RULES | 2 h | `docs/AUTHORED_RULES.md` | CON-01 | DEC-100 (partie 3) |
| DETTES | 2 h | `docs/DETTES.md` | aucun | DEC-102 (partie 3) |
| CAL-01 | 3 h | `docs/CAL_01_PROTOCOLE.md` | aucun ; lancé le jour de chaque porte (L142, L54, L106, L144) | DEC-090 |
| CAL-01-LEVIERS | 2 h | `docs/CAL_01_PROTOCOLE.md`, section 7 | aucun ; avant le premier CAL-01 (`L142`) | DEC-109 |
| PER-01 | 4 h | `docs/PERCEPTION.md` | aucun | DEC-091 |
| ATT-01 | 3 h | `docs/ATTRIBUTS_VISIBLES.md` | aucun | DEC-094 |
| SCE-01 | 5 h | `docs/SCE_01_SCENARIOS.md` | aucun | DEC-092 |
| VIS-01 | 5 h | `docs/GRILLE_VISIONNAGE.md` | aucun | DEC-093 |
| POOL-01 | 3 h | `docs/POOL_01_PROTOCOLE.md` | L142 | DEC-096 |
| ECRAN-01 | 3 h | `.scratch/methode/issues/ECRAN-01-tableau-de-bord-effet-ecran.md` | aucun ; avant le prochain lot systémique (`L195`) | DEC-258 |
| ATT-02 | 7 h | `.scratch/methode/issues/ATT-02-fidelite-aux-attributs.md` | porte 2 verte ; terminé avant la phase 3 | DEC-257 |
| CAL-BLANC | 3 h | `.scratch/methode/issues/CAL-BLANC-calibration-a-blanc.md` | aucun ; copie jetable | DEC-261 |
| VIS-07 | 2 h 30 | porte dure de la calibration (VIS-02 à VIS-06 retirés) | candidat de L82, ECRAN-01 | DEC-259 (remplace DEC-110) |
| RESERVE-VIS | 25 h (non allouées) | réserve « correctifs post-VIS-xx » | GO du propriétaire | DEC-111 |
| Batterie de non-dégradation et gardes des dettes | dans `L173` (étapes A et B) | `docs/agents/portes.md`, section « Batterie de non-dégradation et gardes des dettes » | `L142` | DEC-155 |
