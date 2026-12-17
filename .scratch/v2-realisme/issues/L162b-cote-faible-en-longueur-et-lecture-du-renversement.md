# L162b: Diagnostic du côté faible en longueur et lecture du renversement (conditionnelle au diagnostic)

**Status:** à faire (17/12/2026) ; phase 1, avant la porte 1 (`L142`) ; fusion des `L162` (diagnostic du côté faible en longueur) et `L160` (lecture du renversement par le côté faible), décision du propriétaire du 17/12/2026 (DEC-084 : « Fusion L162 + L160 en L162b (4 h, critère d'arrêt : 2 h de sonde max) le 17/12/2026. »).

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L162b` ») : `.scratch/v2-realisme/issues/L162-diagnostic-cote-faible-en-longueur.md` (origine, questions d'entrée, sonde `scripts/sonde_cote_faible.py`, avis facultatifs de l'expert du `L96`) et `.scratch/v2-realisme/issues/L160-lecture-du-renversement-par-le-cote-faible.md` (scène attendue, attributs).

**Déroulé :** 1. diagnostic du `L162` (mesure, sans code moteur) ; 2. seulement si le diagnostic donne une cause actionnable, correction à la cause (lecture du renversement du `L160` ou autre cause trouvée), règle et constantes proposées au propriétaire avant le code.

**Critère d'arrêt (DEC-084) :** si le diagnostic ne produit pas de cause actionnable en 2 h de sonde, le lot se clôt en dette nommée (tableau des dettes) et la partie correctif est retirée.

**Hypothèse actionnable (règle du juste-à-temps, DEC-108, ajoutée le 17/12/2026) :** l'écart en longueur (environ 17 m) vient de ce que le côté faible ne lit pas le renversement pendant le vol (lecture du `L160`). Diagnostic négatif (pas de cause actionnable en 2 h de sonde) : clore en dette nommée (`docs/DETTES.md`) et retirer la partie correctif. Positif (cause nommée, mesurable) : corriger à la cause. Ambigu : rejouer la sonde sur les graines 100 à 199 avant de trancher.

**Classification :** mesure seule pour la partie diagnostic ; à poser avant le code pour la partie correctif (vraisemblablement systémique).

**Blocked by :** aucun. **Bloque :** porte 1 (`L142`).

## Estimation

**Total 4 h** (décision du propriétaire, au lieu de 2 h 40 + 3 h 10) : diagnostic et sonde 2 h au plus ; correctif conditionnel, tests et clôture 2 h. Confiance : faible. Temps machine à part : une série de 100 matchs (environ 12 min, PC), une série avant/après et la suite complète si un correctif est codé.

## Acceptance criteria

Diagnostic (depuis le `L162`) :
- [ ] Critères chiffrés posés avant la série
- [ ] Décomposition largeur / longueur rapportée (100 matchs, PC), par situation
- [ ] Joueur le plus proche de l'ailier haut et place du milieu du côté faible rapportés ; repère réel sourcé ou « non trouvé »
- [ ] Proposition de correction à la cause (ticket créé dans sa phase) ou clôture du défaut, avec l'avis de Fred et la décision du propriétaire

Correctif, seulement si le diagnostic donne une cause actionnable (depuis le `L160`, la condition d'ouverture étant remplacée par le critère d'arrêt ci-dessus) :
- [ ] (remplacé) La condition d'ouverture du `L160` (série « après » du `L96`) ne s'applique plus : le correctif ne s'ouvre que si le diagnostic donne une cause actionnable en 2 h de sonde au plus (critère d'arrêt de DEC-084)
- [ ] Diagnostic rapporté (100 matchs, PC)
- [ ] Règle et constantes validées par le propriétaire avant le code
- [ ] Scène : porteur orienté vers le côté faible : le latéral opposé ressort sur son ailier avant la passe
- [ ] Série avant/après (100 matchs appariés, PC) ; témoins de la règle 4 ; déterminisme ; suite complète passée

## Comments

- 17/12/2026, Claude : créé par la fusion du `L162` et du `L160` (revue de la feuille de route, partie 1, DEC-084).
