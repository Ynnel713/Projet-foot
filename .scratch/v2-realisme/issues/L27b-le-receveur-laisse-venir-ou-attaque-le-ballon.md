# L27b: Le receveur laisse venir le ballon s'il est libre, il l'attaque s'il peut être gêné

**Status:** livré (30/12/2026), validé expert + QC ; règle refusée par le calcul à blanc : aucun code moteur, question close ; phase 4 (attaque, collectif) ; réouverture unique de la venue au ballon (D-137), propriétaire, 30/12/2026 : « Rouvrir une seule fois » (DEC-349) ; forme au titre de sa délégation du 29/12/2026 (DEC-343) ; avant la première moitié du `L48`

**Origine :** servi sur une aile, notre joueur n'y est plus que dans 67 % des cas quand il touche le ballon (réel 97). Au réel, adversaire à 9 m et plus, 13 % des receveurs viennent de plus de 1 m, contre 87 % chez nous. Le `L190c` (garder sa course) a été retiré : il suffisait d'être premier, même de justesse, réceptions serrées 30 → 38 %.

**Ce que verrait le spectateur, si la règle tenait :** un ailier seul reste ouvert et laisse venir le ballon au lieu de rentrer le chercher ; serré, il l'attaque comme aujourd'hui. Les ailes ne se rempliront pas pour autant (D-141).

**Dettes portées :** D-137. Lues sans être closes : D-59, D-135, D-138, D-141, D-142.

**Blocked by :** aucun. **Bloque :** `L48` (première moitié).

## Règle (Fred, niveau 3, DEC-349)

**Quand** : passe au sol vers un joueur de champ, remise en jeu au sol comprise. Gardien, passe en l'air, passe en profondeur et mésentente : inchangés.

