Ticket : v2-realisme/L119c
Empreinte : 041e217501e1aec9cab027f9b20886062e4fd030eeb36021a99d697a2ea2111e
Verdict : APPROVED_WITH_RESERVATIONS
Résumé : Le diagnostic tient : les deux séries de 100 matchs redonnent les chiffres du L119b et classent 100 % des épisodes figés, mais trois points d'interprétation sont à corriger avant que le propriétaire choisisse entre A, B et C.

## Identification
- Périmètre : clôture allégée (mesure seule). Le diff ne touche aucun fichier de `v2engine/`. Il ajoute `scripts/sonde_figes.py` et `tests/test_sonde_figes.py`, et met à jour le ticket.
- Lus : le ticket `C:\simulafoot\.scratch\v2-realisme\issues\L119c-diagnostic-des-joueurs-figes.md`, le diff, les constantes et la définition du figé dans `scripts/sonde_bloc.py` (l.45, l.94-96, l.137-142), et les journaux `L119c-comparaison.log`, `L119c-vrais-figes.log` et `L119c-exposition.log` (dossier `C:\simulafoot\.scratch\v2-realisme\mesures\`).
- Tests : suite complète sur le PC, 4 414 passés et 5 ignorés (tests NLG, venv absent), aucun échec. Le compte dépasse celui de CLAUDE.md, qui date du 01/12 ; c'est cohérent avec les tickets livrés depuis.

## Analyse du réalisme
- Le moteur n'est pas modifié. La sonde ne fait que lire : elle enveloppe `think`, `Bloc.update`, `avoid_teammates` et `step`, puis remet les fonctions d'origine dans un `finally`. Le test `test_frozen_probe_leaves_the_engine_unchanged_and_counts_like_the_block_probe` vérifie deux choses : l'empreinte du match est identique à celle de `mesure_recuperations.play`, et le nombre d'épisodes est égal à celui de la sonde du bloc.
- Conclusion principale, bien étayée. Environ 80 % des « figés » sont un artefact de la définition, dans les deux moteurs : le joueur est immobile à sa place, sa place saute (89 % des cas) et il démarre dans la seconde (attente médiane 0,5 s, 3,86 m/s demandés). Footballistiquement, c'est un temps de réaction normal, pas un défaut de jeu.
- Vrais figés : de 8,40 à 14,93 par match, soit + 6,53 ± 1,47. Cela fait environ 0,7 par joueur et par match. C'est réel mais modeste. La part attribuée à la loi du L119 (inertie + 2,40, loi proportionnelle + 1,62) va dans le sens attendu d'une allure réduite près de la cible. La vitesse visée médiane en inertie passe de 3,62 à 1,83 m/s, ce qui est cohérent avec la loi « allure × min(1, écart / tolérance de Teamwork) ».

## Vérifications
- Chiffres du ticket contre les journaux (fait observé) : tous concordent. Par match : 75,7 et 43,3 épisodes, chacun égal au contrôle de la sonde du bloc. Mécanismes : 60,79, 5,25, 4,94, 3,12 et 1,62. Écarts appariés : + 25,90 ± 4,07 et + 32,43 ± 4,87. Coulissement « tous » : 0,141 contre 0,144 pour le joueur, 0,385 contre 0,385 pour la place. Exposition : 322 contre 313 min-joueur, 118,9 contre 78,3 sauts dans la fenêtre.
- Ordre de classement fixé avant la série (essai sur 2 matchs, documenté) : `mechanism()` le suit, et le test le couvre cas par cas.
- `waiting()` mesure l'attente à partir du relevé où la place est partie. Le vrai départ peut précéder ce relevé de 0,5 s au plus, donc la catégorie « démarrage » admet jusqu'à environ 1,5 s de réaction. L'ordre de grandeur reste celui d'une réaction de joueur ; l'effet sur la conclusion est faible.
- Statistique : l'appariement par match (n = 100) et les intervalles à 1,96 écart-type / √n sont corrects. Pour les ratios de coulissement, aucune dispersion n'est donnée. Les effectifs sont énormes mais les relevés sont corrélés, donc un écart de 0,003 ne se lit pas comme une différence.
- Limite reconnue par le ticket : la raison pour laquelle les sauts de place tombent plus souvent sur un joueur immobile (1,2 % contre 0,8 %) n'est pas établie.

## Anomalies
A1 [RÉSERVE] — Le lien avec le coulissement est écarté sur l'agrégat, mais le rapport omet le groupe qui se dégrade.
- Preuve : `L119c-comparaison.log` l.80 et l.163. Pour « se replacer, part < 1 », le ratio joueur passe de 0,127 à 0,076, avec un effectif qui change aussi (117 789 contre 591 196). Le ticket (point 4) ne cite que « tenir sa place, part < 1 » (0,112 contre 0,099), qui va dans l'autre sens.
- Pourquoi ce n'est pas bloquant : les groupes changent de composition d'un moteur à l'autre, et l'agrégat (0,141 contre 0,144) suffit pour écarter le lien global.
- Condition : ajouter ce chiffre au point 4 et noter l'effet de composition, pour que le propriétaire ne lise pas « la loi n'a aucun effet sur le coulissement ».

A2 [RÉSERVE] — La part due à la loi est probablement sous-estimée.
- Preuve : l.69 contre l.153. Avec L119, les épisodes « cible distincte » ont une vitesse visée médiane de 1,1 m/s et le joueur est à 1,19 m de sa cible. Avant L119, c'était 8,37 m/s à 0,01 m. Après L119, le joueur suit donc lentement une cible qui bouge, à moins de 2 m (`NEAR_M`), ce qui est la signature de la loi proportionnelle. Comme cette catégorie passe avant la loi proportionnelle dans l'ordre de classement, une partie de son + 1,94 vient de la loi.
- Conséquence : le reliquat de l'option B (« + 4 vrais figés dus à la loi ») est une borne basse, entre + 4 et + 6 environ. Ce n'est pas bloquant : le critère d'arrêt (≥ 80 % attribués) et la conclusion principale restent vrais.
- Condition : écrire « + 4 à + 6 » dans l'option B, ou séparer le sous-type « cible proche, vitesse visée < `SLOW_MPS` » dans un relevé hors diff.

A3 [RÉSERVE] — L'option A, présentée comme recommandée, redéfinit une métrique de porte après un résultat rouge.
- Preuve : la méthode du projet (CLAUDE.md, « Portes ») fige les métriques et les seuils.
- Le ticket est honnête : avec la métrique corrigée, la hausse reste de + 78 % (8,4 à 14,9). L'option A ne fait donc pas disparaître le rouge.
- Condition : présenter A comme une décision du propriétaire sur la définition de la métrique, distincte de la décision sur le rouge (B ou C), et non comme une manière de lever le rouge.

## Recommandation finale
Le diagnostic est valide. Le moteur est inchangé (test d'empreinte), les deux séries reproduisent l'attribution du L119b, le critère d'arrêt est atteint à 100 % et le lien avec le coulissement est correctement écarté sur l'agrégat.

À faire avant de présenter les options au propriétaire (corrections du texte du ticket, sans code) :
- A1 : ajouter le chiffre « se replacer, part < 1 » (0,127 contre 0,076) et l'effet de composition au point 4.
- A2 : écrire « + 4 à + 6 » pour la part due à la loi dans l'option B.
- A3 : séparer, dans les options, le choix de la métrique et la décision sur le rouge.

Ces corrections modifient le fichier ticket revu, donc la revue est à rouvrir selon le verrou. Si elles ne sont pas faites, chaque réserve doit être acceptée par le propriétaire.

Points à surveiller :
- Comprendre pourquoi les sauts de place tombent davantage sur des joueurs arrêtés (1,2 % contre 0,8 %), lors de la porte A.
- La concentration des vrais figés sur les DC.
