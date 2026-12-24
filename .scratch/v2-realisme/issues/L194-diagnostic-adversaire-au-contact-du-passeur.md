# L194: Adversaire au contact du porteur quand il passe (diagnostic de D-77, mesure seule)

**Status:** livré (23/12/2026), validé expert + QC ; clos sans correction, mesure seule, DEC-247 ; phase 2 (défense), avant la porte 2 (`L54`).

**Origine :** dette D-77 (`L193`, DEC-245) : après un contrôle, l'adversaire le plus proche du passeur est à 1,30 m en médiane contre 3,98 m au réel ; à 3 m ou moins dans 91,2 % des passes contre 36,8 %. Lancé par le propriétaire le 23/12/2026 (« Lance D-77 »).

**Blocked by :** `L193` (livré). **Bloque :** la porte 2 (`L54`).

**Ce que le ticket change à l'écran :** rien. Il dit pourquoi l'adversaire est si près du passeur : déjà là à la réception, porteur qui garde trop longtemps, ou rapprochement trop rapide pendant la garde.

**Classification :** mesure seule (aucun fichier de `v2engine/`) ; la cause, si elle est trouvée, est systémique. Clôture allégée.

## Contrat (écrit avant toute mesure ; hypothèses et seuils de D-77, DEC-245 ; avis de Fred, niveau 2, DEC-246, intégré avant la série)

**Déjà vu (à déclarer) :** les chiffres de D-77 ci-dessus, dont l'écart nul en une touche (4,02 m contre 3,94 m). Aucune distance à la réception ni durée de garde n'a été lue avant d'écrire ces règles. Les 4,02 m en une touche sont presque une distance à la réception (passe 0,1 à 0,2 s après) : indice contre R, connu avant la série. Part en une touche connue : 16,2 % contre 19,2 %. `L194-reel.json` extrait une première fois, non lu, régénéré avec les champs ajoutés ; essai de 2 matchs du moteur : empreintes et comptes lus, aucune distance.

**Unité :** possession individuelle terminée par une passe au pied au sol du jeu courant, après un contrôle (pas en une touche), sans tête ni relance à la main ; même filtre qu'au `L193` des deux côtés (réel : ballon sous 1 m pendant la première seconde). Deux possessions successives du même joueur, sans passe, tir ni dégagement de sa part, sans contact d'un autre joueur (moteur ; invisible dans les données réelles) ni arrêt de jeu entre elles, n'en font qu'une : D0 de la première, T total.

**Grandeurs :** D0, distance de l'adversaire le plus proche à la réception (moteur : premier pas où il est porteur ; réel : `frame_start`) ; T, durée de garde (de la réception à la passe) ; D1, la même distance à la passe. **Indicateur :** P = part des passes avec D1 à 3 m ou moins ; excès E = P moteur − P réel.

**Partage exact de l'excès en trois causes** (moyenne de Shapley sur les six ordres de remplacement, somme exacte) :
- **R, réception** : loi de D0 (classes 0-2, 2-3, 3-4, 4-6, 6-9, 9 m et plus) ;
- **G, garde** : loi de T à D0 égal (classes moins de 0,5 ; 0,5-1 ; 1-1,5 ; 1,5-2,5 ; 2,5-4 ; 4-6 ; 6 s et plus) ;
- **A, rapprochement** : part à 3 m ou moins à D0 et T égaux.
**Cases à moins de 20 passes** (le moteur ne laisse aucune décision avant environ 0,69 s après un contrôle, `possession.reception_delay_s` : ses classes courtes sont vides) : le taux est la part à 3 m ou moins, à l'instant de la classe (0,25 ; 0,75 ; 1,25 ; 2 ; 3,25 ; 5 ; 7 s, relevé du pas de 0,1 s précédent), parmi les possessions contrôlées du même côté et de la même classe de D0 encore en cours, quelle que soit leur fin ; s'il en reste moins de 20, taux de la ligne. L'écart créé par ce remplacement est affiché (« reste ») : R + G + A + reste = E exactement ; **reste au-dessus de 1 point : aucun verdict**. Affichés aussi : part des passes réelles dans une case remplacée du moteur, partage avec le taux de la ligne partout, minimum et maximum de chaque cause sur les six ordres.

**Règle de lecture :** une cause à 50 % ou plus de E, borne basse au-dessus de 30 % (intervalle à 95 %, rééchantillonnage des matchs), dans **tous** les cas : base ; réel décalé de − 2 et + 2 images à la réception, puis à la passe ; bruit gaussien de 1 m par axe sur les positions du moteur ; réel limité aux passes dont l'adversaire le plus proche est réellement détecté aux deux instants ; réel sans les possessions qui suivent un arrêt de jeu. Pour information : ± 5 images à la réception.

| Verdict | Suite |
|---|---|
| R | question pressing de la porte 2 (D-37, D-49) |
| A | D-46 et distance d'arrêt du presseur |
| G | `L11` (durée de garde) |
| aucune à 30 % | dette jugée à la porte 2 |
| meilleure cause entre 30 et 50 %, deux causes à la fois, verdict qui change d'un cas à l'autre, témoin ou condition en désaccord | propriétaire |

