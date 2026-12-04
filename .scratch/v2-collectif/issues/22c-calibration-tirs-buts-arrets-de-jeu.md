# 22c: Calibration, lot 3 : tirs, buts et arrêts de jeu

**Découpé du ticket 22 le 04/11/2026** (audit de granularité). Bases de référence et réserves : `22-calibration-generale.md`.

**What to build:** régler les constantes de tir, d'issue et d'arrêts de jeu sur le moteur calé par 22a et 22b. Chaque levier est proposé avant d'être appliqué. Clôt aussi le ticket 18 (critères de mesure en match reportés) et les critères reportés des tickets `v2-cerveau-joueurs/01` et `03`.

**Attributs :** tous.

**Blocked by:** 22b ; `v2-realisme/27d` (ajouté le 14/11/2026) ; `v2-realisme/18m` (ajouté le 21/11/2026) ; `35d` (ajouté le 26/11/2026 : 35,4 % des tirs visés sous le sol depuis le `v2-hauteur-ballon/02a2`, base de calibration faussée sinon). → lots : `L81`, `L33`

**Bloque :** passent après la calibration, avec un simple contrôle de non-régression : `v2-attributs-restants/10a` et `10b`, `05b` (05 découpé le 22/11/2026, `05a` passe avant la calibration), `04a`, `04b`, `09a`, `09b`, `09c`. Bloque aussi `v2-mise-en-scene/07b` (second passage de la validation des modes de visionnage, ajouté le 26/11/2026). → lots : `L84`, `E09`

**Status:** fusionné dans `L82` (04/12/2026, `.scratch/v2-collectif/issues/L82-calibration-lot-3-tirs-buts-arrets-de-jeu.md`, décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)) ; statut précédent : à faire (constantes à proposer avant le code)

## Acceptance criteria

- [ ] Reprise du ticket socle 05 : tirs 8-15 par équipe, buts 2-3,5 par match
- [ ] Indicateurs des tickets 28 à 32 : touches, sorties de but, corners, fautes, tirs par zone, passes à une touche, grosses occasions
- [ ] Temps de jeu effectif (réserve A2 du ticket 29) : 65 à 80 % tant que fautes et remplacements manquent, sinon 53 à 56 % (CIES)
- [ ] Critères reportés des tickets 18, `v2-cerveau-joueurs/01` (écart mesuré sur matchs simulés) et `03` (critère en match) mesurés et clos
- [ ] Les volumes du 22a et la tactique du 22b restent dans leurs fourchettes (contrôle de non-régression)
- [ ] Les chiffres réels sont des indicateurs, pas des objectifs ; leviers et critères validés par le propriétaire avant le code
- [ ] Repris du ticket 22 : courbes partagées de `attributes` ; chiffres réels sourcés, ou « non trouvé »
- [ ] Série d'au moins 40 matchs avec dispersion rapportée ; suite V2 verte ; V1 inchangée

## Reprise du v2-realisme/05g (10/11/2026)

- Poids de la note de tir sur le cadrage presque nul en match : `duel_probability` cubique et exposant 0,5 de l'exécution donnent un coefficient de 0,979 (note 45) à 1,049 (note 80), ± 3,5 % sur l'écart du ballon, soit 2 à 3 points de cadrage entre tranches (50 matchs, `docs/INDICATEURS_V2.md` §22 ; net en scène aux notes extrêmes : 40 % à 69 % à 14 m de 25 à 95). Sensibilité des attributs de tir (forme de la courbe ou exposant) : constante produit, à proposer au propriétaire avec la calibration.

## Repris du ticket v2-realisme/18e (12/11/2026, calibration provisoire 2 sans réglage)

- Faire d'abord `v2-realisme/18k` (le tir manqué coûte le ballon dans la décision) : par zone la conversion est réaliste, le mélange ne l'est pas (21 % des tirs dans la surface contre 68 %).
- Faire d'abord `v2-realisme/05j` (estimateur du contre pour un défenseur en course) avant de relever `shooting.BLOCK_CHANCE` (0,75 mesuré : contrés 22,4 %, repère 22,5 %).
- Rapport : section 34 de `docs/INDICATEURS_V2.md`.

## Repris du ticket v2-realisme/18k (13/11/2026)

- Le tir paie désormais la perte du ballon dans la décision (`decision.shot_value`) ; tirs 16,0 par équipe, part dans la surface 27 % (réel 68 %), conversion 8,1 % (section 35 de `docs/INDICATEURS_V2.md`).
- A3 (facultatif) : corners, ballons repoussés et contrés comptés comme perte entière dans la valeur du tir (effet environ 0,002) ; à affiner si la calibration fine l'exige. Pertes en conduite + 5 % à surveiller.

## Comments

**Entrée du 18m (21/11/2026, réserve A1 acceptée par le propriétaire).** Après la sélection des frappes de loin (`docs/INDICATEURS_V2.md` section 57, 50 matchs) : conversion dans la surface 16,1 % (réel 14,7 %), hors surface 13,3 % (réel 4,2 %), part des buts hors surface 25,1 % (réel 11,7 %), 4,86 buts par match. Les frappes de loin gardées partent ligne de tir libre, tireur peu gêné à 20 m : la défense de la surface et de ses abords doit fermer ces lignes. Point de départ de la calibration des tirs et des buts ; à surveiller aussi (expert du 18m) : la conversion hors surface ne croît pas avec Long Shots (70-100 : 11,0 %, 55-69 : 13,7 %, effectifs faibles) ; après `30b`, remesurer la part des tirs hors surface pour ne pas descendre nettement sous 31,7 %.

**Entrée du `v2-realisme/27d` (22/11/2026).** Distribution des résultats par écart de note du onze (`docs/INDICATEURS_V2.md` section 63, 3 × 100 matchs, repères : cotes de clôture de la Ligue 1 2026/27, avantage du terrain neutralisé). Égal et moyen : conformes au marché dans les intervalles. Gros écart : favori 81 % [72 ; 88] contre 62 %, nuls 7 % contre 20 %. Partout, les nuls suivent le Poisson du nombre de buts mesuré : baisser les buts devrait relever les nuls d'eux-mêmes. Critère à ajouter : favori du gros écart ramené vers le marché sans perdre le gradient égal / moyen / gros ; relancer `scripts/v2_resultats.py` (environ 3 h machine) avant et après la calibration.
