# L172: Sonde de rôle « couvreur du presseur » : qui couvre le presseur dans la moitié adverse

**Status:** à faire (18/12/2026) ; phase 1, ajouté à la fin, avant la porte 1 (`L142`) (règle 2 du `L136`) ; créé par l'audit de la feuille de route du 18/12/2026, lot 2, sur décision écrite du propriétaire du 18/12/2026 (« Crée le ticket, phase 1 (Structure d'équipe et collectif), avant L142 (porte 1), mesure seule, 2 h ») : dérogation à DEC-108 point 1 (règle 3 du `L136`), valable pour ce seul ticket (DEC-138).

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

## Estimation

2 h de travail effectif (sonde 50 min, en reprenant l'instrument d'ellipse du `L08d` et les strates du `L170` ; lecture et règle de décision 30 min ; rapport 20 min ; clôture allégée 20 min). Confiance : moyenne. Hypothèse : l'ellipse de couverture et le classement des suiveurs (`L08d-sonde-entree-100.log`) se reprennent sans réécriture. Machine à part : 100 matchs, graines 0 à 99, PC, 18 processus (environ 12 min ; sonde qui importe `scripts.processus` en premier).

## Comments

- 18/12/2026, Claude : créé par l'audit de la feuille de route, lot 2 (DEC-138) ; ordre : `L171` (livré) → `L172` → `L142`.
