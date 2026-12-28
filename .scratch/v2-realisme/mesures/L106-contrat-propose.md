# L106 : contrat de la porte 3, projet de Fred (28/12/2026)

Proposé, **non validé** : en attente du propriétaire (questions 1 à 4). Rapport tel quel. Vérifié ensuite par la session : révision du `L164d` = `7a8a327b` ; recalage du risque de passe (DEC-265) confirmé absent (aucun lot au tableau, `possession.py` encore sur la mesure du `L38b`).

Niveau : 3 — contrat de la porte 3 prêt à soumettre : candidat = moteur d'après le `L56b`, 23 lignes à verdict plus la fidélité, 4 questions au propriétaire ; issue la plus probable : rouge sur les pressings (D-82).

Lecture seule : rien lancé, rien modifié. Aucun souvenir de la mémoire n'a été utilisé.

## 0. Les trois réponses du 28/12/2026

- **« Option 1 »** : arrêts du gardien refaits en phase 4. Question retirée, manques en lignes témoins.
- **« oui, l'alignement en tête de phase 4 »** (`L202`, DEC-320) : question retirée, remesure de D-87 gardée.
- **« oui, on joue la porte 3 sans le dribble »** : question de la DEC-316 tranchée. « Option 1 » seule ne la couvrait pas : au `L106`, cette réponse est écrite sous la seconde question, qui parle du pied, du rebond, des ballons bloqués et de la tête, pas du duel. La troisième réponse était donc utile.

**Textes à mettre à jour :**
- `L106` : ligne 37 (« bloquée par la réponse du propriétaire »), ligne 39 (réponse à ajouter), « 100 matchs, PC » dans les critères et « doit être nul » (métrique 8, contredit la dette acceptée D-113).
- DEC-316 : son point 3.
- `docs/NEXT_ACTIONS.md` : ligne 6 (« sa série attend deux réponses »).

**Contradiction à signaler (rang 1).** Deux décisions se disputent le début de la phase 4 : `ATT-02c` « avant ses autres lots » (DEC-280) et `L202` « premier de la phase 4 » (DEC-320). Proposition : `ATT-02c` et le diagnostic sans code du `L202` sur le même moteur, avant tout code du `L202`. Les deux sont alors respectées. À dire au propriétaire, pas à trancher en silence.

## 1. Contrat proposé, à coller dans `docs/agents/portes.md`

