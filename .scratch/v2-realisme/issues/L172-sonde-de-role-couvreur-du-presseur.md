# L172: Sonde de rôle « couvreur du presseur » : qui couvre le presseur dans la moitié adverse

**Status:** livré (19/12/2026), validé expert + QC ; phase 1, ajouté à la fin, avant la porte 1 (`L142`) (règle 2 du `L136`) ; créé par l'audit de la feuille de route du 18/12/2026, lot 2, sur décision écrite du propriétaire du 18/12/2026 (« Crée le ticket, phase 1 (Structure d'équipe et collectif), avant L142 (porte 1), mesure seule, 2 h ») : dérogation à DEC-108 point 1 (règle 3 du `L136`), valable pour ce seul ticket (DEC-138).

**Origine :** D-36 (`docs/DETTES.md`) ; `L08d` (DEC-129) : la porte 1 devait lire, avant de trancher Q1, une sonde de rôle sur l'ellipse de couverture (`.scratch/v2-realisme/mesures/L08d-diagnostic-couverture.md`, section 4) ; l'audit du 18/12/2026 en fait un ticket à part, mesuré avant la porte, pour que `L142` décide sur un résultat et non sur une sonde à écrire le jour même.

**Question actionnable :** dans la moitié adverse, qui couvre le presseur, par rôle, avec quels attributs, et à quelle fréquence ? (Pas « le bloc se desserre ».)

**Prémisse vérifiée dans le code (18/12/2026), pas une hypothèse :** le rôle `COUVERTURE` n'est attribué que si le porteur est dans la moitié défendue (`v2engine/defense.py:681-682`, condition `own_half`, `v2-collectif/07`, 30/10/2026). Dans la moitié adverse, aucun joueur ne reçoit ce rôle. Seul autre rôle qui « couvre » un partenaire : le couvreur réservé d'une sortie de central (`_reserve_coverer`, `v2engine/defense.py:794-806`, `10b2`), qui ne vaut que pour un DC qui sort de sa ligne.

