# L203: Contrôle court de la ligne 2 (allers-retours de rôle)

**Status:** livré (28/12/2026), validé expert + QC

**Origine :** porte 3 rouge (`L106`), dette D-126, DEC-325. Propriétaire, 28/12/2026 : « Oui, fais le contrôle court puis ouvre la phase 4 ».

**Le défaut :** quand l'équipe presse, un défenseur prend un receveur, le lâche, puis le reprend en moins de 2 s, 8 % plus souvent qu'avant la phase 3. Le `L164c2` (un joueur lancé dans le mauvais sens met plus de temps à revenir) est désigné : + 10,1 % à lui seul.

**La question :** quel calcul fait monter ces allers-retours, et l'endroit où l'on attend le receveur d'une passe est-il devenu moins juste ?

**Classification :** mesure seule, aucun code moteur. Phase 3 (règle 2), suite de la porte 3.

**Critère d'arrêt :** un seul contrôle, sans extension ; un seul correctif, seulement si l'issue est positive (DEC-325).

**Blocked by :** `L106` (livré).

## Hypothèse

Pendant une passe, le pressing se règle autour du point de réception : les receveurs à 15 m ou moins de ce point sont suivis. Depuis le `L164c2`, ce point bougerait davantage, donc des receveurs entreraient et sortiraient des 15 m.

## Mesure (écrite avant la série)

Moteur `6d52f4a0` (`L164c2`), cloud, graines 0 à 99, 90 minutes. Outils : `l203_lecteurs.py` (l'ancienne loi rendue à un seul groupe de lecteurs, par substitution), `l203_point.py` (les deux points contre le vrai contact), `l203_lire.py` (lecture et règles).

| Série | Matchs | Ce qui garde l'ancienne loi | Sert à |
|---|---|---|---|
| `aucun` | 100 | rien | base de M1, M2 |
| `reception` | 100 | le point de réception (receveur, centre du pressing, bloc de surface, gardien) | M1 |
| `lecteurs` | 100 | les défenseurs qui lisent une passe | M1 |
| `defense` | 100 | le temps d'arrivée des rôles de défense et du ballon libre, sans le gardien | M1 |
| `reste` | 100 | tous les autres (gardien, choix des sauteurs, risque de passe, instrument des grosses occasions) | information |
| `tous` | 4 (graines 0 à 3) | tous | contrôle |

- **M1** : ligne 2 de la porte 3 (allers-retours en 2 s, défense replacement, par minute), même extracteur ; écart apparié avec `aucun`, en part de la référence `d26dc1aa` (2,527). **Désigné** : baisse d'au moins 5 points, intervalle à 95 % sous 0. Plusieurs groupes peuvent l'être ; les effets ne s'additionnent pas forcément.
- **M2** : passes d'un receveur désigné qui est le premier à toucher le ballon, jeu inchangé (`aucun`). À chaque pas du vol, les deux lois donnent leur point sur le même état ; **erreur** = distance à la place du ballon au vrai contact, moyenne des pas de la passe, puis des passes du match. **Moins juste** : erreur de la nouvelle loi au-dessus de celle de l'ancienne, intervalle à 95 % au-dessus de 0. La moyenne des pas, et non le départ, car le receveur et le pressing relisent ce point à chaque pas : c'est ce point relu qui fait entrer ou sortir un receveur des 15 m. « Moins juste » veut donc dire **en moyenne sur le vol**, pas à chaque instant.
- **Tranches de M2, sans seuil** : dernière demi-seconde avant le contact, et avant elle.
- **Biais connu de M2** : le receveur court vers le point de la nouvelle loi, ce qui l'avantage ; un « moins juste » résiste à ce biais. La même mesure dans `reception` (receveur guidé par l'ancienne loi) est donnée à côté, sans décider.
- **Information, sans seuil** : erreur au départ, chemin et sauts du point pendant la passe, partenaires qui entrent ou sortent des 15 m.
- **Validité, sinon série refusée** : `aucun` identique aux 100 matchs du `L164c2` joués à la porte 3 ; `tous` identique à `d26dc1aa` (aucun lecteur oublié) ; chaque substitution change au moins un match.

**Issues :**
- **Positive** (point de réception désigné **et** moins juste) : correctif de ce point, à la cause, dans un ticket à part (code moteur, classification systémique), puis parties A, B, D, G1 et G2 de la porte 3 rejouées.
- **Négative ou ambiguë** : aucun correctif ; D-126 reste au lot « aller au bout de sa course », sans série de plus.
- Dans les deux cas la phase 4 s'ouvre ensuite, par la dérogation de la DEC-325.

**Interdits (DEC-325) :** l'ancienne loi gardée pour un seul lecteur dans le jeu, une marge sur les 15 m, une durée minimale de rôle.

