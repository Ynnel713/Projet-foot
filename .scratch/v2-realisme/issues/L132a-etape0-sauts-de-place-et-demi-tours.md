# L132a: Étape 0 du `L132` : rattacher les sauts de place en possession à leur terme, référence des demi-tours (mesure seule)

**Origine :** contrat du `L132` (option (a), proposé le 12/12/2026, non validé), section 1. Décision du propriétaire du 12/12/2026 : « Exécute uniquement l'étape 0 du L132 : aucun code moteur, aucun lissage. » ; clôture sous ce sous-ticket : « Sous-ticket L132a ».

**What to build :** mesure seule, **aucune modification du moteur ni des sondes de porte**. Sonde `mesures/L132-etape0.py`, dérivée de celle du `L131`, et complément `mesures/L132-etape0-bascules.py`. Rôle « tenir sa place », camp possession, moteur du `L128` (branche `claude/v2-realisme-L128`), PC, graines 0 à 99, celles de la future série « avant » du `L132`.

**Blocked by :** — **Bloque :** la validation du contrat du `L132` ; la décision du propriétaire sur le placement de construction.

**Status:** livré (12/12/2026), validé expert + QC

## Estimation

**1 h 40** = travail 1 h (sonde 25 min, essai et méthode 15, lecture et verdicts 20) + clôture allégée 40 min. Confiance : moyenne. Temps machine à part : environ 30 min (100 matchs, 27 min ; essais et bascules, 6 min).

## Acceptance criteria

