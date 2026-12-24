# L54b1: Rapport défensif de match, comparé au football réel (mesure seule)

**Status:** livré (24/12/2026), validé expert + QC

**Origine :** découpage du `L54b` (DEC-267, 24/12/2026 ; propriétaire : « Deux tickets (Recommandé) »). Phase 2, après `L54a` ; la phase 3 l'attend, avec `L54b2` et `L54c`.

**En quoi il consiste :** rien ne change dans le jeu. Un script joue des matchs et dit comment l'équipe défend, à côté du même calcul sur de vrais matchs : trous entre voisins, défenseur en retard, attaquants libres, axe laissé vide, largeur, fautes, hors-jeu, relances, ballons perdus, origine des buts.

**Classification :** mesure seule. **Critère d'arrêt :** définition inapplicable au réel, ou moins de 30 cas d'un côté : « sans repère » ou « pas de lecture », jamais un écart ; sonde qui change un match : pas de série.

## Contrat du lancement (24/12/2026, avant toute mesure du moteur)

Avis de Fred (DEC-267, niveau 3), seuils validés par le propriétaire le 24/12/2026 : « Valider les seuils (Recommandé) ». Seuils de lecture, jamais des constantes du moteur.

**Règle de lecture (trois issues).** Écart relatif moteur / réel, matchs rééchantillonnés des deux côtés (2 000 tirages), intervalle à 95 % : entièrement au-delà de ± 20 % : **écart signalé** ; entièrement en deçà : **ordre de grandeur** ; sinon : **non tranché**. Les 20 % sont une convention d'instrument, sans source. Aucun vert, aucun rouge.

**Suites écrites d'avance.** Écart signalé : fiche de dette complétée, ou dette nommée avec porteur et rendez-vous ; aucun ticket créé (DEC-108), aucune cible de volume (règle d'or). Ordre de grandeur : dit au rapport. Non tranché : dit au rapport, sans série de plus.

**Relevé.** Toutes les 0,5 s, ballon tenu par un joueur de champ adverse, coups de pied arrêtés exclus (réel : phase `set_play` ; moteur : 5 s après un corner ou un coup franc, durée médiane de cette phase, `L192`). Distances au but défendu. La même fonction lit le moteur et le réel.

