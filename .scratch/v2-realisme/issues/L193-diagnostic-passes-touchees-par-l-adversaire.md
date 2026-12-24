# L193: Trop de passes au sol touchées par l'adversaire (diagnostic de D-76, mesure seule)

**Status:** livré (23/12/2026), validé expert + QC ; clos sans correction, mesure seule, DEC-245 ; phase 2 (défense), avant la porte 2 (`L54`).

**Origine :** dette D-76 (`L93b`, DEC-243) : environ 10 % des passes au sol touchées d'abord par un adversaire dans le moteur (dénominateur reconstitué) contre 7,5 % dans 60 matchs StatsBomb. Lancé par le propriétaire le 23/12/2026 (« lance D76 »).

**Blocked by :** `L93b` (livré). **Bloque :** la porte 2 (`L54`), puis D-75.

**Ce que le ticket change à l'écran :** rien. Il dit pourquoi les défenseurs touchent trop de passes, et si l'écart est réel.

**Classification :** mesure seule (aucun fichier de `v2engine/`) ; la cause, si elle est trouvée, est systémique. Clôture allégée.

## Contrat (écrit avant la série ; avis de Fred, niveau 2, DEC-244, intégré avant la série)

**Unité :** passe au pied au sol du jeu courant (ni remise en jeu, ni coup de pied arrêté, ni tête, ni passe en l'air). **Touchée :** le premier joueur à la toucher est un adversaire joueur de champ. **Indicateur :** T = passes touchées / passes au sol du jeu courant. Intervalles à 95 % par rééchantillonnage des matchs.

**Déjà vu avant d'écrire ces règles (à déclarer) :** les chiffres de D-76 ; un comptage brut de SkillCorner (environ 14 %), **artefact** : `high_pass` est vide pour les 2 551 passes ratées sur 2 551 (vérifié) ; comptages de Fred, ballon sous 1 m : environ 3,9 % de touches strictes ; 259 contres réels à moins de 3 m du passeur (0,75 % des passes au sol) ; un adversaire ou plus à 2 m du trajet : 11,5 % des passes du moteur (version du `L99`) contre 12,0 % au réel ; les sondes du `L99` et du `45` sur d'anciennes versions du moteur.

**Étape 0, l'excès existe-t-il ?** E_SB = T moteur − T StatsBomb (60 matchs, Ligue 1 2015/16) ; E_SC = T moteur − T SkillCorner (20 matchs, A-League). **StatsBomb seul décide** : excès confirmé si la borne basse de E_SB dépasse 5 % de T StatsBomb, avec le même signe dans deux variantes (passes « Ground » et « Low » ; passes réussies retirées des touchées). SkillCorner ne répartit que si T moteur dépasse sa borne large ; sinon, propriétaire.

**SkillCorner :** tri au sol par la hauteur seule (sous 1 m pendant la première seconde, ou jusqu'à la possession suivante ; sensibilité 2 m), identique pour réussies et ratées ; têtes et relances à la main exclues des deux côtés. **T strict** : passe ratée, puis possession adverse d'un joueur de champ (`pass_interception` ou `recovery`). **T large** : strict, plus `keep_possession` après une ratée, plus touche ou corner pour le passeur, plus ratées adverses passées au-dessus de 1 m quand la possession suivante vient en moins de 1 s.

**Étape 1, partage exclusif de l'excès :** chaque passe est rangée, au départ du ballon, dans une seule classe selon les adversaires autour de la ligne passeur → receveur visé, par priorité : (a) devant le passeur, à 3 m ou moins d'avancée et 1,5 m ou moins de la ligne ; (b) sur le trajet, à moins de 1 m ; (c) de 1 à 2 m ; (d) de 2 à 4 m ; (e) dans le dos du receveur, à moins de 2 m ; (f1) de 4 à 8 m ; (f2) personne à moins de 8 m. Une classe à moins de 20 touches réelles strictes fusionne avec sa voisine. Décomposition de Kitagawa (symétrique), qui somme exactement à E_SC :
- **C2, choix de passe** : effet des parts (le moteur joue plus de passes vers une ligne gardée) ;
- **C3, adversaire devant le passeur** : effet des taux dans la classe (a) ;
- **C1, lecture et portée** : effet des taux dans les classes (b) à (f2).

**Étape 2, partage interne de la famille dominante** (même série, sans repère réel : dit où agir, pas de combien). C2 : offre de lignes (toutes les lignes vers les coéquipiers) contre choix ; C1 : lecteur ou non, contact permis seulement par la portée de 1,0 m, écart d'exécution, place de départ de celui qui touche ; C3 : lieu et instant du contact, une touche, pression.

**Règle de lecture (D-76) :** famille à 50 % ou plus de l'excès (borne basse au-dessus de 30 %) dans tous les cas (T strict ; T large ; T strict remis à l'échelle de StatsBomb ; bruit de 0,5 m puis 1 m) : famille désignée, et correctif proposé si un mécanisme y porte 50 % ou plus ; aucune à 30 % : dette ; entre les deux, ou verdict qui change d'un cas à l'autre : propriétaire.

**Contrôles :** sensibilité au bruit de position de SkillCorner (écart gaussien de 0,5 m puis 1 m ajouté aux positions du moteur avant le rangement) ; contre-épreuve StatsBomb sur l'endroit du contact (tous les premiers contacts adverses à moins de 3 m du passeur, rapportés aux passes), indépendante des positions ; vérification à la main de quelques passes de chaque côté ; empreintes égales au `L93b`.

**Si négatif** (excès non confirmé, ou aucune cause à 30 %) : clore en dette. **Si positif :** proposer le correctif au propriétaire. **Si ambigu :** propriétaire (graines 100 à 199 seulement si c'est l'intervalle du moteur qui empêche de conclure).

**Critère d'arrêt :** empreintes changées ou somme inexacte : aucun verdict ; une seule série de 100 matchs (graines 0 à 99), plus une de confirmation si ambigu ; aucun essai de correctif dans ce ticket.

## Résultats (100 matchs, graines 0 à 99, PC, empreintes 100 sur 100 égales au `L191`)

**Étape 0 (`L193-analyse-100.log`) :** T moteur 10,17 % [9,98 ; 10,36] (1 248,3 passes par match).

| Source réelle | T réel | E = moteur − réel |
|---|---|---|
| StatsBomb, « Ground » (décisif) | 7,63 % [7,21 ; 8,06] | + 2,54 pt [+ 2,08 ; + 2,98] |
| StatsBomb, « Ground » et « Low » | 10,23 % [9,68 ; 10,81] | **− 0,07 pt [− 0,67 ; + 0,52]** |
| StatsBomb, « Ground », réussies retirées | 7,62 % [7,20 ; 8,06] | + 2,55 pt [+ 2,08 ; + 2,99] |
| SkillCorner, strict / large (sous 1 m) | 4,12 % / 6,02 % | + 6,04 pt / + 4,14 pt |

La règle exigeait le même signe dans les deux variantes : une seule le garde. **Excès non confirmé : dette.** La mesure du `L93b` (environ 10 % contre 7,5 %) est reproduite ; c'est le classement des passes qui la rend fragile.

**Étape 1, rapportée sans valeur de verdict (part de l'excès) :**

| Cas | C1 lecture et portée | C2 choix de passe | C3 adversaire devant le passeur |
|---|---|---|---|
| 1. Strict | 0,51 [0,47 ; 0,54] | 0,27 [0,22 ; 0,33] | 0,23 [0,15 ; 0,28] |
| 2. Large | 0,43 [0,35 ; 0,49] | 0,49 [0,42 ; 0,57] | 0,08 [− 0,03 ; 0,17] |
| 3. Strict à l'échelle de StatsBomb | 0,23 [− 0,02 ; 0,37] | 0,85 [0,64 ; 1,25] | − 0,08 [− 0,43 ; 0,16] |
| 4a. Bruit 0,5 m | 0,53 [0,49 ; 0,56] | 0,31 [0,26 ; 0,38] | 0,16 [0,09 ; 0,22] |
| 4b. Bruit 1 m | 0,58 [0,55 ; 0,62] | 0,33 [0,29 ; 0,39] | 0,09 [0,02 ; 0,14] |

Aucune famille à 50 % dans tous les cas ; étape 2 non ouverte. Sommes exactes dans tous les cas.

**Contre-épreuve StatsBomb :** contacts à moins de 3 m du passeur 3,17 % [3,08 ; 3,27] dans le moteur, contre 0,96 % [0,83 ; 1,11] (« Ground ») et 1,41 % [1,23 ; 1,61] (avec « Low », variante ajoutée après coup).

## Lectures après coup (sans valeur de verdict)

- Ligne avec un adversaire devant le passeur (classe a) : jouée 23,7 % contre 10,1 % au réel, mais offerte 44,6 % contre 16,1 % (toutes les lignes vers les coéquipiers à 40 m ou moins). Le porteur l'évite plus qu'au réel (rapport 0,53 contre 0,63) : l'effet C2 ne montre pas un mauvais choix (`L193-complements.log`).
- **Adversaire le plus proche du passeur, à la passe** (`L193-distance-passeur.log`, passes au pied au sol des deux côtés, sans tête ni relance à la main) : après un contrôle 1,30 m en médiane contre 3,98 m au réel, à 3 m ou moins dans 91,2 % des passes contre 36,8 % ; en une touche 4,02 m contre 3,94 m ; toutes passes 1,41 m contre 3,97 m. Recoupé avec la gêne calculée par le moteur (même journal, écart maximal 0,009 m). Un premier calcul mêlait les passes en l'air du réel (1,29 m contre 3,90 m, chiffres cités dans la question au propriétaire : 1,3 et 3,9 m) : corrigé, même lecture. Dette D-77.
- Limites : championnat différent ; décalage de ± 2 images et détection du plus proche non testés (au contrat de D-77).

**Vérification à la main (`L193-verification-main.log`) :** 5 passes touchées et 5 non touchées de chaque côté, tirées par graine fixe ; classe relue sur les positions imprimées, conforme pour les 20. Trois passes ratées réelles classées « en l'air » et prises en moins de 1 s (sur 52, `L193-verification-air.log`) : le ballon monte dès la frappe jusqu'à son sommet dans les trois cas (1,1 à 2,8 m) ; dans le troisième, une cassure suit le sommet (touche ou erreur de suivi). Trois cas suggèrent, sans l'établir, que la borne large surcompte.

**Décisions de Fred :** DEC-244 (niveau 2, contrat, avant la série) ; DEC-245 (niveau 3, issue). **Décision du propriétaire (23/12/2026) :** « Clore, puis mesurer (Recommandé) », contre « Clore, juger à la porte 2 ».

**Points à vérifier à l'écran :** aucun, le jeu ne change pas.

## Estimation

| Poste | Durée |
|---|---|
| Analyse et contrat (Fred) | 30 min |
| Développement (sonde moteur, deux lecteurs du réel, étape 2) | 1 h |
| Tests | 15 min |
| Vérifications, lecture, clôture | 45 min |
| **Total** | **2 h 30** (révisée après l'avis de Fred ; 2 h 15 au départ) |

Confiance : moyenne (les deux sources réelles peuvent se contredire). Temps machine à part : série de 100 matchs (environ 15 min), suite complète (environ 7 min).

Durée réelle : 45 min environ, clôture comprise, contre 2 h 30 (− 70 %) : instruments du `L93b` et du `L99` réutilisés, étape 2 non ouverte. Machine à part : série de 100 matchs (13 min), suite complète passée deux fois (la première invalidée par une modification de `l193_analyse.py` pendant son exécution).

## Acceptance criteria

- [x] Contrat et règles écrits avant la série, avis de Fred intégré (DEC-244)
- [x] Sonde neutre : empreintes 100 sur 100 égales au `L191`
- [x] Excès mesuré avec le même indicateur des deux côtés, remises en jeu exclues : non confirmé (variante « Low »)
- [x] Partage exact de l'écart, cinq cas, bruit compris : aucune famille stable
- [x] Décision du propriétaire et dettes à jour (D-76 acceptée, D-77 ouverte)
- [x] 22 tests d'instrument (`tests/test_l193_analyse.py`)
- [x] Suite complète passée : PC, 23/12/2026, en parallèle (`-n 18`), code figé : 4641 passed, 5 skipped in 373.04s (0:06:13) ; attendu 4 619 + 22 tests = 4 641 passés, 5 ignorés

## Comments

- 23/12/2026, passage 1 : expert APPROVED_WITH_RESERVATIONS (A1 RÉDACTION : description des passes levées ; A2 RÉDACTION : population des distances au passeur ; A3 RÉDACTION : recoupement avec la gêne sans script ; A4 FACULTATIF : libellé « non détecté ») ; QC REFUSÉ (population des distances différente des deux côtés ; répartition du temps réel fausse ; recoupement sans script). Tout corrigé : `l193_distance_passeur.py` réécrit sur la même population, textes et registre repris. Suite non relancée : ce script n'est importé par aucun test.
- 23/12/2026, passage 2 : expert APPROVED (à surveiller : contrôle sur les adversaires réellement détectés, ajouté au contrat de D-77) ; QC VALIDÉ ; clôture VALIDÉ (`cloture.py decision`, base `5f0db6ad`, empreinte `ab9ad03a…`).
