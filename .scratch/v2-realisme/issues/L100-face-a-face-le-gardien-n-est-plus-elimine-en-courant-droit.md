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

**Status:** découpé (09/12/2026) en `L100a1`, `L100a2`, `L100b`, `L100c`, `L100d`, validés par le `L106` ; diagnostic livré (ci-dessous)

## Cahier des charges du propriétaire (09/12/2026) et découpage

Principe : le gardien entre dans le scoring des gestes de duel comme un défenseur, avec un geste propre (plongeon dans les pieds) et ses attributs de gardien ; l'attaquant score ses options normalement ; rien n'est « à coup sûr ». Le cahier des charges et les deux revues du découpage par le propriétaire (09/12/2026) sont repris dans les lots :

| Lot | Contenu | Attend |
|---|---|---|
| `L100a1` | engagement du gardien, plongeon dans les pieds, fin des tacles du gardien, gestes contre le gardien | `L37b`, `L101` |
| `L100a2` | faute du gardien, penalty | `L100a1`, `L65` |
| `L100b` | fermeture d'angle, volume de blocage 3D | `L100a1`, `L33` (livré) |
| `L100c` | options de l'attaquant : tir, feinte, passe au sens large, continuer | `L100b`, `L43a` (livré), `L99` |
| `L100d` | lob de l'attaquant (après la calibration ; le lob quitte le `L84`) | `L40c`, `L100c`, `L33` |
| `L106` | validation des face-à-face : 8 métriques, critère de refus | `L100a1`, `L100a2`, `L100b`, `L100c`, `L101`, `L37b`, `L65` |

Ordre décidé par le propriétaire : `L37b` → `L101` → `L100a1` → `L100a2` → `L100b` → `L100c` → `L106` → `L100d`. Repères de conversion tranchés : 45 à 50 % gardien avancé au contact ; 30 à 40 % gardien sur sa ligne, angle fermé (conversion des « grosses occasions » d'Opta, pas une mesure de face-à-face). Repère direct de face-à-face : non trouvé (recherche du 09/12/2026). Sources : [premierleague.com, big chances](https://www.premierleague.com/en/news/2910303), [toffeeweb, big chances](https://www.toffeeweb.com/?p=35431), [Spielverlagerung, chance conversion](https://spielverlagerung.com/2025/09/09/chance-conversion-mh/).

## Diagnostic (09/12/2026, 100 matchs, PC, `main` à `96bb32f`)

Script : `scripts/diagnostic_face_a_face.py` (lecture seule, aucun tirage consommé). Mesures : `.scratch/v2-realisme/mesures/L100-diagnostic-100.json` et `.log` (16,5 min à 19 processus). Face-à-face au sens du moteur (`gardien.face_to_face`, `03e`) : porteur de champ seul face au gardien, épisode jusqu'à ce qu'il n'ait plus le ballon.

- **Le gardien ne joue pas le duel** : 54,8 tirages de tentative de tacle du gardien par match, un par pas de 0,1 s (environ 5,5 s d'exposition par match, porteur à 1,5 m au plus, ou 2,5 m pour le tacle glissé : ce ne sont pas 54,8 occasions distinctes, réserve A2 de l'expert), 0,04 tacle tenté par match (Aggression, gardien sans note Tackling) ; 0 geste du porteur contre le gardien (le gardien est exclu du contournement et du crochet).
- **Le gardien est traversé** : dépassé 3,6 fois par match (7 % des épisodes), toujours sans geste contre lui ; dépassé à moins de 3 m 2,6 fois par match (écart médian 1,6 m). Après un dépassement : 20 % de buts, 34 % de tirs sans but, 37 % de passes ; ballon pris par le gardien 0,6 %. C'est le défaut vu à l'écran.
- **Porteur passé à portée de tacle du gardien** (7,5 % des épisodes) : ballon pris par le gardien 2,3 %, faute du gardien 0,8 %, but 21 %.
- **Définition du moteur trop large pour la mesure** : 51,5 épisodes par match, départ à 23,5 m du but en médiane (84 % au-delà de 16,5 m), 49 % finissent par une passe ; 3,7 buts par match. Le repère réel (1 à 3 face-à-face par match, `L106`) suppose une définition plus stricte (porteur dans ou au bord de la surface, gardien seul devant lui) : à fixer au `L106` avant toute comparaison au réel. La définition du moteur pilote aussi le placement du gardien (`03e`) : elle n'est pas changée par une mesure.
- Tirs dans ces épisodes : 21,2 par match, 17 % de buts ; réussite 33 % à moins de 6 m (10 % des tirs), 24 % de 6 à 11 m (13 %), 19 % de 11 à 16,5 m (39 %), 10 % au-delà (38 %).

Conclusion : la cause est confirmée (gardien absent du duel, ni tacle ni geste contre lui) ; elle est traitée par le `L100a1`.

## Estimation réelle (diagnostic et découpage)

Diagnostic 50 min (script et essai), découpage en lots et deux revues du propriétaire 1 h 10 : 2 h 00, contre 1 h 00 prévues pour l'analyse et le diagnostic (écart dû au périmètre élargi par le cahier des charges, annoncé avant le découpage). Développement, tests et intégration : reportés aux lots.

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

- [x] Diagnostic rapporté (100 matchs, PC) : face-à-face par match et issues ; repère réel sourcé ou « non trouvé »
- [ ] Règle et constantes validées par le propriétaire avant le code
- [ ] Scène : porteur seul qui conduit droit sur le gardien à portée : ballon pris ou repoussé dans la grande majorité des tirages ; avec un contournement, réussite selon Dribbling contre One on Ones
- [ ] Le gardien n'utilise plus Tackling ni Aggression pour intervenir sur le porteur (test)
- [ ] En match (100 matchs, PC) : plus aucun gardien dépassé sans geste ; réussite des face-à-face dans le repère réel ; buts dans le bruit ou écart expliqué
- [ ] Déterminisme à graine fixée (deux exécutions, PC) ; suite complète passée

## Comments

### Clôture `projet/decoupage-L100` (09/12/2026)

- Expert : `APPROVED_WITH_RESERVATIONS` (empreinte `1b61c107`). Réserves : A1 lob prévu au `L84` et au `L100d` ; A2 « 54,8 occasions de tacle » qui sont des tirages de 0,1 s (environ 5,5 s d'exposition). Remarques facultatives traitées : A3 attributs du volume à aligner (`L100b`), A4 critère coché et coquille du `L100a1`, A5 délai de bascule dispersé (`L105`). Point à surveiller : penalties attendus vers 10 % au `L100a2`, en haut de la fourchette.
- Réserves acceptées par le propriétaire : « Oui, et retirer le lob du L84 » (A1 et A2) ; lob déplacé au `L100d`, reformulation de A2 faite dans la section Diagnostic.
- Contrôle qualité : `VALIDÉ` (remarque : compte de tests attendu de `CLAUDE.md` antérieur, 4 349 passés sur le PC ce jour).

