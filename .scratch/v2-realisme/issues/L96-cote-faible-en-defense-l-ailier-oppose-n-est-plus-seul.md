# L96: Côté faible en défense : l'ailier opposé n'est plus seul

**Lot créé le 08/12/2026** (remarques du propriétaire au visionnage d'un match, classées parmi les plus urgentes). Constat à l'écran : quand le ballon est d'un côté, le côté opposé se vide. L'équipe qui défend s'agglutine côté ballon ; le latéral opposé laisse l'ailier adverse totalement seul, prêt pour un renversement.

**Cause probable, lue dans le code (08/12/2026), à confirmer par le diagnostic :**

- Coulissement du `v2-realisme/10e` (lot `L02`, livré le 04/12/2026) : côté opposé, chaque joueur rentre vers le centre du bloc jusqu'à `SLIDE_FAR_TUCK = 0.5` de son écart, ballon sur la touche (`bloc.py`). La rentrée ne regarde pas l'adversaire qui reste large : rien ne garde l'ailier opposé à portée.
- Le marquage (`defense.py`) attribue un marqueur aux menaces proches du ballon ; l'ailier du côté faible, loin du ballon, n'est la menace de personne tant que la passe n'est pas partie.
- Côté possession, la largeur du côté opposé (`L04`, livré) peut aussi être tirée vers le ballon : à vérifier au diagnostic, l'équipe qui attaque doit garder un joueur large pour le renversement du `L43`.

**What to build :**

1. **Diagnostic d'abord (mesure, jeu inchangé)** : ballon dans un couloir extérieur, distance entre l'attaquant le plus large du côté opposé et le défenseur le plus proche ; part du temps où il est à plus de 15 m de tout défenseur ; temps qu'il faudrait au latéral opposé pour le rejoindre pendant un renversement (durée de vol d'une passe longue) ; même mesure côté possession (joueur large présent côté opposé ou non). Repère réel à rechercher (distance du latéral opposé à son ailier selon la position du ballon).
2. **Rentrée bornée par l'adversaire du côté faible** : le défenseur du côté opposé rentre vers l'axe, mais pas au-delà du point d'où il rejoint l'ailier adverse avant le ballon d'un renversement (temps de vol d'une passe longue, sa propre vitesse, son Anticipation). Il se place entre l'ailier et son but, plus resserré qu'au marquage, à portée. Règle et constantes à proposer au propriétaire avant le code, si possible sans constante nouvelle (vitesse du ballon et temps de course déjà modélisés).
3. ~~**Lecture du renversement**~~ : sorti de ce lot vers le ticket conditionnel `L160` (décision du propriétaire du 17/12/2026 sur Q3 : « Oui, ticket à part », DEC-070).
4. **Bloc toujours compact** : le coulissement du `10e` reste (côté ballon serré, axe protégé) ; seul le dernier joueur du côté faible garde l'ailier à portée.

**Attributs :** Positioning (place juste), Anticipation (lire le renversement), Teamwork (tenir son rôle dans le bloc), Concentration (ne pas décrocher loin du ballon). Rayons existants ; règle anti double comptage : `docs/CARTE_ATTRIBUTS_V2.md`.

**Blocked by :** aucun lot ouvert.

