# L206: Du temps et de l'espace pour le joueur qui reçoit

**Status:** livré (30/12/2026), validé expert + QC ; **règles retirées le même jour avec le `L207`** (DEC-361), correctif archivé ; **remis en service le 31/12/2026** (`L208`, DEC-364)

**Origine :** hors feuille de route. Propriétaire, 30/12/2026 : « taf franchir de notre roadmap et de trouver la vraie priorité a corriger », « Oui la roadmap n'est quindicative. Ton expertise est bien plus fiable », « une analyse de ta part avant chaque chantier sera nécessaire ». Les `L190c`, `L27a`, `L27b` et `L48a` agissaient en aval. Dérogation à l'ordre des phases (règle 3) : ses mots ci-dessus, puis « Oui, lance le L206 avec les deux changements » et « Oui, lance la série avec l'écart à 2 s seulement rapporté ». DEC-353.

**Le défaut (analyse d'amont, 20 vrais matchs, essais exploratoires de 12 matchs, graines 12900 à 12911)** : une seconde après avoir reçu, 66 % de nos joueurs ont un adversaire à 2 m ou moins, contre 16 % en vrai ; leur seul contrôle dure 1,5 s (médiane), plus que la possession entière d'un vrai joueur (1,2 s).

**Ce que verra le spectateur :** le joueur servi joue plus vite, et le défenseur ne lui fonce plus dessus : il s'arrête à deux ou trois mètres et ne vient au contact que si le porteur est de dos ou pousse trop son ballon.

**Classification :** systémique (les deux). Aucune fusion dans `main` sans « GO ».

**Critère d'arrêt :** un critère ou une garde manqué, confirmé au rejeu (graines 100 à 199) : retrait du changement en cause, ni seconde valeur ni seconde forme. Contrôle retiré : la règle du défenseur n'est pas gardée seule. Défenseur retiré : le contrôle reste s'il tient ses critères. Critères tenus, mais tirs ou buts établis au-dessus de la base et hors bande : ni retouche ni fusion, retour au propriétaire.

## Règles (Fred, niveau 3, DEC-353)

1. **Contrôle** : `RECEPTION_CALM_S` 2,3 → 1,7 s, forme inchangée. Valeur calée sur la durée d'une possession après une passe (1,62 s au réel, 2,03 chez nous, 1,63 à l'essai × 0,75) ; le contrôle seul n'est pas observable au réel. L'ancien repère (2,49 s) était une durée de possession.
2. **Défenseur qui sort sur le porteur** : il s'arrête à sa distance d'arrêt (Aggression) plus ce que le porteur gagnerait sur lui en démarrant pendant son délai de réaction (Anticipation), une fois tourné vers le but ; il ne recule jamais pour prendre cette marge ; elle est nulle s'il atteint le ballon avant le porteur. Il n'approche jamais plus vite que ce qu'il peut arrêter après avoir réagi, passe en vol comprise. Aucune constante nouvelle, aucun tirage, aucune exception près du but.

**Écarté :** contenir une fois sur trois, tiré au sort, ou à 5 m fixes (rustines) ; allure de presse réduite (sans repère) ; contrôle × 0,5 (possession 1,24 s) ; condition de couverture (toujours vraie dans notre camp, elle éteindrait la règle) ; direction du porteur pendant son contrôle (refusée deux fois, DEC-344 et DEC-345).

**Ce qui est rouvert :** « temporiser » (D-46), arrêté au `L20b2` (DEC-192 à DEC-194, « pas de variante »), par le propriétaire.

**Histoire de la règle, avant ce contrat (DEC-185 ; essais sur 4 matchs, relevés non archivés)** : première forme (freiner seulement) essayée sur 4 matchs de 22 min : 4-7 m, 2,06 m à 1 s et 1,04 à 2 s, prédiction de Fred démentie ; remplacée par la distance d'arrêt. Seconde forme, mêmes graines : 2,45 et 1,29 m ; 4 matchs entiers : pressés à 1 s 69 → 36 %, possession 2,02 → 1,63 s, tirs 38 → 36, buts 8,5 → 5,8. Fred voulait un seuil à 2 s (1,86 m) ; il aurait sans doute été manqué, car nos porteurs avancent vers le but pendant leur contrôle (89 % des porteurs de face, 2,7 à 3,4 m/s) : **assoupli en simple relevé par le propriétaire après avoir vu cet essai**, comme écrit plus haut.

## Critères (écrits avant la série)

Sonde `scripts/sonde_pression_porteur.py`. Trois moteurs, 100 matchs chacun, graines 0 à 99, GitHub : base (`c9614606c570ec73`), contrôle seul, contrôle et défenseur. Seuils recalculés sur la base par ces formules :

