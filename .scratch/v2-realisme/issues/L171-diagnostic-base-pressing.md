# L171: Diagnostic « base pressing » : pourquoi 87 % des joueurs éligibles s'engagent dans chaque pressing d'équipe

**Status:** livré (18/12/2026), validé expert + QC ; phase 1, ajouté à la fin, avant la porte 1 (`L142`) (règle 2 ; placement décidé par le propriétaire le 18/12/2026 : « Phase 1, avant L142 (Recommandé) ») ; créé à la clôture sans correction du `L08b-d` par décision du propriétaire du 18/12/2026, dérogation à DEC-108 point 1 (règle 3) : « Crée un ticket diagnostic « base pressing » avant toute nouvelle version du style : pourquoi l'engagement de base est à 87 %, quelles constantes/attributs, distribution par équipe, headroom nécessaire pour un style visible. Ne pas relancer de série de style Pressing avant ce diagnostic. Ne pas augmenter la dose (2 ou 3) : saturation/buff. » (DEC-131).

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

## Lancement (18/12/2026)

**Estimation** : inchangée (2 h, confiance moyenne). Machine : 100 matchs appariés (environ 25 min, PC).

Instrument : `.scratch/v2-realisme/mesures/l171_sonde_base_pressing.py` (définitions dans son en-tête). Style coupé (la sonde refuse de tourner si `STYLE_LEVERS` n'est pas vide) ; aucune série du style Pressing (DEC-131). Chaque match est joué deux fois, même graine : moteur tel quel, puis même tirage d'engagement sans aucun partenaire engagé (bras « sans suiveurs », comme au `L44`), seulement pour la pente de Q4. Graines 0 à 99, 18 processus, PC.

Règles de lecture, déclarées avant la série :
- **H1 établie** si la probabilité moyenne au tirage (courbe `_FOLLOWS` appliquée au Teamwork effectif des éligibles) est à 0,02 ou moins de la part engagée mesurée, et si le Teamwork effectif médian des joueurs tirés dépasse 62 (centre de la courbe) : la base vient de la courbe et de la distribution, pas d'une sélection ;
- **H2 établie** si au moins 40 % des pressings d'équipe sont lancés pendant un épisode encore actif (relances, chacune refaisant le tirage) ;
- **Q4, marge** : effet minimal détectable à 200 matchs, sur les récupérations dans le tiers adverse des équipes Pressing, à 80 % de puissance et 5 % : 2,8 × 3,67 / √179 = **0,77 récupération par équipe et par match** (écart-type de l'écart apparié du `L08b`, 179 équipes Pressing). Pente : écart moteur - sans suiveurs divisé par la base d'engagement (hypothèse linéaire). Écart d'engagement nécessaire = 0,77 / pente ; un levier de cote de 1,15 donne au plus + 0,035 (à une base d'environ 0,48). Si l'écart nécessaire dépasse 0,035, **aucune base n'est atteignable** avec la dose de DEC-073 ; même calcul pour l'écart entre le club le plus et le moins collectif (Q2) ;
- **Lecture complémentaire (C, contrainte réalisée)**, vue à l'essai de 2 matchs et déclarée ici avant la série : si, par pas d'épisode avec porteur adverse, les suiveurs réalisés atteignent au moins 90 % des receveurs proches alors que les engagés disponibles en valent au moins le double, le tirage d'engagement n'est pas la limite du pressing réalisé (le nombre de receveurs à 15 m l'est) ; un levier sur le tirage ne peut alors pas se voir, quelle que soit la base.

Suites : celles de la section précédente (négatif, positif, ambigu), sans changement ; C, si elle est vraie, est versée au dossier transmis à Fred et au propriétaire (elle dit où un style pourrait se poser, pas comment le coder).

Essai de l'instrument (2 matchs, non décisif) : part engagée 0,862, probabilité moyenne 0,856, Teamwork médian 66,5 ; relances 54,7 % ; 242 épisodes de 8,5 s par équipe et par match ; engagés disponibles 7,35, receveurs proches 2,61, suiveurs réalisés 2,64.

### Résultats (18/12/2026, PC)

Série : `.scratch/v2-realisme/mesures/L171-sonde-100.log` (encodé cp1252), `.json` ; graines 0 à 99, 100 matchs appariés, 18 processus, 26,0 min.

- **Q1, H1 établie** : part des éligibles engagés 0,873, probabilité moyenne au tirage 0,873 (écart 0,000) ; Teamwork effectif médian des joueurs de champ tirés 70,0 (déciles 55 / 85 ; 180 joueurs : moins de 50 : 4, 50-61 : 37, 62-69 : 38, 70-79 : 56, 80 et plus : 45) ; probabilité par joueur médiane 0,906 (0,605 à 0,950). Constantes : `_FOLLOWS = (0.8, 0.25, 0.55, 0.95)` (`v2engine/defense.py:196`), centre 62 et pente 2 de la forme en S (`v2engine/attributes.py`), tirage `v2engine/defense.py:517-523`, `FOLLOW_M` 15 m (`:200`), `REST_DEFENDERS` 2 (`:221`) ; exclusions (contre-pressing) : 14,0 % des joueurs de champ au lancement, sans effet sur la part (elle se calcule sur les éligibles).
- **Q2** : par club, de 0,775 (Le Mans FC) à 0,930 (RC Lens), écart 0,155.
- **Q3, H2 établie** : 508 pressings lancés par équipe et par match (403 déclencheurs, 105 contre-pressings) ; 53,4 % pendant un épisode actif (seuil 40 %) ; 237 épisodes distincts par équipe et par match, 8,3 s en moyenne, 32,9 min en épisode par match ; 2,15 tirages par épisode.
- **Q4** : avec les suiveurs contre sans suiveurs, récupérations dans le tiers adverse 4,085 -> 5,095 (+ 1,01, IC [+ 0,54 ; + 1,48], n = 200 équipes) ; pente 1,16 pour 1,0 d'engagement ; écart nécessaire pour l'effet minimal détectable (0,77) : 0,67, contre + 0,035 au plus avec le levier de 1,15 : **aucune base atteignable** (facteur 19, un minimum : la pente est surestimée près de la saturation) ; contraste entre clubs (0,155) : environ 0,18 récupération haute, non détectable non plus.
- **C vraie selon sa règle, mais qualifiée** (réserve A1 de l'expert, acceptée) : par pas d'épisode avec porteur adverse, 7,37 engagés disponibles, 2,71 receveurs à 15 m ou moins, 2,76 suiveurs réalisés. Les deux derniers comptes sont des majorants (suiveurs cumulés depuis le dernier lancement, `followed` vidé seulement à `v2engine/defense.py:520` ; receveurs déjà marqués compris, que le moteur exclut, `:742-747`) : seul « engagés bien plus nombreux que les receveurs » est établi ; le tirage reste un facteur de qualité (proximité du suiveur choisi, `:761-763`).
- Limites : le premier critère de H1 (probabilité moyenne égale à la part engagée) est vrai par construction pour un tirage de Bernoulli, c'est un contrôle de l'instrument ; H1 tient sur la médiane de Teamwork (A2). La pente de Q4 mêle le pressing propre et le pressing adverse, les deux équipes perdant leurs suiveurs (A4) ; la conclusion n'en dépend pas, vu la marge.

**Lecture des suites** : la suite « positif » (H1 ou H2 établie) supposait qu'un correctif du tirage rendrait le style visible ; Q4 et C le réfutent. Avis de Fred (niveau 3) : aucun correctif, D-37 reformulée, constat H2 versé à D-36. Décision du propriétaire du 18/12/2026 (DEC-133) : « A, rien dans le moteur (Recommandé) ». Aucun ticket créé (DEC-108) ; aucun fichier de `v2engine/` modifié ; aucune série du style Pressing (la sonde refuse de tourner si `STYLE_LEVERS` n'est pas vide).

## Acceptance criteria

- [x] Hypothèse et suites écrites avant la mesure (fait à la création)
- [x] Q1 : part de la courbe, de la distribution de Teamwork et des exclusions dans la base de 87 %, constantes citées avec fichier et ligne
- [x] Q2 : engagement par club, écart entre le plus et le moins collectif
- [x] Q3 : part des relances pendant un épisode actif, épisodes distincts par match
- [x] Q4 : marge nécessaire par calcul de puissance (style à 1,15, et contraste dû aux attributs seuls)
- [x] Aucun fichier de `v2engine/` dans le diff ; aucune série du style Pressing

## Comments

- 18/12/2026, Claude : créé sur décision du propriétaire (DEC-131), après la clôture sans correction du `L08b-d` (DEC-130).
- 18/12/2026, Claude : diagnostic livré (H1 et H2 établies, Q4 : aucune base atteignable, C vraie) ; avis de Fred (niveau 3) ; décision du propriétaire (DEC-133, « A, rien dans le moteur (Recommandé) »).
- 18/12/2026 — clôture allégée (mesure seule). Expert : APPROVED_WITH_RESERVATIONS (`L171-expert-1.md`). QC : VALIDÉ. Réserve A1 (lecture C fondée sur des comptes cumulatifs, présentée comme un fait) : acceptée par le propriétaire le 18/12/2026 (« Accepter A1 ») ; C qualifiée dans ce ticket, D-37 et l'historique de DEC-133. A2 et A4 (limites) faites dans ce ticket ; A3 (`followed` partagé entre les deux équipes) versée à D-36. Points à surveiller à `L142` : 32,9 min en épisode de pressing d'équipe par équipe et par match ; relances (D-36) ; tout emplacement futur du style avec sonde de non-saturation et calcul de puissance.
