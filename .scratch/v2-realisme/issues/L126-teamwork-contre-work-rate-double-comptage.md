# L126: Teamwork contre Work Rate : double comptage ? (diagnostic seul)

**Origine :** réserve A2 de l'expert du `L119` (Teamwork lu dans la distance parcourue : environ + 1,2 km par joueur et par match entre Teamwork 99 et 11 après le `L119`, contre + 1,5 km pour Work Rate) ; non mesurée à la porte A (réserve A2 de l'expert du `L121b`) ; décision du propriétaire du 12/12/2026 : ticket dédié (dette n° 6 du tableau des dettes, `docs/agents/portes.md`).

**Objet :** vérifier s'il s'agit d'un **double comptage** au sens du `L114` et de `docs/CARTE_ATTRIBUTS_V2.md` (un attribut lu par plusieurs couches pour le même effet visible) : la distance parcourue est historiquement l'effet de Work Rate ; depuis le `L119`, Teamwork règle la tolérance d'écart à la place, donc quand le joueur revient, et indirectement combien il court.

**What to build :** mesure seule. Profils Teamwork 99 / 11 et Work Rate 99 / 11 (`bench_series --profil`, `--niveaux`), 100 matchs par profil, PC : distance, course rapide (au-dessus de 19,8 km/h), allure de repli, vitesse de replacement, temps de pressing. Décomposer ce qui est **décision** (Teamwork : quand revenir, quelle tolérance) et **allure** (Work Rate : à quelle vitesse).

**Blocked by :** porte A (`L121b`, verte). **Bloque :** rien avant la porte D ; à placer avant `L80`, idéalement avant la porte D (`L124`).

**Status:** livré (12/12/2026), validé expert + QC

## Estimation

**2 h 40** = travail 2 h (profils et critères déclarés 20 min, lecture des quatre séries 40, décomposition décision / allure 40, rapport 20) + clôture allégée 40 min (mesure seule). Confiance : moyenne. Temps machine à part : environ 50 min (quatre profils de 100 matchs, PC, environ 10 min chacun, plus la base).

## Acceptance criteria

