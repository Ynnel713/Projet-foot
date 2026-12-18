# L08d : diagnostic de lecture de la couverture du presseur (18/12/2026)

Demande du propriétaire (18/12/2026) : « avant de clore L08d, un diagnostic de lecture qui vérifie la ligne de Fred, identifie ce qui produit réellement la couverture, et écrit la question pour la porte 1 sous forme actionnable. »

Lecture seule : aucun fichier de `v2engine/`, aucune mesure nouvelle. Sources : code de `staging` (`b41d054`), tickets, et deux séries déjà jouées, `L170-strates-base-100.json` et `L170-strates-apres-100.json` (analyse `L170-strates-analyse.txt`, PC, 100 matchs, graines 0 à 99). La base de ces strates est le moteur de base du `L08d` : la référence `L08c-avant-100.json` donne la même couverture (0,6041).

## 1. La ligne de Fred : vérifiée

- `v2engine/defense.py:681-682` : `own_half = holder.position.distance_to(Vec2(goal.x, holder.position.y)) <= PITCH_LENGTH_M / 2.0` puis `if own_half and free and ...`. Le rôle `COUVERTURE` (point à `COVER_DEPTH_M` = 6 m derrière le porteur, côté but, `defense.py:151`) n'est attribué que porteur dans la moitié de l'équipe qui défend. Docstring, `defense.py:5` : « une couverture, porteur dans sa moitié ».
- Origine, inconnue selon Fred, trouvée : constante validée par le propriétaire le 30/10/2026, ticket `v2-collectif/07` (`.scratch/v2-collectif/issues/07-roles-defensifs.md:34`, « couverture à 6 m derrière le porteur, seulement quand il est dans la moitié défendue », « valeurs réelles non trouvées »), et un point ouvert du même ticket, ligne 71 : « La couverture n'existe plus dans la moitié adverse : c'est voulu. » Commit `8043889`. Le pressing d'équipe (ticket `v2-collectif/08`, 31/10/2026) est venu après : la condition n'a jamais été relue à sa lumière. Couverture du presseur au `07` : 79,5 -> 70,4 % (toutes zones, `docs/INDICATEURS_V2.md:177`).

## 2. Ce qui produit la couverture mesurée

Ce que la métrique compte, lu dans le code : `scripts/v2_indicators.py:435-453`. Quand un défenseur de champ est à moins de 3 m du porteur, on regarde si un autre défenseur de champ est dans une ellipse orientée du porteur vers le but défendu, de 3 m derrière lui à 9 m devant lui, sur 4 m de demi-largeur (`v2_indicators.py:59`). L'échantillon est pris une fois par seconde (`Collector._geometry`, l.2720-2723). La métrique ne lit pas le rôle : tout défenseur dans l'ellipse compte.

Niveau de base, par moitié du ballon (base du `L170`, part couverte) :

| Strate (équipe qui défend) | Moitié propre (rôle `COUVERTURE` possible) | Moitié adverse (aucun rôle) |
|---|---|---|
| pressing d'équipe, défense placée | 0,788 | 0,451 |
| pressing d'équipe, transition défensive | 0,585 | 0,385 |
| sans pressing, défense placée | 0,779 | 0,334 |
| sans pressing, transition défensive | 0,662 | 0,320 |

