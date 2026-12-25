# ATT-02d: Contrôle « attribut 99 contre 11 », lignes tenues par un simple décalage du hasard (D-85)

**Status:** livré (25/12/2026), validé expert + QC

**Origine :** quatrième sous-lot d'`ATT-02` (DEC-278), dette D-85 (DEC-266). Lancé par le propriétaire le 25/12/2026 : « go att 02d ».

**En quoi il consiste :** rien ne change dans le jeu. Un contrôle automatique vérifie que deux qualités d'un même joueur ne comptent pas deux fois pour la même chose. Quand sa sonde ne conclut pas, il rejoue la scène telle quelle : si une qualité change seulement le nombre de tirages au sort pris par d'autres joueurs, il y voit un effet qui n'existe pas. On compte les lignes de la table « Paires déclarées » tenues seulement ainsi, puis on corrige la sonde.

**Classification :** mesure seule (aucun fichier de `v2engine/` ; `tests/test_attribut_99_contre_11.py` modifié). **Critère d'arrêt** (complété par Fred, avant la série) : ligne déclarée qui tombe, ou qui ne tient que par des tirages sans joueur ; paire non déclarée ; scène rare en défaut (sans retoucher la scène ni sa graine) ; désaccord non expliqué avec le contrôle indépendant : propriétaire, sans retirer ni déclarer de ligne. Cas déjà concluant qui change de verdict, quelle qu'en soit la cause (plus strict que l'avis de Fred, qui admettait `gauss` et la note de contexte ; aucun interrupteur ne les sépare), ou un cas N1 à N7 en défaut après la série : correction annulée, propriétaire, sans seconde version.

**Blocked by :** aucun. **Bloque :** la phase 3 (DEC-280).

## Contrat, écrit avant la série

**Mesure.** Graines de scène 0 à 31 et scènes rares, celles du contrôle complet. Sonde : `mesures/ATT-02d-comptage.py`, qui appelle les fonctions du test. Pour chaque cas candidat (deux attributs qui déplacent la même grandeur) : verdict brut, verdict du contrôle, sonde concluante ou non, raison. Une ligne vaut pour toutes ses actions, comme dans `unused_declarations`.

**Compte demandé par D-85 :** lignes employées, sur les graines ou par leur scène, seulement par des sondes sans conclusion. Dénominateur : 15 lignes de la décision (`think.*`) sur 21 de la table. « Aucun cas » et « sans conclusion seulement » sont deux états distincts ; seul le second est le compte de D-85 ; après correction, « aucun cas » veut dire ligne tombée. Les lignes de résolution n'ont pas de sonde : on vérifie que les fonctions appelées ne tirent rien au hasard, sinon le même défaut s'y trouverait.

**Correction (test seul ; option B de Fred, niveau 2) :**
1. un joueur qui demande un tirage qu'il n'a pas reçu au profil 11/11 reçoit une valeur à lui, fixée par sha256 de (jeu, flux, consommateur, rang), au lieu d'arrêter la sonde ;
2. `gauss` est servi en un seul appel (écart réduit enregistré, au bit près, moyenne et écart-type hors de la clé), sa seconde valeur n'est donc plus partagée entre joueurs ;
3. la note d'un contexte commun est calculée directement au profil 11/11, sans compter les appels ;
4. si une valeur propre a servi, 20 jeux où seules les valeurs manquantes changent ; verdict rendu jeu par jeu (« confirmé » : les deux attributs agissent seuls dans le même jeu), puis le plus sévère, fréquence publiée ; réglage d'instrument, figé avant la série ;
5. un tirage sans joueur garde la règle prudente (rejeu brut, N4).

**Clé d'attribution** : un consommateur est nommé par tous les joueurs de son cadre d'appel. Si seul un voisin change, une valeur neuve sort sans mécanisme : ces cas sont signalés (« voisin ») ; un verdict qui ne tient qu'à cela est ambigu. Limites : le signal dit qu'un voisin est présent, pas que le verdict en dépend ; le contrôle indépendant nomme les joueurs de la même façon, il ne tranche donc pas ce point.

**Contrôle indépendant**, écrit dans la sonde et pas dans le test : tous les tirages propres à chaque joueur, 40 jeux par cas, même règle jeu par jeu ; un cas avec un tirage sans joueur n'y est pas jugé. Il ne vote pas. Désaccords lus et expliqués : ceux des cas aujourd'hui sans conclusion, et ceux des cas concluants s'ils portent sur toutes les preuves d'une ligne. Désaccord attendu, vu à l'essai (graine 41, instant 5) : un effet qui dépend d'une chance (Off the Ball, 22 jeux sur 40) n'apparaît pas sur le tirage réel de la scène.

**Puissance.** « Écarté » sur 20 jeux exclut à 95 % un effet présent dans plus de 14 % des jeux ; sur 40 jeux, plus de 7 %. **Asymétrie** : un cas concluant est jugé sur un jeu, un cas sans conclusion sur 20 ; une vraie paire rare peut donc apparaître, elle va au propriétaire.

**Cas négatifs.** N1 à N4 conservés. Ajoutés, car N3 ne passe jamais par la nouvelle branche : N5 (tirage de plus seulement à 99, à écarter), N6 (N5 et le vrai double comptage de N1, à garder dans tous les jeux), N7 (décalage par un `gauss`, à écarter ; profil 11/11 sous sonde identique au bit près au rejeu brut). Ajoutés à la demande du contrôle qualité, sans changer la sonde : le plus sévère des 20 jeux, valeurs propres différentes d'un jeu à l'autre et égales entre profils, signal « voisin », note de contexte figée à 11/11, faux effet réel de la graine 272 écarté 20 fois sur 20. Cinq copies faussées de la sonde (premier jeu gardé, jeu hors de la graine, jeu non transmis, voisin jamais signalé, note non figée) font chacune échouer un de ces tests.

**Critères**
- Avant : nombre de cas sans conclusion et de lignes sans aucune preuve concluante, écrits.
- Après : 0 cas sans conclusion hors « tirage sans joueur » ; verdict inchangé sur tous les cas déjà concluants ; N1 à N7 verts ; les six scènes rares montrent leur ligne et ne la montrent plus sous mutation ; témoin Anticipation + Pace confirmé ; Off the Ball + Pace « écarté » sur les deux cas connus rejouables (graines 272 et 626).
- Faux effets comptés : cas sans conclusion et retenus avant (confirmés ou conditionnels, les deux emploient la ligne), écartés après.

**Ce qu'on fera (DEC-108) :** aucune ligne ne tombe : D-85 close. Une ligne tombe : propriétaire, avec l'effet à l'écran et l'avis de Fred. Ambigu (désaccord avec le contrôle indépendant non expliqué, ou ligne dont toutes les preuves ont un « voisin » en cause) : la ligne reste déclarée, dette gardée, propriétaire.

## Commandes de la série (PC, `PYTHONHASHSEED=0`)

- Avant : `ATT-02d-comptage.py mesures/ATT-02d-avant.json --graines 0-31 --processus 18 --revision 1c44c43b` (sonde d'avant, lue dans Git)
- Après : `ATT-02d-comptage.py mesures/ATT-02d-apres.json --graines 0-31 --processus 18 --candidats mesures/ATT-02d-avant.json` (mêmes cas : la correction ne touche ni `effects` ni `double_counts`)

## Décisions de Fred

- 25/12/2026, niveau 2 (DEC-281) : option B, valeurs propres seulement pour les tirages non reçus ; A (tout remplacer) rejugerait des cas sains, C (« écarté » par défaut) cacherait des paires. Quatre précisions, trois cas négatifs et cinq ajouts au critère d'arrêt, repris ci-dessus.

## Validation de la sonde (graines 40 et 41, hors échantillon, avant la série)

- N1 à N7, `gauss` et classement : 9 tests verts.
- Sonde d'avant : 165 cas, 2 sans conclusion. Sonde corrigée : 0 sans conclusion, les 3 cas repris (scène rare comprise) confirmés 20 jeux sur 20, aucun voisin en cause ; profil 11/11 identique au rejeu brut dans tous les cas ; 0 cas concluant changé.

- Contrôleur de sonde, 25/12/2026, passage 1 : `À CORRIGER` (cas non jugé compté comme retenu, faux effet mal défini, règle d'arrêt non exécutable, étiquette ambiguë, issue « voisin ») ; sonde neutre et déterministe. Les cinq points sont corrigés ci-dessus.

- Contrôleur de sonde, passage 2 : `SÉRIE POSSIBLE` ; 15 tests relancés par lui (N1 à N7, `gauss`, classement, scènes rares) ; les deux faux effets connus, passés comme candidats, sont comptés 2 sur 2.

## Résultat de la série (25/12/2026, PC, graines de scène 0 à 31, `mesures/ATT-02d-avant.log`, `mesures/ATT-02d-apres.log`)

Sonde et test inchangés entre les deux passages (`212d7a75`, `3d993493`).

| | Avant | Après |
|---|---|---|
| Cas candidats | 2 792 | 2 792 |
| Sans conclusion | 16 (0,6 %) ; 12 confirmés, 4 conditionnels au rejeu brut | 0 |
| Scènes rares sans conclusion | 1 sur 6 (Anticipation + Teamwork, « se replacer ») | 0 |
| Lignes de la décision tenues **seulement** par des sondes sans conclusion | **0 sur 15** | 0 sur 15 |
| Cas déjà concluants qui changent de verdict | — | 0 sur 2 776 |
| Faux effets parmi les 16 | — | 0 |
| Paires confirmées non déclarées | 0 | 0 |

- **Aucune ligne ne tombe.** Les 16 cas et la scène rare sont de vrais effets : verdict tenu dans 20 jeux sur 20, sauf un cas d'Off the Ball + Teamwork (15 sur 20). La ligne Anticipation + Teamwork, « se replacer », a un seul cas concluant sur les graines ; sa scène, sans conclusion avant, la confirme maintenant 20 fois sur 20. Ces 20 jeux ne font varier que les valeurs manquantes : au contrôle indépendant, où tout varie, la paire n'apparaît que dans 14 jeux sur 40, car l'effet dépend du tirage de lecture (même répartition pour le témoin Anticipation + Pace) ; existence seulement, comme l'écrit la carte.
- **Le défaut était réel mais rare** : les deux faux effets connus (Off the Ball + Pace, graines 272 et 626, hors échantillon) sont écartés 20 fois sur 20 ; l'ancienne sonde les gardait « conditionnels ».
- **Voisin en cause** : 4 cas, tous au même instant (graine 31, instant 8), sur trois lignes qui gardent 9, 244 et 105 cas déjà concluants avant la correction : aucune ligne ambiguë. Le faux effet connu de la graine 626 en a un aussi, sans portée : il est écarté.
- **Contrôle indépendant** : 5 désaccords sur 2 798, tous sur des cas concluants jugés « conditionnels » et que 40 jeux disent « confirmés » ; aucun ne porte sur toutes les preuves d'une ligne. Expliqués (relevé `ATT-02d-apres.json`) : dans les cinq, le verdict dépend du tirage (« confirmé » dans 4 à 25 jeux sur 40, « conditionnel » dans 11 à 19) ; un cas concluant n'est jugé que sur le tirage réel de la scène, asymétrie écrite avant la série. Aucun désaccord sur les 17 cas repris.
- **Lignes de résolution (6 sur 21)** : aucun tirage vu dans les fonctions appelées, sur le premier instant des graines 0, 8, 16 et 24 (ceux du contrôle), arguments neutres ; confirmé par la lecture du code par l'expert et par le contrôleur de sonde. Une fonction qui échouerait avant de tirer ne serait pas vue par ce relevé.
- **Contrôle complet** (graines 0 à 31) : 2 passés (`mesures/ATT-02d-controle-complet.txt`). Joués en série, tels quels, en 21 min (24 min au `L54a`, `L54a2-attribut-99-11.txt`). Un greffon devait répartir les effets sur 18 processus : il n'a pas agi, pytest chargeant le fichier de test comme un autre module (vérifié après la réserve A2 de l'expert). Sa ligne « effets repartis » dans le relevé est donc sans objet. Rejoué après l'ajout des tests, greffon réparé : 2 passés en 2 min 18 (`mesures/ATT-02d-controle-complet-2.txt`).
- **Limites** : « 0 ligne » vaut pour ce moteur et ces graines ; un effet présent dans moins de 14 % des jeux peut échapper ; « tirage sans joueur » n'a jamais été vu sur le moteur, seul N4 le couvre.

**D-85 : soldée.**

## Estimation

1 h : analyse 15 min, sonde et tests 25 min, lecture, documentation et clôture 20 min. Confiance moyenne. Machine : comptage 2 min par passage (18 processus), contrôle complet et suite complète environ 10 min.

**Réel : environ 50 min** (− 17 % ; méthode déjà écrite au `L54a`, aucune ligne tombée donc aucune question à instruire), lu sur l'horloge, attentes déduites. Machine : comptage 3,2 min, contrôles complets et suites environ 40 min.

## Acceptance criteria

- [x] Aucun fichier de `v2engine/` dans le diff
- [x] Lignes employées seulement par des sondes sans conclusion comptées, avant correction
- [x] Sonde corrigée ; N1 à N7 et témoin Anticipation + Pace conservés ; `gauss` compris
- [x] Contrôleur de sonde avant la série (DEC-260)
- [x] Contrôle complet (graines 0 à 31) et suite complète passés
- [x] D-85 mise à jour dans `docs/DETTES.md` ; toute ligne qui tombe portée au propriétaire

## Comments

- 25/12/2026, Claude : créé. Essai technique sur les graines 40 et 41, hors échantillon : 2 cas sans conclusion sur 165 ; la scène rare d'Anticipation + Teamwork (« se replacer ») ne conclut pas ; aucune fonction de résolution ne tire au hasard.
- 25/12/2026, Claude : suite complète, PC, `-n 18` : 5 182 passés, 5 ignorés ; 5 187 passés, 5 ignorés après les cinq tests du contrôle qualité.

**25/12/2026, clôture, passage 1** (empreinte `1748f2f9`) : expert `APPROVED_WITH_RESERVATIONS`, contrôle qualité `REFUSÉ` ; clôture non demandée. Réserves de rédaction A1 (fréquence de la scène rare) et A2 (contrôle complet joué en série, greffon sans effet) corrigées ; A3 facultatif fait. Refus : pièces nouvelles de la sonde sans test (verdict le plus sévère, variation entre jeux, voisin, note de contexte) ; cinq tests ajoutés, sonde inchangée. Portée du relevé des fonctions de résolution précisée.

**25/12/2026, clôture, passage 2** (empreinte `eff37821`) : expert `APPROVED` sans réserve, contrôle qualité `VALIDÉ` ; clôture `VALIDÉ`. Facultatif, non fait : N7 pourrait aussi exiger l'absence de « conditionnel ».

**25/12/2026, clôture, passage 3** (empreinte `334d4dbe`) : `CLAUDE.md` ajouté aux fichiers revus, oublié au passage 2 (le verrou a refusé le commit) ; expert `APPROVED`, contrôle qualité `VALIDÉ` ; clôture `VALIDÉ`. Le suivi documentaire de DEC-280 (`ATT-02c` déplacé), décidé avant ce ticket et pas encore commité, part avec lui.