**Lien :** `L43` (renversement : c'est ce lot qui rend le renversement dangereux, la défense doit pouvoir y répondre ; les deux séries se lisent ensemble), `L53` (posture du défenseur), `L54` (validation de la défense).

**Bloque :** `L54`, `L80`, `L81`.

**Status:** livré (17/12/2026), validé expert + QC ; **clos sans correction** : borne de rentrée du côté faible (DEC-070 à DEC-072) codée, mesurée puis retirée, contrat manqué (C1, C2, transition ; « un critère manqué : arrêt et retour au propriétaire, sans seconde version ») ; décision du propriétaire du 17/12/2026 : « (a) Retirer et clore (Recommandé) » ; moteur inchangé (`79a2f72`), mesure seule à la clôture ; phase 1 ; suite : diagnostic `L162` (côté faible en longueur), fin de phase 1

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 30 min |
| Diagnostic (mesure) | 30 min |
| Développement | 1 h |
| Tests | 30 min |
| Intégration et vérifications | 40 min |
| **Total** | **3 h 10** |

Confiance : moyenne. Hypothèse : la rentrée du côté opposé (`SLIDE_FAR_TUCK`) est la cause principale. Temps machine à part : série diagnostic de 100 matchs, série avant/après de 100 matchs (environ 10 min chacune, PC), suite complète.

## Acceptance criteria

- [x] Diagnostic rapporté (100 matchs, PC), côté défense et côté possession ; repère réel sourcé ou « non trouvé »
- [x] Règle et constantes validées par le propriétaire avant le code (DEC-070, 17/12/2026 ; aucune constante produit)
- [x] Scène : ballon sur la touche droite, ailier adverse large à gauche : le latéral gauche est plus près de l'axe qu'à sa place, mais l'atteint avant un renversement de 40 m (six scènes écrites et passées avec la correction, retirées avec elle)
- [ ] **Manqué** : En match (100 matchs appariés, PC, graines 0 à 99 ; critères déclarés avant la série, DEC-070) : **C1** ailier opposé à plus de 15 m de tout défenseur, défense placée, ballon dans un couloir extérieur : 71,1 % -> 30 % au plus (arrêt au-dessus de 45 %) ; **C2** distance médiane au défenseur le plus proche : 17,9 m -> 13 m au plus ; **C3** compacité côté ballon dans ± 5 % : surface (enveloppe convexe) des cinq défenseurs de champ les plus proches du ballon, et écart à l'axe moyen des autres joueurs de la dernière ligne (défenseurs : DC, LB, RB, LWB, RWB), hors dernier joueur du côté faible ; **témoins** (bande, jamais une cible) : receveur libre d'un changement de côté à la réception (16,7 %), buts, tirs, face-à-face ; un critère manqué : arrêt et retour au propriétaire, sans seconde version — **résultat** : C1 71,1 % -> 53,1 % [52,7 ; 53,5] (manqué) ; C2 17,9 -> 15,5 m (manqué) ; C3 surface 159,0 -> 159,5 m², largeur de la ligne 14,16 -> 14,11 m (tenu) ; transition 14,2 % -> 18,3 % (manqué, DEC-071) ; témoins dans le bruit (buts − 0,16 [− 0,84 ; + 0,52], tirs − 0,1, face-à-face + 0,14, buts en transition − 0,31 [− 0,69 ; + 0,07]) ; receveur libre d'un changement de côté 16,7 % -> 15,9 %
- [x] Correction retirée : `v2engine/` et `tests/` identiques à `79a2f72` (déterminisme inchangé) ; suite complète passée (voir la clôture)

## Comments

- 17/12/2026, Claude : démarrage (phase 1, 3e lot ; porte 0 verte ; branche `claude/v2-realisme-L96` partie du `L159`, `main` déjà fusionnée). Estimation annoncée : 3 h 10, confiance moyenne.
- 17/12/2026, Claude : **diagnostic (critère 1)**, moteur inchangé, sonde `scripts/sonde_cote_faible.py` (lecture seule), 100 matchs, graines 0 à 99, PC, 18 processus, 11,8 min ; log `.scratch/v2-realisme/mesures/L96-diagnostic-100.log`. Échantillons toutes les 0,5 s, ballon tenu par un joueur de champ dans un couloir extérieur (plus de 20,16 m de l'axe) :
  - défense placée (n = 56 541) : ailier opposé (attaquant le plus large de l'autre côté de l'axe) à 23,0 m de l'axe ; défenseur le plus proche à 17,9 m (médiane, quartiles 14,4 / 21,1) ; à plus de 9 m 95,0 %, **à plus de 15 m 71,1 % [70,8 ; 71,5]** ; temps de course de ce défenseur 3,2 s ; marqué 1,3 % ; **latéral opposé à 5,0 m de l'axe** (quartiles 2,8 / 7,7 ; 3,5 m ballon à moins de 7 m de la touche), à 23,9 m de l'ailier ;
  - transition défensive (n = 20 296) : ailier opposé à 13,4 m de l'axe, à plus de 15 m de tout défenseur 14,2 % ;
  - côté possession : un attaquant de l'autre côté de l'axe dans 98,7 % des cas ou plus, dans le couloir extérieur opposé 75,6 % en défense placée (largeur du `L04` tenue : rien à corriger de ce côté) ;
  - changements de côté réels (définition `joueur_libre.SWITCH_WIDTH_M`) : 83,2 par match ; reçus 66,0 %, interceptés 23,9 % ; vol médian 1,9 s (1,7 / 2,0) ; à la réception, défenseur le plus proche à 4,5 m (médiane), receveur libre (plus de 9 m) 16,7 % ;
  - buts 5,87 par match (témoin).
  - **Cause, lue dans le code et recalculée à la main** : deux couches se composent dans `Bloc.reference` : translation de tout le bloc vers le ballon (`BLOCK_SHIFT[1]` = 0,3) puis rentrée du côté opposé (`SLIDE_FAR_TUCK` = 0,5 × part du ballon vers la touche). Latéral opposé (écart de 20 m dans la forme de 40 m) : ballon à 20 m de l'axe, 8 m de l'axe ; à 27 m, 4 m ; sur la touche, il franchirait l'axe et la garde de 1 m (ticket 04) le retient. Rien dans la place ne regarde l'ailier ; le marquage ne prend que les attaquants à 25 m ou moins du but.
  - Repère réel : **non trouvé en chiffres** ; principe seulement (le côté opposé se resserre ; Forcher et al., 2023, tracking Bundesliga : la compacité des cinq défenseurs les plus proches du ballon distingue les défenses qui récupèrent le ballon, pas celle de toute l'équipe).
  - Question de conception soumise à Fred (option A : borne par l'ailier dans la place du bloc ; B : correction géométrique seule ; C : rôle nouveau ; point 3 dans ce ticket ou à part).

- 17/12/2026, Fred (niveau 3, DEC-070) : option A restreinte (défense placée, dernier joueur de la ligne du côté faible ; temps de course, Pace et Acceleration, contre le vol d'une passe partie du ballon ; Anticipation non lue) ; B rejetée (rustine), C rejetée (couche de plus) ; point 3 sorti en ticket conditionnel ; critères C1 à C3.
- 17/12/2026, propriétaire : Q1 « Oui, comme Fred (Recommandé) » ; Q2 « Oui, ces critères (Recommandé) » ; Q3 « Oui, ticket à part (Recommandé) » (`L160` créé, fin de phase 1) ; Q4 « Oui, Pace et Acceleration (Recommandé) ».
- **Contrat d'acceptation** : classification **systémique** (cause : composition de deux couches du coulissement), fusion après la porte 1 (`L142`) ; critère d'arrêt : C1 au-dessus de 45 %, C2 au-dessus de 13 m ou C3 hors de ± 5 % -> arrêt et retour au propriétaire, sans seconde version.
- 17/12/2026, Claude : prémisse du vol démentie avant le code (vol du modèle de passe au sol 3,9 s sur 50 m : borne presque sans effet ; les 1,9 s du diagnostic étaient des passes d'environ 30 m). Fred (niveau 3) : vol d'un ballon frappé au plafond `MAX_PASS_MPS` (30 m/s, 2,6 s sur 50 m) ; propriétaire : « Plafond 30 m/s (Recommandé) » (complément de DEC-070) ; `L161` (renversement appuyé ou en l'air) créé en fin de phase 4. Témoin ajouté : receveur libre d'un changement de côté, attendu en nette baisse ; sinon diagnostic avant tout réglage.
- 17/12/2026, Claude : code écrit (`bloc.py` : `switch_flight_s`, `guard_reach_m`, `Bloc._update_weak_guards`, `Bloc._weak_side_y`, appel dans `Bloc.reference`) ; tests `tests/test_v2engine_cote_faible.py` (6 scènes). Plafond de la borne lu comme sa place dans la forme avant que le bloc suive le ballon (translation et coulissement exclus : la cause est leur composition).
- 17/12/2026, Fred (niveau 2, DEC-071) : borne dans les deux situations sans ballon, pour garder la continuité du 10m2 ; soumise (DEC-020, 1 sur 3) ; propriétaire : « Oui, comme Fred (Recommandé) ». Critère d'arrêt ajouté : en transition défensive, part de l'ailier opposé à plus de 15 m de tout défenseur (14,2 %) qui ne monte pas (± 5 %).
- 17/12/2026, contrôle « attribut 99 contre 11 » (partie rapide) : paires Acceleration + Positioning (« se replacer ») et Off the Ball + Pace (« se démarquer », ancre de l'appel lue sur la situation perçue) ; conflit relevé avec la borne du 13/12 (« Pace n'agit que via le défenseur le plus lent de la ligne »), que la Q4 n'avait pas rappelée. Fred (niveau 3, DEC-072) : exception pour le gardien du côté faible ; propriétaire : « Oui, exception (Recommandé) », « Déclarer les deux (Recommandé) » ; paires déclarées dans la carte.
- 17/12/2026, Claude : **séries** (100 matchs appariés, graines 0 à 99, PC, 18 processus ; « avant » dans la copie `C:\simulafoot-series\L96-avant` de `79a2f72`). Sonde `L96-sonde-avant-100.log` / `L96-sonde-apres-100.log` (première exécution arrêtée par une erreur du calcul de surface ajouté pour C3, sonde non réessayée après l'ajout ; corrigée, réessayée sur un match court, relancée) ; banc `L96-avant-100.log` / `L96-apres-100.log`, comparaison `L96-comparaison.log` (témoins déclarés avant la série, `--criteres`). Défense placée, ballon dans un couloir extérieur : gardien du côté faible 4,3 -> 14,9 m de l'axe ; latéral opposé 5,0 -> 12,8 m de l'axe mais à 20,0 m de l'ailier (23,9 avant) ; **C1 53,1 % (manqué)**, **C2 15,5 m (manqué)**, C3 tenu ; transition défensive **14,2 % -> 18,3 % (manqué)**, gardien du côté faible 7,4 -> 16,0 m de l'axe pour un ailier à 13,4 m ; banc : témoins dans le bruit ; défense placée : 0,29 joueur de moins dans l'axe, + 0,11 dans chaque demi-espace, deux couloirs extérieurs occupés + 3,2 points (significatifs après contrôle des fausses découvertes) ; changements course/ballon des latéraux environ − 0,5 par minute.
- 17/12/2026, Fred (niveau 3) : C1 manque parce que l'écart restant est surtout en longueur (environ 17 m) et que la règle ne bouge que la largeur ; seuil posé sans vérifier la longueur (son erreur). Hausse en transition : relevée par Claude à la relecture, défaut d'écriture de `_weak_side_y` (ailier hors de portée : retour vers la place de formation, même au-delà de l'ailier). Recommandation : (a) retirer et clore, diagnostic en fin de phase 1.
- 17/12/2026, propriétaire : « (a) Retirer et clore (Recommandé) ». Code moteur, tests du ticket et déclarations de la carte et du registre retirés (`v2engine/`, `tests/`, carte, registre identiques à `79a2f72`) ; DEC-070 à DEC-072 retirées ; leçon en section 9 (`docs/agents/revision-feuille-de-route.md`) ; `L162` créé (fin de phase 1) ; `L160` attend le `L162` ; `L161` garde son objet. Sonde `scripts/sonde_cote_faible.py` gardée (outil de mesure, sert au `L162`).
- **Durée** : estimée 3 h 10 ; réelle environ 4 h 40 (+ 47 %). Causes : deux prémisses démenties en cours de route (vol de passe, borne Pace du 13/12), six questions au propriétaire et cinq consultations de Fred, séries de la sonde relancées après une erreur. Temps machine à part : diagnostic 12 min, séries « avant » 25 min, « après » 25 min, sonde relancée 25 min, contrôle rapide 7 min, suite complète.
- 17/12/2026, clôture (allégée, mesure seule : fichier de code `scripts/sonde_cote_faible.py`, base `79a2f72`) : expert **APPROVED** (A1 facultatif : la sonde cite `Bloc._update_weak_guards`, retirée ; A2 facultatif : sonde à réessayer sur un match court avant la série du `L162` ; reportés au `L162`) ; QC **VALIDÉ** ; décision de clôture **VALIDÉ**. Suite PC 4 502 passés, 5 ignorés (5 min 26).

## Décisions de Fred

- DEC-070 (niveau 3, soumise et validée par le propriétaire le 17/12/2026), et son complément (vol au plafond `MAX_PASS_MPS`, niveau 3, validé le 17/12/2026).
- DEC-071 (niveau 2, soumise avant application, validée le 17/12/2026).
- DEC-072 (niveau 3, validée le 17/12/2026).
- Les trois retirées le 17/12/2026 avec la correction (contrat manqué).
