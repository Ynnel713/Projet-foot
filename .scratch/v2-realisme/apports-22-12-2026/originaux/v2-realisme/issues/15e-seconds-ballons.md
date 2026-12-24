# 15e: Seconds ballons après un duel aérien

**Chantier :** `v2-realisme` (audit de réalisme du 05/11/2026, `spec.md`). **Priorité :** P1 (P2 jusqu'au 22/12/2026 ; beaucoup d'actions naissent du ballon qui retombe). **Catégorie :** placement.

**Constat vérifié :** voir 15a ; aucun placement pour le second ballon.

**What to build:** Les joueurs non sélectionnés (15a) se placent autour de la zone probable de retombée ; un ballon dévié par le duel part selon la déviation physique (05d).

**Attributs :** aucun

**Blocked by:** 15a (Qui attaque la trajectoire aérienne); 05d (Déviation du ballon au contact d'un corps).

**Bloque :** 15f, `v2-collectif/15`.

**Status:** à faire (constantes à proposer avant le code)

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 15 min |
| Développement | 40 min |
| Tests unitaires et comportementaux | 25 min |
| Intégration et vérifications | 20 min |
| **Total (travail effectif)** | **1 h 40** |

Confiance : moyenne. Hypothèses : zone de retombée estimée par la direction du duel.
Temps machine, non compté : suite complète (environ 40 min).

## Tests

- **Unitaires (scène contrôlée) :** duel au milieu : un joueur de chaque équipe dans la zone de retombée

## Acceptance criteria

- [ ] Constantes produit et chiffres réels (sourcés ou « non trouvé ») validés par le propriétaire avant le code
- [ ] Seconds ballons gagnés rapportés
- [ ] Part des ballons longs perdus au duel puis récupérés par l'équipe du passeur, mesurée sur 50 matchs (ajout du 22/12/2026, pour `v2-collectif/15`)
- [ ] Durée réelle relevée, comparée à l'estimation et expliquée si l'écart dépasse 30 % (rapport de clôture et `docs/agents/suivi-estimations.md`)
- [ ] Déterminisme à graine fixée : mêmes empreintes sur deux exécutions
- [ ] Suite V2 verte ; V1 inchangée ; compte de la suite complète comparé à l'attendu de `CLAUDE.md`

## Comments

- 22/12/2026 : levier le plus sensible du jeu long (`.scratch/v2-collectif/diagnostic-jeu-long-22-12-2026.md`) : passe longue meilleure option dans 7,7 % des décisions du tiers défensif si 20 % des échecs sont récupérés, 24,7 % si 40 %. Ces taux sont des hypothèses, chiffre réel non trouvé. Passage de P2 à P1 validé par le propriétaire (« Oui, je valide tout », 22/12/2026).
