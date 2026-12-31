# L27c: Après une passe vers l'avant, nos joueurs montent deux fois trop

**Status:** livré (31/12/2026), validé expert + QC ; mesure seule, aucune forme retenue, aucun code moteur ; phase 4 (attaque, collectif) ; choisi par Fred après le retrait du `L206` et du `L207` (DEC-362), au titre de la délégation du propriétaire du 30/12/2026 : « Continue le ticket seul puis enchaine automatiquement avc le suivant. Je valide automatiquement toutes les recommandations des experts donc ne me sollicite pas. »

**Origine :** D-143, `L48a` : en 2 s, les cinq partenaires les plus proches du passeur avancent de 2,52 m contre 1,21 au réel, écart 1,31 [1,08 ; 1,55].

**Ce que verrait le spectateur, si la règle tenait :** l'équipe ne s'élance plus d'un bloc dès que la passe part ; elle accompagne le ballon une fois contrôlé.

**Cause soupçonnée dans le code :** la ligne avec ballon suit la moitié de l'avance du ballon (`bloc.LINE_BALL_FOLLOW` = 0,5), à chaque pas, vol compris ; seul le retard dû à Teamwork la freine.

**Interdit** (DEC-362) : réintroduire sous un autre nom les règles des `L206`, `L207`, `L190c`, `L27a` ou `L27b` ; toucher à la largeur ; imposer une distance entre partenaires ; essayer deux formes ou deux valeurs.

**Classification :** systémique (place de toute l'équipe avec ballon). **Critère d'arrêt :** ci-dessous ; un seul essai, sans seconde forme.

**Dettes portées :** D-143. Lues : D-135, D-136, D-141, D-144, D-148.

## Étape 1 : mesure (contrat écrit avant toute lecture d'écart)

`scripts/sonde_montee_partenaires.py` : mêmes passes et mêmes partenaires qu'au `L48a`, avance de 2 s avant à 4 s après le départ ; nos passes repesées sur les vraies (gain du ballon : moins de 5 m, 5 à 12, plus ; tiers du passeur). 36 matchs neufs, graines 13000 à 13035, GitHub ; 20 vrais matchs (SkillCorner).

| Résultat à 2 s | Suite |
|---|---|
| Excès sous 0,65 m, ou intervalle touchant 0 | dette, pas de code |
| Les partenaires « à leur place » (tenir sa place, garde, replacement) en portent la moitié ou plus | une forme, ci-dessous |
| Les partenaires « en appel » en portent la moitié ou plus | dette au `L47` (D-136), pas de code |
| Ni l'un ni l'autre | cause dispersée, dette |

Part d'un groupe : (son avance − l'avance réelle moyenne) × sa part des partenaires, sur l'excès ; les trois parts font 1 ; la valeur centrale décide, l'intervalle est rapporté. Le réel n'a pas de rôle : c'est la moyenne réelle qui sert de repère à tous. **Penchant déclaré** : les joueurs à leur place font environ 80 % des partenaires ; si tous montent trop de la même façon, ils portent 80 % de l'excès. Ce verdict voudra dire « leur place est la cause la plus répandue », pas « ils montent plus que les autres » ; l'excès par joueur de chaque groupe est affiché.
Si l'excès lu avec les places réelles estimées touche 0, l'excès principal peut venir du tri de la caméra : dette, pas de code.

**Forme, choisie par cette règle, dans cet ordre :**
1. **Suivi plus faible** : la pente « mètres de ligne par mètre de ballon » (médiane des quatre joueurs de champ les plus reculés, porteur entre 10 et 80 m, possession de 5 s ou plus, à match **et équipe** égaux, mêmes hauteurs du porteur des deux côtés) est lue deux fois : tous les points, puis les seuls instants où la caméra voit les quatre derniers. Il faut, **aux deux lectures** : notre propre pente entre 0,40 et 0,60 (consigne 0,5) ; la vraie, borne haute sous 0,5 ; le rapport vraie sur nôtre, borne haute sous 1. `LINE_BALL_FOLLOW` devient alors 0,5 × le plus grand des deux rapports (la correction la moins forte), arrondi à 0,01.
2. **Sinon, trop tôt** : l'excès grandit plus vite pendant le vol qu'après le contrôle, **et** plus vite qu'avant la passe, les deux de façon établie (vitesse de l'excès en m/s). Un excès à vitesse constante n'est pas « trop tôt » ; un excès déjà là avant la passe est un élan que cette forme ne vise pas. La ligne garde alors la hauteur lue au départ de la passe jusqu'au contrôle. Aucune constante.
3. **Sinon** : dette.

