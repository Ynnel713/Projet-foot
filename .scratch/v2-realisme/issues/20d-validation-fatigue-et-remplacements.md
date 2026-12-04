# 20d: Validation de la fatigue et des remplacements : profils comparés

**Chantier :** `v2-realisme` (audit de la roadmap du 10/11/2026, `docs/AUDIT_ROADMAP_V2.md`). **Priorité :** P1 (la fatigue doit se voir sans rendre les joueurs inutilisables). **Catégorie :** validation.

**Constat vérifié :** aucun test ne compare aujourd'hui un joueur frais et fatigué, un titulaire fatigué et un remplaçant frais, ni un joueur très sollicité et un joueur qui économise ses efforts.

**What to build:** Rapport et tests A/B, sans réglage : (1) même joueur frais et très fatigué ; (2) deux niveaux, même fraîcheur ; (3) titulaire fatigué à la 75e contre joueur frais moins bien noté placé en scène (fabrique 01f), sans attendre la mécanique du remplacement (`v2-coach-et-gestion-de-match/05a`, qui reprendra la mesure en match) : duel de vitesse, course en profondeur, geste technique ; (4) même Stamina, joueur très sollicité contre joueur économe ; (5) équipe qui presse contre bloc bas, si 13b est livré. Physique, technique et décisions séparées. Chaînes d'événements (19b) d'au moins un but « fatigue défensive → retard → appel → occasion ».

**Attributs :** aucun

**Blocked by:** 19b, 19d, 20a, 20b, 20c, 12f. → lots : `L70`

**Bloque :** `v2-collectif/22a`. → lots : `L80`

**Status:** fusionné dans `L71` (04/12/2026, `.scratch/v2-realisme/issues/L71-recuperation-forme-du-jour-et-validation-de-la-fatigue.md`, décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)) ; statut précédent : à faire

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 20 min |
| Développement | 30 min |
| Tests unitaires et comportementaux | 25 min |
| Intégration et vérifications | 15 min |
| **Total (travail effectif)** | **1 h 30** |

Confiance : élevée. Hypothèses : lecture de la trace et scènes de la fabrique (01f).
Temps machine, non compté : suite complète (environ 40 min) ; 100 matchs (comparaisons appariées, 01e).

## Tests

- **Comportementaux (profils comparés) :** les cinq comparaisons, intervalles de confiance à 95 %
- **Statistiques (séries de matchs) :** 100 matchs : écarts frais / fatigué par famille (physique, technique, décisions)

## Acceptance criteria

- [ ] Chaque comparaison dans le sens attendu, intervalles publiés
- [ ] Le remplaçant frais gagne plus souvent le duel de vitesse face au titulaire fatigué que face au même titulaire frais, sans devenir meilleur sur les gestes où sa note est plus basse
- [ ] Vitesse maximale en fin de match au-dessus d'un plancher validé : aucun joueur inutilisable
- [ ] Durée réelle relevée, comparée à l'estimation et expliquée si l'écart dépasse 30 % (rapport de clôture et `docs/agents/suivi-estimations.md`)
- [ ] Déterminisme à graine fixée : mêmes empreintes sur deux exécutions
- [ ] Suite V2 verte ; V1 inchangée ; compte de la suite complète comparé à l'attendu de `CLAUDE.md`

## Comments

**14/11/2026, repris du 12f (réserve A3 de l'expert).** La réserve rapide du 12f (sprints répétés) existe mais n'agit presque pas en match : sous son genou sur 2,1 % des ticks de sprint, aucun écart significatif sur 30 matchs appariés. L'excès de course intense des attaquants (`docs/INDICATEURS_V2.md`, 18d, environ deux fois le réel) n'est pas résolu par elle : ne pas considérer la répétition des efforts comme réglée en match ; piste : vidange par la puissance métabolique, accélérations comprises.
