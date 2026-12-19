# L162: Diagnostic du côté faible en longueur : ailier haut, milieu du côté faible

**Status:** fusionné dans `L162b` (17/12/2026, `.scratch/v2-realisme/issues/L162b-cote-faible-en-longueur-et-lecture-du-renversement.md`, DEC-084) ; statut précédent : à faire (17/12/2026) ; phase 1, ajouté à la fin de la phase, avant la porte 1 (`L142`) (règle 2) ; diagnostic, aucun code moteur ; créé à la clôture sans correction du `L96` (décision du propriétaire du 17/12/2026 : « (a) Retirer et clore (Recommandé) »).

**Origine :** au `L96`, la borne de rentrée du gardien du côté faible (DEC-070 à DEC-072, retirées) a écarté le latéral opposé de 5,0 à 12,8 m de l'axe (défense placée, ballon dans un couloir extérieur ; compacité côté ballon tenue, buts stables), mais l'ailier opposé est resté à plus de 15 m de tout défenseur 53,1 % du temps (71,1 % avant ; cible 30 %), à 20,0 m du latéral : l'écart restant est surtout **en longueur** (environ 17 m), l'ailier se tenant plus haut que la dernière ligne. En transition défensive, la part est montée (14,2 % -> 18,3 %), en partie par un défaut d'écriture de la borne (ailier hors de portée : le latéral repartait vers sa place de formation, même au-delà de l'ailier). Mesures : `.scratch/v2-realisme/mesures/L96-*.log`.

**Ce que verra le spectateur :** rien (diagnostic) ; il dira qui, à l'écran, devrait se charger de l'ailier opposé resté haut.

**Questions d'entrée (mesure, sans code moteur), sonde `scripts/sonde_cote_faible.py` à compléter :**
1. Décomposition de la distance entre l'ailier opposé et le défenseur le plus proche en largeur et en longueur, par situation et par hauteur du ballon ; hauteur de l'ailier par rapport à la dernière ligne et à la ligne des milieux adverses.
2. Qui est le plus proche de l'ailier haut : latéral, milieu excentré du côté faible, autre ; place du milieu du côté faible (rôle `ROLE_PLACE_WITHOUT_BALL`, coulissement) quand le ballon est sur l'autre aile.
3. Repère réel : qui prend l'ailier haut du côté faible (latéral qui monte, milieu qui redescend) dans un bloc à quatre ; distance réelle sourcée ou « non trouvé ».
4. Seuil de comportement vérifié en largeur et en longueur avant toute proposition (leçon du `L96`).

**Classification :** à poser au lancement (mesure seule). **Critère d'arrêt :** à poser au lancement, avant la série.

**Blocked by :** aucun. **Bloque :** porte 1 (`L142`) ; `L160` (lecture du renversement) attend ses conclusions.

## Estimation

Analyse 30 min ; sonde complétée 40 min ; série et lecture 40 min ; rapport, proposition et clôture allégée 50 min. **Total ≈ 2 h 40**, confiance moyenne. Temps machine à part : une série de 100 matchs (environ 12 min, PC).

## Acceptance criteria

- [ ] Critères chiffrés posés avant la série
- [ ] Décomposition largeur / longueur rapportée (100 matchs, PC), par situation
- [ ] Joueur le plus proche de l'ailier haut et place du milieu du côté faible rapportés ; repère réel sourcé ou « non trouvé »
- [ ] Proposition de correction à la cause (ticket créé dans sa phase) ou clôture du défaut, avec l'avis de Fred et la décision du propriétaire

## Comments

- 17/12/2026, Claude : créé à la clôture sans correction du `L96`.
- 17/12/2026, expert du `L96` (facultatifs) : A1, la docstring de `scripts/sonde_cote_faible.py` cite `Bloc._update_weak_guards`, retirée (écrire « règle de la correction retirée du `L96` ») ; A2, réessayer la sonde sur un match court avant la série (elle lit `defense.assignments`, `ball.last_pass_team`). À surveiller : décomposer l'écart en longueur avant tout seuil ; garder la transition défensive en critère d'arrêt.
