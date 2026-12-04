# 21h: VAR : rouge direct et erreur d'identité

**Chantier :** `v2-realisme` (audit de la roadmap du 10/11/2026, `docs/AUDIT_ROADMAP_V2.md`). **Priorité :** P2. **Catégorie :** arbitrage.

**Constat vérifié :** voir 21g ; les cartons arrivent avec `v2-attributs-restants/09a`.

**What to build:** La VAR examine un rouge direct non sifflé ou sifflé à tort (gravité 21b), jamais un second jaune ; elle corrige une erreur d'identité. Même séquence tracée que 21g.

**Attributs :** aucun

**Blocked by:** 21g, 21b, `v2-attributs-restants/09a`, `v2-coach-et-gestion-de-match/09` (règle commune du fond du temps additionnel, ajouté le 26/11/2026, audit de la gestion de match). → lots : `L65`, `L86`, `L79`

**Bloque :** rien. Alimente `v2-mise-en-scene/01b` et `02` (rouge après révision VAR en Tier 1, ajouté à sa livraison ; 26/11/2026) sans les bloquer. → lots : `E01`

**Complément de l'audit de la gestion de match (26/11/2026) :** le temps perdu par la revue VAR d'un rouge (séquence tracée) est compté dans le temps additionnel et retire la part « VAR » du fond selon la règle commune (`v2-coach-et-gestion-de-match/09`), comme au 21g.

- [ ] Temps perdu par la revue compté dans le temps additionnel, part « VAR » du fond retirée sans double comptage (test)

**Status:** fusionné dans `L89` (04/12/2026, `.scratch/v2-realisme/issues/L89-var-et-echauffourees.md`, décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)) ; statut précédent : à faire (constantes à proposer avant le code)

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 15 min |
| Développement | 40 min |
| Tests unitaires et comportementaux | 20 min |
| Intégration et vérifications | 15 min |
| **Total (travail effectif)** | **1 h 30** |

Confiance : moyenne. Hypothèses : réutilise la séquence du 21g.
Temps machine, non compté : suite complète (environ 40 min) ; 200 matchs.

## Tests

- **Unitaires (scène contrôlée) :** tacle d'excès d'engagement jugé jaune : rouge après révision ; second jaune : jamais révisé

## Acceptance criteria

- [ ] Constantes produit et chiffres réels (sourcés ou « non trouvé ») validés par le propriétaire avant le code
- [ ] Distinction rouge direct / second jaune vérifiée
- [ ] Erreur d'identité corrigée en scène
- [ ] Durée réelle relevée, comparée à l'estimation et expliquée si l'écart dépasse 30 % (rapport de clôture et `docs/agents/suivi-estimations.md`)
- [ ] Déterminisme à graine fixée : mêmes empreintes sur deux exécutions
- [ ] Suite V2 verte ; V1 inchangée ; compte de la suite complète comparé à l'attendu de `CLAUDE.md`
