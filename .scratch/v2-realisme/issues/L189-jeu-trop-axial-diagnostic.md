# L189: Jeu trop axial, ailiers et latéraux démarqués non servis (diagnostic, mesure seule)

**Status:** livré (21/12/2026), validé expert + QC ; mesure seule (aucun fichier de `v2engine/` ni de `tests/`), H1 et H2 positives, H3 négative, lot `L190` créé (DEC-221) ; lot de la phase 4 (attaque), joué en avance sur **dérogation du propriétaire du 21/12/2026** (règle 3, DEC-219) : « Oui, dérogation pour le diagnostic après L52a ». Dérogation valable pour ce seul ticket, et pour le seul diagnostic : tout correctif qui en sortirait reste en phase 4, sauf nouvelle dérogation écrite.

**Origine :** constat du propriétaire du 21/12/2026, pendant le `L52a` (situations de porteur au ras de la ligne très rares) : « le jeu est beaucoup trop axial, les ailiers et latéraux sont rarement servis même démarqués, il faut remédier à ça rapidement car il s'agit d'un des défauts les plus visibles ». Constat déjà fait le 21/11/2026 (`docs/INDICATEURS_V2.md`, section 56 : « les joueurs s'obstinaient dans l'axe alors que des solutions existaient sur les côtés »). Dettes voisines : D-51 (perception des défenseurs sur la ligne de passe), D-52 (passes choisies contre la propre lecture du passeur), toutes deux « rendez-vous phase 4 ».

**Place :** juste après la clôture du `L52a`, avant le `L52b`. **Blocked by :** `L52a` (ordre seulement). **Bloque :** rien dans la phase 2 ; nommera le porteur de la correction en phase 4.

**Ce que mesure le ticket (sans rien changer au jeu) :** combien de fois un porteur garde ou joue dans l'axe alors qu'un ailier ou un latéral est démarqué sur le côté ; si le porteur le voit (perception, mémoire) ; comment il évalue cette passe face à celle qu'il choisit (chance de passe, valeur, risque) ; et d'où vient l'écart (perception, évaluation de la passe vers le côté, bruit de Decisions ou goût du risque). Repères réels à chercher (part des attaques par les côtés, passes reçues par les latéraux et ailiers), ou « non trouvé ».

## Contrat (écrit avant la série)

Contrat : DEC-220 (avis de Fred, niveau 1, 21/12/2026), écrit avant la série. Seuils d'instrument, aucun n'est une constante produit. Sonde : `.scratch/v2-realisme/mesures/l189_sonde_axial.py`. Dérogation : DEC-219 (propriétaire, 21/12/2026 : « Oui, dérogation pour le diagnostic après L52a »).

