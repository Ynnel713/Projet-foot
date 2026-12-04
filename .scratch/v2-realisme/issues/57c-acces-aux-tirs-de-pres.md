# 57c: Accès aux tirs de près : tirs après une conduite et tirs servis, diagnostic

**Chantier :** `v2-realisme` (demande du propriétaire du 04/12/2026 : « Lance le 57c », suite de l'essai non concluant du `57b`). **Priorité :** P2. **Catégorie :** mesure (outil d'analyse, moteur inchangé).

**Constat (`57a`, `57b`, PC, 100 matchs) :**
- le moteur convertit trop (18,7 % dans la surface hors penaltys, 9,7 % dehors) ;
- rendre le gardien plus vif (`57b`) a fait renoncer les joueurs aux frappes de loin : ils sont allés tirer plus près (tirs à moins de 12 m : 35 % → 55 %), et la conversion n'a pas baissé ;
- première lecture non outillée : à moins de 8 m, les deux tiers des tirs suivent une conduite du tireur, et 38 % sont sous la pression maximale ; ils rentrent pourtant à 28 %.

**Repère réel (R-assist), indicatif :** analyse Opta d'environ deux saisons de Premier League, il y a une dizaine d'années (« Intentional assists and shooting in the Premier League », blog Opta Sports Pro). La page est injoignable ; les chiffres viennent de l'extrait du moteur de recherche, source primaire non lue :
- conversion en jeu ouvert des tirs assistés 14,09 %, des tirs non assistés 6,71 % ;
- équipe aux tirs les plus assistés : Arsenal, 46,95 %. Au réel, plus de la moitié des tirs ne sont donc pas assistés.

Définition Opta : une passe qui précède directement un tir. Dans le moteur, l'équivalent le plus proche :
- **tirs servis** : origines « passe au sol », « passe en profondeur », « passe en retrait », « centre » ;
- **tirs non servis** : origines « dribble » (le tireur a conduit le ballon avant de tirer), « récupération », « rebond ».
Coups francs directs et penaltys sont hors jeu ouvert, donc exclus.

**Hypothèses :**
- **(u) Tirs non servis trop efficaces** : le moteur les convertit nettement plus que le réel.
- **(p) Tirs de près sans opposition efficace** : à moins de 12 m, les tirs après une conduite restent très dangereux même sous pression, faute de défenseur dans la ligne de tir.

**What to build :**
1. Mode `--origine` de `scripts/mesure_tirs_par_distance.py` : par groupe (servis, non servis) et par origine, avec IC 95 % par match :
   - part des tirs et conversion ;
   - xG neutre moyen ;
   - distance moyenne et part à moins de 12 m ;
   - part sous pression maximale et part sans défenseur dans le cône ;
   - et, à moins de 12 m, conversion des tirs non servis selon la pression (nulle, intermédiaire, maximale).
2. Lecture sur le relevé du `57a` (moteur actuel) et sur celui de l'essai du `57b` (gardien plus vif), pour voir ce que l'essai a déplacé.
3. Conclusion chiffrée et ticket de correction proposé, avec ses constantes.

**Attributs :** Dribbling, Finishing, Composure (porteur et tireur), Tackling, Positioning (défenseurs) : lus, pas modifiés.

**Blocked by :** `57a` (livré), `57b` (essai annulé). **Bloque :** la correction de l'accès aux tirs de près.

**Status:** livré (04/12/2026), validé expert + QC

## Seuils de mesure (validés par la consigne permanente du propriétaire du 03/12/2026 : « Considéré que je valide toujours tes recommandations et les avis d'expert »)

