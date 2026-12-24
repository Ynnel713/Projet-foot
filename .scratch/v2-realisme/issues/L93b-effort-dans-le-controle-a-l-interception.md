# L93b: L'effort dans le contrôle à l'interception (correctif à la cause)

**Status:** livré (23/12/2026), validé expert + QC ; clos sans correction, mesure seule (aucun fichier de `v2engine/` ni de `tests/`), DEC-243 ; dettes D-75 et D-76 ; phase 2 (défense).

**Origine :** `L93a` (22/12/2026, mesure seule, 100 matchs, PC, `L93a-base-100.log`) : 95,0 % [93,1 ; 96,7] des interceptions difficiles (ballon à 14 m/s ou plus, défenseur au bout de sa portée, lancé ou de côté) sont contrôlées proprement, autant que les interceptions faciles (Sd − Sf − 1,1 point [− 3,4 ; + 1,0]). Cause établie par lecture : la difficulté du contrôle (`possession.control_difficulty`, `v2engine/possession.py:337-339`) ne lit ni l'écart au contact, ni la vitesse du joueur, ni l'angle.

**Blocked by :** `L93a` (livré). **Bloque :** la porte 2 (`L54`).

**Ce que le ticket doit changer à l'écran :** un défenseur qui coupe une passe appuyée en extension, lancé ou de côté, ne la garde plus au pied presque à coup sûr : il la dévie plus souvent, et le ballon repart libre. Une passe lente coupée de face reste maîtrisée.

