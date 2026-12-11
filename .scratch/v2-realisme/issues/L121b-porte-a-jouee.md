# L121b: Porte A jouée (cœur collectif, bascule comprise)

**Origine :** découpage du `L121` (décision du propriétaire du 11/12/2026).

**What to build :** jouer la porte A selon `docs/agents/portes.md` (contrat validé le 11/12/2026) : candidat `eeded09` (pointe de `claude/v2-realisme-L105`), référence `main` `50b077c`, exceptions (figés : `L119d` ; charge MDC et MC : `L117`), graines 0 à 99, PC ; tableau rendu ; rejeu des alertes et des écarts du `L105` sur les graines 100 à 199 (face-à-face du gardien d'abord) ; lecture seule rapportée ; verdict au propriétaire.

**Blocked by :** `L121a`. **Bloque :** fusion du thème A dans `main` (sur GO), lots du thème B, `L122`, `L118b` s'il est créé.

**Status:** livré (12/12/2026), validé expert + QC — **porte A verte** (décision du propriétaire du 12/12/2026)

## Estimation

**1 h 55** = travail 1 h 15 (lecture 30 min, rejeu 30, rapport 15) + clôture allégée 40 (mesure seule). Temps machine à part : environ 1 h 30 (traces et suivi du candidat, rejeu banc et bloc sur 100 à 199 avant et après le `L105`, sauts de ligne).

## Acceptance criteria

- **Classification** : mesure seule (aucun fichier de `v2engine/`).
- **Critère d'arrêt** : une ligne rouge après rejeu : retour au propriétaire, aucun lot du thème B ; face-à-face du gardien rouge -> diagnostic ciblé, pas de patch.
- [x] Tableau de la porte A (25 tests), lecture seule et écarts du `L105` rapportés
- [x] Alertes et rouges rejoués sur les graines 100 à 199
- [x] Trace conservée dans `portes.md` (révisions, relevés, tableau)
- [x] Verdict au propriétaire : **vert** (12/12/2026)

## Résultat (11-12/12/2026, PC)

**Tableau (graines 0 à 99)** : `mesures/L121b-porte-a.log`, commande `.venv\Scripts\python.exe -m scripts.porte A banc-ref=mesures/L116-apres-100.json banc-cand=mesures/L105-apres-100.json trace-ref=mesures/L119b-base-trace-100.json trace-cand=mesures/L121b-cand-trace-100.json suivi-ref=mesures/L119b-base-suivi-100.json suivi-cand=mesures/L121b-cand-suivi-100.json bloc-ref=mesures/L119d-bloc-100.json bloc-cand=mesures/L105-apres-bloc-100.json banc-l117=mesures/L117-apres-100.json` (chemins sous `.scratch/v2-realisme/`). **24 lignes vertes sur 25, 1 rouge**, 0 alerte :

| # | Métrique | Écart (référence -> candidat) | Verdict |
|---|---|---|---|
| 1 | Changements de rôle par match | 15 550 -> 14 970 (− 3,7 %) | vert |
| 2 | Allers-retours en 2 s, défense replacement | − 3,2 % | vert |
| 3a | Arrêts, défense replacement | 8,59 -> 6,01 par minute (− 30 %) | vert (baisse voulue) |
| 3b | Arrêts, possession tenir sa place | − 53 % | vert (baisse voulue) |
| 4 | Cibles à 10 m/s ou plus, camp défense | 28,9 -> 23,6 par minute (− 18 %) | vert |
| 5 | Joueurs figés (contre `L119d`) | 14,1 -> 14,6 (+ 3,7 %, p = 0,34) | vert |
| 6 | Coulissement sur 5 s | − 0,4 % (p = 0,29) | vert : pas de dégradation depuis le `L116`, sujet non réglé |
| 7 | Compacité autour du ballon | − 0,3 % | vert |
| 8a / 8b | Distances défense-milieu / milieu-attaque sans ballon | − 0,3 % / + 0,1 % | vert |
| 9 | Pressings suivis d'une récupération en 5 s | − 1,1 % | vert |
| 10 | Couverture du presseur | + 1,1 % | vert |
| 11 | Buts en transition | − 5,0 % (p = 0,61) | vert |
| 12 | Buts sur second ballon | + 0,05 (p = 0,22, non significatif) | vert |
| 13 | Ballons libres disputés | − 3,0 % | vert |
| 14 | Hors-jeu | − 7,4 % (p = 0,23) | vert |
| 15 | Course rapide, AD, AG, BU, LB, MOC, RB ; MC et MDC contre `L117` | de − 2,3 à + 4,8 % | vert |
| 15 | **Course rapide, DC** | 387,5 -> 410 m (**+ 5,8 %, p = 1e-4, significatif après Holm**) | **ROUGE sur 0 à 99** |
| info | Course rapide MC, MDC contre `main` (dette du `L117`) | + 7,1 %, + 5,3 % | dette acceptée, non bloquante |

**Rejeu sur les graines 100 à 199** (`mesures/L121b-rejeu.py`, `L121b-rejeu-g100-199.log` ; banc des trois révisions, sonde du bloc avant et après le `L105`) :
- **Course rapide des DC** (`50b077c` -> `eeded09`) : + 2,1 % (± 3,1 %, p = 0,16) : **non confirmée** ; sur 200 matchs, environ + 3,9 %, dans la bande. Le `L105` n'y est pour rien : `16bdc2d` -> `eeded09`, DC − 3,0 % (p = 0,017) ; la hausse vient de la chaîne `L117` à `L119` (déjà + 3,9 % au `L117` sur 200 matchs, hors de la réserve qui ne nommait que MDC et MC).
- **Écarts du `L105`** (`16bdc2d` -> `eeded09`, chacun à 95 %) : (1) face-à-face du gardien + 1,49 ± 2,3 par match (+ 2,6 %, p = 0,20) : **non confirmé** (tirs en face-à-face + 0,49 ± 1, buts − 0,22 ± 0,72) ; (2) repli après une attaque de la surface + 0,35 point (sens opposé) ; (3) hauteur du bloc après la 90e + 0,7 m (sens opposé) ; (4) passes longues du gardien libre − 5,2 points (sens opposé, 11 matchs) ; (5) contrôles ratés Stamina 0-40 + 2,9 (p = 0,33, 10 matchs). **Aucun confirmé : verts.**
- **Part du temps de décision en replacement sans ballon jugé urgent** : 23,6 -> 24,7 % (+ 1,0 point, p = 0,002) ; DC 16,1 -> 16,6 % (p = 0,08) : effet direct du `L105`, faible. Figés : 14,3 -> 15,0 (p = 0,26) ; DC 3,13 -> 3,42 (p = 0,27) : non amplifiés.

**Lecture seule** :
- Dimensions du bloc (banc, candidat, 0 à 99) : longueur sans ballon 32,8 m, avec ballon 34,5 m ; largeur sans ballon 39,2 m, avec ballon 44,4 m : dans le repère réel 31-46 x 35-48 m. Corrélation latérale (2 s) 0,60 ; centre de l'équipe / ballon 0,19. Bascule des revenants : prise de rôle 0,7 s, dispersion 0,2 s ; premier pas des revenants loin de leur cible 1,3 s, dispersion 0,9 s.
- **Sauts de la ligne sans ballon** (`mesures/L121b-cand-ligne-100.log`) : sauts francs de plus de 2 m, 14,5 par minute d'équipe sans ballon (dont 9,41 à la passe) contre 14,6 au `L120` ; retournements en profondeur de la dernière ligne 6,34 par joueur et par minute contre 6,35 avant le `L120` : **dette connue, non-régression**.
- Points du `L119` : arrêts défense replacement 6,01 par minute (plafond surveillé 6,0 : au bord, sans changement depuis le `L119` : 5,98 au contrat du `L121`, 5,99 au tableau du `L119b`, même ordre ; à surveiller à la porte D) ; course rapide au-dessus de 19,8 km/h : voir ligne 15.
- **Non mesuré ici** : Teamwork contre Work Rate (réserve A2 du `L119` : effet sur la distance et sur l'allure de fermeture d'une ligne de passe) ; il faut des séries par profil d'attribut, hors du budget de la porte : à reprendre dans un ticket dédié si le propriétaire le veut.

**Verdict proposé** : **porte A verte après rejeu** (une ligne rouge sur 0 à 99, non confirmée sur 100 à 199 ; cinq écarts du `L105` non confirmés). Selon la règle, le propriétaire tranche ; vert -> fusion du thème A dans `main` sur son GO, puis thème B.

## Comments

**12/12/2026, clôture (passage 1, clôture allégée)** : expert `APPROVED_WITH_RESERVATIONS` (rapport `mesures/L121b-expert-1.md`), QC `VALIDÉ` ; décision de clôture VALIDÉ avec réserves acceptées.
- A1 [réserve] : course rapide des DC + 3,9 % [+ 1,9 ; + 6,0] sur 200 matchs, réelle, créée par la chaîne `L117` à `L119`, hors de toute réserve nommée.
- A2 [réserve] : Teamwork contre Work Rate (lecture seule du contrat) non mesuré.
- A3, A4, A5 [facultatifs] : corrigés (mention périmée de `portes.md` retirée ; retournements en profondeur 6,34 contre 6,35 ajoutés ; référence des arrêts harmonisée, 5,98 et 5,99).
- QC : réserve de périmètre (horodatages et commit du contrat non vérifiables par lui) : vérifié par la session, `git show c217dec:docs/agents/portes.md` contient la section « Porte A », commit antérieur aux séries `L121b-*` ; trou de process inscrit au journal et règle « Trace du contrat » ajoutée à `portes.md`.
- **Décision du propriétaire (12/12/2026)**, avec ses mots : « porte A verte, L121b validé, thème A prêt à fusionner dans main. Avant fusion, créer les tickets des défauts restants et les inscrire au tableau de bord permanent (règle 6). » ; A1 acceptée comme dette n° 5 du tableau (« Charge DC +3,9 % [+1,9;+6,0] pré-L105 ±5 % A1 L105 porte D » ; « ne pas regrouper les lignes 4 et 5 (deux postes, deux causes) ») ; A2 : ticket dédié `L126` (« Teamwork vs Work Rate (diagnostic double comptage) ») ; tickets `L125` (coulissement, diagnostic seul) et `L127` (départ arrêté du test de scène du `L105`) créés avant la fusion ; tableau des dettes (9 lignes) dans `docs/agents/portes.md`. « Je te confirme de créer les tickets L125, L126, L127 avant fusion, puis fusionner le thème A. Pas l'inverse. »
- Temps réel : environ 1 h 45 de travail (lecture du tableau 25 min, rejeu et script 30, rapport 25, clôture allégée 25) contre 1 h 55 estimées (− 9 %) ; temps machine à part environ 2 h 30 (séries interrompues deux fois par la fin de session, relancées).
