# L100e: Face-à-face : le duel avec le gardien

**Lot créé le 27/12/2026**, à la clôture du `L100c` (réserve A2 de l'expert), sur décision du propriétaire : « Oui, fais le duel avec le gardien avant la porte 3 » (DEC-311). Phase 3, avant le `L106`.

**Status:** à faire

**Blocked by:** `L100c`. **Bloque :** `L106`.

**À l'écran :** seul face au gardien, l'attaquant peut l'éliminer d'un dribble ou d'une feinte ; il tient compte du plongeon dans ses pieds avant d'avancer.

**Constat (code du 27/12/2026) :**
- `duel.take_on_defender` ne retient que les adversaires de champ : aucun geste contre le gardien ;
- le porteur évalue sa course et son entrée dans le but (`decision.goal_entry`) sans le plongeon que `match._dive_contact` lui oppose ensuite (dette D-110).

**Piste de Fred (27/12/2026, niveau 3) :** un seul duel, dont le plongeon est l'issue ; aucun second tirage ; le prix du plongeon entre dans l'évaluation du porteur par la même loi que son exécution.

## Avant tout code

1. Base mesurée, jeu inchangé : décisions du porteur près du gardien, part où le prix du plongeon changerait son choix, situations où un geste serait possible. Seuils écrits avant la série, contrôle de sonde.
2. Suites écrites d'avance : **positif**, contrat du correctif ; **négatif** (cas trop rares), dette avec porteur et retour au propriétaire ; **ambigu**, série étendue une fois.
3. Attributs : Dribbling et One on Ones décident déjà du plongeon ; Agility et Flair pour la feinte à vérifier dans `docs/CARTE_ATTRIBUTS_V2.md` (double comptage).
4. Critères repris du `L100c` (09/12/2026), à chiffrer au contrat. Scène : angle fermé et coéquipier démarqué, passe ou feinte préférées au tir ; angle ouvert, tir ; coéquipier devant, latéral ou derrière, les trois passes possibles. En match : les 8 métriques du `L106`, passes en retrait, latérales et en avant toutes non nulles.
5. Avis de Fred sur la loi, puis accord du propriétaire ; toute constante lui est soumise.

**Classification :** systémique (choix du porteur et issue du face-à-face). **Critère d'arrêt :** chiffré au contrat, avant la série ; un critère de comportement manqué : retrait.

**Hors de ce lot :** fixer le gardien et frapper tôt (phase 4, après diagnostic, à soumettre) ; lob (`L100d`) ; faute du gardien (`L100a2`).

## Estimation

| Poste | Durée |
|---|---|
| Analyse et base | 1 h |
| Développement | 1 h |
| Tests | 40 min |
| Intégration et vérifications | 50 min |
| **Total (travail effectif)** | **3 h 30** |

Confiance : faible, à reprendre après la base. Temps machine à part : base 35 min, série avant/après 1 h 10, suite 25 min.

## Comments