- **Classification :** diagnostic, mesure seule (aucun fichier de `v2engine/` ni de `tests/`). Toute correction qui en sortira sera systémique (la cause, choix ou évaluation, se lit pour toutes les passes) et reste en phase 4. **Critère d'arrêt :** sonde valide sur les cinq contrôles ci-dessous ; une série de 100 matchs (graines 0 à 99, PC, 18 processus), graines 100 à 199 une seule fois si la puissance manque ou si l'issue est ambiguë ; chaque hypothèse classée sur les seuils ci-dessous, porteur nommé ; pas de troisième série, aucun seuil changé après lecture ; reconstitution du choix sous 100,0 % : aucune série, retour à Fred.
- **Effet à l'écran mesuré (DEC-187) :** un porteur dans l'axe ou un demi-espace, au milieu ou dans le dernier tiers, a un ailier ou un latéral seul sur son côté (personne à 9 m) et une passe sûre vers lui ; I1 compte combien de fois il le sert.
- **Population P** (unité : la décision du porteur, toutes les 0,5 s) : décision écrite au journal (`match._audit_free_player`), porteur de champ, au pied (jeu de première ou décision normale ; ni tête, ni coup franc ni remise), porteur hors des couloirs extérieurs (`couloirs.lane` ∉ `EXTERIEURS`), ballon au tiers médian ou offensif (`joueur_libre.zone_of`), au moins une **option de côté évidente** : coéquipier de poste AG, AD, LB, RB, LWB ou RWB, dans un couloir extérieur, sans adversaire à moins de 9 m (`bloc.FREE_M`), passe au sol réussie à au moins 0,7 (`off_ball.OPEN_LANE_PROBABILITY`), pas en position de hors-jeu (définition d'`obvious_options`). **Servie** : l'action est une passe (au sol, en l'air ou en profondeur) vers une option de côté évidente. **Option principale** : l'option de côté évidente de plus grande valeur réelle parmi les passes au sol évaluées, sinon la plus proche.
- **Strates rapportées :** tiers ; côté du ballon ou côté opposé ; ailier ou latéral ; mode (aucun, contre-attaque, conservation) ; porteur gêné ou non ; Decisions < 55, 55 à 75, > 75. **Sensibilités (non décisives) :** S1 tout coéquipier en couloir extérieur ; S2 libre à 5 m ; S3 tiers défensif compris ; S4 option évidente sur au moins deux décisions de suite du même porteur ; S5 ailier ou latéral libre à 9 m mais passe au sol sous 0,7, par tranche de distance (angle mort de l'instrument : renversement en l'air). **Contrôle P_ax :** part servie des options axiales évidentes (couloir non extérieur, plus près du but, mêmes conditions) sur les décisions qui en ont une.
- **I1 (décisif sur le « si ») :** part des décisions de P servies ; **I1e** par épisode (suite de décisions d'un même porteur, sans décision d'un autre joueur entre elles).
- **Échelle contrefactuelle (même décision, sans tirage) :** S0 choix sur la valeur réelle (marge de frappe comprise) ; S1 sur la valeur perçue (08d, conduites selon l'Anticipation, sans erreur gardée) ; S2 = S1 + goût du risque ; S3 = S2 + tirages notés (erreur gardée des conduites et erreur fraîche), égal au choix du moteur. I1 à chaque étape ; Δ08 = S1 − S0, Δrisque = S2 − S1, Δbruit = S3 − S2, Δtotal = S3 − S0, en points de I1.
- **I3, cause de l'option principale dans une décision non servie**, dans l'ordre : non vue (hors portée de Vision ou passe clé non repérée : H1 ; relance longue seule rapportée à part) ; hors-jeu perçu ; écartée en contre-attaque ; aucune passe au sol évaluée (geste) ; puis l'échelle : S0 ne sert pas le côté → **moins bien notée** (H2) ; S0 sert, S1 non → perception des adversaires ; S1 sert, S2 non → goût du risque ; S2 sert, S3 non → bruit de Decisions.
- **I4, pour « moins bien notée » :** écart de valeur réelle entre le choix S0 et l'option principale, en composantes additives (substitution dans l'ordre : chance et keep, danger de la case, espace devant le receveur, suite, plan, perte, zone saturée, rotation), recalculées par une copie de `decision._pass_option` contrôlée à 1e-9 près contre la valeur du moteur ; seulement quand le choix S0 est une passe au sol (ni en l'air, ni centre, ni en profondeur), part couverte rapportée.
- **Rapportés :** ce qui est joué à la place (`played_kind`, par tiers) ; passes par couloir visé et par tiers de largeur (22,7 m) ; entrées du porteur dans le dernier tiers par couloir et par tiers de largeur ; témoins buts et tirs. Repère réel (ordre de grandeur, jamais une cible ni une porte) : The Analyst (Opta), part centrale des occasions créées en jeu ouvert de 27,6 à 46,3 % selon les équipes (Premier League 2021-22), environ 37 % au centre et 63 % sur les côtés en moyenne (2025-26, extrait de recherche) ; occasions et tiers de largeur, pas passes et couloirs du moteur ; aucun repère trouvé sur la part des ailiers libres servis. Réalisé contre prévu (chance de passe à la décision contre issue) : non fait (hors du budget de 30 min fixé par Fred).
- **Issues (DEC-108), IC à 95 % par bootstrap par match (2 000 tirages, graine 20261221), sur les options principales des décisions non servies :**

| Hypothèse | Positive | Négative | Ambiguë |
|---|---|---|---|
| H1 perception : part non vue (hors portée + non repérée) | ≥ 20 % et borne basse ≥ 15 % | borne haute < 10 % | entre les deux |
| H2 évaluation : part « moins bien notée » | ≥ 50 % et borne basse ≥ 45 % | borne haute < 30 % | entre les deux |
| H3 choix : Δtotal | ≤ − 3 points, borne haute < 0 | IC dans [− 2 ; + 2] ou Δtotal > 0 | sinon |

  Sous-lecture de H2 positive (agrégat des écarts I4) : **H2a** omission du modèle si espace + suite + danger de la case font au moins 50 % de l'écart et la médiane de l'écart relatif est ≤ 0,25 ; **H2b** côté vraiment moins sûr si chance et keep + perte font au moins 50 % ; mixte sinon. Sous-lecture de H3 positive : un terme de l'échelle est porteur s'il vaut au moins 2 points en valeur absolue, IC hors de 0, et au moins 40 % de Δtotal ; signatures : bruit (perte qui décroît avec Decisions), goût du risque (perte seulement quand le choix est « risqué »).
- **Suites :** négatif (H1, H2, H3 négatives, ou H2b seule) : dette « jeu axial, cause hors de la décision du porteur » (démarquage et placement des ailiers et latéraux, angle mort S5), lot porteur `L45`, plus `L161` si S5 est massif ; aucun correctif. H1 positive : porteur de D-51 (perception, Vision) ; `L161` si concentrée côté opposé hors portée. H2a positive : lot créé (règle 2, fin de phase 4, avant `L144`) « valeur de la passe vers un receveur libre » (`_pass_option`, `receiver_space_danger` : espace du receveur non conditionné à `ahead` ni à la seule direction du but, suite qui intègre le centre ; touche `L39` si c'est le centre ; systémique ; constantes et contrôle R1 au propriétaire). H3 positive : porteur de D-52 (bruit ou goût du risque) ; 08d : porteur de D-51. Ambiguë : graines 100 à 199 une fois ; toujours ambiguë : dette regroupée avec D-51 et D-52.
- **Puissance** (sur les effectifs et les demi-largeurs seulement) : au moins 3 000 décisions P et 2 000 options principales non servies sur 100 matchs ; demi-largeur ≤ 3 points pour chaque part de cause, ≤ 1,5 point pour chaque Δ ; sinon graines 100 à 199, une fois.
- **Validation de la sonde (DEC-185), avant la série :** (1) empreintes identiques à `L188-l99-sonde-100.json` (moteur `fb274824`, inchangé depuis : `3a069b32` et `726c539b` sont des mesures seules) ; (2) reconstitution : choix S3 égal au choix du moteur dans 100,0 % des décisions (relais de `decision.PERCEPTION` qui rend les tirages du vrai générateur et note les `gauss`) ; (3) autotest en scène (porteur axial, ailier libre dans le couloir extérieur, axe couvert ; ailier hors de portée de Vision) ; (4) dix cas vérifiés à la main (5 servis, 5 non servis), composantes I4 recalculées ; (5) atteignabilité de chaque cause et de chaque étape, ou raison de l'inatteignabilité.

## Validation de la sonde (DEC-185), avant la série

- **Neutralité :** essai de 2 matchs (graines 0 et 1) : empreintes identiques à `L188-l99-sonde-100.json`, 2 sur 2 (`L189-neutralite-2.log`). Une première version recalculait la ligne de hors-jeu perçue (`offside.perceived_defence_line`, qui tire une erreur de lecture, `v2engine/offside.py:173`) : empreintes 0 sur 2 ; corrigée en relevant la valeur tirée par le moteur à la décision, puis neutre (contrôle par bissection sur un match de 15 min : sonde complète, sans le détail et match nu, mêmes empreintes).
- **Reconstitution du choix :** S3 égal au choix du moteur dans 100,0 % des décisions (3 981 sur 3 981 à l'essai, 19 544 sur 19 544 sur les graines 100 à 109) ; décomposition I4 retrouvée à 1e-9 près dans 100 % des cas tentés (1 559 et 8 670).
- **Autotest en scène :** porteur MC dans l'axe, ailier seul dans le couloir extérieur : à Vision 55 (ailier à 34,7 m, au-delà de la portée de 24,4 m), décision dans P, ailier non servi, cause « hors portée » ; à Vision 95 (ailier à 31,8 m, vu), étapes S0 à S2 servent l'ailier, S3 joue le soutien (cause « bruit de Decisions ») ; ailier marqué à 2,2 m : hors de P ; somme des composantes de la décomposition égale à l'écart. OK.
- **Cas vérifiés à la main :** 5 servis et 5 non servis, graines 100 à 109 (`L189-validation-exemples-100-109.log`) : géométrie recalculée sur 3 cas (distance au receveur, adversaire le plus proche, couloir, tiers, côté du ballon), somme des composantes I4 recalculée sur 3 cas (égale à l'écart S0 − option principale), cause lue sur les étapes pour les 10. 10 sur 10 identiques. Constat (non décisif) : la composante « espace » vaut 0 dans tous les exemples.
- **Atteignabilité :** à l'essai, atteintes : hors portée, non repérée, contre-attaque, moins bien notée, perception 08, goût du risque, bruit, et les quatre étapes. Non atteintes, avec la raison : « relance longue seule » (les relances longues ne sont envisagées que dans la zone de construction, alors que P exige le tiers médian ou offensif) ; « geste » (tout candidat reçoit une passe au sol évaluée, `evaluate_options` ; inatteignable par construction hors coup franc, exclu de P) ; « hors-jeu perçu » (une option évidente n'est pas en position de hors-jeu ; seule l'erreur de lecture de la ligne peut la faire juger hors-jeu : rare).
- **Essai vu avant la série (DEC-185, point 4) :** l'essai de neutralité (graines 0 et 1, dans la série) a affiché ses indicateurs ; les seuils (DEC-220) étaient rendus par Fred avant lui et ne changent pas.
- **Empreinte de la sonde :** sha256 `1c102ed5cbef…`, code figé pour la série (moteur `726c539b`, sans fichier de `v2engine/` modifié).

## Résultat (21/12/2026)

Données `.scratch/v2-realisme/mesures/L189-base-100.json`, journal `L189-base-100.log` (100 matchs, graines 0 à 99, PC, 18 processus, 15,4 min ; sonde `1c102ed5cbef…`). **Validité :** empreintes identiques à `L188-l99-sonde-100.json` 100 sur 100 ; reconstitution du choix 192 691 décisions sur 192 691 (100,0 %) ; décomposition I4 retrouvée dans 86 201 cas sur 86 201. **Puissance tenue :** P 60 642 décisions (606 par match), 50 036 non servies ; demi-largeur maximale 1,9 point (causes) et 0,5 point (Δ). Témoins (moteur inchangé) : buts 5,97, tirs 35,46 par match.

| Indicateur | Valeur [IC 95 %] |
|---|---|
| **I1** servie (décision) | **17,5 % [17,0 ; 18,0]** |
| I1e servie (épisode, 46 901 épisodes) | 22,6 % [22,0 ; 23,3] |
| Échelle I1 : S0 / S1 / S2 / S3 | 17,5 / 17,0 / 17,0 / 17,5 % |
| Δ08 ; Δrisque ; Δbruit ; **Δtotal** | − 0,4 [− 0,6 ; − 0,3] ; − 0,0 [− 0,1 ; − 0,0] ; + 0,5 [0,0 ; + 1,0] ; **0,0 [− 0,5 ; + 0,5]** point |
| Causes (non servies) : hors portée ; non repérée ; contre-attaque | 26,5 % [24,5 ; 28,3] ; 0,1 % ; 0,3 % |
| **moins bien notée** ; perception 08 ; goût du risque ; bruit | **61,9 % [59,9 ; 63,8]** ; 1,2 % ; 0,1 % ; 10,1 % [9,6 ; 10,5] |
| I4 (16 064 cas, 51,9 % des « moins bien notée ») : case ; suite ; plan ; chance et keep ; perte ; rotation ; zone saturée ; espace | + 51,5 % ; + 18,6 % ; + 16,7 % ; + 11,4 % ; + 1,4 % ; + 1,3 % ; − 0,8 % ; 0,0 % (non nulle dans 38 cas) |
| Écart relatif médian (I4) | 0,295 |

Strates (I1) : tiers médian 19,5 %, offensif 11,8 % ; côté du ballon 20,1 %, opposé 11,6 % ; ailiers 28,3 %, latéraux 14,9 % ; Decisions < 55 13,5 %, 55 à 75 18,3 %, > 75 16,2 %. Signatures du bruit : Δtotal − 2,4 points [− 3,6 ; − 1,2] à Decisions < 55, + 3,2 [+ 2,1 ; + 4,3] au-dessus de 75 (le bruit sert le côté chez les bons décideurs, qui sinon le notent moins bien : « moins bien notée » 77 %) ; choix S2 « risqué » (5,9 % de P) : Δrisque − 0,9 point. Sensibilités : S1 17,6 %, S2 (libre à 5 m) 19,3 %, S3 17,7 %, S4 (deux décisions de suite) 15,7 % ; S5 (ailier ou latéral libre à 9 m, passe au sol < 0,7) : 723 situations par match, servies 0,8 à 3,1 % selon la distance ; P_ax (5 177 décisions avec aussi une option axiale évidente) : côté servi 13,6 %, axe servi 29,6 %. Joué à la place : conduite 31,8 %, passe en retrait 26,5 %, passe vers l'avant 18,3 %, latérale 19,3 %. Structure (jeu ouvert) : passes par tiers de largeur 24,9 / 50,4 / 24,7 % ; reçues par ailiers et latéraux 32,9 % ; entrées dans le dernier tiers par tiers de largeur 25,7 / 49,9 / 24,4 %. Repère réel (ordre de grandeur, pas une cible) : environ 37 % des occasions créées depuis le tiers central (The Analyst, Premier League 2025-26) ; définitions différentes (occasions, pas passes).

Descriptif hors contrat (demandé par Fred pour nommer les porteurs) : options non vues réparties côté du ballon 49 %, côté opposé 51 % ; 87 % de latéraux ; 45 % à moins de 30 m.

**Issue (règle du contrat) :** H1 **positive** (26,6 % [24,6 ; 28,5] ≥ 20 %, borne basse ≥ 15 %) ; H2 **positive** (61,9 % [59,9 ; 63,8] ≥ 50 %, borne basse ≥ 45 %), sous-lecture **mixte** (espace + suite + case 70,0 % ≥ 50 % mais médiane 0,295 > 0,25 ; chance et keep + perte 12,8 %) ; H3 **négative** (IC de Δtotal dans [− 2 ; + 2]). À l'écran : un porteur dans l'axe sert son ailier ou son latéral seul moins d'une fois sur cinq ; quand il ne le fait pas, il l'a vu mais juge sa passe dans l'axe, en retrait ou sa conduite plus intéressante, parce que la case du côté vaut moins dans la grille de danger et que ni l'espace libre devant l'ailier ni le centre qu'il pourrait donner ne sont comptés ; une fois sur quatre, il ne l'a pas vu (au-delà de la portée de sa Vision, surtout des latéraux).

**Suite :** « mixte » n'avait pas de suite écrite au contrat (trou reconnu par Fred) ; Fred (niveau 3) recommande l'option (a) ; décision du propriétaire du 21/12/2026 (DEC-221) : « Créer le lot comme Fred le recommande » : lot `L190` « valeur de la passe vers un receveur libre » créé en fin de phase 4, avant `L144` (règle 2), diagnostic d'abord, grille xT hors de portée, systémique. H1 : porteur de D-51 (Fred, niveau 1 ; pas `L161`, pas de concentration côté opposé), dette distincte D-58 « coéquipiers non vus ». H3 négative : rien pour D-52, qui reste ouverte sur sa propre population (passes 2+) ; le bruit défavorise le côté chez les joueurs à Decisions < 55, comportement lié à l'attribut, sans porteur.

**Décisions de Fred :** DEC-220 (contrat, niveau 1) ; DEC-221 (H1 niveau 1 ; H2 niveau 3, tranché par le propriétaire).

**Points à vérifier à l'écran :** aucun changement de jeu ; à l'occasion d'un visionnage, un latéral seul à hauteur du porteur ignoré au profit d'une passe en retrait ou d'une conduite (`L190`).

## Estimation

| Poste | Durée |
|---|---|
| Analyse et contrat (avis de Fred) | 40 min |
| Sonde et validation (DEC-185) | 1 h 20 |
| Lecture, documentation, porteur nommé | 40 min |
| **Total (travail effectif)** | **2 h 40** |

Confiance : faible (périmètre de la sonde à fixer avec Fred). Temps machine, non compté : une série de 100 matchs (environ 10 min).

Durée réelle : 3 h 05 contre 2 h 40 estimées (+ 16 %, sous le seuil de 30 %) : analyse et contrat 45 min, sonde et validation 1 h 35 (reconstitution exacte du choix, tirage caché de la ligne de hors-jeu trouvé par bissection), lecture, second avis de Fred et documentation 45 min. Temps machine : série de 15,4 min, essais 6 min, suite complète à part.

## Acceptance criteria

- [x] Dérogation citée (DEC-219) ; aucun fichier de `v2engine/` ni de `tests/` dans le diff
- [x] Contrat écrit avant la série : classification, critère d'arrêt, hypothèses et issues (DEC-108, DEC-220)
- [x] Sonde validée avant la série (DEC-185) : neutralité, reconstitution du choix à 100,0 %, autotest, 10 cas à la main, atteignabilité
- [x] Série de 100 matchs (PC, graines 0 à 99) : H1 et H2 positives, H3 négative, puissance tenue
- [x] Porteur de la correction nommé : lot `L190` créé (règle 2, DEC-221, décision du propriétaire) ; H1 au porteur de D-51, dette D-58 créée
- [x] Suite complète passée : PC, 21/12/2026, en parallèle (`-n 18`), 7 min 31 : 4 570 passés, 5 ignorés (tests NLG), égal à l'attendu après le `L188`
- [x] Durée réelle relevée : 3 h 05 contre 2 h 40 (+ 16 %), `docs/agents/suivi-estimations.md`

## Comments

- 21/12/2026, Claude : contrat de Fred (DEC-220) ; série de 100 matchs ; H2 « mixte » hors contrat soumise au propriétaire (Fred niveau 3) : « Créer le lot comme Fred le recommande » (DEC-221), `L190` créé.
- 21/12/2026, passage 1 : expert APPROVED_WITH_RESERVATIONS (A1 FOND : la suite surestimait la portée de `L190`, la case de la grille xT faisant 51,5 % de l'écart décomposé hors de son champ, environ 11 % des options non servies directement concernées ; acceptée par le propriétaire le 21/12/2026 : « Accepter A1 » ; correction documentaire dans `L190` et DEC-221 ; A2 FACULTATIF décomposition dans l'autre ordre, notée dans `L190` ; A3 FACULTATIF découpage de `L190` au lancement) ; QC VALIDÉ (remarque non bloquante : essai de neutralité vu avant la série, déclaré) ; clôture VALIDÉ (`cloture.py decision`, base `726c539b`, empreinte `3d8da07c…`, réserves acceptées).