- **Classification** : systémique (prépare le correctif d'une loi lue dans trois rôles) ; mesure seule, sans code moteur.
- **Critère d'arrêt (sortie)** : chaque saut de place de 1 m ou plus rattaché à un terme de `Bloc.reference`, chaque terme classé « défaut » ou « variation légitime » ; référence des demi-tours du joueur mesurée sur 100 matchs, graines 0 à 99, et seuils figés dans le contrat du `L132` avant tout code. Puis STOP.
- [x] Méthode déclarée avant la série (essai d'un match documenté)
- [x] Série de 100 matchs, PC : attribution des sauts et demi-tours du joueur et de sa place
- [x] Tableau terme → saut observé → verdict ; seuils écrits aux sections 3 et 7 du `L132`

## Comments

- 12/12/2026, **décision du propriétaire** : « Exécute uniquement l'étape 0 du L132 : aucun code moteur, aucun lissage. Rattache chaque saut de place en possession à un terme de Bloc.reference (ligne perçue, placement de construction, largeur tenue, situation perçue). Livre : terme → saut observé → défaut ou variation légitime. Mesure la baseline demi-tours joueur sur 100 matchs graines 0–99, mêmes graines que la série avant. Commit métriques et seuil avant tout code. STOP ensuite. »
- 12/12/2026, **étape 0, méthode déclarée avant la série** :
  - Sonde : `mesures/L132-etape0.py`, dérivée des sondes du `L131`, du `L129` et de la porte, sans les modifier. Elle enveloppe `Bloc.replacement` en lecture.
  - Saut : la place visée bouge de 1 m ou plus en un pas de 0,1 s, dans le rôle « tenir sa place » en possession.
  - Attribution : la place est recalculée en remettant un seul terme à sa valeur du pas précédent (ballon, ligne perçue, construction, situation perçue), lecture de `Bloc.reference`, état rétabli aussitôt. Terme dominant : la plus grande part, si elle porte au moins la moitié du saut ; sinon « combiné ». Un saut « ballon » pendant la construction est reclassé « construction, seuil de l'axe » s'il disparaît quand on recalcule sans construction (`_build_up_place` : seuil de 1 m de l'axe et changement de côté, `bloc.py:498-510`).
  - Lu dans le code : en possession, les autres entrées de la place (forme avec ballon, écarts entre lignes, couloirs tenus) sont fixées au départ du match (`Bloc.create`, `bloc.py:555-575`). La situation perçue n'agit qu'à travers la largeur tenue (`_HELD_SITUATIONS`, `bloc.py:237`).
  - Demi-tours : fenêtres de 0,5 s dans le rôle, déplacement de 0,25 m ou plus, plus de 90° entre deux fenêtres valides successives. Même définition pour le joueur et pour sa place.
  - Essai d'un match (graine 0) : empreinte identique au match 0 du `L128` (`11a7de1b…`, 3 116 arrêts 3b). Premier essai : 97 sauts « ballon » de 4,2 m pour un ballon déplacé de 1,1 m, incohérence venue du seuil de l'axe, d'où le reclassement ajouté avant la série (14 sauts « ballon » restants, 83 « seuil de l'axe »).
  - Série : 100 matchs, graines 0 à 99, moteur du `L128` (branche `claude/v2-realisme-L128`, `bf651f4`), PC, 19 processus. Ce sont les graines et le moteur de la future série « avant » du `L132`.
- 12/12/2026, **étape 0, résultats** (100 matchs, graines 0 à 99, PC, 27 min ; empreinte du match 0 `11a7de1b…`, celle du `L128` ; relevé `mesures/L132-etape0-100.json`, lecture `mesures/L132-etape0-lecture.log`) :
  - 1 370 sauts de place de 1 m ou plus en 0,1 s par match, soit 2,89 par minute de rôle (2,10 à 4,17 selon les matchs).
  - Bascules (`mesures/L132-etape0-bascules.py`, 2 matchs, **complément ajouté après la série** pour trancher entre décision franche et clignotement ; lecture seule, empreintes des matchs 0 et 1 inchangées, `mesures/L132-etape0-bascules.log`) : la phase de construction bascule 252 et 267 fois par match, avec des états de 5,5 à 6,3 s en médiane ; 6 à 12 % des états durent moins de 1 s puis reviennent. Avec l'écartement : 364 à 408 bascules, 17 à 25 % de moins de 1 s. Situation perçue, par équipe : 285 à 360 bascules, 7 à 13 % de moins de 1 s (lecture agrégée par équipe, le dernier joueur lu au pas, donc approchée).

  | Terme | Sauts observés (part ; taille médiane / 90e centile) | Quand | Verdict |
  |---|---|---|---|
  | Placement de construction (25b) : phase allumée ou éteinte, écartement par adversaire entier | 68 % ; 4,3 / 8,3 m ; éteinte 47 %, changement d'écartement 27 %, allumée 26 % | 77 % en conduite | **Défaut de continuité.** Le placement est légitime, son application ne l'est pas : il s'allume et s'éteint d'un pas à l'autre (le défenseur porteur franchit la limite de sa zone, le ballon change de porteur), et l'écartement change par paliers à chaque adversaire qui entre dans la zone ; 4 à 8 m d'un coup, avec des clignotements de moins de 1 s |
  | Construction, seuil de l'axe (`_build_up_place`, 1 m de l'axe, côté) | 4 % ; 5,2 / 8,3 m | 81 % en vol | **Défaut de continuité**, même famille : un joueur qui passe à moins de 1 m de l'axe perd ou gagne tout son écart d'un coup, ou change de côté |
  | Ligne perçue (09j, avec retard L114) | 18 % ; 1,07 / 1,23 m | 92 % en vol | **Variation légitime** : la ligne suit le ballon en continu ; le saut n'est que la vitesse d'un ballon en vol, juste au-dessus du seuil de 1 m |
  | Ballon (décalage du bloc) | 2 % ; 1,14 / 1,46 m | 87 % en vol | **Variation légitime**, même raison |
  | Situation perçue → largeur tenue (09b) | 7 % ; 3,4 / 7,2 m ; transition offensive → possession installée 72 % | 58 % en conduite | **Variation légitime en principe** : l'équipe s'installe, les excentrés s'écartent. Une minorité de clignotements (7 à 13 % des états de moins de 1 s) : signalé, pas de correction proposée |
  | Combiné | 0,1 % | | sans objet |

  - **Conclusion** : 72 % des sauts de place en possession viennent d'un seul terme, le placement de construction, appliqué en tout ou rien. Ce n'est pas la glissade que (a) doit suivre : c'est une discontinuité du modèle. La viser ferait courir le joueur vers des places qui sautent de 4 à 8 m. Sa correction, par exemple une transition dans le temps, une hystérésis de zone ou un écartement continu, est une **décision séparée du propriétaire** (constante, cause systémique) et passe avant (a). Les 28 % restants sont la vraie glissade (ballon en vol, ligne, installation) : c'est elle que (a) suivra.
  - **Référence des demi-tours** : joueur 4,84 par minute de rôle (5 % des fenêtres comparées), sa place 12,50. Le joueur fait déjà moins de demi-tours que sa place : son allure filtre une partie des sauts. **Seuils figés** (sections 3 et 7) : effet attendu de (a) 4,36 ou moins, garde 5,08 au plus.
  - Lu en passant : 3b du match 0 = 3 116, comme au `L128`.
  - **STOP** sur décision du propriétaire : aucun code, contrat (a) toujours en attente de validation.
- 12/12/2026, **clôture allégée** (mesure seule) : expert `APPROVED_WITH_RESERVATIONS` (empreinte `7bf0cbc2`), QC `VALIDÉ`. Tests PC : 4 429 passés, 5 ignorés (NLG).
  - Réserve A1 : la référence des demi-tours ne vaut que pour le moteur du `L128` ; si la construction est corrigée avant (a), rejouer la série « avant » et refiger les seuils selon la même règle. **Acceptée par le propriétaire** le 12/12/2026 : « J'accepte A1 ». Écrite au contrat du `L132`, section 5.
  - A2 (facultatif) : nom de la sonde des demi-tours au contrat, corrigé. A3 (facultatif) : pas de garde d'exécution dans `L132-etape0-bascules.py`, laissé tel quel.
  - Réserve mineure du QC : bascules de la situation perçue lues agrégées par équipe, donc approchées (déjà déclaré).
  - Durée : estimée 1 h 40, réelle environ 1 h 50 (écart 10 %).
