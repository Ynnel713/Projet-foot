# L131: Glissade de la place en possession (rôle « tenir sa place ») : amplitude, sauts, vitesse moyenne et pics (mesure seule)

**Origine :** `L129` (12/12/2026). Option (a) retenue par le propriétaire le 12/12/2026 : « a) est la bonne direction : viser la vitesse de glissement de la place, comme le moteur le fait déjà pour le marquage et la couverture » ; « Mais la garde de l'expert est réelle et doit passer avant le code : la place saute à chaque passe » ; « 1. Mesurer comment la place glisse (amplitude, fréquence des sauts, vitesse moyenne vs pics) » ; « 2. Contrôle visuel sur un milieu en possession installée : les à-coups se voient-ils ? Si oui → (a) prioritaire. Si non → (b) redevient acceptable comme dette bornée. » Les relevés existants ne contiennent pas la glissade de la place en possession (lecture des sondes : `sonde_suivi_place.py:120, 153`, défense seulement) ; relevé court de 10 matchs autorisé par le propriétaire le 12/12/2026 (« Oui, 10 matchs »).

**What to build :** mesure seule, **aucune modification du moteur ni des sondes de porte**. Sonde `mesures/L131-glissade.py`, dérivée de la sonde de la porte. Rôle « tenir sa place », camp possession, moteur du `L128` (branche `claude/v2-realisme-L128`), PC, graines 0 à 9. Prépare le contrat du correctif (a), sans le coder, et désigne le moment du contrôle visuel.

**Blocked by :** — **Bloque :** le contrat du correctif (a) ; la décision (a) ou (b) du propriétaire.

**Status:** livré (12/12/2026), validé expert + QC

## Estimation