**Validité** : 36 graines, 20 vrais matchs ; empreintes égales à des matchs sans sonde ; excès sans repesage (définition du `L48a`) dans le même sens que l'excès repesé, sinon arrêt.
**Puissance** : commande `puissance`, sans aucun écart affiché ; lecture seulement si 0,65 m est vu 8 fois sur 10 (0,615 sur un essai de 4 matchs courts, relevé non conservé, à relancer sur les 36). Aucune puissance calculée pour les règles de forme : un « non établi » y mène à la dette, jamais au code.
**Limites** : la caméra écarte la moitié des vraies passes (passeur et partenaires vus au départ et à 2 s ; au réel les cinq partenaires sont donc choisis parmi les joueurs vus) ; à − 2 s, à la réception et à + 4 s, places estimées comprises ; à + 4 s, 295 vraies passes de moins ; quand le porteur est haut, la caméra voit rarement les derniers défenseurs (39 % des points sur 4 matchs, relevé du contrôle de sonde non conservé ; 45 % sur les 20) ; rôles lus au départ de la passe ; la pente est une association.

**Contrôle fait** : les 2 318 vraies passes du `L48a` retrouvées ; 29 tests ; empreinte égale sans la sonde (graine 12100, 8 min).

## Étape 1 : résultat (31/12/2026, `mesures/L27c-montee.log`, branche `mesure/l27c`) : ampleur du suivi écartée, délai non testé, pas de code

