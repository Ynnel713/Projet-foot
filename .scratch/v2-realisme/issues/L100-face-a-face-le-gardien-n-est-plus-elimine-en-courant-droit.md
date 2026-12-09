# L100: Face-à-face : le gardien n'est plus éliminé en courant tout droit

**Lot créé le 09/12/2026** (visionnage d'un match par le propriétaire : incohérences jugées rédhibitoires ; propositions de tickets analysées et tranchées par Claude, confrontées au code réel). Constat à l'écran : en face-à-face, l'attaquant élimine le gardien simplement en courant droit sur lui.

**Ce qui existe déjà, lu dans le code (09/12/2026), à confirmer par le diagnostic :**

- Le gardien avance au-devant du porteur seul (`gardien.FACE_A_FACE`, ticket `03e`) et se place sur la bissectrice (`03b`, `L35`) : la fermeture d'angle existe.
- Mais le gardien n'est pas un adversaire du duel balle au pied : le contournement et le crochet excluent le gardien (`duel.take_on_defender`, `poste != "GK"`), et son intervention dans les pieds passe par le tacle des joueurs de champ (Tackling, Aggression), pas par One on Ones. Le porteur conduit donc tout droit, comme sans adversaire.
- Ce volet était prévu au `v2-attributs-restants/10b` (lot `L84`, après la calibration, points 1 à 3 du complément du 10/11/2026) : il est avancé ici, jugé rédhibitoire. Le lob et le piqué restent au `L84`.

**What to build :**

1. **Diagnostic d'abord** : face-à-face par match, issue (tir, gardien dribblé, ballon pris par le gardien, faute), distance au moment du tir ou du dépassement, part des dépassements du gardien sans geste. Repère réel à rechercher (réussite des face-à-face : de l'ordre de 30 à 40 % de buts, à vérifier).
2. **Le gardien devient l'adversaire du duel** : à portée, il plonge dans les pieds du porteur (intervention par One on Ones, Bravery quand le `L74` existera, plus par Tackling ni Aggression) ; garder le cap vers lui expose au ballon pris ou repoussé.
3. **Éliminer le gardien demande un geste** : contournement ou crochet (lots `L18a`, `L19`, livrés) résolus par Dribbling et Agility contre One on Ones ; sinon tirer avant qu'il ait fermé (choix du tir existant). La course droite sans geste ne passe plus.
4. **Faute du gardien** : penalty dans la surface, coup franc direct hors de la surface (règles existantes ; carton au `L86`).

**Attributs :** One on Ones et Reflexes (gardien), Dribbling, Agility, Composure, Decisions (attaquant). Rayons existants. Rayons et règle anti double comptage : `docs/CARTE_ATTRIBUTS_V2.md`.

**Blocked by :** aucun lot ouvert.

**Lien :** `L84` (lob et piqué, restent après la calibration), `L36` (contre-pied, livré), `L37b` (temps au sol du gardien après le plongeon), `L18a`, `L19` (gestes du duel, livrés), `L86` (cartons).

**Bloque :** `L80`, `L84`.

**Status:** à faire

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 30 min |
| Diagnostic (mesure) | 30 min |
| Développement | 1 h 15 |
| Tests | 40 min |
| Intégration et vérifications | 40 min |
| **Total** | **3 h 35** |

Confiance : moyenne (point délicat : le gardien dans le duel sans casser les sorties du `L35`). Temps machine à part : série diagnostic de 100 matchs, série avant/après de 100 matchs (environ 10 min chacune, PC), suite complète.

## Acceptance criteria

- [ ] Diagnostic rapporté (100 matchs, PC) : face-à-face par match et issues ; repère réel sourcé ou « non trouvé »
- [ ] Règle et constantes validées par le propriétaire avant le code
- [ ] Scène : porteur seul qui conduit droit sur le gardien à portée : ballon pris ou repoussé dans la grande majorité des tirages ; avec un contournement, réussite selon Dribbling contre One on Ones
- [ ] Le gardien n'utilise plus Tackling ni Aggression pour intervenir sur le porteur (test)
- [ ] En match (100 matchs, PC) : plus aucun gardien dépassé sans geste ; réussite des face-à-face dans le repère réel ; buts dans le bruit ou écart expliqué
- [ ] Déterminisme à graine fixée (deux exécutions, PC) ; suite complète passée

## Comments