**2 h** = travail 1 h 20 (sonde 30 min, essai 10, lecture 20, rapport et moment à l'écran 20) + clôture allégée 40 min (mesure seule). Confiance : moyenne. Temps machine à part : environ 5 min (10 matchs) ; essai d'un match, environ 2 min.

## Acceptance criteria

- **Classification** : systémique (prépare le correctif d'une loi lue dans trois rôles) ; mesure seule, sans code moteur.
- **Critère d'arrêt (sortie)** : distribution de la glissade chiffrée par état du ballon, régime de la place classé selon la règle déclarée, moment du contrôle visuel désigné. Pas de correctif : contrat de (a) au propriétaire.
- [x] Méthode et règle de lecture déclarées avant le relevé (essai d'un match documenté)
- [x] Relevé de 10 matchs, PC : vitesse de la place par pas et sur 0,5 s, sauts, changements de sens, pas sans mise à jour de la cible, par état du ballon
- [x] Lecture écrite (régime de la place) et moment du contrôle visuel désigné

## Comments

- 12/12/2026, **méthode et règle de lecture, déclarées avant le relevé** :
  - Pas du match : 0,1 s. À chaque pas où un joueur reste dans le rôle « tenir sa place » en possession (hors porteur), on relève le déplacement de sa cible (sa place, `Bloc.replacement`, erreur de Positioning comprise), donc la vitesse de la place sur 0,1 s. On relève aussi sa vitesse sur 0,5 s, tous les cinq pas.
  - État du ballon au pas : **conduite** (même porteur qu'au pas précédent), **changement de porteur**, **en vol** (passe vers un receveur), **libre**, **arrêté**.
  - Tranches de vitesse de la place sur un pas : 0 (cible inchangée), 0 à 1, 1 à 2, 2 à 4, 4 à 6, 6 à 10, 10 m/s et plus. Est un **saut** un pas à 6 m/s ou plus : la place va alors plus vite qu'un joueur en course soutenue.
  - Relevés par minute de rôle : sauts, taille des sauts (m), part du déplacement total de la place portée par les sauts, changements de sens de plus de 90° entre deux fenêtres de 0,5 s où la place bouge d'au moins 0,25 m, pas sans mise à jour de la cible (intention gardée).
  - Trace pour le contrôle visuel : match 0, milieux (MC, MDC, MOC) dans ce rôle ; on désigne la fenêtre de 20 s qui compte le plus d'arrêts du `L129`, avec la minute, le joueur et la séquence vitesse, écart et glissade.
  - Règle de lecture :
    - **glissement régulier** si les sauts portent moins de 10 % du déplacement total de la place ;
    - **sauts dominants** s'ils en portent 40 % ou plus ;
    - **mixte** entre les deux.
  - Conséquence pour le contrat de (a), sans décision ici : glissement régulier, la vitesse de la place peut être visée telle quelle ; sauts dominants ou mixtes, il faut une vitesse lissée ou bornée, et son choix revient au propriétaire. Les changements de sens servent de référence au critère « pas d'à-coups de direction ».
  - Essai d'un match (PC, graine 0, moteur du `L128`) : empreinte et 3b identiques au `L128-apres-trace-100` (3 116 arrêts) ; régime « mixte » sur ce match (sauts : 14 % du déplacement) ; moment trouvé (milieu, 20 s de match, 7 arrêts). Libellé corrigé avant le relevé : la fenêtre de 20 s est du temps de match (le joueur peut sortir du rôle et y revenir), pas du temps de rôle.
- 12/12/2026, **relevé** (PC, graines 0 à 9, moteur du `L128`, 2,2 min sur 10 processus) : `mesures/L131-glissade-10.json`, lecture `L131-lecture.log`. Contrôle : empreintes et arrêts 3b identiques, match par match, au `L128-apres-trace-100`. 468 min de joueur par match dans ce rôle : 61 % ballon en conduite, 36 % en vol, 3 % au changement de porteur.
  - **Vitesse de la place** (sur 0,5 s) : médiane 1,6 m/s, 90e centile 4,4, 99e 9,2. Ballon en conduite : moyenne 1,7 m/s ; ballon en vol : 3,5 m/s.
  - **Pas à 6 m/s ou plus** : 21 par minute de rôle, 17 % du déplacement de la place. Ballon en vol : 47 par minute, mais 93 % font moins de 1 m en 0,1 s (médiane 0,69 m) : la place **glisse vite** pendant la passe, plus vite qu'un joueur au trot, sans vraie discontinuité. Ballon en conduite : 7 par minute, rares mais grands (90e centile 7,5 m en un pas) : de **vrais sauts**.
  - **Vrais sauts** (1 m ou plus en 0,1 s ; calcul ajouté après le relevé, non déclaré) : 2,8 par minute de rôle, en vol (3,1) comme en conduite (2,7).
  - **Changements de sens** de la place (plus de 90° entre deux fenêtres de 0,5 s) : 12,5 par minute de rôle, 13 % des fenêtres comparées.
  - Cible gardée sans recalcul : 3 % des pas. La cible n'avance donc pas par paliers de décision.
- 12/12/2026, **lecture selon la règle déclarée** : sauts = 17 % du déplacement total de la place, donc régime **mixte** (seuils : moins de 10 %, régulier ; 40 % ou plus, sauts dominants).
  - Conséquence pour le contrat de (a), sans décision ici : la vitesse brute de la place n'est pas visable telle quelle. Pendant une passe, elle dépasse souvent l'allure d'un joueur qui tient sa place (4 à 9 m/s). En conduite, de vrais sauts de plusieurs mètres en un pas surviennent environ trois fois par minute. Et la place change de sens plus de 12 fois par minute. Une vitesse **lissée ou bornée** est nécessaire ; son choix revient au propriétaire (lissage sur une durée, borne par l'allure du joueur, ou les deux). Les changements de sens de la place (12,5 par minute, 13 % des fenêtres) servent de référence au critère « pas d'à-coups de direction » : le joueur ne doit pas changer de sens plus souvent que sa place.
  - La cause des vrais sauts en conduite n'est pas identifiée par ce relevé (erreur de Positioning retirée au sort, hauteur de ligne, changement de phase) : à lire au début du ticket de (a).
- 12/12/2026, **moment du contrôle visuel** : match 0 (AJ Auxerre - AS Monaco, graine 0, moteur du `L128`), **Denis Zakaria (MDC), de 9:27 à 9:47**. Il s'y arrête 7 fois en 20 s de match. Séquence typique : il rejoint sa place à 3,5-3,9 m/s, s'arrête à 0,2-0,5 m d'elle alors qu'elle glisse à 1,6-1,7 m/s, puis repart quand une passe la déplace (`L131-lecture.log`).
- 12/12/2026, **durée réelle** : environ 1 h 15 de travail (sonde 30 min, essai 10, lecture 20, rapport 15) pour 1 h 20 estimées ; machine 4 min.
- 12/12/2026, **clôture allégée** (mesure seule) : expert **APPROVED** (empreinte `5b3a0c57`), contrôle qualité **VALIDÉ** ; clôture journalisée VALIDÉ.
  - Remarques facultatives de l'expert (aucune acceptation requise) : A1, donner la part des sauts match par match (minimum et maximum) au contrat de (a) ; A2, le compte des changements de sens est un peu permissif : 12,5 par minute est un repère pour le critère « pas d'à-coups de direction », pas un seuil exact.
  - Points à surveiller pour (a), selon l'expert : identifier d'abord la cause des sauts en conduite (les lisser sans les expliquer serait une rustine) ; le lissage ou la borne est une constante produit, à soumettre au propriétaire ; critère : le joueur ne change pas de sens plus souvent que sa place.
  - Remarque du QC : git non exécuté par le QC ; empreintes vérifiées sur les matchs 0 et 9.
  - Durée réelle : 1 h 15 de travail + clôture 20 min = 1 h 35, pour 2 h estimées.
- 12/12/2026, **contrôle visuel, fait par Claude sur demande du propriétaire** (« Fais-le toi »), après la clôture et sans code :
  - Match 0 rejoué dans l'application, branche du `L128` : l'API est lancée par un petit module hors dépôt qui fixe la graine du banc (20260923) avant `simulate_match`. Empreinte vérifiée hors ligne avec le chemin de l'API (clubs de l'API, enregistrement tous les 5 pas) : `11a7de1b…`, 0-1, identique au match 0 de la sonde, avec ou sans `PYTHONHASHSEED`. La configuration de lancement temporaire a été retirée ensuite.
  - Méthode : des captures fixes, espacées de 1 à 2 s, ne permettent pas de juger des arrêts de 0,8 s. La position **affichée** du jeton n° 6 de Monaco (Zakaria) a donc été échantillonnée par script en lecture seule, toutes les 56 ms environ, de 9:20 à 9:55 en vitesse ×1 (649 points). C'est ce que voit l'œil, lissage de l'animation compris. Arrêt compté avec la règle de la sonde : sous 0,5 m/s après plus de 1 m/s, sur une vitesse calculée sur 0,25 s.
  - Résultat : **7 arrêts à l'écran en 35 s, dont 6 dans la fenêtre 9:27-9:47** (la sonde en comptait 7 ; l'affichage interpole entre des relevés de 0,5 s). Redépart en 0,2 à 0,6 s, sauf un arrêt complet de 1 s à 9:28. Entre deux arrêts, il court à 2 à 4 m/s.
  - Constat nouveau : chaque arrêt est aussi un **demi-tour**. Dans l'axe du jeu, il va et vient : x = 32 → 46,7 → 41,7 → 45,1 → 39,8 → 50,5 → 49,7 → 59,0 → 54,1 → 57,4 → 53,3 → 62,6 m, soit un demi-tour toutes les 3 à 5 s, sur 3 à 11 m.
  - **Les à-coups se voient** : un milieu qui avance, s'arrête net, repart en arrière, s'arrête, repart en avant, au rythme du ballon. Selon la règle du propriétaire (« Si oui → (a) prioritaire »), l'option (a) devient prioritaire.
  - Limite : c'est une mesure de l'affichage, pas un regard humain ; l'impression visuelle reste au propriétaire s'il veut la confirmer. Point pour le contrat de (a) : ces demi-tours suivent ceux de la place (12,5 par minute de rôle). Viser la vitesse de la place supprimerait les arrêts, mais pas les demi-tours si la vitesse visée n'est pas lissée : c'est le critère « pas d'à-coups de direction ».
