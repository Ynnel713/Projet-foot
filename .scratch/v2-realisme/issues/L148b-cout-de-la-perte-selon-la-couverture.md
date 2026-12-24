# L148b: Le coût de la perte selon qui couvre derrière le ballon (correctif)

**Status:** livré (22/12/2026), validé expert + QC ; clos sans correction par ses critères d'arrêt (DEC-239, puis DEC-240), aucun fichier de `v2engine/` : mesure seule, clôture allégée ; défauts en dettes D-70 (centraux), D-71 (gardien) et D-72 (retraits) ; phase 2 (défense), par la dérogation du `L148` (DEC-233, règle 3 du `L136`).

**Parent :** `L148` ; diagnostic `L148a` (verdict ambigu tranché par le propriétaire le 22/12/2026, DEC-239 : « Ouvre le L148b comme le recommande Fred »).

**Ce que verra le spectateur :** un central pressé près de sa surface, ou un gardien hors de sa surface que personne ne couvre derrière, choisit plus souvent la passe sûre ou le dégagement que la conduite ou le dribble. Plus haut sur le terrain, rien ne doit changer.

**Cause mesurée (`L148a`, PC, 200 matchs ; lecture corrigée après la réserve A1 de l'expert, acceptée par le propriétaire le 22/12/2026 : « J'accepte ») :** le prix d'une perte (`danger.loss_cost`, grille xT figée) ignore qui reste derrière le ballon. Établi : tiers défensif, gardien dans sa surface, grille calée sur le coût réalisé (but encaissé dans les 15 s) ; gardien sorti, aucun défenseur derrière, coût réel 0,129 contre 0,050 prévu (n 93, environ un cas par match). **Non établi** : le coût plus faible loin de son but (facteurs 0,34 au milieu, 0,09 en attaque), en partie artefact d'horizon (15 s contre la suite de l'action entière pour la grille). La baisse de 47 % (DC) et 73 à 76 % (GK) sous c2 multiplicatif vient surtout des passes rendues bon marché loin de son but, pas du levier de ce ticket : c2 témoin (sans les défenseurs derrière) baisse davantage (72,8 % chez les DC). L'ampleur attendue du levier n'est donc pas connue.

**Première étape, avant tout code (réserve A1) :** sur la base du ticket, avec `scripts/diagnostic_prudence_porteur.py`, mesurer deux variantes : « c2 déf seul » (facteur appliqué dans le tiers défensif seulement, 1 ailleurs) et « c2 gardien sorti seul » ; la baisse d'I1 déf des DC et du gardien, avec son intervalle, est rapportée au contrat. **Si la baisse des DC sous « c2 déf seul » est sous 20 %, le ticket revient au propriétaire avant tout développement.** Option comparée : I4 sur un horizon d'action complète (jusqu'à la perte suivante ou au ballon mort).

**Contrat de cette mesure (figé le 22/12/2026, avant les séries) :** PC, graines 0 à 99, `scripts/diagnostic_prudence_porteur.py --variantes L148b`, moteur inchangé.
- « c2 déf » (**variante du seuil**) : grille du moteur × (réalisé / prévu) de la case quand le point de perte est dans le tiers défensif, grille inchangée ailleurs. « c2 sorti » : même facteur, seulement dans le tiers défensif avec le gardien hors de sa surface (seul cas établi) ; « c2 sorti partout » : gardien hors de sa surface, tout le terrain (rapporté).
- « c2 action » et « c2 déf action » : coût réalisé lu jusqu'à la perte suivante ou au ballon mort au lieu de 15 s (option comparée). « c2 », « c12 », « c12 déf » rapportés ; « c2 » doit retrouver le `L148a` (47,2 % chez les DC), sinon arrêt.
- Lecture : baisse relative d'I1 déf des DC et du gardien, intervalle à 95 % ; même lecture sur les seules décisions prises gardien hors de sa surface (descriptif, sans vote).
- Puissance attendue à 100 matchs : ± 4 points sur la baisse des DC et du gardien (intervalles du `L148a`), suffisante autour de 20 %.
- Règle : baisse des DC sous « c2 déf » < 20 % (estimation) : retour au propriétaire avant tout code ; intervalle à cheval sur 20 % : graines 100 à 199, puis le propriétaire ; ≥ 20 % : base, modèle et constantes soumis à Fred puis au propriétaire.
- Arrêt de l'instrument : réplique sous 100 % ou empreintes différentes de celles du `L148a`.

**Résultats de cette mesure (PC, 22/12/2026, graines 0 à 99 ; `mesures/L148b-base-passe1-100` et `-passe2-100`) :** instrument tenu (réplique 100 % sur 175 530 décisions, empreintes et tables du `L148a` retrouvées, « c2 » 47,2 % chez les DC).

| Baisse relative d'I1 déf | DC | GK |
|---|---|---|
| **c2 déf (seuil)** | **- 0,3 % [- 1,9 ; 1,1]** | **45,0 % [40,7 ; 49,0]** |
| c2 sorti | 0,1 % [0,0 ; 0,2] | 45,7 % [41,6 ; 49,6] |
| c2 sorti partout | 0,1 % [0,0 ; 0,4] | 59,9 % [55,8 ; 63,9] |
| c2 action (partout) | 1,1 % [- 2,0 ; 4,2] | 37,4 % [33,2 ; 41,8] |
| c2 déf action | 19,4 % [15,7 ; 22,7] | 50,3 % [46,0 ; 54,2] |
| c12 | 6,2 % [1,8 ; 10,2] | 37,4 % [32,6 ; 42,2] |
| c12 déf | - 35,6 % [- 40,3 ; - 31,2] | - 10,4 % [- 15,7 ; - 4,9] |

- **Seuil non atteint chez les DC** (intervalle entier sous 20 %) : arrêt avant le code, retour au propriétaire. « c2 déf action » n'est pas un modèle : le prix n'y monte que dans un tiers (règle de zone) ; appliqué partout, le même coût donne 1,1 %.
- **Artefact d'horizon confirmé** (réserve A1 du `L148a`) : coût réalisé / grille, à 15 s puis sur l'action complète : tiers défensif, gardien dans sa surface 1,02 puis 1,37 ; médian 0,34 puis 1,37 ; offensif 0,09 puis 1,30. Sur l'action complète, le facteur est du même ordre dans les trois tiers quand le gardien est dans sa surface (1,30 à 1,37 en moyenne ; dans le tiers défensif, de 1,13 sans défenseur derrière à 1,70 avec deux ou plus). Il est plus haut gardien hors de sa surface, dans le tiers défensif (2,55 puis 2,77 ; 96 pertes sur 100 matchs) et dans le tiers offensif (0,09 puis 2,22 ; n 1 123).
- **Gardien hors de sa surface** : 27,5 décisions par match (sur 40,8), 30,0 % risquées ; baisse sous « c2 sorti » 62,3 % [57,7 ; 66,6], sous « c12 déf » 11,8 % [6,5 ; 16,9]. Pour les DC, 0,2 décision par match gardien sorti : le levier ne peut pas les toucher.

**Rectificatifs (relevés par Fred, vérifiés dans les journaux le 22/12/2026) :** facteur du gardien sorti, aucun défenseur derrière : 12 buts sur 93 pertes (graines 0 à 99, prévu 0,050), 7 sur 110 (100 à 199, prévu 0,051) ; ensemble 9,4 % [6,1 ; 14,2], facteur environ 1,9 [1,2 ; 2,8] et non 2,6 : surcoût probable, ampleur non établie, baisses de 45,7 % et 62,3 % sans doute surestimées. `L148a`, ligne « Témoins » : buts après une perte du gardien, graines 100 à 199 : 4 (3 + 1) et non 1 ; LAT, MIL et ATT de même par tranche.

**Avis de Fred (niveau 3), accepté par le propriétaire le 22/12/2026 (« 1 », option « Essai sur le gardien, avec les critères ci-dessus, et centraux en dette »), DEC-240 :** partie DC close en dette nommée ; ticket recentré sur le but laissé ouvert, coût de la perte × `shooting.keeper_position_factor` (loi existante, aucune constante nouvelle, ni poste ni zone), un seul rejeu sans code moteur sur les graines 0 à 199, avec l'origine des décisions du gardien hors de sa surface. Arrêt et clôture en dette, sans autre variante, si : baisse d'I1 déf du gardien < 20 % ; coût prévu hors de l'intervalle à 95 % du coût réalisé (gardien hors de sa surface, gardien porteur dans sa surface) ; I1 d'un autre poste hors de ± 10 % ; réplique < 100 % ou empreintes différentes. « c12 géométrique » rapporté (D-69 peut annuler le gain). Seconde tentative après un critère d'arrêt atteint (DEC-239) : décision du propriétaire obligatoire. Repli : tout clore en dette.

**Contrat de l'essai « but ouvert » (figé le 22/12/2026, avant la série) :** PC, graines 0 à 199 en une série, `--variantes L148b-geo`, tables de `L148b-base-passe1-100`, moteur inchangé. « c2 géo » vote ; « c12 géo » est rapporté sans voter.
1. Baisse relative d'I1 déf du gardien ≥ 20 % (estimation ; intervalle rapporté, ± 3 points attendus).
2. Coût moyen prévu par le modèle dans l'intervalle de Wilson à 95 % du coût réalisé (but encaissé dans les 15 s) : (a) pertes dans le tiers défensif, gardien hors de sa surface (n attendu 200, intervalle environ ± 4 points) ; (b) pertes du gardien porteur, dans sa surface (n inconnu avant la série). L'action complète est rapportée sans voter.
3. I1 des DC, LAT, MIL et ATT, par tiers : variation relative dans ± 10 % (estimation ; intervalle attendu ± 5 points pour les DC en tiers offensif, moins ailleurs).
4. Réplique 100 % ; empreintes égales à celles du `L148a`.
- Rapporté sans voter : origine des décisions du gardien hors de sa surface.
- Un critère manqué : clôture en dette, sans autre variante. Tout tenu : code proposé au propriétaire (modèle, scène, série de 100 matchs).

**Résultats de l'essai « but ouvert » (PC, 22/12/2026, graines 0 à 199, `mesures/L148b-geo-200`) :**

| Critère | Mesure | Tenu |
|---|---|---|
| 1. Baisse d'I1 déf du gardien ≥ 20 % | 37,9 % [35,1 ; 40,7] | oui |
| 2a. Coût prévu, tiers défensif, gardien hors de sa surface | modèle 0,033 (grille 0,049) contre 0,091 [0,059 ; 0,138], n 209 | **non** |
| 2b. Coût prévu, gardien porteur dans sa surface | modèle 0,142 (grille 0,112) contre 0,080 [0,057 ; 0,111], n 389 | **non** |
| 3. Autres postes à ± 10 % par tiers | extrême : DC déf - 9,9 % [- 11,6 ; - 8,3] (plus de risques), LAT déf - 9,1 %, MIL déf - 7,9 % ; les autres entre - 4,4 % et - 0,2 % | oui, de justesse |
| 4. Réplique et empreintes | 100 % sur 349 827 décisions ; 200 empreintes égales à celles du `L148a` | oui |

« c12 géo » (sans vote) : gardien - 20,8 % [- 24,6 ; - 17,7], DC - 41,3 % : une fois la dette D-69 corrigée, le modèle rendrait le jeu plus risqué, pas moins.

**Verdict : critère 2 manqué, clôture en dette sans autre variante** (règle écrite avant la série).

**Pourquoi la loi ne convient pas** (calcul direct après la série, gardien seul dans l'axe, ballon devant lui ; il ne vote pas) : `keeper_position_factor` vaut 1,74 à 1,52 quand le point de perte est aux pieds du gardien (6 à 30 m de son but), et 0,34 à 0,30 dès que le ballon est 0,3 m devant lui : le corps collé au ballon cache tout l'angle, comme pour un tir. Conséquences :
- 2a dépend de l'endroit lu : la sonde prend la position du ballon, le moteur les pieds du porteur (`holder.position`). Aux pieds, le modèle donnerait environ 0,075, dans l'intervalle. 2b échoue dans les deux lectures : aux pieds le facteur dépasse 1, donc le modèle dépasse la grille, déjà à 0,112 pour une borne haute de 0,111. Le verdict ne change pas.
- **Puissance de 2b (réserve A3)** : non déclarée avant la série (« n inconnu »), contrairement à DEC-148 ; a posteriori, n 389, demi-intervalle d'environ 2,7 points pour un écart de 6,2 points. L'arrêt contractuel repose sur 2a tel que mesuré (n attendu 200, obtenu 209) ; 2b le confirme.
- La baisse de 37,9 % n'est pas attribuable : le modèle renchérit la conduite (environ 1,5 aux pieds du gardien) et rend en même temps moins chère une passe au sol dans l'axe, comptée perdue à mi-chemin (presque trois fois moins pour une passe courte ou moyenne ; environ deux fois moins pour 40 m, gardien à 20 m ; hors de l'axe, le facteur peut dépasser 1). Les deux effets poussent dans le même sens et leurs parts n'ont pas été mesurées.

**Ce que la mesure établit, toutes pertes confondues (conduite, geste, passe), lues au dernier point de possession (réserve A1) :** gardien porteur dans sa surface, la grille est à la limite haute du coût réalisé ; gardien hors de sa surface, le coût réalisé est environ 1,8 fois la grille (19 buts sur 209 pertes). **Non établi :** le coût propre d'une perte aux pieds (conduite, geste), qui peut dépasser cette moyenne ; une passe perdue est comptée ici au dernier point de possession, alors que le moteur la chiffre à mi-chemin (au sol) ou au point de chute (en l'air). On ne peut donc conclure ni qu'il n'y a rien à renchérir dans la surface du gardien, ni que le prix de la perte est hors de cause chez les centraux ; seul le facteur mesuré est écarté. À la reprise : séparer d'abord conduite ou geste et passe. **Origine de ses 27,7 décisions par match hors de sa surface** : sorti en conduisant 13,8 (30,4 % risquées), passe reçue dehors 13,5 (30,5 %), ballon gagné dehors 0,4 : la moitié vient des passes de ses coéquipiers, pas de sa propre conduite.

**What to build (non réalisé) :** le coût de la perte tiré de l'état du jeu (position du gardien, défenseurs derrière le ballon), dans la même couche que `loss_cost` (une seule couche par comportement, `docs/REGISTRE_COUCHES_V2.md`), appliqué partout sur le terrain : ni recalage global de la grille, ni règle de zone ou de poste (`CLAUDE.md`, « Aucune rustine »). Proposition soumise à Fred puis au propriétaire avant le code ; toute constante au propriétaire, test de légitimité au contrat (`docs/AUTHORED_RULES.md`, section 2). Base mesurée d'abord (`scripts/diagnostic_prudence_porteur.py`).

**Hors du périmètre :** la perte en conduite surestimée près de son but (dette D-69) ; elle compense en partie ce défaut (c12 : baisse des DC 5 à 6 %) : rapporter c12 à chaque mesure.

**Témoins :** passes reculant de 10 m ou plus (27,5 % des passes ; ordre de grandeur réel non sourcé 15 à 25 %) ; retraits sous gêne vers sa propre surface (définition à fixer avec une ou deux scènes du propriétaire, la définition du `L95` n'en trouve que 0,2 %) ; buts encaissés dans les 15 s après une perte du gardien ou d'un central ; buts, tirs et face-à-face (règle 4 du `L136`) ; batterie de non-dégradation (`docs/agents/portes.md`).

## Acceptance criteria (à chiffrer au contrat, avant le code)

- Classification : systémique ; critère d'arrêt (DEC-239) : baisse d'I1 déf des DC sous 20 %, ou I1 off hors de ± 10 % : arrêt, retour au propriétaire, sans seconde version.
- Puissance (réserve A2 du `L148a`, acceptée le 22/12/2026 : « J'accepte ») : chaque critère déclare au contrat sa puissance (intervalle attendu à 100 matchs) ; le gradient des DC se lit sur déf / méd (environ 254 décisions de DC par match en tiers médian), pas sur déf / off (4,8).
- [x] Variantes « c2 déf seul » et « c2 gardien sorti seul » mesurées sur la base (100 matchs, PC) avant le code ; sous 20 % de baisse chez les DC : retour au propriétaire (réserve A1 du `L148a`)
- [x] Base mesurée (100 matchs, PC) avant le code
- Les critères suivants sont sans objet : aucun code (critères d'arrêt atteints) ; ceux repris du `L97` passent à la dette D-70.
- [ ] Modèle et constantes validés par le propriétaire avant le code (avis de Fred joint)
- [ ] En match (100 matchs, PC) : I1 déf des DC et du gardien en baisse (seuils posés au contrat) ; I1 off à ± 10 % ; c12 rapporté
- [ ] Scène : central pressé près de sa surface, gardien sorti, aucun défenseur derrière, passe sûre disponible : il ne conduit plus vers l'adversaire (fréquence chiffrée)
- [ ] Scène : central à Dribbling, Composure et Flair élevés, espace libre devant lui, couverture derrière : il peut encore conduire
- [ ] Critères repris du `L97` : part de conduite des centraux sous celle des milieux ; buts encaissés dans les 15 s après une perte d'un central en conduite ou sur un geste vers 3 à 7 sur 100 matchs (relevé du `L94`)
- [ ] Batterie de non-dégradation sans alerte non expliquée ; déterminisme à graine fixée (deux exécutions, PC) ; suite complète passée

## Estimation

Mesure des variantes de la réserve A1 30 min (plus environ 1 h de temps machine) ; analyse et proposition (Fred, propriétaire) 1 h ; développement 1 h 30 ; tests 45 min ; intégration et vérifications 45 min ; total 4 h 30, confiance faible (forme du coût à établir). Temps machine à part : base et après sur 100 matchs (environ 18 min chacune sans rejeu, 60 min avec), suite complète.

**Révisée en cours de route** (arrêt avant le code) : mesure des variantes 30 min, essai « but ouvert » 40 min, clôture allégée 40 min, total 1 h 50. **Réel :** environ 1 h 10 de travail effectif, clôture comprise (estimation à partir des heures de fichiers), contre 4 h 30 au ticket (le développement n'a pas eu lieu) et 1 h 50 révisées. Temps machine à part : 1 h 23 de séries (18 + 23 + 42 min) et la suite complète.

**Tests :** 7 cas ajoutés à `tests/test_diagnostic_prudence_porteur.py` (11 au total : portée des variantes, horizon de l'action complète, facteur du but ouvert, origine du ballon du gardien, intervalle de Wilson, réplique des deux jeux de variantes) ; suite complète 4 614 passés, 5 ignorés (PC, 22/12/2026, 18 processus, `mesures/L148b-suite.txt`).

## Réserves de l'expert
- A1 (FOND) : coût réalisé mêlant conduite et passes, conclusions trop fermes ; acceptée par le propriétaire le 22/12/2026 (« Accepter A1 ») : ticket, D-70 et D-71 nuancés, séparation à la reprise.
- A2 (FOND) : ordre des porteurs de D-69 et D-70 contradictoire ; acceptée par le propriétaire le 22/12/2026 (« Accepter A2 ») : à trancher à l'ouverture de la phase 4, inscrit dans D-69 et D-70.
- A3 (FOND) : puissance du critère 2b non déclarée ; acceptée par le propriétaire le 22/12/2026 (« Accepter A3 ») : manquement et puissance a posteriori notés.
- A4 et A5 (RÉDACTION) : cause de la baisse de 37,9 % et constance du facteur affirmées trop fort ; corrigées (ticket et leçon).

## Décisions de Fred
- DEC-240 (niveau 3) : essai unique « but ouvert », tranché par le propriétaire le 22/12/2026 (« 1 ») ; critère d'arrêt atteint, clôture en dette. Son estimation à la main du facteur (« environ 1,5 entre 16 et 35 m ») valait pour un ballon aux pieds du gardien seulement.

## Comments
- 22/12/2026, Claude : créé à la clôture du `L148a` (DEC-239).
- 22/12/2026, Claude : mesure des variantes, seuil manqué chez les DC ; essai « but ouvert » décidé par le propriétaire (« 1 », DEC-240), critère 2 manqué ; clos en dettes.
- 22/12/2026, expert : `APPROVED_WITH_RESERVATIONS` (A1 à A3 FOND, acceptées par le propriétaire ; A4 et A5 RÉDACTION, corrigées), puis `APPROVED_WITH_RESERVATIONS` (A6 RÉDACTION, `docs/PLAN_V2.md`, corrigée), puis `APPROVED` au troisième passage.
- 22/12/2026, contrôle qualité : `VALIDÉ` ; clôture `VALIDÉ` journalisée.
