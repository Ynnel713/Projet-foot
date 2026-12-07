# L18b: Le défenseur face au dribble

**Créé le 07/12/2026** au lancement du second changement du lot `L18` (voir `L18-contournement-et-defenseur-face-au-dribble.md`), après le `L18a` figé (`61f4c32`). **Chantier :** `v2-realisme`. Ticket d'origine : `04r` (`.scratch/v2-realisme/issues/04r-etat-du-defenseur-face-au-dribble.md`) ; reprend les réserves A1 et A2 de l'expert au `L18a`.

**Blocked by:** `L18a` (livré). **Bloque :** `L19`, `L20`, `L24`, `L25`, `L66` (volet b), `L68`, `L76`, `L77`, `L80`.

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 25 min |
| Développement | 45 min |
| Tests unitaires et comportementaux | 30 min |
| Intégration et vérifications | 20 min |
| **Total (travail effectif)** | **2 h** |

Confiance : moyenne. Temps machine, hors total : deux séries de 100 matchs (environ 10 min chacune), suite complète (environ 4 min).

**Status:** livré (07/12/2026), validé expert + QC

### Ce qui change dans le jeu

1. **Vulnérabilité du défenseur au moment du geste** (`duel.take_on_vulnerability`), une seule fonction qui multiplie la chance de chaque geste du duel (aujourd'hui le contournement), au choix comme à la résolution, lue sur son état réel (valeur perçue : sur le défenseur tel que le porteur le perçoit, 08d) :
   - **distance** au porteur : trop près il se fait passer, à bonne distance il voit venir (0,5 m → 1,15 ; 1,2 m → 1,0 ; 2 m → 0,9), neutre à la distance d'arrêt médiane du presseur ;
   - **appuis** : sa vitesse latérale vers le côté du geste le couvre (− 6 % par m/s), vers l'autre côté il est pris à contre-pied (+ 6 % par m/s), 0,8 à 1,2 ; l'élan dans l'axe reste à la vitesse relative du `L18a` (pas de double compte) ;
   - **orientation** du corps (07a) : face au porteur 1,0, de côté 1,1, dos tourné 1,25 ;
   - **lecture du geste** : nouveau contexte « lire le geste du porteur » (Anticipation 0,6, Decisions 0,4), 11 → 1,15, 55 → 1,0, 99 → 0,85, un seul pour tous les gestes du duel ;
   - produit borné 0,6 à 1,4 ; chance plafonnée à 0,95. Le porteur choisit son côté sur ces chances : le côté opposé aux appuis du défenseur vaut plus (suggestion du propriétaire du 07/12/2026).
2. **Défenseur battu : un seul état** (`BallState.beaten`, direction et fins) :
   - pendant le déséquilibre initial (0,5 s, `TAKE_ON_BEATEN_S`), il garde sa course dans la direction du déséquilibre, sans nouvelle cible : son élan s'il courait, sinon le côté opposé au geste (il a mordu), à son allure, au moins 0,3 de sa vitesse max : jamais gelé (suggestion du propriétaire) ;
   - jusqu'à la fin du passage du porteur (temps pour atteindre son point visé balle au pied, `match._take_on_passage_s`, sans constante), il ne peut ni tacler, ni toucher le ballon, ni être recontourné (réserve A2) ;
   - la suite vient de la physique (freinage, virage, rotation selon Agility), sans délai lu sur une note.

Banc : suite des contournements réussis dans les 1,5 s (gardé, repris par le même défenseur, perdu autrement ; réserve A2).

### Constantes proposées (07/12/2026), validées par délégation du propriétaire

Citation (03/12/2026) : « Considéré que je valide toujours tes recommandations et les avis d'expert ainsi que les commit et push si les conditions le permettent donc ne me sollicite pas ». Suggestions du propriétaire du 07/12/2026 retenues ici : engagement (jockey ou se jette), inertie du battu, choix du côté ; reportées : faute du battu (`L66`, `L68`).

| Constante | Valeur | Raison |
|---|---|---|
| `TAKE_ON_DISTANCE_POINTS` | 0,5 m → 1,15 ; 1,2 m → 1,0 ; 2 m → 0,9 | trop près il se fait passer ; neutre à la distance d'arrêt médiane (1,2 m) |
| `TAKE_ON_LATERAL_PER_MPS`, bornes | 0,06 par m/s, 0,8 à 1,2 | appuis du bon ou du mauvais côté |
| `TAKE_ON_FACING_POINTS` | 0° → 1,0 ; 90° → 1,1 ; 180° → 1,25 | corps mal orienté |
| `TAKE_ON_READING_POINTS` | 11 → 1,15 ; 55 → 1,0 ; 99 → 0,85 | il voit venir le geste et ne mord pas |
| contexte `LIRE_LE_GESTE` | Anticipation 0,6 ; Decisions 0,4 | lire (Anticipation) puis ne pas mordre (Decisions) ; Concentration quand elle sera livrée |
| `TAKE_ON_VULNERABILITY_BOUNDS` | 0,6 à 1,4 | jamais binaire |
| `TAKE_ON_MAX` | 0,95 | plafond des duels (remarque A4 au `L18a`) |
| `TAKE_ON_BEATEN_S` | 0,5 s (inchangé) | déséquilibre initial, sans nouvelle cible |
| `BEATEN_LEAN_INTENSITY` | 0,3 | arrêté, il se décale quand même du côté où il a mordu |

Chiffres réels : non trouvés (ordres de grandeur). Attributs (R1) : Aggression reste la distance d'arrêt (elle agit par la distance réelle, sans nouvel effet) ; Agility par la physique seule ; Dribbling reste dans le geste ; Positioning non. Anticipation et Decisions agissent par le seul contexte « lire le geste du porteur » (`docs/CARTE_ATTRIBUTS_V2.md`, section Contextes).

## Mesures (PC, 07/12/2026)

100 matchs appariés (graines 0 à 99, `bench_series --processus 19`), avant = `L18a` (`61f4c32`, worktree `C:\simulafoot-series\L18b-avant`, scripts de mesure du ticket copiés : moteur inchangé), après = code du ticket. Fichiers : `.scratch/v2-realisme/mesures/L18b-avant-100.json`, `L18b-apres-100.json`, `L18b-comparaison.log` ; essais : `L18b-essai1-*`, `L18b-essai2-*` (= retenu), `L18b-essai3-*`.

Trois essais :

| Essai | Réglage | Contournements par équipe et par match | Réussis | Dans sa surface par match | Repris par le même défenseur en 1,5 s |
|---|---|---|---|---|---|
| avant (`L18a`) | — | 6,06 | 64,4 % | 0,02 | 6,7 % |
| 1 | distance neutre à 1,5 m | 10,59 | 76,7 % | 0,18 | 4,2 % |
| **2 (retenu)** | **distance neutre à 1,2 m** | **8,27** | **73,3 %** | **0,02** | **5,0 %** |
| 3 | 2 + `TAKE_ON_BASELINE` 0,30 | 2,56 | 59,4 % | 0,01 | 3,6 % |

Essai retenu (2), écarts appariés : contournements + 2,21 ± 0,58 par équipe et par match, réussite + 9,6 ± 4,6 pts (significatifs) ; repris par le même défenseur − 1,8 ± 2,5 pts (5,0 %, bruit) ; gardés 90,5 % ; buts − 0,30 ± 0,53, tirs + 0,75 ± 0,79, passes + 0,03 ± 0,26 pt, pertes − 1,0 ± 4,2, tacles + 0,7 ± 1,1, fautes + 0,5 ± 0,9 (bruit).

Lecture :
- **A2 (élimination)** : traitée. Le battu ne peut plus intervenir avant la fin du passage ; 90,5 % des contournements réussis gardent le ballon 1,5 s, 5,0 % sont repris par le même défenseur (6,7 % avant).
- **A1 (réussite et volume)** : non résolue, aggravée (64 → 73 %). Le porteur choisit le côté et le moment favorables, et le gain d'un contournement réussi est sous-évalué (seul le point visé, 3,5 m devant, compte, pas l'espace derrière le défenseur) : il ne tente que les cas très favorables. Baisser la réussite de base (essai 3) ramène la réussite à 59 % mais divise le volume par trois : ce n'est pas le bon levier. Le levier est la valeur du geste (`04n`, lot `L76` : espace derrière le défenseur, couverture), puis la calibration (`L80`). `TAKE_ON_BASELINE` reste 0,45.

