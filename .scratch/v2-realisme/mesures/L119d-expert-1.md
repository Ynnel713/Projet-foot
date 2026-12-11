Ticket : v2-realisme/L119d
Empreinte : 6ed0e75acab56e7aeac0d3b72d35242e4c382a1118c8b0ee91c7ff9b0205f7ac
Verdict : APPROVED
Résumé : La définition corrigée des joueurs figés est juste et cohérente entre la sonde du bloc et la sonde des figés. Le rejeu et la série officielle concordent (14,04 et 14,1 par match). L'écart au critère d'arrêt est expliqué par un argument logique correct. Le moteur n'est pas touché, et la réserve comme les conditions du propriétaire sont écrites fidèlement.

## Identification
- **Périmètre (clôture allégée, mesure seule)** : `scripts/sonde_bloc.py` (règle des figés), `scripts/sonde_figes.py` (`counted_now`, contrôle) et `tests/test_sonde_figes.py`. S'y ajoute le texte des tickets L119d, L119, L121 et L105. `v2engine/` n'est pas dans le diff (C:\Users\olivi\AppData\Local\Temp\claude\s\918383094427\scratchpad\L119d-diff.patch).
- **Mesures lues** :
  - C:\simulafoot\.scratch\v2-realisme\mesures\L119d-rejeu.py et C:\simulafoot\.scratch\v2-realisme\mesures\L119d-rejeu.log ;
  - C:\simulafoot\.scratch\v2-realisme\mesures\L119d-bloc-100.log (le .json tient sur une seule ligne de plus de 3 Mo, illisible avec mes outils) ;
  - C:\simulafoot\docs\PLAN_V2.md:157.
- **Tests** : suite complète sur le PC, 4 415 passés et 5 ignorés (NLG), en 3 min 41.
- **Autres sondes** : celles qui héritent de `Probe` (`sonde_trace_sans_ballon`, `sonde_suivi_place`, `sonde_bascules`) n'utilisent ni `still` ni `frozen`. Elles ne sont donc pas touchées par le passage de la liste d'état à 4 éléments.

## Analyse du réalisme
- **La nouvelle règle est saine footballistiquement.** Un défenseur qui démarre dans la seconde après le départ de sa place réagit normalement. Il ne doit pas être compté figé. La règle ajoute une condition (encore immobile 1 s après que la place s'est écartée de 2 m) sans rien retirer aux conditions existantes (3 s d'immobilité, écart de plus de 5 m). Elle compte donc un sous-ensemble de l'ancienne définition.
- **Elle ne masque pas le défaut du L119.** Le rouge reste mesuré : 8,01 -> 14,04 par match, + 6,03 ± 1,41, p = 5,9e-17.
- **Aucun effet sur le jeu** : c'est de l'outillage seul. Le test vérifie l'empreinte inchangée du moteur (test_sonde_figes.py:37).

## Vérifications
- **Cohérence en ligne / rejeu (fait, lu dans le code)** :
  - sonde_bloc.py:141-150 fixe `state[3]` au premier relevé immobile où l'écart dépasse 2 m. Il compte au relevé où les trois conditions tiennent ensemble : au moins 3 s depuis le début, écart de plus de 5 m, au moins 1 s depuis le départ.
  - sonde_figes.py:75-88 rejoue exactement cette règle sur la série. Au premier relevé, l'écart vaut 0, ce qui donne le même comportement que la création de l'état dans la sonde du bloc.
  - Les épisodes de `sonde_figes` sont enregistrés dès que l'ancienne définition les compte, et leur série court jusqu'à la fin de l'immobilité (sonde_figes.py:178-205). Comme la nouvelle règle compte un sous-ensemble, aucun épisode compté par elle ne peut manquer au rejeu. L'égalité testée (test:39) est donc attendue par construction.