| # | Indicateur | Lecture principale (une seule par ligne) | Réel (avant la série) | Source |
|---|---|---|---|---|
| 1 | Trou de plus de 18 m entre deux défenseurs voisins (au moins 4 défenseurs de métier) | ballon à 25-40 m | 7,2 % | SkillCorner, ligne entière à l'image |
| 2a | Défenseur le plus reculé à plus de 3 m derrière la médiane | ballon à 25-40 m | 13,0 % | idem |
| 2b | Passe où un attaquant n'est gardé en jeu que par le plus reculé | toutes les passes du jeu | 17,3 % (tous à l'image 15,4 %) | SkillCorner, passes des événements |
| 5 | Attaquant sans ballon dans la surface, en jeu, libre à 3 m | ballon à 25 m ou moins | 41,9 % (tous à l'image 34,7 %, Metrica 38,9 %) | SkillCorner |
| 6 | Axe devant la surface (16,5 à 30 m, 11 m de part et d'autre) sans joueur de champ | ballon à 25-40 m | 3,1 % (Metrica 2,9 %) | SkillCorner, tous à l'image |
| 7 | Largeur de l'équipe qui défend | ballon dans l'axe, à 40-70 m | 36,7 m (Metrica 36,6) | SkillCorner |
| 8 | Fautes à 35 m ou moins de son but, surface comprise, part des fautes | toutes | 20 % | StatsBomb |
| 9 | Hors-jeu sifflés | par match | 4,47 | StatsBomb |
| 10a | Passes du jeu courant des défenseurs réussies | toutes | 78,9 % | StatsBomb |
| 10b | Ballons perdus dans le jeu, repris à 35 m ou moins de son but | par match | 10,9 | StatsBomb |
| 10c | Tir adverse dans les 10 s de ces pertes | part | 16,7 % | StatsBomb |
| 11a | Buts sur coup de pied arrêté (15 s ou moins, penalty) | part, hors contre son camp | 31,2 % | StatsBomb |
| 11b | Buts en contre (15 s ou moins après la récupération) | part, hors contre son camp | 29,5 % | StatsBomb |
| D-57 | Ballon au ras de la ligne (6 m ou moins, 9,16 à 20,16 m de l'axe) : au lâcher, attaquant libre à 3 m dans la zone 9 à 20 m | part des attaquants de la zone | 70,7 % (65 cas sur 92) | SkillCorner |
| D-59 | Réception à 16,5-30 m, tiers central, sans défenseur à 5 m | part des réceptions | 54,2 % (58 cas sur 107) | SkillCorner |
| D-74 | Attaquant sans ballon à 25-40 m du but, libre à 5 m | ballon à 25-40 m | 47,5 % (tous à l'image 44,6 %, Metrica 56,6 %) | SkillCorner |

Tout le reste (autres zones, 5 m, hors-jeu compris, couloir, répartition complète des fautes et des buts, médianes) est de l'information.

**Moteur seul, sans repère réel :**
- 3, sorties en chaîne : un central à plus de 10 m de sa place sans être plus près de son but (`defense.line_exit`), puis un autre en 3 s ou moins, la place du premier encore vide (personne à 5 m) à la seconde sortie ; latéraux à part. Précisé à la validation, avant la série : défense placée, sortie d'au moins 1 s, mesurée aussi par rapport aux places de la dernière seconde, et la seconde commence après la première. Sans cela, la sonde comptait surtout la place qui saute avec le ballon (63 chaînes de centraux par match, deux sorties au même instant).
- 4, défenseur attiré hors de sa zone : même sortie, défense placée, parti de sa place, sans adversaire à 5 m, 1 s ou plus ; presseur à part.
- 9 bis, attaquant à 0,5 m ou moins de la ligne au départ de la passe : 0 à 0,3 m (tolérance du moteur, D-64) et 0,3 à 0,5 m.
- 11 bis, buts sur passe dans le dos et en face-à-face : recoupent les familles, jamais dans la même somme. Cartons : absents du moteur, gravité de la faute seulement.

**Repères corrigés avant la série** (critiques de Fred vérifiées dans les scripts) : positions estimées de SkillCorner publiées à part et contrôlées sur Metrica (l'axe vide passe de 6,8 à 2,3 %) ; ballons perdus lus à l'endroit où l'adversaire les reprend, contrôlés à 40 m contre Opta (16,7 par match pour 11,5 à 16,7), remises en jeu perdues exclues des deux côtés ; buts : une seule fonction pour le moteur et le réel (`goal_family`), sur la suite des gestes balle au pied et des remises, contrôles ratés et dégagements ne coupant pas l'attaque ; ce n'est pas la règle de `v2_chain.goal_origin`, et le numéro de possession de StatsBomb fondant une perte aussitôt reprise dans la même attaque (contre : 29,5 %, et non les 18 % montrés au propriétaire le 24/12/2026).

**Cas comptés pour le seuil de 30 :** au réel, les faits relevés ; au moteur, les occasions (une part tombée à presque rien reste un écart lisible).

**Issue fragile :** pour les lignes de positions, la même lecture est faite avec l'autre variante du réel (positions estimées comprises, ou seulement les joueurs à l'image). Si l'issue change, elle est dite « fragile » au rapport et ne nourrit aucune dette seule. Une issue peut être fragile par simple manque de précision (« ordre de grandeur » contre « non tranché »). D-57 et D-59 n'ont pas 30 cas entièrement à l'image : l'autre variante y est « trop peu de cas », et ces deux lignes ne sont pas contrôlées contre les positions estimées (risque dit au rapport).

**Puissance (bruit du réel seul, `L54b1-reel-puissance.log`) :** ligne 1 [− 18 ; + 27 %], ligne 6 [− 27 ; + 48 %], D-57 [− 15 ; + 26 %], D-59 [− 15 ; + 20 %] ; ligne 2a [− 15 ; + 18 %], tout juste ; les autres à ± 9 % ou moins. « Ordre de grandeur » est hors d'atteinte sur les lignes 1 et 6 quel que soit le nombre de matchs du moteur ; sur D-57 et D-59, il l'est à égalité parfaite.

**Déjà vu avant la série :** six matchs de mise au point (graines 0 à 5), qui font partie des graines 0 à 99. Aucune lecture principale, zone ou seuil n'a changé après eux ; les seuls changements sont ceux des sorties (sans repère réel) des ballons perdus (passe en une touche comptée au moteur, remise perdue exclue au réel) et, à la demande du contrôleur de sonde, de l'origine des buts.

**Validation avant la série (DEC-185) :** empreintes égales à celles de `L195-suivi-100.json` ; valeurs connues retrouvées (hors-jeu 4,44, 24,33 fautes et 5,62 buts par match, `L195-banc-100.json` ; 26,4 % de passes avec attaquant gardé en jeu, `L54a2-cand-alignement-100.log`) ; dix cas relus par indicateur nouveau (1, 3, 4, 10b), huit au moins conformes ; contrôleur de sonde (DEC-260).

**Résultat de la relecture (matchs 1 et 5, `L54b1-validation-cas.log`) :** trous 20 sur 20, chaînes 16 sur 16, défenseurs attirés 20 sur 20, ballons perdus 15 sur 15 (17 à la première version, dont 2 faux, voir plus bas), 15 buts relus au journal, familles conformes à la règle. Pendant une passe en vol, rien n'est relevé mais la durée court : les secondes des lignes 3 et 4 sont approchées. « Au lâcher » (D-57) : dernière image au ras de la ligne.

**Contrôle de sonde, premier passage (24/12/2026) : À CORRIGER.** Six points corrigés : origine des buts (règle différente des deux côtés), positions estimées non affichées, puissance et seuil de 30 cas, coups francs comptés comme passes du jeu au moteur, centre en retrait effacé par un ballon mort, traces de validation. **Second passage : À CORRIGER** sur un point (D-57 et D-59 toujours dites « fragiles », faute de cas), corrigé avec un test ; le contrôleur a écrit : « Une fois faite comme décrit ci-dessous, la série est possible sans troisième passage. »

**Blocked by :** `L54a`. **Bloque :** phase 3.

**Seconde série, écrite avant de la lancer (24/12/2026, DEC-185, point 4).** La première série a été vue en entier (archivée : `L54b1-passage-1-*`).
- **Raison** : défaut trouvé par l'expert à la clôture. Le moteur donne le coup franc de hors-jeu au tireur sans ballon mort ni remise tracée (`match._award_offside_free_kick`) ; la sonde comptait la perte qui suit comme une perte dans le jeu (match 5 : 725,2 s et 5 154,3 s), ce que le réel exclut.
- **Correction** : ce coup franc est une remise (coupure, 5 s sans relevé, tireur non compté tant qu'il n'a pas joué, « coup de pied arrêté » pour l'origine des buts). Rien d'autre ne change : définitions, repères, seuils, graines ; le réel est identique à l'octet.
- **Effet attendu** : 10b et 10c baissent ; 10a, 2b, 7, 11a et 11b bougent à peine.
- **Suites** : les règles de lecture restent celles du contrat ; seule la seconde série est publiée. 10b devient « écart signalé » : D-89 le porte. 10c, 11a, D-57, D-59 ou une ligne de D-86 à D-88 change d'issue : la dette est réécrite avec la nouvelle issue, et DEC-268 revient au propriétaire si ce changement touche une de ses décisions.
- **Contrôle de sonde, troisième passage** : aucun défaut de mesure ; deux préalables (ce texte et l'archivage), faits ; « série possible sans quatrième passage ».
- **Déclaré, sans effet sur les lignes principales** : l'engagement de la seconde période ne fait pas de coupure (au plus une perte par match, à plus de 50 m du but). Un tireur de coup franc de hors-jeu qui conduit puis perd le ballon sans l'avoir joué n'est pas compté.

## Estimation

2 h 15 : analyse 30 min (faite en partie), développement 45, tests 30, mesures et clôture 30. Confiance moyenne. Machine : une série de 100 matchs et la suite, environ 25 min.

**Réel (horloge, contrat et découpage du `L54b` compris, clôture estimée) :** environ 2 h 25, soit + 7 % ; deux définitions reprises au contrôle de sonde (sorties, origine des buts), puis le coup franc de hors-jeu et dix-huit tests à la clôture. Machine : deux séries 31 min, trois suites 23 min, essais environ 20 min.

## Rapport (24/12/2026, PC, `L54b1-rapport.log`)

Fichiers bruts gardés sur le PC, hors dépôt : `L54b1-moteur-100.json` et `L54b1-reel.json` (recalculé en 20 s par `scripts.rapport_defensif reel`).

Seconde série (la seule publiée), 100 matchs, graines 0 à 99 (15,5 min) : empreintes égales à celles du `L195`, 100 sur 100. Valeurs connues retrouvées : hors-jeu 4,44, fautes 24,33, buts 5,62 par match ; attaquant gardé en jeu 26,7 % (26,4 %). Contre la première série : aucune issue ne change ; 10b 8,22 → 8,16 par match, 10c 37,1 → 36,8 %, 2b 26,6 → 26,7 %, l'origine des buts ne bouge pas. Tableau complet : `docs/INDICATEURS_V2.md`, « Rapport défensif comparé au réel ».

- **Écarts signalés (8)** : trous dans la ligne, défenseur en retard, attaquant gardé en jeu, axe vide, tir après une perte, buts sur coup de pied arrêté, D-57 et D-59 (ces deux dettes en sens inverse de leur texte, sans contrôle des positions estimées).
- **Ordre de grandeur (4)** : largeur, hors-jeu, relances, D-74.
- **Non tranché (4)** : attaquant libre dans la surface (fragile), fautes près de son but, ballons perdus, buts en contre.

**Après la série, non déclaré** (`l54b1_hauteur_ligne.py`, `L54b1-hauteur-ligne.log`, 18 matchs contre 20) : à distance de ballon égale, la ligne est 5 à 9 m trop haute quand le ballon est entre 15 et 45 m ; la place demandée l'est déjà. À confirmer au `L196` avant tout correctif.

**Suites (DEC-268)** : D-86 (hauteur, axe vide ; `L196` avant la phase 3), D-87 (alignement, gardé en jeu) et D-88 (trous), `L54b2` ; D-89 (tir après une perte), `L150` ; D-04 et D-39 complétées ; D-57 et D-74 closes ; D-59 requalifiée, `L190`.

**Décisions de Fred** : DEC-267 (découpage, trois issues ; niveau 3) et DEC-268 (suites ; niveau 3), validées par le propriétaire ; conception de D-09 et D-84 (b), niveau 2, appliquée à la fiche `L54b2` ; regroupement des écarts par cause probable, niveau 1.

**Tests** : `tests/test_rapport_defensif.py`, 32 passés ; suite complète 4 842 passés, 5 ignorés (PC, `-n 18`, 7 min 15). Déterminisme : 18 matchs rejoués, relevés identiques. Rien à vérifier à l'écran.

## Acceptance criteria

- [x] Indicateurs du `10j` et du `41` définis dans `docs/INDICATEURS_V2.md`, calculés par la même fonction sur le moteur et sur le réel quand c'est possible
- [x] Rapport publié sur 100 matchs (graines 0 à 99), à côté du réel, trois issues
- [x] D-57, D-59 et D-74 relues sur le moteur courant, cas réels comptés d'abord ; statut écrit dans `docs/DETTES.md`
- [x] Chaque écart signalé : dette complétée ou nommée, porteur et rendez-vous
- [x] Déterminisme, suite complète, durée réelle relevée

## Comments

**24/12/2026, clôture, passage 1** : expert `REJECTED`, contrôle qualité `REFUSÉ`. Non validé.
- Expert : A1 bloquant (coup franc de hors-jeu compté comme jeu courant : 10b, 10c), corrigé, série rejouée ; A2 (réserve FOND : D-87 disait la hauteur juste au milieu, vrai pour la place demandée seulement), textes de D-86, D-87 et DEC-268 corrigés ; A3 à A5 (rédaction) corrigées ; A6 faite (`L190`, `L150`). A7 (facultative : D-89 et volume de tirs, D-02) : ajoutée à D-89.
- Contrôle qualité : division par zéro possible dans la règle à trois issues, corrigée ; seize tests ajoutés (clés, relances, D-57, D-59, D-74, lignes 5, 2a, 2b, miroir des équipes, familles de buts, fautes, chaîne avec un latéral, presseur, hors-jeu).

**24/12/2026, clôture, passage 2** : expert `APPROVED_WITH_RESERVATIONS` (deux réserves RÉDACTION), contrôle qualité `REFUSÉ`. Non validé.
- Expert : deux chiffres de la première série restés dans D-39 et D-88, deux renvois (`PLAN_V2.md`, `portes.md`) ; corrigés.
- Contrôle qualité : le test des relances ne prouvait pas le saut du passeur ; corrigé. Ses quatre remarques facultatives sont traitées aussi (choix du tir, hors-jeu réels, passes lues dans le jeu seulement, tirage sans occasion écarté de l'intervalle). Chaque test tombe quand on retire le code qu'il couvre ; rapport de la seconde série identique à l'octet.

**24/12/2026, clôture, passage 3** : expert `APPROVED` (aucune réserve ; une remarque facultative sur le libellé de D-84, faite), contrôle qualité `VALIDÉ`. Validé.