**Témoins** (ils ne créent jamais un verdict, ils peuvent seulement le renvoyer au propriétaire) ; la cause retenue doit y rester la plus grande : **T1** passes au sol, une touche comprise ; **T2** toutes les possessions contrôlées, quelle que soit leur fin, D1 pris à la fin, sans filtre de hauteur ; **T3** distance moyenne à la passe plafonnée à 5 m (`PRESSURE_RADIUS_M`), car le seuil de 3 m sature.

**Conditions propres :** **R** : l'excès de D0 à 3 m ou moins parmi toutes les réceptions vaut au moins la moitié de celui des seules passes après contrôle (sinon, c'est la sélection des passes) ; **A** : au moins la moitié de l'excès de rapprochement vient du déplacement du défenseur le plus proche à la passe, suivi depuis la réception (part du défenseur : moyenne des deux ordres de déplacement), pondéré par les cases du moteur ; **G** : temps de réception (`ball.receiving`) et temps après, moteur seul, pour orienter le `L11`.

**Courbes rapportées, sans verdict :** part en une touche et fins de possession par classe de D0 ; part à 3 m ou moins à la réception, 1 s et 2 s après, parmi toutes les possessions encore en cours (perdues comprises), puis à la passe ; seuils de 2 et 5 m ; part du rapprochement due au déplacement du porteur et à celui du défenseur.

**Contrôles :** sonde neutre (empreintes 100 sur 100 égales au `L191`) ; D1 redonne les chiffres du `L193` (91,2 % et 36,8 %, 1,30 m et 3,98 m) ; somme exacte ; quelques possessions relues à la main de chaque côté.

**Critère d'arrêt :** empreintes changées, `L193` non redonné, somme inexacte, reste au-dessus de 1 point : aucun verdict ; pas de seconde version du partage après lecture ; une seule série de 100 matchs (graines 0 à 99, PC) ; aucun essai de correctif.

## Résultats (100 matchs, graines 0 à 99, PC, `L194-analyse-100.log`)

**Contrôles :** empreintes 100 sur 100 égales au `L191` ; 124 832 passes sur 124 832 retrouvées ; `L193` redonné : 91,2 % et 36,8 %, médianes 1,30 m et 3,99 m (3,98 m au `L193` : 35 passes réelles de moins sur 10 011, sans place relevée à la réception, `L194-verifications.log`) ; restes de 0,06 point au plus dans les cas du verdict et les témoins T1 et T2, 0,0007 m pour T3.

**Verdict déclaré : A, rapprochement pendant la garde,** seul dans les huit cas ; E = + 54,4 points [+ 52,1 ; + 56,9].

| Cas | R réception | G garde | A rapprochement |
|---|---|---|---|
| 1. Base | 0,25 [0,23 ; 0,26] | 0,15 [0,14 ; 0,17] | **0,60 [0,58 ; 0,61]** |
| 2. Réception − 2 / + 2 images | 0,27 / 0,22 | 0,11 / 0,21 | **0,62 [0,60 ; 0,63] / 0,56 [0,55 ; 0,58]** |
| 3. Passe − 2 / + 2 images | 0,23 / 0,26 | 0,21 / 0,11 | **0,56 [0,55 ; 0,58] / 0,63 [0,61 ; 0,65]** |
| 4. Bruit de 1 m | 0,31 | 0,15 | **0,54 [0,52 ; 0,56]** |
| 5. Plus proche détecté | 0,25 | 0,16 | **0,59 [0,58 ; 0,61]** |
| 6. Sans les suites d'arrêt | 0,24 | 0,16 | **0,60 [0,58 ; 0,62]** |
| T1 / T2 / T3 (témoins) | 0,25 / 0,23 / 0,24 | 0,16 / 0,09 / 0,15 | 0,59 / 0,67 / 0,62 |

Selon l'ordre de remplacement, A va de 0,43 à 0,82 dans la base (R de 0,08 à 0,39, G de 0,08 à 0,28). 22,3 % des passes réelles tombent dans une case vide ou petite du moteur (le moteur ne passe jamais moins de 0,5 s après un contrôle).

**Condition propre à A : non tenue.** À case égale (99,9 % des passes du moteur), l'excès de rapprochement vient du défenseur pour + 0,08 m et du porteur pour + 0,90 m ; la moitié au moins devait venir du défenseur. Le contrat renvoie donc au propriétaire ; D-77 ne part pas vers D-46 et la distance d'arrêt.