| Mesure | Seuil |
|---|---|
| (u) tirs non servis trop efficaces | conversion des tirs non servis d'au moins 1,25 fois 6,71 % (8,4 %) avec IC 95 % par match au-dessus de 6,71 % |
| Tirs servis (contrôle) | conversion face à 14,09 % : informatif |
| Part des tirs non servis | au moins 53 % au réel (borne déduite d'Arsenal) : informatif |
| (p) tirs de près sous pression | à moins de 12 m, conversion des tirs non servis sous la pression maximale d'au moins 15 % avec IC au-dessus de 10 % : informatif, aucun repère réel trouvé |
| Intervalles | rééchantillonnage des matchs (2 000 tirages, graine sha256 fixe) |
| Échantillon | relevés `57a-tirs.json` (moteur actuel) et `57b-tirs-apres.json` (essai), 100 matchs chacun, PC |
| Moteur inchangé | aucun fichier de `v2engine/` modifié |

## Estimation

| Poste | Durée |
|---|---|
| Analyse (repère, définitions d'origine) | 20 min |
| Développement (mode `--origine`) | 30 min |
| Tests (lignes construites) | 15 min |
| Intégration et vérifications (lecture, conclusion, ticket suivant) | 25 min |
| **Total (travail effectif)** | **1 h 30** |

Confiance : moyenne. Temps machine, non compté : suite complète (environ 4 min) ; aucun nouveau relevé.

## Résultats (PC, 04/12/2026)

Analyse `scripts.mesure_tirs_par_distance --origine` sur les relevés `57a-tirs.json` (moteur actuel ; `mesures/57c-origine-57a-tirs.txt`) et `57b-tirs-apres.json` (essai du gardien plus vif, annulé ; `mesures/57c-origine-57b-tirs-apres.txt`). Tirs en jeu ouvert seulement : 3 123 au `57a`, sur 3 168 hors penaltys (45 coups francs directs exclus).

| Tirs en jeu ouvert (IC 95 % par match) | Moteur actuel | Essai `57b` | Repère R-assist |
|---|---|---|---|
| Part des tirs non servis | 64,7 % [62,9 ; 66,4] | 66,8 % | au moins 53 % |
| Conversion des tirs servis | 18,0 % [15,8 ; 20,2] (1,27) | 19,0 % (1,35) | 14,09 % |
| **Conversion des tirs non servis** | **16,0 % [14,4 ; 17,8] (2,39)** | 18,4 % (2,74) | **6,71 %** |
| Distance moyenne, servis / non servis | 14,1 / 13,5 m | 12,2 / 11,5 m | — |
| Part à moins de 12 m, servis / non servis | 32,8 / 37,3 % | 50,4 / 57,6 % | — |
| Sans défenseur dans le cône, servis / non servis | 29,4 / 35,9 % | 26,3 / 35,3 % | — |

Par origine (moteur actuel) : conduite (« dribble ») 1 680 tirs, 15,3 % de conversion à 13,2 m en moyenne ; récupération 272 tirs, 22,1 %, dont 74,3 % sans défenseur dans le cône ; rebond 68 tirs, 10,3 % ; centre 209 tirs, 27,3 % ; passe au sol 14,3 % ; passe en profondeur 18,1 % ; passe en retrait 16,0 %.

Tirs non servis à moins de 12 m selon la pression : nulle 33,9 % [25,4 ; 43,2] (n = 118), intermédiaire 22,8 % [18,6 ; 27,7] (n = 372), maximale 16,3 % [12,1 ; 20,6] (n = 263).

### Verdicts

- **(u) retenue** : les tirs non servis convertissent 2,39 fois le repère, IC entièrement au-dessus de 6,71 %. Les tirs servis ne dépassent le repère que de 1,27 fois. L'excès du moteur porte donc d'abord sur les tirs que le tireur se procure seul. Au réel, ce sont surtout des frappes lointaines, d'où leur faible conversion. Dans le moteur, le tireur conduit le ballon jusqu'à 13,5 m en moyenne, aussi près que s'il avait été servi. L'essai du `57b` l'a encore rapproché (11,5 m, 2,74 fois le repère).
- **(p) retenue (informative)** : de près, un tir non servi sous la pression maximale (défenseur à moins de 1 m, pas dans le dos du tireur) rentre encore à 16,3 %, la moitié d'un tir sans pression (33,9 %). Aucun repère réel trouvé ; la pression joue, mais un défenseur au contact n'empêche pas le tir.
- La part des tirs non servis (64,7 %) est compatible avec le réel (au moins 53 %) : ce n'est pas leur nombre qui pose problème, c'est leur emplacement.

## Conclusion

L'excès de buts est **associé** aux tirs que le porteur se procure seul, pris aussi près que des tirs servis, et qui rentrent encore au contact d'un défenseur. Hypothèse à établir au `57d` : la facilité du porteur à conduire le ballon jusqu'à une position de tir proche. Réserve : le repère R-assist est indicatif (extrait seul), et il n'est pas apparié par distance. Le gardien (`57b`) n'est pas le levier. Le diagnostic du `55` donnait déjà la réussite du tacle à 22 % partout, et un défenseur proche ne ralentit le porteur qu'à 0,72 fois sa vitesse (`56`). Le repère réel de la réussite des dribbles (duel porteur contre défenseur) reste à sourcer : c'est la première tâche du ticket suivant.

**Ticket suivant proposé : `57d`, duel du porteur face au défenseur près de la surface, diagnostic chiffré face au réel.**
1. Repère réel sourcé : réussite des dribbles (take-ons) et des tacles (Opta).
2. Relevé versionné des duels du moteur : tacles tentés et réussis, dribbles réussis, pertes en conduite, par zone (milieu, 30 derniers mètres, surface).
3. Pour les tirs qui suivent une conduite : nombre de défenseurs passés et distance parcourue depuis la réception.
4. Correction chiffrée proposée ensuite (`57e`) : réussite du tacle ou de la dépossession du porteur près de la surface, ou pression qui empêche le tir au contact, selon le diagnostic.

## Acceptance criteria

- [x] Seuils de mesure validés avant le code
- [x] Moteur inchangé (aucun fichier `v2engine/` modifié)
- [x] Mode `--origine` versionné et testé sur des lignes construites
- [x] Verdict (u) avec IC 95 % par match
- [x] Lecture (p) des tirs de près selon la pression
- [x] Comparaison moteur actuel et essai du `57b`
- [x] Conclusion chiffrée et ticket de correction proposé
- [x] Suite complète passée, compte comparé à l'attendu (PC, en parallèle, 2 min 28 : 3 962 passés, 5 ignorés, soit 3 961 + 1 test ajouté)

## Durée

Estimé 1 h 30 ; réel environ 1 h 15 (− 17 %), non chronométré, estimé après coup. Temps machine hors total : suite complète (2 min 28) ; aucun nouveau relevé.

## Comments

- **04/12/2026, passage 1** : expert APPROVED_WITH_RESERVATIONS, QC VALIDÉ, clôture VALIDÉ (base `dde23dc`, fichiers `scripts/mesure_tirs_par_distance.py`, `tests/test_mesure_tirs_par_distance.py`).
  - Réserve A1 : la classe « non servis » ne correspond pas à « non assisté » au sens d'Opta. Un tir « dribble » suit une conduite de plus de 5 m depuis la réception, même si cette réception était une passe : le rapport de 2,39 est donc surestimé, d'un facteur inconnu. Condition reportée sur le `57d` : garder dans le relevé la réception d'avant la conduite (passe ou récupération), ne comparer à 6,71 % que les conduites après une récupération (avec récupérations et rebonds), tester les deux sous-classes ; le rapport de 2,39 ne sert à caler aucune constante du `57e`.
  - Facultatifs : A2, pression maximale = défenseur à moins de 1 m et pas dans le dos (corrigé dans le texte) ; A3, lisibilité d'`origins()`. À surveiller : centres (27,3 %) et récupérations (22,1 %, 74 % sans défenseur dans le cône).
  - QC, non bloquants : repère R-assist lu dans un extrait seulement ; conclusion trop causale (reformulée en association) ; style du test.
  - Réserve A1 acceptée par la consigne permanente du propriétaire du 03/12/2026 : « Considéré que je valide toujours tes recommandations et les avis d'expert ainsi que les commit et push si les conditions le permettent donc ne me sollicite pas ».