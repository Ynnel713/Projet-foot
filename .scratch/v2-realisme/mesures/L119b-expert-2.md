Ticket : v2-realisme/L119b
Empreinte : 560686087950ed1faa1905676644d9ae6667df20c13e90da0504bc9f0f87b192
Verdict : APPROVED
Résumé : La réserve A1 est levée : les relevés JSON sont en place et la commande du tableau comme celle de l'attribution sont consignées, avec leur sortie. Le rouge sur les joueurs figés (+63 %), attribué au L119, est démontré et la règle d'arrêt est bien appliquée.

## Identification
Revue allégée, passage 2. Le diff est inchangé : ticket `C:\simulafoot\.scratch\v2-realisme\issues\L119b-smoke-test-des-p-fixes.md` et script `C:\simulafoot\.scratch\v2-realisme\mesures\L119b-appariement.py`, sans aucun fichier de `v2engine/`. Ajouts vérifiés :
- les 6 relevés JSON `C:\simulafoot\.scratch\v2-realisme\mesures\L119b-{base,apres}-{trace,bloc}-100.json`, `L119b-l118a-bloc-100.json` et `L119b-base-suivi-100.json` sont bien présents ;
- `C:\simulafoot\.scratch\v2-realisme\mesures\L119b-attribution.log` existe ;
- le ticket a un nouveau paragraphe « Relevés et reproductibilité » (l. 63).

## Analyse du réalisme
Rien de changé par rapport au passage 1. Le L119 tient ses effets voulus : les arrêts baissent de 30 % et de 54 %, les sauts de place de 16 %. En revanche, il fait monter de 63 % les joueurs figés, surtout les défenseurs centraux et les latéraux gauches, ce qui ouvre des trous dans la ligne. Arrêter le L105 et ouvrir le diagnostic L119c est la bonne décision. Le coulissement reste vert (0,250 contre 0,249), mais cela veut seulement dire « pas de dégradation » : le sujet reste ouvert, comme le ticket le précise.

## Vérifications
- **Le log d'attribution correspond à sa commande.** Il lit les trois JSON du bloc et vérifie par assertion que les matchs sont appariés et dans le même ordre. Il utilise le même `summary` et le même `p_value` que `bench_series` et le script du tableau.
- **Les sorties concordent avec les logs des sondes.** Moyennes : 46,3, puis 43,3, puis 75,7 joueurs figés par match. Les écarts −3,04 ± 2,83 (p = 0,035) et +32,43 ± 4,87 (p = 5,3e-39) sont cohérents entre eux :
  - premier écart : z = 3,04 / (2,83 / 1,96) ≈ 2,1, d'où p ≈ 0,035 ;
  - second écart : z = 32,43 / (4,87 / 1,96) ≈ 13,1, d'où p de l'ordre de 1e-39.
- **L'attribution est univoque.** La baisse au L117 est faible et limite (p = 0,035, hors de la famille de Holm). La hausse au L119 est massive.
- **La commande du tableau est conforme à la signature du script** (8 arguments, l. 64). L'ordre des fichiers indiqué dans le ticket correspond.
- **Limite.** Je n'ai pas rejoué le script, faute d'outil d'exécution. La concordance repose sur la lecture des sorties, de leur code et des logs des sondes. C'est suffisant pour un ticket de mesure seule.

## Anomalies
- **A1 [RÉSERVE] : levée.** Les relevés sont présents. Ils ne sont pas commités, ce qui est justifié par leur taille (28 à 431 Mo) et documenté. L'emplacement et les commandes sont tracés.
- **A2 [FACULTATIF]** : le fait que le script ait été écrit avant les séries ne peut pas être vérifié depuis le dossier. Sans conséquence ici, puisque le seul rouge est massif.

## Recommandation finale
Le ticket remplit tous ses critères et peut être validé.

Points à surveiller pour le L119c :
- les relevés JSON non commités restent locaux au PC : il faut les garder jusqu'à la clôture du L119c, qui s'en sert comme base sur la même machine ;
- le correctif devra conserver les gains du L119 sur les arrêts et les sauts de place, mesurés dans la même famille de tests ;
- hypothèse à tester en priorité : quand l'écart à la place reste sous la tolérance de Teamwork, la vitesse de retour reste réduite pendant que la place dérive, et le joueur traîne au lieu de revenir franchement.