36 matchs (13 760 passes vers l'avant), 20 vrais (2 318). Validité tenue : empreinte de la graine 13000 égale à celle d'un match nu ; excès sans repesage + 1,29 m, même sens. Puissance : 0,386 m visible 8 fois sur 10, pour 0,65.

| Avance des cinq partenaires (m) | Moteur, repesé | Réel | Écart |
|---|---|---|---|
| 2 s avant la passe | − 1,25 | − 0,11 | − 1,14 [− 1,33 ; − 0,94] |
| à la réception | + 1,52 | + 0,59 | + 0,93 [0,77 ; 1,07] |
| à 2 s | + 2,76 | + 1,21 | **+ 1,55 [1,28 ; 1,82]** |
| à 4 s | + 6,00 | + 2,94 | + 3,07 [2,47 ; 3,64] |

- **Cause** : les joueurs à leur place portent 75 % de l'excès, pour 78 % des partenaires ; par joueur, ils montent trop autant que ceux en appel (+ 1,49 contre + 1,68 m). Toute l'équipe monte trop, comme le penchant déclaré le laissait prévoir.
- **Forme 1, suivi du ballon : refusée, et à l'envers.** Tous les points : la nôtre 0,537, la vraie **0,620** [0,605 ; 0,632]. Quatre derniers vus : 0,609 (hors de la bande de lecture) contre 0,838. La vraie ligne suit le ballon plus que la nôtre ; baisser `LINE_BALL_FOLLOW` éloignerait du réel.
- **Forme 2, trop tôt : refusée.** L'excès grandit de 0,57 m/s avant la passe, 0,74 pendant le vol, 0,84 après le contrôle : pendant moins après − 0,10 [− 0,16 ; − 0,03]. Il ne naît pas au départ de la passe.
- **Suite selon la règle** : aucune forme, dette. Étapes 2 et 3 sans objet.

- **Ce qui est écarté, et ce qui ne l'est pas** (réserve A1 de l'expert) : l'**ampleur** du suivi du ballon par la ligne est écartée. Son **délai** n'est pas testé : la hauteur visée est recalculée à chaque pas sur la place du ballon, seul Teamwork la retarde (0 à 1,5 s), et la pente se lit en possession posée, pas sur 1 ou 2 s.
- Autres conditions du contrat, remplies : excès avec les places réelles estimées + 1,32 [1,12 ; 1,52] ; forme 2, vol moins avant la passe + 0,17 [0,10 ; 0,25] (l'autre condition échoue).

**Lecture ajoutée après le verdict, sans vote** (`l27c_ballon.py`, `L27c-ballon.log` ; 4 de nos matchs, graines 12100 à 12103, 1 521 passes, sans repesage ; script sans test ; corrigée à la revue, B1 : la prise de balle se lit au départ de la passe, 3,58 → 3,52 m) :
- **Porteur** : il avance de 3,52 m contre 1,05 entre sa prise de balle et sa passe, pour une durée voisine (1,61 contre 1,53 s) ; après la passe, le ballon avance autant (à 2 s + 7,8 contre + 7,4 m).
- **Réponse des partenaires** : de 2 s avant à 2 s après, ils montent de **0,39 m par mètre gagné par le ballon contre 0,20** au réel [0,15 ; 0,25]. À court terme ils répondent deux fois plus, alors qu'en possession posée leur ligne suit moins : compatible avec une vraie équipe qui suit autant, mais plus tard. Hypothèse, non établie.
- Aucun des deux ne suffit seul : à lire ensemble (D-151, D-143).

## Étape 2 : levier (sans objet)

100 matchs exploratoires, dans le processus de mesure. Code seulement si l'excès baisse de façon établie et si chaque critère et chaque garde ci-dessous a au moins 80 % de chances de tenir, calcul écrit ici.

## Étape 3 : code et série, graines 0 à 99 puis 100 à 199 (sans objet)

| | Critère |
|---|---|
| V1 | excès d'avance à 2 s : baisse établie |
| V2 | avance à 2 s pas plus loin sous le réel que la base n'est au-dessus |
| V3 | gain encore établi à 4 s |

Mi-chemin vers le réel : objectif rapporté. **Gardes** : batterie, dettes, « 99 contre 11 », suite complète ; attaquant laissé seul, course inutile, hors-jeu, course rapide, changements et allers-retours de rôle (D-148) ; partenaire le plus proche du porteur (D-135) et largeur (D-141). La batterie se lit **par match**, seuils inchangés ; hors bande par match mais dans la bande pour 1 000 passes : volume expliqué, dette (DEC-359) ; hors bande dans les deux : comportement. Témoins : buts, tirs, passes.

**Arrêt** : critère manqué ou garde de comportement sortie sur les deux tranches : retrait. Une seule des deux : les 200 réunies décident. Retrait : D-143 en dette, rendez-vous porte 4. Chance de garder du code, toutes étapes comprises (Fred) : environ une sur trois.

## Estimation

Étape 1 : contrat et sonde 1 h, lecture et clôture 45 min. Étapes 2 et 3, si elles s'ouvrent : 2 h de plus. **1 h 45 à 3 h 45**, confiance faible. Machine à part : série 20 à 30 min, puis environ 2 h 30 si code.

**Durée réelle** : environ 1 h 40 pour 1 h 45 (refus avant le code ; − 5 %), approchée. Machine à part : série 25 min, suite complète.

## Décisions de Fred

- DEC-363 : arrêt prévu par le contrat ; aucune décision nouvelle de Fred.
- DEC-362 (niveau 3) : choix du ticket et contrat ; couverte par la délégation du propriétaire.

## Acceptance criteria

- [x] Contrat écrit avant lecture, contrôle de sonde fait
- [x] Étape 1 lue, suite choisie par la règle
- [x] Sans objet, pas de code : aucune forme retenue par la règle
- [x] Tests, suite complète, tableau des tickets restants

## Comments

- 31/12/2026, Claude : créé après la décision de Fred.
- 31/12/2026, contrôle de sonde, passage 1 : `À CORRIGER` (vraie ligne souvent estimée, pente mêlant les deux équipes, « trop tôt » presque acquis d'avance, penchant de la règle des rôles, contrôle de validité absent). Tout corrigé avant toute lecture.
- 31/12/2026, contrôle de sonde, passage 2 : `SÉRIE POSSIBLE`. **Tranché avant l'envoi** : la bande 0,40 à 0,60 de notre propre pente est gardée, lecture la plus prudente. Vu sur l'essai (4 matchs de 12 min, moteur seul, relevé non conservé) : 0,55 sur tous les points, 0,63 sur la répartition « quatre derniers vus » ; si la série le confirme, la forme 1 est illisible et n'est pas retenue. Puissance de l'essai instable (0,615 puis 0,411 m) : seule celle des 36 matchs compte. Forme 2 : environ 0,40 m/s visible 8 fois sur 10 sur l'essai ; « non établi » voudra dire « non démontré ».
- **31/12/2026, revue, passage 1.** Expert : APPROVED_WITH_RESERVATIONS. A1 (fond) : « la ligne n'est pas la cause » trop large ; corrigé partout (ampleur écartée, délai non testé) et mesuré sans vote ; dans le champ de la délégation du 30/12/2026, qui nomme « le suivant » : ce ticket. A2, A3 (rédaction) et A4 (facultatif) : faits. Contrôle qualité : REFUSÉ. B1 : prise de balle du passeur relue 4 s après, passes rejouées écartées chez nous seulement ; corrigé, relu. Remarques F1 à F4 et F6 : 9 tests ajoutés, puissance rendue bloquante ; la lecture des 36 matchs, rejouée, est identique au caractère près.
- **31/12/2026, revue, passage 2.** Expert : APPROVED, sans réserve ; contrôle qualité : VALIDÉ. Clos sans code. La délégation du propriétaire s'arrête ici.
