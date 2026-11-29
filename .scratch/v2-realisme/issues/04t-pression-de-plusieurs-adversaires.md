# 04t: Pression de plusieurs adversaires : personne ne protège un ballon éternellement

**Chantier :** `v2-realisme` (demande du propriétaire du 24/11/2026, éléments sur les duels et le jeu de corps, point 2 « limite de la protection » et point 5 « l'invincibilité physique »). **Priorité :** P1. **Catégorie :** exécution.

**Constat vérifié (24/11/2026) :** la gêne du porteur ne lit que l'adversaire le plus proche (`possession.pressure`, 1 au contact, 0 à `PRESSURE_RADIUS_M`) ; le risque de perte en conduite (`decision.keep_ball_probability`, `dribble_lost`) en dépend, avec Dribbling seul. Un deuxième ou un troisième adversaire au contact ne change rien au risque, et la durée passée sous pression non plus : un porteur protégé peut garder le ballon aussi longtemps qu'il le veut face à trois adversaires, au même risque par seconde que face à un seul.

**What to build:** dans la seule fonction de risque de conduite (`keep_ball_probability`, `04a`), une gêne qui compte les adversaires au contact au-delà du premier (part par adversaire supplémentaire proposée) ; avec la protection (`04i`), le risque croît aussi avec la durée passée au contact sans solution (fatigue de la protection, plafond proposé). La gêne des autres gestes (contrôle, passe, tir : `possession.pressure`) n'est pas changée dans ce ticket, pour ne pas déplacer leurs calibrations ; à mesurer, puis à décider par le propriétaire.

**Attributs (ADR 0002) :** aucun nouveau : Dribbling (risque, existant), Strength (tenue du contact au `04i`). La pression accrue ne change pas leur rayon.

**Blocked by:** `04a` (livré), `04i` (volet durée de la protection).

**Bloque :** `42`, `v2-collectif/22a`.

**Status:** fusionné dans `04p` (29/11/2026, décision du propriétaire du 29/11/2026, `fusion-sur-main/01b`) : ne pas implémenter ; même sujet que le `04p` (audit du 26/11/2026) ; le volet « durée sous pression » est reversé dans sa section « Ajout (fusion) ».

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 15 min |
| Développement | 30 min |
| Tests unitaires et comportementaux | 25 min |
| Intégration et vérifications | 20 min |
| **Total (travail effectif)** | **1 h 30** |

Confiance : moyenne. Hypothèses : un seul calcul touché (`keep_ball_probability`) ; l'évaluation et la résolution restent alignées (même fonction, `04a`). Temps machine, non compté : série de 50 matchs (environ 40 min), suite complète (environ 20 min).

## Tests

- **Scènes :** même porteur, un puis deux puis trois adversaires au contact : chance de garder le ballon sur 3 s décroissante, jamais nulle ; protection de 1 s contre 5 s sans soutien : risque plus haut à 5 s ; Strength et Dribbling 99 face à trois adversaires : pertes nettement plus fréquentes que face à un seul.
- **Statistiques (50 matchs, avant / après) :** pertes en conduite par match, porteurs entourés de deux adversaires ou plus, buts (dans le bruit).

## Acceptance criteria

- [ ] Constantes produit (part par adversaire, effet de la durée, plafond) et chiffres réels (sourcés ou « non trouvé ») validés par le propriétaire avant le code
- [ ] Une seule fonction de risque, lue par l'évaluation et la résolution (pas de second calcul)
- [ ] Scènes ci-dessus ; pertes par match dans la marge validée
- [ ] Rayon des attributs conforme à `docs/CARTE_ATTRIBUTS_V2.md`, sans double comptage ; test de rayon à jour
- [ ] Durée réelle relevée, comparée à l'estimation et expliquée si l'écart dépasse 30 % (rapport de clôture et `docs/agents/suivi-estimations.md`)
- [ ] Déterminisme à graine fixée : mêmes empreintes sur deux exécutions
- [ ] Suite V2 verte ; V1 inchangée ; compte de la suite complète comparé à l'attendu de `CLAUDE.md`

## Comments
