# L54b2a: Dernière ligne, défenseur qui traîne, trous entre voisins, retard sur la place (mesure seule)

**Status:** livré (24/12/2026), validé expert + QC

**Origine :** découpage du `L54b2` (DEC-271, 24/12/2026 ; propriétaire : « Deux tickets (Recommandé) »). Phase 2, avant `L54b2b` ; la phase 3 l'attend.

**En quoi il consiste :** rien ne change dans le jeu. On cherche pourquoi un défenseur traîne derrière ses partenaires et remet l'attaquant en jeu, pourquoi des trous s'ouvrent entre deux voisins, et si nos défenseurs courent trop tard vers leur place quand le ballon approche.

**Dettes portées :** D-87, D-88, D-86 (a) ; cumuls de DEC-255 (Pace et Anticipation) et DEC-262 (Anticipation et Teamwork) ; part « gardé en jeu par son marqueur » (`L53a`, 27,0 % avant le `L163`).

**Troisième ticket sur la hauteur de la ligne** (`L54b1`, `L196`, celui-ci ; DEC-256) : chaque dette en sort avec une cause nommée (terme, mètres, lot, rendez-vous), une clôture (pas un défaut au réel), ou un porteur et un rendez-vous. Pas de quatrième diagnostic sur la hauteur.

## Règles figées avant la série (DEC-271, validées par le propriétaire le 24/12/2026)

Instrument : `scripts/sonde_derniere_ligne.py`, mêmes instants que le `L54b1` (0,5 s, ballon tenu par un joueur de champ adverse, coups de pied arrêtés exclus), quatre défenseurs de métier au moins, tous vus par la caméra au réel. Lecture principale : ballon à 25-40 m, SkillCorner (20 matchs). Moteur : graines 0 à 99. Intervalles à 95 %, tirage des matchs avec remise.