- **Classification** : diagnostic, mesure seule (aucun fichier de `v2engine/`) ; un correctif éventuel est un autre ticket.
- **Critère d'arrêt (sortie)** : **double comptage confirmé** -> ticket correctif dérivé d'un attribut, sans constante nouvelle, proposé au propriétaire ; **effet indirect** (Teamwork décide, Work Rate règle l'allure, sans recouvrement du même effet) -> mise à jour de `docs/CARTE_ATTRIBUTS_V2.md` et clôture. Double comptage confirmé avant la porte D -> la porte D porte une réserve écrite tant que le correctif n'est pas cadré.
- [x] Profils et indicateurs déclarés avant les séries (`--criteres`)
- [x] Quatre profils (Teamwork 99 / 11, Work Rate 99 / 11), 100 matchs chacun, PC
- [x] Décomposition décision / allure par indicateur
- [x] Conclusion et suite (correctif cadré ou carte des attributs mise à jour)

## Comments

- 12/12/2026, **critères déclarés avant les séries** (branche `claude/v2-realisme-diagnostics`, base `main` `63eba6b`, PC) :
  - Séries : `bench_series 100 --profil Teamwork` et `--profil "Work Rate"` (99 contre 11, graines du banc, `--processus 19`) ; sonde hors moteur `.scratch/v2-realisme/mesures/L126-decomposition.py` sur les mêmes 100 matchs par profil (distance par bande de vitesse et par activité de l'intention, temps, départs, vitesse réelle, allure demandée). Un profil contient les deux niveaux (équipe à 99, équipe à 11, affiche jouée deux fois) : deux séries couvrent les « quatre profils » du ticket.
  - Indicateurs lus (déclarés) : km par joueur ; course intense par joueur ; vitesse de repli à 1,5 s ; temps de pressing par match ; distance par bande (marche, trot, course, rapide) ; par activité (se replacer, tenir sa place, repli, presseur, autres) : distance, temps, départs, vitesse réelle, allure demandée.
  - Règle de lecture, fixée avant : la part **décision** de l'écart 99 - 11 de Teamwork est l'écart de temps et de départs par activité ; la part **allure** est l'écart d'allure demandée dans une même activité. **Double comptage confirmé** si, dans une même activité, Teamwork **et** Work Rate font chacun varier l'allure demandée de plus de 5 % entre 99 et 11 (même effet visible, la vitesse de retour, calculé par deux lectures). **Effet indirect** si l'écart de distance de Teamwork vient du temps et des départs, allure demandée dans ± 5 %. Lecture conduite depuis l'effet cumulé sur le joueur (vigilance du `agent-fred/02`), pas depuis la seule lettre de R1.
  - Essai de 2 matchs (Teamwork) : la sonde tourne (87 s) ; se replacer + 1 700 m et + 330 départs au haut ; tenir sa place en possession, allure demandée 0,335 contre 0,219.

- 12/12/2026, **résultat** (PC, 100 matchs par profil, base `main` `63eba6b`, moteur inchangé ; relevés `.scratch/v2-realisme/mesures/L126-*`) :
  - Banc, écart 99 - 11 par joueur et par match : Teamwork km + 1,21 (13,06 contre 11,85), course intense − 7 m (bruit), vitesse de repli à 1,5 s − 0,03 m/s (bruit), temps de pressing − 22 s ; Work Rate km + 1,53, course intense + 630 m, repli + 0,51 m/s, pressing + 126 s.
  - Bandes de vitesse (sonde) : Teamwork + 1 721 m au trot (7,2 à 14,4 km/h), − 460 m de marche, rien au-dessus de 14,4 km/h ; Work Rate + 1 391 m en course (14,4 à 19,8) et + 626 m en rapide, moins de trot et de marche.
  - Décomposition par rôle, Teamwork : le temps passé dans les rôles de retour à sa place ne change pas (sans ballon 2 734 contre 2 707 s ; en possession 1 490 contre 1 491 s), mais l'**allure demandée** y change : + 14 % sans ballon (0,465 contre 0,410), + 47 % en possession (0,347 contre 0,236), soit + 641 m et + 747 m. Work Rate, mêmes rôles : + 10 % et + 33 %. Presseur : Teamwork en décision seulement (− 91 s, − 53 départs, allure dans ± 5 %). Repli : les deux attributs changent l'allure, mais par **un seul calcul**, le contexte déclaré « repli après la perte » (Work Rate 0,7, Teamwork 0,3, R2) : conforme.
  - **Conclusion : double comptage confirmé** (critère déclaré : dans une même activité, Teamwork et Work Rate font chacun varier l'allure demandée de plus de 5 %, par deux lectures séparées). Cause : la loi de retour du `L119` (`cerveau.py`, rôles `replacement` et `tenir sa place`) multiplie l'allure de Work Rate (`replacement_intensity`) par la part de Teamwork (`return_share`). La phrase de la carte « la discipline décidant quand il revient, Work Rate à quelle allure » est démentie : l'effet de Teamwork sur la distance est un effet d'allure, pas de décision. Lu depuis l'effet cumulé sur le joueur : un joueur à 99 dans les deux attributs revient à pleine allure de Work Rate et dès 2 m, un joueur à 11 dans les deux revient à l'allure basse de Work Rate, réduite encore par sa part de Teamwork tant qu'il est à moins de 9 m de sa place : les deux écarts se multiplient.
  - **Suite** (critère d'arrêt) : ticket correctif `L128` créé (retour à sa place : une seule lecture de l'allure ; trois options au propriétaire, aucune constante codée) ; dette n° 6 du tableau des dettes mise à jour (confirmée, réserve de la porte D tant que `L128` n'est pas cadré) ; note ajoutée à `docs/CARTE_ATTRIBUTS_V2.md` (ligne Teamwork).
  - Écart à la méthode déclarée : l'activité « se replacer » ou « tenir sa place » est elle-même classée par la tolérance de Teamwork (`holds_place`), donc la comparaison par action est biaisée pour le profil Teamwork ; la lecture se fait au niveau du rôle (les deux actions regroupées), ce qui garde le critère (même activité, temps égal). Par action, Teamwork montrait + 1 % sans ballon : chiffre non retenu, pour cette raison.
  - Non mesuré : l'effet du double comptage sur le jeu (compacité, couverture) au-delà de la distance ; il relève du `L128`.
- Durée réelle : environ 1 h 50 de travail (sonde 40 min, critères 15, lecture et décomposition 40, rapport et suite 15), hors clôture ; temps machine environ 55 min, dont une série relancée après la fin de session (décomposition Work Rate).

- 12/12/2026, clôture allégée : expert APPROVED_WITH_RESERVATIONS (A1 : ligne `L126` de `docs/PLAN_V2.md` pas à jour, corrigée, ligne `L128` ajoutée ; A2 facultative : allure sans IC95, reportée en critère du `L128` ; à surveiller : rôle garde dans le périmètre du `L128`, ajouté). Réserves acceptées par le propriétaire, consigne générale du 12/12/2026 : « Je valide les avis d'expert automatiquement donc ne me sollicite pas ».

- 12/12/2026, **contrôle qualité BLOQUÉ** (journalisé) : la lecture par rôle mélange deux effets, car l'action « tenir sa place » ou « se replacer » est elle-même choisie selon la tolérance de Teamwork (`holds_place`) ; le + 14 % sans ballon peut n'être qu'un effet de mélange (décision), pas un effet d'allure. Objection retenue.
- 12/12/2026, **complément de méthode, déclaré avant la nouvelle série** : la sonde relève aussi l'allure demandée par tranche de distance à sa place (moins de 1 m, 1 à 2, 2 à 4, 4 à 9, 9 m et plus), dans les deux rôles de retour. Règle : **double comptage confirmé** si, dans au moins une tranche où chaque niveau passe au moins 5 % de son temps de retour, Teamwork **et** Work Rate font chacun varier l'allure demandée de plus de 5 % à distance égale. Sinon, l'écart de Teamwork est un effet de mélange (décision de revenir) : **effet indirect**. Le repli reste hors du critère, comme le disait déjà la règle déclarée (« calculé par deux lectures ») : il passe par un seul calcul, le contexte déclaré « repli après la perte ». Les deux décompositions (Teamwork, Work Rate) sont rejouées sur les mêmes 100 matchs ; les conclusions précédentes sont suspendues jusqu'à cette lecture.
- Sur la preuve d'antériorité demandée par le QC : l'entrée « critères déclarés » cite l'essai de 2 matchs, fait avant les séries ; les relevés de 100 matchs portent les dates de fin 02 h 10 (profil Teamwork), 02 h 34 (profil Work Rate), 02 h 52 (sonde Teamwork) et 08 h 46 (sonde Work Rate, relancée), et la sonde 01 h 43. Les critères n'ont pas été modifiés depuis (diff du ticket contre `63eba6b` : ajouts en fin de Comments seulement, cases cochées). `--criteres` de `bench_series` ne s'applique pas ici : il sert à `--comparer` deux séries, alors que ce ticket lit l'écart haut - bas d'un profil.

- 12/12/2026, **résultat du complément** (PC, mêmes 100 matchs par profil ; relevés `L126-decomp-*-100.{json,log}`, premiers relevés gardés en `-v1`, les lignes communes sont identiques au chiffre près, donc la sonde est déterministe) : allure demandée **à distance égale de sa place**, 99 contre 11.

  | Distance à sa place | Teamwork sans ballon | Teamwork en possession | Work Rate sans ballon | Work Rate en possession |
  |---|---|---|---|---|
  | moins de 1 m | 0,139 / 0,033 (+ 317 %) | 0,130 / 0,028 (+ 363 %) | 0,116 / 0,080 (+ 44 %) | 0,113 / 0,073 (+ 56 %) |
  | 1 à 2 m | 0,369 / 0,087 (+ 325 %) | 0,307 / 0,074 (+ 315 %) | 0,274 / 0,193 (+ 42 %) | 0,239 / 0,176 (+ 36 %) |
  | 2 à 4 m | 0,496 / 0,173 (+ 187 %) | 0,433 / 0,146 (+ 196 %) | 0,429 / 0,307 (+ 40 %) | 0,367 / 0,258 (+ 42 %) |
  | 4 à 9 m | 0,502 / 0,353 (+ 42 %) | 0,433 / 0,278 (+ 56 %) | 0,539 / 0,388 (+ 39 %) | 0,465 / 0,311 (+ 49 %) |
  | 9 m et plus | 0,519 / 0,534 (− 3 %) | 0,433 / 0,431 (0 %) | 0,570 / 0,410 (+ 39 %) | 0,479 / 0,320 (+ 50 %) |

  Chaque niveau passe au moins 5 % de son temps de retour dans chaque tranche. **À distance égale, Teamwork et Work Rate font chacun varier l'allure demandée de plus de 5 %** dans les quatre tranches sous 9 m. Le critère du complément, déclaré avant la série, est rempli : le **double comptage est confirmé**, il ne vient pas d'un effet de mélange. Au-delà de 9 m, la part de Teamwork vaut 1 aux deux niveaux et l'écart disparaît, comme le prévoit `return_share`. Les + 14 % et + 47 % lus par rôle restent des moyennes ; l'effet d'allure à situation égale est plus fort qu'eux (+ 42 % à + 325 %), car un joueur à 99 passe plus de temps près de sa place.

- 12/12/2026, clôture, second passage : expert APPROVED_WITH_RESERVATIONS. Réserve A1 : le suivi citait encore les moyennes par rôle ; corrigé dans `docs/PLAN_V2.md`, `docs/agents/portes.md`, `docs/CARTE_ATTRIBUTS_V2.md` et le `L128`, qui citent maintenant l'écart à distance égale. A2 est facultative : la ligne du plan est gardée, car la clôture aboutit. Le contrôle qualité a rendu VALIDÉ après un premier BLOQUÉ, levé par le complément à distance égale. Le propriétaire a accepté les réserves par sa consigne générale du 12/12/2026 : « Je valide les avis d'expert automatiquement donc ne me sollicite pas ».
