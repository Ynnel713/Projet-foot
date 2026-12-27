# CAL-01 — Checkpoint de calibration par porte

Créé le 17/12/2026 (DEC-090), lot `methode/CAL-01` (3 h), section « Outillage et méthode ». Revue de la feuille de route, partie 2.

**Rôle :** voir la dérive des volumes à chaque porte, pas seulement à la calibration (L80 à L82). La cible de calibration est actée : staging 6,02 → 2,7 buts par match (moyenne du build staging, 100 matchs, DEC-118 ; main 5,7) (`docs/SANITY_BAND.md`, DEC-137). CAL-01 **ne refuse jamais une porte** : il produit un rapport attaché à la porte.

## 1. Entrée

- **Quand :** le jour de chaque porte, après la série de la porte : `L142` (porte 1), `L54` (porte 2), `L106` (porte 3), `L144` (porte 4). Jamais avant.
- **Série :** 20 matchs, **graines 1 à 20**, sur la révision de la porte, poste PC, machine seule (aucune autre série en parallèle), 10 processus, comme la série main du 17/12/2026 (la baseline staging a tourné à 18, voir section 3) :
  `.venv\Scripts\python.exe -m scripts.bench_series 20 --debut 1 --processus 10 --json .scratch/v2-realisme/mesures/cal-NN-porte-<id>.json`
- Durée : environ 5 à 7 min de machine, environ 30 min avec la lecture et le rapport.

## 2. Mesure

Les dix volumes de `docs/SANITY_BAND.md`, lus dans le JSON comme **moyenne sur les 20 matchs de la liste `par match`[clé]** (chaque match pèse autant), lecture de la baseline. Pour les parts (tirs cadrés, passes réussies), cette moyenne diffère de la valeur agrégée du haut du JSON (tirs cadrés de la baseline : 36,3 % en moyenne par match, 36,5 % agrégé) : on compare toujours moyenne par match contre moyenne par match.

| Volume | Clé du JSON | Unité |
|---|---|---|
| Buts par match | `buts par match` | buts |
| Tirs par équipe | `tirs par équipe` | tirs |
| Tirs cadrés | `tirs cadrés (part)` | % |
| Passes (2 équipes) | `passes par match` | passes |
| Passes réussies | `passes réussies (part)` | % |
| Centres par équipe | `centres par équipe` | centres |
| Corners par match | `corners par match` | corners |
| Fautes par match | `fautes par match` | fautes |
| Hors-jeu par match | `hors-jeu par match` | hors-jeu |
| Tacles par match | `tacles par match` | tacles |

## 3. Référence

**Baseline staging du 17/12/2026** (20 matchs, graines 1 à 20, PC, `claude/v2-realisme-staging` 928393f ; `.scratch/v2-realisme/mesures/staging-staging-20.json`), recopiée dans `docs/SANITY_BAND.md` :

| Buts | Tirs / équipe | Cadrés | Passes | Réussies | Centres / équipe | Corners | Fautes | Hors-jeu | Tacles |
|---|---|---|---|---|---|---|---|---|---|
| 5,1 | 17,4 | 36,3 % | 1 299 | 83,3 % | 4,4 | 4,0 | 24,0 | 5,2 | 44,6 |

**Moyenne du build staging (18/12/2026, DEC-118) : 6,02 buts par match** (100 matchs, indices 21 à 120, IC à 95 % [5,54 ; 6,50], PC, `claude/v2-realisme-staging` 8673e2e, même moteur que 928393f ; `.scratch/v2-realisme/mesures/staging-staging-100-indices-21-120-20261218.json`). Autres volumes de cette série : tirs 17,7 par équipe, tirs cadrés 39,1 %, passes 1 290, passes réussies 83,2 %, centres 4,2 par équipe, corners 3,9, fautes 25,1, hors-jeu 4,5, tacles 46,9. Le 5,1 des graines 1 à 20 était un échantillon bas (IC de la série à 100 matchs excluant 5,1) ; il **reste la référence appariée de CAL-01** : une porte rejoue les graines 1 à 20 et se compare graine par graine, pas à la moyenne du build. Les 60 matchs de `SCE-01` (indices 201 à 260) ne sont pas réunis à cette moyenne (décision du propriétaire du 18/12/2026).

