# 21c7: Fautes aériennes : charge dans le dos au saut, sortie aérienne du gardien

**Chantier :** `v2-realisme`, découpage du ticket 21c (16/11/2026, validé par le propriétaire). **Priorité :** P1. **Catégorie :** arbitrage.

**Constat vérifié :** pas de duel aérien dans le moteur (découpé en 15a-15f).

**What to build:** Sauter dans le dos de l'adversaire au duel aérien (15b) ; gardien qui percute l'attaquant en sortie aérienne (poing ou sortie). Penalty dans la surface ; prudence de surface du 21c1.

**Attributs :** à trancher avec le jeu aérien (Jumping Reach, Strength, Aggression ; gardien : Rushing Out, Aerial Reach / Command of Area selon la carte des attributs).

**Blocked by:** 21c1, 15b.

**Status:** fusionné dans `L67` (04/12/2026, `.scratch/v2-realisme/issues/L67-fautes-du-gardien-et-fautes-aeriennes.md`, décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)) ; statut précédent : à faire (constantes à proposer avant le code)

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 15 min |
| Développement | 30 min |
| Tests unitaires et comportementaux | 25 min |
| Intégration et vérifications | 15 min |
| **Total (travail effectif)** | **1 h 25** |

Confiance : faible (le jeu aérien n'est pas écrit).
Temps machine, non compté : suite complète (environ 10 min) ; mesure 50 matchs.

## Tests

- **Unitaires (scène contrôlée) :** saut dans le dos : faute ; sortie aérienne du gardien qui percute : penalty
- **Statistiques :** 50 matchs : fautes aériennes par match

## Acceptance criteria

- [ ] Constantes produit et chiffres réels (sourcés ou « non trouvé ») validés par le propriétaire avant le code
- [ ] Sources tracées (« charge aérienne », « faute du gardien en sortie aérienne »)
- [ ] Durée réelle relevée, comparée à l'estimation et expliquée si l'écart dépasse 30 % (rapport de clôture et `docs/agents/suivi-estimations.md`)
- [ ] Déterminisme à graine fixée : mêmes empreintes sur deux exécutions
- [ ] Suite V2 verte ; V1 inchangée ; compte de la suite complète comparé à l'attendu de `CLAUDE.md`

## Suggestions du propriétaire (30/11/2026, pendant le `fusion-sur-main/04b2`)

Décision du propriétaire : « Finir 04b2, tableau aux 21c ». Chaque geste a **une condition de déclenchement** (pas un tirage uniforme), **un attribut qui le règle** (fréquence) et **un attribut qui le tempère** (discernement, Decisions). Même grammaire que la charge dans le dos (`21c3`), elle-même reprise du tacle par derrière (`v2-realisme/11h` : Aggression règle la fréquence, Decisions la tempère, prudence de surface du `21c1`) : la réutiliser, ne pas la réinventer. Constantes à proposer au propriétaire au lancement ; règle anti double comptage (`docs/CARTE_ATTRIBUTS_V2.md`) à vérifier pour chaque attribut ajouté.

| Geste | Qui | Contexte typique | Attributs (suggestion) |
|---|---|---|---|
| Montée au dos (climbing) | défenseur | l'attaquant démarre son appel ; en l'air : saut dans le dos | Aggression, Marking |
| Coup de coude | les deux | duel épaule contre épaule | Aggression, Bravery, Strength |
| Charge en l'air | les deux | deux joueurs arrivent ensemble | Bravery, Aggression, Decisions |
| Sortie du gardien en retard (volet aérien) | gardien | ballon aérien dans la surface | Bravery, Decisions, Anticipation |

Déjà en place sur la base depuis le `fusion-sur-main/04b2` (report du `v2-realisme/15b2`, constantes du 24/11/2026) : trois situations du duel aérien, épaule contre épaule (0,10 × faute d'un tacle ; fautif possible : le gagnant du contact, Strength), par derrière (0,50 ; plus de 120° du cap de la victime), bascule (0,80) ; gravité propre (20 % jaune, 1 % rouge : le coup de coude n'y est qu'une gravité, pas un geste déclenché). Ce ticket les remplacerait ou les affinerait par des gestes à condition de déclenchement. Bravery n'est lu nulle part (à créer, `17b`).
