# L202: Ligne défensive alignée (piège du hors-jeu)

**Status:** à faire, en tête de la phase 4 (après la porte 3, `L106`)

**Origine :** constat du propriétaire à l'écran, 28/12/2026 : « j'ai aussi vu que l'alignement défensif pour le piège du hors jeu était encore très loin d'être réglé avec des défenseurs qui restent 2-3 mètres derrière la ligne et qui remettent tous les attaquants adverses en jeu ». Dette D-87.

**Dérogations du propriétaire (28/12/2026, « oui, l'alignement en tête de phase 4 », DEC-320), pour ce seul ticket :** quatrième ticket sur D-87 (limite de la DEC-256, après `L54b1`, `L54b2a` et `L198`) ; premier rang de la phase 4, avant le `L45`.

**À l'écran :** les défenseurs montent et descendent ensemble ; un défenseur seul ne remet plus aussi souvent toute l'attaque adverse en jeu.

**Point de départ (ballon à 25-40 m du but, `L54b1`, `L54b2a`, `L198`) :** un défenseur à plus de 3 m derrière la médiane 50,0 % du temps contre 13,0 % au réel ; retard moyen du plus reculé 3,58 m contre 1,67 ; passes avec un attaquant gardé en jeu par le plus reculé seul 26,7 % contre 17,3. Le plus reculé rejoint sa place dans 41 % des instants, marque dans 30 %, couvre dans 15 % : corriger un seul de ces rôles ne rend jamais les 0,80 m exigés.

**Hypothèse (à vérifier, écrite avant tout lancement) :** le défaut n'est pas dans un rôle mais dans l'absence de réglage commun : chaque défenseur court vers sa propre cible (sa place, son attaquant, sa couverture), à son rythme, sans lire la profondeur de ses voisins. Un vrai défenseur règle sa profondeur sur celui qui commande la ligne et la quitte pour une raison nommée (suivre une course, sortir presser, couvrir).

**Diagnostic avant tout code moteur (issues écrites avant) :**
1. Base remesurée sur le moteur d'après la porte 3, mêmes sondes (`scripts.sonde_marqueur`, `L54b2a`), en séparant les instants où le plus reculé a une raison de l'être et ceux où il n'en a pas.
2. Gain au plus si les défenseurs sans raison se réglaient sur leurs voisins, tous rôles ensemble, à positions inchangées puis en essai hors du dépôt.
   - **Positif** (seuils à proposer au propriétaire au lancement ; repère : 0,80 m du `L198`) : loi de ligne commune, conçue avec Fred ; attributs candidats à trancher par la carte (Positioning, Teamwork, Concentration, Leadership), sans double comptage.
   - **Négatif** : la hauteur de la ligne ou la place des attaquants est en cause ; retour au propriétaire, D-87 avec D-86 (b) au `L27`.
   - **Ambigu** : une seule extension de la série, puis propriétaire.

**Interdits :** marqueur borné à la ligne, marge, position forcée, réglage par poste (DEC-272) ; régler le nombre de hors-jeu.
**À ne pas perdre :** attaquants lâchés dans le dos (D-73), face-à-face, buts et tirs en témoins ; hors-jeu entre 3 et 5 par match ; `defense.DANGER_M` sans source, jamais corrigé seul.

**Classification :** systémique. **Critère d'arrêt :** diagnostic négatif, ou critère d'essai manqué : aucun code, retour au propriétaire.

**Blocked by :** `L106`. **Bloque :** rien (l'essai de D-86 (b) au `L27` se lit après lui).

## Estimation

Analyse 45 min, développement 1 h 15, tests 40 min, intégration et vérifications 50 min : **3 h 30**. Confiance : faible (loi non choisie). Machine à part : séries sur GitHub, environ 1 h 30 chacune.

## Comments
