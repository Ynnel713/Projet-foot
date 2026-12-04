# 16g: Validation des coups de pied arrêtés

**Chantier :** `v2-realisme` (audit de réalisme du 05/11/2026, `spec.md`). **Priorité :** P2 (contrôle global). **Catégorie :** validation.

**Constat vérifié :** seul existe le critère reporté du ticket 30 (coups francs frappés au but).

**What to build:** Indicateurs : buts sur coup de pied arrêté, tirs après corner, issues des coups francs directs, part par organisation défensive. Rapport sur 50 matchs.

**Attributs :** aucun

**Blocked by:** 16b (Corner : défense en zone, individuelle ou mixte); 16c (Corner : appels et écrans); 16d (Corner : exécution (Corners)); 16e (Coup franc direct et mur); 16f (Touche longue (Long Throws)) ; 16i (Coup franc centré) ; 16k (Touche ordinaire) (ajouté le 10/11/2026, audit de la roadmap). → lots : `L60`, `L61`, `L62`, `L59`

**Bloque :** rien.

**Status:** fusionné dans `L64` (04/12/2026, `.scratch/v2-realisme/issues/L64-coup-franc-centre-penalty-et-validation-des-coups-de-pied-ar.md`, décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)) ; statut précédent : à faire

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 10 min |
| Développement | 30 min |
| Tests unitaires et comportementaux | 20 min |
| Intégration et vérifications | 15 min |
| **Total (travail effectif)** | **1 h 15** |

Confiance : élevée. Hypothèses : lecture de la trace.
Temps machine, non compté : suite complète (environ 40 min) ; mesure 50 matchs.

## Tests

- **Statistiques (séries de matchs) :** 50 matchs : rapport publié

## Acceptance criteria

- [ ] Rapport publié
- [ ] Durée réelle relevée, comparée à l'estimation et expliquée si l'écart dépasse 30 % (rapport de clôture et `docs/agents/suivi-estimations.md`)
- [ ] Déterminisme à graine fixée : mêmes empreintes sur deux exécutions
- [ ] Suite V2 verte ; V1 inchangée ; compte de la suite complète comparé à l'attendu de `CLAUDE.md`

## Complément du point d'étape 18a (11/11/2026)

Critère à ajouter : part des buts sur coup de pied arrêté (`scripts/v2_chain.py`, famille « coup de pied arrêté »), repère environ 23,5 % hors penalties (Opta, Premier League) ; mesure du 19f : 0,9 % (1 but sur 108).
