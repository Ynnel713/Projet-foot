# L196: Hauteur de la ligne défensive près de son but (diagnostic, puis un seul correctif)

**Status:** livré (24/12/2026), validé expert + QC

**Origine :** D-86, trouvée au `L54b1` ; DEC-268 (24/12/2026), propriétaire : « Avant le gardien (Recommandé) », « Valider le rangement (Recommandé) ». Fin de phase 2, avant `L54b2`, par dérogation valable pour ce seul lot (règle 3 du `L136`). Lancé par le propriétaire le 24/12/2026 : « go l196 ».

**En quoi il consiste :** quand l'adversaire a le ballon à 25-40 m de notre but, nos défenseurs restent presque à sa hauteur, alors que de vrais défenseurs sont déjà plus bas, devant leur surface. On mesure d'abord d'où viennent les mètres en trop, sans toucher au jeu ; puis, si la règle qui place la ligne est en cause, on la corrige une seule fois, à la cause.

**Effet attendu à l'écran, et l'indicateur qui le mesure :** les défenseurs reculent plus tôt quand le ballon approche et occupent l'axe devant leur surface ; hauteur réelle des défenseurs (et non leur place demandée) et part des instants où l'axe est vide.

**Classification :** systémique (cause : la place demandée à toute la ligne, `bloc.Bloc.update`).
**Critère d'arrêt :** diagnostic négatif ou ambigu : pas de code. Correctif : un seul ; critères non tenus : retrait et retour au propriétaire, sans seconde version (DEC-268).

**Blocked by :** `L54b1`. **Bloque :** `L54b2`, `L54c`, phase 3.

## Contrat du diagnostic (24/12/2026, avant toute graine neuve)

Seuil de 2 m validé par le propriétaire le 24/12/2026 : « 2 m (Recommandé) ». Essai, valeur et critères validés le même jour : « Essayer 0,63 (Recommandé) » (DEC-269).

**Sonde :** `scripts/sonde_ligne_reelle.py`, mêmes instants et mêmes lecteurs que `scripts/rapport_defensif.py`. Écart = moyenne au moteur moins moyenne au réel, trois tranches de 5 m du ballon (25 à 40 m) à poids égal ; intervalle à 95 %, matchs rééchantillonnés (2 000 tirages). Moyennes, et non les médianes du `L54b1` : l'écart lu ainsi est d'environ 6 m, et non les 9 m montrés au propriétaire avec la question du seuil.

**Déjà vu :** contrôle technique sur les graines 0 à 17 (`L196-controle-18.log`), déjà lues par le `L54b1` ; tout le réel. Les règles ci-dessous sont écrites après ces lectures.

**Première version du contrat, retirée avant toute série.** Elle attribuait la cause par une part de l'écart (50 % au moins pour la règle) et comparait la consigne de pression du moteur à une pente mesurée sur des joueurs. Contrôle de sonde, premier passage : À CORRIGER. (1) La part de la règle vaut 42 % ou 56 % selon le dénominateur ; (2) 1,47 m viennent d'un porteur plus souvent serré qu'au réel (D-77), pas de la règle ; (3) appliqué au moteur lui-même, le critère de pression aurait refusé sa propre consigne ; (4) issues contradictoires. La sonde sépare maintenant les situations, compare joueurs à joueurs, et la cause se juge par un essai.

**Lectures faites sur les données déjà vues (demandées par Fred, sans match neuf) :**
- **M1, pente ou niveau ?** Joueurs contre joueurs, pression retirée, ballon de 10 à 70 m : hauteur ballon au centre 35,46 m au moteur, 35,13 au réel (écart 0,33 m [- 0,84 ; 1,30]) ; part du ballon suivie 0,50 [0,48 ; 0,52] contre 0,63 [0,61 ; 0,66], écart - 0,13 [- 0,17 ; - 0,10]. C'est la pente.
- **Pression** : pente des joueurs à 25-40 m, moteur moins réel 0,49 m [- 0,09 ; 1,09] : pas d'écart établi, les 5 m ne changent pas.
- **M2, au-delà de 70 m** : à 90-95 m, la règle proposée est 5,6 m sous les défenseurs de métier de SkillCorner (21 instants) et 6,3 m au-dessus des quatre derniers de Metrica (197) : plus de 2 m, donc soumis au propriétaire avant l'essai, avec les deux chiffres ; il a choisi l'essai.

