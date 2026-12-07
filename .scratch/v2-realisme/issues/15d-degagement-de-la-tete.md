# 15d: Dégagement défensif de la tête

**Chantier :** `v2-realisme` (audit de réalisme du 05/11/2026, `spec.md`). **Priorité :** P2 (le défenseur doit éloigner le ballon, pas le remettre dans l'axe). **Catégorie :** décision.

**Constat vérifié :** voir 15b.

**What to build:** Un défenseur qui gagne un duel aérien dans sa surface dégage vers l'extérieur et loin, selon Heading (précision) et sa décision (Decisions : dégager ou remettre à un partenaire).

**Attributs :** contexte proposé « dégagement de la tête » (exécution) : Heading 0,7 ; Strength 0,3 (distance) ; choix : Decisions (contexte existant) ; moment du saut : contexte proposé « s'engager dans le duel aérien » (décision) : Anticipation 0,6 ; Bravery 0,4, commun à tout le jeu aérien (duel, tête offensive, dégagement, contre) (proposé au lot `v2-attributs-contextes/L14`, 07/12/2026 ; poids à valider à l'ouverture du ticket, règle anti double comptage de `docs/CARTE_ATTRIBUTS_V2.md`). Ligne précédente : « Heading (exécution), Decisions (choix) ».

**Blocked by:** 15c (Qualité de la tête : Heading) ; depuis la découpe du 24/11/2026 : `15c1` (le dégagement devient une option du choix, provisoire) et `15c2` (physique de la tête). → lots : `L55`

**Bloque :** 15f. → lots : `L58`

**Status:** fusionné dans `L57` (04/12/2026, `.scratch/v2-realisme/issues/L57-degagement-de-la-tete-et-seconds-ballons.md`, décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)) ; statut précédent : à faire (constantes à proposer avant le code)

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

## Comments

**Précision du propriétaire (01/12/2026, pendant le `43i`) :** « éviter les dégagements dans l'axe pour les défenseurs également (même si ça peut arriver mais c'est risqué) ». À appliquer ici : le dégagement va de préférence vers l'extérieur ; l'axe reste possible mais sa valeur porte le risque (ballon qui retombe devant son but, dans la zone la plus dangereuse). État du moteur (vérifié le 01/12/2026) : `decision.clearance_point` envoie le ballon à `CLEARANCE_DISTANCE_M` (30 m) droit devant, donc dans l'axe pour un défenseur central ; seul le dégagement de la tête existe (aucun dégagement au pied). Depuis le `43i`, le dégagement n'est offert que dans sa moitié. Le choix de la direction ne dépend pas de la physique de la tête : ce ticket peut être traité avant le `15c2`, la précision selon Heading restant au `15c2`.