**Autres lectures prévues :** D0 à 3 m ou moins, passes après contrôle : 35,1 % contre 12,3 % au réel ; toutes réceptions : 35,0 % contre 21,0 % (rapport des excès 0,62, condition R tenue, mais R n'est pas la cause retenue). Durée de garde médiane 2,0 s contre 1,5 s ; moteur : 1,5 s de réception, puis 0,1 s. Possessions encore en cours, adversaire à 3 m ou moins : 35,8 % à la réception, 72,5 % à 1 s, 93,1 % à 2 s, contre 16,9 %, 30,3 % et 37,7 % au réel.

**Puissance non déclarée avant la série** (réserve A1 de l'expert) : le contrat ne comparait pas l'effet attendu à l'incertitude. Constaté après coup : demi-largeur de l'intervalle de A d'environ 1,5 à 2 points, pour une borne basse de 0,52 au moins contre 0,30 exigée ; l'issue ne peut pas en dépendre. À déclarer d'avance au `L27`. La condition propre à A est donnée sans intervalle.

## Lectures après coup (sans valeur de verdict, `L194-complements.log`)

- **Le porteur va vers le défenseur.** Adversaire à 4-6 m à la réception : le porteur s'en éloigne (plus de 0,25 m) dans 15 % des passes contre 45 % au réel, et s'en rapproche dans 74 % contre 37 %.
- **Mécanisme lu dans le code :** pendant son temps de réception, le porteur de champ vise le but adverse au pas de contrôle, sans lire l'adversaire (`v2engine/cerveau.py:352-355`). Déjà décrit au ticket `36` (fusionné dans `L27`).
- **Le défenseur n'est pas hors de cause.** Sa moyenne (+ 0,08 m) cache une compensation : excès négatif quand il part de moins de 4 m, positif au-delà. Pour des départs à 4 m et plus, durées non égalisées dans la classe : + 1,24 m (défenseur) et + 1,20 m (porteur) pour une garde de 1 à 1,5 s ; + 0,61 et + 1,29 m de 1,5 à 2,5 s ; − 0,15 et + 1,57 m de 2,5 à 4 s.
- **Non établi :** la part de l'excès née pendant la réception n'est pas mesurée ; la course de réception est l'hypothèse la plus forte, pas une cause prouvée. La corriger ne ramènerait pas 91 % à 37 % : R et G resteraient.
- Dix possessions relues à la main (5 de chaque côté, graine fixe, fin de `L194-complements.log`) : distances, déplacements et sommes conformes aux positions.

**Limites :** A-League, 20 matchs, joueurs hors caméra estimés ; définition exacte de `frame_start` non trouvée (± 2 images sans effet sur le verdict, ± 5 non plus) ; contact d'un autre joueur entre deux touches invisible au réel (31 possessions fusionnées sur 18 678, `L194-verifications.log`) ; coups de pied arrêtés filtrés par le moteur, pas dans l'extraction réelle (cas 6, sans les suites d'arrêt : même verdict, 0,60) ; partage, pas preuve de cause.

**Décisions de Fred :** DEC-246 (niveau 2, contrat, avant la série) ; DEC-247 (niveau 3, issue). **Décision du propriétaire (23/12/2026) :** « Avec le L27 (Recommandé) », contre « Avant la porte 2 ».

**Points à vérifier à l'écran :** aucun, le jeu ne change pas.

## Estimation

| Poste | Durée |
|---|---|
| Analyse et contrat (Fred) | 30 min |
| Développement (sonde moteur, lecteur du réel, partage, témoins) | 1 h 15 |
| Tests | 15 min |
| Vérifications, lecture, clôture | 30 min |
| **Total** | **2 h 30** (révisée après l'avis de Fred ; 2 h au départ) |

Confiance : moyenne (définition de la réception différente entre les deux sources). Temps machine à part : série de 100 matchs (environ 15 min), suite complète (environ 7 min).

Durée réelle : 45 min environ, clôture comprise, contre 2 h 30 (− 70 %) : sonde du `L193` réutilisée, contrat de D-77 déjà écrit. Machine à part : série de 100 matchs (13 min), suite complète (environ 7 min).

## Acceptance criteria

- [x] Contrat et règles écrits avant la série, avis de Fred intégré (DEC-246)
- [x] Sonde neutre : empreintes 100 sur 100 égales au `L191` ; chiffres du `L193` redonnés
- [x] Partage exact, huit cas et trois témoins : rapprochement seul ; condition propre non tenue
- [x] Décision du propriétaire et dette à jour (D-77 reformulée, porteur `L27`)
- [x] 20 tests d'instrument (`tests/test_l194_partage.py`)
- [x] Suite complète passée : PC, 23/12/2026, en parallèle (`-n 18`), code figé : 4661 passed, 5 skipped in 369.66s (0:06:09) ; attendu 4 641 + 20 tests = 4 661 passés, 5 ignorés

## Comments

- 23/12/2026, passage 1 : expert APPROVED_WITH_RESERVATIONS (A1 FOND : puissance non déclarée avant la série ; A2 RÉDACTION : rôle du porteur trop affirmé dans trois documents ; A3 et A4 FACULTATIF : trace des possessions fusionnées, somme de contrôle de `l194_complements.py`) ; QC VALIDÉ, quatre remarques de rédaction. **A1 acceptée par le propriétaire (23/12/2026) : « Accepter A1 (Recommandé) ».** A2 à A4 et les remarques du QC corrigées (textes et journal `L194-verifications.log` ; scripts et tests inchangés).
- 23/12/2026, passage 2 : expert APPROVED, sans anomalie ; QC VALIDÉ ; clôture VALIDÉ (`cloture.py decision`, base `152f2ca4`, empreinte `80ef2e01…`).
