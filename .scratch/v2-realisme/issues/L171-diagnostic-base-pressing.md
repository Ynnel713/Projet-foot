# L171: Diagnostic « base pressing » : pourquoi 87 % des joueurs éligibles s'engagent dans chaque pressing d'équipe

**Status:** à faire ; phase 1, ajouté à la fin, avant la porte 1 (`L142`) (règle 2 ; placement décidé par le propriétaire le 18/12/2026 : « Phase 1, avant L142 (Recommandé) ») ; créé à la clôture sans correction du `L08b-d` par décision du propriétaire du 18/12/2026, dérogation à DEC-108 point 1 (règle 3) : « Crée un ticket diagnostic « base pressing » avant toute nouvelle version du style : pourquoi l'engagement de base est à 87 %, quelles constantes/attributs, distribution par équipe, headroom nécessaire pour un style visible. Ne pas relancer de série de style Pressing avant ce diagnostic. Ne pas augmenter la dose (2 ou 3) : saturation/buff. » (DEC-131).

**Origine :** `L08b` (DEC-130) : style Pressing invisible, base d'engagement saturée (part des éligibles engagés 0,868 chez les équipes Pressing, 0,879 chez les autres ; passes laissées par action défensive 6,11 et 6,18 ; 200 matchs appariés, PC) ; dette D-37. Point à surveiller de l'expert au `L08b-d` : environ 410 pressings d'équipe lancés par équipe et par match (un toutes les 13 s), épisodes distincts ou relances ?

**Ce que fait le ticket :** mesure seule, aucun fichier de `v2engine/` ; style coupé (moteur de `main` et de la branche, `STYLE_LEVERS` vide) ; aucune série du style Pressing (DEC-131).
- Q1, pourquoi 87 % : part de la courbe d'engagement (`defense._FOLLOWS`, Teamwork : 0,55 à 11, 0,80 à 62, 0,95 à 99), de la distribution de Teamwork chez les titulaires de Ligue 1 (base de DIST-01) et des exclusions (`FOLLOW_M`, `REST_DEFENDERS` au contre-pressing) ; constantes et attributs en jeu, cités avec fichier et ligne.
- Q2, distribution par équipe : probabilité d'engagement moyenne et part des éligibles engagés par club, écart entre le club le plus et le moins collectif.
- Q3, relances ou épisodes : part des pressings d'équipe lancés pendant un épisode encore actif (`trigger_until`), durée et nombre d'épisodes distincts par match, nombre de tirages d'engagement par joueur et par épisode.
- Q4, marge nécessaire : par un calcul de puissance (leçon du `L08b`, section 9), base d'engagement à partir de laquelle un levier de style de 1,15 donne un écart de récupérations hautes détectable à 200 matchs ; même calcul pour l'écart entre le club le plus et le moins collectif (contraste dû aux attributs seuls).

**Hypothèse actionnable, écrite avant le lancement (DEC-108 point 3) :** H1, la saturation vient de la courbe `_FOLLOWS` (plancher 0,55, médiane 0,80) appliquée à une distribution de Teamwork resserrée ; H2, le compte de pressings lancés vient surtout de relances pendant un épisode actif, chacune refaisant le tirage d'engagement.
- Négatif (ni H1 ni H2, ou aucune marge atteignable sans viser un volume) : D-37 reste ouverte telle quelle, aucun ticket correctif ; la question de l'emplacement du levier de style remonte au propriétaire au contrat de `L142`.
- Positif (H1 ou H2 établie) : proposition de correctif à la cause (forme de la loi d'engagement ou tirage par épisode), soumise à Fred puis au propriétaire, rangée dans le lot porteur de D-37 nommé à `L142` ; critère d'effet dimensionné par le calcul de Q4 ; le patch du `L08b` n'est rejoué qu'une fois la base sous environ 0,7 (D-37).
- Ambigu (H1 et H2 mêlées, ou dépendance à D-36) : regroupé avec D-36 au contrat de `L142`, sans ticket de plus.

**Classification :** mesure seule (clôture allégée, aucun fichier de `v2engine/` dans le diff). **Critère d'arrêt :** réponses à Q1 à Q4 chiffrées, ou retour au propriétaire si une question demande du code moteur.

**Interdits (DEC-131) :** aucune série du style Pressing avant la livraison de ce diagnostic ; aucune dose de style au-delà de DEC-073 (levier de 2 ou 3, L^k) : saturation et buff.

**Blocked by :** aucun (rang : après `L44` et `L162b`). **Bloque :** porte 1 (`L142`) ; toute nouvelle version du style Pressing (patch `.scratch/v2-realisme/mesures/L08b-code-retire.patch`).

## Estimation

2 h de travail effectif (analyse et calcul de Q1 et Q4 30 min, sonde 40 min, lecture 25 min, rapport 25 min). Confiance : moyenne. Hypothèse : la sonde `l08b_sonde_equipes.py` se reprend en un seul passage, style coupé, avec les relevés de Q2 et Q3. Machine à part : 100 matchs, graines 0 à 99, PC, 18 processus (environ 12 min).

## Acceptance criteria

- [ ] Hypothèse et suites écrites avant la mesure (fait à la création)
- [ ] Q1 : part de la courbe, de la distribution de Teamwork et des exclusions dans la base de 87 %, constantes citées avec fichier et ligne
- [ ] Q2 : engagement par club, écart entre le plus et le moins collectif
- [ ] Q3 : part des relances pendant un épisode actif, épisodes distincts par match
- [ ] Q4 : marge nécessaire par calcul de puissance (style à 1,15, et contraste dû aux attributs seuls)
- [ ] Aucun fichier de `v2engine/` dans le diff ; aucune série du style Pressing

## Comments

- 18/12/2026, Claude : créé sur décision du propriétaire (DEC-131), après la clôture sans correction du `L08b-d` (DEC-130).
