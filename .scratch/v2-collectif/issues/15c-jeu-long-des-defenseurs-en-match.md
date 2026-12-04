# 15c: Jeu long des défenseurs en match : après une récupération, et face à un pressing mesuré par les solutions couvertes

**Créé le 17/11/2026** à la clôture de `15a` (décision du propriétaire : « option A »). **Chantier :** `v2-collectif`. **Priorité :** P2. **Catégorie :** décision et mesure.

**Constat vérifié (17/11/2026, ticket 15a, séries hors dépôt `serie_15a_strat.py` et `diag_match.py`) :** quand une relance longue est envisagée, la part longue des passes d'un défenseur en match baisse avec le nombre d'adversaires dans ses 35 m (9,8 / 5,8 / 3,3 %, 50 matchs), alors qu'à situation égale (scène du 15a) elle monte de 0,9 à 45,5 %. Par mode (30 matchs) :
- construction normale (aucun mode de transition) : 9,6 / 7,1 / 8,3 %, stable ;
- contre-attaque après récupération : 12,5 / 5,4 / 3,1 % ;
- conservation après récupération : 0 / 1,7 / 0 % (le poids des pertes du ticket 11 écarte le jeu long).
Sous « pressing haut » (4 adversaires et plus), 81 % des décisions d'un défenseur sont des transitions après récupération, pas de la construction face à un pressing organisé.

**What to build:** à préciser avec le propriétaire avant le code :
1. une mesure du pressing par les solutions courtes réellement couvertes (et non par le nombre d'adversaires dans les 35 m), pour juger le critère du 15a en match ;
2. le jeu long en contre-attaque après une récupération dans son tiers (la valeur de la relance longue en mode contre-attaque, ticket 11) ;
3. si nécessaire, la place de la relance longue en mode conservation.

**Ajout du 24/11/2026 (demande du propriétaire du 24/11/2026, éléments sur la défense, point 6 « relance et sortie de balle »).** La relance d'un défenseur est un choix entre la passe au sol qui casse une ligne, le décalage simple, le jeu long et le dégagement (`decision.py`, `CLEARANCE_DISTANCE_M`) ; ce ticket fixe aussi quand le dégagement l'emporte : sous forte pression dans sa zone, le coût d'une perte devant sa surface (`danger.loss_cost`, existant) doit rendre la relance risquée dans l'axe moins attractive que le dégagement. Les profils (central relanceur contre défenseur sobre) viennent des notes existantes (Passing, Vision, Composure, Decisions), sans étiquette ; mesure aux `v2-realisme/40` et `41`. Contrôle orienté à la récupération : `v2-realisme/36`.

**Attributs (ADR 0002, 17/11/2026) :** réintroduire la Vision dans la relance longue, écartée au 15a (« schéma d'équipe connu ») : contexte « repérer la cible longue sous pression » (Vision, Decisions, poids à proposer) ; Passing reste l'exécution.

**Hors de ce ticket :** duel aérien à la retombée (`v2-realisme/15b`) ; attirer le pressing, troisième homme (`15b`).

**Blocked by:** 15a, `v2-attributs-contextes/01` et `02`.

**Status:** fusionné dans `L43` (04/12/2026, `.scratch/v2-collectif/issues/L43-renversement-et-jeu-long-des-defenseurs.md`, décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)) ; statut précédent : à faire (périmètre et constantes à valider par le propriétaire avant le code)

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 40 min |
| Développement | 55 min |
| Tests unitaires et comportementaux | 45 min |
| Intégration et vérifications | 30 min |
| **Total (travail effectif)** | **2 h 50** (2 h 30 avant le volet dégagement du 24/11/2026) |

Confiance : faible. Hypothèses : la mesure du pressing par les solutions couvertes réutilise `possession.pass_success_probability` ; aucun changement des transitions du ticket 11 hors de la valeur de la relance longue. Au-dessus du seuil de 2 h : découpage à examiner avant le code (mesure, puis décision ; le volet dégagement du 24/11/2026 peut former un troisième morceau).
Temps machine, non compté : séries de 50 matchs avant et après ; suite complète.

## Acceptance criteria

- [ ] Périmètre et constantes validés par le propriétaire avant le code
- [ ] Part longue des défenseurs plus forte sous pressing mesuré par les solutions couvertes, en match (50 matchs), au-delà de deux erreurs types
- [ ] Volet du 24/11/2026 : part des dégagements et des passes dans l'axe perdues sous forte pression dans son tiers, avant / après (50 matchs) ; scène : défenseur pressé de près devant sa surface, axe couvert : dégagement plus fréquent que la passe dans l'axe, jamais 100 %
- [ ] Effet des attributs probabiliste ; rayon conforme à `docs/CARTE_ATTRIBUTS_V2.md`
- [ ] Déterminisme à graine fixée ; suite V2 verte ; V1 inchangée