Déterminisme (PC) : deux séries de 2 matchs, mêmes empreintes (`7d6bedd3542bea70`), identiques aux matchs 0 et 1 de l'essai 2.

## Tests

`tests/test_v2engine_contournement.py` (13, dont 7 nouveaux) : défenseur trop près plus exposé ; appuis du mauvais côté ; dos tourné ; lecture du geste (Anticipation, Decisions) ; direction du déséquilibre (élan ou côté mordu) ; défenseur battu non recontourné ; scène physique du battu (porteur à 5 m/s) : lancé, il revient en 5,6 s contre 2,9 s arrêté ; à Agility 99, 5,1 s contre 5,6 s à 11 ; arrêté, il se décale du côté mordu (jamais gelé). Tests adaptés : `test_v2engine_contextes.py` (nouveau contexte au registre) ; `test_v2engine_garde_attributs.py` : One on Ones joué sur une scène de face-à-face (tireur seul devant le gardien) au lieu de la scène `tir`, où le défenseur battu reste maintenant sur la ligne de tir (le face-à-face exige une ligne libre).

Suite complète (PC, 07/12/2026, en parallèle, 3 min 31) : **4 221 passés, 5 ignorés** (NLG, venv absent).

## Points à vérifier à l'écran

Le défenseur battu continue sa course (ou se décale du côté où il a mordu) puis se retourne ; pas d'étiquette du geste.

