# L100c: Face-à-face : les options de l'attaquant

**Lot créé le 09/12/2026**, par découpage du `L100` (cahier des charges du propriétaire et sa revue, 09/12/2026).

**What to build :** l'attaquant score ses options normalement ; le choix émerge du scoring, pas d'une règle :

- **tirer** (pénalisé par l'angle fermé, `L100b`) ;
- **feinter** (gestes contre le gardien du `L100a1`) ;
- **passer, au sens large** : en retrait, latéralement vers un coéquipier démarqué, en avant (dernière passe), centre en retrait ; la cible est choisie par le scoring des passes (`L43a`, `L99`) ;
- **continuer**, si l'angle est encore ouvert ;
- le **lob** est au `L100d`.

La « feinte obligatoire » doit émerger du tir pénalisé par l'angle fermé.

**Attributs, par rôle :**

| Rôle | Attributs |
|---|---|
| tir | Finishing |
| feinte | Dribbling, Agility, Flair |
| passe et choix | Vision, Decisions, Composure |
| lob (`L100d`) | Technique, Composure |

`docs/CARTE_ATTRIBUTS_V2.md` (Flair et Composure ont déjà des rôles : vérifier avant le code).

**Constantes :** à figer dans ce ticket **avant le code et avant le `L106`** (qui les mesure).

**Blocked by :** `L100b`, `L43a` (livré), `L99` (passes qui traversent le bloc).

**Lien :** `L106`, `L100d`.

**Bloque :** `L100d`.

**Status:** en cours (27/12/2026) : diagnostic, jeu inchangé ; aucun code avant l'accord du propriétaire

## Analyse avant tout code (27/12/2026, moteur `fe2e6d66f1d7dc84`)

- **La fiche est en partie périmée** : tir, passes, conduite et gestes du duel sont déjà comparés dans la même monnaie (`decision.evaluate_options`). Il manque trois choses à l'attaquant :
  - (A) le côté visé est tiré à pile ou face, et la place du gardien est lue sans son erreur (D-114) ;
  - (B) aucun geste contre le gardien (`duel.take_on_defender` l'exclut) ;
  - (C) il ignore le plongeon (D-110).
- **Calcul hors match** (notes à 70, tireur à 14 m, gardien décalé de 1 m) : 0,358 du côté ouvert, 0,213 de l'autre (`mesures/L100c-controle.log`).
- **Précédent** (`05l`, 22/11/2026) : lecture parfaite du meilleur côté essayée puis écartée, 5,02 buts, « gardien exploité ».

### Avis de Fred (27/12/2026, niveau 3 ; soumis au propriétaire avant tout code)

- **Périmètre proposé** : A seul ici. B et C forment un seul mécanisme (le plongeon est l'issue du geste, pas de second tirage), dans un lot suivant, avec sa série, avant la porte 3 : écart à B6 (DEC-303).
- **Loi A** : P(côté 0) = Φ((v0 − v1) / (√2 σ)), σ = `perception_error` (Decisions, gêne 0) × la meilleure des deux chances. Même loi pour décider, tirer et l'xG ; tous les tirs, tête comprise ; vraie place du gardien, temps au sol compris. Aucune constante neuve.
- **Revient sur le point 4 de la DEC-308** (le tireur ne voit pas l'erreur) : son motif, « tirer plus sans viser le côté ouvert », tombe si le côté est choisi.
- **Rejetés** : deux options de tir (deux erreurs gonflent le volume) ; chance de lire selon une note (courbe neuve) ; lecture parfaite ; face-à-face seulement (saut dès qu'un défenseur approche).
- **Cumuls à mesurer** : Decisions agit sur le choix de tirer puis sur le côté ; Positioning du gardien sur le nombre de tirs et sur leur issue. Composure écartée du côté : elle règle déjà la précision du même tir.
- **Autres dettes** : D-105, D-106 (porteur proposé `L27`), D-109 (témoin), D-116 (à la porte 3) : hors de ce lot, à soumettre au propriétaire.

### Diagnostic : protocole et seuils, écrits avant la série (27/12/2026)

- **Classification** (si correctif) : systémique ; fusion après la porte 3, sur GO du propriétaire. **Critère d'arrêt** : un des critères d'après code manqué : correctif retiré, sans seconde version.
- **Série** : jeu inchangé, 300 matchs, graines 5 900 à 6 199 (neuves), GitHub Actions. Sonde `mesures/l100c_sonde.py`, contrôles `mesures/l100c_controle.py`. Intervalles à 95 % par tirage des matchs (4 000).
- **Valide seulement si** : 8 empreintes sur 8 égales avec et sans sonde ; moyenne des deux côtés égale à `occasion_quality` et à la valeur du tir calculée par le moteur (écart sous 1e-9) ; part de tirs rejouée en ombre égale à la part jouée à 0,01 près (tolérance resserrée de 0,02 à 0,01 après l'essai, conduites désormais rejouées avec l'Anticipation du porteur), sinon les tirs en plus de Q2 ne se lisent pas ; tirs en face-à-face retrouvés : 2,1 ± 0,35 par match.
- **Effet attendu à l'écran** : l'attaquant tire plus souvent là où le but est ouvert. Indicateurs directs, affichés à côté de Q1 : ballons réellement partis du côté nettement moins bon ; tirs à côté vraiment ouvert (0,50 ou plus, l'autre 0,25 ou moins).
- **Q1, côté nettement moins bon ou tir ignoré** (dénominateur : le match ; au plus un par possession) : (a) tir **visé** du côté nettement moins bon, écart d'au moins 0,15 (proxy : à 14 m, environ un tir sur trois part de l'autre côté de l'axe que sa visée ; l'écart peut venir d'un défenseur, pas seulement du gardien) ; (b) seul face au gardien, autre choix alors que le tir du meilleur côté vaut 0,15 de plus, et aucun tir, ni choix de tirer, dans la possession (sous-estimé : ni passes de première, ni têtes).
  - intervalle entier au-dessus de 0,5 : positif, correctif proposé au propriétaire ;
  - entier sous 0,2 : négatif, aucun code, D-114 gardée avec sa fréquence, retour au propriétaire (il l'a dite « à corriger ») ;
  - sinon : ambigu, propriétaire, sans seconde série d'office.
- **Q2, buts attendus en plus** : à tirs égaux, puis avec les tirs en plus. Haut de l'intervalle du total au-dessus de 0,34 (bande des buts au `L100b`) : le propriétaire en est averti avant le code. Aucun réglage pour compenser.
- **Q3, poids de Decisions** : effet de 60 → 85 par le côté contre celui de la note de tir, mêmes tirs. S'il n'est pas établi plus petit : propriétaire.
- **Finishing et choix de tirer** (question du propriétaire, 27/12/2026 : « ne serait il pas pertinent qu'il influe dans le choix du dernier geste? ») : déjà le cas dans le code (la chance de but que l'attaquant compare aux autres options lit sa note). Mesuré sans verdict : part de tirs en ombre dans la surface, Finishing 60, 75, 85 et 90. Aucune prime ajoutée (double comptage).
- **Tirs en plus** : sans déduire ce qu'aurait donné l'action remplacée.
- **Notes relevées** à chaque tir (Decisions, Finishing, Long Shots, Composure) : la variante « Decisions et Finishing » se calcule sur les mêmes tirs, sans nouvelle série.
- **Non mesurés ici** : Decisions sur le choix de tirer, Positioning sur le nombre et l'issue des tirs ; à lire après code.
- **Contrôle de sonde (DEC-260), premier passage : À CORRIGER**, cinq points, tous repris avant la série : visée prise pour la trajectoire ; nom trop fort de (a) ; tir choisi compté dans (b) ; enchaînement des décisions pesé deux fois ; aucun cas réel relisible. Les seuils de Q1 et Q2 n'ont pas bougé.
- **Premier essai** (4 matchs, graines 9 300 à 9 303, exclus, déjà vu avant ces corrections) : Q1 1,25 ; à tirs égaux + 0,44 but ; total + 0,96.
- **Validation de la sonde corrigée** (mêmes 4 matchs, `mesures/L100c-validation.log`) : empreintes 4 sur 4 ; ombre moins jouée + 0,002 ; tirs choisis par match 33,0 joués contre 33,6 en ombre (loi actuelle : poids 1 ; le poids de la loi essayée est contrôlé à la main seulement) ; Q1 1,25 ; ballon réellement parti du côté nettement moins bon 1,25 ; aucun côté vraiment ouvert (0,50 contre 0,25) ; (b) 0 ; à tirs égaux + 0,44 but ; total + 0,99, sans déduction. Finishing 60 à 85, part de tirs dans la surface, loi actuelle : + 0,042 ; 75 à 90 : + 0,014.
- **Contrôle de sonde (DEC-260), second passage : SÉRIE POSSIBLE** (27/12/2026) ; quatre points non bloquants repris : tir choisi puis perdu exclu de (b) dans toute la possession, portée du contrôle de `chained`, puissance, lecture de la tolérance.
- **Puissance à 300 matchs** : Q1 environ ± 0,11 pour un intervalle de 0,3 entre les seuils ; ombre environ ± 0,002 pour une tolérance de 0,01, lue sur la valeur centrale, toutes décisions. Les tirs en plus en face-à-face ne se lisent que si l'écart de l'ombre y est faible aussi. Q1 dépend surtout de la fréquence des tirs à côtés inégaux : POSITIF très probable après l'essai.
- **Limites** : les tirs en plus sont lus sur des possessions qui ont suivi l'ancienne loi ; ni le gardien ni l'attaquant ne réagissent. (b) compare des valeurs calculées, pas ce que l'attaquant croit voir. Pour (b), la valeur des conduites ignore encore le plongeon : elle peut être trop haute, donc (b) trop bas.
- Les seuils sont de Fred (seuils de lecture, pas des repères réels).

### Demande du propriétaire (27/12/2026), à instruire avant le contrat

« Une bonne finition devrait améliorer la pertinence du choix final (dribbler le gardien, frapper, frapper fort, frapper enroulé, lobber, frapper croisé, frapper décroisé etc) ».

- **Dans ce lot** : le côté visé (croisé, décroisé). La loi A ne met l'erreur de choix que sur Decisions ; variante à instruire par Fred : erreur de choix du geste final réglée par Decisions et Finishing ensemble (contexte pondéré, règle R2). Poids : constante produit, au propriétaire. Cumul à vérifier : Finishing règle déjà la précision et la valeur de chaque côté.
- **Gestes absents du moteur** : dribble du gardien (lot B + C proposé, avant la porte 3) ; frappe forte, placée, enroulée (`L84`, après la calibration ; puissance au `L32`) ; lob (`L100d`, après la calibration).
- **Question ouverte** : avancer ou non le `L84` et le `L100d` avant la calibration (dérogation écrite nécessaire).

**Estimation révisée (27/12/2026)** : analyse 40 min, sonde et contrat 40 min, développement 40 min, tests 40 min, intégration et vérifications 40 min, total 3 h 20, confiance moyenne ; machine à part : diagnostic 35 min, série avant/après 1 h 10, suite 30 min. Périmètre changé : diagnostic ajouté, B et C sortis si le propriétaire l'accepte.

## Estimation (09/12/2026, périmée)

| Poste | Durée |
|---|---|
| Analyse | 30 min |
| Développement | 1 h 15 |
| Tests | 30 min |
| Intégration et vérifications | 40 min |
| **Total** | **2 h 55** |

Confiance : moyenne. Temps machine à part : série avant/après de 100 matchs, suite complète.

## Acceptance criteria (09/12/2026, à réécrire au contrat avant le code)

- [ ] Constantes figées dans le ticket avant le code
- [ ] Scène : angle fermé, coéquipier démarqué : passe ou feinte préférées au tir ; angle ouvert : tir ; coéquipier devant, latéral ou derrière : les trois passes possibles
- [ ] En match (100 matchs, PC, avant/après) : les 8 métriques du `L106` ; passes en retrait, latérales et en avant toutes non nulles
- [ ] Déterminisme ; suite complète passée

## Comments