Réserve de mesure : la baseline staging a tourné sur 18 processus, la série main du même jour sur 10. Les volumes ne dépendent pas du nombre de processus (une graine par match), mais la durée par match si (124 s contre 172 s) : CAL-01 tourne à 10 processus pour que la durée reste comparable.

## 4. Rapport

Fichier `.scratch/v2-realisme/mesures/cal-NN-porte-<id>.md` (gabarit : `.scratch/v2-realisme/mesures/cal-XX-porte-ID.md` ; Windows refuse `<` et `>` dans un nom de fichier). Un tableau à trois colonnes de mesure (baseline staging, mesure de la porte, écart en %), plus la bande et le verdict de chaque volume :

- `dans la bande` : dans la bande de `SANITY_BAND.md` ;
- `hors bande (témoin)` : hors bande, écart à la baseline inférieur ou égal à ± 15 % ; rappelé au CAL-01 suivant, aucune dette (libellé ajouté pour le cas « simple témoin » de la décision du propriétaire) ;
- `hors bande (nommé en dette)` : hors bande, écart à la baseline supérieur à ± 15 % vers la bande ou sans lot d'origine identifiable ; inscrit au tableau des dettes ;
- `hors bande (à diagnostiquer avant la prochaine porte)` : hors bande, écart à la baseline supérieur à ± 15 % **en s'éloignant de la bande**, avec un lot d'origine identifiable ; nommé en dette aussi.

Un volume dans la bande mais à plus de ± 15 % de la baseline est noté `dans la bande` avec l'écart en commentaire.

## 5. Seuil d'alerte