**Hypothèse à tester (écrite avant le lancement, DEC-108 point 3) :** en moitié adverse, la couverture mesurée du presseur (ellipse de couverture de l'indicateur « couverture du presseur ») vient surtout de suiveurs du pressing d'équipe lancés vers des receveurs hors d'atteinte, qui couvrent par accident, et non d'un rôle attribué.

**Ce que la sonde mesure** (moteur inchangé, aucun fichier de `v2engine/`) : à chaque échantillon où un joueur presse le porteur adverse dans la moitié adverse :
- nombre de coéquipiers dans l'ellipse de couverture (0, 1, 2 ou plus) ;
- rôle de chacun : **attitré** (un rôle attribué dont la cible est la couverture : `COUVERTURE`, couvreur réservé d'une sortie, compensation) ; **accidentel**, détaillé en suiveur du pressing d'équipe (receveur atteignable ou hors d'atteinte, critère « arrivée avant la passe » du `L08d`), bloc (joueur sans rôle à sa place), marquage, indiscipliné ; **personne** (ellipse vide) ;
- fréquence : part des échantillons de chaque catégorie, par situation (pressing d'équipe actif ou non, défense placée ou transition), même strates que le `L170` et le `L08d` (état identique, DEC-127) ;
- attributs lus sur ceux qui couvrent (Positioning, Anticipation, Teamwork, Work Rate, Pace, Acceleration ; moyenne et répartition contre l'ensemble des éligibles) ;
- témoin : même relevé dans la moitié défendue, où le rôle existe (référence de ce que fait un rôle attitré).

**Règle de décision (binding, DEC-108 point 3), déclarée avant la série :**
- **Rôle absent en moitié adverse, couverture accidentelle majoritaire** (part « attitré » sous 10 % des échantillons couverts en moitié adverse, suiveurs majoritaires parmi les couvreurs pendant le pressing d'équipe) : D-36 confirmée ; le lot conditionnel « couvreur du presseur » (`L173`) devient activable à `L142`.
- **Rôle existant mais mal affecté** (part « attitré » de 10 % ou plus en moitié adverse, par exemple une compensation ou un couvreur réservé qui tient déjà ce rôle), ou **bloc majoritaire** parmi les couvreurs (la perte des trois règles retirées ne viendrait pas des suiveurs dans l'ellipse : piste du replacement des suiveurs lâchés, D-35) : D-36 requalifiée à `L142` ; `L173` ne s'active pas tel quel.
- **Ambigu** (parts voisines : écart entre suiveurs et bloc sous 10 points, ou intervalles de confiance à 95 % qui se chevauchent) : la sonde est étendue (graines 100 à 199), sans conclure ; aucune décision sur D-36 avant.

Les seuils de 10 % et de 10 points sont des critères de lecture, pas des constantes du moteur ; ils sont confirmés au lancement, avant la série.

**Classification :** mesure seule (clôture allégée, aucun fichier de `v2engine/` dans le diff). **Critère d'arrêt :** mesure, pas correctif : les trois parts (attitré, accidentel détaillé, personne) chiffrées avec leur intervalle de confiance et la règle de décision appliquée ; ou retour au propriétaire si la question demande du code moteur.

**Témoins (règle 4 du `L136`) :** sans objet (moteur inchangé, aucune série avant/après).

**Blocked by :** aucun (`L171` livré). **Bloque :** porte 1 (`L142`) ; lot conditionnel `L173`.

## Lancement (19/12/2026) : définitions et critères déclarés avant la série

Estimation annoncée au lancement : 2 h (inchangée). Instrument : `.scratch/v2-realisme/mesures/l172_sonde_couvreur.py` (enveloppes de `DefensiveRoles.update` et `_counter_press`, lecture seule, aucun tirage ajouté ; neutralité vérifiée par les empreintes de match, comparées à celles du `L171`, moteur inchangé depuis `236986c`).

- **Échantillon** : une fois par seconde de jeu (premier pas de chaque seconde, comme `Collector._geometry`), juste après la mise à jour des rôles ; ballon tenu par un adversaire (passe en vol exclue, comme la métrique) ; un défenseur de champ à moins de 3 m du porteur (`PRESS_RADIUS_M`). Presseur : le plus proche (définition de `pressing_cover`). Couvreurs : les autres défenseurs de champ dans l'ellipse `in_cover_zone` (3 m derrière, 9 m devant, 4 m de demi-largeur).
- **Strates** : moitié du porteur vue de l'équipe qui défend (même condition que le rôle `COUVERTURE`, `defense.py:681`) × pressing d'équipe actif (`trigger_until` dans le futur) × situation de l'équipe qui défend.
- **Catégorie de chaque couvreur**, lue sur `assignments` du pas : **attitré** = `COUVERTURE`, `COMPENSATION`, ou couvreur réservé d'une sortie (`reserved`) ; **suiveur atteignable / hors d'atteinte** = `MARQUAGE` dont la cible est le receveur suivi (`followed`), critère du `L08d` : `time_to_reach_s(suiveur, cible, délai) <= pass_travel_s(porteur -> receveur)`, délai = reste du délai de réaction depuis la perte au contre-pressing, 0 sinon ; **marquage** = autre `MARQUAGE` (attaquant des 25 m) ; **presseur désigné** = rôle `PRESSEUR` (le presseur attitré, quand le plus proche est un autre) ; **zone de surface** ; **lecteur de passe** (`ball.readers`) ; **indiscipliné** = sans rôle, à moins de `CHASE_RADIUS_M` du ballon, pas au repos, dernier tirage d'indiscipline positif (lu sans nouveau tirage) ; **bloc** = sans rôle, autrement.
- **Parts et intervalles** : intervalle à 95 % d'un ratio regroupé par match (variance entre matchs, 100 grappes), pas binomial (les secondes d'un même match ne sont pas indépendantes).
- **Règle de décision, chiffres confirmés au lancement** (seuils de lecture, pas des constantes du moteur) :
  - « part attitré » = part des échantillons couverts en moitié adverse (toutes strates) qui ont au moins un couvreur attitré ; seuil 10 %.
  - « suiveurs » contre « bloc » = parts parmi les couvreurs (comptés un par un) en moitié adverse, pendant le pressing d'équipe ; « majoritaire » = la plus grande des deux ; ambigu si l'écart est sous 10 points ou si les intervalles à 95 % se chevauchent.
  - D-36 confirmée : part attitré < 10 % et suiveurs > bloc, non ambigu. Requalifiée : part attitré ≥ 10 %, ou bloc > suiveurs non ambigu. Ambigu : graines 100 à 199, sans conclure.
- **Témoin** : même relevé en moitié propre. **Attributs** des couvreurs (Positioning, Anticipation, Teamwork, Work Rate, Pace, Acceleration ; note effective) contre l'ensemble des éligibles (défenseurs de champ hors presseur, mêmes échantillons).

## Résultat (19/12/2026)

Rapport : `.scratch/v2-realisme/mesures/L172-rapport.md` ; série `L172-sonde-100.json` et `.log` (PC, 100 matchs, graines 0 à 99, 18 processus, 11,9 min) ; empreintes identiques au `L171`, 100 sur 100 (sonde neutre).

- Moitié adverse : couverture 39,8 % [39,3 ; 40,3] ; **part attitré 0,3 % [0,2 ; 0,3]** des échantillons couverts.
- Pendant le pressing d'équipe, moitié adverse, parmi les couvreurs : **suiveurs 61,7 % [60,9 ; 62,6]** (receveur atteignable 34,7 %, hors d'atteinte 27,0 %), presseur désigné 17,9 %, **bloc 14,4 % [13,9 ; 14,9]**, indiscipliné 5,7 % ; écart + 47,3 points, intervalles disjoints.
- Sans pressing, moitié adverse : bloc 62,1 %, presseur désigné 20,5 %, indiscipliné 17,4 %.
- Témoin, moitié propre : couverture 74,1 % ; couvreur attitré présent dans 83,4 % des échantillons couverts.
- **Verdict (règle déclarée) : D-36 confirmée ; `L173` activable à `L142`.** Hypothèse écrite confirmée en partie : couverture sans rôle et portée par les suiveurs, mais par des suiveurs plus souvent atteignables que hors d'atteinte.
- Hors règle, pour `L142` : presseur désigné dans l'ellipse (18 % des couvreurs en moitié adverse ; un autre défenseur est plus proche du porteur), à lire avec D-38 ; différences d'attributs des couvreurs non interprétables sans contrôle du poste (le couvreur attitré est choisi au temps d'arrivée, pas au Positioning ; réserve A1 de l'expert).

**Classification :** mesure seule (aucun fichier de `v2engine/`). **Critère d'arrêt :** atteint (trois parts chiffrées avec leur intervalle, règle appliquée).

## Estimation

2 h de travail effectif (sonde 50 min, en reprenant l'instrument d'ellipse du `L08d` et les strates du `L170` ; lecture et règle de décision 30 min ; rapport 20 min ; clôture allégée 20 min). Confiance : moyenne. Hypothèse : l'ellipse de couverture et le classement des suiveurs (`L08d-sonde-entree-100.log`) se reprennent sans réécriture. Machine à part : 100 matchs, graines 0 à 99, PC, 18 processus (environ 12 min ; sonde qui importe `scripts.processus` en premier).

## Comments

- 18/12/2026, Claude : créé par l'audit de la feuille de route, lot 2 (DEC-138) ; ordre : `L171` (livré) → `L172` → `L142`.
- 19/12/2026, Claude : lancé ; critères déclarés avant la série ; série jouée ; D-36 confirmée par la règle déclarée (DEC-151).
- 19/12/2026, clôture allégée : expert APPROVED_WITH_RESERVATIONS (passage 1 ; A1 RÉDACTION, lecture du Positioning sans contrôle du poste : corrigée dans le rapport et le ticket sans solliciter le propriétaire, DEC-148 ; A2 facultative, encodage du log, non appliquée car le log est un fichier revu) puis APPROVED (passage 2) ; QC VALIDÉ (mineur : « Teamwork attendu » reformulé) ; clôture VALIDÉ ; suite PC 4 523 passés, 5 ignorés (5 min 49).