- **Bornes du test (calcul à la main)** : la place part à 3,5 s et les relevés tombent toutes les 0,5 s.
  - wait = 1,0 : relevés immobiles à 3,5 s et 4,0 s ; à 4,0 s, 0,5 s < 1 s, donc non compté.
  - wait = 1,5 : relevé à 4,5 s ; 1,0 s ≥ 1 s, donc compté.
  - La frontière coïncide avec celle du L119c (`mechanism` : démarrage si wait ≤ 1,0). « Vrai figé » au L119c équivaut à « encore immobile à départ + 1 s ».
- **Critère d'arrêt (écart de 0,89 contre 0,3 visé)** : l'explication tient logiquement. Avec la même frontière de réaction, la seule différence entre « vrai figé L119c » et la règle du L119d est la condition « écart de plus de 5 m » exigée au même relevé que « départ + 1 s ». Les épisodes exclus sont ceux où la place revient sous 5 m avant ce relevé. Dans ces cas, le joueur n'est pas laissé derrière une place qui s'éloigne, et l'exclusion est justifiée.
  - Le chiffre « 0,88 sur 0,89 » n'apparaît dans aucun log fourni (voir A1).
- **Série officielle contre rejeu** :
  - Total : 14,1 contre 14,04.
  - Par poste, rejeu « après » : DC 3,81, LB 1,99, MC 1,71, AD 1,53, MDC 1,29. Le ticket cite pour la série DC 3,81, LB 2,00, MC 1,71, AD 1,56, MDC 1,31. La concordance est bonne.
  - Le log de la série ne donne que poste|rôle (DC|replacement 1,61, DC|lecture de passe 1,36, ce qui concorde) ; les totaux par poste viennent du json, que je n'ai pas pu lire.
  - Hypothèse sur le petit écart : arrondis, ou épisodes coupés en fin de match. Il reste sans conséquence pour une base de porte.
- **Texte des tickets** :
  - La réserve du L119 cite les mots du propriétaire (« + 78 % … sur DC »). Elle les rectifie ensuite avec les chiffres mesurés (+ 75 % tous postes ; DC + 41 %, 2,70 -> 3,81).
  - Le contrat de la porte A (L121) prend pour base l'état après le L119 (14,1), conformément à la condition 3.
  - La condition du L105 est écrite comme critère, avec une mesure avant / après par poste, les DC d'abord.
  - Le refus de l'option C est consigné.
  - Le tout est conforme aux cinq points du « What to build ».

## Anomalies
- **A1 [FACULTATIF]** — La décomposition de l'écart du critère d'arrêt (0,88 sur 0,89 par match) n'est tracée dans aucun log. L119d-rejeu.log n'imprime que les totaux et la ligne de contrôle 8,40 / 14,93. Correctif : ajouter au script de rejeu le compte des épisodes « vrais figés L119c non comptés par le L119d, faute d'écart de plus de 5 m après la seconde de réaction », et l'imprimer dans le log.
- **A2 [FACULTATIF]** — `docs/PLAN_V2.md` porte bien la ligne L119d sur le disque (ligne 157), mais son hunk manque au fichier diff transmis. Le texte de cette ligne mélange aussi la base du rejeu (8,0) avec le total de la série (14,1). Il faut vérifier que le fichier est indexé avec le reste. Ce n'est pas bloquant, puisque l'empreinte couvre le code seul.
- **A3 [FACULTATIF]** — Docstring de sonde_bloc.py:10-13 : la parenthèse « 80 % des figés de l'ancienne définition » est elliptique. Une formulation plus claire serait : « l'ancienne définition comptait 80 % de démarrages normaux ».

## Recommandation finale
APPROVED.
- **Clôture** : la métrique est corrigée honnêtement, dans le sens d'une mesure plus juste et non d'un masquage. Le test garantit l'accord entre les deux sondes, le critère d'arrêt est dépassé mais expliqué correctement, et la base de la porte A est mesurée sur le PC (100 matchs, graines 0 à 99).
- **Avant validation** : aucune action obligatoire.
- **Points à surveiller** :
  - au L105, appliquer réellement la mesure avant / après des figés des DC ;
  - à la porte A, lire les DC (3,81 par match, 27 % des figés) contre la base de 14,1 et non contre le moteur d'avant le L119.