| Question | Lecture, graines 100 à 135, moteur tel quel | Suite |
|---|---|---|
| **H1, ligne trop haute ?** | bornes basses des deux lectures SkillCorner (métier, quatre derniers) et valeurs des deux matchs de Metrica au-dessus de 2 m : **confirmé**, sauf si la borne basse des possessions de 5 s ou plus est à 2 m ou moins (ambigu) ; borne haute (métier) sous 2 m : D-86 close ; sinon ambigu | ambigu : propriétaire |

**H2, la règle est-elle la cause ? Essai à blanc :** mêmes graines, part du ballon 0,63 au lieu de 0,50, dans le processus de mesure seulement ; différence appariée par match.

| Lecture, ballon à 25-40 m | Cause retenue | Ce changement seul ne suffit pas |
|---|---|---|
| Descente des défenseurs | borne basse à 2 m ou plus | borne haute sous 1,3 m (moitié de ce que la règle demande) |
| Axe vide, essai / base | borne haute à 0,67 ou moins | borne basse au-dessus de 0,67 |

Il faut les deux pour retenir ; une seule en échec suffit pour l'issue « ne suffit pas » ; tout le reste va au propriétaire. « Ne suffit pas » ne dit pas que la règle est innocente : les plafonds peuvent la masquer. Dans ce cas, aucun code, D-86 garde le relevé des plafonds et le propriétaire choisit son lot porteur. Une seule valeur, aucun balayage : l'essai compte comme l'unique tentative. Hors-jeu, tirs, D-89 : descriptifs à 36 matchs.

**Puissance de l'essai (contrôle de sonde, second passage) :** demi-largeur attendue ± 0,6 m sur la descente, sans compter l'appariement ; « retenue » demande donc environ 2,6 m mesurés, soit toute la baisse demandée par la règle, alors que les plafonds bornent déjà la ligne une grande partie du temps (ligne recalculée à positions inchangées : 1,6 et 0,6 m plus bas sur les graines 0 et 1, `L196-recalcul-2.log`). « Ne suffit pas » demande environ 0,7 m ou moins ; entre les deux, l'issue la plus probable, c'est au propriétaire. Axe vide : erreur type d'environ 0,05 sur le rapport, « retenue » vers 0,58 ou moins, échec vers 0,76 ou plus. La question posée au propriétaire annonçait une place visée 2,6 m plus basse sans dire que les plafonds en absorbent une part : à lui signaler avec le résultat. La sonde relève la part des instants plafonnés et la ligne recalculée, pour séparer les plafonds de la réaction des joueurs.

**Limites dites d'avance :** la pente de la pression et la relecture de l'axe avec les hauteurs réelles sont des associations. Le porteur de Metrica est lu au ballon, ballon en vol compris. La place voulue par un joueur réel est inobservable : la part de la règle est donnée entre deux bornes. Championnat d'Australie 2024/25 et deux matchs anonymes, pas la Ligue 1.

**Validation (DEC-185) :** 18 matchs sur 18 aux empreintes et au rapport défensif identiques à la série du `L54b1` (`L196-empreintes-18.log`) ; 291 instants du moteur et 124 du réel recalculés sans la sonde, 0 désaccord (`L196-validation-cas.log`) ; `sonde_hauteur_ligne.components` d'accord avec la borne du `L191`, 0 écart de décomposition sur 4 matchs (`L196-decomposition.log`) ; moteur contre lui-même : écart et part des situations nuls (test) ; essai à blanc : la ligne suit bien 0,7 quand on demande 0,7, et le moteur est rendu intact (test).

## Contrat du correctif, si H1 et H2 sont retenues (critères de Fred, validés par le propriétaire le 24/12/2026)

**Changement unique :** part du ballon suivie par la ligne sans ballon, 0,50 vers 0,63 (`BLOCK_SHIFT[0]`). Hauteur au centre (35 m), pression (5 m), plafonds et ligne avec ballon inchangés.

