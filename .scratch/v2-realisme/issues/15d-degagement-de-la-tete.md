# 15d: Dégagement défensif de la tête

**Chantier :** `v2-realisme` (audit de réalisme du 05/11/2026, `spec.md`). **Priorité :** P2 (le défenseur doit éloigner le ballon, pas le remettre dans l'axe). **Catégorie :** décision.

**Constat vérifié :** voir 15b.

**What to build:** Un défenseur qui gagne un duel aérien dans sa surface dégage vers l'extérieur et loin, selon Heading (précision) et sa décision (Decisions : dégager ou remettre à un partenaire).

**Attributs :** Heading (exécution), Decisions (choix)

**Blocked by:** 15c (Qualité de la tête : Heading).

**Bloque :** 15f.

**Repris du 15c (réserves de l'expert, acceptées par délégation du propriétaire le 29/11/2026)** :
- A1 : le dégagement de la tête du 15c part à plat (vitesse horizontale 19-25 m/s, `_launch_aerial` sur la distance visée : départ 18-20°, sommet 2 à 4 m) et roule bien au-delà de sa cible ; traiter la vitesse de la tête comme vitesse totale, départ à 35-40°, distance par Heading en borne ; test : sommet ≥ 6 m à Heading 55, distance au repos ≤ 1,3 × la distance visée.
- A2 : dans `match._step_loose_ball`, `disputed = disputed or bool(ball.aerial_beaten)` vaut aussi pour un coéquipier du battu et pour un gardien hors de sa surface ; ne garder l'héritage que si aucun battu n'est de l'équipe du joueur, exclure le gardien avant `_play_header`.
- A3 : le geste de tête ignore la trajectoire d'arrivée du ballon ; à revoir avec Decisions.

**Status:** à faire (constantes à proposer avant le code)

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 15 min |
| Développement | 40 min |
| Tests unitaires et comportementaux | 25 min |
| Intégration et vérifications | 15 min |
| **Total (travail effectif)** | **1 h 35** |

Confiance : moyenne. Hypothèses : réutilise la passe aérienne.
Temps machine, non compté : suite complète (environ 40 min).

## Tests

- **Unitaires (scène contrôlée) :** centre dans la surface gagné par un défenseur : ballon dégagé hors de l'axe

## Acceptance criteria

- [ ] Constantes produit et chiffres réels (sourcés ou « non trouvé ») validés par le propriétaire avant le code
- [ ] Direction des dégagements rapportée
- [ ] Rayon des attributs conforme à `docs/CARTE_ATTRIBUTS_V2.md`, sans double comptage ; test de rayon à jour
- [ ] Durée réelle relevée, comparée à l'estimation et expliquée si l'écart dépasse 30 % (rapport de clôture et `docs/agents/suivi-estimations.md`)
- [ ] Déterminisme à graine fixée : mêmes empreintes sur deux exécutions
- [ ] Suite V2 verte ; V1 inchangée ; compte de la suite complète comparé à l'attendu de `CLAUDE.md`