> ## Contrat de la porte 3 (gardien, `L106`)
>
> *Proposé le 28/12/2026. À valider par le propriétaire avant toute série du candidat.*
>
> **Candidat** : moteur d'après le `L56b` (révision et empreinte à écrire ici à sa clôture). S'il est clos sans code gardé : moteur `e4d0bf49`.
> **Changements depuis la porte 2** : `L164c2`, `L164d`, `L101`, `L201`, `L100a1`, `L100b`, `L100c`, `L56b`.
> **Référence d'avant la phase** : `d26dc1aa` (`L195`, empreinte `93222707b6e059d7`). **Référence fixe de la dérive** : porte 1, `236986c`.
> **Machine** : cloud des deux côtés (GitHub). Graines 0 à 99, rejeu 100 à 199 ; face-à-face : 300 matchs, graines 7 500 à 7 799. Code figé.
>
> **Déjà vu avant ce contrat** : la batterie, les gardes et l'écran du `L100c` (cloud), et la batterie des `L164d` et `L201` contre la porte 1 (PC). Le `L56b` ne devrait toucher qu'environ 5 matchs sur 100, et ses propres séries couvrent les graines 0 à 99. La dérive n'est donc pas à l'aveugle. À l'aveugle : lignes de défense, fidélité, D-82 avec sa nouvelle définition, D-87.
>
> ### A. Défense, contre `d26dc1aa` (8 tests, Holm à 0,05, 100 matchs)
>
> | Lignes | Métrique | Rouge si | Plus petit écart vu |
> |---|---|---|---|
> | 1, 2, 3a, 3b, 4 | lignes de la porte 2, définitions inchangées | comme à la porte 2 | 4,5 % ou moins |
> | 16, 17 | retournements et sauts de la dernière ligne | hausse, hors de + 5 % | 4,5 % ou moins |
> | 18 | alignement de la dernière ligne | hausse, hors de + 5 % | 4,5 % ou moins |
>
> Les autres lignes de la porte 2 sont lues par la batterie (B) ou par les gardes (D), une seule fois.
>
> ### B. Dérive cumulée, contre la porte 1 (12 lignes de la batterie, DEC-256)
>
> - Bande max(± 5 %, ± 1,96·SE appariée), sens de dégradation du tableau de la batterie. Rouge si la sortie est confirmée sur les graines 100 à 199.
> - **Ligne 9** (course rapide) : référence `L188` (`fb274824`), déplacement rendu définitif par la DEC-NNN ; l'écart contre la porte 1 reste affiché.
> - **Ligne 4** (pressings, D-82) : référence porte 1, sauf décision datée du propriétaire prise après la mesure du réel et avant toute lecture de D-82 sur le candidat. Dans ce cas, verte si le candidat est non inférieur au réel (borne basse de E d'au moins − 5 %) **et** ne baisse pas hors bande contre le `L164d`, avec la définition de la DEC-294.
> - **Lignes 10 à 12** (buts, tirs, face-à-face) : même lecture, jamais un réglage.
>
> ### C. Gardien, sur le candidat (3 lignes, chacune seule)
>
> | # | Métrique | Rouge si | Départ connu | Matchs |
> |---|---|---|---|---|
> | G1 | gardien arrêté au moment du tir, en face-à-face (gardiens au sol compris, comme au `L100b`) | intervalle pas entièrement au-dessus de 50 % | 67,3 % [63,4 ; 71,1] | 300 |
> | G2 | ballons en profondeur du `L101` : K1 (« B gardé ») et K3 (« parti, il garde ») | K1 : borne basse à 17 % ou moins (6,8 % d'avant + les 10 points exigés) ; K3 : borne basse à 50 % ou moins | 58,6 % ; 86,6 % [78,0 ; 94,3] | 100 |
> | G3 | critère de refus du `L106` : issues des face-à-face | aucune issue autre qu'arrêt ou but dont l'intervalle exclue 0 | passes 28 % avant le `L100a1` | 300 |
>
> G1 ou G2 manqué : rejeu sur des graines neuves, même nombre de matchs, puis propriétaire.
>
> ### D. Gardes
>
> - Gardes exécutables : ballons libres contre `fb274824` ; course rapide des DC (plafond 435 m) et des MDC contre `6d52f4a0`. Sortie : rejeu 100 à 199, puis propriétaire.
> - Hors-jeu entre 3 et 5 par match (D-08).
> - Contrôle complet « 99 contre 11 » et suite complète verts.
> - Risque de passe (K1) : rapporté sans bloquer, si le propriétaire reporte le recalage (question 3).
>
> ### E. Fidélité aux attributs, notes 60 et 85 (DEC-257)
>
> Défense : `sonde_fidelite`, plan `ATT-02a`, 864 matchs. Gardien : `sonde_gardien`, rejeu 216 matchs.
>
> **Une seule règle, pour tous les attributs :**
> 1. **Effet non établi**, ou **sens inverse établi** : rouge. Le sens inverse passe avant toute autre cause, « saturation » comprise. « Trop peu de matchs » n'est pas rouge d'office : une extension, puis propriétaire. Tendances (Aggression, Rushing Out, Eccentricity) : effet visible, sans sens exigé.
> 2. **Attribut déjà visible** (15 %) :
>    - estimation à 15 % ou plus : tenu ;
>    - intervalle entier sous 15 % : extension sur graines neuves ; rouge si l'intervalle des deux séries réunies est encore entier sous 15 % ;
>    - estimation sous 15 % mais intervalle qui contient 15 % : même extension ; s'il contient encore 15 %, « au ras du seuil » : effet établi, pas de rouge.
> 3. **Une seule extension** par attribut, jamais deux.
>
> **Ce que cette règle voit.** Marking (15,4 %, ± 2,3 points) : un effet resté à 15,4 % ne devient presque jamais rouge ; un effet tombé à 10 % est vu presque toujours, à 12 % environ trois fois sur quatre. One on Ones (22 %, ± 7 points à 216 matchs) : seule une chute sous 8 % environ est vue ; « tenu » y veut dire « pas de forte perte vue ».
>
> **Contrôle du gardien en match, un attribut à la fois** : Reflexes et One on Ones seulement, 54 graines dans les deux sens chacun, rapporté sans verdict. Les autres gardent leur rejeu. Throwing : refait seulement si la phase 3 a changé la relance à la main ou le choix du partenaire (DEC-282).
>
> ### F. Incomplet par construction, sans verdict
>
> - Gestes contre le gardien (métriques 2, 3 et 6) : 0 ; reprise au `L25`. Un plongeon raté n'est pas une feinte réussie ; les gestes contre un défenseur sont comptés à part.
> - Arrêts du pied : 0 ; rebond devant le gardien ; tête au but encore à 108 km/h : phase 4 (DEC-319).
> - Penaltys sur face-à-face (métrique 4) : `L100a2`. Lob : `L100d`.
> - Sorties du gardien : à relire après le `L202` et le `L27`, car la ligne défensive reste mal alignée et trop haute.
>
> ### G. Lectures seules, chacune avec ce qu'elle déclenche
>
> | Lecture | Suite |
> |---|---|
> | D-116, en tête du rapport | porteur (question 4) |
> | D-113, gardien battu de près sans geste | intervalle entier au-dessus de 0,25 par match : question au propriétaire |
> | Issues sur 8 catégories, passes par direction, conversion par situation, géométrie, cas extrêmes (minute, joueurs) | point de départ du `L25` et du `L58` |
> | Captés, repoussés, claqués, relâchés ; montants (300 matchs) | point de départ du `L58` |
> | Réussite des tirs à 0-6, 6-11 et 11-16 m | D-83, D-95 |
> | D-87, `scripts.sonde_marqueur` | sert de base au `L202` si l'empreinte du moteur n'a pas changé |
> | D-49, grappes | au-dessus de 7,99 %, confirmé sur 100 à 199 : propriétaire |
> | D-09, côté faible | hors de ± 20 % du réel : propriétaire |
> | D-68, C2' | base du lot porteur |
> | D-79 | contrôle à l'œil, exemples prêts |
> | Écran (DEC-258), contre `d26dc1aa` | rapporté |
>
> Couverture du presseur (ligne 5), hors-jeu (ligne 8) : « vert » y veut dire « rien vu », car seul un écart d'environ 16 à 19 % se voit à 100 matchs.
> **Citées, non rejouées** : D-73, D-84 (b), D-88, D-90, D-98 à D-100. Le lot porteur remesure sa base.
>
> ### H. Contrôle des outils, avant les séries
>
> - Graines 0 à 4 de `d26dc1aa` et de `236986c` : empreintes des matchs identiques avec et sans sonde.
> - Sonde modifiée ou nouvelle : dix cas relus à la main, relecture par `simulafoot-test-advisor`.
> - D-82, avant toute mesure, puissance calculée et écrite. La condition « redonner 0,2075 et 0,1588 match par match » (valeurs du PC) devient « redonner match par match la ligne du banc cloud, sur les mêmes matchs ».
>
> ### I. Verdict et critère d'arrêt
>
> - **Verte** si : aucun rouge confirmé en A, B, C et E ; gardes tenues ou tranchées ; contrôle « 99 contre 11 » et suite verts.
> - **Arrêt** au premier rouge confirmé : retour au propriétaire, aucun correctif ni réglage dans le `L106`.
> - La session applique ces règles, l'expert vérifie ; l'auteur du contrat ne conclut pas (DEC-260).

## 2. Références à rejouer, et ordre

**Avant les réponses du propriétaire** (ni le candidat ni une donnée à télécharger) :
1. Écrire la DEC ci-dessous.
2. Corriger les sondes (partie 3) et les contrôler.
3. Lancer les références, dans cet ordre :

| Révision | Mesure | Graines | Matchs |
|---|---|---|---|
| `236986c` | banc ; relevé D-82 sur les mêmes matchs si la sonde est prête | 0 à 99, 100 à 199 | 200 |
| `fb274824` | banc (les graines 0 à 99 existent : `L188-cloud-100.json`) | 100 à 199 | 100 |
| `d26dc1aa` | banc et écran | 0 à 99 | 100 |
| `d26dc1aa` | bloc, trace, ligne, alignement | 0 à 99 | 4 × 100 |
| `L164d` (révision à lire dans `git log`) | D-82 | 0 à 99 | 100 |

Le relevé D-82 attend la puissance écrite et la sonde contrôlée, pas le propriétaire.

**Après l'accord de téléchargement** : D-82 sur les vrais matchs, puis décision datée du propriétaire.

**Après la validation du contrat, la réponse sur le recalage (question 3) et la clôture du `L56b`**, sur le candidat :
1. Banc 0 à 99 repris du `L56b` si l'empreinte est la même ; banc 100 à 199 tout de suite, car une alerte est presque sûre.
2. Bloc, trace, ligne, alignement (4 × 100).
3. Face-à-face (300).
4. Marqueur, grappes, risque de passe, côté faible, C2' (100 chacun).
5. Fidélité (864 + 216 + 216).
6. **D-82 en dernier**, après la décision sur sa référence.

**Machine**, extrapolé de « 300 matchs en 35 à 100 min » : références environ 900 matchs, 1 h 45 à 5 h ; candidat environ 2 700 matchs, 5 à 15 h, hors rejeux et extensions.

**Texte de la DEC à écrire avant ces séries :**

> ### DEC-NNN — Références de la porte 3 rejouées dans le cloud ; référence `L188` de la course rapide et des ballons libres (Fred, niveau 3)
>
> - **Date** : 28/12/2026 (avant toute série de référence de la porte 3)
> - **Ticket** : `v2-realisme/L106` ; concerne DEC-214, DEC-215, DEC-254, DEC-256, DEC-294, DEC-301
> - **Question** : quelles références rejouer dans le cloud, et garde-t-on le déplacement provisoire vers le `L188` ?
> - **Contexte** : à graine égale, un match diffère entre le PC et le cloud. Le déplacement vers le `L188` devait être redécidé après le `L195`. Le `L195` l'a laissé presque inchangé : ballons libres 125,3 → 125,1 ; course rapide des neuf postes entre − 4,4 et + 2,6 %. Contre la porte 1, la course rapide reste plus basse de 7,9 à 15,9 % selon le poste.
> - **Décision** : (1) mêmes révisions, mêmes graines, dans le cloud : `236986c` (0 à 199), `fb274824` (100 à 199), `d26dc1aa` (0 à 99). Changement de machine, pas de référence. (2) Proposé au propriétaire : le `L188` devient la référence définitive de la ligne 9 et des ballons libres ; les gardes DC et MDC gardent `6d52f4a0` (DEC-287, DEC-289). Un retour vers la porte 1 n'est pas une dégradation. (3) Aucun déplacement pour D-82. (4) Contrôle de l'instrument D-82 contre le banc cloud, match par match, au lieu des valeurs du PC.
> - **Justification** : la baisse vient de la lecture des passes devenue juste (DEC-214), pas du défaut corrigé au `L195`.
> - **Alternatives rejetées** : comparer cloud et PC ; revenir à la porte 1 pour la course rapide (rouge sur une dette déjà acceptée) ; prendre le `L195` comme référence de dérive (efface la dérive de la phase 2).
> - **Risques** : une petite part du défaut d'avant le `L195` reste dans la référence ; valeurs du candidat déjà presque connues.
> - **Critère d'arrêt** : empreintes différentes avec et sans sonde, série refusée ; point 2 refusé, ligne 9 relue contre `236986c`, sans nouvelle série.
> - **Statut** : proposée ; point 1 : règle écrite (DEC-301) ; point 2 en attente du propriétaire.

## 3. Code de sonde manquant (hors moteur)

| Travail | Estimation |
|---|---|
| `scripts/diagnostic_face_a_face.py` : valeurs par match et intervalles ; 8 catégories ; angle, bissectrice, profondeur ; passes par direction ; plongeon compté comme un geste (sinon le « sans geste » est faux) ; gestes contre un défenseur à part ; cas extrêmes | 1 h 45 |
| Sonde D-82, moteur et réel, une seule définition | 2 h |
| Suites des arrêts, montants, réussite des tirs par distance | 1 h |
| `scripts/sonde_gardien.py` : contrôle attribut par attribut, plongeon lu avec One on Ones (sans vote), tirs cadrés subis | 1 h |
| `scripts/sonde_fidelite.py` : dans `cause()`, sens inverse avant « saturation » ; libellé « extension à jouer » ; règle E | 45 min |
| `scripts/porte.py` : table « 3 », dérive sur deux séries | 45 min |
| **Total** | **7 h 15** |

Estimation à la convention du projet, confiance faible, contre 2 h écrites au `L106`. Au-delà de 4 h, le découpage s'examine : je propose les outils et les références d'abord, puis la porte.

## 4. Questions au propriétaire, en une séance

**1. Validez-vous le contrat de la porte 3 ?**
Il vérifie que le gardien sort au bon moment, s'arrête avant le tir, que ses qualités se voient, et que la défense n'a pas reculé. La course rapide y est comparée au moteur du 21 décembre, pas à la porte 1 : les joueurs sprintent environ 12 % de moins qu'à la porte 1, baisse que vous avez déjà acceptée.
*Avis : oui. Si je me trompe : ce manque de sprints reste jusqu'à la calibration.*

**2. Pressings : puis-je télécharger de vrais matchs (SkillCorner, Metrica) et les prendre pour juges si notre jeu les égale ?**
Presser fait récupérer le ballon environ 23 % moins souvent qu'à la porte 1, sans que l'on sache si la porte 1 était réaliste. Si notre jeu fait au moins aussi bien que les vrais matchs, on juge contre eux ; sinon, la porte 1 reste la règle. Vous verrez le chiffre avant que le moteur final soit mesuré.
*Avis : oui aux deux. Si je me trompe : presser rapporte trop peu jusqu'à la phase 4.*

**3. Le recalage du risque de passe, prévu avant cette porte, peut-il attendre la phase 4 ?**
Le passeur se croit un peu moins sûr qu'il ne l'est : il juge 86 passes sur 100 réussies, il en réussit 89. Vous aviez choisi de corriger cela en fin de phase 3, et je n'en trouve aucune trace. La phase 4 changera la défense et les passes : il faudrait le refaire.
*Avis : attendre, une seule fois, après le `L27` et le `L21`. Si je me trompe : des passeurs un peu trop prudents d'ici là. Si vous préférez maintenant : la porte attend ce lot.*

**4. Acceptez-vous ce rangement des défauts restants ?** Un seul oui, ou citez la ligne à changer.

| À l'écran | Où |
|---|---|
| Ballon qui entre dans le but sans tireur, jugé corner ou sortie de but, environ un par match (D-107, D-108) | petit ticket, juste après le `L202` |
| Arrêts et sorties aériennes du gardien, dont l'effet de Reflexes (dettes n° 15 et n° 19, D-95, D-103, D-111, D-115, D-116) | `L58` |
| Gardien battu de près sans un geste (D-113) | `L25`, avec le duel |
| Gardien qui juge trop bien sa course (D-112) | `L100a2`, après la calibration |
| Joueurs qui hésitent et repartent, course des milieux défensifs (D-98 à D-100, D-104, D-109) | lot « aller au bout de sa course » |
| Joueurs en grappe autour du ballon (D-49, D-46) | `L21` |
| D-106 | `L27` |
| Perte près de son but, trop souvent suivie d'un tir : 37 % contre 17 % au réel (D-89, D-118) | `L150`, avancé en phase 4 |
| Un tir sur six marque, contre un sur dix au réel (D-83) | modèle de frappe (`L32`), relu à la porte 4 |
| Jeu long et relance à la main du gardien, effet peu visible (D-96, D-97) | après la calibration |

*Avis : oui. Si je me trompe : un défaut arrive un lot trop tard, aucun n'est perdu.*

## 5. Issue la plus probable

- **Rouge presque certain** : pressings (D-82), si la porte 1 reste la référence : 0,16 contre 0,21, stable sur les deux séries. Avec les vrais matchs, issue inconnue ; « ambigu » est plausible avec 20 matchs réels.
- **Alertes possibles** : hors-jeu (4,0 à 4,3 contre 4,66), buts (5,9 et 6,5 contre 5,8 sur les graines 0 à 99, porte 1 lue sur PC), One on Ones au ras du seuil.
- **Probablement verts** : course rapide contre le `L188`, compacité, face-à-face (environ 15 contre 20,6), tirs après une perte (8,0 contre 10,1), G1 à G3, gardes. La hausse de 6,9 à 8,0 tirs après une perte, acceptée « relue à la porte 3 », est ainsi close par la batterie, sans question.
- **Défense (A)** : inconnue.

**Si D-82 rend la porte rouge** : elle reste rouge, jamais requalifiée. Pas de correctif en phase 3, car aucun lot de la phase n'en traite la cause. Je demanderais une dérogation écrite (règle 3 du `L136`) pour ouvrir la phase 4 avec ce seul rouge, son diagnostic sans code placé au `L27` avec D-76, et D-82 bloquante à la porte 4. Tout autre rouge confirmé : arrêt, sans dérogation demandée.

## 6. Alternatives rejetées, confiance, limites

**Rejeté** :
- rejouer les 28 lignes de la porte 2 : doublons avec la batterie ;
- 300 matchs « avant » pour les face-à-face : ne change aucun verdict ;
- une exception réservée à Marking : une règle au cas par cas ;
- le contrôle en match des sept notes du gardien : plus de 1 000 matchs pour Kicking seul. Cela réduit la DEC-279, point 4 : à signaler avec la question 1.

**Confiance** : moyenne à élevée sur la structure ; élevée sur D-82 contre la porte 1 ; faible sur D-82 contre le réel et sur les estimations.

**Non vérifié, à contrôler par la session** :
- révision du `L164d` ;
- taille du téléchargement, à annoncer au propriétaire ;
- sonde exacte de C2' (D-68) ;
- compatibilité des sondes actuelles avec les vieux moteurs ;
- absence du recalage dans tout l'historique Git : je me fonde sur `docs/DETTES.md` (D-50, « lot créé à la reprise », ouverte) et sur `v2engine/possession.py:117`, qui cite encore le `L38b` ;
- graines 7 500 à 7 799 : hors de la réserve (`scripts/graines_validation.py`) et non trouvées dans les tickets.

**Sources lues** (sous `/home/user/Projet-foot/`) : `CLAUDE.md` ; `docs/agents/portes.md` ; `docs/agents/poste-cloud.md` ; `docs/agents/gardes-dettes.json` ; `docs/DECISION_LOG.md` (dont DEC-256, 257, 260, 265, 279, 282, 294, 316, 319, 320) ; `docs/DETTES.md` ; `docs/NEXT_ACTIONS.md` ; fiches `L106`, `L202`, `L136`, `L56b`, `L100a1`, `L100b`, `L101`, `L164d` ; `scripts/porte.py`, `diagnostic_face_a_face.py`, `sonde_fidelite.py`, `sonde_gardien.py`, `sonde_alignement_ligne.py`, `graines_validation.py` ; relevés `L100c-*`, `L100e-*`, `L100a1-base.log`. Aucune source externe.

## 7. Entrée DECISION_LOG proposée

> ### DEC-NNN — Contrat de la porte 3 (Fred, niveau 3)
>
> - **Date** : 28/12/2026 (avant toute série du candidat de la porte)
> - **Ticket** : `v2-realisme/L106` ; concerne DEC-256, DEC-257, DEC-260, DEC-265, DEC-279, DEC-294, DEC-316, DEC-319, DEC-320
> - **Question** : quelles lignes jugent la porte 3, contre quelles références, avec quelle règle au ras des seuils ?
> - **Contexte** : duel avec le gardien et arrêts refaits en phase 4 (propriétaire, 28/12/2026 : « Option 1 » ; « oui, on joue la porte 3 sans le dribble ») ; Marking et One on Ones au ras de 15 % ; D-82 à environ − 23 % contre la porte 1.
> - **Décision** : 8 lignes de défense contre `d26dc1aa`, 12 lignes de dérive contre la porte 1 (ligne 9 contre le `L188`), 3 lignes du gardien, fidélité avec une règle unique (perte rouge seulement si elle est établie et confirmée) ; manques connus en lecture seule ; contrôle du gardien en match réduit à Reflexes et One on Ones.
> - **Justification** : chaque ligne change une décision ; aucune ne vise un volume.
> - **Alternatives rejetées** : porte 2 rejouée en entier ; exception par attribut ; série « avant » des face-à-face ; sept contrôles séparés.
> - **Risques** : batterie du candidat presque connue ; puissance faible sur One on Ones, la couverture du presseur et le hors-jeu ; règles et avis du même auteur.
> - **Critère d'arrêt** : premier rouge confirmé : arrêt et retour au propriétaire, aucun correctif dans le `L106`.
> - **Statut** : proposée, en attente du propriétaire (questions 1 à 4).