**Test de légitimité** (`docs/AUTHORED_RULES.md`, section 2) : (a) type `loi`, au registre « paramètre de loi » : pente d'une loi continue ; (b) sans objet ; (c) repère réel : SkillCorner, 20 matchs, 0,63 [0,61 ; 0,66], contrôle Metrica 0,58 ; (d) ablation : part nulle, la ligne reste à 35 m quel que soit le ballon, l'attaquant dans la surface n'a plus personne devant lui ; (e) contradiction : aucune, les plafonds du hors-jeu et du ballon s'appliquent après, comme avant.

**Critères, 100 matchs, graines 0 à 99 (alerte rejouée sur les graines 100 à 199) :**
1. descente à 25-40 m, borne basse à 2 m ou plus ; axe vide, borne haute à 0,67 ou moins ;
2. règle et plafonds moins le réel, à 25-40 m : intervalle entier entre - 2 et + 2 m ;
3. ballon à 10-25 m, moteur moins réel : borne basse à - 2 m ou plus ;
4. écart absolu moyen au réel, 10 à 70 m : en baisse, borne haute sous 0 ; hausse à 55-70 m rapportée à part ;
5. hors-jeu : 3 à 5 par match (garde) ;
6. D-89 : hausse établie (borne basse au-dessus de 0) : retrait ; hausse non établie : rejouée ; une hausse de moins d'environ 5 points n'est pas détectable ;
7. batterie, dérive contre la porte 1, porte 2, tableau d'effet écran : aucune dégradation confirmée.

« ± 20 % du réel » (DEC-268) est rapporté sans décider : 1,5 m de descente y suffirait. D-86 ne sera pas close : il restera environ 3,5 m de trop, partagés entre D-77 et le `L54b2`.