1. **D-87, retard du plus reculé sur la médiane des défenseurs.** Partage exact en mètres entre : place dans la forme, couverture de la profondeur, retard de Teamwork, situation mal perçue, erreur de Positioning, tête tournée (il garde sa cible d'avant), ligne de passe fermée, cible du rôle (par rôle), évitement (ou battu, au sol), course vers la cible (par rôle). Excès = moteur moins réel. **Cause nommée** : terme le plus fort, borne basse de sa part au tiers de l'excès au moins **et** avance sur le suivant excluant 0 (« Un tiers (Recommandé) »). Cible et course d'un même rôle : un seul mécanisme, leurs mètres s'additionnent avant le classement ; un rôle sans nom (« autre ») n'est pas une cause. Sinon : propriétaire, porte 3.
   - Le retard réel n'a pas de partage : il est retiré de la seule place dans la forme. Une ligne à quatre alignée au départ a 0 m de retard de forme, ce terme est donc négatif et **la somme des autres parts dépasse 100 %** : un terme au tiers n'explique pas forcément un tiers de ce qui nous sépare du réel. L'essai de la règle 4 tranche.
   - Rapportés sans décider : ballon à 40-70 m, lignes à quatre et à cinq, indicateur à 3 m du `L54b1`.
2. **D-88, plus grand écart en largeur entre voisins** : même partage, même règle. Rapporté sans décider : trou de plus de 18 m avec un des deux voisins hors de sa place (il presse, marque, couvre).
3. **D-86 (a), retard sur sa place.** Écart signé à la place, en moyenne par défenseur, croisé entre rôle et mouvement de la place (place que lui donne le bloc en défense placée ; stable : moins de 0,5 m/s sur 1 s). La première seconde après une perte ou un arrêt n'a pas d'historique : mouvement « inconnu », rapporté à part, jamais compté dans « descend » (lecture prudente). **Positif** : « il rejoint sa place, elle descend » porte 0,8 m au moins (borne basse, ballon à 25-40 m) **et** nos défenseurs reculent plus lentement que les vrais (« 0,8 m et plus lents (Recommandé) »). **Négatif** : moins de 0,8 m (borne haute), ou pas plus lents : (a) est fermée. **Ambigu** : propriétaire, porte 3.
   - « Plus lentement » : part du recul à 3 s déjà faite (moyenne des parts à 1 s et 2 s), après une avance du ballon de 2 m en 0,5 s et 8 m en 2 s, ballon à 20-45 m ; écart moteur moins réel négatif, intervalle excluant 0, sur les défenseurs de métier de SkillCorner, et de même signe sur les quatre joueurs les plus reculés de Metrica. Strates : avance du ballon (8, 12, 20 m) et hauteur de départ (20, 30, 40 m), poids du réel. Moins de 30 cas, ou moins de la moitié du réel couverte : pas de lecture. Le rythme du ballon, lu de la même façon, est rapporté : s'il diffère, l'écart des défenseurs n'est pas à eux seuls.
4. **Essai à blanc, un seul** (« Oui, un seul essai (Recommandé) »), si la règle 1 nomme un terme qui se coupe proprement : couverture (`DEPTH_DROP_M` à 0), retard de Teamwork (`LINE_LAG_MAX_S` à 0) ou erreur de Positioning à 0. 36 matchs, graines 100 à 135, contre les mêmes matchs du moteur tel quel. **Confirmé** : baisse du retard moyen d'au moins un tiers de l'excès (borne basse). **Non confirmé** : borne haute sous un tiers, aucun lot nommé sur ce terme. Entre les deux : propriétaire. C'est une ablation, jamais une valeur candidate ; rien n'est gardé dans le moteur.
5. **Descriptif** : couvreur dont le retard de Teamwork s'ajoute à la couverture, ou dont la ligne est déjà abaissée par sa vitesse (part, mètres) ; « gardé en jeu par son marqueur » par `mesures/L53a-diag.py` rejoué tel quel (40 matchs), base 27,0 %.

**Si le résultat est négatif** : dettes closes ou datées ci-dessus. **Positif** : lot correcteur nommé dans `docs/DETTES.md`, créé à sa reprise seulement (DEC-108). **Ambigu** : propriétaire, porte 3.

**Puissance** (demi-largeurs lues sur 18 matchs, moyennes non regardées ; `mesures/L54b2a-puissance.log`) : 4 317 instants réels à 25-40 m (20 matchs) ; à 100 matchs, ± 0,09 m au plus par mécanisme, ± 0,013 m sur « rejoint une place qui descend » ; ± 0,26 m sur l'excès du retard et ± 0,43 m sur celui du trou (limités par les 20 matchs réels). Rythme : 1 222 reculs réels de défenseurs de métier (780 avec toute la ligne vue, rapportés à part), ± 2 points ; 211 chez Metrica, ± 3,8 points.

**Limites de l'instrument, dites avant la série** : pour les rôles autres que « se replacer », la cible gardée tête tournée reste comptée dans la cible du rôle (5 à 6 % des cas) ; la ligne abaissée par sa vitesse ne se cumule presque jamais avec la couverture (la couverture exige une ligne pas plus haute que l'attaquant) ; l'essai sans le retard de Teamwork couperait aussi celui de l'équipe qui a le ballon.

**Classification :** mesure seule. **Critère d'arrêt :** règles 1 à 4 ci-dessus.

**Blocked by :** `L54b1`, `L196`. **Bloque :** `L54b2b`, phase 3.

## Estimation

2 h 30 de travail effectif (analyse 30 min, sonde et tests 50 min, lecture 25 min, documentation et clôture 45 min), confiance moyenne. Machine : 100 matchs ≈ 12 min, deux fois 36 matchs ≈ 6 min chacune, `L53a` 40 matchs ≈ 5 min, suite 6 min 30.

## Acceptance criteria

- [x] Partage exact : cibles recalculées à moins de 1 cm de celles du moteur (1 051 326 cibles, 0,0 m), empreintes égales à celles du `L54b1` (100 sur 100)
- [x] D-87 et D-88 : règle 1 et règle 2 appliquées, issue écrite dans `docs/DETTES.md`
- [x] D-86 (a) : règle 3 appliquée, issue écrite dans `docs/DETTES.md`
- [x] Essai à blanc : la règle 4 ne le demande pas (terme nommé : le marquage, qui ne se coupe pas proprement) ; non joué, reporté au lot correcteur
- [x] Deux cumuls et part « gardé en jeu par son marqueur » relevés
- [x] Déterminisme, suite complète, durée réelle relevée

## Décisions de Fred