Nouveau module `v2engine/rendez_vous.py` (dans `anticipation` ou `reception`, l'import de `possession` serait circulaire). Appel dans la boucle du match, juste avant `defense.update`.

```
au départ de la passe : course = (place, vitesse) du receveur, figée ; ball.meeting = None

à chaque pas, passe concernée en vol :
  relire = meeting absent
           ou le receveur tourne la tête (scanning)
           ou point tenu devenu invalide (can_be_at faux, ou un rival perçu le touche avant)
  # ballon dévié par un contact : meeting = None
  si relire :
    rivaux = memory.perceived_opponents(receveur, adversaires, now_s)     # gardien compris
    vol    = ball_track(ball)
    limite = plus petit first_touch(rival, ball, vol)                      # sans délai ni marge
    premier = first_touch(receveur, ball, vol)
    candidats = [premier] + [(t, P) de vol.points si can_be_at(receveur, P, t, reach_radius_m)]
    garder ceux où t < limite
    si aucun : meeting = None                                              # comme aujourd'hui
    sinon :
      gene(t,P) = max sur rivaux de max(0, 1 - max(0, gap_m(rival,P,t)) / PRESSURE_RADIUS_M)
      choisir par ordre : 1) gene la plus petite
                          2) distance(course.place + course.vitesse*(écoulé+t), P) la plus petite
                          3) t le plus petit                               # égalités à 1e-9
      meeting = (P, instant absolu, est_premier_contact)

receiving_point(receveur, ball) : rend meeting.P s'il existe, sinon le calcul actuel
  -> même point pour receveur, défense, surface, gardien, orientation du corps

allure :
  pas de meeting, ou premier contact : 1,0 (comme aujourd'hui)
  sinon : plus petite part s telle que
          time_to_cover_s(v0 vers P, s*reachable_speed_mps, tau, distance) <= temps restant
          (dichotomie ; aucune ne suffit : 1,0)
```

- **`gap_m`** : `movement._gap_m` rendue publique, même calcul.
- **Aucune constante nouvelle.** `PRESSURE_RADIUS_M` = 5 m est réutilisée (« gêne nulle à 5 m », marquée validée au `v2-cerveau-joueurs/01`). Ce n'est pas un repère réel : je n'ai trouvé que cette mention dans le code.
- **Point tenu** entre deux tours de tête : pas de changement d'avis au dixième de seconde. La menace étant lue au pire (tous courent droit au point), la gêne réelle ne peut qu'être plus faible, à perception juste.
- **Attributs** : Pace et Acceleration comme capacité. Vision et Anticipation entrent par la perception, et règlent aussi sa posture (`receiver_pinned`) : cumul sur la même réception. Le propriétaire l'a accepté pour la règle de la DEC-334 ; à redire au rapport et à lire par tranches.
- **Couche** : remplace la cible du rôle RECEVEUR, aucune couche de plus.

## À la main (Fred, durées du moteur)

Passe de 15 m : départ 11,31 m/s, 1,80 s. Notes 55, joueurs arrêtés au départ, contact à 1 m. Aujourd'hui, contact à 1,14 s, ballon à 10,55 m. L'aile commence à environ 20 m de l'axe.

| Scène | Aujourd'hui | Règle |
|---|---|---|
| **Ailier libre** à 23 m de l'axe, adversaire à 14 m dans la profondeur | reçoit à 19,6 m, **sorti de l'aile** | adversaire encore à 6,6 m : gêne nulle, il attend, reçoit vers 23 m |
| Même ailier, adversaire à 9 m | 19,6 m | vient juste assez : ballon pris vers 20 m à 1,3 s, joueur entre 20 et 21 m |
| **Ailier serré**, défenseur 2 m dans le dos | défenseur à 3,0 m au contact | **inchangé** ; à 1,2 s il n'aurait que 2,25 m |
| **Milieu axial**, un adversaire 8 m derrière, un autre à 5 m du trajet et 7 m du passeur | le plus proche à 2,7 m | **inchangé** ; attendre donne 2,0 m, puis 0,6 |
| Même milieu, seulement l'adversaire à 8 m | vient de 3,4 m | vient de 1 à 2 m (ballon pris vers 12,7 m, 1,45 s) |

Rester entièrement en place demande un adversaire à environ 12,4 m sur le côté.

## Contrat (30/12/2026, avant toute lecture)

**Classification :** systémique (receveur, pressing pendant la passe, gardien, surface). Fusion avec la phase 4.
**Critère d'arrêt :** un point manqué avant le code, pas de code ; un point ou une garde manqué deux fois, retrait. Aucune seconde forme.
**Hypothèse :** nos receveurs libres quittent l'aile parce qu'ils courent au premier contact sans besoin.

**Qui vote au réel.** SkillCorner a servi à choisir : **sans vote**. Metrica 1 et 2 votent : le `L27a` n'y a lu que l'après-réception, jamais la course pendant le vol. Deux matchs seulement, tirage par receveurs, intervalle trop étroit (déclaré).

#### Étape 1, au réel
Passes du `L27a`, sans exiger 1,0 s de possession. Ballon : trajet observé jusqu'à la réception, puis prolongé par `freinage`. Notes à 55.
- **A1 (vote)** : sur les seules passes où la règle change le point, distance entre la place de réception prévue et la vraie, règle − moteur : sous 0 dans chacun des deux matchs, intervalle réuni entièrement sous 0. Puissance estimée : ± 0,15 m, écart de 0,2 m vu 8 fois sur 10 ; à recalculer par le contrôleur avant lecture.
- **Sans vote** : même lecture sur SkillCorner ; venue réelle quand la règle dit « attaquer » contre « attendre ». **Résultat attendu, dit d'avance : aucune différence, ou l'inverse.** Côté, longueur, déplacement vers la touche.

#### Étape 2, à blanc (lue si A1 passe)
36 matchs, graines 12524 à 12559 (vérifier qu'elles sont neuves), GitHub, moteur inchangé. `sonde_receveur_a_blanc` étendue : le presseur affecté au receveur court vers le point de **chaque** rejeu à son allure de pressing ; les autres gardent leur course relevée. C'est l'absence de cette réaction qui avait trompé le `L190c` (28 → 26 % prévu, 30 → 38 % obtenu).

- **Validité** : témoin à 5 % près du match ; aile à la réception 0,675 ± 0,02 ; **la règle du `L190c` rejouée sur ce banc doit redonner au moins + 4 points de réceptions serrées** (moitié de la hausse connue). Sinon, instrument corrigé une seule fois, mêmes graines, règle et seuils intacts ; second échec : pas de code.

| | Mesure | Refus si | Puissance estimée |
|---|---|---|---|
| B1 | servi sur une aile au départ, encore sur l'aile à la réception (0,675 ; réel 0,972) | moins de **0,823** au point (mi-chemin) | ± 0,016 |
| B2 | réceptions avec un adversaire à 3 m ou moins | hausse établie | ± 0,5 point |
| B3 | adversaire à portée du ballon avant lui (4 %) | hausse établie | ± 0,3 point |

**Sans vote** : part des passes changées, venue vers le passeur, durée du vol, tranches de Vision et d'Anticipation, sortie de l'aile en fin de contrôle avec la cible actuelle et avec la course du `L27a`.

#### Étape 3, code et série
Graines 0 à 99 ; manqué ou alerte rejoué sur 100 à 199 ; manqué puis tenu vaut tenu, les deux chiffres donnés.

| | Critère | Tenu si | Puissance (100 matchs) |
|---|---|---|---|
| S1 | aile à la réception | 0,823 au moins, hausse établie | ± 0,01 (estimé) |
| S2 | réceptions serrées ; réceptions libres par passe tentée | pas de hausse établie ; pas de baisse établie | ± 0,5 point ; ± 0,8 % |
| S3 | encore sur l'aile quand il rend le ballon (0,454 ; réel 0,879) | hausse établie | ± 0,01 (estimé) |
| G1 | passes perdues, interceptions comprises | dans max(5 % ; 1,96 SE) | ± 2,4 % |
| G2 | contrôles ratés du receveur visé | même bande | ± 3,6 % |
| G3 | batterie, 12 lignes | aucune alerte confirmée | bandes de 5 % ; tirs après perte 9 à 11 % ; hors-jeu 12 à 13 % |
| G4 | ligne 2 de la porte 3 | + 5 % au plus contre 2,493, puis 2,533 | ± 1,7 % |
| G5 | effet écran, deux indicateurs | aucun « dégradé » confirmé | ± 45 m pour une bande de 75 ; ± 0,5 point pour 1,0 |
| G6 | dettes, « 99 contre 11 », suite complète | tenus | |

**Témoins** : buts, tirs, face-à-face, durée du vol, vitesse au contrôle, D-59, D-135, D-141, tranches de Vision et d'Anticipation.

**Tests** : les cinq scènes ci-dessus ; gêne prévue jamais au-dessus de celle du premier contact ; point tenu entre deux tours de tête ; relecture si invalide ou dévié ; allure qui arrive à l'heure depuis l'arrêt ; gardien, passe haute et profondeur identiques à aujourd'hui ; même point pour tous les lecteurs ; déterminisme.

**Précisions de mise en place, étape 1 (30/12/2026, avant toute lecture)** : `scripts/sonde_venue_au_ballon.py`, qui joue exactement la règle. Passes « où la règle change le point » : à un pas au moins, elle choisit autre chose que le premier contact. Point tenu tant qu'il reste valable (les vrais tours de tête ne sont pas connus) ; adversaires vus à leur vraie place ; ballon prolongé à sa vitesse moyenne de 0,3 à 0,1 s avant la réception. Le vrai départ et la vraie réception sont ceux des étiquettes. **Puissance recalculée** (`puissance`, sans lire d'écart) : 614 et 739 passes, 26 et 23 receveurs ; demi-intervalle réuni 0,23 m (Fred estimait 0,15) : un écart de 0,32 m environ est vu 8 fois sur 10 ; un effet de 0,2 m, celui qu'il visait, serait le plus souvent manqué.

**Amendement (30/12/2026, avant toute lecture ; contrôle de sonde : `À CORRIGER`, un point, corrigé, puis lecture autorisée)** : (1) les passes qui suivent une touche ou un corner votaient (66 lignes) ; écartées. (2) **Ce que A1 prouve** : le vrai trajet passe par la vraie réception, donc toute règle qui prend le ballon plus tard s'en rapproche ; A1 dit « le premier contact est trop tôt », pas « libre il attend, gêné il attaque ». La règle du `L190c` pourrait aussi le passer. Seuls B1, B2 et B3 jugent la gêne. (3) Ballon Metrica lissé, vitesse presque constante ; ballons en l'air sans étiquette restés dans le vote. (4) Les adversaires ont réagi au vrai point, pas à la règle.

## Étape 1 : résultat (30/12/2026, `mesures/L27b-reel.log`) : A1 tenu

| Écart à la vraie place de réception | Premier contact | Règle | Écart |
|---|---|---|---|
| Metrica 1 (614 passes) | 3,27 m | 1,84 | − 1,43 [− 1,68 ; − 1,16] |
| Metrica 2 (739) | 3,06 m | 1,73 | − 1,33 [− 1,71 ; − 0,97] |
| Réunis (1 353) | 3,16 m | 1,78 | − 1,38 [− 1,62 ; − 1,16] |
| SkillCorner, sans vote (7 447) | 2,55 m | 1,50 | − 1,05 [− 1,13 ; − 0,98] |

- Limite, dite avant lecture : cela montre que le premier contact est trop tôt, pas que la gêne règle la venue.
- Sans vote, comme annoncé : quand la règle « attaque », le vrai receveur ne vient presque pas (− 0,07 m), à peine plus que quand elle « attend » (− 0,38 et − 0,20 m) : dans le sens de la règle, mais l'écart est faible et sans intervalle. La branche « attaquer » n'est pas copiée du réel.
- **Fait nouveau** : sur les vraies passes, le premier contact garde déjà 93 à 94 % des joueurs sur l'aile (vrai 97 %), contre 67 % dans nos matchs. Aller au premier contact n'explique donc pas seul la sortie de l'aile chez nous ; la vitesse du ballon (D-138) ou la place de départ peuvent compter. À lire avec B1.

**Précisions de mise en place, étape 2 (30/12/2026, avant toute lecture de la règle)** : `VenueProbe`, même sonde. Le presseur affecté au receveur garde sa course relevée, corrigée de ce que change le point de **chaque** rejeu (deux doubles, l'un vers sa cible du match, l'autre vers la même cible déplacée comme le point, à son allure de pressing) ; les autres gardent leur course relevée. Validité : témoin, réceptions serrées à 5 % près (en part) de celles du match. Une passe n'est lue que si les trois rejeux touchent le ballon ; les autres sont comptées à part. « Coupée » : un adversaire à portée du ballon avant le receveur. Aile : plus loin de l'axe que la limite des couloirs extérieurs. **Essai hors série** (graines 12100 à 12103, 3 950 passes, valeurs de la règle non lues) : un premier presseur simulé partait d'une loi simplifiée et serrait trop (témoin 30,9 % contre 29,1 au match) ; corrigé avant la série. Ensuite : témoin 28,2 % contre 29,1, trois passes sur quatre identiques à 2 cm près ; règle du `L190c` 35,6 %, soit + 7,4 points (série réelle + 8) : l'instrument retrouve l'échec connu.

**Amendement de l'étape 2 (30/12/2026, avant la série ; contrôle de sonde : `À CORRIGER`, un point, corrigé, série autorisée ensuite)** : (1) le presseur réagissait un pas trop tard, ce qui minorait la hausse des réceptions serrées ; corrigé, essai rejoué : témoin 28,1 % contre 29,1 au match, `L190c` 35,8 (+ 7,7 points), aile au match 63,0 % contre 63,4 avec la sonde du `L190e` sur les mêmes graines. (2) **Aile à 67,5 ± 2 %** : un instrument sain en sort environ une fois sur douze. Si ce point seul échoue et que le témoin colle au match, la part est recomptée sur les mêmes graines avec la sonde du `L190e` : même valeur à 1 point près, la validité est tenue ; seuil de B1 inchangé. (3) Après la fin du relevé, les adversaires gardent leur vitesse. (4) Le receveur voit aussitôt le déplacement corrigé du presseur : un peu trop bien informé, en faveur de la règle. (5) Les passes interceptées au match sont absentes : le risque d'un vol plus long n'est lu que par B3. (6) Une hausse sous environ 0,5 point (B2) ou 0,3 (B3) passerait inaperçue.

## Étape 2 : résultat (30/12/2026, `mesures/L27b-a-blanc.log`, branche `mesure/l27b-blanc`) : refusée, pas de code

36 matchs, 36 293 passes. Validité tenue : aile au match 67,2 % ; témoin, réceptions serrées 28,1 contre 29,5 ; `L190c` + 8,0 points ; le témoin est à 4,7 % du match pour 5 % admis.

| | Témoin → règle | Écart | |
|---|---|---|---|
| B1, encore sur l'aile à la réception | 66,4 → 77,7 % (82,3 demandés, réel 97,2) | + 11,3 points [+ 10,5 ; + 12,2] | **manqué** : 37 % de l'écart comblé |
| B2, adversaire à 3 m ou moins | 28,1 → 25,7 % | − 2,5 [− 2,7 ; − 2,3] | tenu, en baisse |
| B3, un adversaire à portée du ballon avant lui | 3,8 → 4,2 % | + 0,44 [+ 0,35 ; + 0,53] | **manqué** |

- **À ne pas atténuer** : la règle place mieux le vrai receveur et baisse les réceptions serrées. Elle est refusée parce que deux critères fixés d'avance manquent, pas parce qu'elle ne fait rien. Le seuil « mi-chemin » était un choix de Fred ; seul le propriétaire pourrait le lever. Ni Fred ni Claude ne le recommandent : ce serait changer un critère après lecture.
- **Sans vote** : la règle change le point dans 82 % des passes ; vol 1,26 → 1,40 s ; venue vers le passeur 3,5 → 2,4 m. Après 1,5 s de contrôle, 63 % sont encore sur l'aile, vers le but comme dans la course : la direction du contrôle (`L27a`) reste fermée. Réceptions serrées en baisse dans toutes les tranches de Vision et d'Anticipation.
- **Cause corrigée (DEC-350)** : le même premier contact garde 93 à 94 % des joueurs sur l'aile depuis les vrais départs, 66 % depuis les nôtres ; mais, depuis nos départs et avec nos passes, changer la seule façon de venir (`L190c`) monte à 87 %. Les deux comptent et se mêlent : l'écart ne vient pas de la seule façon de venir ; le départ et le trajet de la passe (place, D-141 ; élan, D-136 ; visée ; vitesse du ballon, D-138) y pèsent aussi, partage non établi (le vrai trajet porte aussi la vraie visée). Porte 4.

## Points à vérifier à l'écran

Aucun : le jeu n'a pas changé.

## Décisions de Fred
- DEC-350 (niveau 3) : arrêt, cause corrigée, suite. Appliquée au titre de la délégation (DEC-343).
- DEC-349 (niveau 3) : règle, contrat, ordre. Appliquée au titre de la délégation (DEC-343) ; la réouverture est du propriétaire. Dit au rapport : la branche « attaquer » répond à sa demande du 29/12/2026 et n'est guère appuyée par le réel ; Vision et Anticipation comptent aussi dans la posture du receveur.

## Estimation

Contrat, sonde et tests 1 h 30 ; lectures réelle et à blanc 40 min ; code et tests 1 h 10 ; série 35 min ; documentation, clôture 45 min. **Total ≈ 4 h 40** (≈ 2 h 45 si refus avant le code), confiance faible ; gardé en un ticket : arrêts prévus entre les étapes, pas de ticket de mesure seule (DEC-340). Machine à part : blanc ≈ 20 min, séries ≈ 45 min à 1 h 30, suite complète 38 min.

Durée réelle : environ 1 h 35 de travail effectif contre 4 h 40 (− 66 % ; 2 h 45 prévues si refus avant le code, − 42 % ; approchée, déduite de l'horloge). Écart : refus avant le code, sonde bâtie sur celle du `L190c`. Machine à part : trois essais de 4 matchs (6 à 10 min), série GitHub (36 matchs, environ 30 min), suite complète.

## Acceptance criteria

- [x] Contrat daté avant toute lecture ; contrôle de sonde avant chaque lecture
- [x] A1, puis calcul à blanc ; code seulement si tous les points passent
- [x] Sans objet, pas de code : série, gardes, retrait si un point est manqué deux fois
- [x] Tests, suite complète, tableau des tickets restants

## Comments

- 30/12/2026, Claude : créé après la réponse du propriétaire.
- 30/12/2026, Claude : la sonde importe `movement._gap_m` (privé, ticket 19) pour ne pas copier le calcul du moteur ; la rendre publique aurait touché `v2engine/`, exclu d'une mesure seule.
- 30/12/2026, clôture, passage 1 : expert `APPROVED_WITH_RESERVATIONS`. A1 (FOND) : cause rectifiée trop affirmée (« surtout avant la passe »), 87 % du `L190c` omis, visée oubliée ; acceptée au titre de la délégation du propriétaire du 29/12/2026 (DEC-343 : « Je valide toutes les recommandations des experts donc ne me sollicite pas ») et corrigée partout. A2 (RÉDACTION) : sens d'une phrase inversé, corrigé. A3 et A4 facultatives : import privé à rendre public au prochain ticket qui touche `movement.py` ; marge du témoin notée. Contrôle qualité `REFUSÉ` (dosage de l'allure et trois scènes mal testés) : tests ajoutés et éprouvés, chiffres inchangés ; milieu axial avec un seul adversaire : il vient de 2,5 m contre 3,1 aujourd'hui (Fred annonçait 1 à 2).
- 30/12/2026, clôture, passage 2 : contrôle qualité `VALIDÉ`, expert `APPROVED`, clôture `VALIDÉ`.