**Contrôle de sonde :** premier passage À CORRIGER (code et contrat), second passage : code bon, deux textes à écrire avant la série (puissance, nom de l'issue), faits ; « pas de troisième passage nécessaire ».

## Estimation

2 h 15 (3 h 30 au plan) : analyse 25 min, développement 30, tests 25, mesures et clôture 55. Confiance faible : le correctif dépend du diagnostic. Machine : environ 1 h 15.

## Acceptance criteria

- [x] Écart confirmé ou non sur des matchs neufs et sur les deux sources
- [x] Écart partagé entre les termes du moteur ; effet réel de la pression mesuré
- [x] `sonde_hauteur_ligne.components` d'accord avec la borne du `L191`
- [x] Correctif (sans objet : diagnostic non positif, aucun code) : constantes et seuils validés par le propriétaire avant le code, critères tenus sur 100 matchs, ou retrait
- [x] D-86 mise à jour ; déterminisme, suite complète, durée réelle

## Comments

### Rapport (24/12/2026) : cause partielle, aucun changement gardé

**H1 confirmée** (36 matchs neufs, graines 100 à 135 ; `L196-diagnostic.log`). Ballon à 25-40 m, la ligne est trop haute de 6,09 m [5,39 ; 6,69] (défenseurs de métier) et de 5,38 m [4,68 ; 5,99] (quatre derniers) contre SkillCorner, de 6,22 et 6,31 m contre les deux matchs de Metrica ; possessions de 5 s ou plus : 6,27 m [5,53 ; 6,89].

**Partage de l'écart** (termes comptables, pas des causes) :

| Terme | Écart |
|---|---|
| Règle du ballon, contre joueurs réels à pression neutre | + 3,59 m |
| Force de la pression | + 2,76 m |
| Plafonds (attaquant le plus avancé, ballon) | − 3,75 m |
| Porteur plus souvent serré qu'au réel (D-77) | + 1,46 m |
| Joueurs au-dessus de leur place | + 1,63 m |
| Places contre ligne | + 0,28 m |
| Situation mal perçue | + 0,11 m |

Le premier terme n'est pas que la pente : l'essai à 0,63 en retire 2,54 m et en laisse 1,06, parce que de vrais défenseurs sont plus bas que leur propre droite près du but.

La ligne est plafonnée dans 59 % des instants (5 % par le ballon). La pression, lue sur les joueurs, n'a pas d'écart établi avec le réel à 25-40 m : 0,38 m [− 0,14 ; 0,92] ; à 40-70 m, nos joueurs y réagissent moins que les vrais, − 1,18 m [− 1,55 ; − 0,73]. L'axe devant la surface est vide dans 28,6 % des instants contre 2,8 % ; relu avec les hauteurs réelles, 6,6 % : il va avec la hauteur de la ligne (association, pas preuve).

**H2, essai à blanc à 0,63 : « ce changement seul ne suffit pas », sur les deux lectures** (`L196-essai.log`) :

| Lecture | Mesuré | Retenue | Ne suffit pas |
|---|---|---|---|
| Descente des défenseurs | 0,71 m [0,47 ; 0,93] | borne basse à 2 m ou plus | borne haute sous 1,3 m : **oui** |
| Axe vide, essai / base | 0,82 [0,79 ; 0,86] (28,6 → 23,6 %) | borne haute à 0,67 ou moins | borne basse au-dessus de 0,67 : **oui** |

Aucun code, aucune autre valeur essayée. La section « Contrat du correctif » reste sans suite.

**Où se perd la descente** (lecture d'après série, non déclarée ; fin de `L196-essai.log`, ajoutée à `comparer`) : la règle demande 2,54 m de moins ; les plafonds, moins souvent actifs (59 → 43 % des instants), en reprennent 1,18 [1,01 ; 1,36] ; les joueurs, plus loin de leur place (1,63 → 2,19 m au-dessus), 0,55 [0,45 ; 0,65].

**Descriptif, rien d'établi** : hors-jeu 4,78 → 4,28 par match ; tirs 33,6 → 34,4 ; buts 5,67 → 5,14 ; tir dans les 10 s après une perte près du but 30,5 → 35,2 % (+ 5 points [− 3 ; + 13]) ; ballon à 10-25 m, excès 3,85 → 3,23 m ; écart absolu moyen de 10 à 70 m, 3,96 → 3,68 m.

**À signaler au propriétaire :** la question du 24/12/2026 annonçait une place visée 2,6 m plus basse sans dire que les plafonds en absorbent une part.

**Décision du propriétaire (24/12/2026)** : « Chercher le retard d'abord (Recommandé) » (DEC-270). D-86 reste ouverte en deux parts : (a) retard des joueurs, `L54b2`, porte 3 ; (b) essai à 0,63 rejoué une fois à la clôture du `L27`, porte 4.

**Décisions de Fred** : DEC-269 et DEC-270, niveau 3, validées par le propriétaire. Aucune de niveau 1 ou 2.

**Tests** : suite complète 4 857 passés, 5 ignorés (tests NLG), 0 échec (PC, `-n 18`, 6 min 17 ; `L196-suite.txt`), soit 15 de plus qu'au `L54b1` (13 pour la nouvelle sonde, 2 pour `components`). Non exécutés : `ruff` (absent du poste) et les tests `integration`. Rien à vérifier à l'écran : le jeu est inchangé.

**Durée** : estimée 2 h 15, réelle environ 1 h 20 (− 41 %) : l'essai n'étant pas retenu, ni code moteur ni série de 100 matchs. Machine : environ 30 min.

**Clôture, premier passage (24/12/2026)** : expert `APPROVED_WITH_RESERVATIONS`, deux réserves de rédaction, aucune de fond (A1 : deux chiffres sans relevé conservé ; A2 : le premier terme du partage ne mesure pas que la part du ballon) ; contrôle qualité `VALIDÉ`, six remarques sans blocage. Corrigé : deux relevés ajoutés, libellé et textes précisés, partage de l'essai ajouté à `comparer`, assertions renforcées et un test du rapport (chiffres des séries inchangés). Code retouché : les deux revues sont refaites.

**Clôture, second passage (24/12/2026)** : expert `APPROVED`, aucune anomalie (réserves A1 et A2 levées) ; contrôle qualité `VALIDÉ` ; clôture `VALIDÉ`. Remarque reportée à la fiche `L27` : assertions à compléter sur `compare` avant d'y rejouer l'essai.