- Écart à la baseline **supérieur à ± 15 %** : le volume est nommé en dette au tableau des dettes (`docs/agents/portes.md`) avec son lot d'origine probable (exemple : « buts + 18 % → dette portée par L20 / L23 »).
- Volume hors bande mais écart **inférieur ou égal à ± 15 %** : simple témoin, rappelé au CAL-01 suivant.
- 20 matchs donnent une direction, pas une significativité : aucun test statistique n'est tiré de CAL-01 (voir `POOL-01` pour les effets à confirmer), **sauf une exception** : CAL-01 est une lecture par porte ; le seul test qui en est tiré est le go/no-go de `L124` (intervalle à 95 % à 20 matchs, bascule sur les 100 matchs de la porte, puis propriétaire) — DEC-142. Le contrôle de la dette D-40 avant la clôture de `L91` reprend la même définition et la même bascule (DEC-146).
- **Bruit attendu** (réserve A2 de l'expert, acceptée par le propriétaire le 17/12/2026 : « Colonne « bruit attendu » (Recommandé) ») : sur 20 matchs, le hasard seul déplace déjà les buts d'environ 15 % d'une série à l'autre (erreur type de la différence ≈ 0,77 but). Le rapport porte, pour chaque volume, une colonne d'information « bruit attendu » : deux erreurs types de la différence des deux moyennes, calculées sur les listes `par match` des deux séries (√(s²_porte / 20 + s²_baseline / 20) × 2), en % de la baseline. Une dette dont l'écart reste dans ce bruit est marquée « dans le bruit ». Le seuil de ± 15 % est inchangé.

## 6. Ce que CAL-01 n'est pas

- Pas un critère de porte : la porte reste verte ou rouge sur ses propres critères de phase.
- Pas une cible : avant `L80`, aucun ticket ne vise un volume (règle d'or de `CLAUDE.md`).
- Pas un réglage : aucune constante n'est touchée à la suite d'un CAL-01 ; une alerte ouvre au plus un diagnostic.

## 7. Leviers par volume (annexe, DEC-109)

Ajoutée le 17/12/2026 sur décision du propriétaire, vérifiée et complétée le même jour par le lot `methode/CAL-01-LEVIERS`. Pour chaque volume hors bande, elle donne les comportements du moteur qui peuvent le faire bouger : les « leviers ».

**Règle.** Si un volume reste hors bande après `L80` à `L82`, ce n'est pas un raté de calibration. C'est le signal qu'un levier manque, et la suite est un ticket de comportement, pas un ticket de calibration. Avant `L80`, un levier lit son volume en **témoin**, jamais comme cible (règle d'or de `CLAUDE.md`). Un CAL-01 qui nomme une dette (section 5) cite le levier de ce tableau comme « lot d'origine probable », ou « aucun levier connu ».

**Lecture.** « Vérifié » : la fiche du lot décrit un comportement qui fait varier ce volume (fichier dans `.scratch/v2-realisme/issues/` ou `.scratch/v2-collectif/issues/`). « Indirect » : le lot agit sur ce qui suit l'événement, pas sur son nombre. « Non vérifié » : pas de fiche à lire (lots `SJ`), rattachement par le titre seul. Seuls les lots ouverts avant la calibration sont cités.

### 7.1 Les trois volumes de la liste du propriétaire

| Volume | Levier | Verdict | Ce que dit la fiche |
|---|---|---|---|
| Buts par match | `L148` (clos sans correction le 22/12/2026, dette D-71 : ce levier n'a pas agi) | vérifié | 31 buts encaissés dans les 15 s après une perte du gardien (100 matchs) ; prudence du porteur selon le coût de la perte |
| | `L157` | vérifié | l'option (A) du `L156` donnait + 10,9 % de tirs par équipe ; diagnostic des tirs en plus, puis redécision |
| | `L39` | vérifié | centre contré par le premier défenseur, centre trop près du gardien : erreur continue du centre |
| | `L70` | vérifié | la fatigue élargit la dispersion du geste : « la frappe ratée devient plus fréquente » (frappe de loin, centre long) |
| | ajouts : `L32`, `L30` ; `L100a1`, `L100b`, `L100c` ; `L62`, `L63`, `L64` | vérifié | part de tirs non cadrés (`L32` : 35b ; `L30` : arrivée du ballon) ; conversion du face-à-face (gardien qui s'engage, court à sa place ; options de l'attaquant) ; coups de pied arrêtés, avancés avant la calibration parce qu'ils produisent des buts (DEC-099) |
| Centres par équipe | `L39` | vérifié, **en partie** | la fiche porte l'**exécution** du centre (écart, hauteur, variété), pas la décision de centrer : elle change ce que donne un centre, peu leur nombre |
| | `L48` | vérifié | dédoublement du latéral (course qui amène au centre) |
| | `L10`, `SJ06`, `SJ08` | non vérifié | consigne de largeur ; latéral piston ; ailier classique |
| | — | **levier manquant** | aucun lot ouvert ne porte la **décision de centrer** (centrer plutôt que repiquer ou remiser) ; à 4,4 centres par équipe contre 10 – 16, c'est le premier levier à chercher si `L39` et `L48` ne font pas bouger le volume |
| Corners par match | `L93` | vérifié | levier **direct** : interception déviée qui peut sortir en corner ; constat de la fiche : 4,5 corners par match contre environ 10, 160 passes interceptées presque toutes contrôlées |
| | `L100a1` | vérifié | issue « dévié en corner » du face-à-face (15 % des arrêts gagnés dans la surface) |
| | `L39` | vérifié | centre contré par le premier défenseur (corner possible) |
| | `L60`, `L61` | **indirect** (correction de la liste de départ) | placement et exécution **sur** un corner : ils changent ce que rapporte un corner (buts, seconds ballons), pas le nombre de corners obtenus |

### 7.2 Les sept autres volumes

| Volume | Levier | Verdict | Ce que dit la fiche |
|---|---|---|---|
| Tirs par équipe | `L157` | vérifié | tirs en plus de l'option (A) : changements d'avis sans baisse de chance (18,3 %) |
| | `L148` (clos sans correction le 22/12/2026, dette D-70) | vérifié | moins de décisions risquées du porteur sous pression |
| | `L100c`, `L25` | vérifié | le tireur choisit son côté, avec erreur (`L100c`, tous les tirs : tirs de loin en hausse) ; feinte de frappe |
| | `L20` | vérifié | cadrage en un contre un : reculer, orienter vers l'extérieur, attendre le soutien |
| Tirs cadrés | `L32` | vérifié | puissance selon Long Shots ; effets sur la difficulté et la part de tirs non cadrés (35b) |
| | `L30` | vérifié | difficulté de frappe selon l'arrivée du ballon : risque de tir non cadré accru |
| | `L70` | vérifié | dispersion de la frappe avec la fatigue |
| | `L100b`, `L56` | vérifié | gardien qui court à sa place en face-à-face (volume de blocage et hauteur en dette, D-116) ; tir de la tête |
| Passes (2 équipes) | `L11` | vérifié | tempo du porteur : délai après contrôle, garder le ballon plutôt qu'une passe forcée |
| | `L21`, `L24` | vérifié | protéger le ballon, conserver dos au but au lieu de passer |
| | `L27` | vérifié | contrôle imparfait : plus de ballons perdus au contrôle, donc des possessions plus courtes |
| | `L12` | vérifié | style Possession et tempo |
| | — | **aucun levier direct** | aucun lot ouvert ne vise le rythme de passe lui-même (1 299 contre 850 – 1 050) ; il est rangé dans `L80` (« volumes, passes, rythme ») : s'il reste hors bande après `L80`, ticket de comportement sur le temps de possession du porteur |
| Passes réussies | `L157` | vérifié | 42,3 passes par match jouées dans une ligne fermée pendant la rotation, environ 24,8 pertes (dette n° 20 de `portes.md`) |
| | `L99` | vérifié | passes à travers deux ou trois adversaires : risque évalué contre réussite réelle |
| | `L40d`, `L40c` | vérifié | passe d'anticipation surestimée par le passeur ; passe lobée quand le sol est trop risqué |
| | `L44` | vérifié | sous pressing, solutions faciles (≥ 80 % de réussite) laissées au porteur |
| | `L27`, `L70` | vérifié | contrôle imparfait ; passe longue dégradée par la fatigue |
| Fautes par match | `L66` | vérifié | charge dans le dos, tenir l'adversaire : fautes nouvelles |
| | `L65` | vérifié | l'arbitre siffle ce qu'il voit : faute non vue = non sifflée |
| | `L23`, `L21` | vérifié | faute au duel au ballon ; le défenseur contre un porteur qui protège ne tacle qu'en contournant ou en faisant faute |
| | `L152` | **indirect** | répartit les fautes entre tacle gagnant et tacle raté « à nombre de fautes inchangé » : ne bouge pas le volume |
| Hors-jeu par match | `L65` | vérifié | l'assistant voit ou non le hors-jeu (position, angle) |
| | `L48` | vérifié | pas de course si elle met hors-jeu à coup sûr |
| | `L64`, `L63` | vérifié | ligne et piège au coup franc centré ; hors-jeu devenu vraie remise en jeu (`L63`, sans effet sur le nombre) |
| | dette D-08 | — | 5,2 par match sur staging contre 3,5 sur main (+ 45 %, `docs/DETTES.md`) : à attribuer au premier CAL-01 (`L142`) |
| Tacles par match | `L20` | vérifié | coller, passer devant ou rester à distance : moins de tacles tentés quand il contient |
| | `L23` | vérifié | duel au ballon libre : gain net, ballon contré ou faute |
| | `L21`, `L70` | vérifié | tacle seulement en contournant le porteur qui protège ; tacle dégradé par la fatigue |
| | `L152` | indirect | 8,55 tacles gagnés annulés par match sur 16,92 : change l'issue, pas le nombre tenté |

### 7.3 Ce que l'annexe n'est pas

- Pas une liste de réglages : aucun de ces lots ne vise son volume avant `L80` ; il le lit en témoin dans son rapport.
- Pas une garantie : un levier « vérifié » dit que le comportement peut faire bouger le volume, pas dans quel sens ni de combien.
- Mise à jour : un lot créé ou retiré qui touche un de ces dix volumes met cette annexe à jour à sa clôture.
