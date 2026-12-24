# L55c: Timing du saut et hauteur de contact de la tête

**Status:** livré (23/12/2026), validé expert + QC

**Origine :** découpage du `L55` au lancement (DEC-228), demande du propriétaire du 22/12/2026 : « la hauteur du ballon et de la détente, un ballon légèrement trop haut ne pourra pas être repris avec force. Le timing du saut joue énormément chez les bons joueurs de tête » ; modèle de Fred (DEC-229, niveau 3, validé par le propriétaire le 22/12/2026 : « Tout valider »). Phase 2 (défense), ajouté à la fin de la phase, avant la porte 2 (`L54`), règle 2.

**Blocked by :** `L55b`. **Bloque :** porte 2 (`L54`), `L56`, `L57`, `L58`, `L80`.

## What to build (DEC-229)

- **Timing du saut :** écart Δt ~ N(0, σ_t), tiré une seule fois par joueur et par ballon aérien (flux DUEL, jamais à chaque pas) ; plafond effectif = plafond − ½·g·Δt² (la tête n'est pas au sommet de la parabole du saut). σ_t de 0,15 s (Heading 11) à 0,03 s (Heading 99), linéaire (non trouvé). Le même plafond effectif sert à l'atteinte du ballon, au duel aérien (`duel_aerien.effective_height_m`, sans bonus en plus) et à la marge de force.
- **Hauteur de contact :** marge m = plafond effectif − z du contact ; vitesse de la tête u multipliée par un facteur 1 si m ≥ M_cou, linéaire jusqu'à F0 à m = 0 (tête tendue) ; M_cou = 0,20 m, F0 = 0,3 (non trouvés).
- **Contact au front :** seul, le joueur prend le ballon au plafond moins M_cou (il le laisse descendre) ; disputé, il doit être premier (bout du saut, plus faible).
- **Attribut :** Heading seul porte le timing (exécution apprise) ; Jumping Reach reste la hauteur maximale (R5) ; Heading entre dans le duel aérien (carte des attributs modifiée, décision du propriétaire du 22/12/2026 : « Tout valider »).

## Contrat (repris au lancement, 23/12/2026, écrit avant le code et avant la série « après »)

- **Classification :** systémique (la hauteur atteinte touche l'atteinte, le duel aérien et la défense des centres) ; fusion après la porte 2.
- **Instant de prise (DEC-248, Fred niveau 3) :** `max(t1, min(front, adversaire, sortie du rayon))` : `t1` premier instant sous son plafond effectif ; front : ballon sous max(plafond effectif - M_cou, épaule) ; adversaire : premier instant où un adversaire non écarté peut le jouer (son plafond nominal, gardien compris) ; ballon qui monte : `t1`. Propriétaire, 23/12/2026 : « Oui, selon son avance (Recommandé) ».
- **Tirage :** un par joueur et par vol, seulement si le ballon passe au-dessus de sa portée debout, ou s'il dispute un duel aérien ; vidé au premier contact (joueur ou sol). Perte bornée par la détente (il reste sur ses pieds). Mains du gardien dans sa surface, anticipations, contres et tirs : plafond nominal.
- **Critères (100 matchs PC, graines 0 à 99, 18 processus ; base : moteur du `L191`, `v2engine/` inchangé depuis) :**
  - **A1** (calcul exact) : perte moyenne 0,11 ± 0,03 m à Heading 11, sous 0,01 m à 99 ; duel entre deux joueurs identiques sauf Heading, 99 contre 11 : 60 à 66 % ; vitesse du cou d'une tête tendue (moyenne sur les marges de 0 à 5 cm) à 45 % ou moins de celle du front (propriétaire, 23/12/2026 : « Oui, sur le cou (Recommandé) »).
  - **A2** : perte par classe de Heading (0-50, 51-64, 65-99) décroissante, intervalles à 95 % disjoints. Dénominateur : tous les tirages du match, pas les seuls contacts.
  - **A3** : par duel, chance avec les Δt tirés moins chance avec Δt = 0 ; pente selon la différence de Heading positive, intervalle à 95 % (rééchantillonnage des matchs) au-dessus de 0.
  - **A4** : têtes jouées sans adversaire qui limite l'attente : marge d'au moins 0,15 m dans 75 % des cas ou plus (seuil de Fred, sans repère réel).
  - **A5** (précisé le 23/12/2026 avec Fred, après un essai de 6 matchs, avant la série) : attentes suivies, au pas suivant, ni d'un choix de geste (laisser descendre compris), ni d'un duel, ni d'une faute, ni d'une touche d'un autre joueur : 1 % ou moins des têtes jouées (seuil de Fred, sans repère réel) ; joueur déjà interdit de jouer (`_cannot_contest`) hors du compte. Lecture d'origine (« jamais touchés par lui ») : 5,1 % à l'essai (6 sur 118), dont 4 « laisser descendre » choisis après un vrai contact et 2 ballons joués par l'adversaire (un duel perdu ; un joueur bousculé pendant l'attente) ; rapportée à côté, et A5 relu sans les graines 0 à 5. Touche d'un adversaire sans duel : cause donnée ; adversaire oublié par `_opponent_instant` : 0 toléré.
  - **A5b** (ajouté en même temps) : part des laisser-descendre (43i) jamais retouchés par le joueur, base contre après, appariée par graine : pas de hausse au-delà de max(5 %, 1,96·SE).
  - **A6** : batterie des 12 indicateurs, gardes des dettes et duels aériens par match dans la bande DEC-155.
- **Puissance déclarée :** écart attendu en match d'environ 2 points de chance entre duellistes (écart de Heading de 10 à 15) ; invisible sur les victoires brutes (± 3 points sur environ 1 000 duels), qui restent un témoin non décisif ; visible sur l'écart apparié de A3 (écart-type d'environ 0,10 par duel, ± 0,6 à 0,9 point). A2 relit la loi tirée : il prouve le branchement, pas l'effet sur le jeu.
- **Témoins (A7, sans seuil) :** part remise / tir / dégagement, têtes par match, marge, vitesse de départ des remises, victoires par écart de Heading, fautes aériennes, buts, tirs et face-à-face (règle 4).
- **Critère d'arrêt :** échec de A1 à A6 (A5b compris) : arrêt et retour au propriétaire, pas de seconde version. Alerte de batterie : rejeu sur les graines 100 à 199.
- **Constantes :** celles de DEC-229, validées ; aucune nouvelle.

### Test de légitimité des constantes (`docs/AUTHORED_RULES.md`, section 2 ; registre `docs/REGISTRE_CONSTANTES.md`)

- **Écart de timing 0,15 à 0,03 s (`portee.TIMING_SIGMA_POINTS`).** (a) Paramètre de loi (courbe d'attribut), continu en Heading, sans seuil. (c) Valeur réelle non trouvée ; à calibrer (CAL-01). (d) Ablation : σ nul, Heading n'entre plus dans l'atteinte ni dans le duel. (e) Contradiction : aucune ; la perte suit la chute libre (½·g·Δt²), se retranche une fois du plafond de portée existant, bornée à la portée debout, et la même perte sert à l'atteinte et au duel ; les mains du gardien gardent leur loi.
- **Marge du front 0,20 m (`tete.NECK_MARGIN_M`) et part du cou au sommet 0,3 (`tete.NECK_FLOOR`).** (a) Paramètres d'une loi continue de la marge ; aucun seuil de comportement. (c) Non trouvées ; à calibrer (CAL-01). (d) Ablation : marge nulle ou part 1, une tête du bout du crâne vaut une tête du front. (e) Contradiction : aucune ; la part ne multiplie que la vitesse de la tête du `L55a`, dont la loi du choc (restitution) est inchangée ; même part pour le choix et l'exécution.
- **Aucune séquence authored.** L'instant de prise ne lit que la trajectoire, les plafonds et la portée.

## Base (moteur du `L191`, `3554443e`, 100 matchs, graines 0 à 99, PC, sonde neutre : empreintes 100 sur 100)

- 20,65 têtes jouées et 14,83 duels aériens par match.
- **Têtes prises au sommet de la portée (marge sous 5 cm) : 88,0 % des contacts seuls, 82,3 % des disputés.** Seul, le joueur prenait le ballon du bout du crâne sans raison, et sa force n'en dépendait pas (9,50 m/s au sommet, 9,43 m/s à 20 cm ou plus).
- Heading n'entrait ni dans la hauteur atteinte ni dans le duel (perte nulle).

## Ce qui a changé

- `portee` : écart-type du timing, perte de hauteur, plafond effectif (seul calcul) ; `match._draw_timing` : un tirage par joueur et par vol, gardé sur le ballon (`BallState.jump_timing`).
- `duel_aerien` : hauteur effective moins la même perte.
- `match._head_instant` et `match._opponent_instant` : instant de prise (DEC-248).
- `tete.neck_share` : part du fouet du cou selon la marge ; posée sur le double de la tête, donc même loi pour le choix et l'exécution. Tir et dégagement de la tête inchangés (`L56`, `L57`).

## Résultats (100 matchs, graines 0 à 99, PC, 18 processus ; `L55c-lecture.log`, `L55c-batterie.log`, `L55c-comparaison.log`)

| Critère | Attendu | Mesuré | Verdict |
|---|---|---|---|
| A1 (tests) | perte 0,11 ± 0,03 m à 11, sous 0,01 à 99 ; duel 60 à 66 % ; cou tendu 45 % ou moins | `test_v2engine_timing_saut.py` | tenu |
| A2 | décroissante, intervalles disjoints | 0,056 [0,053 ; 0,059], 0,035 [0,033 ; 0,036], 0,023 [0,022 ; 0,024] m (8 846 tirages) | tenu |
| A3 | pente positive | 0,051 point de chance par point de Heading [0,036 ; 0,067] (1 611 duels) | tenu |
| A4 | 75 % ou plus | 86,4 % [83,6 ; 89,0] (711 têtes) | tenu |
| A5 | 1 % ou moins | 0 sur 2 196 têtes ; 0 sur 2 078 sans les graines 0 à 5 (`L55c-complements.log`) ; 260 attentes | tenu |
| A5b | pas de hausse hors bande | 52,0 → 54,6 % (+ 4,9 %, bande ± 12,9 %) | tenu, sans force probante : aucune hausse démontrée, mais une hausse de moins de 12,9 % n'était pas détectable |
| A6 | batterie, gardes, duels dans la bande | batterie 0 alerte ; gardes vertes ; duels 14,83 → 16,11 (+ 8,6 %, bande ± 8,7 %) | tenu, de justesse sur les duels |

- **Lecture d'origine de A5** (« jamais touchés par lui ») : 114 attentes sur 260, 5,19 % des têtes. Suites : 237 rejugées, 11 faute ou sortie, 9 coéquipier, 3 adversaire sans duel (les trois : joueur écarté entre-temps, aucun adversaire oublié), 0 perdu.
- **Effet en match de Heading modeste** : 0,051 point par point, soit environ 0,8 point de chance pour l'écart médian entre duellistes (15 points), moins que les 2 points annoncés avant la série. Les victoires brutes ne le montrent pas (témoin).
- **Force** : remise tendue 7,93 m/s [7,83 ; 8,03], au front 9,35 [9,23 ; 9,48] ; à la base, aucun écart. Têtes tendues : 10,6 % des contacts seuls, 51,5 % des disputés.
- **Duels aériens** : intervalle de l'écart [- 0,01 ; 2,57] ; bascules - 0,47 par match, contacts par derrière + 0,99, relances longues + 0,83 duel. Hausse probable, tout près de la borne, sans puissance déclarée pour cette garde ; cause non mesurée ; hypothèse : le joueur qui attend laisse à son adversaire le temps de disputer le ballon.
- **Témoins (règle 4)** : buts 5,34 → 5,69 (+ 6,6 %, bande ± 10,9 %), tirs par équipe 16,43 → 17,20 (+ 4,7 %, bande ± 5,0 % ; écart + 0,77 [0,14 ; 1,40], significatif brut, pas après contrôle des fausses découvertes : hausse probable), face-à-face 18,64 → 19,04 (+ 2,1 %, bande ± 7,4 %) : aucune baisse, hausses dans la bande. Têtes 20,65 → 21,96 ; répartition remise, tir, dégagement inchangée ; fautes aériennes + 0,22 (non significatif).
- **Ballons laissés descendre (43i)** : l'échec existait avant (environ un sur deux). Tous cas groupés : 51,6 → 56,3 % (362 sur 701, 396 sur 703 ; `L55c-complements.log`) ; aucune puissance n'avait été déclarée pour A5b. Ceux nés d'une attente échappent plus souvent (67 sur 92, contre 329 sur 611 pour les autres) ; ces ballons ne sont pas comparables sans contrôle. Dette D-78, propriétaire, 23/12/2026 : « Dette au L57 (Recommandé) ».
- **Déterminisme** : 18 matchs rejoués sans la sonde, empreintes 18 sur 18 (`L55c-empreintes.log`).

## Tests

- 22 tests nouveaux (`tests/test_v2engine_timing_saut.py`) ; trois scènes du duel aérien jouées à timing parfait (elles jugent taille et contact) ; `test_sonde_figes.py` : graine 11 → 4 (la 11 n'a plus de joueur figé en 45 min ; graines 0 à 17 relevées).
- Suite complète : 4683 passés, 5 ignorés (PC, en parallèle, 0:06:12).
- **Non vérifié à l'écran** : tête tendue contre tête du front, joueur qui laisse descendre le ballon ; la vérification à l'écran demandée par la réserve A3 du `L55a` n'est pas faite non plus : dette D-79, portée par le `L56`.

## Décisions de Fred

- DEC-248 (niveau 3) : instant de prise et lecture du critère des 45 %, validés par le propriétaire. Niveau 1 ou 2, appliqués : tirage par vol, plancher à la portée debout, plafond ordinaire pour les mains du gardien et les anticipations, hauteur jouée par le gagnant, champ du double, A5 précisé et A5b ajouté avant la série.
- Point à relire par l'expert : cumul de Heading (hauteur, force, précision), calculé par Fred à × 3,2 à 99 contre 11 et × 1,5 à 75 contre 45.

## Estimation

2 h 30 de travail effectif (Fred, DEC-229), confiance faible. Reprise au lancement (23/12/2026) : 3 h (analyse 40 min, développement 50 min, tests 30 min, mesures et lecture 25 min, documentation et revue 35 min), confiance moyenne ; machine à part, environ 45 min.

Durée réelle : environ 1 h 35 de travail effectif, clôture comprise (− 47 %) ; cause : modèle et constantes déjà validés (DEC-229), sondes du `L55b` réutilisables ; machine : trois séries de 100 matchs et une de base refaite pour A5b (51 min), deux suites (13 min).

## Comments

- 23/12/2026, `/valider-ticket-simulafoot`, passage 1 :
  - Expert : APPROVED_WITH_RESERVATIONS (empreinte `cc6387aa`). A1 et A2 FOND, A3 RÉDACTION, A4 et A5 facultatives (duel tout près de la fin du pas ; marge du front de 0,20 m à revoir à CAL-01).
  - QC : REFUSÉ, un seul point, documentaire : test de contradiction (e) absent pour les trois constantes. Code, tests et chiffres conformes.
  - Réserve A1 (garde A5b sans force probante ; ballons nés d'une attente perdus près de trois fois sur quatre ; condition : le `L57` les lit à part, à situation comparable) : acceptée par le propriétaire le 23/12/2026 : « Accepter A1 (Recommandé) ».
  - Réserve A2 (hausse probable des duels aériens et des tirs ; condition : la porte 2 les lit aussi contre la série du `L191`) : acceptée par le propriétaire le 23/12/2026 : « Accepter A2 (Recommandé) ».
  - Corrections, documentaires seulement : test (e), force de A5b, chiffre groupé, intervalle des tirs, D-78, carte (A3), conditions portées aux fiches `L57` et `L54`, `L55c-complements.log`.
- 23/12/2026, passage 2 (code inchangé, même empreinte) :
  - Expert : APPROVED_WITH_RESERVATIONS (A3 levée ; A1 et A2 maintenues, déjà acceptées par le propriétaire ; A4 à A6 facultatives, A6 corrigée dans la carte). QC : VALIDÉ (deux remarques de rédaction, corrigées).
  - Décision de clôture : VALIDÉ. Systémique : fusion dans `main` après la porte 2 (`L54`), sur GO du propriétaire.
