# L120: Hauteur de ligne continue (P2, conditionnel)

**Origine :** `L112` (P2 : la hauteur de ligne fait 35 % des sauts de cible), `L115` (après P4, seulement si les sauts restent visibles : une loi de retour proportionnelle à l'écart filtre déjà les petits sauts).

**Constat :** le terme de pression (± `PRESSURE_STEP_M`, 5 m) retombe à 0 pendant chaque passe (`bloc.py:562-565`, 24 % des sauts de ligne) ; le plafond de l'attaquant le plus avancé saute d'un attaquant à l'autre (`:567-581`, 33 %).

**What to build :** d'abord une mesure après `L119` (sauts de ligne de plus de 0,5 m en un pas, et leur effet visible : retournements des défenseurs). Si le défaut reste visible : terme de pression gardé pendant la passe (porteur précédent, comme `pass_anchor` du `L113`) ; plafond qui suit la perception avec le retard de ligne déjà dérivé de Teamwork (`L114`). Sans constante nouvelle. Sinon : clos sans code.

**Blocked by :** `L119`. **Bloque :** `L119b` (smoke test, s'il est déclenché ; plus de dépendance dure sur `L105` : roadmap « portes » du 10/12/2026, s'il est déclenché il passe avant le `L105`).

**Recalage après le `L116` (point 0 de la roadmap, 10/12/2026)** : sauts de place dus à la hauteur de ligne inchangés en valeur (se replacer 6,88 → 6,87 ; se replier 1,07 → 1,07 par minute), mais leur part monte (23,1 → 26,6 % et 3,6 → 4,2 %) puisque les sauts dus au tirage ont presque disparu : la hauteur de ligne est désormais la première cause de saut de place. La mesure après `L119` reste le déclencheur.

**Status:** livré (11/12/2026), validé expert + QC (clos sans correction, sonde et diagnostic ; clôture allégée, aucun fichier de `v2engine/`)

## Mesure après le `L119` (11/12/2026, 100 matchs, PC, `scripts/sonde_hauteur_ligne.py`, moteur inchangé)

Sonde nouvelle : la hauteur de ligne sans ballon est décomposée après chaque `Bloc.update` avec les termes du moteur (ballon, pression, plafond de l'attaquant le plus avancé perçu) ; décomposition vérifiée contre la ligne du moteur : **0 écart** sur 100 matchs. Équipe sans ballon, jeu en cours (`L120-avant-ligne-100.log`) :
- sauts de plus de 0,5 m en un pas : 13,6 % des pas, 81,4 par minute ; ballon 41,7 % (0,66 m en moyenne : la ligne suit une passe, mouvement légitime), pression porteur pressé ou libéré 18,7 % (0,84 m, continu), plafond même attaquant déplacé 15,5 % (1,02 m), **pression à la passe 13,4 % (4,08 m en moyenne)**, plafond qui s'applique ou cesse 8,6 % (2,36 m), autre attaquant 2,2 % (1,9 m) ;
- **sauts francs (plus de 2 m en un pas, 20 m/s) : 14,6 par minute**, dont **pression à la passe 9,48** (65 %), plafond qui s'applique ou cesse 3,46, même attaquant déplacé (rafraîchissement de la perception) 1,12, autre attaquant 0,53 ; ni le ballon ni la pression continue n'en produisent ;
- effet visible : retournements en profondeur des défenseurs de la dernière ligne sans ballon, **6,35 par joueur et par minute**.

Lecture : le défaut reste visible après le `L119`. Sa cause principale est le terme de pression qui retombe à 0 au départ de chaque passe adverse puis revient à la réception (deux sauts d'environ 4 m par passe) ; le changement d'attaquant le plus avancé pèse peu (0,53 par minute).

**Coulissement (réserve du `L119`)** : la place coulisse à 0,39 du déplacement du ballon en largeur, avant comme après le `L119`, et le joueur à 0,25 (`L119-comparaison-suivi.log`) ; le retard est celui du joueur sur sa place, pas celui de la place. La hauteur de ligne (profondeur) n'y touche pas : ce ticket ne relèvera pas le coulissement, contrairement à ce qu'annonçait la clôture du `L119`.

## Correction essayée, puis retirée (11/12/2026, décision du propriétaire)

**Modèle validé** (« GO pour le modèle receveur et ces critères ») : pendant une passe adverse, le terme de pression se lit sur le receveur à son point de réception (`anticipation.receiving_point`, celui de la défense), une fois au départ du ballon ; ballon libre : dernière valeur ; porteur de l'équipe ou remise en jeu : 0. Aucune constante nouvelle. **Critères figés avant le code** : sauts francs (plus de 2 m en un pas) − 30 % au moins (14,6 → au plus 10,2 par minute) ; retournements en profondeur de la dernière ligne pas en hausse ; hors-jeu, appels dans le dos, hauteur du bloc sans ballon et compacité dans le bruit (critères déclarés au comparateur ; le comparateur n'a pas d'indicateur « buts sur appel dans le dos » : buts par match en garde) ; garde de non-dégradation ± 5 % sur les volumes.

Deux versions mesurées (100 matchs, PC, contre `L119-apres-100.json`, même moteur que la base de la sonde) :

| | v1 : receveur relu à chaque pas pendant la passe | v2 : receveur lu au départ, tenu jusqu'à la réception (modèle validé) |
|---|---|---|
| Sauts francs (14,6 / min) | 10,1 (− 31 %) | 12,2 (− 16 %), critère manqué |
| Sauts de plus de 0,5 m (81,4 / min) | 97,9 (en hausse) | 81,5 |
| Retournements en profondeur (6,35) | 6,61 (+ 4 %), critère manqué | 6,62 (+ 4 %), critère manqué |
| Hors-jeu, appels dans le dos | dans le bruit | dans le bruit |
| Hauteur du bloc sans ballon | − 0,18 m, dans le bruit | − 0,32 m, significatif |
| Compacité | + 0,10 m, significatif | + 0,08 m, dans le bruit |
| Grosses occasions (156,1 par match) | + 4,5, dans le bruit | + 10,1 (+ 6,5 %), significatif, hors bande |
| Face-à-face du gardien (56,5 par match) | + 3,0, dans le bruit | + 4,3 (+ 7,7 %), significatif, hors bande |
| Buts par match | − 0,15, dans le bruit | − 0,07, dans le bruit |

Relevés : `L120-v1-apres-ligne-100.log`, `L120-v1-comparaison.log` (v1) ; `L120-apres-ligne-100.log`, `L120-comparaison.log` (v2). Les deux versions font aussi baisser la course à reculons des défenseurs (− 31 et − 32 m par joueur et par 90 min) et monter les changements d'orientation course / ballon (environ + 0,3 à + 0,6 par joueur et par minute, significatifs).

**Lecture** :
- v2 (modèle validé) : la lecture du départ n'est plus juste à la réception, les défenseurs ayant bougé pendant le vol ; la ligne saute donc encore à l'arrivée (pression à la passe 9,48 → 7,02 sauts francs par minute seulement). Elle avance la réaction de la ligne au départ de la passe, ce qui va avec plus de face-à-face et de grosses occasions.
- v1 : atteint le critère principal, mais c'est une lecture continue (écart au modèle validé) qui multiplie les petits sauts, et elle échoue sur les retournements et la compacité.
- Retournements + 4 % dans les deux versions : une ligne qui réagit à chaque passe fait se retourner davantage les défenseurs ; le défaut n'est pas seulement le saut de la référence, c'est aussi la façon dont la dernière ligne suit une référence qui bouge à chaque passe.
- « Deux lectures par passe, au départ et à la réception » (v3 demandée par le propriétaire) est le comportement de la v2 : à la réception, le receveur devient porteur et le terme se relit sur lui. Une autre v3 (lecture figée tant que le porteur garde le ballon) supprimerait la réaction au pressing sur le porteur, qui ne produit presque aucun saut franc (0,03 par minute) : hors du modèle et sans gain.

**Décision du propriétaire** (11/12/2026) : « NO GO pour clôturer avec la v1. Ce n'est pas une réserve, c'est un écart au modèle validé (lecture continue au lieu d'une lecture au départ) et elle échoue sur deux critères (retournements +4 %, compacité +0,10 m significatif). On ne les acte pas comme réserves. La v2 respecte le modèle mais manque le critère principal (−16 % au lieu de −30 %) et fait monter les occasions (+6,5 %) et les face-à-face (+7,7 %). Inacceptable. » Puis, la v3 n'existant pas : « GO pour l'option 2 (L120 clos sans correction, sonde + diagnostic). » **Correctif retiré** (`v2engine/bloc.py`, ses deux tests de scène et le changement de graine du test de mi-temps, inutile sans lui) ; le sujet repart à la porte A (`L121`) avec le bloc.
## Estimation

**Réestimation avant la chaîne (10/12/2026, décision du propriétaire)** : **3 h 10** au plus, une seule clôture dans les deux cas : mesure 45 min (sonde et lecture) + correction 1 h 05 (développement 30 min, tests 15, mesures et lecture 20) + clôture 80 ; **2 h 05** si le défaut n'est plus visible après le `L119` (mesure 45 + clôture 80, ticket clos sans correction). Règle : travail + **80 min par clôture** (intégration × 1,5 du registre, environ 30 min, plus la clôture expert + QC, environ 50 min ; réel des `L113` et `L114` : 100 et 65 min). Contrat compris : classification et critère d'arrêt relus, modèle soumis au propriétaire, critères déclarés au comparateur (`--criteres`) avant la série.

Estimation initiale : mesure 30 min ; correction 1 h 30 si elle a lieu. Confiance : moyenne.

## Acceptance criteria

- **Classification** : local (`Bloc.update`).
- **Critère d'arrêt** : hors-jeu ou buts sur appel dans le dos hors bande : arrêt.
- [x] Mesure après `L119` rapportée (sonde nouvelle `scripts/sonde_hauteur_ligne.py`, décomposition vérifiée : 0 écart, test `tests/test_sonde_hauteur_ligne.py`) ; décision du propriétaire : coder (modèle receveur), puis, les deux versions échouant, clore sans correction
- [ ] Si correction : critère recalé avant le code sur les sauts francs (plus de 2 m en un pas) − 30 %, retournements pas en hausse, hors-jeu, appels dans le dos, hauteur et compacité du bloc dans le bruit : **non atteint par les deux versions**, correctif retiré (voir ci-dessus)
- [x] Moteur revenu à l'état du `L119` (`git diff 9256208 -- v2engine` vide) ; suite complète (PC, en parallèle) : **4 412 passés, 5 ignorés** (NLG ; + 1 : test de la sonde)

## Comments

- **11/12/2026, passage 1 (clôture allégée)** : expert **APPROVED** (rapport `L120-expert-1.md`, empreinte `36d5a4e8…`) ; QC **VALIDÉ** (journal, entrée `3953b0e7`) ; décision de clôture **VALIDÉ**.
  - Facultatifs (expert) : A1, branche `hasattr(bloc, "pressure")` de la sonde gardée pour relire les relevés d'essai, à retirer si le sujet est repris autrement à la porte A ; A2, une scène qui vérifie 0 écart de décomposition sur quelques secondes protégerait la sonde d'une évolution de `Bloc.update`.
  - QC, non bloquant : même branche morte, documentée ; diff `v2engine` vide confirmé par la session principale.
  - À relire à la porte A (`L121`, inscrit) : terme de pression qui retombe à la passe (9,48 sauts francs par minute) ; chaque réaction de la ligne à une passe coûte des retournements de la dernière ligne ; avancer la réaction au départ de la passe s'accompagne de plus de grosses occasions et de face-à-face (+ 6,5 % et + 7,7 %).