Lecture :
- **Moitié propre : le rôle `COUVERTURE` produit la couverture.** Environ 0,78 en défense placée, avec ou sans pressing d'équipe, avec un couvreur attitré au point de 6 m, qui est au centre de l'ellipse.
- **Moitié adverse : aucun rôle ne la produit.** Le niveau de base, environ 0,33 sans pressing, vient des joueurs dont la place passe dans l'ellipse. Candidats lus dans le code, sans pouvoir les départager par lecture :
  - places du bloc (`Bloc.reference`, ligne du milieu côté but du ballon ; la ligne défensive est à 13,5 m du ballon, hors de l'ellipse de 9 m) ;
  - compensations (`_compensate`, `defense.py:880`) ;
  - le joueur indiscipliné qui quitte le bloc pour aller au ballon (Teamwork).
  Les marqueurs des 25 m ne jouent pas : leurs attaquants sont dans la moitié propre (`DANGER_M`). La part de chacun est **inconnue** : aucune sonde existante ne relève le rôle du défenseur qui est dans l'ellipse (`L125-decomposition.py` et `l170_strates.py` lisent la couverture, pas le rôle du couvreur).
- **Pendant un pressing d'équipe, en moitié adverse, les suiveurs ajoutent environ 0,05 à 0,12 de couverture** (0,385 à 0,451 contre 0,320 à 0,334 sans pressing). Le point du suiveur, `_goal_side(receveur, porteur, distance de marquage)` (boucle de suivi, `defense.py:741-771`), est sur la ligne de passe, à sa distance de marquage du receveur. Quand le receveur est devant le porteur, vers le but défendu, à moins d'une dizaine de mètres et dans l'axe, ce point tombe dans l'ellipse, et la course qui y mène la traverse.
- **Ce que les règles retirées ont touché** (`L170`, écart apparié par strate, mêmes graines ; strates « sans pressing » définies différemment entre les deux séries, D-35) :
  - moitié adverse : - 0,15 (pressing, transition), - 0,28 (pressing, défense placée), - 0,30 et - 0,21 (sans pressing) ;
  - moitié propre : - 0,013 (pressing, défense placée), + 0,055 (pressing, transition), - 0,04 (sans pressing, défense placée), mais - 0,18 en « sans pressing, transition défensive » (2 % des échantillons).
  **La perte se concentre là où aucun couvreur attitré n'existe.** Le `L08d` n'a pas de strates (pas de sonde après) : on l'y rattache par la signature identique, sans l'avoir établi.

## 3. La compacité est une autre question

Dans les mêmes strates du `L170`, la compacité autour du ballon augmente **aussi en moitié propre** (pressing, défense placée : 8,31 -> 9,29 m ; sans pressing : 11,72 -> 12,42 m), là où le couvreur existe. La métrique (`v2_indicators.py:404-407`, distance moyenne au ballon des 5 défenseurs de champ les plus proches) compte les suiveurs parmi les 5 plus proches, que leur course serve ou non. Un couvreur en moitié adverse ne répondrait donc pas à la compacité. La couverture et la compacité sont deux questions distinctes pour la porte 1.

## 4. Question pour la porte 1 (`L142`), sous forme actionnable

**Q1 (couverture) : dans la moitié adverse, quand un de nos joueurs presse le porteur, un coéquipier doit-il se placer 6 m derrière lui, côté but, comme dans notre moitié ?**

Ce que fait le moteur aujourd'hui : personne n'a ce rôle. Dans le pressing haut, la couverture du presseur repose sur le bloc et sur les suiveurs du pressing d'équipe, y compris ceux qui courent vers un receveur qu'ils n'atteindront pas.

| Réponse | Effet à l'écran | Suite pour `L142` | Si c'est faux |
|---|---|---|---|
| A. Oui, partout : la condition « moitié propre » de `v2-collectif/07` est retirée | dans le pressing haut, un joueur se place derrière le presseur et ferme l'axe ; le bloc compte un joueur de moins autour | lot à créer à la reprise (juste-à-temps, DEC-108), qui change une constante du 30/10/2026 (décision du propriétaire) ; critère : couverture en moitié adverse vers le niveau de la moitié propre, sans que la défense préventive (09g) ni la hauteur du bloc ne sortent de ± 5 % ; puis le patch du `L08d` (`L08d-code-retire.patch`) rejoué contre cette nouvelle base : s'il dégrade encore la couverture au-delà de ± 5 %, la cause n'est pas le couvreur absent et la question est close en dette ; s'il tient, D-35 et la règle du `L08d` se reprennent | le pressing haut se dégarnit derrière : plus de ballons joués dans le dos du bloc ; témoins de la porte 1 |
| B. Oui, seulement pendant un pressing d'équipe | le couvreur haut n'existe que quand l'équipe presse ensemble (presseur et couvreur, comme un pressing réel à deux ou trois) | même chose que A, limitée aux épisodes de pressing d'équipe ; à justifier par le métier (pas une exception de rustine) avant le code | le couvreur disparaît quand l'épisode finit, ce qui crée la même dépendance à la durée que `TRIGGER_S` (D-19) |
| C. Non : la couverture haute reste un sous-produit du bloc et des suiveurs | inchangé : les sprints lointains vers des receveurs hors d'atteinte restent à l'écran, car ils servent la couverture | aucune règle d'entrée ni de sortie des suiveurs n'est reprise ; D-34, D-35 et la dette du `L08d` sont closes « acceptées » à la porte 1 | un défaut visible est gardé parce qu'il compense un rôle manquant |

**Avant de trancher Q1, `L142` lit une seule chose (hypothèse écrite, DEC-108)** : la part des échantillons couverts en moitié adverse dont le défenseur dans l'ellipse est un suiveur du pressing d'équipe, contre le bloc, une compensation ou un indiscipliné (sonde de rôle sur l'ellipse, moteur inchangé, 100 matchs). Ce qu'elle déciderait :
- suiveurs majoritaires pendant le pressing : Q1 se pose telle quelle ;
- bloc majoritaire : la perte des trois règles ne vient pas des suiveurs dans l'ellipse ; la cause est à chercher dans le replacement des suiveurs lâchés (hypothèse D-35), et Q1 passe après ;
- parts voisines : on regroupe Q1 et l'hypothèse du replacement dans le même lot.

**Q2 (compacité) : la porte 1 juge-t-elle la compacité autour du ballon avec ou sans les suiveurs dont la course ne sert pas ?** Garde-fou de Fred (DEC-127, nuancé au `L08d`) : la définition ne change pas pour faire passer une règle. Une nouvelle définition demande un repère réel ou un mécanisme cité. Sinon, la compacité reste telle quelle, et toute règle qui retire des suiveurs l'augmente mécaniquement : c'est accepté ou c'est refusé, par écrit, à `L142`.

Autres points à reprendre au même lot (Fred) :
- environ 4 000 nouvelles affectations de suiveurs par match (`L08d-sonde-entree-100.log`), qui font soupçonner des sauts de cible ;
- critère « arrivée avant la passe » sans gradient par Pace ni par Acceleration (20,5 à 22,9 % par tranche) : le temps de contrôle du receveur, écarté par DEC-128, est une piste et non une décision.
