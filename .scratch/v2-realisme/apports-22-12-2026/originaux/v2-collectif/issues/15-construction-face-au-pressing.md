# 15: Construction adaptée au pressing adverse

**What to build:** Le gardien, les défenseurs et les milieux choisissent entre jouer court, attirer le pressing, trouver un troisième homme ou jouer long, selon les solutions disponibles et le risque de perte. Une bonne équipe adapte sa sortie de balle à ce que l'adversaire lui permet.

**Ajout du 22/12/2026 (diagnostic jeu long) :**
- **Dégagement** : option nouvelle, sans destinataire, vers une zone avancée ou la touche. Surtout utile au joueur pressé et peu technique, qui conduit presque toujours aujourd'hui.
- **Même monnaie** que les autres options (`decision.option_value`) : la chance de conserver un ballon long compte le duel aérien (`v2-realisme/15b`, donc le profil de l'attaquant visé) et le second ballon (`v2-realisme/15e`). Même risque à l'évaluation et à la résolution (principe du 04a).
- **Ni bonus au jeu long, ni coût de perte gonflé** : le coût de perte existe déjà, et le tripler seul ne fait apparaître aucune passe longue.

**Attributs :** Decisions, Vision, Passing, Composure ; gardien : Kicking et Throwing (phase 9).

**Blocked by:** 08, 13 (livrés) ; ajoutés le 22/12/2026 : 32b, `v2-realisme/15b`, `v2-realisme/15e`. Le 15 vient donc après les tickets 32a et 32b.

**Status:** à faire (constantes à proposer avant le code)

**Constantes (22/12/2026) :**
- **Validé par le propriétaire (22/12/2026)** : aucun seuil de pression : le pressing agit par la valeur des options.
- **Validé par le propriétaire (22/12/2026)** : dégagement, point de chute visé à 45 m vers l'avant.
- À proposer avant le code : dispersion du dégagement, plus forte que celle d'une passe et moins dépendante de Passing (chiffres réels non trouvés).
- Chance de conserver le ballon : aucune constante ici, reprise des 15b et 15e.

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 40 min |
| Développement | 85 min |
| Tests unitaires et comportementaux | 45 min |
| Intégration et vérifications | 35 min |
| **Total (travail effectif)** | **3 h 25** |

Confiance : faible. Hypothèses : 32b, 15b et 15e livrés. Au-delà de 2 h : à découper avant le code (choix court ou long ; dégagement).
Temps machine, non compté : séries de 50 matchs, suite complète (environ 40 min).

## Acceptance criteria

- [ ] Part de jeu long mesurablement plus forte face à un pressing haut, à situation égale
- [ ] Scène A/B : attaquant visé grand et fort de la tête contre petit et faible, autres notes égales : le premier est cherché plus souvent au long
- [ ] Scène A/B : DC pressé à Passing bas contre Passing haut : le premier dégage plus souvent, le second ressort plus souvent court
- [ ] Scène fixe : DC très pressé, sans passe courte sûre : allonger (même sur un attaquant marqué) ou dégager est la meilleure option, devant conduire ou jouer court dans l'axe (validé par le propriétaire le 22/12/2026)
- [ ] Sans pressing, pas de hausse mesurable du dégagement
- [ ] Pertes de balle dans son propre tiers dans une fourchette réelle (à sourcer)
- [ ] Effet des attributs probabiliste, jamais binaire ; courbes partagées de `attributes` ; rayon de chaque attribut conforme à `docs/CARTE_ATTRIBUTS_V2.md`, sans double comptage (ticket 18)
- [ ] Constantes produit et critères chiffrés (données réelles sourcées, ou « non trouvé ») validés par le propriétaire avant le code
- [ ] Les chiffres réels sont des indicateurs de calibration, pas des objectifs : pas de réglage générique pour les atteindre avant la calibration générale (ticket 22)
- [ ] Suite V2 verte ; V1 inchangée

## Comments

- 22/12/2026 : périmètre, dépendances, critères et constantes proposées complétés après `.scratch/v2-collectif/diagnostic-jeu-long-22-12-2026.md`. Dégagement à 45 m sans seuil de pression validé par le propriétaire (« Oui, je valide tout », 22/12/2026) ; dispersion encore à proposer.
- 22/12/2026, propriétaire : « Je valide », pour la scène du DC très pressé. Liée à la règle du receveur du `v2-realisme/04k` : le risque est compté là où se trouve le receveur.
