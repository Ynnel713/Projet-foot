# DIST-01 — Distribution des 34 attributs branchés (mesure seule)

Ticket : `.scratch/methode/issues/DIST-01-distribution-des-attributs.md` (DEC-123). Mesure du 18/12/2026, PC, aucun fichier de `v2engine/` modifié. Script : `.scratch/v2-realisme/mesures/dist_01.py` (lecture seule de la base et du moteur) ; données brutes : `dist-01.json`.

## Critères posés avant la mesure

- **Base** : joueurs tels que le moteur les charge (`ligue1sim.clubs.load_all_clubs("data/joueurs.xlsx")`, attributs recalés sur la note par `players.weighted_attributes`), dédoublonnés par identifiant : 7 473 joueurs, dont 7 138 avec attributs (6 290 de champ, 848 gardiens). Les 335 sans attributs reçoivent 60 partout (`attributes.player_attribute`, défaut) : exclus des statistiques.
- **Populations** : attributs physiques, mentaux et techniques sur les joueurs de champ ; attributs de gardien sur les gardiens ; taille (`Taille FM (cm)`, lue par `match.py`) sur tous les joueurs avec attributs.
- **Liste des 34** : onglet « Fait », section 3, de `tickets-restants-2026.xlsx` (l'onglet nomme les attributs sans effet ; les branchés sont les autres) : 7 physiques, 10 mentaux, 9 techniques, 7 de gardien, plus la taille.
- **Verdict** : référence = moyenne des 33 moyennes (taille exclue, car en cm). Un attribut est `hétérogène` si sa moyenne s'écarte de la référence de plus de 5 points, sinon `homogène`. Verdict global `hétérogène` si l'écart-type des 33 moyennes dépasse 5.
- **Plage peuplée** : part des joueurs sous 40 et au-dessus de 80 ; « peu » = moins de 5 %.
- **Critère d'arrêt** : tableau des 34 attributs rempli et 4 mappings classés (un par famille). Aucun correctif.

## Résultat global

Référence (moyenne des 33 moyennes) : **57,6**. Écart-type entre attributs : **6,0** → verdict global **hétérogène** (seuil 5). Le recalage sur la note change peu les moyennes (écart recalé − brut entre −0,6 et +0,6 point).

## Tableau (valeurs vues par le moteur)

Pctl = percentiles. « Écart » = moyenne − 57,6.

| Famille | Attribut | n | Moyenne | Écart-type | Médiane | P10 | P25 | P75 | P90 | < 40 | > 80 | Écart | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Physique | Pace | 6 290 | 64,8 | 10,2 | 65 | 53 | 60 | 70 | 78 | 0,6 % | 6,2 % | +7,2 | hétérogène |
| Physique | Acceleration | 6 290 | 64,6 | 10,8 | 65 | 51 | 59 | 70 | 80 | 0,9 % | 8,0 % | +7,0 | hétérogène |
| Physique | Agility | 6 290 | 62,3 | 10,2 | 60 | 50 | 55 | 70 | 75 | 0,7 % | 4,7 % | +4,7 | homogène |
| Physique | Balance | 6 290 | 60,9 | 13,1 | 60 | 45 | 55 | 70 | 75 | 5,7 % | 4,7 % | +3,3 | homogène |
| Physique | Strength | 6 290 | 56,6 | 16,1 | 56 | 35 | 45 | 68 | 78 | 12,8 % | 6,8 % | −1,0 | homogène |
| Physique | Jumping Reach | 6 290 | 55,0 | 15,4 | 55 | 35 | 45 | 65 | 75 | 14,1 % | 3,9 % | −2,6 | homogène |
| Physique | Stamina | 6 290 | 63,7 | 13,3 | 65 | 46 | 57 | 72 | 79 | 5,2 % | 7,9 % | +6,1 | hétérogène |
| Mental | Work Rate | 6 290 | 65,2 | 13,8 | 65 | 48 | 57 | 75 | 83 | 3,7 % | 12,1 % | +7,6 | hétérogène |
| Mental | Off the Ball | 6 290 | 57,2 | 14,0 | 59 | 40 | 49 | 66 | 75 | 8,9 % | 3,6 % | −0,4 | homogène |
| Mental | Teamwork | 6 290 | 62,5 | 15,3 | 62 | 43 | 53 | 74 | 82 | 6,4 % | 11,9 % | +4,9 | homogène |
| Mental | Decisions | 6 290 | 57,8 | 13,9 | 59 | 39 | 48 | 69 | 75 | 10,9 % | 3,3 % | +0,2 | homogène |
| Mental | Vision | 6 290 | 56,5 | 13,6 | 55 | 40 | 49 | 65 | 74 | 8,4 % | 3,8 % | −1,1 | homogène |
| Mental | Anticipation | 6 290 | 60,1 | 15,8 | 60 | 40 | 49 | 73 | 80 | 9,8 % | 8,8 % | +2,6 | homogène |
| Mental | Positioning | 6 290 | 51,2 | 15,9 | 51 | 30 | 40 | 63 | 72 | 23,2 % | 2,0 % | −6,4 | hétérogène |
| Mental | Flair | 6 290 | 54,6 | 16,8 | 55 | 30 | 40 | 65 | 75 | 18,2 % | 5,5 % | −3,0 | homogène |
| Mental | Composure | 6 290 | 58,5 | 12,0 | 60 | 45 | 50 | 65 | 74 | 5,0 % | 2,6 % | +0,9 | homogène |
| Mental | Aggression | 6 290 | 59,4 | 15,5 | 60 | 40 | 50 | 70 | 80 | 9,0 % | 7,2 % | +1,9 | homogène |
| Technique | First Touch | 6 290 | 61,4 | 12,5 | 60 | 46 | 54 | 70 | 79 | 2,8 % | 7,5 % | +3,8 | homogène |
| Technique | Passing | 6 290 | 60,2 | 10,6 | 60 | 49 | 55 | 65 | 75 | 2,0 % | 3,2 % | +2,6 | homogène |
| Technique | Technique | 6 290 | 62,0 | 11,8 | 60 | 50 | 55 | 70 | 78 | 2,2 % | 6,6 % | +4,4 | homogène |
| Technique | Dribbling | 6 290 | 57,5 | 14,2 | 60 | 40 | 50 | 65 | 75 | 7,9 % | 4,7 % | −0,1 | homogène |
| Technique | Crossing | 6 290 | 50,1 | 14,2 | 50 | 30 | 40 | 60 | 66 | 18,8 % | 1,6 % | −7,5 | hétérogène |
| Technique | Finishing | 6 290 | 47,6 | 15,2 | 45 | 30 | 35 | 60 | 68 | 27,7 % | 1,6 % | −10,0 | hétérogène |
| Technique | Long Shots | 6 290 | 48,6 | 14,3 | 50 | 30 | 40 | 60 | 65 | 22,0 % | 1,1 % | −9,0 | hétérogène |
| Technique | Tackling | 6 290 | 51,5 | 17,4 | 53 | 30 | 35 | 65 | 75 | 26,2 % | 3,4 % | −6,1 | hétérogène |
| Technique | Marking | 6 290 | 47,4 | 17,2 | 46 | 25 | 35 | 60 | 71 | 34,1 % | 1,5 % | −10,2 | hétérogène |
| Gardien | Reflexes | 848 | 68,8 | 9,1 | 70 | 58,5 | 65 | 75 | 80 | 0,1 % | 6,7 % | +11,2 | hétérogène |
| Gardien | One on Ones | 848 | 61,6 | 11,4 | 65 | 45 | 55 | 70 | 75 | 2,9 % | 2,2 % | +4,0 | homogène |
| Gardien | Handling | 848 | 62,5 | 8,3 | 65 | 50 | 60 | 70 | 70 | 0,5 % | 0,5 % | +4,9 | homogène |
| Gardien | Kicking | 848 | 58,5 | 11,2 | 60 | 45 | 50 | 65 | 75 | 3,7 % | 1,1 % | +0,9 | homogène |
| Gardien | Throwing | 848 | 56,1 | 12,0 | 60 | 40 | 50 | 65 | 70 | 7,7 % | 0,8 % | −1,5 | homogène |
| Gardien | Rushing Out (Tendency) | 848 | 54,9 | 15,3 | 55 | 35 | 45 | 65 | 75 | 14,4 % | 2,8 % | −2,7 | homogène |
| Gardien | Eccentricity | 848 | 40,8 | 16,8 | 40 | 25 | 25 | 50 | 65 | 47,9 % | 1,1 % | −16,8 | hétérogène |
| Autre | Taille (cm) | 7 138 | 182,9 | 6,9 | 183 | 174 | 178 | 188 | 192 | — | — | — | hors comparaison (cm) |

12 attributs hétérogènes sur 33 : 5 au-dessus (Pace, Acceleration, Stamina, Work Rate ; Reflexes chez les gardiens), 7 au-dessous (Positioning, Crossing, Finishing, Long Shots, Tackling, Marking ; Eccentricity chez les gardiens).

## Plage réellement peuplée

- **Haut de l'échelle presque vide** : 21 attributs sur 33 ont moins de 5 % de joueurs au-dessus de 80 (Agility, Balance, Jumping Reach, Off the Ball, Decisions, Vision, Positioning, Composure, Passing, Dribbling, Crossing, Finishing, Long Shots, Tackling, Marking, One on Ones, Handling, Kicking, Throwing, Rushing Out, Eccentricity). Le P90 est entre 65 et 83 pour tous : **une note de 80 est déjà un joueur du dernier décile**.
- **Bas de l’échelle presque vide** pour 11 attributs (moins de 5 % sous 40) : Pace, Acceleration, Agility, Work Rate, First Touch, Passing, Technique, Reflexes, One on Ones, Handling, Kicking (et Composure à 5,0 %, à la limite). Pour ces attributs, la zone utile est d'environ 45 à 80.
- **Attributs de métier, étalés vers le bas** : Marking (34 % sous 40), Finishing (28 %), Tackling (26 %), Positioning (23 %), Long Shots (22 %), Crossing (19 %), Flair (18 %) ; Eccentricity : la moitié des gardiens sous 40. Ces attributs mélangent les postes (un attaquant n'a pas de Marking, un défenseur pas de Finishing). Leur distribution est probablement bimodale par poste : ce n'est pas mesuré ici (hors demande).
- **Gardiens resserrés** : Handling (écart-type 8,3, P25 à P90 entre 60 et 70) et Reflexes (9,1, moyenne 68,8) sont les attributs les plus étroits de la base.
- **Taille** : 174 à 192 cm du P10 au P90 ; 335 joueurs sans taille reçoivent la médiane de leur poste (`portee.NEUTRAL_HEIGHT_M`).

## Lecture de 4 mappings attribut → effet (pré-tâche)

Valeurs calculées en appelant les fonctions du moteur, sans les modifier.

| Famille | Attribut → effet | Code | Forme | Classe |
|---|---|---|---|---|
| Physique | Jumping Reach → détente | `v2engine/portee.py`, `jump_m` | 0,35 m à la note 1, 0,75 m à 99, en ligne droite (bornée 1 à 99) | **linéaire** |
| Mental | Anticipation → délai de réaction et lecture de la passe | `v2engine/anticipation.py`, `reaction_delay_s`, `read_pass_probability` (courbe commune `attributes.success_probability`) | Courbe en S (tanh, pente 2) centrée sur la note 62, demi-largeur 37 au-dessus et 51 au-dessous, bornée | **autre** (S asymétrique, aplatie aux extrêmes) |
| Technique | First Touch → réussite du contrôle | `v2engine/possession.py`, `control_probability` (`attributes.duel_probability` : note contre difficulté du ballon) | Duel note − difficulté, courbe en S de pente 1, écart utile ± 40 points ; au-delà, plafond 97 % | **saturant** |
| Gardien | Reflexes → temps de réaction sur un tir | `v2engine/shooting.py`, `keeper_profile` | 0,30 s à 75, −0,004 s par point, borné à [0,18 ; 0,45] s | **linéaire** (bornes : 0,45 s atteinte sous 37,5 ; 0,18 s jamais atteinte avant 99) |

Valeurs aux notes de la base :

| Note | Détente (m) | Délai de réaction (s) | Lecture de la passe | Contrôle, ballon idéal (difficulté 10) | Contrôle, ballon à 20 m/s (difficulté 24) | Réaction du gardien (s) |
|---|---|---|---|---|---|---|
| 40 | 0,51 | 0,92 | 11 % | 89 % | 73 % | 0,44 |
| 50 | 0,55 | 0,84 | 22 % | 97 % | 85 % | 0,40 |
| 60 | 0,59 | 0,72 | 37 % | 97 % | 94 % | 0,36 |
| 70 | 0,63 | 0,57 | 57 % | 97 % | 97 % | 0,32 |
| 80 | 0,67 | 0,47 | 71 % | 97 % | 97 % | 0,28 |
| 90 | 0,71 | 0,42 | 78 % | 97 % | 97 % | 0,24 |

## Ce que ça dit (sans correctif, mesure seule)

1. **First Touch sature au cœur de la base.** Sans pression, le contrôle est au plafond dès 50 sur un ballon idéal et dès 65 sur un ballon à 20 m/s. La médiane de la base est 60, le P25 54. La pression adverse ajoute de la difficulté et repousse ce plafond ; la part des contrôles joués sous pression n'est pas mesurée ici. Ce mécanisme explique probablement le « non concluant » de First Touch à ATT-01b (60 contre 85) : les deux équipes sont au plafond sur la plupart des ballons. À porter par SCURVE-01 (forme du mapping) ou par la dette D-28 ; aucune décision prise ici.
2. **Anticipation est bien placée** : la pente la plus forte (centre 62) tombe sur la médiane de la base (60). Entre 60 et 80, le délai passe de 0,72 à 0,47 s et la lecture de la passe de 37 à 71 %. C'est cohérent avec Anticipation « effet faible mais présent » à ATT-01b.
3. **Les mappings linéaires répartissent l'effet sur toute l'échelle 1-99**, alors que la base vit entre 35 et 80. Jumping Reach donne 16 cm de détente entre P10 et P90 (35 → 75). Reflexes donne 0,086 s entre P10 et P90 (58,5 → 80), et la référence du gardien moyen (75) est au-dessus de la moyenne réelle (68,8).
4. **Pour ATT-01c (70 contre 80)** : 70 correspond au P75 et 80 au P90 de la plupart des attributs. Pour un mapping en S centré sur 62, 70 et 80 sont tous deux sur la partie haute de la pente. Pour First Touch, ils sont tous deux au plafond sans pression : un « invisible » sur First Touch y serait attendu par construction et non par manque d'effet. Le critère d'équivalence d'ATT-01c (réserve A1, DEC-124) doit en tenir compte.
5. **Normalisation future** : l'écart-type inter-attributs (6,0) dépasse le seuil. Une même note ne situe donc pas le joueur au même rang selon l'attribut : 70 est au P75 en Pace, mais au-dessus du P90 en Finishing. Toute courbe commune à tous les attributs devra raisonner en rangs ou en écarts à la moyenne par attribut, et non en notes absolues. C'est un paramètre pour SCURVE-01, et non une décision.

## Limites

- Distribution non ventilée par poste ; les attributs de métier sont probablement bimodaux.
- Plafond de First Touch calculé sans pression et sans déséquilibre ; la difficulté réelle des contrôles en match n'est pas mesurée.
- 4 mappings lus sur environ 34 : la classe des autres n'est pas connue.
