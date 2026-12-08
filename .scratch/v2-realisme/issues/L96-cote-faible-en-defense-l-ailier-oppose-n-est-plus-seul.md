# L96: Côté faible en défense : l'ailier opposé n'est plus seul

**Lot créé le 08/12/2026** (remarques du propriétaire au visionnage d'un match, classées parmi les plus urgentes). Constat à l'écran : quand le ballon est d'un côté, le côté opposé se vide. L'équipe qui défend s'agglutine côté ballon ; le latéral opposé laisse l'ailier adverse totalement seul, prêt pour un renversement.

**Cause probable, lue dans le code (08/12/2026), à confirmer par le diagnostic :**

- Coulissement du `v2-realisme/10e` (lot `L02`, livré le 04/12/2026) : côté opposé, chaque joueur rentre vers le centre du bloc jusqu'à `SLIDE_FAR_TUCK = 0.5` de son écart, ballon sur la touche (`bloc.py`). La rentrée ne regarde pas l'adversaire qui reste large : rien ne garde l'ailier opposé à portée.
- Le marquage (`defense.py`) attribue un marqueur aux menaces proches du ballon ; l'ailier du côté faible, loin du ballon, n'est la menace de personne tant que la passe n'est pas partie.
- Côté possession, la largeur du côté opposé (`L04`, livré) peut aussi être tirée vers le ballon : à vérifier au diagnostic, l'équipe qui attaque doit garder un joueur large pour le renversement du `L43`.

**What to build :**

1. **Diagnostic d'abord (mesure, jeu inchangé)** : ballon dans un couloir extérieur, distance entre l'attaquant le plus large du côté opposé et le défenseur le plus proche ; part du temps où il est à plus de 15 m de tout défenseur ; temps qu'il faudrait au latéral opposé pour le rejoindre pendant un renversement (durée de vol d'une passe longue) ; même mesure côté possession (joueur large présent côté opposé ou non). Repère réel à rechercher (distance du latéral opposé à son ailier selon la position du ballon).
2. **Rentrée bornée par l'adversaire du côté faible** : le défenseur du côté opposé rentre vers l'axe, mais pas au-delà du point d'où il rejoint l'ailier adverse avant le ballon d'un renversement (temps de vol d'une passe longue, sa propre vitesse, son Anticipation). Il se place entre l'ailier et son but, plus resserré qu'au marquage, à portée. Règle et constantes à proposer au propriétaire avant le code, si possible sans constante nouvelle (vitesse du ballon et temps de course déjà modélisés).
3. **Lecture du renversement** : quand le porteur se tourne vers le côté faible (orientation ou appel de balle perçus), le défenseur du côté opposé ressort sur son ailier (Anticipation, Positioning), sans attendre le départ de la passe.
4. **Bloc toujours compact** : le coulissement du `10e` reste (côté ballon serré, axe protégé) ; seul le dernier joueur du côté faible garde l'ailier à portée.

**Attributs :** Positioning (place juste), Anticipation (lire le renversement), Teamwork (tenir son rôle dans le bloc), Concentration (ne pas décrocher loin du ballon). Rayons existants ; règle anti double comptage : `docs/CARTE_ATTRIBUTS_V2.md`.

**Blocked by :** aucun lot ouvert.

**Lien :** `L43` (renversement : c'est ce lot qui rend le renversement dangereux, la défense doit pouvoir y répondre ; les deux séries se lisent ensemble), `L53` (posture du défenseur), `L54` (validation de la défense).

**Bloque :** `L54`, `L80`, `L81`.

**Status:** à faire

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 30 min |
| Diagnostic (mesure) | 30 min |
| Développement | 1 h |
| Tests | 30 min |
| Intégration et vérifications | 40 min |
| **Total** | **3 h 10** |

Confiance : moyenne. Hypothèse : la rentrée du côté opposé (`SLIDE_FAR_TUCK`) est la cause principale. Temps machine à part : série diagnostic de 100 matchs, série avant/après de 100 matchs (environ 10 min chacune, PC), suite complète.

## Acceptance criteria

- [ ] Diagnostic rapporté (100 matchs, PC), côté défense et côté possession ; repère réel sourcé ou « non trouvé »
- [ ] Règle et constantes validées par le propriétaire avant le code
- [ ] Scène : ballon sur la touche droite, ailier adverse large à gauche : le latéral gauche est plus près de l'axe qu'à sa place, mais l'atteint avant un renversement de 40 m
- [ ] Scène : porteur orienté vers le côté faible : le latéral opposé ressort sur son ailier avant la passe
- [ ] En match (100 matchs, PC) : part du temps où l'ailier opposé est à plus de 15 m de tout défenseur en forte baisse (seuil posé après le diagnostic) ; largeur du bloc côté ballon conservée (repère du `10e`) ; buts dans le bruit ou écart expliqué
- [ ] Déterminisme à graine fixée (deux exécutions, PC) ; suite complète passée

## Comments