| | Lu sur | Critère |
|---|---|---|
| Validité | base | empreintes du `L205` ; 0,61 à 0,71 à 2 m ou moins à 1 s ; possession 1,93 à 2,13 s (± 5 %, essai 0,687 et 2,02) |
| B1 | contrôle ; les deux | possession moyenne entre 1,42 et 1,82 s |
| A1 | les deux | adversaire à 2 m ou moins à 1 s, à répartition réelle des distances de départ : au moins la moitié de l'écart au réel comblée, borne haute comprise |
| A2 | les deux | départ à 4-7 m, médiane à 1 s : au moins à mi-chemin entre base et réel (environ 2,3 m) |
| A3 | les deux | départ à 0-2 m : encore à 2 m ou moins à 1 s, au moins 0,717 (borne basse du réel, 0,749 [0,717 ; 0,785] ; 0,75 écrit d'abord, corrigé avant la série : un moteur égal au réel l'aurait manqué) |
| A4 | les deux | départ à 2-4 m, médiane à 1 s : pas plus loin du réel que la base (environ 2,5 m au plus) |
| Gardes | contrôle ; les deux | batterie des 12, lignes 1 à 4 et 16 à 18 de la porte 3, gardes des dettes, écran, « 99 contre 11 », suite complète |

- **Relevés sans vote :** départ à 4-7 m, médiane à 2 s ; tirs, buts, tacles, récupérations, passes tentées (hausse attendue : environ + 20 %).
- **Rejeu** sur les graines 100 à 199 si un critère ou une garde manque.
- **Limites du réel :** adversaire le plus proche parfois hors caméra (place extrapolée) ; possession au dixième de seconde ; à 1 et 2 s ne restent que les possessions encore en cours, des deux côtés.
- **Lecture :** la sonde affiche A1 à A4 pour « contrôle seul » aussi ; seul B1 y vote.
- **Puissance** (écart entre matchs de l'essai, 100 matchs) : A1 à environ ± 0,015 pour un écart à combler d'environ 0,2 ; B1 à ± 0,02 s pour une bande de ± 0,20 : large. Médianes A2 et A4 : ± 0,05 m environ. Gardes : bande de la batterie.
- **Non relevé :** défenseur seul ou couvert (demandé par Fred, sans vote) ; « au contact si de dos ou ballon trop poussé », couvert par les scènes de test seulement ; dérive contre la porte 1, lue avec la batterie.

**Validation de la sonde** : base, graines 12900 à 12903, égale au relevé d'amont (même photo du jeu et même définition de possession, donc pas entièrement indépendant) : réceptions 1 136, 920, 1 185, 1 176 (une de plus en tout), durées égales à trois décimales. Toutes les tranches peuplées (77 cas au-delà de 12 m en 4 matchs). Reprises de son propre ballon comptées : 1,8 %. Réel : 11 859 réceptions en 20 matchs. Aucun cas réel relu à la main.

**Contrôle de sonde** (`simulafoot-test-advisor`, 30/12/2026) : `À CORRIGER`. Bloquant : la sonde jouait une autre affiche que le banc et l'imposait à toute la série ; corrigé, testé. Puissance, tolérance de la validité et seuil d'A3 complétés avant la série.

## Résultats (30/12/2026, GitHub ; moteur `50aef3c956ac149b`)

Code final `f42d7c39d4b4b4cb` (notes du porteur lues par le point d'entrée commun) : les 100 matchs des deux règles rejoués sur GitHub (graines 0 à 99, série `l206f`) ont les mêmes 100 empreintes ; tous les chiffres ci-dessous valent pour lui.

**Validité** : base égale au `L205` (100 empreintes sur 100) ; séries à part égales (200 sur 200).

| | Base | Contrôle seul | Les deux | Réel | Les deux, rejeu 100-199 |
|---|---|---|---|---|---|
| B1, possession (s) | 2,00 | 1,62 **tenu** | 1,65 **tenu** | 1,62 | 1,65 tenu |
| A1, pressés à 1 s, répartition réelle (0,289 au plus) | 0,423 | 0,422 | 0,203 [0,198 ; 0,208] **tenu** | 0,156 | 0,202 tenu |
| Pressés à 1 s, brut | 0,658 | 0,629 | 0,338 | 0,156 | – |
| A2, 4-7 m à 1 s (2,35 m au moins) | 1,37 | 1,38 | 2,55 **tenu** | 3,33 | tenu |
| A3, 0-2 m reste serré (0,717 au moins) | 0,899 | 0,900 | 0,822 **tenu** | 0,749 | tenu |
| A4, 2-4 m à 1 s (2,53 m au plus) | 1,10 | 1,08 | 1,67 **tenu** | 1,81 | tenu |
| Relevé, 4-7 m à 2 s | 1,09 | 1,11 | 1,39 | 2,60 | – |

**Gardes manquées, confirmées au rejeu** (0-99 ; 100-199) :

| Garde | Contrôle seul | Les deux |
|---|---|---|
| Hors-jeu par match | + 25,7 ; + 26,3 % | + 27,1 ; + 22,6 % |
| Couverture du presseur | − 5,9 ; − 5,7 % | dans la bande |
| Course rapide (part) | dans la bande | − 10,7 ; − 11,7 % |
| Tirs par équipe | baisse (− 15,4 ; − 13,6 %) | + 11,4 ; + 9,8 % |
| Face-à-face | baisse (− 10,0 %) ; dans la bande | + 37,2 ; + 45,4 % |
| Écran, course inutile après une passe | + 302 ; + 318 m | + 323 ; + 343 m |
| Écran, attaquant laissé seul | + 2,0 ; + 2,5 points | + 1,3 ; + 0,9 point (dans la bande au rejeu) |
| Changements de rôle | + 8,1 % sur les 200 matchs | + 6,9 ; + 6,6 % |
| Allers-retours en 2 s | + 12,1 % sur les 200 matchs | + 13,9 ; + 12,3 % |
| Sauts de la dernière ligne | non relevé | + 6,2 ; + 4,8 % : **non confirmé** (vert au rejeu) |
| Course rapide MDC (dette n° 4 et 17) | – | − 16,3 % contre `L164c2` |

Rôles et allers-retours montent déjà avec le contrôle seul : la règle du défenseur n'y ajoute rien de net. Lignes 16 à 18 rejouées sur 100-199 (`L206-rejeu-defense.log`) : vertes.

Contrôle seul : aussi tirs adverses dans les 15 s d'une perte, + 16,5 % au rejeu seulement.

**Selon le contrat, les deux règles devaient être retirées.** Gardées par exception, sur décision du propriétaire (DEC-356, plus bas).

**Lecture ajoutée après coup, sans vote** (`L206-par-passe.log`, 200 matchs) : 15,3 % de passes en plus. Rapportés aux passes, changements de rôle − 7,4 % et allers-retours − 2,6 % ; hors-jeu + 8,2 % ± 8,4, non établi ; tirs − 3,7 % ; **face-à-face + 23,2 %, toujours en hausse**. Elle suggère un effet de volume pour les premiers, elle n'annule aucune garde.

**Face-à-face** : 15,4 → 21,8 par match, 2,1 → 3,6 tirs en face-à-face. Les passes en profondeur montent autant avec le contrôle seul (17,4 → 20,7), qui n'a pas la hausse : c'est donc la règle du défenseur, ou les deux ensemble, qui la porte ; mécanisme non établi. Même niveau qu'à la porte 1 (21,1).

**Dérive contre la porte 1** (`L206-derive.log`) : rouges aux deux séries, pressings récupérateurs (− 24,7 ; − 26,4 %, D-82, déjà − 21,0 ; − 22,9 avant), course rapide (− 20,4 ; − 21,5 %, déjà − 10,9 ; − 11,1), buts (+ 14,0 ; + 19,9 %) et tirs (+ 13,3 ; + 10,6 %). Hors-jeu : + 19,3 %, non confirmé.

**Témoins** : buts 6,83 → 7,12, + 4,2 % ± 7,6, non établi ; tacles 48 → 25 par match (0-99) ; contre-pressings gagnés 14,5 → 9,2 ; tirs venant d'un dribble 58 → 46 %, d'une passe 27 → 39 %.

**Relevés** : `L206-criteres.log`, `-controle`, `-batterie`, `-ecran`, `-defense`, `-derive`, `-par-passe`, `-attribut-99-11`, `-rejeu…`, `L206-amont-*.log` (analyse d'amont), `L206-banc-100.json`. Série annulée avant lecture : la version « contrôle seul » portait l'ancienne sonde (autre affiche).

## Décision du propriétaire (30/12/2026, DEC-356)

« Oui », à : « On garde le `L206` (contrôle plus court et défenseur qui s'arrête à distance) sur la branche de travail, jamais dans `main`, à condition de corriger les face-à-face juste après, et de retirer les deux si leur nombre ne revient pas à son niveau d'avant ? »

**Condition** : ticket suivant sur la protection de la profondeur (D-145) ; face-à-face non revenus dans la bande de 15,4 par match : les deux tickets sont retirés.

Complément (même jour) : l'expert a relevé que l'attaquant laissé seul, les allers-retours, les sauts de ligne, le MDC et la dérive contre la porte 1 ne lui avaient pas été donnés. Donnés, avec la même condition : « Maintenir ».

## Contrôle « attribut 99 contre 11 » (32 graines de scène, `L206-attribut-99-11.txt`)

Premier passage : 2 échecs. (1) Quatre paires non déclarées sur la distance du presseur ; déclarées, moteur inchangé (DEC-357, propriétaire : « Oui, on garde les trois qualités »). (2) Deux scènes dédiées (Decisions + Work Rate) ne montraient plus leur ligne : réglages déplacés de 2 et 3 m ; 14 et 17 réglages sur 192 montrent encore le mécanisme (balayage non archivé). Second passage après correction : 2 passés (1 h 06). Troisième passage, code et carte finals (lignes de la DEC-358 déclarées, trois scènes dédiées) : 2 passés (1 h 03), c'est le relevé cité.

## Première suite complète (30/12/2026, 38 min 23) : 27 échecs sur 6 371

- Durées de contrôle attendues à l'ancienne valeur (2,3 s) : valeurs recalculées à 1,7 s, lois inchangées (`test_v2engine_rythme.py`, `test_v2engine_hard_ball.py`, `test_v2engine_reception_orientation.py`, `test_sonde_choix_passeur.py`).
- Pace et Acceleration du porteur lues par leur champ dans `standoff_margin_m` : passées par `condition.effective_rating`. Empreintes identiques avant et après (graines 3 et 12100, 10 min, cloud) : les séries restent valables, seule l'empreinte du code change.
- Paires non déclarées à la sortie `defense.standoff_margin_m` : voir DEC-357 et DEC-358.
- Scènes ou doublures à adapter, sans seuil relâché : intention sans `reaction_s` (`test_v2engine_evitement.py`), faux effet de Pace vu sur un autre joueur du même instant, dix candidats quand le gardien passe (`test_sonde_choix_passeur.py`), mi-temps sans arrêt de gardien (`test_sonde_gardien.py`).

**Seconde suite complète** (37 min 50) : 6 369 passés, 2 échecs attendus : deux paires avec Agility sur la marge (attribuées d'abord au porteur, à tort : ce sont celles du presseur ; déclarées sur accord du propriétaire, « Garder », avec une scène dédiée, DEC-358) et série courante des gardes (empreinte du code changée). Série des deux règles rejouée sur les graines 0 à 99 avec le code final : voir `## Résultats`.

## Points à vérifier à l'écran

- Un joueur servi, défenseur à 5 m : le défenseur ralentit et s'arrête à deux ou trois mètres, puis colle si le porteur se retourne dos au but ou pousse trop son ballon.
- À surveiller : une défense trop passive près de sa surface ; un attaquant lancé seul dans le dos.

## Estimation

Analyse d'amont faite avant le ticket. Code 40 min, sonde et tests 60 min, vérifications et clôture 80 min : **3 h**. Confiance moyenne. Machine à part : séries environ 1 h (GitHub), suite 40 min, « 99 contre 11 » 45 min.

**Durée réelle** : environ 3 h 15 (+ 8 %), approchée, reprise des tests comprise. Machine : séries environ 2 h, « 99 contre 11 » et suite complète.

## Décisions de Fred

- DEC-358 (niveau 3) : agilité du presseur, champ laissé au porteur rapide ; validée par le propriétaire.
- DEC-357 (niveau 3) : paires déclarées ; validée par le propriétaire.
- DEC-353 (niveau 3) : règles et contrat, deuxième forme après l'essai ; validées par le propriétaire.

## Acceptance criteria

- [x] Contrat daté avant la série ; contrôle de sonde
- [x] Critères B1, A1 à A4 lus et rejoués
- [x] Gardes lues et rejouées : manquées, exception du propriétaire (DEC-356)
- [x] Registre des couches, carte des attributs, gardes des dettes
- [x] Tests, « 99 contre 11 », suite complète, tableau des tickets restants

## Comments

- 30/12/2026, Claude : créé après l'analyse d'amont.

- **30/12/2026, passage 1.** Contrôle qualité : REFUSÉ, deux branchements sans test (délai transmis par le match, ballon trop poussé lu par le collectif). Corrigé : 4 tests ajoutés ; les deux mutations correspondantes les font échouer. Expert : DEMANDE DE VÉRIFICATIONS, pas de verdict. V1 confirmée (les paires avec Agility sont celles du presseur, `standoff_margin_m`, 4 cas sur les graines 0 à 3) ; V2 rejouée après correction (2 passés). Ses constats 1 à 5 traités : attribution des rôles et allers-retours, rejeu des lignes 16 à 18, information du propriétaire (« Maintenir »), registre des constantes, relevés non archivés signalés.
- **30/12/2026, passage 2.** Expert : APPROVED, sans réserve ; contrôle qualité : VALIDÉ. À surveiller au `L207` : bascule de la marge, effet d'Aggression au contact (tacles 48 → 25), dérive contre la porte 1, attributs du porteur (D-149).
- **30/12/2026, retrait.** Condition de la DEC-356 non remplie au `L207` (16,36 face-à-face par match pour 15,40, + 6,2 % ; bande 5,3) : moteur, tests et carte revenus au `L205` ; correctif archivé dans `L207-correctif-retire.patch`.