**Puissance (calculée avant l'envoi ; `L203-outils-controle.log`) :**
- M1 : erreur type ± 0,98 point, lue sur les 100 paires `d26dc1aa` / `L164c2` de la porte 3. Un groupe qui porte 5 points n'est désigné qu'une fois sur deux ; à 6,6 points, 95 fois sur 100 ; sous 3,4 points, 5 fois sur 100 au plus. Un « non désigné » entre 3 et 5 points ne prouve donc pas l'absence d'effet.
- M2 : au pilote (4 matchs entiers, 4 489 passes reçues), 0,64 m contre 0,49 m, écart + 0,146 m, écart type par match 0,011 m, soit ± 0,002 m à 100 matchs. M2 est donc presque certain de sortir « moins juste » : il détecterait un écart sans portée. **M1 décide en pratique** ; la taille de l'écart de M2 est rapportée avec lui.

**Déjà vu avant la série :** deux essais de 6 minutes de jeu (graines 0 et 1) et le pilote de 4 matchs (graines 300 à 303), qui servaient à vérifier l'outil et à calculer la puissance ; l'erreur moyenne de la nouvelle loi y est la plus forte, mais **le sens change selon le moment** : au départ de la passe la nouvelle loi est plus juste (0,58 m contre 0,85), avant la dernière demi-seconde aussi (0,42 contre 0,50), et toute la perte est dans la dernière demi-seconde (0,92 contre 0,43). Un « moins juste » désignerait donc la fin de la passe, et un correctif ne toucherait pas à la justesse du début. Les règles viennent du contrôle écrit au `L106` (« Contrôle à écrire à sa reprise »), que la DEC-325 a fait valider ; seule la définition de l'erreur (moyenne des pas) a été précisée, dans la sonde, avant le premier essai.

## Estimation

100 min de travail (analyse 20, développement 30, tests 15, vérifications et clôture 35), confiance moyenne ; hypothèse : issue sans correctif. Machine, à part : série de 504 matchs sur GitHub, environ 1 h ; suite complète 25 min.

## Résultat (28/12/2026, cloud, 504 matchs ; `L203-controle.log` ; valeurs par match : `L203-ligne2.json`, `L203-aucun-point.json`, `L203-reception-point.json`)

**Validité** : `aucun` identique aux 100 matchs de la porte 3 ; `tous` identique à `d26dc1aa` (4 sur 4) ; chaque substitution change les 100 matchs.

| M1, ancienne loi rendue à | Ligne 2, par minute | Écart, en part de la référence (2,527) | Lecture |
|---|---|---|---|
| personne (`L164c2`) | 2,783 | base ; + 10,1 % contre la référence | |
| point de réception | 2,603 | − 7,1 % [− 9,0 ; − 5,2] | **désigné** |
| lecteurs de passe | 2,774 | − 0,4 % [− 2,4 ; + 1,7] | non désigné |
| temps d'arrivée de la défense | 2,734 | − 1,9 % [− 4,0 ; + 0,1] | non désigné |
| tous les autres | 2,802 | + 0,8 % [− 1,0 ; + 2,6] | information |

| M2, jeu inchangé, 112 889 passes reçues | Ancienne loi | Nouvelle loi | Écart |
|---|---|---|---|
| **erreur, moyenne des pas (m)** | 0,49 | 0,63 | + 0,15 [+ 0,14 ; + 0,15] : **moins juste** |
| erreur au départ (m) | 0,86 | 0,59 | − 0,28 |
| erreur avant la dernière demi-seconde (m) | 0,49 | 0,41 | − 0,07 |
| erreur dans la dernière demi-seconde (m) | 0,43 | 0,91 | + 0,48 |
| chemin du point pendant la passe (m) | 1,38 | 3,22 | + 1,83 |
| sauts de plus de 1 m, par passe | 0,09 | 0,46 | + 0,38 |
| partenaires qui passent les 15 m, par passe | 0,71 | 1,05 | + 0,34 |

Receveur guidé par l'ancienne loi (information) : même sens, écarts plus grands (erreur + 0,25 m).

**Issue : positive.** Le point de réception porte l'essentiel de la hausse et il est moins juste ; correctif à la cause au `L204`. La nouvelle loi reste meilleure au début de la passe : la défaire serait une erreur.

**Ce que le contrôle ne prouve pas** : rendre l'ancienne loi au point de réception change aussi la course du receveur, l'attaque de la surface et le gardien ; l'effet par les 15 m du pressing est compatible avec les chiffres (dernière ligne), pas isolé. Il reste + 3,0 % contre la référence, sans groupe désigné.

**Critères** : règles écrites avant la série, contrôle de sonde fait (deux passages), série valide, M1 et M2 lues, issue appliquée. Aucun fichier de `v2engine/` modifié.

**Tests** : `tests/test_l203_lecteurs.py`, 17 ajoutés ; suite complète, cloud, 24 min 19 : 5 456 passés, 0 échoué, 0 ignoré. **À l'écran** : rien, jeu inchangé.

**Temps** : environ 85 min pour 100 estimées (− 15 %) : sonde plus rapide que prévu, deux passages du contrôle de sonde. Machine : série de 504 matchs, 49 min sur GitHub ; suite 24 min, en même temps.

## Comments

- 28/12/2026, contrôle de sonde, passage 1 : À CORRIGER. B1 : la sonde prenait pour un contact l'appel de `_received_as` qui nomme l'origine d'un danger, ballon en vol (passes amputées, « sans contact » presque doublé) ; corrigé, test ajouté, pilote rejoué. B2 : le sens de M2 change selon le moment de la passe ; écrit ci-dessus, tranches ajoutées, critère confirmé. Facultatifs repris : variante contrôlée dans les six séries, substitution sans effet refusée, nombre de matchs exigé.
- 28/12/2026, contrôle de sonde, passage 2 : SÉRIE POSSIBLE ; série envoyée (`mesure/L203`, 504 matchs). Rappel du contrôleur : un `reception` désigné ne prouve pas à lui seul l'hypothèse des 15 m (il change aussi la course du receveur, l'attaque de la surface et le gardien).
- 28/12/2026, clôture, passage 1 : expert APPROVED_WITH_RESERVATIONS (A1, rédaction : une phrase du `L204` lisait « 0,46 saut par passe » comme « une passe sur deux », corrigée) ; contrôle qualité VALIDÉ, cinq facultatifs (contenu des variantes sans test, repris au `L204`).
- 28/12/2026, clôture, passage 2 : expert APPROVED ; clôture VALIDÉ. Tickets validés sous la délégation du propriétaire (DEC-312).
