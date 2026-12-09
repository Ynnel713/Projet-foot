# L102: Gardien hors de sa surface avec le ballon : dégager à temps

**Lot créé le 09/12/2026** (visionnage d'un match par le propriétaire : incohérences jugées rédhibitoires ; propositions de tickets analysées et tranchées par Claude, confrontées au code réel). Constat à l'écran : le gardien sorti de sa surface avec le ballon attend, comme un kamikaze, jusqu'à ce qu'un adversaire soit sur lui.

**Ce qui existe déjà, lu dans le code (09/12/2026), à confirmer par le diagnostic :**

- Le `L94` (livré) a rendu le gardien prudent hors de sa surface : ni contournement ni crochet, n'avance plus, une perte devant son but compte comme un but vide.
- Le dégagement au pied du `L43b` (livré, `decision.foot_clearance_options`) n'est offert qu'aux joueurs de champ (`holder.poste == "GK"` exclu) : hors de sa surface, sans passe sûre, le gardien n'a plus d'option qui éloigne le danger et garde le ballon.
- Le moment de la décision : le porteur ne rejuge ses options qu'à son prochain instant de décision ; aucun déclencheur ne le fait jouer quand un adversaire se rapproche vite.

**What to build :**

1. **Diagnostic d'abord** : ballons du gardien hors de sa surface, temps de possession, distance du premier adversaire au moment de jouer, issues (passe, dégagement, perte, faute). Repère réel à rechercher (temps de possession d'un gardien hors de sa surface).
2. **Le dégagement au pied ouvert au gardien hors de sa surface**, avec la valeur et l'exécution du `L43b` (Kicking à la place de Passing pour la précision, comme ses relances longues).
3. **Jouer avant le contact** : quand un adversaire se rapproche et l'atteindrait avant son prochain instant de décision, le gardien rejuge ses options tout de suite ; Anticipation et Decisions règlent la lecture, Composure ne joue que sous la pression déjà là. Constantes à proposer avant le code, si possible sans constante nouvelle (temps de course déjà modélisés).

**Attributs :** Kicking (exécution), Decisions, Anticipation, Composure. Rayons existants. Rayons et règle anti double comptage : `docs/CARTE_ATTRIBUTS_V2.md`.

**Blocked by :** aucun lot ouvert.

**Lien :** `L94` et `L43b` (livrés), `L97` (centraux : même mécanique de prudence), `L85` (choix court ou long des sorties de but, après la calibration), `L101` (sorties du gardien).

**Bloque :** `L80`.

**Status:** à faire

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 20 min |
| Diagnostic (mesure) | 30 min |
| Développement | 45 min |
| Tests | 30 min |
| Intégration et vérifications | 35 min |
| **Total** | **2 h 40** |

Confiance : moyenne. Temps machine à part : série diagnostic de 100 matchs, série avant/après de 100 matchs (environ 10 min chacune, PC), suite complète.

## Acceptance criteria

- [ ] Diagnostic rapporté (100 matchs, PC) : possessions du gardien hors de sa surface, distance du premier adversaire, issues ; repère réel sourcé ou « non trouvé »
- [ ] Règle et constantes validées par le propriétaire avant le code
- [ ] Scène : gardien avec le ballon à 25 m de son but, attaquant qui fonce à 12 m, aucune passe sûre : le gardien dégage avant le contact
- [ ] En match (100 matchs, PC) : pertes du gardien hors de sa surface en forte baisse ; temps de possession hors de sa surface dans le repère réel ; buts dans le bruit ou écart expliqué
- [ ] Déterminisme à graine fixée (deux exécutions, PC) ; suite complète passée

## Comments

