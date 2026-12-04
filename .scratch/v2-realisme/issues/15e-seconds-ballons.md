# 15e: Seconds ballons après un duel aérien

**Chantier :** `v2-realisme` (audit de réalisme du 05/11/2026, `spec.md`). **Priorité :** P2 (beaucoup d'actions naissent du ballon qui retombe). **Catégorie :** placement.

**Constat vérifié :** voir 15a ; aucun placement pour le second ballon.

**What to build:** Les joueurs non sélectionnés (15a) se placent autour de la zone probable de retombée ; un ballon dévié par le duel part selon la déviation physique (05d).

**Ajout du 24/11/2026 (demande du propriétaire du 24/11/2026, éléments sur les duels et le jeu de corps, point 3 « duel accroché, ballon dévié »).** Les seconds ballons ne viennent pas que du jeu aérien : un duel au sol contré (`11u`) ou un ballon disputé (`11t`) en produit aussi ; les joueurs proches s'en approchent de la même façon (sans aimant : chacun garde sa place si le ballon est loin de sa zone).

**Attributs :** aucun

**Note du 27/11/2026** : le placement des joueurs non retenus par le 15a pour le second ballon est fait ici, pas au 15a (décision du propriétaire, découpage du 15a).

**Blocked by:** 15a (Qui attaque la trajectoire aérienne, par le `15a2`); 05d (Déviation du ballon au contact d'un corps) ; volet au sol : `11u`, `11t` (ajoutés le 24/11/2026, renumérotés à la fusion). → lots : `L22`, `L23`

**Bloque :** 15f. → lots : `L58`

**Status:** fusionné dans `L57` (04/12/2026, `.scratch/v2-realisme/issues/L57-degagement-de-la-tete-et-seconds-ballons.md`, décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)) ; statut précédent : à faire (constantes à proposer avant le code)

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
- [ ] Durée réelle relevée, comparée à l'estimation et expliquée si l'écart dépasse 30 % (rapport de clôture et `docs/agents/suivi-estimations.md`)
- [ ] Déterminisme à graine fixée : mêmes empreintes sur deux exécutions
- [ ] Suite V2 verte ; V1 inchangée ; compte de la suite complète comparé à l'attendu de `CLAUDE.md`