**Cadre fixé par le `L93a` (DEC-224) :**
- Un seul chemin : la probabilité de contrôle (`control_probability`) et, à l'échec, le contrôle raté existant (`missed_control_velocity`) ; jamais `possession.deflect` en plus (une couche de plus, registre `docs/REGISTRE_COUCHES_V2.md`).
- À décider avant le code, avec Fred (niveau 3 probable) puis le propriétaire : forme du terme d'effort (écart au contact rapporté à la portée, vitesse du joueur, angle) ; s'il vaut pour toute réception ou pour le seul contact non préparé (les réceptions visées se contrôlent aujourd'hui pareil à vitesse égale) ; attribut qui l'atténue (First Touch, Technique, Anticipation : risque de double comptage avec la lecture de passe et la portée du lecteur, `docs/CARTE_ATTRIBUTS_V2.md`) ; direction et vitesse du ballon après une interception manquée (aujourd'hui moitié de sa vitesse, 20 à 60° d'écart : une seule touche en 100 matchs vient d'une interception manquée).
- Constantes produit au propriétaire avant le code ; aucun repère réel trouvé pour la part d'interceptions maîtrisées (données ouvertes StatsBomb : calcul facultatif).
- Volumes (touches, corners) : garde de non-dégradation lue en bande, jamais une cible (règle d'or).

**Contrat d'acceptation (à écrire au lancement, avant le code) :** classification (systémique) ; critère d'arrêt ; base = `L93a-base-100.json` (même sonde) ; effet attendu et indicateur (I1 du `L93a`, part contrôlée en Sd) ; batterie de non-dégradation (12 indicateurs) et gardes des dettes (`docs/agents/portes.md`) ; témoins buts, tirs, face-à-face (règle 4).

## Lancement (23/12/2026) : repère réel cherché avant tout code

**Base moteur (M2) :** sonde `.scratch/v2-realisme/mesures/l93b_sonde.py` (celle du `L93a`, plus la difficulté, First Touch effectif et le déséquilibre à chaque contact) ; neutralité 2 matchs sur 2 (empreintes de `L93b-essai-2.json` comparées à `L192-empreintes.log`) ; série de 100 matchs lancée le 23/12/2026 (`L93b-base-100.json`). Une première série, arrêtée au tiers par Claude pour ajouter ces champs, n'a rien produit.

**Essais réels (SkillCorner, 20 matchs d'A-League, `l93b_reel_interceptions.py`, `l93b_reel_deviations.py`, `l93b_reel_effort.py`) :** 74,5 % d'interceptions propres, sans lien visible avec la course, l'angle ou l'écart latéral. **Chiffre retiré** : Fred a relevé que des coéquipiers proches et des gestes joués (dégagements, tirs) y comptaient comme des contrôles ratés.

**Avis de Fred (niveau 3) :** pas de terme d'effort (aucun appui réel, pas réfuté non plus : bruit de position de 0,5 à 1 m) ; un seul terme « contact non préparé » (ballon au sol destiné à un autre, passe adverse) dans `control_difficulty`, comparé à First Touch par la loi existante ; constante calée sur le repère réel, au propriétaire. Règle écrite avant M1 : borne haute de l'intervalle du repère sous 0,90 → correctif ; sinon → clore en dette, retour au propriétaire.

**M1, repère corrigé (`l93b_reel_m1.py`, `L93b-reel-m1-20.log`) :** témoin de bruit en échec. Cassures de trajectoire près d'un adversaire 119 sur 579 passes (20,6 %), près d'un coéquipier non receveur 144 sur 359 (40,1 %). Selon la règle écrite, le bruit retiré laisse 0,997 [0,991 ; 1,000] : **correctif non justifié par cette source.** Sans retrait du bruit : 0,749 [0,711 ; 0,786]. Lecture après coup, sans valeur de verdict : le témoin mélange le bruit et de vrais ratés de coéquipiers (passes abouties : 5 sur 91 cassures près d'un coéquipier, 17 sur 309 près d'un adversaire, `L93b-complements.log`) ; avec 5 % de bruit, le repère serait voisin de 0,79. La source ne permet pas de trancher entre 0,75 et 1. Les 30 cassures à vérifier à la main (demande de Fred) ne l'ont pas été : le témoin échoue avant.

**Règle de lecture StatsBomb (écrite le 23/12/2026, avant de télécharger les événements ; accord du propriétaire sur le téléchargement : « Oui, télécharge ») :** Ligue 1 2015/16, 60 premiers matchs par identifiant, `l93b_statsbomb.py`. Unité : premier contact adverse après une passe au sol du jeu courant (hors gardien), comme S1. Pris : interception gagnée, ou réussie et rejouée par le même joueur ; récupération réussie. Manqué : interception perdue ou passée à un autre joueur, passe contrée (`Block`), récupération ratée, contrôle manqué juste après. Dégagement ou autre geste joué directement : hors du compte. **Décisif : T_tout** (interceptions, contres et récupérations), car le terme de Fred s'appliquerait à tous ces ballons dans le moteur. Borne haute de l'intervalle sous 0,90 : correctif, calé sur T_tout ; sinon : clôture en dette. Les deux parts plus étroites sont rapportées, jamais décisives. Réserve connue : des passes à peine touchées peuvent manquer à l'annotation (T surestimé).

**Résultat StatsBomb (23/12/2026, `L93b-statsbomb-60.log`) :** T_tout 0,436 [0,414 ; 0,455] sur 1 937 cas : borne haute sous 0,90, défaut confirmé. Lectures après coup, sans valeur de verdict (`L93b-statsbomb-sensibilite.log`) : 0,51 avec les ballons rejoués en une touche, 0,68 sans les passes contrées.

**Base moteur (série `L93b-base-100.json`, lue par `l93b_calage.py`, `L93b-calage.log` ; 100 matchs, PC, empreintes 100 sur 100 égales au `L191`) :** contacts adverses non préparés 128,0 par match, contrôlés 95,5 %, contre 43,4 contacts réels par match (gestes en une touche et dégagements compris, remises en jeu exclues ; raccord avec les 2 852 du journal principal : `L93b-statsbomb-sensibilite.log`). **Calage (`L93b-calage.log`) :** T 0,436 donne D = 56 ; un joueur sous 50 en First Touch ne garderait que 9 % de ces ballons ; 72 ratés par match, contre environ 6 aujourd'hui dans le moteur et 18 au réel (selon T_tout).

**Avis final de Fred (niveau 3), qui s'écarte de la règle écrite :** pas de D ; clore en dette et diagnostiquer d'abord pourquoi l'adversaire touche environ trois fois trop de passes par match (lien D-21). **Corrigé par la réserve A1 de l'expert :** rapporté aux passes au sol, environ 10 % touchées (128 sur environ 1 250, dénominateur reconstitué, `L93b-complements.log`) contre 7,5 % au réel (43,4 sur 575,5) ; rapport voisin de 1,4.

**Décision du propriétaire (23/12/2026) : « Clore »**, en réponse à : clore le `L93b` en dette et créer le diagnostic avant la porte 2, ou essayer la constante à 56. DEC-243 : règle écrite écartée (elle donnait D = 56), aucun code. Dettes D-75 (interception presque toujours maîtrisée) et D-76 (trop de passes touchées par l'adversaire). Le diagnostic est inscrit dans D-76, à faire avant la porte 2 ; son fichier ticket se crée à son lancement (DEC-108).

**Classification :** la cause est systémique ; ce ticket se clôt en mesure seule (clôture allégée). **Critère d'arrêt :** règle du repère à 0,90 (tenue, en faveur du correctif), puis constante refusée par Fred et par le propriétaire.

**Points à vérifier à l'écran :** aucun, le jeu ne change pas.

## Estimation

| Poste | Durée |
|---|---|
| Analyse et contrat (Fred, constantes au propriétaire) | 1 h |
| Développement | 1 h |
| Tests (scène « passe rapide coupée au bout de la portée contre passe lente de face ») | 45 min |
| Intégration et vérifications (série avant/après, batterie, registre des couches) | 1 h |
| **Total** | **3 h 45** |

Confiance : faible (forme du terme d'effort et attribut à trancher). Temps machine à part : série de sonde après (environ 15 min), série `bench_series` avant/après (environ 10 min chacune), suite complète (environ 8 min).

Durée réelle : 45 min environ, clôture comprise, contre 3 h 45 (− 80 %) : pas de développement, le ticket s'arrête avant le code. Machine à part : série de 100 matchs (13 min), une série arrêtée au tiers, suite complète.

## Acceptance criteria

- [x] Contrat et règles de lecture écrits avant chaque mesure décisive, avis de Fred (trois passages) ; constante soumise au propriétaire, non retenue
- [x] Repère réel cherché : SkillCorner (échec du témoin de bruit), puis StatsBomb (60 matchs)
- [x] Base du moteur remesurée (100 matchs, PC, empreintes 100 sur 100 égales au `L191`)
- [ ] Scène et mesure après, registre des couches, test 99 contre 11 : sans objet (aucun code)
- [x] Suite complète passée : PC, 23/12/2026, en parallèle (`-n 18`) : 4619 passed, 5 skipped in 369.49s (0:06:09) ; attendu 4 619 passés, 5 ignorés (après le `L192`)

## Comments

- 23/12/2026, passage 1 : expert APPROVED_WITH_RESERVATIONS (A1 FOND : rapporter les contacts au nombre de passes ; A2 RÉDACTION : calcul de sensibilité sans script ; A3 RÉDACTION : « contre environ 5 » ambigu ; A4 FACULTATIF : base remesurée, Sd − Sf = − 2,3 points [− 4,4 ; − 0,1], effet prévu de la vitesse du ballon) ; QC REFUSÉ (source de 128,0 mal citée ; 43,4 sans script ni raccord). A1 acceptée par le propriétaire (« J'accepte ») et appliquée ; A2, A3 et points du QC corrigés (`l93b_statsbomb.py --sensibilite`, `L93b-complements.log`).
- 23/12/2026, passage 2 : expert APPROVED (A5 et A6 FACULTATIF : journal de compléments sans script ; motif principal de l'abandon de D = l'effet par joueur) ; QC VALIDÉ (à confirmer au diagnostic de D-76 : dénominateur du moteur) ; clôture VALIDÉ (`cloture.py decision`, base `89775235`, empreinte `35549f73…`).