- DEC-271 (niveau 3, validée par le propriétaire) : découpage et règles.
- DEC-272 (niveau 3, validée par le propriétaire) : causes nommées et rang des corrections. Premier avis de Fred révisé après deux vérifications (largeur tenue par les joueurs et non les places ; retard inchangé quand la ligne descend).

## Comments

**Contrôle de sonde, passage 1 (24/12/2026) : À CORRIGER**, trois points bloquants, corrigés avant toute série.
1. Mouvement de la place rangé « stable » par défaut dans 83 % des cas (place d'il y a une seconde relevée seulement toutes les 0,5 s) : relevée à chaque pas, « inconnu » à part (5 %) ; test ajouté.
2. Cible et course d'un même rôle non additionnées : sommées avant le classement ; tests adaptés.
3. Validation à écrire : ci-dessous.

**Valeurs déjà vues avant la série** (contrôle technique, aucune règle ni seuil changés après elles) : les deux moyennes réelles (retard 1,67 m, plus grand écart 12,5 m, à 25-40 m) ; par le contrôleur, sur deux matchs, « rejoint une place qui descend » 0,75 à 0,91 m avec un historique complet, « marquer » en tête de D-87, la forme en tête de D-88, rythme du recul à - 14 points.

**Validation de la sonde (DEC-185)**
- Neutralité : graines 0 et 3 en 90 min, empreintes et sommes égales à `L54b1-moteur-100.json` (contrôleur).
- Cibles : 189 992 places recalculées sur 18 matchs, écart 0,0 m avec celles du moteur.
- Chiffres de base retrouvés : histogrammes réels égaux à ceux du `L54b1` ; écart moyen à la place 1,41 et 1,82 m sur deux matchs, contre 1,63 m au `L196`.
- Catégories atteintes : descend, monte, stable, inconnu (174 383, 88 490, 48 838, 17 863 relevés).
- Trois cas relus à la main : `mesures/L54b2a-cas-relus.log`.
**Contrôle de sonde, passage 2 (24/12/2026) : SÉRIE POSSIBLE.** Une ligne d'affichage (indicateur à 3 m) corrigée et testée avant le lancement. Valeur vue de plus : 0,73 m sur la graine 0.

## Résultats (24/12/2026, PC)

100 matchs (graines 0 à 99), joués deux fois : empreintes, sommes, partage et rythme identiques. Relevés : `mesures/L54b2a-lecture.log`, `L54b2a-ecartements.log`, `L54b2a-L53a-40.log`, `L54b2a-relecture-L196.log`.

1. **D-87, cause nommée : le marqueur.** Ballon à 25-40 m, le plus reculé est 3,58 m derrière la médiane contre 1,67 m au réel, excès 1,91 m [1,75 ; 2,07]. « Marquer » porte 1,18 m, 61,8 % [57,4 ; 67,0], avance sur le suivant 0,62 m [0,55 ; 0,70] ; presque tout vient du point visé (+ 1,30), pas de la course (- 0,12). Suivent la course vers la place (0,56), couvrir (0,47), Positioning (0,39), presser (0,32). Recul fixe du couvreur (0,01) et retard de Teamwork (0,03), candidats de départ : écartés.
2. **D-88, cause nommée : l'écart entre les places.** 14,71 m contre 12,46 m, excès 2,24 m [1,89 ; 2,60] ; place dans la forme 1,47 m, 65,7 % [56,9 ; 72,2], avance 1,04 m [0,64 ; 1,42].
3. **D-86 (a), négatif : fermée.** « Il rejoint sa place, elle descend » porte 0,75 m [0,74 ; 0,77] sur 1,60 m d'écart : borne haute sous 0,8 m, à 3 cm près. Nos défenseurs sont bien plus lents que les vrais (part du recul faite à 1 et 2 s : 35,6 % contre 45,4 %, - 9,8 points [- 10,8 ; - 8,7] ; Metrica - 10,5), mais la règle exigeait les deux. Le rythme du ballon diffère aussi (66,4 % contre 58,1 %, + 8,3 points [7,4 ; 9,1] : notre ballon avance plus tôt) : l'écart des défenseurs n'est pas à eux seuls. Mouvement « inconnu », rapporté à part : 2,2 % des relevés, - 0,01 m [- 0,011 ; - 0,006] ; le compter ne changerait rien (`mesures/L54b2a-inconnu.log`).
4. **Essai à blanc** : non joué, le marquage ne se coupe pas proprement (règle 4).
5. **Descriptif** : couvreur dont le retard de Teamwork s'ajoute à la couverture, 26,3 % de ses instants, 4,9 m de recul ; Pace, jamais (0,0 %). « Gardé en jeu par son marqueur » : 29,1 % des cas (530), contre 27,0 % ; la sonde de hauteur dont dépend ce relevé a changé au `L196`, l'écart ne se lit donc pas comme une hausse.

**Ajouté après la série, sans décider** (la série a été rejouée en entier avec ce relevé)
- Après une avance du ballon, en 3 s et à strates égales, nos défenseurs reculent de 3,2 m pour 15,9 m de ballon, les vrais de 8,7 m pour 18,4 m. En moyennes brutes du moteur (autre calcul, à ne pas comparer au réel) : ballon 14,5 m, place 4,2 m, joueurs 3,5 m. L'essentiel du manque est dans la place : D-86 (b), `L27`.
- Écarts par paire de postes, ballon à 25-40 m, joueurs contre joueurs, deux centraux (moteur : 18 matchs de 45 min, sans intervalle) : centraux 11,0 m contre 8,6, central-latéral 8,6 contre 9,3, largeur 27,5 contre 27,2. Cette moyenne cache deux écarts contraires : ballon dans l'axe, toute la ligne est trop large (28,1 m contre 23,0 ; centraux 9,2 contre 6,9, central-latéral 9,4 contre 8,0) ; hors de l'axe, centraux trop écartés (12,7 contre 8,9), latéraux trop près (7,9 contre 9,6 ; valeurs hors de l'axe obtenues par soustraction des lignes « tout » et « axe » de `L54b2a-ecartements.log`).
- Ligne 0,71 m plus basse (essai du `L196`) : retard 3,59 m contre 3,58, baisse - 0,01 m [- 0,07 ; 0,06]. Le lien entre D-87 et la hauteur n'est pas confirmé.

**Limites** : une source réelle avec les postes (SkillCorner, 20 matchs) ; le retard réel n'est pas partagé, les autres parts dépassent donc 100 % ensemble ; positions inchangées, l'effet d'une correction en jeu reste à éprouver.

**Suites (DEC-272, propriétaire, 24/12/2026 : « Avant le gardien (Recommandé) », deux fois)** : lot « écart entre centraux sans ballon » (D-88), puis lot « cible du marqueur » (D-87), créés à leur reprise après le `L54b2b`, avant la phase 3.

**Clôture, passage 1 (24/12/2026)**
- Expert : `APPROVED_WITH_RESERVATIONS`. A1 (FOND, cause de D-88 trop affirmée, largeur juste en moyenne seulement) : **acceptée par le propriétaire le 24/12/2026, « Accepter la réserve (Recommandé) »** ; dette D-88 et DEC-272 précisées, lectures séparées exigées à l'essai du lot. A2 (rythme du ballon), A3 (mouvement « inconnu »), A4 (deux calculs du recul), A5 (scripts des relevés archivés à côté d'eux) : corrigées.
- Contrôle qualité : `REFUSÉ`, sans erreur trouvée dans les calculs de la série. `comparer` refuse maintenant de conclure sans excès établi avant ; tests ajoutés sur les trois ablations, le sens du mouvement, l'écart à la place, les termes de couverture et de Teamwork, la ligne abaissée, la lecture du rythme. Relevé de la série inchangé après ces corrections.

**Clôture, passage 2 (24/12/2026)** : contrôle qualité `VALIDÉ` ; expert `APPROVED_WITH_RESERVATIONS`, A1 à A4 levées, A6 (RÉDACTION : retard de l'essai du `L196` publié 0,25 m trop haut, baisse inchangée) corrigée, A7 et A8 (facultatives) faites. **Passage 3** : expert `APPROVED`, aucune réserve.

**Tests** : 41 dans `tests/test_sonde_derniere_ligne.py` ; suite complète 4 898 passés, 5 ignorés (NLG) (PC).

**Durée réelle** : environ 1 h 45 pour 2 h 30 estimées (- 30 %) : lecteurs du `L54b1` réutilisés, pas d'essai à blanc. Machine : environ 50 min (deux séries de 100 matchs, `L53a`, pilote, suite).