## Acceptance criteria

- [x] Constantes produit et chiffres réels (« non trouvé ») validés par le propriétaire avant le code (délégation du 03/12/2026)
- [x] Un seul état « défenseur déséquilibré », tracé (`BallState.beaten`), lu par le contournement et prêt pour les gestes suivants
- [x] Scènes : défenseur lancé battu plus souvent qu'un défenseur campé à bonne distance ; trop près plus exposé ; retour plus long lancé, plus court à Agility 99 (physique seule) ; aucun pivot instantané
- [x] Effets des attributs probabilistes, jamais binaires ; contexte déclaré et documenté ; pas de double comptage (R1)
- [x] Durée réelle relevée, comparée à l'estimation : environ 2 h 30 pour 2 h estimées (+ 25 %)
- [x] Déterminisme à graine fixée : mêmes empreintes sur deux exécutions
- [x] Suite V2 verte ; V1 inchangée ; compte de la suite complète comparé à l'attendu
- [x] Statistiques (100 matchs) : part des gestes réussis, reprise par le battu ; durée du déséquilibre (0,5 s initial, puis jusqu'à la fin du passage)

## Comments

- **07/12/2026, passage 1.** Expert : `APPROVED_WITH_RESERVATIONS`. QC : `VALIDÉ`. Clôture : VALIDÉ (réserve acceptée).
  - A1 (réserve) : réussite des contournements 64,4 → 73,3 % (repère 37 à 56 %), volume 6,06 → 8,27 par équipe et par match ; recalibration obligatoire au `L76` (valeur du geste : espace derrière le défenseur) puis au `L80`, critère chiffré : réussite entre 37 et 56 % et au moins 10 tentatives par équipe et par match (100 matchs) ; pas de nouveau geste du duel (04k, 04h, 04m) sans cette mesure.
  - A2 (facultatif) : `_take_on_passage_s` suppose la vitesse max balle au pied dès le départ (passage sous-estimé pour un porteur parti lentement ; effet mesuré faible, 5,0 % de reprises). A3 (facultatif) : part des réussis qui atteignent le point visé non mesurée (substitut : 90,5 % gardés à 1,5 s).
  - QC : scène One on Ones du test de garde passée à `face_a_face` (le battu reste sur la ligne de tir) ; `docs/PLAN_V2.md` mis à jour hors du diff revu.
  - Réserve A1 acceptée par le propriétaire le 07/12/2026 : « J'accepte ».
  - Durée réelle : environ 2 h 30 (estimation 2 h, + 25 %) : trois essais de réglage (distance, réussite de base) au lieu d'un.
