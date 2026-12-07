# 13g: Consigne de largeur

**Chantier :** `v2-realisme` (audit de réalisme du 05/11/2026, `spec.md`). **Priorité :** P1 (jouer large ou resserré change l'occupation des couloirs). **Catégorie :** placement.

**Constat vérifié :** voir 13a ; la largeur avec ballon est une constante (`SHAPE_WITH_BALL`, `bloc.py:52`).

**What to build:** La consigne de largeur modifie la largeur de la forme avec ballon et la règle d'occupation des couloirs (09b), dans des bornes validées.

**Attributs :** contexte proposé « adhésion au plan » (décision ; un seul contexte pour tous les styles, une fonction qui règle l'écart du joueur à la consigne) : Teamwork 0,6 ; Work Rate 0,4 (proposé au lot `v2-attributs-contextes/L14`, 07/12/2026 ; poids à valider à l'ouverture du ticket, règle anti double comptage de `docs/CARTE_ATTRIBUTS_V2.md`). Ligne précédente : « aucun ».

**Blocked by:** 13a (Consignes d'équipe : lecture des styles et structure neutre); 09b (Occuper la largeur en possession). → lots : `L01`, `L04`

**Bloque :** 13i. → lots : `L13`

**Status:** fusionné dans `L10` (04/12/2026, `.scratch/v2-realisme/issues/L10-style-contre-attaque-et-consigne-de-largeur.md`, décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)) ; statut précédent : à faire (constantes à proposer avant le code)

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 15 min |
| Développement | 30 min |
| Tests unitaires et comportementaux | 25 min |
| Intégration et vérifications | 15 min |
| **Total (travail effectif)** | **1 h 25** |

Confiance : élevée. Hypothèses : aucun style V1 ne porte cette consigne : valeur neutre par défaut, réglable.
Temps machine, non compté : suite complète (environ 40 min) ; mesure 50 matchs.

## Tests

- **Comportementaux (profils comparés) :** large contre resserré : largeur moyenne avec ballon plus grande

## Acceptance criteria

- [ ] Constantes produit et chiffres réels (sourcés ou « non trouvé ») validés par le propriétaire avant le code
- [ ] Écart mesuré dans le sens attendu
- [ ] Durée réelle relevée, comparée à l'estimation et expliquée si l'écart dépasse 30 % (rapport de clôture et `docs/agents/suivi-estimations.md`)
- [ ] Déterminisme à graine fixée : mêmes empreintes sur deux exécutions
- [ ] Suite V2 verte ; V1 inchangée ; compte de la suite complète comparé à l'attendu de `CLAUDE.md`
