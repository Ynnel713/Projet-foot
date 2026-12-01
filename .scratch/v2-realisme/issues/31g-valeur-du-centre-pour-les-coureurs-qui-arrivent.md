# 31g: Le centreur voit les coureurs sur le point d'entrer dans la surface

**Chantier :** `v2-realisme` (réserve A1 de l'expert au passage 2 du `31d`, 01/12/2026, acceptée par le propriétaire par délégation). **Priorité :** P1. **Catégorie :** décision.

**Constat vérifié (01/12/2026, `31d`) :** le porteur ne propose un centre qu'à un coéquipier déjà dans la surface (`decision.py`, `in_penalty_area`). Depuis le `31d`, le coureur qui règle sa course (Off the Ball) attend 6 m en retrait de sa zone tant que le centre n'arrive pas : pour le point de penalty (11 m) et le retrait (13 m), ce point d'attente est hors de la surface (17 et 19 m). Il n'est donc pas une cible quand le porteur décide. Série de 50 matchs : centres par équipe 3,89 → 3,34 (− 0,55 [− 1,09 ; − 0,01]) et épisodes d'attaque de la surface − 14 par match (significatifs).

**What to build:** au moment de décider, le centreur compte comme cibles les attaquants de surface désignés qui vont entrer dans la surface (coureur lancé ou en attente de sa zone), au point où ils recevront le centre (leur zone, ramenée à la ligne du hors-jeu s'ils la respectent), et pas seulement les coéquipiers déjà dans la surface. Lecture du centreur par un attribut existant (Vision, « voir la passe » : à confirmer sur la carte des attributs, sans double comptage). À articuler avec le diagnostic de la valeur du centre (`LONG_BALL_WON`) du `31f` : ce ticket traite la présence des cibles, pas leur valeur.

**Constantes à proposer avant le code :** horizon de temps d'arrivée pris en compte, point de réception retenu, attribut de lecture et sa courbe.

**Repli si ce ticket tarde (proposé par l'expert) :** plafonner la profondeur du point d'attente à 16 m (dans la surface) : plus local, mais ne traite que le symptôme.

**Blocked by:** `31d`. **Bloque :** `31f` (à faire avant, ou dedans).

**Status:** à faire (constantes à proposer avant le code)

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 25 min |
| Développement | 35 min |
| Tests unitaires et comportementaux | 25 min |
| Intégration et vérifications | 25 min |
| **Total (travail effectif)** | **1 h 50** |

Confiance : moyenne. Temps machine, non compté : série de 50 matchs (environ 36 min), relevé de 10 matchs (7 min), suite complète (environ 18 min).

## Acceptance criteria

- [ ] Constantes validées avant le code ; rayon des attributs conforme à la carte
- [ ] Scène : centreur dans la zone, coureur en attente hors de la surface vers le point de penalty : il compte comme cible ; coéquipier immobile hors de la surface : non
- [ ] Série : centres par équipe revenus au moins au niveau du `31c` (3,89), centres réussis et buts sur centre relevés
- [ ] Déterminisme à graine fixée ; suite complète au compte attendu ; durée réelle relevée

## Comments
