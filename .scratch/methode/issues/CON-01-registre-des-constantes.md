# CON-01: Registre des constantes

**Status:** livré (17/12/2026), validé expert + QC ; section « Outillage et méthode » ; créé par la revue de la feuille de route, partie 2 (DEC-095).

**Document :** `docs/REGISTRE_CONSTANTES.md`.

**What to build :** Valeur, emplacement, type, justification et test d'ablation de chaque constante, au minimum les dix de la liste du document ; question du 30 m/s (clamp ou borne physique) écrite avec le code lu et soumise au propriétaire avec l'avis de Fred.

**Classification :** mesure seule (aucun code moteur). **Critère d'arrêt :** à poser au lancement, avant la série.

**Blocked by :** aucun.

## Estimation

**1 h** (décision du propriétaire du 17/12/2026). Confiance : moyenne. Temps machine à part.

## Acceptance criteria

- [x] Registre rempli pour les dix constantes de la liste minimale (fichier, ligne, valeur lue dans le code)
- [x] Chaque constante classée dans un des cinq types, avec justification ou « inconnu »
- [x] Test d'ablation décrit pour chaque constante (ce que produirait la loi générale)
- [x] Question du 30 m/s : deux lectures, avis de Fred, effet à l'écran ; décision du propriétaire citée
- [x] Aucun fichier de `v2engine/` modifié

## Comments

- 17/12/2026, Claude : créé à la revue de la feuille de route, partie 2 (DEC-095).
- 17/12/2026, Claude : registre rempli en lecture seule (`4e76f44`, aucun fichier de `v2engine/` modifié) : dix constantes de la liste minimale, plus 95 constantes de `defense.py`, `bloc.py`, `offside.py` et `posture.py` classées par famille (633 constantes nommées dans `v2engine/`). Continuité : 90° du `L53b` continu (DEC-104 : `L53b` clos, réserve retirée) ; 5 m du piège continu (DEC-106 : clos). 1 m de l'axe : position forcée (`bloc._SLIDE_AXIS_M`, garde du ticket 04), dette D-16 (DEC-105 : aucun ticket avant `PER-01`). Seuils binaires défensifs (21, dont `FOLLOW_M`) : dette D-17, lot porteur `PER-01`. Non retrouvés : « relance à la main 0,5 s » et « délai de réaction 0,5 s du `L121a` » (à préciser par le propriétaire). 30 m/s : deux lectures et avis de Fred (niveau 3 : constante physique provisoire, dette « vitesse de frappe selon le joueur ») écrits dans le registre ; question soumise au propriétaire. Critère d'arrêt (mesure seule) : aucune série lancée ; un retrait éventuel du 30 m/s serait un lot moteur à part.
- 17/12/2026, Claude : décision du propriétaire sur le 30 m/s, option A (DEC-112) : « Option A. Garder 30 m/s, ouvrir la dette. Raison : L32 (Puissance de frappe et course du tireur, 3 h 40, phase 4, avant L144) couvre déjà exactement ce problème — « Vitesse du tir selon Long Shots et l'élan ». La dette n'est donc pas un ticket à créer, c'est un renvoi : D-XX “vitesse de frappe fixe à 30 m/s, résolue par L32”. Coût : 0. Si L32 n'était pas là, j'aurais dit B, mais il est là. » Registre mis à jour (constante physique provisoire), dette D-18 renvoyée au `L32`.
- 17/12/2026, clôture, passage 1 : expert **APPROVED_WITH_RESERVATIONS** (A1 : seuil d'action du plafond de 30 m/s à environ 66 m et non 77,5 m, portée à ballon mort ; A2 : saut de 180° du cap de la posture à θ = ± 180° ; A3 facultatif : `posture.py:28`, usage `match.py:1414`) ; QC **VALIDÉ** (même remarque `posture.py:28`). Réserves corrigées dans le registre au lieu d'être acceptées ; remarque de l'expert sur le périmètre de `L32` (tous les usages de `SHOT_SPEED_MPS`, parade comprise) ajoutée à D-18.
- 17/12/2026, clôture, passage 2 : expert **APPROVED** (aucune anomalie) ; QC **VALIDÉ** (non bloquant : D-18 ne reprend pas `shooting.py:572`, `:579`, `:688`, cités au registre) ; décision de clôture **VALIDÉ**. Points à surveiller : cap du défenseur attaquant dans son dos (visionnage) ; « relance à la main 0,5 s » et « délai de réaction 0,5 s du `L121a` » à préciser par le propriétaire.
- 17/12/2026, durée : estimée 1 h, réelle environ 1 h 30 (+ 50 %) : deux constantes introuvables à rechercher, deux erreurs de fait corrigées après le premier passage de l'expert. Aucune suite de tests ni série (aucun code).
