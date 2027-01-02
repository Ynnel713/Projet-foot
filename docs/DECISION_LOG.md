# Registre des décisions de Simulafoot

Mémoire des décisions de conception : celles que l'agent `fred` recommande pendant les tickets, et l'index de celles déjà prises ailleurs. Créé le 12/12/2026 (chantier `.scratch/agent-fred/`, ticket `01`).

Ce registre **ne remplace pas** les sources existantes : il les référence. Une décision structurante du moteur V2 reste une D-V de `docs/TRD_V2.md` ; une décision d'architecture reste un ADR de `docs/adr/`. Hiérarchie des sources : `.claude/agents/fred.md`, section « Hiérarchie des sources ».

## Sources de décisions existantes (index)

| Source | Contenu |
|---|---|
| `docs/TRD_V2.md`, « Décisions techniques » | D-V01 à D-V14 : décisions structurantes de la V2, avec la citation du propriétaire |
| `docs/adr/` | ADR 0001 (cerveau du joueur), ADR 0002 (attributs multidimensionnels) |
| `docs/CARTE_ATTRIBUTS_V2.md` | rayon de chaque attribut ; règles R1 à R6 (anti double comptage) |
| `CLAUDE.md`, « Méthode » | diagnostic avant correctif systémique, règle d'or, contrat d'acceptation, portes, fusion selon la classification (10/12/2026) |
| `docs/agents/portes.md` | règle commune des portes, contrats, tableau des dettes acceptées |
| `docs/agents/revision-feuille-de-route.md`, section 9 | leçons des tickets retirés et des correctifs annulés |
| `.scratch/<chantier>/issues/` | décisions de ticket : `Grep` « décision du propriétaire » |

## Statuts

| Statut | Sens | Qui le pose |
|---|---|---|
| `proposée` | recommandation de Fred au niveau 3, en attente du propriétaire | session principale, à la réponse de Fred |
| `autorisée (N1)` | décision autonome de niveau 1, appliquée | session principale |
| `conditionnelle en cours` | décision de niveau 2 appliquée, critère d'arrêt pas encore lu | session principale |
| `conditionnelle tenue` | critère d'arrêt tenu **et** ticket clos expert + QC | session principale, à la clôture |
| `validée par le propriétaire` | décision du propriétaire, **avec sa citation mot pour mot et sa date** ; sans citation, ce statut est interdit | session principale, à la réponse du propriétaire |
| `à confirmer` | décision historique inscrite à l'amorçage (`agent-fred/03`) sans citation du propriétaire retrouvée dans son ticket ; à valider par le propriétaire avant d'être citée comme validée | session principale |
| `rejetée` | refusée par le propriétaire, ou critère d'arrêt échoué (avec la mesure) | session principale |
| `remplacée par DEC-NNN` | une décision plus récente la remplace ; l'ancienne entrée reste, jamais effacée | session principale |

## Règles d'écriture

- Fred **propose** l'entrée (rubrique 13 de sa réponse) ; la **session principale** l'écrit ici, à la suite, avec le prochain numéro libre. Fred n'écrit jamais dans ce fichier.
- Une recommandation n'est jamais inscrite comme décision validée. Un critère d'arrêt échoué fait passer l'entrée à `rejetée`, avec la mesure.
- Un changement de statut modifie la ligne **Statut** et ajoute une ligne à **Historique** (date, nouveau statut, cause ou citation) ; le reste de l'entrée ne change pas.
- Une décision qui en contredit une autre (entrée, D-V, ADR) le dit dans **Contexte** et, si elle est validée, l'ancienne passe à `remplacée par`.
- Court : une à trois lignes par champ ; le détail reste dans le ticket.
- Les décisions de niveau 1 et 2 d'un ticket sont aussi listées dans le fichier ticket (section « Décisions de Fred », que l'expert lit et examine comme toute décision) et au rapport de fin de ticket.

## Format d'une entrée

```
### DEC-NNN — <titre court>

- **Ticket** : `<chantier>/<id>`
- **Date** : JJ/MM/AAAA
- **Question** : <la question posée, une phrase>
- **Contexte** : <ce qui l'a fait naître ; décisions antérieures liées>
- **Décision** : <la décision retenue>
- **Justification** : <football, physique et temps, technique, système>
- **Alternatives** : <options écartées et pourquoi>
- **Risques** : <ce qui peut mal tourner>
- **Garde-fous** : <protections ; critère d'arrêt chiffré pour un niveau 2>
- **Tests** : <tests, scènes, séries associés>
- **Systèmes concernés** : <modules de `v2engine/`, métriques de porte>
- **Niveau** : <1 | 2 | 3> (Fred) ; confiance <élevée | moyenne | faible>
- **Statut** : <statut>
- **Historique** : JJ/MM/AAAA, <statut>, <cause ou citation du propriétaire>
```

## Décisions

Amorçage des décisions historiques : DEC-002 à DEC-020 (ticket `.scratch/agent-fred/issues/03-amorcage-du-registre.md`, 12/12/2026), décisions du propriétaire du 09/12 au 12/12/2026, inscrites après DEC-001 et donc hors de l'ordre des dates ; citations reprises telles qu'elles figurent dans le ticket source, coupures du ticket (« […] ») comprises. Le détail reste dans le ticket.

### DEC-001 — Distance de la loi de retour sans Teamwork

- **Ticket** : `v2-realisme/L128`
- **Date** : 12/12/2026
- **Question** : sans Teamwork, quelle grandeur existante fixe la distance d0 de la loi de retour, part = min(1, écart / d0) ?
- **Contexte** : le `L126` a confirmé un double comptage Teamwork / Work Rate sur l'allure de retour à sa place (à distance égale, Teamwork + 42 à + 363 % sous 9 m, Work Rate + 36 à + 56 %). Option 3 choisie par le propriétaire le 12/12/2026 : « GO pour L128, option 3 — mais contrat écrit avant code ». Elle modifie la loi du `L119` (validée par le propriétaire le 11/12/2026). Le `line_lag_s` (`L114`) reste inchangé.
- **Décision** : d0 = `ARRIVAL_M` (1 m, `bloc.py`) pour la garde, tenir sa place et le replacement. `return_time_s` devient (d − ARRIVAL_M) / v. L'étiquette `holds_place` reste inchangée, pour la continuité de la ligne 3b de la porte. Les sondes sont alignées sur `bloc.return_share`.
- **Justification** : les grandeurs existantes sans attribut donnent toutes environ 1 m. Le décrochage passe à la montée en vitesse (Acceleration, environ 1,2 s), plus le double filtre. Près de la place, l'allure ne dépend plus que de Work Rate. La loi n'a pas de seuil, donc pas de cycle arrêt-départ (`L98c`).
- **Alternatives** :
  - sans part, la loi d'arrivée seule : Agility règlerait l'approche (R3) ;
  - distance de freinage : Work Rate inversé près de la place, Agility lue deux fois ;
  - Positioning ou Anticipation : nouvel effet d'attribut (R1) ;
  - distance fixe de 4 à 5 m : constante produit, gardée en repli.
- **Risques** : distance et trot en hausse, estimés à + 4 à + 7 % par joueur (non mesuré), peut-être hors de la garde de ± 5 %. Allers-retours en 2 s en hausse.
- **Garde-fous** :
  - décomposition du `L126` rejouée : Teamwork dans ± 5 % dans chaque tranche, Work Rate positif, IC95 par match ;
  - porte A sans rouge contre `d35176f` ;
  - km et course intense dans ± 5 %.
  - Échec d'un garde-fou : arrêt, retour au propriétaire (distance fixe ou option 1).
- **Tests** :
  - unitaires : part indépendante de Teamwork, `return_time_s`, sens de Work Rate ;
  - scène : place qui glisse ;
  - séries : profils Teamwork et Work Rate (100 matchs chacun) ; série de porte avant/après (100 matchs).
- **Systèmes concernés** :
  - `v2engine/bloc.py`, `v2engine/defense.py` (`retreat_urgent`, par `return_time_s`) ;
  - sondes `sonde_bloc`, `sonde_figes` ;
  - porte A, lignes 2, 3a, 3b, 5, 6, 7, 8 et charge.
- **Niveau** : 2 (Fred) ; confiance moyenne (faible sur la garde de distance)
- **Statut** : validée par le propriétaire (avec réserves : dettes n° 10 et 11 de `docs/agents/portes.md`)
- **Historique** :
  - 12/12/2026, proposée au propriétaire avant application (restriction transitoire, première décision de niveau 2) ;
  - 12/12/2026, conditionnelle en cours, accord du propriétaire : « GO pour appliquer le contrat et la décision de Fred (ralentissement à 1 m) ».
  - 12/12/2026, rejetée : critère d'arrêt échoué. Le double comptage est levé (Teamwork dans ± 2 % à distance égale), mais la porte A a un rouge (3b, arrêts en possession + 9,0 %) et les km par joueur montent de + 5,8 % (IC95 + 5,0 à + 6,5 %), hors de la garde de ± 5 %. Retour au propriétaire (`L128`, Comments).
  - 12/12/2026, validée par le propriétaire, option (c) : « GO (c), avec les 5 conditions écrites dans le ticket avant commit » ; « Oui, ces 5 » ; les deux échecs deviennent les dettes n° 10 (volume, renvoyé à `L80`) et n° 11 (arrêts en possession, diagnostic `L129` avant la fusion).

### DEC-002 — Modèle physiologique de la fatigue

- **Ticket** : `v2-realisme/L109`
- **Date** : 09/12/2026
- **Question** : quel modèle de coût et de récupération pour la réserve d'énergie, avec des charges réalistes ?
- **Contexte** : prérequis B du `L08a` ; la fatigue précédente (`12e`, `12f`) ne distinguait pas assez sprint, trot et marche.
- **Décision** : coût quadratique au-dessus de 14,4 km/h, coût des accélérations, récupération seulement en marchant (sous 7,2 km/h) ; trot neutre. Constantes produit au ticket (`FAST_RUN_COST`, `ACCELERATION_COST_M`, `WALK_SPEED_MPS`).
- **Justification** : un sprint coûte bien plus qu'une course modérée ; la récupération réelle se fait à la marche.
- **Alternatives** : récupération au trot, refusée par le propriétaire.
- **Risques** : énergie finale des défenseurs et milieux au-dessus de 0,65, C1 non tenu pour les MDC et latéraux : écarts acceptés, repoussés à `L45`-`L47` et à la calibration.
- **Garde-fous** : voir ticket (sonde de 12 matchs, critères C1, T1 à T5).
- **Tests** : voir ticket.
- **Systèmes concernés** : fatigue (réserve, vitesse de pointe), charge par poste.
- **Niveau** : — (décision du propriétaire, avant Fred)
- **Statut** : validée par le propriétaire
- **Historique** :
  - 09/12/2026, validée par le propriétaire : « Je valide le modèle physiologique : coût quadratique du sprint, prise en compte des accélérations, et récupération uniquement en marchant (sous 7,2 km/h). Je refuse la récupération au trot […] Le trot doit être neutre » ;
  - 09/12/2026, écarts acceptés : « J'accepte que l'énergie finale ne soit pas à 0,60-0,65 pour tout le monde […] J'accepte aussi que le critère C1 […] ne soit pas tenu pour les milieux défensifs et les latéraux ».

### DEC-003 — Genou de la fatigue à 0,9

- **Ticket** : `v2-realisme/L109`
- **Date** : 09/12/2026
- **Question** : à quelle part de réserve vidée le joueur commence-t-il à perdre de la vitesse de pointe (`FATIGUE_KNEE`) ?
- **Contexte** : constante produit soumise après la sonde ; l'estimation hors match supposait à tort un genou à 1,0.
- **Décision** : `FATIGUE_KNEE` 0,8 → 0,9 (perte de vitesse de pointe dès 10 % de réserve vidée).
- **Justification** : à 0,9, baisse de course rapide en fin de match de − 27 à − 33 % aux attaquants (ordre de grandeur réel, Mohr 2003).
- **Alternatives** : 0,8 (− 17 à − 23 % aux attaquants) ; 1,0 (− 23 à − 35 % pour tous).
- **Risques** : C1 et T4 dépassés pour les attaquants et le MOC (réserve A1 de l'expert, reprise à la calibration).
- **Garde-fous** : voir ticket.
- **Tests** : sonde de 12 matchs, variantes du genou (`mesures/L109-sonde-*`).
- **Systèmes concernés** : fatigue (vitesse de pointe).
- **Niveau** : — (constante produit, choisie par le propriétaire)
- **Statut** : validée par le propriétaire
- **Historique** : 09/12/2026, validée par le propriétaire : « Genou 0,9 ».

### DEC-004 — Correctifs du sans-ballon : diagnostic d'abord, puis un correctif par ticket

- **Ticket** : `v2-realisme/L112` (décision citée au `L113`)
- **Date** : 10/12/2026
- **Question** : comment enchaîner les correctifs P1 à P4 issus de l'audit du déplacement sans ballon ?
- **Contexte** : réserves A1 à A3 de l'expert au `L112`, acceptées comme bloquantes.
- **Décision** : `L112` clos en diagnostic seul ; P1 bloqué jusqu'à la mesure de la cause du clignotement, l'ouverture du `L112b` et des invariants par rôle ; ensuite P1 à P4 l'un après l'autre, un correctif par ticket, mesure avant/après et effets secondaires.
- **Justification** : isoler la responsabilité de chaque correctif ; ne pas corriger sans cause mesurée.
- **Alternatives** : —
- **Risques** : —
- **Garde-fous** : « Si P1 dégrade couverture/pressing, stop et retour diagnostic. »
- **Tests** : voir `L112b` et `L113`.
- **Systèmes concernés** : marquage, pressing, couverture, replacement (P1 à P4 : `L113`, `L116`, `L117`, `L119`).
- **Niveau** : — (décision du propriétaire, avant Fred)
- **Statut** : validée par le propriétaire
- **Historique** : 10/12/2026, validée par le propriétaire : « Décision : accepte A1, A2, A3 comme réserves bloquantes. Clôture L112 en diagnostic seulement et commite la sonde L98c + rapport, sans correctif moteur. P1 est bloqué jusqu’à : (A1) mesure exacte de la cause du clignotement de marquage ; (A2) ouverture de L112b avec équipe en possession, double comptage Teamwork et trace complète ; (A3) invariants en m/s hors mouvement du ballon, par rôle. Ensuite P1→P4 séquentiels, une correction par ticket, mesure avant/après et effets secondaires (pressing, couverture, compacité, fatigue, transitions, attaquant). Si P1 dégrade couverture/pressing, stop et retour diagnostic. »

### DEC-005 — Marge du marquage limitée au glissement pendant la passe, sans 0,3 s

- **Ticket** : `v2-realisme/L113`
- **Date** : 10/12/2026
- **Question** : comment empêcher le suiveur de lâcher puis reprendre son receveur sans constante de temps ?
- **Contexte** : première version refusée par le QC (charge en hausse : + 3 à 4 % de haute intensité pour les ailiers, latéraux et MDC).
- **Décision** : variante étroite, la marge ne s'applique que pendant une passe, quand le centre du rayon de 15 m glisse ; le 0,3 s est supprimé au profit d'un temps existant ou dérivé.
- **Justification** : pas de constante sans attribut ni repère ; la marge suit la cause (le glissement pendant le vol).
- **Alternatives** : correction de première version (marge plus large), refusée.
- **Risques** : texture des seconds ballons (réserve A1 de l'expert, passage 3).
- **Garde-fous** : « Critères bloquants : charge dans le bruit et pressing/couverture intacts. Si la charge reste au-dessus, arrête et reviens au diagnostic. »
- **Tests** : 100 matchs, mêmes graines (clignotement, charge, texture, pressing, couverture, compacité, transitions, saccades).
- **Systèmes concernés** : marquage (`pass_anchor`), charge par poste.
- **Niveau** : — (décision du propriétaire, avant Fred)
- **Statut** : validée par le propriétaire
- **Historique** : 10/12/2026, validée par le propriétaire : « Décision : je refuse la correction L113 en l’état. Ne lève pas le refus QC par acceptation. Garde L113 ouvert. Implémente la variante étroite : la marge ne s’applique que lorsque le centre du rayon de 15 m glisse pendant une passe, et seulement pendant cette passe. Supprime le 0,3 s : ce n’est pas une constante acceptable ; utilise un temps déjà existant (durée de passe, latence de perception/décision) ou dérive-le, sans nouvelle constante. […] »

### DEC-006 — Teamwork : une seule lecture pour l'écart toléré, retard de ligne proportionnel

- **Ticket** : `v2-realisme/L114`
- **Date** : 10/12/2026
- **Question** : comment Teamwork règle-t-il à la fois l'écart toléré à la place et le retard à suivre la ligne ?
- **Contexte** : réserve A2 du `L112b` (double comptage de Teamwork).
- **Décision** : une seule lecture de Teamwork (l'écart toléré) ; le retard de ligne est proportionnel à cet écart, converti par le plafond existant `LINE_LAG_MAX_S` (1,5 s).
- **Justification** : un attribut, un effet (R1) ; pas de seconde constante indépendante.
- **Alternatives** : B, seuil en mètres sur la hauteur de ligne, sans temps (écartée).
- **Risques** : le retard s'annule dès la note 79 (écart minimal de 2 m) : effet assumé du modèle (A1).
- **Garde-fous** : seconde série sur les graines 100 à 199 avant la fusion.
- **Tests** : voir ticket (test de proportionnalité, bornes 2 m et 9 m).
- **Systèmes concernés** : `v2engine/bloc.py` (tolérance de Teamwork, `line_lag_s`).
- **Niveau** : — (décision du propriétaire, avant Fred)
- **Statut** : validée par le propriétaire
- **Historique** :
  - 10/12/2026, validée par le propriétaire : « Pour A2 : une seule lecture de Teamwork pour l’écart toléré ; le retard à suivre la ligne dérive de ce paramètre, pas de seconde constante indépendante. Mesure avant/après. » ; puis « A : retard proportionnel ».
  - 10/12/2026, fusion : « GO, fusionne ».

### DEC-007 — Méthode : diagnostic avant correctif systémique, portes avant la calibration

- **Ticket** : `v2-realisme/L115`
- **Date** : 10/12/2026
- **Question** : comment éviter les correctifs locaux posés sur des problèmes systémiques ?
- **Contexte** : échecs des `L108c`, `L111` et `L98c` ; audit des rustines.
- **Décision** : plan P1 à P4 révisé ; `L105` avant la porte A ; comparateur assaini avant toute porte (`L115a`, DEC-008) ; marge de 0,3 s remplacée sans nouvelle constante (`L117`, DEC-009) ; garde de non-dégradation lue en bande (± 5 %), pas en seuil dur. Règles écrites dans `CLAUDE.md`, section « Méthode ».
- **Justification** : coût brut estimé à environ 4 %, compensé par la fin des séries de confirmation dues au bruit.
- **Alternatives** : —
- **Risques** : rituel sans effet si l'outillage n'est pas livré avant la première porte (avis de l'expert).
- **Garde-fous** : portes A, B, D (`docs/agents/portes.md`).
- **Tests** : —
- **Systèmes concernés** : méthode de tous les tickets moteur V2.
- **Niveau** : — (décision du propriétaire, avant Fred)
- **Statut** : validée par le propriétaire
- **Historique** : 10/12/2026, validée par le propriétaire : « 1. L105 AVANT la Porte A. […] résous explicitement la dépendance L105 → L70 dans le plan […]. 2. GO pour le plan P1–P4 révisé et pour le diff CLAUDE.md, sous trois conditions : a) Ticket zéro AVANT clôture de L115 : assainir le comparateur […] b) […] la marge 0,3 s lue à 7 endroits […] : remplacer par le principe L113 (marge = glissement pendant le vol) ou par une valeur dérivée d'attribut. Pas de nouvelle constante. Ticket court dédié. […] c) Règle d'or étendue aux distances : […] une garde de non-dégradation se lit en bande (ex. ±5 %), pas en seuil dur. […] »

### DEC-008 — Comparateur assaini avant toute porte

- **Ticket** : `v2-realisme/L115a`
- **Date** : 10/12/2026
- **Question** : comment lire une comparaison de séries sans faux « significatifs » ?
- **Contexte** : condition (a) du GO du `L115` (DEC-007) ; environ 190 faux « significatifs » sur les séries du `L114`.
- **Décision** : comparateur avec effectif minimal de 10 matchs, contrôle des doublons, Benjamini-Hochberg à 5 % hors des critères déclarés avant la série (`--criteres`, testés seuls à 95 %).
- **Justification** : « Aucune porte n'a de sens sans comparator fiable. »
- **Alternatives** : —
- **Risques** : un vrai effet dilué dans la correction : contrôle positif sur le `L113` (hausse de charge toujours détectée).
- **Garde-fous** : critères déclarés avant la série.
- **Tests** : voir ticket (`L115a-comparateur-assaini.md`).
- **Systèmes concernés** : `scripts/bench_series.py --comparer`.
- **Niveau** : — (décision du propriétaire, avant Fred)
- **Statut** : validée par le propriétaire
- **Historique** : 10/12/2026, validée par le propriétaire : « Ticket zéro AVANT clôture de L115 : assainir le comparateur (~45 min). Aucune porte n'a de sens sans comparator fiable. Le ticket zéro passe avant la Porte A. »

### DEC-009 — Marge du titulaire : délai de réaction (Anticipation), règle B unifiée

- **Ticket** : `v2-realisme/L117`
- **Date** : 10/12/2026 (choix), 11/12/2026 (règle retenue)
- **Question** : par quoi remplacer `HOLD_MARGIN_S` et `CHASER_HOLD_MARGIN_S` (0,3 s, sept lectures) sans nouvelle constante ?
- **Contexte** : condition (b) du GO du `L115` (DEC-007).
- **Décision** : règle B, la marge est le délai de réaction du titulaire (Anticipation, 0,4 à 1,0 s), pour toutes les lectures ; plus de constante de temps.
- **Justification** : on étend un délai existant au lieu d'une marge fixe ; A (principe du `L113`) est inadapté aux porteurs longs et au seuil du central.
- **Alternatives** : A, principe du `L113` (écartée) ; variante temporelle « variante B » (charge toujours hors bande, écartée).
- **Risques** : milieux plus engagés, + 2 % de course rapide au total ; MDC et MC au bord de la bande. À relire à la porte A.
- **Garde-fous** : sonde « le titulaire garde un pressing qu'un autre ferait mieux ».
- **Tests** : diagnostic par isolement (trois variantes, 100 matchs chacune).
- **Systèmes concernés** : `v2engine/defense.py` (presseur, couverture, zone, central, compensation), `v2engine/cerveau.py` (chasseur).
- **Niveau** : — (décision du propriétaire, avant Fred)
- **Statut** : validée par le propriétaire
- **Historique** :
  - 10/12/2026, choix de la voie : « GO pour B unifié, pas A. Aligné avec l'émergence : aucune constante nouvelle, on étend un délai de réaction déjà existant (Anticipation) au lieu d'une marge fixe de 0,3 s. A est effectivement inadapté aux porteurs longs et au seuil du central. »
  - 11/12/2026, règle retenue : « GO option 1, accepte la règle B et lance la clôture ».

### DEC-010 — Pas de correctif du changement de porteur (`L118b` non créé)

- **Ticket** : `v2-realisme/L118a`
- **Date** : 11/12/2026
- **Question** : le diagnostic de l'engagement des rôles (S1) justifie-t-il un correctif `L118b` ?
- **Contexte** : découpage du 10/12/2026 : `L118b` créé seulement si le diagnostic le déclenche.
- **Décision** : `L118b` n'est pas créé ; le `L118a` clôt S1.
- **Justification** : gain plafonné d'un correctif estimé entre 13,3 et 11,9 changements par minute, conclusion « au-dessus de 12 » non établie.
- **Alternatives** : créer `L118b` avec un contrat complet.
- **Risques** : —
- **Garde-fous** : —
- **Tests** : sonde du diagnostic.
- **Systèmes concernés** : engagement des rôles défensifs.
- **Niveau** : — (décision du propriétaire, avant Fred)
- **Statut** : validée par le propriétaire
- **Historique** : 11/12/2026, validée par le propriétaire : « J'accepte A1, pas de L118b, lance la clôture ».

### DEC-011 — Retour progressif à sa place

- **Ticket** : `v2-realisme/L119`
- **Date** : 11/12/2026
- **Question** : comment un joueur revient-il à sa place sans cycle immobile, retour, immobile ?
- **Contexte** : P4 du plan du `L115` ; le point tenu du `L98` est un point fixe déguisé (DEC-007, b2).
- **Décision** : le joueur vise toujours sa place, sans bande morte ni point tenu ; allure de retour × min(1, écart / tolérance de Teamwork) ; moment de départ après un événement = délai de réaction (Anticipation), lu une fois. Aucune constante nouvelle.
- **Justification** : arrêts sans ballon en baisse (− 30 % et − 54 %), sauts de cible effondrés.
- **Alternatives** : conserver le point tenu (cycle et sauts de 1 m).
- **Risques** : coulissement non relevé (reporté au `L120`) ; Teamwork + 1,2 km entre 99 et 11 ; hausse des figés réels (DEC-012).
- **Garde-fous** : smoke test `L119b`, porte A.
- **Tests** : voir ticket.
- **Systèmes concernés** : `v2engine/bloc.py` (`replacement`, `return_share`), `v2engine/defense.py`.
- **Niveau** : — (décision du propriétaire, avant Fred)
- **Statut** : remplacée par DEC-001
- **Historique** :
  - 11/12/2026, validée par le propriétaire : « GO pour le modèle, une seule clôture » ;
  - 11/12/2026, réserves : « J'accepte les deux réserves, lance la clôture » ;
  - 12/12/2026, remplacée par DEC-001 pour la seule distance d0 de la loi : d0 = `ARRIVAL_M` au lieu de la tolérance de Teamwork (double comptage Teamwork / Work Rate, `L126`) ; le reste du modèle est inchangé.

### DEC-012 — Métrique des joueurs figés et hausse acceptée comme réserve du `L119`

- **Ticket** : `v2-realisme/L119d`
- **Date** : 11/12/2026
- **Question** : comment compter les joueurs figés, et que faire de leur hausse due au `L119` ?
- **Contexte** : smoke test `L119b` rouge (figés + 63 %) ; le `L119c` montre que 80 % des « figés » sont des démarrages normaux (artefact de définition).
- **Décision** : un joueur n'est figé que s'il reste sous 1 m/s plus de 1 s après le départ de sa place ; la hausse des figés réels (+ 75 % tous postes, DC + 41 %) est acceptée comme réserve nommée du `L119` ; base de la porte A = état après le `L119`.
- **Justification** : honnêteté de mesure, pas contournement : la correction retire les faux positifs et laisse le rouge visible.
- **Alternatives** : option C, allure minimale quand la place s'éloigne vite : refusée (constante sans attribut, retouche avant la porte A).
- **Risques** : central qui traîne à l'écran quand le bloc glisse.
- **Garde-fous** : dégradation visible à la porte A (couverture, placement des DC) → diagnostic ciblé de la loi, pas de rustine.
- **Tests** : sonde du bloc, 100 matchs (`L119d-bloc-100.json`).
- **Systèmes concernés** : `scripts/sonde_bloc.py` ; porte A, ligne des figés.
- **Niveau** : — (décision du propriétaire, avant Fred)
- **Statut** : validée par le propriétaire
- **Historique** : 11/12/2026, validée par le propriétaire : « GO pour la métrique (1) et GO pour l'option B (2), avec quatre conditions » ; réserve nommée : « + 78 % de figés réels sur DC, causés par la loi proportionnelle L119, acceptés comme prix des gains validés ».

### DEC-013 — Recadrage du `L105` : pas de nouveau mécanisme de bascule

- **Ticket** : `v2-realisme/L105`
- **Date** : 11/12/2026
- **Question** : faut-il un signal commun de bascule à la perte du ballon ?
- **Contexte** : le ticket supposait qu'il n'existait pas ; le code et la mesure montrent qu'il existe déjà (situation de l'équipe, délai de réaction selon Anticipation).
- **Décision** : le `L105` devient correction de la décision d'urgence (A1 du `L119`) et de la mesure de la bascule ; aucun nouveau mécanisme. Les cinq écarts significatifs du `L105` sont une réserve de la porte A, lus un par un, pas « dans le bruit ».
- **Justification** : prémisse fausse ; la dispersion vient de joueurs qui ne doivent pas revenir (marquage, pressing, couverture) et du demi-tour.
- **Alternatives** : bascule homogène (prémisse fausse).
- **Risques** : gardien + 9 % de face-à-face, le plus suspect.
- **Garde-fous** : cinq écarts rejoués sur les graines 100 à 199 à la porte A (`L121`) ; si confirmé, diagnostic ciblé, pas de rustine.
- **Tests** : test de scène du `L105` ; limite du départ arrêté (`L127`).
- **Systèmes concernés** : `v2engine/defense.py` (`retreat_urgent`) ; porte A.
- **Niveau** : — (décision du propriétaire, avant Fred)
- **Statut** : validée par le propriétaire
- **Historique** :
  - 11/12/2026, contrat : « GO sur le contrat, mais avec un constat honnête à acter » ;
  - 11/12/2026, réserves : « J'accepte A1 et A2, avec trois précisions à écrire dans le ticket. » ; A1 « accepté comme réserve porte A, pas comme « dans le bruit » » ; « Gardien +9 % face-à-face : c'est le plus suspect — un changement de décision de repli ne devrait pas toucher le gardien. À traiter en priorité à la porte A, et si confirmé → diagnostic ciblé, pas patch. »

### DEC-014 — Hauteur de ligne continue : correctif retiré, sujet renvoyé à la porte A

- **Ticket** : `v2-realisme/L120`
- **Date** : 11/12/2026
- **Question** : clore le `L120` avec la v1 (lecture continue) ou la v2 (lecture au départ du ballon) ?
- **Contexte** : modèle validé : pression lue sur le receveur, une fois au départ du ballon (« GO pour le modèle receveur et ces critères »).
- **Décision** : ni v1 ni v2 ; `L120` clos sans correction (sonde et diagnostic), correctif retiré de `v2engine/bloc.py`.
- **Justification** : la v1 s'écarte du modèle validé et échoue sur deux critères ; la v2 manque le critère principal (− 16 % au lieu de − 30 % de sauts francs) et fait monter occasions et face-à-face.
- **Alternatives** : acter les échecs comme réserves, refusé.
- **Risques** : sauts de ligne restent une dette connue (porte A, non-régression).
- **Garde-fous** : —
- **Tests** : voir ticket.
- **Systèmes concernés** : `v2engine/bloc.py` (hauteur de ligne).
- **Niveau** : — (décision du propriétaire, avant Fred)
- **Statut** : validée par le propriétaire
- **Historique** : 11/12/2026, validée par le propriétaire : « NO GO pour clôturer avec la v1. Ce n'est pas une réserve, c'est un écart au modèle validé (lecture continue au lieu d'une lecture au départ) et elle échoue sur deux critères (retournements +4 %, compacité +0,10 m significatif). On ne les acte pas comme réserves. La v2 respecte le modèle mais manque le critère principal (−16 % au lieu de −30 %) et fait monter les occasions (+6,5 %) et les face-à-face (+7,7 %). Inacceptable. » ; puis « GO pour l'option 2 (L120 clos sans correction, sonde + diagnostic). »

### DEC-015 — Contrat de la porte A : deux corrections bloquantes

- **Ticket** : `v2-realisme/L121a`
- **Date** : 11/12/2026
- **Question** : contre quelle base lire la charge des MDC et MC, et comment lire les buts sur second ballon ?
- **Contexte** : contrat de la porte A, validé après deux corrections du propriétaire ; découpage du `L121` accepté (« Découpage L121a / L121b : accepté »).
- **Décision** : charge MDC et MC lue contre la base d'après le `L117` (`L117-apres-100.json`) ; buts sur second ballon en seuil absolu (hausse d'au moins 0,05 par match et significative après Holm).
- **Justification** : la hausse des milieux est déjà acceptée au `L117` (DEC-009) ; une bande de 5 % sur 0,13 but par match ferait 0,0065, trop fin.
- **Alternatives** : —
- **Risques** : —
- **Garde-fous** : —
- **Tests** : `tests/test_porte.py` (bande et seuil absolu).
- **Systèmes concernés** : `docs/agents/portes.md`, `scripts/porte.py`.
- **Niveau** : — (décision du propriétaire, avant Fred)
- **Statut** : validée par le propriétaire
- **Historique** :
  - 12/12/2026, à confirmer : le ticket décrit les deux corrections sans les mots du propriétaire ; seul le découpage est cité ;
  - 12/12/2026, validée par le propriétaire, à la clôture du chantier `agent-fred` : « Je confirme DEC-015 ».

### DEC-016 — Porte A verte, tickets des défauts restants avant la fusion

- **Ticket** : `v2-realisme/L121b`
- **Date** : 12/12/2026
- **Question** : le thème A peut-il fusionner dans `main`, et que faire des défauts restants ?
- **Contexte** : porte A jouée (100 matchs, graines 0 à 99, PC).
- **Décision** : porte A verte, thème A fusionné ; avant la fusion, tickets `L125` (coulissement), `L126` (Teamwork contre Work Rate) et `L127` (départ arrêté) créés ; tableau des dettes dans `docs/agents/portes.md` ; charge des DC acceptée comme dette n° 5.
- **Justification** : un défaut connu a un ticket et une ligne au tableau des dettes (règle 6).
- **Alternatives** : regrouper les lignes 4 et 5, refusé (« deux postes, deux causes »).
- **Risques** : dettes ouvertes à relire aux portes suivantes.
- **Garde-fous** : tableau des dettes.
- **Tests** : porte A (`scripts/porte.py`).
- **Systèmes concernés** : thème A (bloc, replacement, défense).
- **Niveau** : — (décision du propriétaire, avant Fred)
- **Statut** : validée par le propriétaire
- **Historique** : 12/12/2026, validée par le propriétaire : « porte A verte, L121b validé, thème A prêt à fusionner dans main. Avant fusion, créer les tickets des défauts restants et les inscrire au tableau de bord permanent (règle 6). » ; « Je te confirme de créer les tickets L125, L126, L127 avant fusion, puis fusionner le thème A. Pas l'inverse. »

### DEC-017 — Réserve A3 du `L128` reformulée, outillage de la ligne 4 à part

- **Ticket** : `v2-realisme/L129`
- **Date** : 12/12/2026
- **Question** : que faire de la réserve A3 du `L128` (ligne 4 de la porte lue sur l'étiquette « tenir sa place ») et de son outillage ?
- **Contexte** : rouge de la ligne 3b au `L128` (dette n° 11) ; délégation étendue au `L128` sans accord (retour à la soumission une par une).
- **Décision** : A3 reformulée (dette n° 12 de `docs/agents/portes.md`) ; outillage de la ligne 4 dans un ticket séparé (`L130`) ; `L129` en mesure seule ; règle de délégation inscrite dans `CLAUDE.md`.
- **Justification** : un ticket, un objet ; ne pas mêler mesure et outillage.
- **Alternatives** : A3 telle que formulée, refusée.
- **Risques** : —
- **Garde-fous** : —
- **Tests** : trois mesures du `L129` (distance, durée, enchaînements).
- **Systèmes concernés** : porte A, lignes 3b et 4 ; `CLAUDE.md` (délégations).
- **Niveau** : — (décision du propriétaire)
- **Statut** : validée par le propriétaire
- **Historique** : 12/12/2026, validée par le propriétaire : « NO GO sur A3 telle qu'elle est formulée — mais elle ne disparaît pas, elle est reformulée » ; « Décision outillage ligne 4 : ticket séparé, pas dans L129 » ; « GO pour L129 avec les 3 mesures annoncées (distance <1 m vs au-delà, durée, enchaînements), estimation 1 h 50 + 30 min, mesure seule, pas de code moteur ».

### DEC-018 — Arrêts en possession : viser la vitesse de glissement de la place, mesurée d'abord

- **Ticket** : `v2-realisme/L131` (option issue du `L129`)
- **Date** : 12/12/2026
- **Question** : comment supprimer les vrais arrêts près de la place en possession (dette n° 11) ?
- **Contexte** : le `L129` montre de vrais arrêts près de la place, pas un artefact d'étiquette ; garde de l'expert : la place saute à chaque passe.
- **Décision** : option (a), viser la vitesse de glissement de la place, comme pour le marquage et la couverture ; avant le code, mesurer la glissade de la place et contrôler à l'écran les à-coups.
- **Justification** : même principe que le marquage et la couverture (DEC-005).
- **Alternatives** : (b), dette bornée, acceptable seulement si les à-coups ne se voient pas.
- **Risques** : à-coups de direction si la vitesse brute de la place est visée (sauts de plusieurs mètres, demi-tours).
- **Garde-fous** : contrôle visuel ; seuils des demi-tours figés au `L132a` (DEC-019).
- **Tests** : relevé de 10 matchs (`L131`), contrôle visuel du match 0.
- **Systèmes concernés** : `v2engine/bloc.py` (place en possession) ; porte A, ligne 3b.
- **Niveau** : — (décision du propriétaire)
- **Statut** : validée par le propriétaire
- **Historique** :
  - 12/12/2026, validée par le propriétaire : « a) est la bonne direction : viser la vitesse de glissement de la place, comme le moteur le fait déjà pour le marquage et la couverture » ; « Mais la garde de l'expert est réelle et doit passer avant le code : la place saute à chaque passe » ; « 2. Contrôle visuel sur un milieu en possession installée : les à-coups se voient-ils ? Si oui → (a) prioritaire. Si non → (b) redevient acceptable comme dette bornée. »
  - 12/12/2026, à-coups visibles au contrôle visuel (`L131`) : (a) prioritaire, selon la règle du propriétaire.

### DEC-019 — Étape 0 du `L132` : rattacher les sauts de place, sans code ni lissage

- **Ticket** : `v2-realisme/L132a`
- **Date** : 12/12/2026
- **Question** : avant de viser la glissade de la place, d'où viennent ses sauts et quelle référence de demi-tours fixer ?
- **Contexte** : contrat du `L132` (option (a), DEC-018), non validé ; place qui saute à chaque passe (`L131`).
- **Décision** : étape 0 seule, aucun code moteur, aucun lissage ; chaque saut de place rattaché à un terme de `Bloc.reference` ; référence des demi-tours sur 100 matchs (graines 0 à 99) ; métriques et seuils commités avant tout code. Résultat : 72 % des sauts viennent du placement de construction ; demi-tours 4,84 par minute.
- **Justification** : savoir si le saut est un défaut ou une variation légitime avant de choisir un lissage.
- **Alternatives** : lisser la vitesse visée dès le `L132`, sans mesure.
- **Risques** : la référence ne vaut que pour le moteur du `L128` (réserve A1).
- **Garde-fous** : si la construction est corrigée avant (a), série « avant » rejouée et seuils refigés selon la même règle (− 10 % pour l'effet, + 5 % pour la garde).
- **Tests** : sondes du `L129`, 100 matchs.
- **Systèmes concernés** : `Bloc.reference` (ligne perçue, placement de construction, largeur tenue, situation perçue).
- **Niveau** : — (décision du propriétaire)
- **Statut** : validée par le propriétaire
- **Historique** : 12/12/2026, validée par le propriétaire : « Exécute uniquement l'étape 0 du L132 : aucun code moteur, aucun lissage. Rattache chaque saut de place en possession à un terme de Bloc.reference (ligne perçue, placement de construction, largeur tenue, situation perçue). Livre : terme → saut observé → défaut ou variation légitime. Mesure la baseline demi-tours joueur sur 100 matchs graines 0–99, mêmes graines que la série avant. Commit métriques et seuil avant tout code. STOP ensuite. » ; réserve : « J'accepte A1 ».

### DEC-020 — Fred : trois premières décisions de niveau 2 soumises avant application

- **Ticket** : `agent-fred/02`
- **Date** : 12/12/2026
- **Question** : Fred peut-il appliquer seul ses décisions de niveau 2 dès son entrée en service ?
- **Contexte** : évaluation à l'aveugle (12 cas, 9 concordants) sans aucun cas de niveau 2 ; réserve A2 de l'expert.
- **Décision** : les trois premières décisions de niveau 2 de Fred sont soumises au propriétaire avant application, puis la restriction est réévaluée. Écrit dans `CLAUDE.md`.
- **Justification** : le niveau 2 n'a pas été éprouvé à l'évaluation.
- **Alternatives** : niveau 2 autonome dès l'entrée en service.
- **Risques** : tendance de Fred à réfuter un double comptage par la lettre de R1 (vigilance W4, non résolue).
- **Garde-fous** : décisions de Fred listées au ticket et au rapport de fin de ticket ; l'expert les examine.
- **Tests** : évaluation `.scratch/agent-fred/evaluation/rapport.md`.
- **Systèmes concernés** : `.claude/agents/fred.md`, `CLAUDE.md`, ce registre.
- **Niveau** : — (décision du propriétaire)
- **Statut** : validée par le propriétaire
- **Historique** :
  - 12/12/2026, validée par le propriétaire : « les trois premières décisions de niveau 2 doivent m'être soumises avant application » ;
  - 12/12/2026, première décision soumise : DEC-001 (`L128`) ; restent deux.
  - 12/12/2026, clôture du chantier `agent-fred`, choix du propriétaire : « Clore, essai continu ». La restriction reste en vigueur (`CLAUDE.md`) ; le compte des décisions de niveau 2 soumises se tient ici (1 sur 3) ; la réévaluation se fait dans le ticket qui produit la troisième.
  - 12/12/2026, deuxième décision soumise : DEC-023 (`L133`) ; reste une.
  - 12/12/2026, troisième décision soumise : DEC-026 (`L132`), acceptée (« Accepter (Recommandé) ») ; la réévaluation de la restriction se fait dans le `L132`, à sa clôture.
  - 13/12/2026, réévaluation au `L132` : DEC-026 a échoué à son critère ; restriction maintenue, choix du propriétaire : « Maintenir (Recommandé) » ; réévaluation après trois nouvelles décisions de niveau 2 soumises (compte : 0 sur 3).
  - 15/12/2026, `L151` : la proposition de niveau 2 de Fred, en trois volets, a d'abord été soumise en une seule question (« Valider (Recommandé) ») ; écart de forme relevé par le propriétaire (chaque décision de niveau 2 se soumet séparément), régularisé sur sa réponse du 15/12/2026 (« Oui, trace les trois et poursuis le L151 ») : trois décisions tracées séparément, DEC-048, DEC-049 et DEC-050 ; compte : **3 sur 3** ; réévaluation de la restriction due dans le `L151` (question au propriétaire au rapport de fin de ticket).
  - 15/12/2026, réévaluation à la fin du `L151` (DEC-048, DEC-049, DEC-050, validées ; justes sur le fond, mais les remarques du propriétaire ont ajouté le critère de la course au ballon lâché) : restriction maintenue, choix du propriétaire : « Oui, garde la soumission préalable pour 3 décisions » ; réévaluation après trois nouvelles décisions de niveau 2 soumises (compte : 0 sur 3).
  - 17/12/2026, `L96` : première décision de niveau 2 soumise depuis le 15/12/2026 : DEC-071, validée (« Oui, comme Fred (Recommandé) ») ; compte : 1 sur 3.
  - 19/12/2026, `L173` : DEC-156 soumise avant application, validée (« Valider (Recommandé) ») ; compte depuis le 15/12/2026 : 2 sur 3 (DEC-071, DEC-156).
  - 21/12/2026, `L164b` : DEC-210 soumise avant application, validée (« Les deux, comme Fred ») ; compte depuis le 15/12/2026 : 3 sur 3 (DEC-071, DEC-156, DEC-210) ; réévaluation de la restriction à la clôture du `L164b`, une fois le critère d'arrêt de DEC-210 lu.
  - 21/12/2026, réévaluation à la clôture du `L164b` (DEC-071, DEC-156, DEC-210 validées telles que Fred les proposait ; critère d'arrêt de DEC-210 : C1 et C2 tenus, gardes et batterie en échec, traité par DEC-211, niveau 3, propriétaire) : **restriction levée**, choix du propriétaire : « Lever la restriction ». Les décisions de niveau 2 de Fred s'appliquent désormais avec leur critère d'arrêt, arrêt et retour au propriétaire s'il échoue (`CLAUDE.md`, règle générale des niveaux) ; plus de soumission préalable.

### DEC-021 — Durée de bascule du placement de construction (C1)

- **Ticket** : `v2-realisme/L133`
- **Date** : 12/12/2026
- **Question** : en combien de secondes la part du placement de construction appliquée à la place d'une équipe passe-t-elle de 0 à 1, ou de 1 à 0 ?
- **Contexte** : `L132a` : 72 % des sauts de place en possession viennent de l'application en tout ou rien du placement de construction (ticket 25b). Contrat du `L133` validé le 12/12/2026, constante soumise à part.
- **Décision** : C1 = 3 s, même vitesse pour la part et pour l'écartement, sans attribut (forme collective).
- **Justification** : 11,7 m (latéral, style médian) / 4,0 m/s (plafond de l'allure de possession, `_HOLD_INTENSITY`, `defense.py:166`) = 2,9 s ; borne basse du critère de saut (1 m en 0,1 s) : 1,75 s au style maximal (17,5 m).
- **Alternatives** : 2 s (place plus rapide qu'un trot, sauts résiduels pour les styles marqués) ; 4 s (forme de relance rarement complète, traîne après le départ du ballon ; repli si la porte rejette 3 s).
- **Risques** : ligne 3b (une place plus lente favorise les arrivées, donc les arrêts) ; bande des indicateurs de relance (ouverture retardée) ; demi-tours de la place sur les clignotements courts.
- **Garde-fous** : critères d'arrêt de la section 7 du contrat du `L133`.
- **Tests** : continuité de la place à la bascule ; clignotement de 0,5 s ; écartement qui glisse ; sonde du `L132a`, porte A, `bench_series` (100 matchs).
- **Systèmes concernés** : `v2engine/bloc.py` (`_update_build_up`, `reference`) ; porte A ; indicateurs de relance.
- **Niveau** : 3 (Fred) ; confiance moyenne
- **Statut** : validée par le propriétaire
- **Historique** :
  - 12/12/2026, proposée par Fred (constante produit) ;
  - 12/12/2026, validée par le propriétaire : « 3 s (Recommandé) ».

### DEC-022 — Côté de l'écart de construction lu sur la place de départ

- **Ticket** : `v2-realisme/L133`
- **Date** : 12/12/2026
- **Question** : comment supprimer les sauts du seuil de l'axe (`_ON_AXIS_M`) du placement de construction ?
- **Contexte** : 4 % des sauts (`L132a`), 81 % ballon en vol ; le côté de l'écart est lu sur la place du moment, qui suit le ballon (`bloc.py:506`, `BLOCK_SHIFT` 0,3 en largeur). Le contrat prévoyait une rampe sur 1 m. Modifie la section 2.2 du contrat du `L133`.
- **Décision** : côté de l'écart lu sur la place de départ (`home_target`), comme `_role_place` (`bloc.py:448-449`) ; seuil de 1 m conservé sur cette grandeur fixe ; pas de nouvelle constante.
- **Justification** : à la relance, un joueur s'écarte de son côté, quel que soit le côté du ballon. La rampe laisse le changement de côté et des sauts de 2 à 4 m (la place y bouge jusqu'à 13 fois plus vite que la place du moment) ; C1 n'agit pas ballon en vol.
- **Alternatives** : rampe sur 1 m (insuffisante) ; statu quo (environ 55 sauts par match, au-delà du critère de 50) ; rampe plus large (nouvelle constante, changement de côté non supprimé).
- **Risques** : quelques centraux s'écartent autrement quand le bloc a glissé (changement de comportement, plus réaliste, rapporté dans la série).
- **Garde-fous** : 0 changement de côté d'écartement par joueur et par match ; critères de la section 7 du contrat.
- **Tests** : central gauche dont la place du moment passe à droite : écart toujours à gauche ; joueur parti sur l'axe : aucun écart ; place continue quand le ballon traverse l'axe en vol.
- **Systèmes concernés** : `v2engine/bloc.py` (`_build_up_place`).
- **Niveau** : 3 (Fred) ; confiance élevée sur l'insuffisance de la rampe, moyenne sur l'absence d'effet de bord
- **Statut** : validée par le propriétaire
- **Historique** :
  - 12/12/2026, proposée par Fred ;
  - 12/12/2026, validée par le propriétaire : « C : côté de départ (Recommandé) ».

### DEC-023 — Vitesse de l'écartement effectif du placement de construction

- **Ticket** : `v2-realisme/L133`
- **Date** : 12/12/2026
- **Question** : à quelle vitesse l'écartement effectif de la construction glisse-t-il vers celui de la phase quand le pressing change ?
- **Contexte** : DEC-021, « même vitesse pour la part et pour l'écartement » ; la première version du code faisait glisser l'écartement sur sa plage entière en 3 s (0,5/3 par seconde), deux fois moins vite que la part.
- **Décision** : 1/3 par seconde en valeur brute, comme la part : la place bouge au plus de `wide`/3 m/s, que le changement vienne de la part ou de l'écartement ; pas de nouvelle constante.
- **Justification** : la part et l'écartement multiplient le même écart vers la touche ; le fondement de C1 est une vitesse de déplacement (11,7 m / 3 s).
- **Alternatives** : plage entière en 3 s (seconde vitesse, non choisie).
- **Risques** : ouverture plus rapide sous pressing changeant (bande des indicateurs de relance).
- **Garde-fous** : critères d'arrêt de la section 7 du contrat du `L133` ; clignotement de 0,5 s ≤ 17 % du décalage.
- **Tests** : écartement de 1 à 0,75 en 0,75 s puis à 0,5 en 1,5 s ; deux mises à jour au même instant n'avancent rien.
- **Systèmes concernés** : `v2engine/bloc.py` (`Bloc._ramp_build_up`).
- **Niveau** : 2 (Fred) ; confiance moyenne
- **Statut** : conditionnelle tenue
- **Historique** :
  - 12/12/2026, proposée par Fred, soumise au propriétaire avant application (restriction transitoire, deuxième décision de niveau 2) ;
  - 12/12/2026, conditionnelle en cours, accord du propriétaire : « Même vitesse (Recommandé) ».
  - 12/12/2026, conditionnelle tenue : aucun critère d'arrêt de la section 7 du `L133` déclenché (100 matchs, PC : porte A 25 vertes, 0 alerte ; 29 critères déclarés du banc sans écart significatif) ; ouverture des latéraux inchangée en moyenne (largeur avec ballon + 0,007 m).

### DEC-024 — Sonde de l'étape 0 corrigée pour le placement de construction progressif

- **Ticket** : `v2-realisme/L133`
- **Date** : 12/12/2026
- **Question** : comment mesurer honnêtement les sauts dus à la construction quand `reference` lit `build_up_share` et `build_up_spread` au lieu de `build_up` ?
- **Contexte** : la sonde `L132-etape0.py` ne remettait que `build_up` à sa valeur du pas précédent : part « construction » nulle par construction de la sonde (premier relevé « après » : 0).
- **Décision** : copie corrigée `mesures/L133-etape0.py` (l'originale reste celle du `L132a`) : les trois états copiés et rétablis ensemble, état absent sauté (ancien moteur) ; seuil de l'axe pour « phase ou part » ; critère principal inchangé ; lectures (a) (sauts qui disparaissent sans le changement de construction) et (b) (somme des parts) déclarées avant le relevé.
- **Justification** : mesurer ce que le moteur lit.
- **Alternatives** : redéfinir le critère par la lecture (a) (rejetée : changement de contrat après résultat) ; rejouer d'office la série « avant » (rejetée : égalité vérifiée).
- **Risques** : construction encore responsable de sauts sous un autre terme (lecture (a)).
- **Garde-fous** : lecture (a) au-dessus de 50 par match alors que le critère tient : question au propriétaire (posée, DEC-025).
- **Tests** : ancien moteur (`ca119f0`), graines 0 et 1, PC : mêmes empreintes, mêmes 1 371 et 1 638 sauts, même attribution que le relevé du `L132a`.
- **Systèmes concernés** : `.scratch/v2-realisme/mesures/L133-etape0.py` (aucun code moteur).
- **Niveau** : 1 (Fred) ; confiance élevée
- **Statut** : autorisée (N1)
- **Historique** :
  - 12/12/2026, proposée par Fred, appliquée ; correction de la session principale sur l'avis : le facteur de style va jusqu'à 1,5 (`bloc.py:430-439`), pas 1.

### DEC-025 — Lecture du résultat du `L133` : lecture (a), règle de la ligne perçue, demi-tours

- **Ticket** : `v2-realisme/L133`
- **Date** : 12/12/2026
- **Question** : accepter le résultat avec la lecture (a) à 56,7 sauts par match (limite déclarée 50), la hausse de la ligne perçue couverte à 142 % (règle déclarée ± 5 %) et des demi-tours de sa place à − 5,4 % au lieu de − 10 % ?
- **Contexte** : critère principal tenu (0,92 saut de construction par match, avant 997) ; sauts 0,87 par minute de rôle (cible 0,95) ; porte A verte ; banc sans écart significatif. Lecture (a) dominée par la ligne perçue (5 566 sur 5 667), pas médian 1,07 m.
- **Décision** : accepter tel quel, C1 = 3 s gardé ; la lecture (a) est la glissade choisie (environ 0,4 m par pas) qui fait franchir 1 m à des pas de ligne perçue proches du seuil ; règle des ± 5 % remplacée par la comparaison des sauts de ligne perçue purs (part de la ligne seule de 1 m ou plus) : 20 468 → 19 203 (− 6 %), hausse expliquée par les sauts mixtes ; demi-tours : effet partiel, objectif reporté à l'option (a) du `L132`.
- **Justification** : la cause des sauts restants est la ligne perçue, cible de l'option (a) ; C1 = 4 s ne corrigerait qu'une partie et retarderait la sortie de la construction.
- **Alternatives** : C1 = 4 s (rejetée) ; arrêt du ticket (rejeté : aucun critère d'arrêt déclenché).
- **Risques** : règle corrigée après le résultat (acceptée par le propriétaire).
- **Garde-fous** : relire la lecture (a) dans la série « après » de l'option (a) du `L132` : si elle reste au-dessus de 50 alors que les sauts de ligne perçue baissent, C1 revient au propriétaire.
- **Tests** : aucun nouveau.
- **Systèmes concernés** : `v2engine/bloc.py` (placement de construction).
- **Niveau** : 3 (Fred) ; confiance moyenne
- **Statut** : validée par le propriétaire
- **Historique** :
  - 12/12/2026, proposée par Fred ; règle des ± 5 % reconnue mal posée par Fred (erreur de son avis de niveau 1) ; compte des sauts purs avant fait par la session principale ;
  - 12/12/2026, validée par le propriétaire : « Accepter, garder 3 s (Recommandé) » ; « Accepter la correction (Recommandé) » ; « Accepter, reporter à (a) (Recommandé) ».

### DEC-026 — Vitesse de la place dans les rôles de retour : estimation et combinaison avec la loi du dernier mètre

- **Ticket** : `v2-realisme/L132`
- **Date** : 12/12/2026
- **Question** : comment estimer la vitesse de la place et la combiner avec `return_share` sans buff ni constante ?
- **Contexte** : arrêts sur une place qui glisse (`L129`, `L131`) ; demi-tours reportés à l'option (a) (DEC-025).
- **Décision** : différence finie par joueur sur la cible visée (après le recadrage 10m3), remise à zéro si le pas n'est pas consécutif ou si la clé (rôle, avec ou sans ballon, place ou ligne de passe) change ; vitesse nulle sur la ligne de passe (04b) ; `guard_place` différente de la base inchangé ; part de vitesse = min(allure, allure × `return_share` + |v_place| / vitesse atteignable) ; pas de lissage ; C1 du `L132` demandé seulement si un critère du contrat échoue et que la majorité de l'excès de demi-tours suit un saut de place de 1 m ou plus.
- **Justification** : exacte sur la composée des termes ; loi du `L128` lue dans le repère de la place ; structure de `follow_intensity` ; Work Rate dans son rayon ; l'inertie (Acceleration, Agility) filtre les pics.
- **Alternatives** : dérivée analytique (fragile) ; `max` (retard permanent) ; vitesse visée seule (sans effet sous 1 m) ; lissage d'emblée (constante sans repère).
- **Risques** : hausse du volume de course ; pics de vitesse après les sauts de ligne perçue ; arrêts restants sur la ligne de passe.
- **Garde-fous** : section 7 du contrat, seuils refigés (règle A1) ; garde de volume ± 5 % ; profils Work Rate 99 contre 11 ; lecture (a) de DEC-025.
- **Tests** : unitaires (suivi à vitesse constante, remises à zéro, ligne de passe, plafond, profils) ; déterminisme sur le PC ; série 100 matchs PC ; porte A.
- **Systèmes concernés** : `v2engine/bloc.py`, `v2engine/cerveau.py` (trois sites).
- **Niveau** : 2 (Fred) ; confiance moyenne
- **Statut** : validée par le propriétaire ; échouée à son critère, code annulé (13/12/2026, DEC-028)
- **Historique** :
  - 12/12/2026, proposée par Fred ; soumise avant application (restriction transitoire, DEC-020 : troisième sur trois) ;
  - 12/12/2026, validée par le propriétaire : « Accepter (Recommandé) » ;
  - 13/12/2026, critère d'arrêt de la section 7 franchi (3b 5,51 → 6,02 et 5,54 → 6,03 sur les graines 100 à 199, garde 5,79) ; code annulé (DEC-028). Erreur reconnue par Fred : l'inertie borne l'amplitude, elle ne supprime pas les passages par zéro.

### DEC-027 — Zone morte d'arrivée sur une cible mobile

- **Ticket** : `v2-realisme/L132`
- **Date** : 12/12/2026
- **Question** : à moins de `ARRIVAL_DEADZONE_M` (0,1 m) d'une cible mobile, le joueur doit-il viser sa vitesse au lieu de zéro ?
- **Contexte** : `movement.step` vise une vitesse nulle dans la zone morte même avec `target_velocity` ; code commun au presseur, au marquage, à la couverture, au soutien et aux rôles de retour.
- **Décision** : option A, viser `target_velocity` (plafonnée comme hors de la zone) pour tous les appelants.
- **Justification** : « arrivé » sur une cible mobile signifie « à sa vitesse » ; sinon micro-boucle d'arrêt et de départ à 0,1 m.
- **Alternatives** : B, ne rien changer (arrêts résiduels) ; C, exception pour les trois rôles (rustine).
- **Risques** : changement léger des rôles de contact.
- **Garde-fous** : porte A, lignes 1 à 15, sans alerte ; arrêts à moins de 1 m de la cible pour presseur, marquage et couverture dans la bande de 5 %.
- **Tests** : test unitaire « arrivé sur une cible mobile » ; série commune à celle du `L132`.
- **Systèmes concernés** : `v2engine/movement.py`.
- **Niveau** : 3 (Fred) ; confiance moyenne
- **Statut** : validée par le propriétaire
- **Historique** :
  - 12/12/2026, proposée par Fred ;
  - 12/12/2026, validée par le propriétaire : « A : suivre la cible (Recommandé) » ;
  - 13/12/2026, code retiré du `L132` avec l'option (a) ; repris dans le ticket séparé `L134` (DEC-028), où la baisse des arrêts des rôles de contact devient l'effet attendu.

### DEC-028 — Suite du `L132` après le franchissement du critère d'arrêt de l'option (a)

- **Ticket** : `v2-realisme/L132`
- **Date** : 13/12/2026
- **Question** : après le franchissement confirmé du critère d'arrêt (3b 6,02 et 6,03 pour une garde à 5,79), que faire de l'option (a), de la zone morte (DEC-027) et de la cause ?
- **Contexte** : le joueur colle à sa place (18 % → 26 % du temps à moins de 0,5 m) et reprend ses arrêts : départs à moins de 0,5 m 98 → 741 par match, arrêts de moins de 0,5 s 618 → 825, cycles courts 363 → 488 ; la place change de sens environ 12 fois par minute (`L131`) ; rôles de contact − 19 à − 29 % d'arrêts près de la cible (garde de ± 5 % hors de sa bande).
- **Décision** : (1) retrait de (a), code annulé, sans C1 ni seconde version ; (2) zone morte dans un ticket séparé (`L134`), classé systémique, la baisse des arrêts des rôles de contact y devenant l'effet attendu, déclaré avant la série ; (3) diagnostic sans code moteur des changements de sens et des arrêts de la place (`L135`), reporté ; (4) restriction du niveau 2 de Fred maintenue.
- **Justification** : une vitesse suivie exactement passe par zéro à chaque changement de sens de la référence ; le retard de la loi du dernier mètre filtrait ces allers-retours ; DEC-027 seule est neutre sur la 3b par construction (vitesse visée nulle sans (a)).
- **Alternatives** : C1 ou un seuil de suivi (seconde version, rustine) ; mesurer les demi-tours d'abord (sans effet sur la décision) ; garder la zone morte dans le `L132` (effet confondu).
- **Risques** : diagnostic qui conclut à un glissement légitime, donc à un correctif dans la loi de suivi ; zone morte qui change les duels et les fautes.
- **Garde-fous** : métriques du diagnostic figées avant la série ; zone morte mesurée seule (porte A lignes 1 à 15, volume ± 5 %, duels, tacles et fautes), alerte rejouée sur les graines 100 à 199.
- **Tests** : suite complète après l'annulation.
- **Systèmes concernés** : `v2engine/bloc.py`, `v2engine/cerveau.py` (annulation), `v2engine/movement.py` (ticket `L134`).
- **Niveau** : 3 (Fred) ; confiance moyenne
- **Statut** : validée par le propriétaire
- **Historique** :
  - 13/12/2026, proposée par Fred ;
  - 13/12/2026, validée par le propriétaire : « Retirer (Recommandé) » ; « Ticket séparé (Recommandé) » ; diagnostic « Plus tard » ; restriction « Maintenir (Recommandé) ».

### DEC-029 — Méthode du test « attribut 99 contre 11 »

- **Ticket** : `v2-realisme/L138`
- **Date** : 13/12/2026
- **Question** : comment vérifier automatiquement, sans toucher au moteur, que chaque attribut agit là où la carte le déclare et qu'aucun effet n'est calculé deux fois (R1) ?
- **Contexte** : la leçon du `L126` (Teamwork et Work Rate sur la même allure de retour) n'a été vue qu'à la porte A, par une mesure ponctuelle ; le test de rayon (`tests/test_v2engine_rayon_attributs.py`) ne voit que les mélanges écrits dans une même expression.
- **Décision** : deux parties. (1) Le « où » se lit statiquement : chaque lecture d'attribut (façade, champ dédié, contexte du registre) est comparée aux modules cités dans la colonne État de la carte, ou à la fonction citée dans la ligne du contexte. (2) Le double comptage se détecte par rejeu contrefactuel d'un seul appel, à des instants figés d'un match réel à graine fixée, un joueur et un attribut à la fois, à 11 puis à 99, générateurs restaurés : `cerveau.think` (cible, allure, vitesse de cible à action inchangée) et les fonctions de résolution publiques (premier paramètre `PlayerState`, sortie numérique). Une paire d'attributs qui change la même grandeur est signalée, sauf contexte commun du registre lu seul ou cumul déjà inscrit (`CUMULS_HORS_REGISTRE`). Le rapport donne l'effet cumulé (11/11, 99/11, 11/99, 99/99). Aucune liste blanche hors des acceptations du propriétaire, citées et datées ; une acceptation devenue inutile fait échouer le test.
- **Justification** : la lecture statique dit où un attribut est lu, pas s'il compte deux fois ; le rejeu d'un seul pas isole l'effet de chaque attribut sans le bruit d'un match entier et tient en moins de 90 s.
- **Alternatives** : scènes synthétiques par attribut (couverture partielle, effets dépendants de la situation manqués) ; comparaison de séries de matchs (lente, bruitée, ne localise pas l'effet).
- **Risques** : effets qui se composent dans le temps (un état modifié par un attribut, puis lu par un autre) non vus ; attributs qui n'agissent que par l'énergie (Stamina) sans effet au rejeu d'un pas ; paires légitimes (effets distincts sur une même grandeur) à trancher une par une.
- **Garde-fous** : cas négatifs synthétiques (ancienne loi du `L126`, lecture hors module déclaré, paire d'un contexte) ; contrôle de déterminisme au bit près ; tableau de couverture.
- **Critères d'arrêt** : (a) état caché non restaurable sans toucher `v2engine/` ; (b) déterminisme en échec ; (c) plus de 3 attributs physiques ou mentaux sans effet sur 20 instants ; (d) test de plus de 90 s.
- **Tests** : `tests/test_attribut_99_contre_11.py`.
- **Systèmes concernés** : aucun fichier de `v2engine/` ; carte des attributs (colonne État) selon les écarts acceptés.
- **Niveau** : 1 (Fred) pour la méthode ; découpage en un seul ticket décidé par le propriétaire.
- **Statut** : appliquée
- **Historique** :
  - 13/12/2026, proposée par Fred ;
  - 13/12/2026, découpage tranché par le propriétaire : « Un seul ».
  - 13/12/2026, précisions de Fred appliquées pendant l'implémentation, niveau 1 (consignées sur réserve A1 de l'expert, acceptée par le propriétaire : « Consigner (Recommandé) ») : règle R5 de Pace (baisse de la part d'allure, vitesse de cible proportionnelle à la vitesse maximale : pas un effet), sonde de l'allure qui suit la cible, règle de la paire confirmée (chacun seul à 99 depuis 11/11 ; paires conditionnelles : information sans échec).

### DEC-030 — Suite des écarts de la première exécution du test « attribut 99 contre 11 »

- **Ticket** : `v2-realisme/L138`
- **Date** : 13/12/2026
- **Question** : pour chaque écart de la première exécution (8 lectures hors des modules cités, 5 paires de décision, 8 paires de résolution), faut-il déclarer, corriger, accepter ou affiner le test ?
- **Contexte** : première exécution du test de DEC-029 ; aucune liste blanche hors des acceptations du propriétaire ; aucun fichier de `v2engine/` modifiable.
- **Décision** : aucune correction du moteur. Les lectures hors module se déclarent dans la colonne État de la carte (dont `joueur_libre`, diagnostic sans effet sur le jeu). Les paires voulues vont dans une table « Paires déclarées » de la carte, indexée par (paire, grandeur), chaque ligne citant son fondement et la décision datée du propriétaire, lue par le test (une ligne inutile ou sans date fait échouer). Composure n'est pas déclarée : le test vérifie qu'il ne change rien sans pression (R3) sur les sorties où il forme une paire, et n'exempte la paire que là. L'interaction Teamwork + Positioning est réécrite (P : erreur spatiale de la place ; T : retard à suivre la place qui bouge, `L114`), ainsi que le rayon de Positioning (« à la bonne hauteur »). `ACCEPTED_PAIRS` est indexé par (paire, grandeur) et réservé aux acceptations provisoires (vide).
- **Justification** : les effets sont déjà écrits (A7, A14, A15, R5, Taille, Strength au contact aérien, `L108b`, `L114`) ; aucune paire ne calcule deux fois le même effet dans la même situation ; une indexation par paire seule masquerait un double comptage ailleurs.
- **Alternatives** : tout dans `ACCEPTED_PAIRS` (doublon de la carte, trop large) ; déclarer Composure (ne vérifie pas R3) ; corriger Positioning + Teamwork (contredit `L114`, aucun effet mesuré deux fois).
- **Risques** : Positioning + Teamwork (le commentaire `bloc.py:47-48` dit « de la même façon », à reprendre hors de ce ticket) ; trois tirages d'Off the Ball sur un même appel dans le dos (16, 23, 09i), à lire en témoin à la porte de la phase 4 ; une ligne d'équipe faible qui remettrait trop souvent l'attaquant en jeu, témoin à la porte de la défense (`L54`).
- **Garde-fous** : cas négatifs (paire déclarée sur une autre grandeur, Composure qui agit sans pression, ligne sans date) ; ligne inutile = échec.
- **Critères d'arrêt** : ceux de DEC-029 ; aucun fichier de `v2engine/` modifié.
- **Tests** : `tests/test_attribut_99_contre_11.py`.
- **Systèmes concernés** : `docs/CARTE_ATTRIBUTS_V2.md` (colonne État, Interactions, table « Paires déclarées », rayon de Positioning) ; test.
- **Niveau** : 3
- **Statut** : appliquée
- **Historique** :
  - 13/12/2026, proposée par Fred ;
  - 13/12/2026, validée par le propriétaire : lectures « Compléter (Recommandé) » ; paires « Table dans la carte (Recommandé) » ; sang-froid « Vérifier R3 (Recommandé) » ; Teamwork + Positioning « Oui, distinctes (Recommandé) ».

### DEC-031 — Suite du `L135` : place en possession, mesure des virages du joueur, cas sans ballon

- **Ticket** : `v2-realisme/L135`
- **Date** : 13/12/2026
- **Question** : après la décomposition de la place, que faire des arrêts et demi-tours en « tenir sa place » (3b), et du cas sans ballon ?
- **Contexte** : en possession, la place change de sens 11,97 fois par minute contre 13,49 pour le ballon, et 12,43 sans retard de ligne ; règle déclarée : 64 % légitimes, donc « mixte ». Sans ballon : 16,46 pour la place, 13,58 sans retard, 7,42 pour le ballon ; termes en cause : hauteur de ligne sans ballon 36 %, retard 35 %, cerveau 16 %.
- **Décision** : (1) aucun correctif de la place en possession ; lecture « légitime en substance » ; (2) mesure M1 des virages de 90° ou plus du joueur, comparée à Bloomfield 2007 (environ 102 par match), seuils de lecture figés avant la série (2 fois la référence, 1,5 fois la part du temps) ; ticket « loi de suivi » seulement si M1 dépasse et si les virages suivent la place ; (3) sans ballon : mesure versée au `L51` et à la dette n° 3, pas de ticket nouveau en phase 0.
- **Justification** : la place copie le ballon et n'y ajoute pas de changement de sens ; la question restante porte sur le joueur ; toute loi de suivi rouvre une bande morte, ajoute un effet d'attribut ou une constante.
- **Alternatives** : corriger la loi de suivi tout de suite (à l'aveugle) ; mettre le même retard sur les deux axes (aucun gain d'après les témoins) ; ne rien faire sans mesure (doute laissé par le contrôle à l'écran du `L131`) ; ticket sans ballon en phase 0 (doublon du `L51`).
- **Risques** : référence réelle de définition différente ; arrêts visibles maintenus jusqu'à la porte D.
- **Garde-fous** : seuils de M1 figés avant la série ; contrôle de la fenêtre du `L131` (match 0, 9:27-9:47) ; dette n° 11 maintenue ; dette n° 3 relue à `L141`.
- **Tests** : mesure seule, empreintes des graines 0 à 9 identiques à `L130-main-trace-100`.
- **Systèmes concernés** : aucun fichier de `v2engine/` ; `docs/agents/portes.md` (dettes n° 3 et 11) ; ticket `L51`.
- **Niveau** : 3 (Fred) ; confiance moyenne
- **Statut** : validée par le propriétaire
- **Historique** :
  - 13/12/2026, proposée par Fred ;
  - 13/12/2026, validée par le propriétaire : « Oui aux trois ».

### DEC-032 — Suite de M1 (`L135`) : virages lents, tous rôles

- **Ticket** : `v2-realisme/L135`
- **Date** : 13/12/2026
- **Question** : seuil 1 de M1 franchi (539 virages par 90 min, seuil 204), seuil 2 tenu (1,14), lien avec la place à 42 % : quelle suite ?
- **Contexte** : chiffre très sensible à la définition (539 / 340 en fenêtres consécutives / 122 au-dessus de 1 m/s, contre environ 102 dans la référence réelle, Bloomfield et al. 2007) ; 199 virages par 90 min en arrêt puis départ en sens inverse ; 3 par 90 min au pas de 0,1 s ; la scène du `L131` ne se reproduit plus.
- **Décision** : pas de ticket « loi de suivi » ; dette n° 11 maintenue jusqu'à la porte D ; nouvelle dette n° 13 « virages lents, tous rôles » ; témoin M1 et marquage des causes au relevé « avant » du `L134` (mesure seule ; à 1 m ou moins de sa cible, cible qui bouge, zone morte de 0,1 m, évitement d'un coéquipier, changement de rôle dans les 0,5 s), contrôle à l'écran de 5 virages lents tirés au hasard ; garde au `L134` : virages lents + 5 % au plus (arrêt et retour au propriétaire au-delà) ; relecture à `L141` sur le moteur après le `L134` : diagnostic en fin de phase 0 si une cause porte la moitié des virages lents et que les virages en fenêtres consécutives au-dessus de 0,5 m/s dépassent 204 par 90 min, ou si 3 cas sur 5 montrent un à-coup visible ; sinon, porte D.
- **Justification** : défaut éventuel général, pas propre à la place ; le `L134` touche la couche candidate (arrivée sur la cible) ; diagnostic avant correctif.
- **Alternatives** : ticket « loi de suivi » (aucune cause mesurée) ; diagnostic séparé tout de suite (mesure en double de la couche du `L134`) ; rien au `L134` (part de la zone morte inséparable).
- **Risques** : virages lents liés à la définition, donc dette sans objet ; le témoin alourdit le `L134` (30 à 45 min).
- **Garde-fous** : définitions et seuils déclarés avant les séries ; aucune cible de volume ; les demi-tours en course presque absents ne sont pas un défaut (limite physique).
- **Tests** : sonde M1 étendue, empreintes identiques ; série du contrat du `L134`.
- **Systèmes concernés** : aucun fichier de `v2engine/` ici ; `docs/agents/portes.md` (dettes n° 11 et 13) ; contrat du `L134` ; `L141`.
- **Niveau** : 3 (Fred) ; confiance moyenne
- **Statut** : validée par le propriétaire
- **Historique** :
  - 13/12/2026, proposée par Fred ;
  - 13/12/2026, validée par le propriétaire : « Oui, comme Fred » ;
  - 13/12/2026, réserve A1 de l'expert à la clôture du `L135`, acceptée par le propriétaire (« Accepter A1 ») : la place n'est pas la cause dominante, mais le lien est réel (42 % contre environ 18 % au hasard) ; cause « la place a changé de sens dans les 2 s précédentes » ajoutée au marquage du `L134`.

### DEC-033 — Test « attribut 99 contre 11 » rouge au `L134` : échantillon et classement des paires

- **Ticket** : `v2-realisme/L134` (ticket ouvert : `L138a`)
- **Date** : 13/12/2026
- **Question** : que faire du test du `L138` rouge au `L134`, quand les paires signalées existent déjà sur `main` et que seul l'échantillon (graine de scène 5, 20 instants) les cachait ?
- **Contexte** : diagnostic aux graines de scène 5 à 8 : mêmes familles de paires sur `main` et avec le `L134` (Positioning + Teamwork, cible de « se replier » ; Teamwork + Work Rate, allure de « se replier », « se replacer », « tenir sa place » ; cas isolés). Le filtre de contexte du test porte sur tout le pas, pas sur la grandeur. Teamwork + Work Rate sur l'allure de « se replacer » reste après le `L128` (à diagnostiquer). DEC-029 (Fred) avait fixé une graine et 20 instants.
- **Décision** : `L134` en pause, non clos (code figé, `mesures/L134-zone-morte.diff`). `L138a` en tête de phase 0, avant le `L134` (mesure seule) : échantillon fixé par une règle (graines de scène 0 à K − 1, K par saturation), contrôle `main` contre `main` + `L134`, classement de chaque paire (contexte mal filtré / même mécanisme à déclarer / double comptage, corrigé dans un ticket de phase 0 ou accepté provisoirement par le propriétaire) ; `L141` et `L134` bloqués par le `L138a`.
- **Justification** : un garde-fou qui dépend de son échantillon ne garde rien ; diagnostic avant déclaration ; pas de graine choisie au résultat.
- **Alternatives** : déclarer les paires de la graine 5 (double comptage possible validé) ; changer de graine (rustine) ; `ACCEPTED_PAIRS` sans diagnostic (fragile).
- **Risques** : test plus long que 90 s (critère (d) de DEC-029) ; correctif de double comptage qui retarde la porte 0.
- **Garde-fous** : règle d'échantillon écrite avant lecture ; aucune déclaration sans classement et décision datée.
- **Critères d'arrêt** : pas de saturation à K = 16 ; ensembles différents entre `main` et `main` + `L134` ; test au-delà de 5 min en série ; double comptage confirmé Teamwork / Work Rate sur une allure de retour ; dans chacun de ces cas, retour au propriétaire.
- **Tests** : `tests/test_attribut_99_contre_11.py` élargi, déterminisme, cas négatifs ; suite complète du `L134` ensuite.
- **Systèmes concernés** : test du `L138`, carte des attributs (« Paires déclarées »), ordre de la phase 0 (`L134`, `L141`).
- **Niveau** : 3 (Fred) ; confiance élevée sur le constat, moyenne sur le classement
- **Statut** : validée par le propriétaire
- **Historique** :
  - 13/12/2026, proposée par Fred ;
  - 13/12/2026, validée par le propriétaire : « A, ouvre le L138a ».

### DEC-034 — `L138a` : puissance de détection au lieu de la saturation, déclaration par mécanisme, classement immédiat

- **Ticket** : `v2-realisme/L138a`
- **Date** : 13/12/2026
- **Question** : critères d'arrêt 1 à 3 du `L138a` franchis (décision non saturée à 32 graines de scène : 28 couples ; écarts `main` / `main` + `L134` par des couples vus dans 1 graine sur 32 ; 58 à 77 s par graine) : quelle règle d'échantillon et quel usage du test ?
- **Contexte** : noyau stable (Teamwork + Work Rate sur les allures de retour, Positioning + Teamwork sur la cible de repli, Pace + Positioning…) et traîne de couples rares nés de situations rares ; la grandeur `think.<x>@<action>` fragmente un même mécanisme sur plusieurs actions.
- **Décision** : (1) échantillon fixé par la puissance de détection, non par saturation : test courant sur les graines de scène 0 à 3 (voit à 94 % un couple présent dans une graine sur deux), marqueur `integration` sur les graines 0 à 31, rejoué à chaque porte (voit à 97 % un couple présent dans 10 % des graines) ; tout couple non déclaré échoue, jamais de liste blanche ; (2) déclaration par mécanisme : une ligne de la table porte la paire, la grandeur et la liste des actions dont la grandeur vient de la même fonction (fichier:ligne), sans joker ; cas négatif : la même paire sur une action hors liste échoue ; (3) classement immédiat des couples des 32 graines, Teamwork + Work Rate sur les allures de retour d'abord ; couples conditionnels classés avec leur famille au-delà de 5 graines sur 32.
- **Justification** : la saturation exacte est inaccessible (situations rares) ; le classement est le livrable, l'échantillon ne fait que détecter ; DEC-030 interdit l'indexation par paire seule.
- **Alternatives** : classer le noyau seul (contrôle complet rouge sur la traîne) ; arrêter sans classer (porte 0 bloquée) ; saturation à K plus grand (non atteinte à 32).
- **Risques** : double comptage d'une situation rare vu seulement au contrôle complet ; seuils 0,5 et 0,1 choisis par méthode, sans repère établi.
- **Garde-fous** : graines choisies par le budget, jamais au vu des résultats ; aucune ligne déclarée sans rejeu contrefactuel ni décision datée.
- **Critères d'arrêt** : (a) le rejeu montre que Teamwork et Work Rate règlent la même allure de retour dans la même situation ; (b) les graines 32 à 63 révèlent, après classement, un couple nouveau vu dans 2 graines sur 32 ou plus ; (c) les graines 0 à 3 dépassent 5 min en série ; dans chaque cas, retour au propriétaire.
- **Tests** : test courant sur les graines 0 à 3, marqueur `integration` sur 0 à 31, cas négatif d'action hors liste, déterminisme.
- **Systèmes concernés** : `tests/test_attribut_99_contre_11.py`, `docs/CARTE_ATTRIBUTS_V2.md` (« Paires déclarées »).
- **Niveau** : 3 (Fred) ; confiance élevée sur le constat, moyenne sur les seuils
- **Statut** : validée par le propriétaire
- **Historique** :
  - 13/12/2026, proposée par Fred ;
  - 13/12/2026, validée par le propriétaire : « A ».

### DEC-035 — Repli après la perte : Teamwork retiré de l'allure (critère (a) de DEC-034)

- **Ticket** : `v2-realisme/L138a` (correctif : `L138b`)
- **Date** : 13/12/2026
- **Question** : après une perte, un joueur très collectif court plus vite vers le bloc (contexte « repli après la perte », Teamwork 0,3) et suit mieux la ligne qui recule (`line_lag_s`) : garder les deux effets ?
- **Contexte** : rejeu contrefactuel du `L138a` (53 cas) : sur « se replier » et « repasser derrière le ballon », Teamwork n'agit sur l'allure que par ce contexte ; le `L128` a retiré Teamwork de l'allure de retour à sa place, pas de celle du repli ; schéma du double comptage du `L126` (deux calculs « revenir plus tôt »).
- **Décision** : l'allure du repli pour le seul Work Rate ; Teamwork garde le suivi de la ligne et l'étiquette « tenir sa place ». Correctif au `L138b` (phase 0, avant le `L141`) ; d'ici là, acceptation provisoire datée de la paire dans le test du `L138a`.
- **Justification** : une seule couche par effet de Teamwork ; cohérence avec le `L128`.
- **Alternatives** : garder les deux effets (poids validés le 17/11/2026, un seul calcul au sens de R1).
- **Risques** : les joueurs collectifs perdent un peu de vitesse de repli, si elle était voulue.
- **Garde-fous** : contrat du `L138b` validé avant le code ; série avant / après, porte A.
- **Critères d'arrêt** : ceux du contrat du `L138b`.
- **Tests** : ceux du `L138b` ; le contrôle complet du test du `L138` signale la fin de l'acceptation provisoire (`test_integration_paires_et_acceptations_servent_encore`, graines 0 à 31).
- **Systèmes concernés** : `v2engine/defense.py` (`retreat_intensity`), `v2engine/contextes.py`, `docs/CARTE_ATTRIBUTS_V2.md`, `docs/REGISTRE_COUCHES_V2.md`.
- **Niveau** : 3 (Fred) ; constante produit, décision du propriétaire
- **Statut** : validée par le propriétaire
- **Historique** :
  - 13/12/2026, proposée par Fred ;
  - 13/12/2026, validée par le propriétaire : « Q0 oui, comme Fred ».

### DEC-036 — `L138a` : critère (c) de DEC-034, graines 0 à 3 gardées, repère de durée à 6 min

- **Ticket** : `v2-realisme/L138a`
- **Date** : 13/12/2026
- **Question** : le test courant (graines 0 à 3) prend 5 min 33 en série sur le PC, au-delà du repère de 5 min (critère (c) de DEC-034) : garder l'échantillon ou passer à 3 graines ?
- **Contexte** : dépassement dû à la sonde des places (`pinned_places`, avis de Fred), pas aux graines ; 3 graines : détection d'un couple présent dans une graine sur deux de 94 % à 87,5 %.
- **Décision** : graines 0 à 3 gardées ; repère de durée en série porté à 6 min.
- **Justification** : échantillon fixé avant la mesure (DEC-034 : jamais au vu des résultats) ; contrôle complet sur les graines 0 à 31 au marqueur `integration`.
- **Alternatives** : 3 graines ; moins d'instants par graine ; cache disque (rejeté : masque un changement du moteur).
- **Risques** : environ 30 s de plus par suite en série ; en parallèle, chaque processus recalcule l'échantillon (durée de la suite complète mesurée au `L138a`).
- **Garde-fous** : un nouveau dépassement du repère de 6 min revient au propriétaire.
- **Critères d'arrêt** : test courant au-delà de 6 min en série.
- **Tests** : `tests/test_attribut_99_contre_11.py`.
- **Systèmes concernés** : `tests/test_attribut_99_contre_11.py`.
- **Niveau** : 3 (Fred) ; décision du propriétaire
- **Statut** : validée par le propriétaire
- **Historique** :
  - 13/12/2026, proposée par Fred (option A) ;
  - 13/12/2026, validée par le propriétaire : « A, garde 4 graines, repère à 6 min ».

### DEC-037 — `L138b` : traîne du contrôle complet, « repasser derrière le ballon » déclaré, lignes rares prouvées par une scène

- **Ticket** : `v2-realisme/L138b` (outillage : `v2-realisme/L138d`, phase 0, bloquant le `L138b`)
- **Date** : 13/12/2026
- **Question** : après le correctif du `L138b`, le contrôle complet (graines 0 à 31) échoue sur deux points de traîne : Pace + Positioning sur « repasser derrière le ballon » (1 cas, non déclaré) et la ligne Decisions + Work Rate « se replier » employée par aucun cas ; comment les traiter sans rustine ?
- **Contexte** : même fonction `bloc.Bloc.target` pour « se replier » et « repasser derrière le ballon » (cerveau.py:556) ; Decisions n'agit qu'à la création de la lecture de menace (defense.py:352-353), donc au premier pas d'un épisode : ligne rare par construction (1 / 0 sur `main` / `main` + `L134`, `L138a`) ; mécanisme présent dans le code.
- **Décision** : (1) « repasser derrière le ballon » ajouté à la ligne Pace + Positioning, `think.cible` (dans le `L138b`) ; (2) une ligne permanente de la table est employée sur les graines 0 à 31 ou couverte par une scène dédiée déterministe (rejeu 99 contre 11 des deux attributs, cas négatif par mutation) ; les acceptations provisoires inutilisées échouent toujours ; ticket d'outillage `L138d`, en tête de phase 0 (il bloque le `L138b`, exception de la règle 2) ; `L138b` en pause jusqu'au passage du contrôle complet.
- **Justification** : distinguer le signal (couple nouveau, à classer) du hasard d'échantillon (ligne rare vivante) ; DEC-034 gardée (aucune liste blanche, aucune ligne sans rejeu).
- **Alternatives** : arrêt sans proposition ; marquage « rare » sans preuve ; retrait de la ligne Decisions + Work Rate (contredit Q4 du `L138a`, reviendrait) ; vérification statique du mécanisme par fichier:ligne (fragile) ; règle et scène faites dans le `L138b` (responsabilités mêlées).
- **Risques** : scène qui prouve un mécanisme absent en match ; coût d'une clôture de plus.
- **Garde-fous** : cas négatif par mutation obligatoire ; aucune ligne sans cas contrefactuel ni décision datée.
- **Critères d'arrêt** : contrôle complet 0 à 31 vert après ces seules modifications ; scène sensible aux deux attributs et en échec sous mutation ; graines 0 à 3 sous 6 min (DEC-036) ; sinon retour au propriétaire.
- **Tests** : scène dédiée et mutations ; `-m integration` ; suite courante ; déterminisme.
- **Systèmes concernés** : `docs/CARTE_ATTRIBUTS_V2.md` (« Paires déclarées »), `tests/test_attribut_99_contre_11.py`.
- **Niveau** : 3 (Fred) ; décision du propriétaire
- **Statut** : validée par le propriétaire
- **Historique** :
  - 13/12/2026, proposée par Fred (niveau 3) ;
  - 13/12/2026, validée par le propriétaire : Q1 « Oui, comme Fred », Q2 « A : ticket d'outillage ».

### DEC-038 — `L138b` : témoin Teamwork inversé, lecture et sonde avant clôture

- **Ticket** : `v2-realisme/L138b`
- **Date** : 14/12/2026
- **Question** : l'écart de vitesse de repli à 1,5 s (profil Teamwork 99 contre 11) passe de −0,024 à −0,278 m/s au lieu de baisser : arrêter le correctif ?
- **Contexte** : déplacement de −0,254 conforme en signe et en asymétrie au retrait du contexte 0,7 WR + 0,3 TW ; écart « avant » déjà nul, la prémisse du contrat (écart positif dû à la couche) était fausse ; gardes d'équipe inchangées, porte A verte.
- **Décision** : pas d'arrêt (témoin, critère d'arrêt du contrat limité au critère déclaré et aux gardes) ; sonde par famille d'actions et par niveau (M1, `.scratch/v2-realisme/mesures/L138b-sonde-teamwork.py`), avant (`main` `b6f578a`) / après ; résidu rapporté au propriétaire et versé à la porte `L141`, aucun réglage.
- **Justification** : expliquer le témoin plutôt que le supposer.
- **Alternatives** : accepter sans sonde (explication non établie) ; arrêter (aucun critère atteint) ; ajuster `line_lag` ou `_STAYS` (rustine, cible sur un témoin).
- **Risques** : le résidu révèle un effet net de Teamwork contraire au réalisme, à traiter à `L141`.
- **Garde-fous** : parts d'actions stables à ± 3 points ; au moins 80 % du déplacement porté par la famille repli ; résidu rattaché à une lecture connue de Teamwork.
- **Critères d'arrêt** : l'un des trois non tenu : niveau 3, retour au propriétaire.
- **Tests** : sonde M1, graines 0 à 99, PC ; témoin Work Rate « après ».
- **Systèmes concernés** : `scripts/v2_indicators.py` (lecture seule), `v2engine/defense.py`, `v2engine/bloc.py` (lecture).
- **Niveau** : 1 (Fred)
- **Statut** : autorisée (N1)
- **Historique** :
  - 14/12/2026, proposée par Fred.

### DEC-039 — `L138b` : ligne Decisions + Work Rate « se replier » devenue conditionnelle, preuve de la scène rare alignée sur l'échantillon

- **Ticket** : `v2-realisme/L138b`
- **Date** : 14/12/2026
- **Question** : après le retrait de Teamwork de l'allure du repli, la ligne Decisions + Work Rate « se replier » n'est plus confirmable (courbes de Work Rate au même plancher 0,55 : à Work Rate 11, Decisions ne change plus l'allure) ; la scène du `L138d` échoue et le contrôle complet la dit inutilisée : retirer la ligne ou changer la preuve ?
- **Contexte** : tableau 2×2 de la scène (Decisions, Work Rate) : (11,11) 0,55 ; (99,11) 0,55 ; (11,99) 1,0 ; (99,99) 0,70 ; interaction conditionnelle conforme à Q4 du `L138a` ; le chemin de l'échantillon (`unused_declarations`) compte déjà une interaction conditionnelle comme emploi de la ligne, la scène (`rare_scene_used`) exigeait une paire confirmée (What to build du `L138d`, choix pris sous la délégation du 13/12).
- **Décision** : la scène rare emploie sa ligne si elle montre la paire confirmée ou conditionnelle sur la grandeur et l'action déclarées ; le cas négatif exige que chaque attribut neutralisé fasse disparaître la paire des deux ensembles ; modules de mutation de Work Rate ramenés à `defense` ; carte annotée ; fait dans le `L138b`.
- **Justification** : une seule règle de preuve de vie pour une ligne déclarée, que le cas vienne d'une graine ou d'une scène ; détection des doubles comptages inchangée (paires confirmées seules) ; Q4 reste vérifiée.
- **Alternatives** : retirer la ligne et la scène (Q4 non vérifiée, test ignoré) ; profil de base 55/55 pour la scène (deux règles de paire) ; arrêt sans proposition.
- **Risques** : une ligne passe pour vivante alors qu'elle n'agit que dans un coin du profil ; une mutation partielle masquée si le cas négatif n'était pas durci.
- **Garde-fous** : aucune constante ni courbe touchée ; acceptations provisoires sans scène ; mutation obligatoire sur chaque attribut, paire absente des deux ensembles.
- **Critères d'arrêt** : scène qui ne montre pas la paire (confirmée ou conditionnelle) ; une mutation qui la laisse dans l'un des deux ensembles ; contrôle complet 0 à 31 non vert pour une autre raison ; test courant au-delà de 6 min en série ; dans chaque cas, retour au propriétaire.
- **Tests** : `test_scene_rare_montre_sa_ligne_et_echoue_sous_mutation` ; `-m integration` (graines 0 à 31) ; suite courante au compte attendu, sans ignoré de plus.
- **Systèmes concernés** : `tests/test_attribut_99_contre_11.py`, `docs/CARTE_ATTRIBUTS_V2.md` (« Paires déclarées »).
- **Niveau** : 3 (Fred) ; décision du propriétaire
- **Statut** : validée par le propriétaire
- **Historique** :
  - 14/12/2026, proposée par Fred (option B étroite) ;
  - 14/12/2026, validée par le propriétaire : « B, comme Fred ».

### DEC-040 — `L138c` : « tenir sa place » déclarée comme étiquette de « se replacer », pas de correctif moteur

- **Ticket** : `v2-realisme/L138c` (phase 0, avant le `L141`)
- **Date** : 14/12/2026
- **Question** : comment réaliser « pas de sprint décidé pour tenir sa place » (Q3 du `L138a`, propriétaire, 13/12/2026) alors que « tenir sa place » n'est qu'une étiquette (`bloc.holds_place`, écart à la place sous la tolérance de Teamwork, 2 à 9 m) posée sur la même loi de retour que « se replacer » ?
- **Contexte** : appliqué à la lettre (urgence coupée quand `holds_place`), Teamwork déciderait du droit de sprinter, avec un saut au seuil : nouvelle lecture d'allure par Teamwork, contraire à DEC-001 (`L128`). Fred (niveau 3) : option A rejetée ; hypothèse de cause (menace déjà dans la zone de danger, `threat_time_s` nul, marge de Work Rate supérieure au délai de réaction : sprint dès 1 m d'écart) soumise au diagnostic M1, critère fixé avant la série : confirmée si au moins 50 % des départs au sprint du replacement ont lieu avec `threat_s` ≤ délai de réaction. Mesure (PC, graines 0 à 99, sonde `.scratch/v2-realisme/mesures/L138c-sonde-m1.py`, moteur inchangé) : 30,3 % (71 451 / 235 535) ; non confirmée. Règle posée avant la mesure : requalifier en correction d'étiquette.
- **Décision** : option C. Les paires Anticipation + Work Rate et Decisions + Work Rate sur `think.allure` déclarent aussi l'action `tenir sa place` (même fonction `defense.retreat_urgent` et `defense.replacement_intensity`) ; l'acceptation provisoire `_L138C` du test « attribut 99 contre 11 » est retirée ; aucun code moteur ; la Q3 du `L138a` est remplacée par cette décision.
- **Justification** : « tenir » et « se replacer » sont une seule loi de retour (`L119`, `L128`) ; seule l'étiquette suit Teamwork ; corriger le moteur sur l'étiquette réintroduirait Teamwork dans l'allure ; la cause supposée d'un sprint propre à la tenue n'est pas majoritaire.
- **Alternatives** : (A) urgence coupée sous la tolérance de Teamwork (contraire à DEC-001) ; (B) distance fixe sans attribut (nulle à 1 m, rustine au-delà) ; (D) urgence réservée à une place qui s'éloigne (couche nouvelle sans cause mesurée) ; correctif « pas de nouveau départ au sprint quand la menace est dans la zone » (cause non confirmée par M1).
- **Risques** : le sprint pour 2 à 4 m quand la menace est déjà dans la zone reste à l'écran (départ médian à 4,0 m de la place dans ce cas, 40 % à 3 m ou moins) ; nombreux départs au sprint en replacement (environ 118 par joueur et par match, 27,6 % des pas de replacement jugés urgents), observés pendant M1, non diagnostiqués.
- **Garde-fous** : aucune lecture d'attribut ni constante nouvelle ; la table des paires reste par mécanisme (DEC-034) ; le test « attribut 99 contre 11 » et son contrôle complet restent verts sans l'acceptation.
- **Critères d'arrêt** : test courant et contrôle complet (graines 0 à 31) verts après ces seules modifications ; sinon retour au propriétaire.
- **Tests** : `tests/test_attribut_99_contre_11.py` (courant et `-m integration`) ; suite complète.
- **Systèmes concernés** : `docs/CARTE_ATTRIBUTS_V2.md` (« Paires déclarées »), `tests/test_attribut_99_contre_11.py`.
- **Niveau** : 3 (Fred) ; décision du propriétaire
- **Statut** : validée par le propriétaire
- **Historique** :
  - 14/12/2026, proposée par Fred (niveau 3 : option A rejetée, diagnostic M1, option C si non confirmée) ;
  - 14/12/2026, validée par le propriétaire : « Oui, lance M1 », puis, après M1, « Oui, option C ».
- **Numérotation** : DEC-038 et DEC-039 sont prises par la branche du `L138b`, pas encore fusionnée.

### DEC-041 — `L140b` : rustine R9 (`pass_anchor`) retirée, engagement du suiveur renvoyé au diagnostic `L149`

- **Ticket** : `v2-realisme/L140b` (phase 0, avant le `L141`)
- **Date** : 14/12/2026
- **Question** : retirer, garder ou réécrire à la cause R9 (`DefensiveRoles.pass_anchor`, `L113`) : pendant une passe en vol, le suiveur en place gardait son receveur à `FOLLOW_M` du point de réception du premier tick de la passe.
- **Contexte** : sans R9 (100 matchs, PC), changements de rôle dus au suivi 1,67 → 2,00 par joueur et par minute, allers-retours 0,57 → 0,75 (niveau d'avant le `L113`), ballons libres disputés + 6,7 % ; charge, pressing, couverture, buts, tirs, face-à-face dans le bruit. Le marquage clignote aussi (rôle quitté 28,35 → 29,89 par minute).
- **Décision** : option A. R9 retirée : `FOLLOW_M` strict autour du point de réception courant ; diagnostic `L149` (engagement des attributions défensives, suivi du pressing et marquage ensemble), en fin de phase 2, avant le `L54`.
- **Justification** : R9 agit sur le lâcher pendant la passe, là où le défaut se voit ; la cause supposée est l'absence d'engagement de la décision de suivre, reprise chaque tick sur un seuil de distance ; règle « Aucune rustine » (décision du propriétaire du 14/12/2026) ; précédent du `L140a`.
- **Alternatives** : (B) réécriture à la cause en phase 0 (mécanisme nouveau avec constante à fonder, cause partagée avec le marquage, relève de la phase 2) ; (C) garder R9 (rustine).
- **Risques** : le suiveur hésite de nouveau pendant les passes jusqu'à la correction propre ; ballons libres disputés en hausse (témoin, à surveiller à la porte 0).
- **Critères d'arrêt** : série après le retrait : changements de rôle dus au suivi au plus 2,12 ; après contrôle des fausses découvertes, aucun indicateur significatif autre que les ballons libres disputés et les désignations de chasseur ; porte A dans sa bande.
- **Tests** : `tests/test_v2engine_defense.py` (suivi pendant la passe, `L140b`) ; suite complète.
- **Systèmes concernés** : `v2engine/defense.py` (`DefensiveRoles.update`), `docs/REGISTRE_COUCHES_V2.md` (ligne « Marquer »).
- **Niveau** : 3 (Fred) ; décision du propriétaire
- **Statut** : validée par le propriétaire
- **Historique** :
  - 14/12/2026, proposée par Fred (niveau 3, option A) ;
  - 14/12/2026, validée par le propriétaire : « GO, retire R9 et crée le diagnostic ».
- **Numérotation** : DEC-038 et DEC-039 sont prises par la branche du `L138b`, pas encore fusionnée ; la branche du `L140a` n'en prend aucun.

### DEC-042 — `L140c` : rustine R10 (`RETURN_BEHIND_M`) retirée, place côté but après une perte renvoyée au diagnostic `L150`

- **Ticket** : `v2-realisme/L140c` (phase 0, avant le `L141`)
- **Date** : 14/12/2026
- **Question** : retirer, garder ou réécrire à la cause R10 : après une perte dans son camp, tout joueur de champ devant le ballon, sauf l'attaquant de pointe, visait sa place ramenée au moins 3 m derrière le ballon pendant la fenêtre de transition (`10m3`).
- **Contexte** : sans R10 (100 matchs, PC), joueurs derrière le ballon à + 5 s après une perte dans son camp 5,46 → 4,63 ; tirs dans les 15 s + 14 %, buts dans le bruit ; course au-dessus de 19,8 km/h AD − 9,5 %, AG − 7,3 %, MOC − 8,4 %, MC − 6,7 % ; sprints − 1,4 par joueur ; bloc plus étiré sans ballon ; 103 indicateurs significatifs après contrôle, un seul ensemble.
- **Décision** : option A. R10 retirée (constante, suivi des pertes dans son camp, action « repasser derrière le ballon ») ; diagnostic `L150` en fin de phase 2, avant le `L54` ; lignes rouges de course rapide prévues de la porte A soumises au propriétaire comme dettes, ligne par ligne.
- **Justification** : distance fixe sans attribut, réglée contre un volume (règle d'or) ; rustine au sens de la règle « Aucune rustine » (14/12/2026) ; couche de la cause non établie (place du bloc en transition défensive ou décision du repli) : réécrire maintenant risquerait une seconde rustine ; précédents `L140a` et `L140b`.
- **Alternatives** : (B) réécriture à la cause dans le ticket (couche non établie ; risque de double comptage avec Work Rate et Anticipation du repli) ; (C) garder R10 (rustine).
- **Risques** : joueurs devant le ballon après une perte dans leur camp jusqu'à la correction propre ; tirs de l'adversaire dans la foulée en hausse ; lignes de course rapide de la porte A hors de leur bande (baisse, vers le réel selon Fred).
- **Critères d'arrêt** : série après retrait identique à la sonde sans R10 ; toute ligne rouge non prédite de la porte A (ou alerte confirmée sur les graines 100 à 199) arrête le ticket ; lignes prédites dans l'intervalle du diagnostic ; joueurs derrière le ballon après une perte dans le camp adverse stables à 0,1 près.
- **Tests** : `tests/test_v2engine_retour_derriere.py` (réécrit) ; suite complète.
- **Systèmes concernés** : `v2engine/bloc.py`, `v2engine/cerveau.py` (repli), `docs/REGISTRE_COUCHES_V2.md` (« Se replier »), `docs/CARTE_ATTRIBUTS_V2.md` (Positioning + Teamwork).
- **Niveau** : 3 (Fred) ; décision du propriétaire
- **Statut** : validée par le propriétaire
- **Historique** :
  - 14/12/2026, proposée par Fred (niveau 3, option A) ;
  - 14/12/2026, validée par le propriétaire : « GO, retire R10 ».
- **Numérotation** : DEC-038 et DEC-039 sont prises par la branche du `L138b`, DEC-041 par celle du `L140b`, pas encore fusionnées.

### DEC-043 — `L140c` : ligne 15 MDC de la porte A acceptée comme dette, par exception au critère 2

- **Ticket** : `v2-realisme/L140c` (phase 0)
- **Date** : 15/12/2026
- **Question** : la ligne 15 MDC (course au-dessus de 19,8 km/h) de la porte A, rouge mais non prédite, alors que le critère 2 du ticket (posé avant la série) prévoyait l'arrêt pour la charge des MDC, arrête-t-elle le ticket ?
- **Contexte** : − 46,8 ± 29 m (− 5,9 %, p = 0,0013) contre la base du `L117` ; − 32,4 ± 25 (− 4,2 %, dans la bande) contre la référence par défaut ; au diagnostic − 32 ± 25 ; retrait identique à la sonde (4 017 indicateurs) ; aucune charge en hausse, aucun défaut déplacé.
- **Décision** : ligne acceptée comme dette (n° 17 de `portes.md`, avec les cinq lignes prédites) ; exception limitée à cette ligne et à ce ticket.
- **Justification** : effet déjà présent au diagnostic, même mécanisme et même sens que les lignes prédites ; rouge seulement contre la base du `L117`, qui porte elle-même une dette de course rapide MDC (+ 5,5 %, dette n° 4) ; le critère 2 visait une charge qui monte ou un défaut déplacé.
- **Alternatives** : arrêt du ticket et retour au diagnostic.
- **Risques** : relire un critère d'arrêt après la série ; garde : l'exception n'ouvre aucun droit pour un autre ticket ou une autre ligne.
- **Critères d'arrêt** : sans objet (décision sur une série faite).
- **Tests** : sans objet.
- **Systèmes concernés** : `docs/agents/portes.md` (dette n° 17).
- **Niveau** : 3 (Fred), tranché sous la délégation du propriétaire du 14/12/2026 pour la phase 0
- **Statut** : proposée (décision prise sous délégation ; le propriétaire en est informé au rapport de fin de ticket)
- **Historique** :
  - 15/12/2026, proposée par Fred (niveau 3), appliquée sous la délégation du propriétaire du 14/12/2026 : « Enchaine les tickets assainissement de manière automatique sans me consulter. Je valide automatiquement tous les avis d'expert donc continue sans me solliciter jusqu'à ce que je te dises stop ».

### DEC-044 — `L138e` : sprints en boucle du replacement non confirmés ; relâchement « revenu derrière le ballon » renvoyé au `L150`

- **Ticket** : `v2-realisme/L138e` (phase 0, diagnostic)
- **Date** : 15/12/2026
- **Question** : après l'infirmation de l'hypothèse (sprint, arrêt à 1 m de sa place, sprint), quelle suite donner ?
- **Contexte** : relances 31,3 % des départs au sprint avec la menace dans la zone (seuil déclaré 50 %) ; drapeau relâché puis relevé au même pas dans 94,6 % à 99,2 % des cas dans la zone ; vrais arrêts à 70 % « revenu derrière le ballon » (`defense.retreat_urgent`, defense.py:355-358).
- **Décision** : aucun correctif ; le relâchement « revenu derrière le ballon » est inscrit comme contexte du `L150` (place côté but après une perte, diagnostic, phase 2).
- **Justification** : cause non confirmée ; limite géométrique sans attribut de la même famille que R10 (retirée au `L140c`), à diagnostiquer avec elle ; ouvrir un correctif sans cause serait une rustine.
- **Alternatives** : aucune suite (rejetée : prémisse fausse, `return_share` ne freine qu'en deçà de 1 m) ; ticket de correctif (rejeté : aucune cause confirmée).
- **Risques** : relances courtes (0,6 s, 3,5 m) laissées en l'état jusqu'au `L150`.
- **Critères d'arrêt** : sans objet (aucun changement du moteur).
- **Tests** : sans objet.
- **Systèmes concernés** : `v2engine/defense.py` (`retreat_urgent`), lu seulement.
- **Niveau** : 1 (Fred)
- **Statut** : appliquée (niveau 1)
- **Historique** :
  - 15/12/2026, décidée par Fred (niveau 1), appliquée sous la délégation du propriétaire du 14/12/2026 pour la phase 0.
- **Numérotation** : DEC-038 et DEC-039 (branche du `L138b`), DEC-041 (branche du `L140b`), DEC-042 et DEC-043 (branche du `L140c`) ne sont pas encore sur `main`.
### DEC-045 — `L145` : ballon pris au contact, un seul calcul (validée par le propriétaire)
- **Ticket** : `v2-realisme/L145` (phase 0, diagnostic)
- **Question** : deux calculs donnent le ballon au défenseur au contact (attribution sans attribut de `decision.lost_carry_outcome`, tacle `duel.resolve_tackle`) ; lequel garder ?
- **Contexte** : dépossessions 24,25 par match, 85,1 % des ballons pris au contact, rapport 1,02 entre quintiles extrêmes du Tackling du plus proche (IC recouvrants) ; tacle gagné propre, rapport 11 (IC disjoints) ; graines 0 à 99, PC.
- **Décision proposée** : le tacle seul attribue le ballon au contact ; la perte en conduite devient une touche lâchée jouée sur le terrain (réutiliser `LOOSE_TOUCH_STRETCH`, à décider par le propriétaire ; repli : `LONG_TOUCH_M`) ; contournement ou crochet raté : ballon au défenseur visé, maîtrisé ou contré sur le même tirage (modèle du `11u`).
- **Justification** : une seule couche par comportement ; chaque attribut lu une fois ; la réserve A1 du `04b` (garde-fous absents de la dépossession) disparaît avec la branche.
- **Alternatives** : B, dépossession qui lit Tackling et Strength (double comptage, deux calculs) ; C, dette acceptée.
- **Risques** : baisse des ballons pris au contact, en partie rendue par les touches lâchées interceptées (non mesurée) ; aucun volume visé.
- **Critères d'arrêt** : C1 à C3 du `L145` (section « Avis de Fred »).
- **Tests** : à poser au correctif.
- **Systèmes concernés** : `v2engine/decision.py` (`lost_carry_outcome`), `v2engine/match.py` (perte en conduite, tacle), `v2engine/conduite.py`.
- **Niveau** : 3 (Fred)
- **Statut** : validée par le propriétaire le 15/12/2026 (« Q-L145, ballon pris au contact […] Que faire ? » : « A : seul le tacle (Recommandé) ») ; correctif `L151`, phase 0
  - 15/12/2026, proposée par Fred (niveau 3) ; hors de la délégation du 14/12/2026 (choix de modèle, constante) : question posée au propriétaire au rapport.
  - 15/12/2026, validée par le propriétaire (option A) ; `L151` créé en fin de phase 0.
### DEC-046 — `L146` : faute au tacle liée à l'issue du duel (validée par le propriétaire)
- **Ticket** : `v2-realisme/L146` (phase 0, diagnostic)
- **Question** : un tacle sur deux est sifflé et un tacle gagnant l'est autant qu'un raté ; que faire ?
- **Contexte** : 43,14 tacles et 20,08 fautes de tacle par match ; facteurs du `11d` et du glissé 23,8 % de la chance de faute (empilement non confirmé) ; base seule 15,5 fautes par match ; faute tirée sans lien avec l'issue (duel.py:365-369), écart 50,5 / 44,0 % expliqué par la composition ; 8,55 gains annulés par match ; graines 0 à 99, PC.
- **Décision proposée** : correctif en phase 2 (porte `L54`), classé local : faute liée à l'issue du tacle, à chance moyenne de faute constante (garde ± 5 % sur les fautes de tacle par match) ; base `_FOUL_BASELINE` et nombre de tentatives au `L80`.
- **Justification** : défaut de comportement (le tacle propre sifflé) et non de volume ; une seule fonction (`resolve_tackle`).
- **Alternatives** : (b) statu quo jusqu'au `L80` ; (c) baisse de la base (volume avant le `L80`, défaut intact).
- **Risques** : Tackling agit indirectement sur la faute (contraire au ticket 30, 04/11/2026 ; R1 à examiner sur l'effet cumulé) ; constante nouvelle (écart de risque gagnant / raté).
- **Critères d'arrêt** : à poser au contrat du correctif.
- **Systèmes concernés** : `v2engine/duel.py` (`resolve_tackle`, `tackle_probabilities`).
- **Statut** : validée par le propriétaire le 15/12/2026 (« Q-L146, faute au tacle […] Que faire ? » : « (a) Lier faute et issue (Recommandé) ») ; correctif `L152`, phase 2
  - 15/12/2026, proposée par Fred (niveau 3) ; hors de la délégation du 14/12/2026 : question posée au propriétaire au rapport.
  - 15/12/2026, validée par le propriétaire (option a) ; `L152` créé en fin de phase 2.
### DEC-047 — `L147` : définition du face-à-face, cône vide et pression au tir nulle (validée par le propriétaire)
- **Ticket** : `v2-realisme/L147` (phase 0, diagnostic)
- **Question** : quelle définition du face-à-face (`shooting.one_on_one`, lue par l'arrêt, l'xG et l'avance du gardien) retenir, sans seuil nouveau ?
- **Contexte** : Q3 du `L139b` (« GO pour Q3 », 14/12/2026). D1 (25 m, cône de 1 m vide) range 35,0 % des tirs en face-à-face, défenseur à 1,8 m en médiane ; D3 = 9,5 % de D1 ; D4 (par le rayon) = 9,2 % des tirs, défenseur à 4,7 m, 35,8 % de buts ; D4b (pression au tir nulle, réserve A1 de l'expert) = 9,5 % (sonde `L147`, graines 0 à 99, PC).
- **Décision proposée** : D4 = D1 et aucun défenseur de champ ne gêne la frappe, de préférence par `shot_pressure(...) == 0` (une seule règle partagée, réserve A1 de l'expert ; la variante par le rayon laisse une bande de 0,4 % des tirs sans pression ni face-à-face) ; cône `block_probability` gardé ; correctif systémique en fin de phase 0, avant `L141`.
- **Justification** : un face-à-face est un tir que personne ne peut gêner ; le rayon de pression existe déjà, avec un repère cité (StatsBomb) ; avec la règle « pression nulle », pression (Composure) et One on Ones se partagent les tirs sans chevauchement (par le rayon, il reste une bande de 0,4 % des tirs au-delà de 17,7 m) ; D2 compare la course des défenseurs à celle du gardien jusqu'au tireur, alors que le gardien n'y va jamais.
- **Alternatives** : D2 ou D3 (tirs très proches seulement, par construction) ; temps d'arrivée avant la frappe (constante nouvelle) ; D1 conservée (défaut mesuré) ; D4 en phase 3.
- **Risques** : D4 trop stricte (One on Ones presque inerte) ; effet sur les témoins buts et face-à-face des phases 1 et 2.
- **Critères d'arrêt** : contrat du correctif, lu sur la porte 0 et les témoins (règle 4) ; porte gardien `L106` en témoin.
- **Tests** : unitaires de `one_on_one` (défenseur dans le rayon ; hors rayon et hors cône) ; série avant/après de 100 matchs.
- **Systèmes concernés** : `v2engine/shooting.py` (`one_on_one`), `v2engine/gardien.py` (`face_to_face`), `v2engine/match.py` (profil du gardien au tir).
- **Niveau** : 3 (Fred), confiance moyenne
- **Statut** : validée par le propriétaire le 15/12/2026 (« Q-L147, face-à-face […] Quelle définition ? » : « (a) D4, en phase 0 (Recommandé) ») ; règle « pression au tir nulle » ; correctif `L153`, phase 0
  - 15/12/2026, proposée par Fred (niveau 3) après M1 ; hors de la délégation du 14/12/2026 : question posée au propriétaire au rapport.
  - 15/12/2026, validée par le propriétaire (option a, phase 0) ; `L153` créé en fin de phase 0.

### DEC-048 — `L151` : perte en conduite, touche du pas lâchée tout de suite, ballon libre disputé sur le terrain

- **Ticket** : `v2-realisme/L151`
- **Date** : 15/12/2026
- **Question** : après la suppression de l'attribution de `lost_carry_outcome` (DEC-045), que devient le ballon perdu en conduite ?
- **Contexte** : diagnostic `L145` (dépossessions en conduite : 14,71 par match) ; décision du propriétaire du 15/12/2026 : « A : seul le tacle (Recommandé) ».
- **Décision** : la perte (tirage `dribble_lost`, Dribbling sous gêne, inchangé) allonge tout de suite la touche du pas de `conduite.LOOSE_TOUCH_STRETCH` ; sans point de conduite, la touche suivante est lâchée jusqu'à la décision suivante ; le ballon n'est attribué à personne : l'adversaire qui atteint la touche la rend libre (`_touch_intercepted`), puis la prend ou la manque au contrôle (First Touch) ; y arriver dépend des courses (Pace, Acceleration, Anticipation).
- **Justification** : ballon libre, issue émergente ; aucune lecture d'attribut, constante ni tirage ajoutés.
- **Alternatives** : fenêtre `OFF_BALANCE_S` (constante hors de sa cause, effet décalé) ; multiplicateur dépendant du contexte (lecture nouvelle) ; pas d'allongement (la perte en conduite disparaîtrait).
- **Risques** : `LOOSE_TOUCH_STRETCH` 2,0 sans repère réel (validé le 07/12/2026 pour la touche lâchée après un contact perdu, réutilisation acceptée avec l'option A) : **dette, à calibrer au `L80`** (remarque du propriétaire du 15/12/2026 : multiplicateur à justifier) ; pertes en conduite qui s'effondrent si la touche est presque toujours rattrapée.
- **Critères d'arrêt** : C-conduite (Dribbling bas > haut) ; C-récupération (la part des touches lâchées reprises par l'adversaire varie avec ses notes de vitesse et de contrôle, sur demande du propriétaire du 15/12/2026) ; au moins 1 perte par match par ce canal.
- **Systèmes concernés** : `v2engine/decision.py`, `v2engine/match.py`.
- **Niveau** : 2 (Fred), soumise avant application (DEC-020)
- **Statut** : validée par le propriétaire le 15/12/2026 (« Valider (Recommandé) », puis « Oui, trace les trois et poursuis le L151 », après ses remarques sur le multiplicateur et sur la récupération)
- **Historique** :
  - 15/12/2026, proposée par Fred ; soumise avec DEC-049 et DEC-050 en une question ; tracée séparément sur demande du propriétaire.

### DEC-049 — `L151` : contournement ou crochet raté, ballon au défenseur visé sur le même tirage que le duel

- **Ticket** : `v2-realisme/L151`
- **Date** : 15/12/2026
- **Question** : au contournement ou crochet raté, qui a le ballon et comment ?
- **Contexte** : dépossessions par match au `L145` : crochet 4,07, contournement 2,69.
- **Décision** : ballon au défenseur visé ; p = chance du geste (`take_on_probability`, `hook_probability`), q = 1 − p, même tirage u : raté si u ≥ p ; maîtrisé si (1 − u) < q × `clean_tackle_share(q)` = q², sinon contré (déviation de la jambe du `11u`) ; traitement commun avec le tacle gagné.
- **Justification** : la marge du duel déjà joué décide ; aucune lecture d'attribut, constante, tirage ni seuil ajoutés. La forme de la courbe (part maîtrisée = chance de gagner) vient du `11u` (validée par délégation le 08/12/2026, sans chiffre réel) : ni seuil nouveau, ni repère.
- **Alternatives** : part maîtrisée lue sur Tackling contre Strength (double lecture) ; tacle résolu après le duel (double duel) ; toujours maîtrisé ; touche longue sans attribution (contredit DEC-045).
- **Critères d'arrêt** : C1-contournement (Tackling du défenseur visé, rapport > 1, IC disjoints) ; part maîtrisée croissante avec q.
- **Systèmes concernés** : `v2engine/duel.py`, `v2engine/match.py`.
- **Niveau** : 2 (Fred), soumise avant application (DEC-020)
- **Statut** : validée par le propriétaire le 15/12/2026 (« Valider (Recommandé) », puis « Oui, trace les trois et poursuis le L151 » : « vérifier que "nettement dominé" s'appuie sur la marge du duel existant », vérifié)
- **Historique** :
  - 15/12/2026, proposée par Fred ; tracée séparément sur demande du propriétaire.

### DEC-050 — `L151` : perte pendant la rotation, touche trop longue sans attribution

- **Ticket** : `v2-realisme/L151`
- **Date** : 15/12/2026
- **Question** : que devient le ballon perdu pendant la rotation qui précède la passe ou le tir ?
- **Contexte** : dépossessions en rotation au `L145` : 2,78 par match.
- **Décision** : touche longue tirée (`LONG_TOUCH_M`, `LONG_TOUCH_DEG`, inchangées), sans attribution ; `DISPOSSESSION_RADIUS_M` supprimé.
- **Justification** : le porteur presque arrêté ne peut pas lâcher une touche de conduite ; conservateur.
- **Risques** : `LONG_TOUCH_M` et `LONG_TOUCH_DEG` « validées d'office » le 08/11/2026 sans chiffre réel (dette signalée par Fred, à relire à la porte 0).
- **Critères d'arrêt** : zéro perte « rotation » attribuée (C3).
- **Systèmes concernés** : `v2engine/decision.py`, `v2engine/match.py`.
- **Niveau** : 2 (Fred), soumise avant application (DEC-020)
- **Statut** : validée par le propriétaire le 15/12/2026 (« Valider (Recommandé) », puis « Oui, trace les trois et poursuis le L151 »)
- **Historique** :
  - 15/12/2026, proposée par Fred ; tracée séparément sur demande du propriétaire.

### DEC-051 — `L151` : critère d'arrêt atteint, correctif gardé, critères C-récupération et C3 à reposer
- **Date** : 15/12/2026
- **Ticket** : v2-realisme/L151
- **Question** : C-récupération et C3 (à la lettre) échouent, tirs (+ 5,5 %) et face-à-face (+ 10 %) hors de la bande : accepter, compléter ou arrêter ?
- **Décision proposée** : arrêter et renvoyer au propriétaire ; garder le code sans retouche ; mesures seules M1 (course au ballon lâché selon Pace et Acceleration, à distance comparable), M2 (origine des pertes « conduite », libellé distinct dans la trace), M3 (origine des tirs en plus) déclarées avant ; C-récupération mal posé (il exclut la course ; le contrôle d'un ballon lent est saturé, comme dans la réalité) ; C3 tenu sur le fond, à confirmer par M2. Signalé : les tacles ne réagissent pas à la disparition de 24 dépossessions par match (à diagnostiquer à la porte 0 ou en phase 2, jamais comme cible de volume).
- **Alternatives** : accepter en l'état (critère du propriétaire non tenu) ; compléter dans le ticket (double lecture R1 ou constante nouvelle) ; retirer le correctif (perd le canal du tacle, rapport 3,83 contre 1,02).
- **Niveau** : 3 (critère non tenu ; compteur DEC-020 à 3 sur 3)
- **Statut** : validée par le propriétaire le 15/12/2026 (« A : garder, mesurer (Recommandé) »)
- **Historique** :
  - 15/12/2026, proposée par Fred ; validée par le propriétaire (option A).

### DEC-052 — `L153` : écarts de C1 et des tirs expliqués, hésitation du gardien en face-à-face (validée par le propriétaire)
- **Ticket** : `v2-realisme/L153` (phase 0, systémique)
- **Question** : clôturer avec C1 (12,0 % de face-à-face au lieu de 9,5 ± 2 %) et tirs (- 6,1 %) hors bande ? Que faire des épisodes de face-à-face très courts ?
- **Contexte** : critère d'arrêt du contrat déclenché. M1 : 87 % de la baisse des tirs (- 185 sur - 213) dans « ligne libre, 25 m ou moins, pression > 0 », autres tirs - 1 % ; M2 : gardien sorti, chance de but vue par le tireur 0,179 contre 0,110 gardien placé, 87 % d'écarts positifs ; M3 non significatif (+ 4,9 points) ; épisodes FACE_A_FACE d'une seule décision 10,7 % -> 17,2 % (en nombre 6,6 -> 3,75 par match, précision de l'expert à la clôture), médiane 0,7 -> 0,4 s ; pression nulle sur 100 % des face-à-face ; buts 644 -> 641 (sonde `L153-sonde-diagnostic.py`, graines 0 à 99, PC).
- **Décision** : (a) accepter les deux écarts comme effets de la définition et clôturer `L153` ; ticket de diagnostic `L155` en phase 3 (bascule d'état du gardien et couverture du gardien en mouvement), sans code moteur.
- **Justification** : baisse des tirs mesurée et causale (M1, M2) ; + 67 face-à-face de même nature (distance, gêne, conversion) ; hésitation ancienne, amplifiée, à corriger sans marge par un mécanisme du gardien (phase 3).
- **Alternatives** : (b) clôturer sans ticket, point relu à `L106` ; (c) traiter l'hésitation dans `L153` (règle nouvelle, porte 0 retardée).
- **Risques** : gardien qui hésite visible environ 4 fois par match jusqu'à la phase 3 ; + 67 face-à-face non expliqués.
- **Critères d'arrêt** : à la porte 0 (`L141`), buts hors ± 5 % de 6,44, épisodes d'une seule décision > 17,2 % ou part de face-à-face > 13 % des tirs : question rouverte. À `L106` : épisodes d'une seule décision revenus sous 10,7 % sans constante nouvelle.
- **Tests** : sonde `L153-sonde-diagnostic.py` rejouée à la porte 0 et à `L106`.
- **Systèmes concernés** : `v2engine/shooting.py` (`one_on_one`, `_keeper_cover`), `v2engine/gardien.py` (`face_to_face`), `v2engine/cerveau.py` (FACE_A_FACE).
- **Niveau** : 3 (Fred), confiance élevée (tirs) à moyenne (face-à-face, hésitation)
- **Statut** : validée par le propriétaire le 15/12/2026 (Q-L153, options a, b, c : « A »)
  - 15/12/2026, proposée par Fred (niveau 3) après M1 à M3 ; diagnostic M1 à M3 de niveau 1 (hors du compte DEC-020).
  - 15/12/2026, validée par le propriétaire (option a) ; `L155` créé en fin de phase 3.

### DEC-053 — `L154` : contrat du diagnostic de la course au ballon lâché
- **Date** : 15/12/2026
- **Ticket** : v2-realisme/L154 (phase 0, diagnostic)
- **Question** : quels critères et quel critère d'arrêt déclarer, sans cible de volume ?
- **Décision** : C1 (fenêtre atteignable, seuil 10 %), C2 (un adversaire court vers le ballon hors de portée du porteur, 50 %), C3 (prises / atteignables, 0,5), C4 (tacles en fenêtre lâchée, ballon à plus de 1,5 m), Q4 (réserve A1 : 3 % des gestes ratés ou 0,2 par match) ; arrêt : neutralité sur 3 graines, échantillon (1 500 fenêtres, 30 gestes ratés), IC qui chevauche un seuil : rejeu sur les graines 100 à 199 puis le propriétaire tranche. Numéro 053 : 052 pris sur la branche du `L153`.
- **Justification** : la lecture du code établit l'absence de poursuite (`designate_chasers` muet tant qu'un porteur existe) ; la mesure dit seulement si une course était possible.
- **Niveau** : 1 (Fred), seuils de lecture et non constantes produit
- **Statut** : autorisée (N1), appliquée
- **Historique** :
  - 15/12/2026, proposée par Fred ; appliquée ; C2 précisé avant la série (pas où le ballon est hors de portée du porteur).

### DEC-054 — `L141` : rustines restantes au critère (1) et références de la porte 0 rejouée (validée par le propriétaire)
- **Date** : 15/12/2026
- **Ticket** : v2-realisme/L141 (porte 0, mesure seule)
- **Question** : comment le critère « zéro rustine active » traite-t-il `LANE_CLOSED_DROP` (P3), `ABANDON_LEAD_S` et `save_shares` (Q4), et quelles références prendre pour la porte A rejouée ?
- **Contexte** : R1, R2, R5, R9 et R10 retirées ; P3 qualifiée de « rustine de volume » (propriétaire, 14/12/2026) ; `ABANDON_LEAD_S` renvoyée à la porte 3 (Q6 du `L139b`) ; Q4 inscrite, non ouverte ; dettes acceptées pendant la phase : ligne 13 (`L140b`) et ligne 15 sur six postes (`L140c`, dette 17).
- **Décision** : P3 retirée par un ticket de fin de phase 0 (`L156` : une seule redécision à la fin de la rotation, sans seuil ; repli : retrait seul et cause en phase 4), dont la porte 0 dépend ; `ABANDON_LEAD_S` seule exception écrite au critère (1), reprise en phase 3 ; Q4 dette de modèle, pas une rustine (dette n° 19, porte 3) ; références : `b0d3924` par défaut, ligne 13 contre `L140b-apres-100`, ligne 15 (AD, AG, MOC, MC, LB, MDC) contre `L140c-apres-100`, exception MC et MDC du `L117` en information ; dette n° 18 (ballons libres, `L140b`) ajoutée au tableau.
- **Justification** : « une rustine existante se retire » (`CLAUDE.md`) et précédents `L140a` à `L140c` ; une dette acceptée se compare à la base d'après son ticket (règle commune des portes) ; Q4 n'agit pas là où le défaut se voit.
- **Alternatives** : garder P3 jusqu'à la phase 4 (porte 0 avec une rustine connue) ; nouvelle série de référence sur `b0d3924` (inutile si le contrôle des graines 0 à 4 est identique).
- **Risques** : redécision instable (réserve A3 du `L139a`) ; lignes rouges de la porte A dues au retrait de P3 ; crochet du banc qui changerait le déroulé d'un match.
- **Critères d'arrêt** : redécisions au plus 1 par passe tournée ; porte A dans sa bande ; garde K1 tenue ; contrôle des graines 0 à 4 identique à `L133-apres-100`, sinon référence rejouée.
- **Niveau** : 3 (Fred), confiance moyenne
- **Statut** : validée par le propriétaire
- **Historique** :
  - 15/12/2026, proposée par Fred (niveau 3).
  - 15/12/2026, validée par le propriétaire : « Ok avec Fred ».

### DEC-055 — `L156` : redécision à la fin de la rotation avec l'erreur de jugement de la décision (validée par le propriétaire)
- **Date** : 15/12/2026
- **Ticket** : v2-realisme/L156 (phase 0, systémique)
- **Question** : comment faire redécider le porteur à la fin de sa rotation sur ce qu'il voit, sans que le tirage neuf de l'erreur de jugement décide à sa place, et sans seuil nouveau ?
- **Contexte** : décision du propriétaire du 14/12/2026 (P3 du `L139a`) ; DEC-054. Diagnostic du `L156` (PC, 100 matchs) : la redécision ordinaire change d'avis dans 75 % des cas sans baisse de la chance, et remplacerait environ 410 passes par match contre 44.
- **Décision** : à la décision qui crée la rotation, l'erreur de jugement est gardée par option, en écarts-types (comme `felt`) ; à la fin de la rotation d'une passe au sol, une seule `choose_action` relit ces tirages (option nouvelle : tirage neuf ; erreur multipliée par le `sigma` du moment) ; durée de vie : la rotation ; `lane_closed_during_turn` et `LANE_CLOSED_DROP` retirés ; `OPEN_LANE_PROBABILITY` gardée (validée au v2-collectif/06, lue ailleurs).
- **Justification** : seul ce qui a changé sous les yeux du joueur déplace son choix ; même logique que `felt` (ticket 33) ; aucune constante ; Decisions et Composure lus une fois (`perception_error`).
- **Alternatives** : (C) redécision avec tirage neuf, artificielle selon le diagnostic ; (B) retrait seul, gardé comme repli ; persistance sur toute la possession, plus large que la cause.
- **Risques** : choix trop figé (passes dans des lignes fermées) ou bruit résiduel des options nouvelles.
- **Critères d'arrêt** : au plus une redécision par passe tournée (test) ; même choix à scène figée ; changements d'avis sans baisse de la chance ≤ 20 % ; taux croissant avec la baisse et ≥ 50 % pour 0,3 et plus ; porte A dans sa bande ; K1 ; témoins buts, tirs, face-à-face. Un point manqué : arrêt et retour au propriétaire, repli (B).
- **Niveau** : 2 (Fred), confiance moyenne ; soumis avant application (DEC-020)
- **Statut** : validée par le propriétaire
- **Historique** :
  - 15/12/2026, proposée par Fred (niveau 2).
  - 15/12/2026, validée par le propriétaire : « GO — option (A) de Fred et critères validés. »
  - 15/12/2026, critère 5 manqué (tirs par équipe + 10,9 %) : option (A) retirée, repli (B) (DEC-056).

### DEC-056 — `L156` : repli (B) après le critère manqué de l'option (A) (validée par le propriétaire)
- **Date** : 15/12/2026
- **Ticket** : v2-realisme/L156 (phase 0, systémique)
- **Question** : critère 5 manqué (tirs par équipe 19,86 → 22,02, + 10,9 %, bande ± 5 %) : repli (B) ou diagnostic d'abord ?
- **Décision** : repli (B) déclaré : renoncement à la ligne fermée retiré (`lane_closed_during_turn`, `LANE_CLOSED_DROP`), la passe décidée part à la fin de la rotation, sans redécision ; mécanisme (A) retiré du code (relevés `L156-apres-100.json` et `L156-apres-sonde-100.json` gardés) ; défaut rendu (passes jouées dans une ligne fermée) mesuré et documenté ; redécision sur ce qu'il voit à reconcevoir en phase 4, en assurant d'abord la continuité des clés de jugement (options nouvelles, conduites repérées par leur rang).
- **Justification** : le critère d'arrêt était écrit et validé avant la série ; la hausse des tirs éloigne du réel ; garder (A) à tort ferait mesurer les portes 1 à 3 sur un moteur plus instable.
- **Alternatives** : diagnostic d'environ 1 h avant de choisir (relecture après coup d'un critère manqué).
- **Niveau** : 3 (Fred), confiance moyenne
- **Statut** : validée par le propriétaire
- **Historique** :
  - 15/12/2026, proposée par Fred (niveau 3).
  - 15/12/2026, validée par le propriétaire : « B ».

### DEC-057 — `L156` : lecture des témoins du repli (B) et de la ligne 2 de la porte A (validée par le propriétaire)
- **Date** : 15/12/2026
- **Ticket** : v2-realisme/L156 (phase 0, systémique)
- **Question** : témoins hors bande vers le bas (tirs par équipe 19,86 → 18,53, − 6,7 %, significatif ; buts 6,57 → 5,90, − 10 %, non signalé après contrôle des fausses découvertes ; face-à-face 3,80 → 3,60, non significatif) et ligne 2 de la porte A rouge (+ 5,6 % contre la référence du contrat) : arrêt, ou défaut revenu et renvoi à la porte 0 ?
- **Contexte** : DEC-056 (repli B) ; garde K1 tenue (0 tranche hors IC, écart 0,00 point) ; pertes de balle 221,8 → 240,9 par match ; ligne 2 : `main` → `f0f731f` + 3,4 % (significatif), `f0f731f` → + `L156` + 2,1 % (non significatif après Holm). Contradiction entre la règle du projet (« le défaut d'origine qui revient alors n'est pas un échec ») et le critère écrit pour (B) (« une garde manquée l'est ») : tranchée par le propriétaire.
- **Décision** : témoins lus comme le défaut revenu (passes jouées dans une ligne fermée après la rotation), à condition que la sonde de rotation sur (B) attribue aux passes parties après une baisse d'au moins 0,3 (sous 0,7) au moins la moitié des + 19 pertes par match, sinon diagnostic avant clôture ; dette inscrite au tableau des dettes (cause en phase 4 : redécision avec continuité des clés de jugement) ; base des témoins des tickets des phases 1 et 2 : `L156-B-apres-100.json` et non `f0f731f` ; ligne 2 renvoyée au critère 3 de la porte 0 (rejeu sur les graines 100 à 199, puis le propriétaire), relecture du critère 4 du ticket (contre le cumul de la phase 0) acceptée explicitement.
- **Justification** : CLAUDE.md, méthode (rustine retirée, défaut revenu mesuré et documenté) ; contrat de la porte 0, critère 5 (témoins en lecture seule) ; apport propre du `L156` à la ligne 2 dans la bande.
- **Alternatives** : arrêt sans clôture (bloque la porte 0 pour un défaut attendu et rangé) ; garder la rustine (exclu, 14/12/2026) ; seconde version de (A) (exclue, DEC-056) ; porter la ligne 2 au `L156` (lui imputerait un cumul de la phase 0).
- **Risques** : baisse des tirs due à un autre effet que les passes tournées ; part du `L156` dans la ligne 2 sous-estimée.
- **Critères d'arrêt** : sonde : pertes attendues sur les passes que l'ancienne règle abandonnait ≥ la moitié des + 19 pertes par match ; ligne 2 : rejeu sur les graines 100 à 199 à la porte 0.
- **Niveau** : 3 (Fred), confiance moyenne
- **Statut** : validée par le propriétaire
- **Historique** :
  - 15/12/2026, proposée par Fred (niveau 3).
  - 15/12/2026, validée par le propriétaire : « Oui j'accepte ».

### DEC-058 — `L141` : dette n° 13 (virages lents) à la porte 0, lecture du seuil et contrôle à l'écran (validée par délégation du propriétaire)
- **Date** : 15/12/2026
- **Ticket** : v2-realisme/L141 (porte 0, mesure seule)
- **Question** : la condition de diagnostic de la dette n° 13 (« une cause porte la moitié des virages lents au-delà de son repère au hasard ») est-elle remplie, et comment faire le contrôle à l'écran des 5 cas tirés au `L134` alors que le moteur du candidat ne rejoue pas ces moments ?
- **Contexte** : relevé du `L134` (« avant », 10 matchs, `main` `779bd50`) : 340 virages consécutifs à 0,5 m/s par 90 min (> 204) ; cible qui bouge 80 % (68 % au hasard), place retournée 42 % (25 %), rôle changé 37 % (20 %). Le texte de la porte 0 (DEC-054) précise DEC-032 par « au-delà de son repère au hasard ». Le `L134` laissait l'écran au propriétaire ; précédent du `L131` (échantillonnage de la position affichée).
- **Décision** : (1) lecture par la part attribuable, (part dans les virages − part au hasard) / (1 − part au hasard) : cible qui bouge 37,5 %, place retournée 23 %, rôle changé 21 % : condition non remplie ; (2) option (A) : les 5 cas du `L134-tirage.log` rejoués sur le moteur du tirage (`779bd50`, empreintes vérifiées) et lus à l'affichage (courbe de l'écran, pas de 0,056 s, t − 3 s à t + 3 s, vitesse sur 0,25 s) ; à-coup si (i) deux changements de sens de plus de 90° en 2 s ou moins, ou (ii) un changement de sens de plus de 90° sans passer sous 1 m/s ; diagnostic en fin de phase 0 si 3 cas sur 5 ou plus, sinon dette n° 13 à la porte D.
- **Justification** : le texte validé de la porte (rang 1) ; l'ajout « au-delà de son repère au hasard » serait vide en lecture brute ; les 5 cas sont nommés par le contrat (un nouveau tirage changerait l'échantillon après coup) ; seuils repris de la règle d'arrêt du `L131` (0,5 et 1 m/s), aucune constante produit.
- **Alternatives** : (B) nouveau tirage sur le candidat ; (C) lecture par la trace seule ; (D) laisser l'écran au propriétaire (porte non verte sur le critère 4) : rejetées.
- **Risques** : lecture (a) voulue par le propriétaire (la dette passerait au diagnostic) ; critère d'à-coup trop large. Les 5 horodatages restent donnés pour un regard humain.
- **Critères d'arrêt** : un match non reproduit arrête le contrôle (pas de tirage de remplacement) ; 3 à-coups sur 5 : diagnostic.
- **Niveau** : 3 (Fred), confiance moyenne
- **Statut** : validée par le propriétaire (délégation)
- **Historique** :
  - 15/12/2026, proposée par Fred (niveau 3).
  - 15/12/2026, appliquée sous la délégation du propriétaire du 15/12/2026 : « Lance le ticket 0 et les tickets logiques suivants de manière automatique sans me solliciter jusqu'à ce que je te dise stop. Je valide automatiquement toutes les recommandations de Fred et des experts. »

### DEC-059 — `L141` : ligne 2 de la porte A après rejeu (validée par délégation du propriétaire)
- **Date** : 16/12/2026
- **Ticket** : v2-realisme/L141 (porte 0, mesure seule)
- **Question** : allers-retours en 2 s, défense replacement : + 5,6 % sur les graines 0 à 99 (rouge), + 4,5 % ± 1,7 % sur 100 à 199 (significatif, dans la bande) : critère 3 de la porte 0 vert ?
- **Contexte** : décomposition DEC-057 (correctifs de la phase 0 + 3,4 %, `L156` + 2,1 %) ; précédent du `L121b` (DC, dette n° 5) ; rejeu `mesures/L141-rejeu-g100-199.log` (`L141-rejeu.py`).
- **Décision** : vert, rouge non confirmé (règle commune : rouge = significatif et hors de la bande) ; garde avant le verdict : écart apparié sur 200 graines + 5,0 % [+ 3,8 ; + 6,3], borne basse sous + 5 % : tenue ; l'écart devient la dette n° 21 (référence `b0d3924`, base de surveillance `df572f6`, seuil + 5 % au plus contre `df572f6`), suivie par le `L51` (sa mesure d'entrée lit cette ligne et attribue l'écart : clignotement du suivi revenu au `L140b`, place, `L156`), relue à la porte 1 (`L142`) puis à la porte D (`L124`).
- **Justification** : règle commune de `docs/agents/portes.md` ; rustines retirées, défaut revenu rangé là où sa cause se corrige (`L51`, phase 1).
- **Alternatives** : (b) diagnostic en fin de phase 0 avant la porte : rejeté (double emploi avec la mesure d'entrée du `L51`, écart dans la bande).
- **Risques** : effet réel sous-estimé (des défenseurs qui hésitent passent en phase 1 sans diagnostic propre) ; part du clignotement à diagnostiquer.
- **Critères d'arrêt** : à la porte 1, ligne 2 au-delà de + 5 % contre `df572f6`, significative après Holm : retour au propriétaire, la phase 2 ne s'ouvre pas.
- **Niveau** : 3 (Fred), confiance moyenne
- **Statut** : validée par le propriétaire (délégation)
- **Historique** :
  - 16/12/2026, proposée par Fred (niveau 3).
  - 16/12/2026, appliquée sous la délégation du propriétaire du 15/12/2026 : « Lance le ticket 0 et les tickets logiques suivants de manière automatique sans me solliciter jusqu'à ce que je te dise stop. Je valide automatiquement toutes les recommandations de Fred et des experts. »

### DEC-060 — `L51` : contrat du diagnostic `L51a` et découpage du lot (validée par délégation du propriétaire)
- **Date** : 16/12/2026
- **Ticket** : v2-realisme/L51a (phase 1, diagnostic, mesure seule)
- **Question** : quel contrat de mesure pour le diagnostic qui ouvre le lot `L51` (anciens `10b3` et `10c2`, dettes n° 3 et 21), et quel découpage du lot ?
- **Contexte** : propositions d'origine du `10b3` (lisser la place) et du `10c2` (hystérésis, `DEPTH_DROP_M` rechiffré) devenues des rustines interdites ; terme de pression de la hauteur de ligne et couvreur de la profondeur présents seulement s'il existe un porteur adverse (`bloc.py`, `Bloc.update`) ; retournements de la dernière ligne + 40 % entre la porte A et `b0d3924`, non attribués.
- **Décision** : `L51a` mesure seule. Q1 : `L135-termes-de-la-place.py`, 40 matchs, `b0d3924` contre `df572f6`, cause = au moins 25 % de l'écart et IC hors de 0 ; Q2 : bissection de `sonde_hauteur_ligne` (20 matchs), commit retenu si saut d'au moins 1,0 par joueur et par minute, contrôle de l'effet de seuil (plus de 50 % des retournements ajoutés sans changement de sens de la place : défaut de la sonde, garde reformulée sur décision du propriétaire) ; Q3 : sauts de place des DC à 0,1 s par terme ; Q4 : épisodes du couvreur de la profondeur (20 matchs), cause « couverture liée au porteur » si au moins 50 %. Gardes : retournements 8,88 au plus + 5 %, ligne 2 + 5 % au plus (Holm), témoins ± 5 %. Arrêt si les causes retenues expliquent moins de 50 % de l'écart, ou si une cause ne se corrige qu'avec une marge sans attribut. Découpage : `L51b` (référence pendant la passe), `L51c` (plafond de l'attaquant le plus avancé), `L51d` (si Q2 désigne un commit), créés seulement si leur cause porte au moins 20 % du total ; systémiques, porte 1.
- **Justification** : méthode de `CLAUDE.md` (diagnostic avant correctif systémique, aucune rustine) ; une cause probable commune (pression et couverture disparaissent sans porteur, pendant la passe).
- **Alternatives** : correctifs d'origine des `10b3` et `10c2` (rustines) : rejetés.
- **Risques** : cause commune à la passe démentie (le `L51b` ne ferait pas baisser la ligne 2 : son critère d'arrêt le montre) ; effet de seuil de la sonde pris pour un défaut, ou l'inverse (la garde de la porte 1 le rattrape).
- **Critères d'arrêt** : ceux du contrat.
- **Niveau** : 3 (Fred), confiance moyenne
- **Statut** : validée par le propriétaire (délégation)
- **Historique** :
  - 16/12/2026, proposée par Fred (niveau 3).
  - 16/12/2026, appliquée sous la délégation du propriétaire du 15/12/2026 : « Lance le ticket 0 et les tickets logiques suivants de manière automatique sans me solliciter jusqu'à ce que je te dise stop. Je valide automatiquement toutes les recommandations de Fred et des experts. » ; le propriétaire a demandé le 16/12/2026 : « Arrête toi après ce ticket ».

### DEC-061 — `L51b` : référence de la dernière ligne pendant la passe adverse (lecture de la frappe tenue pendant le vol)
- **Date** : 16/12/2026
- **Ticket** : v2-realisme/L51b (phase 1, lot L51, systémique)
- **Question** : comment la hauteur de la dernière ligne (terme de pression ± `PRESSURE_STEP_M`) et le couvreur de la profondeur cessent-ils de disparaître pendant le vol d'une passe adverse sans refaire le `L120` ?
- **Contexte** : `bloc.py` (`Bloc.update`) : terme et couvreur n'existent qu'avec un porteur adverse ; `L51a` : sauts francs « passe » 9,28 sur 14,69 par minute (63 %), couvreur disparu pendant 27 passes en profondeur sur 27 ; `L120` : v1 (receveur relu à chaque pas) refusée par le propriétaire le 11/12/2026, v2 (receveur au point de réception) « inacceptable » (− 16 %, occasions + 6,5 %, face-à-face + 7,7 %). La piste de DEC-060 (« le receveur visé ») est corrigée par Fred : le receveur sert seulement à reconnaître une passe adverse en vol, jamais à lire la pression.
- **Décision** : pendant une passe adverse en vol (receveur adverse défini, dernière passe adverse), terme de pression = valeur au dernier pas avec porteur adverse (0 sans valeur) ; couvreur désigné maintenu sans nouveau tirage, conditions géométriques (ligne d'au moins `DEPTH_SPACE_M`, personne au-delà de la ligne) relues à chaque pas ; relecture à la réception ; ballon libre hors passe inchangé ; aucune constante, durée ou marge nouvelle ; aucune couche nouvelle (registre : `L51b` ajouté à « Revenir à sa place, sans ballon »). Précédée de la mesure M1 (boucle ouverte, 20 matchs, moteur `df572f6`, `mesures/L51b-m1-20.log`) : sauts francs « passe » 9,09 → 3,68 par minute (− 59,5 %), changements de sens de la hauteur 9,96 → 6,38 (− 35,9 %), empreintes du match 0 identiques au banc.
- **Justification** : l'état « neutre » pendant le vol est artificiel ; la ligne réelle décide à la frappe selon la pression sur le passeur et réajuste au contrôle ; une seule variation par passe au lieu de deux ; restreint à la cause mesurée (passe adverse en vol).
- **Alternatives** : receveur relu à chaque pas (v1 du `L120`, refusée par le propriétaire) ; receveur au point de réception (v2 du `L120`, inacceptable) ; pression lue sur le ballon (saut de 10 m en moins de 0,5 s, contraire au repère de la passe en retrait) ; couvreur seul (1,4 passe par match, ne touche pas 63 % des sauts).
- **Risques** : ligne restée haute pendant un ballon long d'un passeur pressé (face-à-face) ; saut de réception persistant (retournements) ; effet réduit en boucle fermée comme au `L120` v2.
- **Critères d'arrêt** : série « après » (100 matchs, graines 0 à 99, PC, contre `L51b-avant-100.json`, moteur `df572f6`) : sauts francs « passe » d'au plus 5,57 par minute, retournements de la dernière ligne d'au plus 8,88 (garde 9,32), ligne 2 de la porte A en baisse (IC à 95 % sous 0, Holm), couvreur jamais perdu pendant le vol hors condition géométrique, buts, tirs, face-à-face, grosses occasions ± 5 % ; un échec -> retour au propriétaire, sans seconde version.
- **Niveau** : 3 (Fred), confiance moyenne
- **Statut** : validée par le propriétaire
- **Historique** :
  - 16/12/2026, proposée par Fred (niveau 3) ; M1 lancée (niveau 1) avant la question.
  - 16/12/2026, validée par le propriétaire : « option 1 ».

### DEC-062 — `L51b` : critère 5 manqué (appels dans le dos + 15 %), mesure avant décision (validée par le propriétaire)
- **Date** : 16/12/2026
- **Ticket** : v2-realisme/L51b (phase 1, lot L51, systémique)
- **Question** : le contrat (DEC-061) demandait « appels dans le dos » dans le bruit ; la série « après » le donne à + 15 % (74,62 -> 85,88 par match, significatif), les autres critères tenus : clore, retirer, ou mesurer d'abord ?
- **Contexte** : l'attaquant décide un appel dans le dos sur la vraie ligne du hors-jeu (`cerveau.decide`, `off_ball.depth_run`, `offside.offside_line`), sans appel nouveau pendant une passe en vol ; l'indicateur (`scripts/v2_indicators.py`, `Collector._deep_run`) compte toute course qui crée une option et finit à 2 m ou moins de la ligne lue à la fin de la course : une ligne qui ne recule plus pendant la passe classe autrement les mêmes courses.
- **Décision** : mesure seule d'abord (20 matchs appariés, avant / après, `mesures/L51b-appels.py`), lecture déclarée avant : au moins 70 % de la hausse venant de courses non décidées dans le dos, et appels dans le dos décidés dans ± 5 % -> clôture avec le correctif ; sinon retour au propriétaire. Aucune seconde version du moteur. **Résultat** (`L51b-appels-comparaison.log`) : comptés 76,35 -> 88,40 par match ; hausse + 12,05, dont courses vers un espace libre + 11,95 (99 %) ; appels dans le dos décidés 394,4 -> 379,0 par match (− 3,9 %) ; ligne du hors-jeu à la fin des courses vers un espace libre environ 1 m plus haute (72,8 -> 71,8 m depuis le but de l'attaquant) : effet de la mesure et du modèle, clôture avec le correctif.
- **Justification** : une ligne qui tient pendant la passe d'un passeur pressé laisse les courses finir plus près d'elle ; les décisions des attaquants ne changent pas ; buts, tirs, face-à-face et grosses occasions sans écart significatif.
- **Alternatives** : clore sans mesurer (risque d'accepter une vraie dérive) ; retirer le correctif (sauts « passe » revenus à 9,3 par minute, gain sur la dette n° 21 perdu).
- **Risques** : l'indicateur « appels dans le dos » change de sens à la porte 1 (lecture : il compte des fins de course près de la ligne, pas des décisions) ; recul des appels en arc « porteur pas prêt » (− 5,6 % sur 20 matchs) non diagnostiqué.
- **Critères d'arrêt** : ceux de la lecture déclarée.
- **Niveau** : 3 (Fred), confiance moyenne
- **Statut** : validée par le propriétaire
- **Historique** :
  - 16/12/2026, proposée par Fred (niveau 3 : option 3, puis option 1 si la mesure confirme).
  - 16/12/2026, validée par le propriétaire : « Oui » (à la question « Je lance la mesure de l'option 3 ? », qui énonçait la règle : si au moins 70 % de la hausse vient du classement et que les appels décidés restent dans ± 5 %, on clôt avec le correctif).

### DEC-063 — `L51c` : plafond de la dernière ligne, clos sans correction (validée par le propriétaire)
- **Date** : 16/12/2026
- **Ticket** : v2-realisme/L51c (phase 1, lot L51, systémique)
- **Question** : comment retirer les bonds du plafond de l'attaquant le plus avancé (3,2 par minute d'équipe sans ballon : changement d'attaquant 1,1, d'ancre 1,0, vue rafraîchie 1,05) sans rustine ?
- **Contexte** : le plafond lit l'attaquant le plus avancé par la mémoire d'un seul défenseur, le plus bas à l'instant (`08e`, validé le 13/11/2026 : une course dans son dos qu'il n'a pas vue ne fait pas redescendre la ligne). Mesures en boucle ouverte (`mesures/L51c-m1.py` à `L51c-m3.py`, 20 matchs, PC, moteur `134a5f2`) : plafond sur tous les attaquants (E1) − 8 % ; vue mise en commun de la dernière ligne (A) − 90 %, mais angle mort dans le dos 28,3 % -> 2,3 % (ligne omnisciente) ; ancre fixée par la forme − 13 %, angle mort + 60 %, vue rafraîchie + 72 %.
- **Décision** : clore sans correction ; aucun code moteur ; le défaut est repris par la communication du gardien (`v2-attributs-restants/03a`, critère ajouté) ; la piste « délai de réaction » de DEC-060 est retirée (un saut retardé reste un saut).
- **Justification** : chaque bond restant vient d'une perception à un seul regard ; aucune variante sans constante ne le retire sans rendre la ligne omnisciente ou plus souvent surprise ; une communication entre défenseurs demanderait une durée ou une distance nouvelle, sans repère.
- **Alternatives** : (b) communication entre défenseurs avec une valeur nouvelle, fixée par le propriétaire ; (c) ancre par la forme malgré l'angle mort ; E1 seul (− 8 %).
- **Risques** : bonds de la ligne visibles jusqu'au ticket du gardien (phase 3 au mieux) ; retournements de la dernière ligne qu'ils nourrissent, relus à la porte 1.
- **Critères d'arrêt** : sans objet (aucun correctif).
- **Niveau** : 3 (Fred), confiance moyenne
- **Statut** : validée par le propriétaire
- **Historique** :
  - 16/12/2026, Fred : E1 + A proposé, puis A abandonné après M2, puis ancre par la forme proposée sous réserve de M3 ; M3 échouée, renvoi au bilan du bloc annoncé avant la mesure.
  - 16/12/2026, validée par le propriétaire : « A », réponse à la question qui se terminait par « Je clos le L51c sans correction (option a) ? » : option (a), clore sans correction (rien à voir avec la variante A de M1, abandonnée).

### DEC-064 — `L53` : contrat du diagnostic `L53a` et découpage du lot (validée par le propriétaire)
- **Date** : 16/12/2026
- **Ticket** : v2-realisme/L53a (phase 1, lot L53, diagnostic, mesure seule)
- **Question** : quel contrat de mesure pour le diagnostic qui ouvre le lot `L53` (anciens `08g`, posture de trois-quarts, et `09k`, montée de ligne au signal), et quel découpage, sans seconde couche ni rustine ?
- **Contexte** : tout non-porteur regarde le ballon (`match.py`, choix du cap) ; la hauteur de ligne a déjà un terme de pression (porteur pressé sous `PRESSED_M`, libre au-delà de `FREE_M`, ± `PRESSURE_STEP_M`), figé pendant le vol d'une passe adverse (`L51b`) ; plafond de l'attaquant le plus avancé perçu ; angle mort dans le dos 28,3 % (DEC-063).
- **Décision** : `L53a` mesure seule, 40 matchs, moteur `134ad37` ; Q1 posture au départ des passes adverses en profondeur, (a) attaquant hors du cône, (b) cap de trois-quarts qui mettrait ballon et attaquant dans le cône, (c) attaquant non perçu ; `L53b` si (b) au moins 20 % de (a). Q2 montées de ligne par terme et par contexte du porteur ; `L53c` si montées « suicidaires » au moins 20 %, ou au moins 50 % des situations de signal sans montée dans le retard `line_lag_s`. Q3 vol de la passe et défenseurs qui couvrent l'attaquant, par cause ; plus de 50 % dus au marquage : phase 2. Q4 origine de `PRESSED_M`, `FREE_M`, `PRESSURE_STEP_M`, `TRAP_DEPTH_M`. Découpage : `L53b` (posture) avant `L53c` (montée au signal), systémiques, porte 1 ; le `L53c` enrichit le terme de pression existant, sans terme à côté.
- **Justification** : méthode de `CLAUDE.md` ; la montée lit des signaux perçus (`08e`) : la posture, qui change la perception, passe avant.
- **Alternatives** : (B) posture sans diagnostic (rejetée : sa cause touche la perception, systémique) ; montée avant posture (rejetée : base de la montée déplacée ensuite).
- **Risques** : posture de faible poids (la barre de Q1 l'écarte) ; ordre inutile (une série de référence de plus) ; ligne trop clairvoyante après la posture (critère du `L53b` : face-à-face et retournements suivis).
- **Critères d'arrêt** : causes retenues sous 50 % des cas ; correctif qui demanderait une amplitude, une durée ou une distance sans grandeur tirée d'un attribut.
- **Niveau** : 3 (Fred), confiance moyenne
- **Statut** : validée par le propriétaire
- **Historique** :
  - 16/12/2026, Fred : option A (diagnostic unique) avec l'ordre de l'option C (posture d'abord).
  - 16/12/2026, validée par le propriétaire : « Oui, je valide le contrat ».
  - 16/12/2026, Claude, avant la série : cône de ± 100° : la condition (b) de Q1 est vraie par construction (deux directions sont à 180° au plus) ; le rapport lit en plus la fréquence de (a) et (c).
  - 16/12/2026, après la série : condition 2 de Q2 remplie à la lettre (83,2 % et 71,0 % des signaux sans montée), mais la ligne est déjà au plafond ou à la pression maximale dans environ 80 % de ces cas (vrais signaux manqués : 16,3 % et 10,4 %). Fred (niveau 3) : pas de `L53c` pour les signaux ; mesure complémentaire M1 (montée ou descente pendant le vol, par terme) et M2 (défenseur qui traîne : retard dans ce que `line_lag_s` explique, place sous la ligne par forme ou écart propre) ; `L53c` limité à « plus de montée après le départ du ballon » si les montées font au moins 20 % du mouvement de la ligne en vol ; sinon `09k` clos comme couvert. Réserve de Claude : le critère d'arrêt « causes sous 50 % » invoqué par Fred ne s'applique pas (causes trouvées au-delà de 90 %) ; la raison retenue est que ces causes sont des limites validées, pas des défauts. **Dérogation au contrat validée par le propriétaire le 16/12/2026 : « Oui, je suis Fred »**.

### DEC-065 — `L53b` : posture de trois-quarts du défenseur de la dernière ligne (validée par le propriétaire)
- **Date** : 16/12/2026
- **Ticket** : v2-realisme/L53b (phase 1, lot L53, systémique)
- **Question** : comment orienter le défenseur de la dernière ligne pour voir ballon et attaquant, sans seconde couche, omniscience ni double comptage ?
- **Contexte** : `L53a` : attaquant dans le dos hors du cône 55,4 % [52,5 ; 58,0], non perçu 18,2 % au départ des passes adverses en profondeur ; tout non-porteur regarde le ballon (`match.py`, choix du cap) ; cône de ± 100°.
- **Décision** : défenseurs de la dernière ligne sans ballon, rôles de placement (ni presseur ni désigné sur ballon libre ou aérien), y compris pendant le vol d'une passe adverse : corps tourné depuis le ballon vers l'attaquant surveillé de max(0, θ − 90°) ; attaquant surveillé = désigné pour le marqueur, sinon l'adversaire de champ le plus proche à sa position perçue (mémoire) ; cap distinct passé au seul `movement.desired_facing` (`faces_run` garde le ballon) ; aucun attribut nouveau.
- **Justification** : métier du poste ; qualité par Vision, Anticipation, Agility et Marking déjà branchés ; règle continue, ballon toujours vu ; seuil de 90° = demi-plan avant, choix géométrique.
- **Alternatives** : bissectrice permanente (plus large que la cause, ralentit la montée sans gain) ; probabilité de posture par Marking ou Positioning (double comptage R1) ; Concentration (non branchée, `v2-collectif/21`) ; changer `look_at` (toucherait `faces_run`).
- **Risques** : ligne trop lucide (moins de face-à-face) ; montée plus lente de trois-quarts (`direction_speed_factor`), mesurée et non corrigée.
- **Critères d'arrêt** : un critère du contrat du `L53b` manqué, ou face-à-face en baisse de plus de 15 % : arrêt et retour au propriétaire, sans seconde version.
- **Niveau** : 3 (Fred), confiance moyenne
- **Statut** : validée par le propriétaire
- **Historique** :
  - 16/12/2026, Fred : proposition (posture pour tous, aucun attribut, rotation max(0, θ − 90°), cap distinct).
  - 16/12/2026, validée par le propriétaire : « validé ».

### DEC-066 — `L53b` : contrôle « attribut 99 contre 11 » rouge sur quatre paires préexistantes révélées par l'échantillon (validée par le propriétaire)
- **Date** : 16/12/2026
- **Ticket** : v2-realisme/L53b ; ticket ouvert : `L53b1` (diagnostic des quatre paires, mesure seule, avant la clôture du `L53b`)
- **Question** : comment traiter quatre paires R1 (Acceleration + Positioning, « se replacer » ; Acceleration + Teamwork et Pace + Teamwork, « se démarquer » ; Anticipation + Positioning, « tenir sa place » ; cible, un cas sur 640 chacune), confirmées sous le code de base `6e55164` et révélées par le changement d'échantillon du `L53b` ?
- **Contexte** : le `L53b` ne touche que le cap du corps ; rejeu des instants 110 et 479 identique au centimètre sous la base ; base verte sur son propre échantillon ; autres critères du `L53b` tenus. Même schéma que DEC-033 (`L134`).
- **Décision** : ticket de diagnostic `L53b1`, mesure seule, inséré avant la clôture du `L53b` (exception de la règle 2 : il bloque le ticket en cours) ; classement de chaque paire : défaut du rejeu (correction de méthode du test), même mécanisme (ligne « Paires déclarées » datée), double comptage (ticket correctif en fin de phase 1, avant le `L142`, acceptation provisoire datée limitée à `think.cible@<action>`), inexpliqué (propriétaire) ; puis contrôle complet vert et clôture du `L53b`.
- **Justification** : un garde-fou rouge pendant la phase 1 ne garde plus rien ; la préexistence prouve l'absence de lien avec le `L53b`, pas la légitimité de la paire ; DEC-033 : aucune déclaration ni acceptation sans classement.
- **Alternatives** : clore le `L53b` par dérogation, diagnostic en fin de phase (garde-fou rouge pour la phase) ; corriger dans le `L53b` (hors de sa cause) ; déclarer ou accepter sans diagnostic (DEC-033) ; changer d'échantillon (rustine).
- **Risques** : retard du `L53b` d'environ une demi-journée ; un défaut de méthode du test (consommation des flux dans le pas) qui demande une décision sur le test.
- **Garde-fous** : code du `L53b` figé ; chaque cas rattaché à un chemin fichier:ligne avec mutation par chemin ; aucune ligne de table sans décision datée.
- **Critères d'arrêt** : cas non rattaché à un chemin reproductible, double comptage confirmé, défaut du rejeu confirmé, diagnostic au-delà de 3 h : retour au propriétaire.
- **Niveau** : 3 (Fred) ; confiance élevée sur la conduite, faible sur les chemins
- **Statut** : validée par le propriétaire
- **Historique** :
  - 16/12/2026, proposée par Fred (option B).
  - 16/12/2026, validée par le propriétaire : « Option B ».

### DEC-067 — `L53b1` : correction de la méthode du contrôle « attribut 99 contre 11 » (tirages servis par joueur, contextes communs figés) (validée par le propriétaire)
- **Date** : 16/12/2026
- **Ticket** : v2-realisme/L53b1 ; ticket ouvert : `L53b2` (méthode du test, test seul, clôture normale, bloque le `L53b`)
- **Question** : comment corriger les deux défauts de méthode du test (M1 : décalage des flux par les tirages d'autres joueurs ; M2 : exemption du contexte partagé levée par une lecture directe sans effet sur la grandeur) sans liste blanche ni changement d'échantillon, en gardant la détection d'un vrai double comptage ?
- **Contexte** : les quatre paires du `L53b` sont classées (a) au `L53b1` ; flux servi par joueur : la cible revient exactement au profil 11 (Acceleration, Pace) ; chance de lecture de la ligne de passe figée : Anticipation n'a plus d'effet.
- **Décision** : dans `confirmed` seulement (cas candidats), rejeu sondé : tirages des 11 flux servis par joueur à partir du profil 11/11, notes des contextes contenant les deux attributs figées pour le joueur suivi ; classement « confirmé » (chacun agit seul), « conditionnel » (seul 99/99 agit, DEC-039), « écarté » (ni échec ni emploi d'une ligne déclarée) ; règle prudente : sonde inconcluante, paire gardée ; `effects` et `double_counts` inchangés ; cas négatifs N1 à N4 ; limite écrite au test : un attribut lu directement et par un contexte commun sur une même grandeur n'est plus signalé comme paire (double lecture d'un seul attribut, hors de la portée du test par paires, sujet d'un ticket éventuel « un attribut, deux chemins sur une même grandeur », créé le 16/12/2026 : `L158`, fin de phase 1, décision du propriétaire « Oui go »).
- **Justification** : un effet par simple décalage du hasard n'est pas un mécanisme ; une combinaison déclarée dans un contexte n'est pas un double comptage ; correctif ramené aux deux causes mesurées.
- **Alternatives** : flux par joueur dans le moteur (D-V13, tous les matchs et la porte 0 à rejouer) ; correction dans le `L53b1` (clôture ambiguë) ; drapeau direct limité au joueur suivi (insuffisant à l'instant 479) ; liste blanche ou changement de graines (rustine, DEC-033).
- **Risques** : une ligne de « Paires déclarées » cesse de servir (Pace + Positioning, « compenser », exposée) ; attribution des tirages par les cadres d'appel fragile.
- **Critères d'arrêt** : sur les graines 0 à 31 (PC), une des quatre paires encore confirmée, une autre paire non déclarée confirmée, une ligne déclarée qui ne sert plus, un cas négatif en défaut, une sonde inconcluante sur les quatre cas, ou un contrôle d'intégration au-delà de 26 min : retour au propriétaire, sans seconde version.
- **Niveau** : 3 (Fred) ; confiance moyenne
- **Statut** : validée par le propriétaire
- **Historique** :
  - 16/12/2026, proposée par Fred (option A).
  - 16/12/2026, validée par le propriétaire : « Option A ».

### DEC-068 — `L53c` : contrat de la mesure d'entrée (montées de ligne en vol, retards au-delà de Teamwork) (validée par le propriétaire)
- **Date** : 16/12/2026
- **Ticket** : v2-realisme/L53c (phase 1, lot L53, systémique)
- **Question** : comment mesurer, sans code moteur, les montées de la dernière ligne pendant le vol des passes adverses vers l'avant, avec quel seuil « marginal », et comment attribuer les retards au-delà de Teamwork (71,7 %, L53a M2) ?
- **Contexte** : L53a M1 (montées 34,6 % du mouvement en vol, toutes passes) et M2 ; réserve A1 du L53a acceptée par le propriétaire le 16/12/2026 (« j'accepte ») ; DEC-063 (bonds de perception du plafond non corrigés, repris par 03a) ; l'étiquette de la passe au départ porte l'intention (match.py:1435-1439), pas la géométrie ; le moteur montre au défenseur la ligne d'il y a line_lag_s (bloc.py:736-753).
- **Décision** : passes classées par l'avancée réelle du ballon pendant le vol (± BACKWARD_PASS_M = 3 m, latérales à part ; sensibilité à 0 m) ; métrique principale : part des passes vers l'avant où la ligne de référence monte d'au moins 1 m au-dessus de sa valeur au départ (IC 95 %), répartie par terme (ballon en contrôle, plafond : (i) changement d'attaquant, (ii) d'ancre, (iii) nouvelle perception, (iv) mouvement continu de l'attaquant) ; marginal si la borne haute de l'IC est sous 5 % : clos sans correction ; sinon correction seulement si (iv) est majoritaire (soumise à Fred avant le code), retour au propriétaire si (i)+(ii)+(iii) le sont (DEC-063) ; question 2 : transition, retard Teamwork exact (ligne vue par `_line_for`), poursuite, propre au joueur ; sonde hors moteur, moteur fec89be, graines 0 à 39, PC.
- **Justification** : le hors-jeu se juge au départ, une montée en vol sur une passe vers l'avant est fautive ; le classement par étiquette et le décompte line_lag_s × vitesse ne correspondent pas au moteur ; la répartition par cause évite de rouvrir DEC-063 par la bande.
- **Alternatives** : étiquette du moteur ; gain du receveur visé ; part du mouvement (dépend du pas de temps) ; vitesse de montée seule.
- **Risques** : seuil de 5 % sans repère réel ; bonds de perception (environ 8 % des vols, estimation) qui dominent la lecture.
- **Critères d'arrêt** : montée par le terme du ballon sur les passes vers l'avant ≥ 2 % des mètres de montée : sonde à corriger avant lecture ; non attribués > 10 % à la question 2 : inconcluant, retour au propriétaire ; bonds de DEC-063 ou cause « propre au joueur » majoritaires : niveau 3.
- **Niveau** : 2 (Fred), confiance moyenne ; soumis au propriétaire avant application
- **Statut** : validée par le propriétaire le 16/12/2026 : « Go »
- **Historique** :
  - 16/12/2026, proposée par Fred (niveau 2) ; validée par le propriétaire le 16/12/2026 : « Go ».

### DEC-069 — `L53c` : plafond de la dernière ligne tenu pendant le vol d'une passe adverse vers l'avant (validée par le propriétaire, sous conditions)
- **Date** : 16/12/2026
- **Ticket** : v2-realisme/L53c (phase 1, lot L53, systémique)
- **Question** : quelle correction de la hauteur de la dernière ligne pendant le vol d'une passe adverse vers l'avant, à la cause (iv) « mouvement continu de l'attaquant le plus avancé », sans couche nouvelle ni constante ?
- **Contexte** : mesure d'entrée (PC, fec89be, 40 matchs, `L53c-entree-40.log`) : montée ≥ 1 m dans 14,6 % [14,0 ; 15,3] des passes vers l'avant ; (iv) 72,6 % des mètres, (i)+(ii)+(iii) 21,0 % ; passes en retrait 51,2 % (ballon 63 %), juste ; Q2 poursuite 34,3 % dont 72 % par (iv) ; pression déjà tenue en vol (L51b, DEC-061).
- **Décision** : plafond mémorisé à chaque pas avec porteur adverse ; pendant le vol d'une passe adverse dont la vitesse du ballon, lue au premier pas du vol, a une composante strictement positive vers notre but : plafond = min(plafond mémorisé, plafond courant) (peut descendre, ne monte pas) ; relecture au contrôle ; sans valeur mémorisée : plafond courant ; terme du ballon et pression inchangés ; aucune constante, aucun attribut, aucune couche nouvelle (registre : L53c ajouté à l'entrée du L51b).
- **Justification** : le hors-jeu se juge au départ ; restreint à la cause mesurée (passes vers l'avant) ; même forme que la pression tenue du L51b ; le sens se lit sur le ballon perçu, pas sur l'intention du passeur.
- **Alternatives** : plafond tenu pour toute passe (coupe la montée juste sur retrait) ; receveur visé exclu du plafond (bonds (i), contraire à DEC-061) ; classement par avancée réelle ± 3 m (inconnue au départ) ; modulation par attribut (R1, Teamwork déjà dans line_lag_s).
- **Risques** : bonds (i)-(iii) montants masqués pendant ces vols (DEC-063 inchangée hors vol) ; saut de cible au contrôle (retournements) ; receveur plus libre entre les lignes ; hors-jeu en baisse.
- **Critères d'arrêt** : *remplacés par le contrat C1 à C8 pré-enregistré dans le ticket le 16/12/2026 (200 matchs appariés), seul appliqué* ; proposition initiale : sonde L53c-entree, 40 matchs appariés : passes vers l'avant montant ≥ 1 m, borne haute de l'IC 95 % ≥ 5 % ; passes en retrait hors 51,2 % ± 5 % relatif ; cas « poursuite » non divisés par deux ; série de 100 matchs (graines 0 à 99, PC) : retournements > 8,88, ligne 2 de la porte A en hausse significative (Holm), hors-jeu en baisse > 10 %, face-à-face hors ± 15 % ; un échec -> retour au propriétaire, sans seconde version.
- **Niveau** : 2 (Fred), confiance moyenne ; soumis au propriétaire avant application
- **Statut** : **retirée le 17/12/2026** (contrat manqué : C3, C6) ; validée par le propriétaire le 16/12/2026, sous conditions : « GO conditionnel — correction validée, code pas encore lancé tant que deux points ne sont pas écrits noir sur blanc » ; conditions : critère hors-jeu précisé (baisse relative, base chiffrée), définitions et bases écrites avant la série, garde de non-fuite sur les sauts de perception hors vol des passes vers l'avant, replacement au contrôle sans délai nouveau, un IC qui chevauche un seuil vaut échec, moteur figé pendant les mesures, DEC-063 non rouverte ; contrat pré-enregistré dans le ticket
- **Historique** :
  - 16/12/2026, proposée par Fred (niveau 2) ; validée sous conditions par le propriétaire (« GO conditionnel ») ; contrat pré-enregistré.
  - 17/12/2026, appliquée puis retirée : contrat manqué sur la sonde de 200 matchs appariés (C3 « poursuite » 1 176 -> 1 185, rapport 1,01 ; C6 hors-jeu − 8,5 %, IC [− 16,3 ; + 0,2] qui chevauche − 10 %) ; C1 tenu (14,4 % -> 0,3 %), C2, C4, C8 tenus ; pas de seconde version ; `L53c` clos sans correction (délégation du propriétaire du 17/12/2026 : « je valide automatiquement toutes tes recommandations et celles des experts »).

### DEC-070 — `L96` : rentrée du dernier joueur du côté faible bornée par sa course jusqu'à l'ailier opposé (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : v2-realisme/L96 (phase 1, systémique)
- **Question** : où et comment corriger la place du côté faible pour que le latéral opposé ne laisse plus l'ailier adverse seul : borne par l'adversaire dans la place du bloc (A), correction géométrique du coulissement seule (B), rôle défensif nouveau (C) ; la lecture du renversement (point 3 de la fiche) dans ce ticket ou à part ?
- **Contexte** : diagnostic (PC, 100 matchs, `L96-diagnostic-100.log`) : défense placée, ballon dans un couloir extérieur, ailier opposé à plus de 15 m de tout défenseur 71,1 %, latéral opposé à 5,0 m de l'axe (3,5 m ballon sur la touche) ; cause : translation du bloc (`BLOCK_SHIFT[1]`) et rentrée du côté opposé (`SLIDE_FAR_TUCK`) composées, la garde de l'axe de 1 m devenant la limite ; aucune lecture de l'ailier ; vol médian d'un changement de côté 1,9 s.
- **Décision** : option A, restreinte à la défense placée et au dernier joueur de la ligne du côté faible : dans `Bloc.reference`, après le coulissement, sa rentrée est bornée de sorte que son temps de course depuis sa place jusqu'à l'ailier opposé (position perçue, mémoire de perception comme au `08e`) ne dépasse pas le vol d'une passe partie du ballon vers cet ailier (partie déterministe du modèle de passe, aucun tirage) ; jamais poussé au-delà de sa place d'avant le coulissement ; temps de course : capacité (Pace, Acceleration, comme `defense.arrival_time_s`) ; Anticipation non lue ; erreur de Positioning appliquée ensuite, inchangée ; aucune couche nouvelle (comportement « revenir à sa place » du registre), aucune constante produit. Point 3 (lecture du renversement) sorti en ticket conditionnel `L160`, fin de phase 1.
- **Justification** : le latéral opposé réel se resserre mais reste à portée de son ailier pendant le vol d'un changement de côté ; la borne dépend de l'adversaire, du ballon et du joueur, pas d'une largeur fixe.
- **Alternatives** : B (une part ou une largeur sans repère réel : rustine) ; C (une couche de plus pour une place, pas un rôle) ; A avec le délai d'Anticipation dans la place (effet nouveau hors de son rayon : lire, pas se placer).
- **Risques** : l'axe perd un joueur de couverture ; Pace lu aussi par le retour d'urgence du même joueur (effet cumulé à relire par l'expert) ; vol calculé différent du 1,9 s mesuré.
- **Critères d'arrêt** : 100 matchs appariés, PC, graines 0 à 99, critères déclarés avant la série : C1, ailier opposé à plus de 15 m de tout défenseur en défense placée de 71,1 % à 30 % au plus (arrêt au-dessus de 45 %) ; C2, distance médiane au défenseur le plus proche de 17,9 m à 13 m au plus ; C3, compacité côté ballon (surface des cinq défenseurs les plus proches du ballon ; écart à l'axe des autres joueurs de la dernière ligne) dans ± 5 % ; témoins : receveur libre d'un changement de côté (16,7 %), buts, tirs, face-à-face (règle 4) ; un critère manqué : arrêt et retour au propriétaire, sans seconde version.
- **Niveau** : 3 (Fred), confiance moyenne
- **Statut** : **retirée le 17/12/2026** (contrat manqué : C1 53,1 %, C2 15,5 m) ; validée par le propriétaire le 17/12/2026 (Q1 « Oui, comme Fred », Q2 « Oui, ces critères », Q3 « Oui, ticket à part », Q4 « Oui, Pace et Acceleration » ; complément : « Plafond 30 m/s (Recommandé) »)
- **Historique** :
  - 17/12/2026, proposée par Fred (niveau 3) ; validée par le propriétaire (quatre réponses ci-dessus).
  - 17/12/2026, **complément** (prémisse du vol démentie avant le code) : le vol du modèle de passe au sol (`possession.pass_travel_s`, arrivée à 6 m/s) dure 3,9 s sur 50 m et rendrait la borne presque sans effet ; les 1,9 s du diagnostic étaient des passes d'environ 30 m (longueur réelle 24 m, receveur qui vient au ballon), pas des renversements d'une aile à l'autre. Fred (niveau 3) : la borne lit le vol d'un ballon frappé au plafond `possession.MAX_PASS_MPS` (30 m/s : 2,6 s sur 50 m, au sol, freinage du moteur) ; la lenteur du renversement du moteur est un défaut de l'attaque, rangé en phase 4 (`L161`). Repère lu : frappe de l'intérieur du pied d'un professionnel 23,5 m/s en moyenne (chapitre de biomécanique du tir) ; 30 m/s retenu comme vitesse maximale d'une frappe longue. **Validé par le propriétaire le 17/12/2026 : « Plafond 30 m/s (Recommandé) »**. Critère d'arrêt inchangé ; témoin ajouté : le receveur libre d'un changement de côté devrait baisser nettement ; s'il ne baisse pas, diagnostic avant tout réglage.
  - 17/12/2026, **retirée** : 100 matchs appariés (PC, graines 0 à 99) : gardien du côté faible 4,3 -> 14,9 m de l'axe, latéral opposé 5,0 -> 12,8 m mais à 20,0 m de l'ailier (écart surtout en longueur) ; C1 71,1 % -> 53,1 % [52,7 ; 53,5] (manqué, arrêt au-dessus de 45 %) ; C2 17,9 -> 15,5 m (manqué) ; C3 tenu (surface + 0,3 %, largeur de la ligne − 0,4 %) ; transition 14,2 % -> 18,3 % (manqué, DEC-071), en partie par un défaut d'écriture (ailier hors de portée : retour vers la place de formation, au-delà de l'ailier) ; témoins dans le bruit (buts − 0,16 [− 0,84 ; + 0,52], tirs − 0,1, face-à-face + 0,14) ; receveur libre d'un changement de côté 16,7 % -> 15,9 %. Fred (niveau 3) : seuil C1 posé sans vérifier la longueur (son erreur) ; recommande le retrait. Propriétaire : « (a) Retirer et clore (Recommandé) ». Code retiré, `L162` (diagnostic en longueur) créé en fin de phase 1.

### DEC-071 — `L96` : borne du côté faible dans les deux situations sans ballon (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : v2-realisme/L96 (phase 1, systémique)
- **Question** : la borne de DEC-070, restreinte à la défense placée, fait sauter la place de référence du gardien du côté faible de 9 à 12 m au passage de la transition défensive à la défense placée, contre le ticket 10m2 (`test_the_block_tightens_at_the_loss_and_hands_over_to_set_defence_without_a_jump`, saut < 2 m) : (a) borne dans les deux situations sans ballon ; (b) défense placée seule, test 10m2 revu ?
- **Décision** : (a) : la borne s'applique sans ballon (défense placée et transition défensive), même forme et même coulissement ; en transition, l'ailier opposé est peu large (13,4 m de l'axe, médiane du diagnostic) : la borne y joue rarement.
- **Justification** : un test qui échoue se corrige, il ne s'assouplit pas ; un saut de cible au changement de situation est le défaut que le 10m2 interdit.
- **Alternatives** : (b), rejetée.
- **Risques** : en transition, un peu moins de monde dans l'axe.
- **Critères d'arrêt** : C1 à C3 de DEC-070 inchangés ; test 10m2 passé sans modification ; en transition défensive, part où l'ailier opposé est à plus de 15 m de tout défenseur (14,2 %) qui ne monte pas (bande ± 5 %) ; buts dans la bande ; un critère manqué : arrêt et retour au propriétaire.
- **Niveau** : 2 (Fred) ; soumise avant application (restriction transitoire, DEC-020 : 1 sur 3)
- **Statut** : **retirée le 17/12/2026** avec DEC-070 (critère de transition manqué : 14,2 % -> 18,3 %) ; validée par le propriétaire le 17/12/2026 : « Oui, comme Fred (Recommandé) »
- **Historique** :
  - 17/12/2026, proposée par Fred (niveau 2) ; soumise et validée par le propriétaire.
  - 17/12/2026, retirée avec la correction du `L96` (décision du propriétaire : « (a) Retirer et clore (Recommandé) »).

### DEC-072 — `L96` : exception à la borne « Pace par le plus lent de la ligne » pour le gardien du côté faible ; paires déclarées (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : v2-realisme/L96 (phase 1, systémique)
- **Question** : la borne de DEC-070 lit la Pace individuelle du gardien du côté faible, contre la décision du propriétaire du 13/12/2026 (Q2 du `L138a`, ligne « Pace + Positioning » de la carte : « Pace n'agit que via le défenseur le plus lent de la ligne, jamais individuellement ») ; la Q4 du `L96` avait été acceptée sans ce rappel. Exception, ou vitesse de la ligne ? Et déclaration des paires révélées par le contrôle « attribut 99 contre 11 » (Acceleration + Positioning, « se replacer » ; Off the Ball + Pace, « se démarquer », ancre de l'appel lue sur la situation perçue).
- **Décision** : exception : la place du gardien du côté faible lit sa propre vitesse (Pace, Acceleration) ; la borne du 13/12 reste la règle pour la hauteur de la ligne et les autres places ; les deux paires sont déclarées dans la carte (lignes datées).
- **Justification** : la borne du 13/12 vise un comportement collectif (la ligne tient au rythme de son plus lent) ; le `L96` porte sur la portée d'un seul joueur jusqu'à son ailier, que décide sa propre vitesse. L'option « vitesse de la ligne » mêlerait une Pace commune et une Acceleration individuelle, et placerait un latéral lent comme un rapide.
- **Alternatives** : vitesse du plus lent de la dernière ligne (rejetée).
- **Risques** : un latéral rapide se resserre trop ; paire Off the Ball + Pace : l'ancre défensive d'un appel lancé sous une perception en retard (défaut existant, même cause que « Off the Ball + Teamwork »), signalé, non corrigé ici.
- **Critères d'arrêt** : ceux de DEC-070 et DEC-071 ; contrôle « attribut 99 contre 11 » vert avec les paires déclarées.
- **Niveau** : 3 (Fred), erreur de forme reconnue par Fred (Q4 posée sans rappel de la borne du 13/12)
- **Statut** : **retirée le 17/12/2026** avec DEC-070 (code retiré : exception et paires sans objet, carte des attributs inchangée ; la borne du 13/12 reste entière) ; validée par le propriétaire le 17/12/2026 : « Oui, exception (Recommandé) » ; « Déclarer les deux (Recommandé) »
- **Historique** :
  - 17/12/2026, proposée par Fred (niveau 3) après le signal du contrôle ; soumise en rappelant la décision du 13/12 ; validée.
  - 17/12/2026, retirée avec la correction du `L96`.

### DEC-073 — `L08b` : le style Pressing agit par un facteur de cote sur la seule décision « s'engager ou tenir sa place » ; ordre L08c, L08d, L08b (validée par le propriétaire, sous conditions)
- **Date** : 17/12/2026
- **Ticket** : v2-realisme/L08b (phase 1, lot L08b-d)
- **Question** : par quel mécanisme le style d'équipe Pressing (levier `pressing` de `consignes.py`, borné à 1 ± 0,15) agit-il sur le jeu sans être une rustine ni une valeur cible, et dans quel ordre traiter `L08b`, `L08c`, `L08d` ?
- **Décision** : le style change ce que le plan collectif demande, l'attribut décide si le joueur le fait et comment. Le levier multiplie la cote de la probabilité donnée par l'attribut (p' = p·L / (p·L + 1 − p)) sur la seule décision « s'engager ou tenir sa place » créée par `L08d` (accepter de quitter sa place pour suivre) et `L08c` (poursuivre le contre-pressing) ; une seule fonction, une seule couche ; avec Défensif, appliqué seulement dans la zone déclencheur (`PRESS_TRIGGERS`). Non touchés : choix du presseur (`_press_pool`, `_keep`), zones (`in_zone`, `ZONE_DEPTH_M`, `ZONE_WIDTH_M`, `ZONE_HOLD_MARGIN_M`), seuils « pressé / libre » de `bloc.py` (`PRESSED_M`, `FREE_M`, `PRESSURE_STEP_M`), intensité et repos du presseur (Work Rate), distance d'arrêt (Aggression), lecture de ligne (Anticipation), déclencheurs. Pas de hauteur de bloc liée au style (levier `block_height` non branché). Ordre : `L08c`, puis `L08d`, puis `L08b` (remplissage de `STYLE_LEVERS`, fonction de cote, filtre de zone, test anti-buff). Constantes produit : écart du style Pressing sur le levier `pressing` + 0,15 (plafond du budget des styles) ; facteur de cote L = levier (1,15 : 0,55 -> 0,58, 0,80 -> 0,82).
- **Justification** : brancher le levier sur des seuils physiques ou de perception poserait une valeur cible déguisée (rustine) ; le brancher sur la note d'un attribut casserait le test anti-buff et R1 ; le brancher aujourd'hui sur `FOLLOW_M`, `REST_DEFENDERS` ou `TRIGGER_S` le poserait sur des constantes que `L08c` et `L08d` suppriment. La ligne monte par la règle existante quand le porteur est plus souvent pressé.
- **Alternatives** : (A) multiplier seuils et marges (rejetée : marge déguisée) ; (B) déplacer la note effective d'un attribut (rejetée : buff, R1) ; (3) brancher maintenant sur les rayons et délais actuels (rejetée : travail refait) ; dose plus forte (L^k) à décider seulement d'après l'écart mesuré entre équipes Pressing et non Pressing, jamais pour viser un volume.
- **Risques** : écart faible à l'écran entre équipes Pressing et non Pressing (repère PPDA, environ 7 contre 13 à 16, connaissance générale non vérifiée) ; conditions de `L08c` et `L08d` pas encore écrites.
- **Critères d'arrêt** : 200 matchs appariés (graines 0 à 199, critères déclarés avant la série) : joueurs engagés par pressing d'équipe et récupérations dans le tiers adverse en hausse (IC95 hors de 0) pour les équipes Pressing ; équipes sans le style dans le bruit (± 5 %) ; buts et tirs en témoins (bande ± 5 %) ; test anti-buff tenu ; L = 1 identique au moteur sans style (mêmes empreintes). Échec : arrêt et retour au propriétaire, sans seconde version.
- **Point signalé** : `defense.PRESS_ZONE_MARGIN_S` = 1 s (choix du presseur) sans origine trouvée (ni attribut, ni repère réel, ni décision citée) : notée pour vérification, hors de ce lot, à ranger dans sa phase ; à ne pas multiplier par le style.
- **Niveau** : 3 (Fred)
- **Statut** : validée par le propriétaire le 17/12/2026 : « GO conditionnel. Ordre L08c → L08d → L08b ; dose 15 % budget styles sur la seule décision d’engagement ; pas de hauteur de bloc liée au style ; marge 1 s notée pour vérification. Aucun buff, aucun attribut nouveau. »
- **Historique** :
  - 17/12/2026, proposée par Fred (niveau 3) ; validée par le propriétaire sous conditions (aucun buff, aucun attribut nouveau).
  - 18/12/2026, hypothèse de la justification (« des constantes que `L08c` et `L08d` suppriment ») démentie pour `TRIGGER_S` par DEC-079 ; lecture tranchée par DEC-127 : le style se pose sur le tirage d'engagement existant, `L08b` n'attend pas de sortie par condition ; texte de la décision inchangé.

### DEC-074 — `L08c` : sortie du pressing d'équipe par la course « temps d'arrivée contre temps de vol du ballon », `TRIGGER_S` retiré (validée par le propriétaire, sous conditions)
- **Date** : 17/12/2026
- **Ticket** : v2-realisme/L08c (phase 1, lot L08b-d, systémique)
- **Question** : quelle condition remplace la durée fixe `defense.TRIGGER_S` = 5 s (validée le 02/11/2026, ticket v2-collectif/10), qui décide, avec quels attributs ?
- **Décision** : à chaque changement de porteur, chaque suiveur engagé (tirage Teamwork existant, un par épisode) garde son receveur s'il arrive à son point de marquage côté ballon (`arrival_time_s`, énergie incluse depuis le `L08a`) avant le ballon (`freinage.travel_time_s` à `possession.launch_speed_mps`) ; sinon il sort jusqu'au porteur suivant et reprend le repli ; l'épisode finit quand personne ne gagne sa course, ou à la récupération ; règle valable pour tous les pressings d'équipe (contre-pressing et déclencheurs : passe en retrait, réception en reculant, contrôle raté) ; aucun plafond de durée, aucune constante, aucun tirage ni attribut nouveau ; le délai de réaction d'Anticipation n'est pas ajouté (passe interne à la possession adverse, pas un changement de situation). Le style Pressing (`L08b`, DEC-073) multipliera la cote du seul tirage d'engagement, jamais la course. `FOLLOW_M` et `REST_DEFENDERS` restent au `L08d` ; l'engagement des attributions sans mémoire au `L149`.
- **Justification** : critère du football réel (le ballon échappe à la pression, les jambes lâchent) ; la règle des 5-6 s (Guardiola, Klopp) est une consigne d'entraînement, gardée comme repère de lecture ; la fatigue limite déjà par le temps d'arrivée.
- **Alternatives** : sortie collective synchronisée (rejetée) ; Teamwork retiré à chaque porteur (cumul, rejeté) ; seuil de densité adverse (rustine, rejeté) ; plafond de 5-6 s (constante, rejeté) ; délai de réaction d'Anticipation (hors de son cas, rejeté) ; règle limitée au contre-pressing (deux couches pour un comportement, rejetée).
- **Risques** : critère trop strict (sonde d'entrée) ; receveur supposé cible de la passe ; pressing prolongé si le porteur garde longtemps le ballon (pas de plafond).
- **Critères d'arrêt (conditions du propriétaire)** : sonde d'entrée sur 10 matchs avant le code, retour au propriétaire sans code si presque personne ne gagne sa course ; critère principal stratifié par poste et par fatigue (attaquants et milieux contre défenseurs ; le critère brut fin contre début de match est confondu par le `L08a`, défenseurs frais à 0,98), défenseurs en témoins ; arrêt sur comportement seulement (durée des épisodes, lâcher, courses gagnées) ; buts, tirs, face-à-face et récupérations rapides en témoins, jamais critère d'arrêt sur volume avant `L80`. Échec : arrêt et retour au propriétaire, sans seconde version.
- **Niveau** : 3 (Fred)
- **Statut** : validée par le propriétaire le 17/12/2026 : « GO conditionnel — règle de Fred adoptée, DEC-074. Conditions : · Sonde 10 matchs avant code ; si presque personne ne gagne sa course → retour, pas de code. · Critère principal stratifié par rôle/fatigue (attaquants vs défenseurs) : le critère brut fin vs début est confondu par L08a (défenseurs frais à 0,98). Les défenseurs restent témoins. · Buts, tirs, face-à-face, récupérations rapides : témoins/dashboard, pas critère d’arrêt sur volume avant L80. · Arrêt sur comportement : durée des épisodes, lâcher, courses gagnées ; pas de plafond 5 s, aucune constante ni attribut nouveau. · Style Pressing branché plus tard au L08b (DEC-073), pas ici. Fusion après porte 1. »
- **Historique** :
  - 17/12/2026, proposée par Fred (niveau 3), relue par la session principale (risque du pressing prolongé ajouté) ; validée sous conditions.

### DEC-075 — `L08c` : sonde d'entrée de DEC-074 ; course biaisée par `arrival_time_s` (départ arrêté) ; `L08c` suspendu, correction du temps d'arrivée d'abord (`L163`) (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : v2-realisme/L08c (phase 1, systémique) ; crée `v2-realisme/L163`
- **Question** : la condition de retour de DEC-074 (« presque personne ne gagne sa course ») est-elle atteinte, et que faire ?
- **Décision** : pas de code au `L08c`, suspendu sans être clos ; `TRIGGER_S` (5 s) gardé d'ici là. Ticket `L163` créé, « temps d'arrivée d'un joueur en mouvement ou déjà sur place » : diagnostic sans code (lecteurs de `defense.arrival_time_s`, écart à l'inversion exacte de `movement.distance_covered_m`), puis une seule grandeur (vitesse initiale vers le point, vitesse atteignable du `L08a`, τ d'Acceleration) ; rangé en phase 1 devant `L08c`, qu'il bloque (règle 2). Après lui, même sonde (`scripts/sonde_courses_pressing.py`, 10 matchs), lue par épisode et sur les receveurs déjà suivis ; les conditions de DEC-074 restent valables à la reprise.
- **Justification** : sonde d'entrée (10 matchs, PC, `.scratch/v2-realisme/mesures/L08c-sonde-entree-10.log`) : courses gagnées 8,8 % (n = 49 084), 15,1 % sur un receveur déjà suivi, mais 73,0 % seulement à 0-1 m de son point ; aucun gradient de fatigue (attaquants 12,3 % à moins de 0,90 de la pointe contre 11,2 % à 0,98 ou plus). `arrival_time_s` ajoute τ (1,0 à 1,5 s) même à distance nulle et pour un joueur lancé : portée accordée 2,2 m contre 5,0 m (départ arrêté, montée exacte du moteur) et 9,2 m (lancé à 5 m/s) sur un vol de 1,47 s. Le moteur a deux grandeurs pour un même fait (`arrival_time_s` sans élan, `movement.reach_in_m` sans énergie), chacune fausse d'un côté.
- **Alternatives** : coder maintenant (rejeté : joueurs placés qui lâchent à tort) ; `reach_in_m` dans la seule règle (seconde couche, sans fatigue, rejeté) ; clore `L08c` (rejeté) ; retrait ad hoc du τ ou marge (rustine, rejeté).
- **Risques** : gradient de fatigue faible même corrigé (environ 0,5 m sur 1,47 s à 0,90 de la pointe) : C1 stratifié de DEC-074 possiblement intenable, à trancher alors par le propriétaire, jamais par un réglage ; la correction touche le pressing, la couverture, le premier au ballon (`cerveau`) et la sortie du gardien (`gardien`).
- **Critères d'arrêt** : à la reprise du `L08c`, au moins 95 % de courses gagnées à 0-1 m de son point (contrôle de l'instrument, pas une cible de jeu) ; gradient de fatigue des attaquants et milieux lu avec son intervalle de confiance, défenseurs en témoins.
- **Niveau** : 3 (Fred)
- **Statut** : validée par le propriétaire le 17/12/2026 : « GO, pause du L08c et correction du temps d'arrivée d'abord »
- **Historique** :
  - 17/12/2026, proposée par Fred (niveau 3) après la sonde d'entrée ; validée.

### DEC-076 — `L163` : un seul calcul public du temps d'arrivée ; seuls la défense et le gardien y passent au `L163`, les autres lecteurs dans leur phase (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : v2-realisme/L163 (phase 1, systémique) ; crée `L164` (phase 2) et `L165` (phase 4)
- **Question** : l'inventaire de l'étape 1 trouve six estimations du temps pour atteindre un point ; les unifier toutes au `L163`, ou seulement celle de la défense ?
- **Décision** : une fonction publique de `v2engine/movement.py` (temps pour atteindre un point : élan vers le point, vitesse atteignable du `L08a`, montée en vitesse exacte par inversion de `distance_covered_m`, délai éventuel passé par l'appelant pendant lequel le joueur garde sa vitesse) ; l'inversion de `decision._time_to_cover_s` y est déplacée (sorties identiques pour la passe en profondeur). Au `L163`, seul `defense.arrival_time_s` et tous ses lecteurs passent dessus (pressing, titulaire, couverture, zone de surface, compensations, premier au ballon de `cerveau`, sortie du gardien), en une fois. Les autres lecteurs passent dessus dans leur phase : `L164` (phase 2 : interception et point de rencontre d'`anticipation.py`, ballon libre d'`occasion._arrival_s`) et `L165` (phase 4 : `movement.reach_in_m`, `decision.race_arrival_s`, `decision.arrival_s`). Le délai de réaction (Anticipation) reste une couche à part, ajoutée par l'appelant. `TOUCH_M` gardé (portée du contact, géométrie). Énergie pour tous, chacun avec son ticket. Aucune marge retouchée au `L163` ; rustines candidates notées pour leur phase : `defense.PRESS_ZONE_MARGIN_S` (1 s, déjà notée, DEC-073), `decision.DRIBBLE_MARGIN_S`, `decision.THROUGH_RACE_MARGIN_S` et `decision.REACTION_S` (0,3 s chacune, au `L165`) ; `gardien.RUSH_MARGIN_S` (Rushing Out) légitime dans son principe, calé sur l'ancien calcul : sorties du gardien en témoin. Point à vérifier au `L163` : la note d'Acceleration lue (`effective_rating` contre `state.acceleration` de `step`) ne doit pas compter la fatigue une seconde fois avec l'énergie.
- **Justification** : six changements de comportement dans une même série empêcheraient d'isoler la cause d'un échec de porte, toucheraient l'attaque avant son tour et dépasseraient 400 lignes ; corriger la seule défense sans fonction publique laisserait les six couches.
- **Alternatives** : unifier les six au `L163` (option B, rejetée) ; garder l'ancien calcul pour le gardien (seconde couche, rejeté).
- **Risques** : pressing nerveux (un temps qui dépend de la vitesse fait basculer le presseur d'un pas à l'autre) ; gardien plus timide face à un attaquant lancé ; groupe de presseurs rétréci par `PRESS_ZONE_MARGIN_S` (écarts de temps plus grands à courte distance) ; coût de calcul de l'inversion.
- **Critères d'arrêt** (100 matchs appariés, graines 0 à 99, PC, posés avant la série) : (a) sonde du `L08c` rejouée, au moins 95 % de courses gagnées à 0-1 m de son point (bandes 1-3 m et 3-5 m rapportées) ; (b) changements de presseur par minute de pressing au plus + 10 % ; (c) métriques de la porte 1 (`L142`) sans dégradation ; (d) durée d'un match au plus + 5 %. Témoins : sorties du gardien sur ballon libre, taille du groupe de presseurs, buts, tirs, face-à-face (bande ± 5 %). Échec : arrêt et retour au propriétaire, sans seconde version.
- **Niveau** : 3 (Fred)
- **Statut** : validée par le propriétaire le 17/12/2026 : « GO, calcul unique pour la défense et le gardien d'abord »
- **Historique** :
  - 17/12/2026, proposée par Fred (niveau 3) après l'inventaire de l'étape 1 du `L163` ; validée.

### DEC-077 — `L163` : contrôle « attribut 99 contre 11 » rouge ; Off the Ball + Pace déclarée par son chemin, scène rare pour Jumping Reach + Taille
- **Date** : 17/12/2026
- **Ticket** : v2-realisme/L163 (phase 1, systémique)
- **Question** : la paire non déclarée Off the Ball + Pace (« se démarquer », cible, 1 cas, graine 26, instant 19) et la ligne Jumping Reach + Taille désormais non employée viennent-elles du `L163` ?
- **Décision** : trace M1 avant toute déclaration ; résultat (a) : Pace n'agit que par la défense adverse (`defense.DefensiveRoles._leaves_uncovered`, defense.py:840, temps d'arrivée de l'attaquant), dont les marquages déplacent l'appel ; aucune lecture de Pace par le joueur ; chemin antérieur au `L163`. Paire déclarée dans la carte avec ce chemin. Jumping Reach + Taille : scène dédiée (DEC-037, centre de coup de pied arrêté), verte, rouge sous mutation (nouvelle mutation de la taille : médiane du poste).
- **Justification** : échantillon régénéré par le moteur testé ; `anticipation.receiving_point` non touché ; même paire révélée au `L96` par un autre changement.
- **Alternatives** : déclarer sans trace (rejeté) ; bloquer le `L163` jusqu'à une correction (rejeté : chemin antérieur, lecture légitime de la menace par l'adversaire) ; retirer la ligne Jumping Reach + Taille (rejeté : contredit la Q5 du `L138a`).
- **Risques** : un attaquant rapide qui ferait de meilleurs appels que son Off the Ball ne le justifie ; la trace montre que c'est l'adversaire qui s'adapte.
- **Constat en passant** : `anticipation.aerial_attack` rejette par un arrondi (4e-16 m) l'instant exact où le ballon repasse sous le plafond ; le point tombe sur la grille de 0,1 s (défaut existant, hors du `L163`, à ranger dans un ticket).
- **Niveau** : 3 (Fred)
- **Statut** : validée par le propriétaire
- **Historique** : 17/12/2026, proposée par Fred (niveau 3) ; propriétaire : « GO, lance la trace M1 et la scène M2 », puis « go pour déclarer ». **Rectifiée le 24/12/2026 par DEC-266** : la ligne Off the Ball + Pace est retirée (décalage de tirages, pas un mécanisme) ; la partie Jumping Reach + Taille reste valable.

### DEC-078 — `L08c` : sonde rejouée après le `L163` ; pas de gradient de fatigue sur les courses (C1 intenable) ; règle DEC-074 gardée, fatigue en témoin, diagnostic de l'engagement à part (`L168`) (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : v2-realisme/L08c (phase 1, systémique) ; crée `v2-realisme/L168`
- **Question** : C1 de DEC-074 (courses gagnées qui baissent avec la fatigue) étant intenable selon la sonde rejouée sur le moteur du `L163`, faut-il coder, reformuler C1 ou changer de piste ?
- **Décision** : règle DEC-074 codée telle quelle ; C1 devient un témoin (tableau fatigue × distance au point, attaquants et milieux, avec intervalles de confiance ; découpage par minute) ; critères d'arrêt : C2 (0 suiveur qui garde un receveur qu'il ne peut plus atteindre avant le ballon) et C3 (durées d'épisode ; plus de 5 % des contre-pressings au-delà de 10 s -> arrêt et retour au propriétaire) ; contrôle de l'instrument : au moins 95 % de courses gagnées à 0-1 m. Ticket de diagnostic `L168` (« l'engagement dans le pressing baisse-t-il avec la fatigue ? », sans code moteur) en fin de phase 1.
- **Justification** : sonde de 100 matchs (PC, `.scratch/v2-realisme/mesures/L163-sonde-apres2-100.*`) : courses gagnées 26,6 % (C0 tenu) ; à distance égale du point, aucun gradient de fatigue chez les attaquants et milieux (6-10 m : 35,6 % à moins de 0,90 de la pointe, 36,1 % à 0,98 ou plus) ; la sonde lit la même vitesse que `movement.time_to_reach_s` (`reachable_speed_mps`, énergie comprise), aucun artefact ; 2 à 12 % de vitesse en moins font 0,1 à 0,25 s contre des marges étalées sur plus de 2 s ; en vrai, le pressing baisse en fin de match surtout par l'engagement (efforts consentis), peu par la vitesse de pointe (connaissance générale, non vérifiée ici).
- **Alternatives** : coder avec C1 (échec connu, rejeté) ; engagement lu sur l'énergie dans le `L08c` (seconde lecture interdite par le ticket, constante, double comptage possible avec Work Rate et Stamina, rejeté ici, renvoyé au `L168`) ; suspendre (durée fixe sans attribut gardée, rejeté).
- **Risques** : épisodes longs sans plafond (C3) ; baisse réelle de l'engagement non modélisée tant que le `L168` n'est pas fait.
- **Critères d'arrêt** : C2 = 0 cas (test et sonde, 100 matchs, graines 0-99, PC) ; C3 : au plus 5 % des contre-pressings au-delà de 10 s (critère d'arrêt validé par le propriétaire, pas une constante du moteur) ; au moins 95 % de courses gagnées à 0-1 m. C2 ou C3 manqué : arrêt, sans seconde version.
- **Niveau** : 3 (Fred)
- **Statut** : validée par le propriétaire le 17/12/2026 : « GO B, fatigue en témoin, seuil 5 % validé »
- **Historique** :
  - 17/12/2026, proposée par Fred (niveau 3) après la sonde rejouée sur le moteur du `L163` ; validée.
  - 17/12/2026, C3 manqué à la série « après » : règle retirée, `L08c` clos sans correction (DEC-079).

### DEC-079 — `L08c` : C3 manqué ; règle DEC-074 retirée, `L08c` clos sans correction, diagnostic des contre-pressings longs (`L169`) (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : v2-realisme/L08c (phase 1, systémique) ; crée `v2-realisme/L169` (diagnostic sans code, fin de phase 1)
- **Question** : C3 étant manqué (critère d'arrêt de DEC-078), que faire de la règle DEC-074 et du ticket ?
- **Décision** : correction retirée sans seconde version (`v2engine/` et `tests/` identiques à `f654b23`, `TRIGGER_S` = 5 s gardé) ; `L08c` clos sans correction ; sonde `scripts/sonde_courses_pressing.py` gardée en lecture seule (mesure d'une règle future : durées sans plafond, 95e centile, part au-delà de 10 s, C2) ; ticket `L169`, diagnostic sans code moteur : cause de chaque contre-pressing de plus de 10 s (aucun receveur à moins de `FOLLOW_M` : l'épisode continuait ; épisode traversant un arrêt de jeu ou un ballon libre ; porteur qui garde le ballon), part de chaque cause avec IC, 100 matchs, graines 0-99, PC ; toute règle de sortie reprise ensuite passe par une nouvelle proposition de Fred et une décision du propriétaire, avec le cas « aucune course jouée » tranché par écrit ; leçon en section 9 de `docs/agents/revision-feuille-de-route.md`.
- **Justification** : 100 matchs appariés (PC, `.scratch/v2-realisme/mesures/L08c-sonde-apres-100.log`, `L08c-comparaison.log`) : C2 tenu (0 violation sur 88 720 marquages vérifiés) ; instrument 96,8 % à 0-1 m ; C3 manqué : 6,5 % [6,2 ; 6,9] des contre-pressings au-delà de 10 s (seuil 5 %), médiane des épisodes longs 26,2 s, 311 sans changement de porteur ; porte 1 : compacité autour du ballon 11,81 -> 12,50 m (+ 5,9 %), couverture du presseur 0,604 -> 0,568 (- 6,0 %), significatifs ; témoins : buts 5,78 -> 5,16, tirs par équipe 17,6 -> 15,85, face-à-face 3,55 -> 3,05, pressings suivis d'une récupération en 5 s 0,208 -> 0,170.
- **Alternatives** : suspendre (même effet, engage la même règle, rejeté) ; plafond de durée (rustine, deux couches, exclu par DEC-074, rejeté) ; fin d'épisode sans receveur proche codée sans diagnostic (seconde version interdite, cause non mesurée, rejeté) ; seuil de C3 relevé (critère déplacé après coup, rejeté).
- **Risques** : durée fixe de 5 s maintenue sans lecture d'attribut jusqu'à la nouvelle règle ; la cause peut se révéler unique et simple (coût : une série).
- **Critères d'arrêt** : retrait vérifié (diff vide de `v2engine/` et `tests/` contre `f654b23`) ; suite PC au compte attendu ; diagnostic : chaque épisode de plus de 10 s attribué à une cause, parts avec IC.
- **Niveau** : 3 (Fred)
- **Statut** : validée par le propriétaire le 17/12/2026 : « GO, retire la règle et clos le L08c »
- **Historique** :
  - 17/12/2026, proposée par Fred (niveau 3) après la série « après » du `L08c` ; validée.

### DEC-080 — Revue de la feuille de route (partie 1) : `L143` retiré, remplacé par le checkpoint de calibration par porte (CAL-01) (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : revue de la feuille de route du 17/12/2026, partie 1 (aucun code moteur) ; `v2-realisme/L143`
- **Question** : faut-il garder le diagnostic « d'où viennent les buts » (`L143`, phase 2, 3 h 55) ?
- **Décision** : `L143` retiré (statut « Retiré — décision du propriétaire du 17/12/2026, remplacé par le checkpoint de calibration par porte (CAL-01, partie 2) »), sorti du tableau et du total ; aucun lot ne l'attendait.
- **Justification** (du propriétaire) : doublon du `L110` (diagnostic des buts en transition, livré le 09/12) ; mesure de l'origine de chaque but sur un moteur non stabilisé (main 5,7, `L143` 6,44, `L51b` 6,3 buts par match) ; « un diagnostic sur un volume faux produit du faux ».
- **Alternatives** : le garder après la porte 1 (rejeté par le propriétaire).
- **Risques** : l'origine des buts n'est relue qu'aux checkpoints CAL-01 (partie 2).
- **Critères d'arrêt** : sans objet.
- **Niveau** : propriétaire
- **Statut** : validée par le propriétaire le 17/12/2026 : « L143 retiré le 17/12/2026, remplacé par CAL-01 (checkpoint de calibration par porte, à créer en partie 2). »
- **Historique** :
  - 17/12/2026, décision du propriétaire (revue de la feuille de route, partie 1) ; appliquée.

### DEC-081 — Revue de la feuille de route (partie 1) : `L158` retiré, reporté après calibration sous condition de volume stabilisé (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : revue de la feuille de route du 17/12/2026, partie 1 ; `v2-realisme/L158`
- **Question** : faut-il faire l'audit « un attribut, deux chemins sur une même grandeur » (`L158`, 4 h 30) avant la porte 1 ?
- **Décision** : `L158` retiré (statut « Retiré — décision du propriétaire du 17/12/2026, reporté après calibration sous condition de volume stabilisé »), sorti du tableau, du total et de la colonne « Attend » du `L142`.
- **Justification** (du propriétaire) : audit sur un moteur non calibré ni assemblé (staging) ; DEC-067 a déjà accepté l'angle mort (`L53b2`) ; le `L163` (temps d'arrivée commun) unifie déjà deux chemins.
- **Alternatives** : le garder en phase 1 (rejeté par le propriétaire).
- **Risques** : un double chemin non vu jusqu'à la reprise après calibration.
- **Critères d'arrêt** : reprise seulement après calibration et volumes stabilisés.
- **Niveau** : propriétaire
- **Statut** : validée par le propriétaire le 17/12/2026 : « Retiré — décision du propriétaire du 17/12/2026, reporté après calibration sous condition de volume stabilisé »
- **Historique** :
  - 17/12/2026, décision du propriétaire (revue de la feuille de route, partie 1) ; appliquée.

### DEC-082 — Revue de la feuille de route (partie 1) : seize lots reportés après la calibration (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : revue de la feuille de route du 17/12/2026, partie 1
- **Question** : quels lots ouverts n'ont pas leur place avant la calibration ?
- **Décision** : `L149`, `L150`, `L166`, `L72`, `L41`, `L49`, `L17c`, `L26`, `L77`, `L58`, `L16`, `L13`, `SJ09`, `SJ10`, `SJ11`, `SJ12` passent dans la section « Après la calibration » du tableau (heures inchangées, ligne « reporté après calibration — décision du 17/12/2026 », `L82` ajouté à leur colonne « Attend », vagues recalculées dans la section). Les lots d'avant la calibration ne les attendent plus : `L54` (sans `L149`, `L150`), `L142` (sans `L166`), `L78` (sans `L58`, attend `L73` seul), `L50` (sans `L49`), `L73` et `L75` (sans `L72`), `L81` et `L124` (sans `L49`). SJ05 à SJ08 restent avant la calibration. Le `L155`, cité dans la liste du propriétaire, n'est pas reporté : il est fusionné dans `L100a1` (DEC-085, section 1.5 de la même décision, et décompte des tickets de la section 1.9).
- **Justification** (du propriétaire) : diagnostics sans hypothèse actionnable (`L149`, `L150`, `L155`, `L166`), tickets de phase 4 sans effet sur les volumes de base, styles d'attaquants non prioritaires ; précédent `L118a` / `L118b` (« sous le seuil, pas de correctif »).
- **Alternatives** : les garder à leur phase (rejeté par le propriétaire).
- **Risques** : la porte 4 (`L144`) et la porte 5 (`L124`) se jouent sans la validation du jeu sans ballon (`L49`), du jeu aérien (`L58`) ni des styles (`L13`) ; la calibration hérite des défauts qu'ils auraient montrés.
- **Critères d'arrêt** : sans objet.
- **Niveau** : propriétaire
- **Statut** : validée par le propriétaire le 17/12/2026 : « Reportés après calibration le 17/12/2026 : L149, L150, L155, L166, L72, L41, L49, L17c, L26, L77, L58, L16, L13, SJ09–SJ12. Motif : diagnostic sans hypothèse actionnable, ou ticket sans impact sur les volumes de base, ou style attaquant non prioritaire. »
- **Historique** :
  - 17/12/2026, décision du propriétaire (revue de la feuille de route, partie 1) ; appliquée (`L155` fusionné, voir DEC-085).
  - 27/12/2026 : le `L58` seul est remis avant la calibration (DEC-307).

### DEC-083 — Revue de la feuille de route (partie 1) : un ticket par lot pour `L08b-d`, `L54`, `L59`, `L60`, `L62`, `L64` (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : revue de la feuille de route du 17/12/2026, partie 1
- **Question** : les lots à plusieurs tickets se clôturent-ils ticket par ticket ?
- **Décision** : un lot livré = un ticket. `L08b` et `L08d` fusionnés dans `.scratch/v2-realisme/issues/L08b-d-style-pressing-et-suiveurs-du-pressing.md` (critères des deux tickets repris ; deux séries appariées, une par changement de comportement du moteur, `L08d` puis `L08b` : ordre confirmé par le propriétaire, voir l'historique) ; estimation du lot portée à 3 h 50 (réponse du propriétaire, voir l'historique) ; `L54`, `L59`, `L60`, `L62` et `L64` avaient déjà un fichier de lot unique depuis le 04/12/2026 (révision de la feuille de route) : seule la colonne « Nb tickets » passe à 1. Estimations inchangées. `L100a1` à `L100d` restent distincts.
- **Justification** (du propriétaire) : 204 tickets pour 121 lots ; 40 min de clôture par sous-ticket fusionnable.
- **Alternatives** : garder un ticket par sous-ticket (rejeté par le propriétaire).
- **Risques** : sans objet pour la mesure : `L08b-d` garde deux séries appariées, une par changement de comportement du moteur (le « seul passage » d'abord prévu a été annulé par le propriétaire le 17/12/2026 : « L08b-d reste à deux séries appariées (L08b puis L08d), comme prévu au ticket initial. Annule la mention « un seul passage » dans DEC-083 et dans le ticket. »).
- **Critères d'arrêt** : sans objet.
- **Niveau** : propriétaire
- **Statut** : validée par le propriétaire le 17/12/2026 : « Fusion des tickets par lot le 17/12/2026 : L08b-d, L54, L59, L60, L62, L64. Un lot livré = un ticket. »
- **Historique** :
  - 17/12/2026, décision du propriétaire (revue de la feuille de route, partie 1) ; appliquée.
  - 17/12/2026, mesure en un seul passage annulée par le propriétaire (deux séries appariées).
  - 17/12/2026, réserves de l'expert à la clôture de la revue, soumises une par une : ordre des séries (A1), réponse du propriétaire « L08d puis L08b (Recommandé) » (l'ordre de DEC-073 prévaut sur « L08b puis L08d » de son message) ; estimation du lot (A2), réponse « 3 h 50 (Recommandé) » (au lieu de 1 h 10 au tableau ; total 385 h 35 -> 388 h 15).

### DEC-084 — Revue de la feuille de route (partie 1) : `L162` et `L160` fusionnés en `L162b` (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : revue de la feuille de route du 17/12/2026, partie 1 ; crée `v2-realisme/L162b`
- **Question** : garder séparés le diagnostic du côté faible en longueur (`L162`, 2 h 40) et la lecture du renversement qui en dépend (`L160`, 3 h 10) ?
- **Décision** : un lot `L162b` « Diagnostic côté faible en longueur + lecture du renversement (conditionnel au diagnostic) », 4 h ; critère d'arrêt : si le diagnostic ne produit pas de cause actionnable en 2 h de sonde, clôture en dette nommée et retrait de la partie correctif. `L160` n'est plus un lot ; `L162b` remplace `L162` et `L160` dans l'attente du `L142`. Fichier `.scratch/v2-realisme/issues/L162b-cote-faible-en-longueur-et-lecture-du-renversement.md`.
- **Justification** (du propriétaire) : `L160` est conditionnel aux conclusions du `L162` ; même sujet.
- **Alternatives** : deux lots (rejeté par le propriétaire).
- **Risques** : 2 h de sonde peuvent ne pas suffire à séparer longueur et largeur.
- **Critères d'arrêt** : 2 h de sonde au plus sans cause actionnable.
- **Niveau** : propriétaire
- **Statut** : validée par le propriétaire le 17/12/2026 : « Fusion L162 + L160 en L162b (4 h, critère d'arrêt : 2 h de sonde max) le 17/12/2026. »
- **Historique** :
  - 17/12/2026, décision du propriétaire (revue de la feuille de route, partie 1) ; appliquée.

### DEC-085 — Revue de la feuille de route (partie 1) : `L95` et `L97` fusionnés dans `L148` ; `L155` fusionné dans `L100a1` (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : revue de la feuille de route du 17/12/2026, partie 1 ; `v2-realisme/L148`, `L100a1`
- **Question** : trois lots (`L95`, `L97`, `L148`) portent la même question (décision du porteur sous pression) ; le constat du `L155` (gardien qui hésite) doit-il rester un ticket isolé ?
- **Décision** : `L148` = « Prudence du porteur selon coût de la perte, tous postes, incluant passes en retrait à contre-sens et centraux qui portent trop le ballon », 6 h (au lieu de 3 h 25 + 3 h 40 + 3 h 25 = 10 h 30), critères des `L95` et `L97` repris, marque « urgent » héritée et place du `L95` dans l'ordre de la phase 4 ; `L95` et `L97` ne sont plus des lots. `L100a1` reçoit le critère : « le gardien qui hésite au face-à-face (un pas puis retour, ~4/match) et le gardien en mouvement au tir font partie des issues mesurées ; si la cause est le défenseur qui entre et sort de la zone de gêne, la corriger dans le même lot » (estimation inchangée, 3 h 15) ; `L155` n'est plus un lot, `L106` ne l'attend plus.
- **Justification** (du propriétaire) : un diagnostic, un correctif ; éviter un ticket isolé pour le constat du `L155`.
- **Alternatives** : lots séparés (rejeté par le propriétaire).
- **Risques** : `L148` dépasse le seuil de 4 h (découpage à examiner au lancement, règle de `CLAUDE.md`).
- **Critères d'arrêt** : sans objet.
- **Niveau** : propriétaire
- **Statut** : validée par le propriétaire le 17/12/2026 : « L148 fusionné = « Prudence du porteur selon coût de la perte, tous postes, incluant passes en retrait à contre-sens et centraux qui portent trop le ballon ». Estimation : 6 h » ; « L100a1 : ajouter en critère d'acceptation « le gardien qui hésite au face-à-face (un pas puis retour, ~4/match) et le gardien en mouvement au tir font partie des issues mesurées ; si la cause est le défenseur qui entre et sort de la zone de gêne, la corriger dans le même lot ». Estimation inchangée (3:15). »
- **Historique** :
  - 17/12/2026, décision du propriétaire (revue de la feuille de route, partie 1) ; appliquée.

### DEC-086 — Revue de la feuille de route (partie 1) : porte 1 (`L142`) débloquée, attente réduite à `L08b-d`, `L44`, `L162b` (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : revue de la feuille de route du 17/12/2026, partie 1 ; `v2-realisme/L142`
- **Question** : quels lots la porte 1 attend-elle encore ?
- **Décision** : colonne « Attend » du `L142` = `L08b-d`, `L44`, `L162b` ; il n'attend plus `L158` (retiré), `L160` et `L162` (fusionnés en `L162b`), `L166` (reporté), ni `L168`. Le `L169` reste sur le chemin par `L08b-d`, qui l'attend. Critères du `L142` inchangés (compacité, alignement, coulissement, pressing suivi ; buts, tirs, face-à-face en témoins ; 100 matchs).
- **Justification** (du propriétaire) : lever le verrou circulaire `L142` ↔ `L162` / `L166`.
- **Alternatives** : sans objet.
- **Risques** : `L168` (diagnostic de l'engagement dans le pressing selon la fatigue, créé le 17/12/2026 au `L08c`, postérieur à la liste du propriétaire) restait en phase 1 sans que la porte l'attende : reporté après la calibration (DEC-089).
- **Critères d'arrêt** : sans objet.
- **Niveau** : propriétaire
- **Statut** : validée par le propriétaire le 17/12/2026 : « L142 débloqué le 17/12/2026 : dépendances réduites à [L08b-d, L44, L162b]. »
- **Historique** :
  - 17/12/2026, décision du propriétaire (revue de la feuille de route, partie 1) ; appliquée.

### DEC-087 — Revue de la feuille de route (partie 1) : branche `claude/v2-realisme-staging`, base de mesure unique (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : revue de la feuille de route du 17/12/2026, partie 1
- **Question** : sur quelle base mesurer les volumes avant de fixer le budget de la calibration (main 5,7, `L51b` 6,3, `L143` 6,44 buts par match) ?
- **Décision** : branche `claude/v2-realisme-staging` = main (`6b61a2b`) + `L51b`, `L53b`, `L53c`, `L159`, `L96`, `L163` ; ces branches étaient empilées l'une sur l'autre depuis main, sans conflit : staging est créée au sommet `928393f` (qui porte aussi `L51c`, `L53a`, `L53b1`, `L53b2` et `L08c`, tous sans code moteur ou clos sans correction ; `v2engine/` identique à `f654b23`). Mesure de 20 matchs, graines 1 à 20, sur main et sur staging, même machine (PC), même protocole (`bench_series`). Pas de fusion dans main avant la porte 1 verte, sur GO du propriétaire.
- **Justification** : 20 matchs, graines 1 à 20, PC (`.scratch/v2-realisme/mesures/staging-main-20.json`, `staging-staging-20.json`, `staging-comparaison-20.md`) : buts 6,0 (main) -> 5,1 (staging), tirs par équipe 18,4 -> 17,4, centres par équipe 3,7 -> 4,4, hors-jeu 3,5 -> 5,2 ; passes, fautes, corners, tacles proches ; direction seulement. Recoupement sur 100 matchs (graines 0 à 99) : main après le `L43b` 5,7 buts, série « avant » du `L08c` (moteur identique à staging) 5,8 buts. Staging n'est pas à 6,44 : la cible de calibration reste environ 5,7 -> 2,7. Actée par le propriétaire le 17/12/2026 : « C'est acté : la cible de calibration est 5,7 → 2,7 » (ligne ajoutée à `docs/SANITY_BAND.md`).
- **Alternatives** : sans objet.
- **Risques** : 20 matchs donnent une direction, pas une significativité.
- **Critères d'arrêt** : mesure produite avant toute décision de budget de calibration (partie 2).
- **Niveau** : propriétaire
- **Statut** : validée par le propriétaire le 17/12/2026 : « Branche staging créée le 17/12/2026 = main + L51b + L53b + L53c + L159 + L96 + L163. Mesure 20 matchs, comparatif main vs staging, avant décision de calibration. »
- **Historique** :
  - 17/12/2026, décision du propriétaire (revue de la feuille de route, partie 1) ; appliquée.
  - 18/12/2026, base de mesure corrigée : voir DEC-137 — main 5,7, staging 6,02 → cible 2,7 (entrée et citation du 17/12 inchangées).

### DEC-088 — Revue de la feuille de route (partie 1) : bande de sanity des volumes (`docs/SANITY_BAND.md`) (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : revue de la feuille de route du 17/12/2026, partie 1
- **Question** : quelles bornes de volume sont acceptables ?
- **Décision** : `docs/SANITY_BAND.md` (dix indicateurs, bande acceptable, repère réel, mesure de main après le `L43b`) ; garde-fou, pas critère de porte : il ne bloque ni `L142`, ni `L54`, ni `L106`, ni `L144`, ni `L124` ; lu à chaque checkpoint CAL-01 et à chaque mesure de branche ; un volume hors bande est nommé en dette. Note ajoutée en tête de la section « 1. Le match moyen » de l'onglet « Fait » ; les mesures de cet onglet restent brutes.
- **Justification** (du propriétaire) : aucun document n'écrivait les bornes acceptables.
- **Alternatives** : sans objet.
- **Risques** : sans objet (aucun blocage).
- **Critères d'arrêt** : sans objet.
- **Niveau** : propriétaire
- **Statut** : validée par le propriétaire le 17/12/2026 : « Bande de sanity créée le 17/12/2026 (docs/SANITY_BAND.md). Garde-fou, pas critère de porte. »
- **Historique** :
  - 17/12/2026, décision du propriétaire (revue de la feuille de route, partie 1) ; appliquée.

### DEC-089 — Revue de la feuille de route (partie 1) : `L168` reporté après la calibration (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : revue de la feuille de route du 17/12/2026, partie 1 ; `v2-realisme/L168`
- **Question** : le diagnostic « l'engagement dans le pressing baisse-t-il avec la fatigue ? » (`L168`, créé au `L08c`), que la porte 1 n'attend plus (DEC-086), reste-t-il en phase 1 ?
- **Décision** : `L168` passe dans la section « Après la calibration » du tableau (ligne « reporté après calibration », `L82` ajouté à sa colonne « Attend », heures inchangées : 2 h au tableau et au ticket ; le propriétaire citait 2 h 30, « à confirmer »). `L169` reste avant la calibration (`L08b-d` l'attend).
- **Justification** (du propriétaire) : diagnostic sans hypothèse actionnable, même famille que `L149`, `L150`, `L155`, `L166`.
- **Alternatives** : le garder en phase 1 (rejeté par le propriétaire).
- **Risques** : la fatigue reste un témoin du pressing jusqu'après la calibration (DEC-078).
- **Critères d'arrêt** : sans objet.
- **Niveau** : propriétaire
- **Statut** : validée par le propriétaire le 17/12/2026 : « L168 : oui, reporter après calibration. Diagnostic sans hypothèse actionnable, même famille que L149/L150/L155/L166. Reporte L168 après cal (2 h 30 estimées, à confirmer). L169 reste avant cal (L08b-d l'attend). Crée DEC-089. »
- **Historique** :
  - 17/12/2026, décision du propriétaire (revue de la feuille de route, partie 1) ; appliquée.

### DEC-090 — Revue de la feuille de route (partie 2) : CAL-01, checkpoint de calibration par porte (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : revue de la feuille de route du 17/12/2026, partie 2 (instruments de méthode, aucun code moteur)
- **Question** : comment voir la dérive des volumes avant la calibration terminale ?
- **Décision** : lot `methode/CAL-01` (3 h, « Outillage et méthode ») ; protocole `docs/CAL_01_PROTOCOLE.md` et gabarit `.scratch/v2-realisme/mesures/cal-XX-porte-ID.md` (Windows refuse `<` et `>` dans un nom de fichier) ; 20 matchs, graines 1 à 20, le jour de chaque porte (`L142`, `L54`, `L106`, `L144`), dix volumes de `docs/SANITY_BAND.md`, écart à la baseline staging du 17/12/2026 recopiée dans la bande, alerte à ± 15 % (dette avec lot d'origine), volume hors bande à ± 15 % ou moins : témoin (libellé `hors bande (témoin)` ajouté pour ce cas) ; jamais bloquant ; non lancé avant `L142`. Les portes n'attendent pas CAL-01 dans la colonne « Attend » (il ne bloque rien). les instruments sont créés comme lots ouverts, documents de protocole écrits, exécution plus tard lot par lot (réponse du propriétaire du 17/12/2026 : « Créer les instruments (Recommandé) »).
- **Justification** (du propriétaire) : 6 h de calibration terminale ne rattrapent pas 400 h construites à 5,7 buts quand la cible est 2,7 ; voir la dérive à chaque porte.
- **Alternatives** : sans objet
- **Risques** : 20 matchs donnent une direction, pas une significativité.
- **Critères d'arrêt** : sans objet
- **Niveau** : propriétaire
- **Statut** : validée par le propriétaire le 17/12/2026 : « CAL-01 créé le 17/12/2026 (3 h). Checkpoint de calibration par porte, 20 matchs graines 1–20, 10 volumes, rapport attaché à la porte, jamais bloquant. Seuil d'alerte ±15 % vs baseline. »
- **Historique** :
  - 17/12/2026, décision du propriétaire (revue de la feuille de route, partie 2) ; appliquée.
  - 17/12/2026, réserve A2 de l'expert (seuil de ± 15 % voisin du bruit de 20 matchs) acceptée par le propriétaire : « Colonne « bruit attendu » (Recommandé) » ; colonne d'information ajoutée au protocole et au gabarit, seuil inchangé.

### DEC-091 — Revue de la feuille de route (partie 2) : PER-01, couche perception formalisée (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : revue de la feuille de route du 17/12/2026, partie 2 (instruments de méthode, aucun code moteur)
- **Question** : que perçoit chaque joueur, avec quel délai, quelle précision, quel champ ?
- **Décision** : lot `methode/PER-01` (4 h) ; spécification `docs/PERCEPTION.md` (quatre sections et audit) ; sonde en lecture seule classant chaque variable lue par les comportements de défense collective en `perçu direct`, `perçu avec délai`, `variable d'équipe non perçue`, `omniscient` ; sortie `.scratch/v2-realisme/mesures/per-01-audit.md` ; aucun correctif. les instruments sont créés comme lots ouverts, documents de protocole écrits, exécution plus tard lot par lot (réponse du propriétaire du 17/12/2026 : « Créer les instruments (Recommandé) »).
- **Justification** (du propriétaire) : la perception est citée (`L53c`, `L51c`) sans être spécifiée ; sans elle, toute correction de ligne, de bloc ou de pressing est une rustine potentielle.
- **Alternatives** : sans objet
- **Risques** : l'audit peut révéler beaucoup de lectures omniscientes (charge de la partie 3).
- **Critères d'arrêt** : sans objet
- **Niveau** : propriétaire
- **Statut** : validée par le propriétaire le 17/12/2026 : « PER-01 créé le 17/12/2026 (4 h). Spec de perception + audit sonde des comportements défensifs. Aucun code moteur. Les correctifs déclenchés par l'audit viennent en Partie 3. »
- **Historique** :
  - 17/12/2026, décision du propriétaire (revue de la feuille de route, partie 2) ; appliquée.

### DEC-092 — Revue de la feuille de route (partie 2) : SCE-01, batterie de huit scénarios canoniques (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : revue de la feuille de route du 17/12/2026, partie 2 (instruments de méthode, aucun code moteur)
- **Question** : comment mesurer les scénarios de match (fin de match, score, infériorité numérique, coups de pied arrêtés) ?
- **Décision** : lot `methode/SCE-01` (5 h) ; `docs/SCE_01_SCENARIOS.md` : S1 à S8, 10 matchs chacun (graines 201 à 210) ; aucun runner d'état initial n'existe au 17/12/2026 (vérifié dans `scripts/`) : le lot l'écrit en outillage et s'arrête si l'injection demande du code moteur ; S1 non lancé, baseline au premier lancement du runner. S3 et S4 dépendent du jeu à dix (`L91`, après la calibration) ; S2 du gardien qui monte (`L78`). Libellé de S1 lu « l'équipe mène 1-0 à la 85e » (la description du propriétaire porte sur l'équipe qui mène). les instruments sont créés comme lots ouverts, documents de protocole écrits, exécution plus tard lot par lot (réponse du propriétaire du 17/12/2026 : « Créer les instruments (Recommandé) »).
- **Justification** (du propriétaire) : cible non négociable du propriétaire ; aucun lot ne la portait ; `L73` et `L78` en dépendent.
- **Alternatives** : sans objet
- **Risques** : une partie des scénarios mesure des comportements absents avant leurs lots (valeur nulle = baseline).
- **Critères d'arrêt** : arrêt du lot si le runner exige du code moteur.
- **Niveau** : propriétaire
- **Statut** : validée par le propriétaire le 17/12/2026 : « SCE-01 créé le 17/12/2026 (5 h). 8 scénarios canoniques × 10 matchs (graines 201–210). Runner d'injection d'état initial. Baseline S1 mesurée ; S2–S8 au prochain jalon. »
- **Historique** :
  - 17/12/2026, décision du propriétaire (revue de la feuille de route, partie 2) ; appliquée.

### DEC-093 — Revue de la feuille de route (partie 2) : VIS-01, grille de visionnage et cadence (validée par le propriétaire)
- **Cadence retirée le 24/12/2026 par DEC-259** (`VIS-02` à `VIS-06`) ; la grille reste.
- **Date** : 17/12/2026
- **Ticket** : revue de la feuille de route du 17/12/2026, partie 2 (instruments de méthode, aucun code moteur)
- **Question** : comment rendre le visionnage du propriétaire reproductible ?
- **Décision** : lot `methode/VIS-01` (5 h : grille 1 h, synthèse et suivi 4 h ; visionnage du propriétaire hors budget) ; `docs/GRILLE_VISIONNAGE.md` (neuf items a à i, vert / jaune / rouge, au plus deux tickets par visionnage, ni arbre ni sous-lot) ; créneaux `methode/VIS-02` à `VIS-07` (0 h), attachés à `L142`, `L54`, `L106`, `L144`, `L124`, `L82`. les instruments sont créés comme lots ouverts, documents de protocole écrits, exécution plus tard lot par lot (réponse du propriétaire du 17/12/2026 : « Créer les instruments (Recommandé) »).
- **Justification** (du propriétaire) : deux visionnages ont produit dix tickets urgents et l'arbre `L100` (environ 15 h) sur un diagnostic unique.
- **Alternatives** : sans objet
- **Risques** : un rouge au-delà de deux attend le créneau suivant.
- **Critères d'arrêt** : sans objet
- **Niveau** : propriétaire
- **Statut** : validée par le propriétaire le 17/12/2026 : « VIS-01 créé le 17/12/2026 (5 h). Grille de visionnage en 9 items, échelle vert/jaune/rouge, sortie : au plus 2 tickets par visionnage. Cadence 1 match / 20 lots, créneaux VIS-02 à VIS-07. »
- **Historique** :
  - 17/12/2026, décision du propriétaire (revue de la feuille de route, partie 2) ; appliquée.

### DEC-094 — Revue de la feuille de route (partie 2) : ATT-01, cibles d'effet visible par attribut (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : revue de la feuille de route du 17/12/2026, partie 2 (instruments de méthode, aucun code moteur)
- **Question** : un attribut branché se voit-il sur un match ?
- **Décision** : lot `methode/ATT-01` (3 h) ; `docs/ATTRIBUTS_VISIBLES.md` : attribut à 20 puis à 80, 5 matchs appariés (graines 301 à 305), candidat visible au-delà de 15 % d'écart, tableau des dix plus visibles à noter par le propriétaire au premier VIS-xx ; ligne de renvoi en tête de la section 3 de l'onglet « Fait ». Écart signalé : la décision parle de 44 attributs branchés, l'onglet « Fait » en compte 34 sur 52 ; le lot part de l'onglet. les instruments sont créés comme lots ouverts, documents de protocole écrits, exécution plus tard lot par lot (réponse du propriétaire du 17/12/2026 : « Créer les instruments (Recommandé) »).
- **Justification** (du propriétaire) : « branché » change un nombre, « visible » change ce qu'on voit ; la cible est le réalisme perçu.
- **Alternatives** : sans objet
- **Risques** : 5 matchs par valeur ne suffisent pas pour les attributs à effet rare.
- **Critères d'arrêt** : sans objet
- **Niveau** : propriétaire
- **Statut** : validée par le propriétaire le 17/12/2026 : « ATT-01 créé le 17/12/2026 (3 h). Audit de visibilité à l'œil des 44 attributs branchés (test ±20 pts, 5+5 matchs, graines 301–305). Les jaunes/rouges déclenchent des tickets en Partie 3 ou sont acceptés comme dettes. »
- **Historique** :
  - 17/12/2026, décision du propriétaire (revue de la feuille de route, partie 2) ; appliquée.

### DEC-095 — Revue de la feuille de route (partie 2) : CON-01, registre des constantes (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : revue de la feuille de route du 17/12/2026, partie 2 (instruments de méthode, aucun code moteur)
- **Question** : les constantes du moteur sont-elles des lois, des choix validés ou des rustines ?
- **Décision** : lot `methode/CON-01` (1 h, premier de la partie 2) ; `docs/REGISTRE_CONSTANTES.md` : valeur, emplacement, type (loi physique, constante authored, seuil de perception, constante de réglage, inconnu), justification, test d'ablation ; liste minimale de dix constantes ; question du 30 m/s écrite avec les deux lectures (clamp ou borne physique), soumise au propriétaire, non tranchée par le lot. les instruments sont créés comme lots ouverts, documents de protocole écrits, exécution plus tard lot par lot (réponse du propriétaire du 17/12/2026 : « Créer les instruments (Recommandé) »).
- **Justification** (du propriétaire) : une constante non nommée est une rustine qui s'ignore ; le registre des couches (`L137`) ne les nomme pas.
- **Alternatives** : sans objet
- **Risques** : sans objet
- **Critères d'arrêt** : sans objet
- **Niveau** : propriétaire
- **Statut** : validée par le propriétaire le 17/12/2026 : « CON-01 créé le 17/12/2026 (1 h). Registre des constantes : valeur, type, justification, test d'ablation. 30 m/s à trancher (clamp vs borne physique). »
- **Historique** :
  - 17/12/2026, décision du propriétaire (revue de la feuille de route, partie 2) ; appliquée.

### DEC-096 — Revue de la feuille de route (partie 2) : POOL-01, regroupement statistique sur staging (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : revue de la feuille de route du 17/12/2026, partie 2 (instruments de méthode, aucun code moteur)
- **Question** : les effets non significatifs de `L51b`, `L53b`, `L163` (face-à-face, buts) sont-ils réels ?
- **Décision** : lot `methode/POOL-01` (3 h, prérequis `L142`) ; `docs/POOL_01_PROTOCOLE.md` : 100 paires appariées par graine (1 à 100), machine seule, même nombre de processus des deux côtés, tests appariés, Benjamini-Hochberg à 5 % ; non lancé. Point signalé : la décision cite « main post-L43b graines 1–100 » ; la série post-`L43b` porte sur les graines 0 à 99 d'une révision antérieure à la phase 0, et après la fusion main égale staging : la référence appariée est la révision d'avant la fusion (`6b61a2b`), jouée en worktree. les instruments sont créés comme lots ouverts, documents de protocole écrits, exécution plus tard lot par lot (réponse du propriétaire du 17/12/2026 : « Créer les instruments (Recommandé) »).
- **Justification** (du propriétaire) : à 5,7 buts (écart-type ≈ 1,5), un effet de − 0,34 but demande environ 150 à 200 matchs appariés ; trois lectures de 100 matchs concluraient chacune « non significatif ».
- **Alternatives** : sans objet
- **Risques** : sans objet
- **Critères d'arrêt** : extension à 200 paires seulement sur décision du propriétaire, si un effet plausible dépasse 3 %.
- **Niveau** : propriétaire
- **Statut** : validée par le propriétaire le 17/12/2026 : « POOL-01 créé le 17/12/2026 (3 h). 100 paires staging vs main (graines 1–100), machine seule, BH 5 %. Extensible à 200 paires sur décision du propriétaire si effet plausible > 3 %. »
- **Historique** :
  - 17/12/2026, décision du propriétaire (revue de la feuille de route, partie 2) ; appliquée.
  - 17/12/2026, réserve A1 de l'expert (puissance : écart-type de la différence appariée ≈ 3,4 buts, environ 800 paires nécessaires, 17 % de puissance à 100 paires) acceptée par le propriétaire : « Accepter, trancher au lancement (Recommandé) » ; phrase de puissance corrigée dans le protocole, choix (environ 800 paires, face-à-face, ou intervalle sans verdict) soumis au propriétaire au lancement.

### DEC-097 — Revue de la feuille de route (partie 2) : SJ05 à SJ08 avant la calibration, SJ09 à SJ12 après (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : revue de la feuille de route du 17/12/2026, partie 2 (instruments de méthode, aucun code moteur)
- **Question** : où se rangent les styles de joueurs ?
- **Décision** : rien n'est déplacé : SJ05 à SJ08 (centraux, latéraux, milieux, ailiers) restent avant `L80` à `L82` ; SJ09 à SJ11 restent après la calibration (partie 1) ; SJ12 est retiré (DEC-098).
- **Justification** (du propriétaire) : ces quatre familles touchent chaque ballon et se voient au centre du cadre ; la calibration doit être cohérente avec elles.
- **Alternatives** : sans objet
- **Risques** : sans objet
- **Critères d'arrêt** : sans objet
- **Niveau** : propriétaire
- **Statut** : validée par le propriétaire le 17/12/2026 : « SJ05–SJ08 restent avant L80–L82 (déjà le cas). SJ09–SJ12 restent après (déjà fait en Partie 1). »
- **Historique** :
  - 17/12/2026, décision du propriétaire (revue de la feuille de route, partie 2) ; appliquée.

### DEC-098 — Revue de la feuille de route (partie 2) : huit lots retirés pour financer les instruments (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : revue de la feuille de route du 17/12/2026, partie 2 (instruments de méthode, aucun code moteur)
- **Question** : comment financer les 24 h des instruments ?
- **Décision** : `L92`, `L16`, `L79`, `L67`, `L13`, `L41`, `L26`, `SJ12` retirés (26 h 35 ; statut « Retiré — décision du propriétaire du 17/12/2026, remplacé par CAL-01 / VIS-01 / SCE-01 / ATT-01 », fichiers de lot mis à jour, onglet des livrés). Vérification des attentes : contrairement à la liste du propriétaire, `L79` était attendu par `L86`, `L87`, `L88` et `L89` (après la calibration) : retiré de leur colonne « Attend » ; aucun autre lot n'attendait les sept autres. Total suivi : 388 h 15 + 24 h − 26 h 35 = 385 h 40. Tickets : 196 en comptant un ticket par instrument, créneau et lot retiré, 191 à la colonne « Nb tickets », les lots retirés en comptant 13.
- **Justification** (du propriétaire) : les instruments remplacent les validations dispersées ; les validations d'après la calibration deviennent en partie redondantes.
- **Alternatives** : sans objet
- **Risques** : `L86` à `L89` (cartons, remplacements, VAR) se feront sans la règle commune du temps additionnel du `L79`.
- **Critères d'arrêt** : sans objet
- **Niveau** : propriétaire
- **Statut** : validée par le propriétaire le 17/12/2026 : « 8 tickets retirés le 17/12/2026 (26 h 35) : L92, L16, L79, L67, L13, L41, L26, SJ12. Motif : remplacés par CAL-01, VIS-01, SCE-01, ATT-01. Total net après Partie 2 : 385 h 40. »
- **Historique** :
  - 17/12/2026, décision du propriétaire (revue de la feuille de route, partie 2) ; appliquée.

### DEC-099 — Revue de la feuille de route (partie 3) : L62, L63, L64 avant la calibration (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : revue de la feuille de route du 17/12/2026, partie 3 (arbitrages, aucun code moteur)
- **Question** : où se rangent les coups de pied arrêtés authored ?
- **Décision** : `L62` (coup franc direct et touche longue, 3 h 20), `L63` (coup franc indirect et passe en retrait au gardien, 3 h 20) et `L64` (coup franc centré, penalty et validation des coups de pied arrêtés, 4 h 35) passent de « Après la calibration » à la phase 5, juste après `L61` et avant `L124` et `L80`. Attentes : `L62` = `L32`, `L59`, `L61` ; `L63` = `L61` (aucun prérequis moteur, passage après le groupe des coups de pied arrêtés) ; `L64` = `L59`, `L60`, `L61`, `L62`, `L63` (`L82` retiré des trois). Vagues de la phase 5 : `L62` et `L63` en vague 3, `L64` en vague 4 ; vagues d'« Après la calibration » recalculées (`L86` à `L91`, qui ne dépendent plus de `L64` dans leur phase). `L86` garde `L64` et `L82` : inchangé. Fichiers de lot : `Blocked by` complétés (`L61`), statut et test de légitimité (`docs/AUTHORED_RULES.md`) ajoutés.
- **Justification** (du propriétaire) : les coups de pied arrêtés authored produisent des buts ; calibrer les volumes puis ajouter 11 h 20 de coups de pied arrêtés qui produisent des buts serait absurde.
- **Alternatives** : sans objet
- **Risques** : la phase 5 s'allonge de 11 h 20 avant la calibration.
- **Critères d'arrêt** : sans objet
- **Niveau** : propriétaire
- **Statut** : validée par le propriétaire le 17/12/2026 : « L62, L63, L64 déplacés avant L124/L80 le 17/12/2026. Motif : les CPA authored produisent des buts ; ils doivent être calibrés avec les volumes, pas après. »
- **Historique** :
  - 17/12/2026, décision du propriétaire (revue de la feuille de route, partie 3) ; appliquée.

### DEC-100 — Revue de la feuille de route (partie 3) : règles des séquences authored (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : revue de la feuille de route du 17/12/2026, partie 3 (arbitrages, aucun code moteur)
- **Question** : à quelles conditions une séquence authored est-elle acceptable ?
- **Décision** : `docs/AUTHORED_RULES.md` (lot `methode/AUTHORED-RULES`, 2 h, « Outillage et méthode », juste après `CON-01`) : trois catégories (loi générale, constante physique, séquence authored), test de légitimité (type, signature et borne si authored, référence si constante, ablation, contradiction), grille des quatre cas nommés, règle de commit (référence de la DEC et de la section du test obligatoire, refus au contrôle qualité sinon). Le 30 m/s y est rattaché à la constante vivante `possession.MAX_PASS_MPS` (DEC-070, citée par la décision, est retirée).
- **Justification** (du propriétaire) : le propriétaire accepte les séquences authored si elles sont intelligentes, bornées, étiquetées et sans incohérence avec les lois générales ; la condition doit devenir une règle lisible, pas un accord oral, pour qu'une rustine ne passe pas déguisée.
- **Alternatives** : sans objet
- **Risques** : frontière entre authored et rustine à éprouver sur les premiers cas.
- **Critères d'arrêt** : sans objet
- **Niveau** : propriétaire
- **Statut** : validée par le propriétaire le 17/12/2026 : « `docs/AUTHORED_RULES.md` créé le 17/12/2026 (2 h). Trois catégories (loi / constante physique / authored), test d'ablation, grille des 4 cas nommés. Règle de commit : référence DEC obligatoire pour tout authored ou constante. »
- **Historique** :
  - 17/12/2026, décision du propriétaire (revue de la feuille de route, partie 3) ; appliquée.

### DEC-101 — Revue de la feuille de route (partie 3) : L157 découpé au lancement (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : revue de la feuille de route du 17/12/2026, partie 3 (arbitrages, aucun code moteur)
- **Question** : comment éviter qu'un lot mixte diagnostic et correctif dérive ?
- **Décision** : `L157` (6 h 15) est déclaré découpé à son lancement en `L157a` (diagnostic, 2 h ; arrêt si les passes jouées dans une ligne fermée pendant un pivot sont moins de 10 % des passes sous pression : clôture en dette, sans `L157b`) et `L157b` (correctif, 4 h 15, clés de jugement continues : Vision, Decisions, Composure, Passing ; conditionnel). Aucun des deux n'est créé maintenant ; le tableau garde `L157` à 6 h 15 et un ticket ; mention et hypothèse actionnable ajoutées au fichier de lot.
- **Justification** (du propriétaire) : le précédent `L143` / `L158` montre que les lots mixtes diagnostic et correctif dérivent : deux livrables, deux issues possibles.
- **Alternatives** : sans objet
- **Risques** : sans objet
- **Critères d'arrêt** : `L157a` : moins de 10 % des passes sous pression → dette, pas de `L157b`.
- **Niveau** : propriétaire
- **Statut** : validée par le propriétaire le 17/12/2026 : « L157 découpé en L157a (2 h, diagnostic, critère d'arrêt à 10 % des passes sous pression) et L157b (4 h 15, correctif conditionnel). Total inchangé 6 h 15. »
- **Historique** :
  - 17/12/2026, décision du propriétaire (revue de la feuille de route, partie 3) ; appliquée.

### DEC-102 — Revue de la feuille de route (partie 3) : registre des dettes nommées (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : revue de la feuille de route du 17/12/2026, partie 3 (arbitrages, aucun code moteur)
- **Question** : où nommer une dette pour que CAL-01 ne la réinvente pas à chaque porte ?
- **Décision** : `docs/DETTES.md` (lot `methode/DETTES`, 2 h, « Outillage et méthode ») : identifiant, description, origine, mesure, cible et bande, lot porteur, statut, seuil CAL-01 ; quinze dettes D-01 à D-15. Écarts relevés en lisant les sources : D-09 (coulissement) vaut 0,25 contre 0,39 dans `docs/agents/portes.md` (dette n° 2), le brief citait 0,19 ; le tableau des dettes de `portes.md` (numéros 1 à 21) reste celui des portes, le registre y renvoie, et `docs/CAL_01_PROTOCOLE.md` (inchangé, sur décision) cite encore `portes.md` : un CAL-01 inscrit la dette dans les deux quand elle touche une métrique de porte.
- **Justification** (du propriétaire) : les dettes sont éparpillées ; les dettes n° 10 et 11 sont renvoyées à `L80` à `L82` ; un registre unique nommé, avec lot porteur et seuil, est la seule façon pour CAL-01 de nommer une dette sans la réinventer.
- **Alternatives** : sans objet
- **Risques** : deux tableaux de dettes à tenir en cohérence (rapprochement à faire par le lot DETTES).
- **Critères d'arrêt** : sans objet
- **Niveau** : propriétaire
- **Statut** : validée par le propriétaire le 17/12/2026 : « `docs/DETTES.md` créé le 17/12/2026 (2 h). 15 dettes nommées, lot porteur, seuil CAL-01. Toute dette hors bande à un CAL-01 est ajoutée au tableau. »
- **Historique** :
  - 17/12/2026, décision du propriétaire (revue de la feuille de route, partie 3) ; appliquée.

### DEC-103 — Revue de la feuille de route (partie 3) : 30 m/s tranché à CON-01 (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : revue de la feuille de route du 17/12/2026, partie 3 (arbitrages, aucun code moteur)
- **Question** : le 30 m/s est-il une borne physique ou un plafond posé sur la passe ?
- **Décision** : pas de décision maintenant : `CON-01` lit le code (lecture seule) et écrit les deux lectures dans `docs/REGISTRE_CONSTANTES.md` ; le propriétaire tranche au retour. Plafond sur la vitesse de passe → rustine, retrait et mesure de la conséquence (loi générale : énergie de la frappe, pas un plafond sur le ballon en vol). Borne physique → constante physique inscrite, pas de retrait. Constante concernée : `possession.MAX_PASS_MPS` (passes, tirs, frappe du gardien).
- **Justification** (du propriétaire) : trancher avec le code lu, pas avant.
- **Alternatives** : sans objet
- **Risques** : un retrait changerait passes, tirs et frappes du gardien en même temps.
- **Critères d'arrêt** : sans objet
- **Niveau** : propriétaire
- **Statut** : validée par le propriétaire le 17/12/2026 : « trancher à CON-01. Ne pas décider maintenant. […] Si clamp sur vitesse de passe : c'est une rustine, retirer et mesurer la conséquence (loi générale = énergie cinétique de la frappe, pas un plafond sur le ballon en vol). Si borne physique : l'inscrire comme constante physique, pas de retrait. »
- **Historique** :
  - 17/12/2026, décision du propriétaire (revue de la feuille de route, partie 3) ; appliquée.

### DEC-104 — Revue de la feuille de route (partie 3) : 90° du L53b (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : revue de la feuille de route du 17/12/2026, partie 3 (arbitrages, aucun code moteur)
- **Question** : la posture de trois-quarts du `L53b` est-elle une loi continue ou un seuil ?
- **Décision** : acceptée comme authored si l'orientation du défenseur de la dernière ligne est un mélange continu (poids fonction de la position relative, sans `if angle >= 90`), refusée si seuil. Vérification en lecture seule dans le passage de `CON-01`. Seuil → ticket « Continuité de la loi : posture de trois-quarts » (type authored, attribut qui branche, test d'ablation), à la discrétion du propriétaire à la lecture du rapport. Continu → `L53b` clos définitivement et réserve retirée.
- **Justification** (du propriétaire) : authored acceptable seulement si continu.
- **Alternatives** : sans objet
- **Risques** : sans objet
- **Critères d'arrêt** : sans objet
- **Niveau** : propriétaire
- **Statut** : validée par le propriétaire le 17/12/2026 : « accepté comme authored si continu, refusé si seuil. »
- **Historique** :
  - 17/12/2026, décision du propriétaire (revue de la feuille de route, partie 3) ; appliquée.

### DEC-105 — Revue de la feuille de route (partie 3) : 1 m de l'axe du L96 (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : revue de la feuille de route du 17/12/2026, partie 3 (arbitrages, aucun code moteur)
- **Question** : le côté faible peut-il revenir près de l'axe ?
- **Décision** : retour uniquement en biais doux dans le score de placement (poids fonction de la distance à l'axe), jamais en position forcée ; retrait du `L96` confirmé ; aucun ticket tant que `PER-01` n'a pas rendu son audit.
- **Justification** (du propriétaire) : une position forcée est une rustine ; un biais continu est acceptable.
- **Alternatives** : sans objet
- **Risques** : sans objet
- **Critères d'arrêt** : sans objet
- **Niveau** : propriétaire
- **Statut** : validée par le propriétaire le 17/12/2026 : « retour uniquement en biais doux dans le score de placement (poids fonction de la distance à l'axe), jamais en position forcée. Le retrait du L96 est confirmé. Pas de ticket tant que PER-01 n'a pas produit son audit. »
- **Historique** :
  - 17/12/2026, décision du propriétaire (revue de la feuille de route, partie 3) ; appliquée.

### DEC-106 — Revue de la feuille de route (partie 3) : 5 m du piège du hors-jeu (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : revue de la feuille de route du 17/12/2026, partie 3 (arbitrages, aucun code moteur)
- **Question** : le piège du hors-jeu se déclenche-t-il par un seuil ?
- **Décision** : accepté comme authored si la décision de monter est une fonction continue de la distance entre la ligne et l'attaquant ; vérification en lecture seule dans le passage de `CON-01` qu'il n'y a pas de seuil binaire. Seuil → ticket « Continuité de la loi : piège du hors-jeu » (même mécanisme que DEC-104). Continu → clos.
- **Justification** (du propriétaire) : un seuil binaire (« attaquant à moins de 5 m alors piège ») est une rustine.
- **Alternatives** : sans objet
- **Risques** : sans objet
- **Critères d'arrêt** : sans objet
- **Niveau** : propriétaire
- **Statut** : validée par le propriétaire le 17/12/2026 : « accepté comme authored si fonction continue de la distance ligne/attaquant. »
- **Historique** :
  - 17/12/2026, décision du propriétaire (revue de la feuille de route, partie 3) ; appliquée.

### DEC-107 — Revue de la feuille de route (partie 3) : enchaînement confirmé (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : revue de la feuille de route du 17/12/2026, partie 3 (arbitrages, aucun code moteur)
- **Question** : dans quel ordre attaquer la suite sans redemander ?
- **Décision** : `docs/NEXT_ACTIONS.md` : CON-01, CAL-01 (protocole ; exécution à `L142`), PER-01, ATT-01, SCE-01, VIS-01 ; puis `L08b-d` (`L08d` puis `L08b`), `L44`, `L162b`, `L142` ; puis POOL-01, CAL-01 exécuté, VIS-02, `L54` ; `L62` à `L64` avant `L124` et `L80` ; SJ05 à SJ08 avant la calibration. Écart relevé : au tableau, `L08b-d` attend `L169` (diagnostic des contre-pressings longs, 2 h, phase 1, DEC-086) : `L169` passe avant `L08b-d` ; il est noté dans le document. L'ordre « `L08d` puis `L08b` » vient de DEC-073 et DEC-083.
- **Justification** (du propriétaire) : figer les prochains livrables pour enchaîner sans redemander.
- **Alternatives** : sans objet
- **Risques** : sans objet
- **Critères d'arrêt** : sans objet
- **Niveau** : propriétaire
- **Statut** : validée par le propriétaire le 17/12/2026 : « Enchaînement confirmé le 17/12/2026 : instruments → phase 1 (L08b-d, L44, L162b) → porte 1 (L142) → POOL-01 + CAL-01 + VIS-02 → phase 2. CPA avant L124/L80. »
- **Historique** :
  - 17/12/2026, décision du propriétaire (revue de la feuille de route, partie 3) ; appliquée.

### DEC-108 — Revue de la feuille de route (partie 3) : règle du juste-à-temps (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : revue de la feuille de route du 17/12/2026, partie 3 (arbitrages, aucun code moteur)
- **Question** : comment arrêter la boucle clôture sans correction → diagnostic → ticket conditionnel ?
- **Décision** : trois règles ajoutées à la section « Méthode » de `CLAUDE.md` : (1) aucun ticket créé à la clôture d'un ticket sans correction ; la question ouverte devient une dette nommée de `docs/DETTES.md` avec son lot porteur, le ticket ne se crée qu'à la reprise ; (2) au plus deux tickets conditionnels actifs par lot porteur ; (3) un diagnostic sans hypothèse actionnable écrite avant le lancement est refusé au contrôle qualité (suite écrite pour un résultat négatif, positif, ambigu). Vérification des lots de la partie 3 : hypothèse actionnable ajoutée en tête de `L157` (avec le découpage) et de `L162b` ; `L142` (porte) renvoie à son contrat ; `L62` à `L64` (correctifs) reçoivent le test de légitimité. Aucun autre ticket retiré. La règle 2 du `L136` (ticket créé en cours de route ajouté à sa phase) s'applique désormais aux seuls tickets créés à la reprise.
- **Justification** (du propriétaire) : environ 40 h de diagnostics créés par des clôtures sans correction ; la boucle s'auto-alimente ; précédent `L118a` / `L118b` : diagnostic sans hypothèse, 6 h perdues.
- **Alternatives** : sans objet
- **Risques** : une question ouverte peut rester longtemps en dette avant sa reprise.
- **Critères d'arrêt** : sans objet
- **Niveau** : propriétaire
- **Statut** : validée par le propriétaire le 17/12/2026 : « Règle du juste-à-temps le 17/12/2026 : aucun ticket créé à la clôture sans correction (dette nommée à la place) ; plafond 2 tickets conditionnels actifs par lot porteur ; refus QC si un diagnostic n'a pas d'hypothèse actionnable écrite avant lancement. »
- **Historique** :
  - 17/12/2026, décision du propriétaire (revue de la feuille de route, partie 3) ; appliquée.

### DEC-109 — Après la revue de la feuille de route : leviers par volume de CAL-01 (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : suite de la revue de la feuille de route du 17/12/2026 (après la partie 3 ; aucun code moteur)
- **Question** : que faire d'un volume encore hors bande après la calibration ?
- **Décision** : lot `methode/CAL-01-LEVIERS` (2 h, « Outillage et méthode », à faire avant le premier CAL-01) ; annexe « Leviers par volume » ajoutée à `docs/CAL_01_PROTOCOLE.md` (section 7) : buts → `L39`, `L70`, `L148`, `L157` ; centres → `L39` ; corners → `L39`, `L60`, `L61` ; les sept autres volumes à compléter par le lot ; un volume hors bande après `L80` à `L82` signale un levier manquant et donne un ticket de comportement, pas de calibration. Un levier lit son volume en témoin, jamais comme cible avant `L80`.
- **Justification** (du propriétaire) : si un volume reste hors bande après la calibration, ce n'est pas un raté de calibration mais un levier qui manque.
- **Alternatives** : sans objet
- **Risques** : sans objet
- **Critères d'arrêt** : sans objet
- **Niveau** : propriétaire
- **Statut** : validée par le propriétaire le 17/12/2026 : recommandation « CAL-01 levier (2 h) : dans le protocole, lister les comportements candidats-leviers par volume hors bande (buts → L39, L70, L148, L157 ; centres → L39 ; corners → L39 + L60/L61). Si un volume reste hors bande après L80–L82, ce n'est pas un raté de calibration, c'est un signal « le levier manque » → ticket comportement, pas ticket calibration. », puis « Appliquer les trois. Réserve : 25 h. (Marge plus réaliste pour 6 visionnages ; ligne non dépensée sans GO, donc coût nul tant qu'inactive.) CAL-01 : laisser tel quel avec la note. »
- **Historique** :
  - 17/12/2026, décision du propriétaire ; appliquée. Même jour, corrections du tableau demandées par le propriétaire (hors DEC) : porte 5 (`L124`) pour `L62`, `L63`, `L64` ; `L124` attend `L144` et non `L122` ; `E01` non démarrable ; `AUTHORED-RULES` attend `CON-01` (fiche mise à jour) ; `CAL-01` garde « démarrable » avec la note « protocole : lancer le jour de la porte ».

### DEC-110 — Après la revue de la feuille de route : VIS-07 en porte dure (validée par le propriétaire)
- **Remplacée le 24/12/2026 par DEC-259** (formulation de la porte dure).
- **Date** : 17/12/2026
- **Ticket** : suite de la revue de la feuille de route du 17/12/2026 (après la partie 3 ; aucun code moteur)
- **Question** : la calibration peut-elle être déclarée verte sans l'œil du propriétaire ?
- **Décision** : VIS-07 devient une porte dure : deux matchs complets sur le moteur calibré (candidat de `L82`), grille de `docs/GRILLE_VISIONNAGE.md` signée par le propriétaire ; sans elle, la calibration n'est pas déclarée verte et `L82` ne se clôt pas (fiche de `L82` et de VIS-07 mises à jour) ; les 32 lots « Après la calibration » attendent VIS-07 au tableau (colonne « Attend » ; leurs fiches gardent `L82`, la règle est portée par VIS-07, `L82` et le tableau). VIS-07 attend le candidat de `L82`, pas sa clôture (pas de dépendance circulaire).
- **Justification** (du propriétaire) : « passe l'œil d'un connaisseur » est une exigence non négociable ; un créneau facultatif ne la garantit pas.
- **Alternatives** : sans objet
- **Risques** : la calibration peut attendre la disponibilité du propriétaire.
- **Critères d'arrêt** : grille signée par le propriétaire.
- **Niveau** : propriétaire
- **Statut** : validée par le propriétaire le 17/12/2026 : recommandation « VIS-07 en porte dure (0 h, décision) : le passage de la calibration ne se prononce pas « vert » avant que le propriétaire ait regardé 2 matchs complets sur le moteur calibré et signé la grille. Aujourd'hui VIS-07 est un créneau dans le tableau ; il doit être un refus bloquant. », puis « Appliquer les trois. Réserve : 25 h. (Marge plus réaliste pour 6 visionnages ; ligne non dépensée sans GO, donc coût nul tant qu'inactive.) CAL-01 : laisser tel quel avec la note. »
- **Historique** :
  - 17/12/2026, décision du propriétaire ; appliquée. Même jour, corrections du tableau demandées par le propriétaire (hors DEC) : porte 5 (`L124`) pour `L62`, `L63`, `L64` ; `L124` attend `L144` et non `L122` ; `E01` non démarrable ; `AUTHORED-RULES` attend `CON-01` (fiche mise à jour) ; `CAL-01` garde « démarrable » avec la note « protocole : lancer le jour de la porte ».

### DEC-111 — Après la revue de la feuille de route : réserve « correctifs post-VIS-xx » (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : suite de la revue de la feuille de route du 17/12/2026 (après la partie 3 ; aucun code moteur)
- **Question** : comment financer les tickets nés des visionnages sans en faire des orphelins ?
- **Décision** : lot `methode/RESERVE-VIS` : 25 h non allouées, activables seulement sur GO du propriétaire ; chaque activation est notée (date, GO, ticket, heures) et la réserve baisse d'autant ; ligne budgétaire, 0 ticket. Total suivi : 389 h 40 + 2 h (CAL-01-LEVIERS) + 25 h = 416 h 40, dont 391 h 40 hors réserve ; 126 lots, 194 tickets à la colonne. `docs/GRILLE_VISIONNAGE.md` renvoie à la réserve.
- **Justification** (du propriétaire) : sans réserve, VIS-02 à VIS-07 produisent des tickets orphelins ; 25 h, marge plus réaliste pour six visionnages ; coût nul tant que la ligne est inactive.
- **Alternatives** : sans objet
- **Risques** : la réserve gonfle le total affiché (lu avec et sans réserve).
- **Critères d'arrêt** : réserve épuisée ou fin de VIS-07.
- **Niveau** : propriétaire
- **Statut** : validée par le propriétaire le 17/12/2026 : recommandation « Buffer de remédiation (20–25 h) : une ligne budgétaire nommée « correctifs post-VIS-xx », non allouée, activable sur GO. Sans ce buffer, VIS-02 → VIS-07 produisent des tickets orphelins. », puis « Appliquer les trois. Réserve : 25 h. (Marge plus réaliste pour 6 visionnages ; ligne non dépensée sans GO, donc coût nul tant qu'inactive.) CAL-01 : laisser tel quel avec la note. »
- **Historique** :
  - 17/12/2026, décision du propriétaire ; appliquée. Même jour, corrections du tableau demandées par le propriétaire (hors DEC) : porte 5 (`L124`) pour `L62`, `L63`, `L64` ; `L124` attend `L144` et non `L122` ; `E01` non démarrable ; `AUTHORED-RULES` attend `CON-01` (fiche mise à jour) ; `CAL-01` garde « démarrable » avec la note « protocole : lancer le jour de la porte ».

### DEC-112 — CON-01 : 30 m/s gardé comme constante physique, vitesse du tir renvoyée au L32 (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : `methode/CON-01` (registre des constantes, mesure seule)
- **Question** : `possession.MAX_PASS_MPS` (30 m/s) est-il un clamp à retirer ou une borne physique (DEC-103) ?
- **Décision** : option A. 30 m/s inscrit dans `docs/REGISTRE_CONSTANTES.md` comme constante physique provisoire, sans retrait. La vitesse fixe de tous les tirs (`match.SHOT_SPEED_MPS = MAX_PASS_MPS`) devient la dette D-18 de `docs/DETTES.md`, renvoyée au lot `L32` (puissance de frappe et course du tireur, phase 4, avant `L144`) ; aucun ticket nouveau.
- **Justification** (du propriétaire) : `L32` couvre déjà la vitesse du tir selon Long Shots et l'élan ; coût nul. Sans `L32`, l'option B (retrait) aurait été retenue.
- **Alternatives** : option B, retrait de la constante et loi de frappe du tir dans le même lot (passes, tirs et parades changés en même temps).
- **Risques** : les tirs restent uniformes jusqu'au `L32`.
- **Critères d'arrêt** : sans objet (aucun changement du moteur).
- **Niveau** : propriétaire (avis de Fred, niveau 3 : option A, constante physique provisoire et dette « vitesse de frappe selon le joueur »).
- **Statut** : validée par le propriétaire le 17/12/2026 : « Option A. Garder 30 m/s, ouvrir la dette. Raison : L32 (Puissance de frappe et course du tireur, 3 h 40, phase 4, avant L144) couvre déjà exactement ce problème — « Vitesse du tir selon Long Shots et l'élan ». La dette n'est donc pas un ticket à créer, c'est un renvoi : D-XX “vitesse de frappe fixe à 30 m/s, résolue par L32”. Coût : 0. Si L32 n'était pas là, j'aurais dit B, mais il est là. »
- **Historique** :
  - 17/12/2026, décision du propriétaire au `CON-01` ; appliquée.

### DEC-113 — AUTHORED-RULES : « authored » réservé aux séquences, une validation ne légitime pas un nombre ; règle de commit reprise par l'expert et le contrôle qualité (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : `methode/AUTHORED-RULES` (mesure seule, aucun code moteur)
- **Question** : (1) comment faire correspondre les cinq types du registre des constantes (`CON-01`) et les catégories de `docs/AUTHORED_RULES.md`, en particulier une valeur validée par le propriétaire qui n'est ni physique ni une séquence ; (2) la règle de commit de `docs/AUTHORED_RULES.md` doit-elle être reprise par les fiches de l'expert et du contrôle qualité ?
- **Décision** : (1) option A, sans nouvelle catégorie : « authored » est réservé aux séquences déclenchées par une signature d'état ; le type `constante authored` du registre devient `paramètre de loi`, rangé « loi générale », légitime seulement s'il règle la forme d'une loi continue (pas de seuil, issue branchée sur les attributs), sa valeur restant une constante produit à calibrer ; un seuil ou une durée tout ou rien, même validé, est une `constante de réglage` (rustine candidate : refus pour du code nouveau, dette pour l'existant) ; un `seuil de perception` est une constante physique s'il a une source de physiologie, sinon `inconnu`. (2) Règle reprise dans `docs/agents/validation-tickets.md`, `.claude/agents/expert.md` (REJECTED si le test de légitimité, l'inscription au registre ou l'étiquette `AUTHORED:` manque) et `.claude/agents/controle-qualite.md` (REFUSÉ dans le même cas).
- **Justification** : `CLAUDE.md`, « aucune rustine, même avec l'accord du propriétaire » ; avis de Fred (niveau 3) : sans cette séparation, « validé » deviendrait synonyme de « légitime » et des seuils entreraient sous étiquette.
- **Alternatives** : B, quatrième catégorie « paramètre de loi » (mêmes verdicts, risque de rebaptiser tout nombre validé) ; C, tout nombre validé est authored (`FOLLOW_M` passerait ; rejetée par Fred). Pour (2) : reprise dans `validation-tickets.md` seul, ou aucune reprise.
- **Risques** : si A est trop strict, des seuils validés deviennent des dettes nommées (sans ticket ni code, réversible) ; l'expert et le contrôle qualité refusent désormais un ticket sans test de légitimité.
- **Critères d'arrêt** : sans objet (aucun changement du moteur).
- **Niveau** : propriétaire (avis de Fred, niveau 3, option A).
- **Statut** : validée par le propriétaire le 17/12/2026 : (1) « A : forme continue (Recommandé) » ; (2) « Oui, partout (Recommandé) » (réponses aux deux questions du lot).
- **Historique** :
  - 17/12/2026, décision du propriétaire au lot `AUTHORED-RULES` ; appliquée (`docs/AUTHORED_RULES.md`, `docs/REGISTRE_CONSTANTES.md`, `docs/agents/validation-tickets.md`, fiches de l'expert et du contrôle qualité).

### DEC-114 — PER-01 : hauteur de la dernière ligne transmise à la voix (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : `methode/PER-01` (mesure seule, aucun code moteur)
- **Question** : le défenseur de la dernière ligne connaît-il la hauteur de sa ligne (la ligne de hors-jeu qu'il tient) comme une consigne d'équipe communiquée, ou seulement par la position perçue de ses partenaires ?
- **Contexte** : `bloc.py:614-642` calcule une hauteur par équipe (ballon ; pression sur le porteur en positions réelles, l. 618 ; plafond par l'attaquant que perçoit le défenseur le plus bas, l. 629-632 ; gain de vitesse sur les vitesses atteignables réelles, l. 636-637) ; `_line_for` (l. 736-753) la donne à chacun avec le retard de Teamwork (`line_lag_s`, 0 à 1,5 s), sans condition de vue. DEC-063 : la perception à un seul regard produit les bonds de la ligne.
- **Décision** : option A : consigne d'équipe transmise à la voix par le défenseur le plus bas, reçue avec le retard de Teamwork, seule lecture ; classée « perçu avec délai, canal voix, Teamwork » dans `docs/PERCEPTION.md` et l'audit (`.scratch/v2-realisme/mesures/per-01-audit.md`) ; lectures omniscientes résiduelles et émetteur sans attribut inscrits en dette D-24 (DEC-108), sans correctif. Aucun changement du moteur.
- **Justification** : sur un terrain, la ligne monte sur ordre et les voisins d'une ligne à plat sont dans la vision latérale ; le regard seul (scans de 0,1 à 0,6 par seconde) laisserait une ligne périmée jusqu'à 10 s et multiplierait les sauts (D-10, dette n° 21 de `portes.md`) ; « suivre la ligne qui bouge » appartient à Teamwork (`docs/CARTE_ATTRIBUTS_V2.md`, `L114`, `L138`) : y ajouter Vision ferait traîner deux fois le même joueur.
- **Alternatives** : B, regard seul (sauts, double comptage, contradiction avec la carte) ; C, mixte (seconde couche sur la hauteur du défenseur, sans défaut mesuré) ; Leadership comme émetteur (hors de son rayon).
- **Risques** : lignes trop disciplinées côté opposé, moins de hors-jeu ratés que dans la réalité ; relu au visionnage et à la porte 1.
- **Critères d'arrêt** : retour au propriétaire avec l'option C si le visionnage montre des défenseurs alignés au mètre près alors que leur voisin est hors de leur champ depuis plus de 2 s ; tout changement futur du canal garde les sauts de ligne sans ballon dans 14,6 par minute ± 5 % (graines 0 à 99).
- **Niveau** : propriétaire (avis de Fred, niveau 3, option A, confiance moyenne).
- **Statut** : validée par le propriétaire le 17/12/2026 : « À la voix, comme Fred ».
- **Historique** :
  - 17/12/2026, décision du propriétaire au lot `PER-01` ; inscrite dans `docs/PERCEPTION.md` (section 4) et l'audit ; aucun code.

### DEC-115 — ATT-01 : audit de visibilité en équipe entière, métriques par action (validée par le propriétaire)
- **Date** : 17/12/2026
- **Ticket** : `methode/ATT-01` (mesure seule, aucun code moteur)
- **Question** : comment mesurer l'ampleur 20 / 80 des 34 attributs branchés dans les 3 h du lot, avec 5 affiches appariées (graines 301 à 305) ?
- **Contexte** : le protocole de `docs/ATTRIBUTS_VISIBLES.md` prévoit un seul joueur forcé et la métrique propre à chaque comportement ; l'outil existant (`scripts/measure_v2.py`, `_force_attribute`, `profile_tally`) force toute une équipe et ne compte que des actions par équipe ; vitesse, endurance, placement, marquage, détente, centres et relances n'y ont pas de métrique par équipe ; la Taille se lit sur `height_m`, pas par `player_attribute` (`v2engine/portee.py:116-118`).
- **Décision** : option 1 : toute l'équipe à 80 contre toute l'équipe à 20, chaque affiche jouée deux fois rôles inversés ; métriques par action déclarées dans le ticket avant la série ; écart relatif = (haut − bas) / moyenne(haut, bas), sur la grandeur que l'attribut gouverne ; `visible` si |écart| ≥ 15 % et IC 95 % (Student, 9 degrés de liberté) qui exclut 0 dans le bon sens, `rouge` si l'IC exclut 0 dans le mauvais sens, `jaune` sinon, `non mesuré` si forçage inopérant ou métrique absente ; les non mesurés forment une seule dette de `docs/DETTES.md` (lot porteur : premier VIS-xx) ; volumes (tirs, buts, passes) publiés comme témoins seulement.
- **Justification** : l'effet par action dépend peu du nombre de joueurs forcés, et l'équipe entière donne environ dix fois plus d'actions mesurées ; un seul joueur noierait l'effet avec 5 affiches ; tient les 3 h ; respecte DEC-108 et la règle d'or.
- **Alternatives** : 2, nouvel outil de métriques sur la trace (34 attributs, 6 à 8 h) ; 3, protocole littéral (un seul joueur, plus long et plus bruité).
- **Risques** : effets collectifs amplifiés par le forçage d'équipe ; environ la moitié des attributs non mesurés ; attributs du gardien peu concluants (événements rares) ; le tableau 2 choisi sur les seuls attributs mesurés.
- **Critères d'arrêt** : témoins Passing, Tackling et Flair (au moins 2 sur 3 significatifs dans le bon sens, sinon arrêt) ; plus de 2 forçages inopérants hors Taille, arrêt ; série incomplète relancée une fois, puis arrêt ; aucun attribut reclassé après lecture des résultats.
- **Niveau** : propriétaire (avis de Fred, niveau 3, option A).
- **Statut** : validée par le propriétaire le 17/12/2026 : « Équipe entière, comme Fred ».
- **Historique** :
  - 17/12/2026, décision du propriétaire au lot `ATT-01`, avant la série.

### DEC-116 — ATT-01 : « visible » veut dire « visible à l'extrême » ; plage réelle 60 → 85 à vérifier (ATT-01b) (validée par le propriétaire)
- **Date** : 18/12/2026
- **Ticket** : `methode/ATT-01` (mesure seule, aucun code moteur), réserve du propriétaire à l'acceptation du document
- **Question** : que vaut le classement `visible` d'ATT-01 pour un effectif réel ?
- **Contexte** : ATT-01 force 20 contre 80 (DEC-115) ; il mesure l'amplitude maximale d'un attribut ; sur un effectif réel, les notes vivent entre 60 et 90.
- **Décision** : `docs/ATTRIBUTS_VISIBLES.md` dit en tête de sa limite de lecture que « visible » veut dire « visible à l'extrême », pas « visible entre deux joueurs ordinaires » ; dette D-28 « plage réelle 60 → 85 non testée », lot porteur premier VIS-xx, sans ticket maintenant (DEC-108) ; avant le premier VIS-xx (VIS-02), lot `ATT-01b` (environ 1 h, 70 matchs, environ 15 min de machine) : même protocole que DEC-115, équipe entière à 85 contre équipe entière à 60, sur les 7 attributs `visible` seulement (Aggression, First Touch, Tackling, Long Shots, Decisions, Passing, Anticipation) ; les 8 `jaune` et les 18 `non mesuré` ne sont pas refaits (D-25, D-27 suffisent).
- **Justification** : les 7 visibles portent la conclusion ; si un seul décroche sous 15 % à 60 – 85, l'écart réel entre deux joueurs est trop faible pour se voir à l'œil, ce que la cible du réalisme perçu demande de savoir.
- **Alternatives** : refaire les 16 attributs mesurés (écartée : les jaunes ne sont déjà pas établis à 20 – 80).
- **Risques** : à 60 – 85, l'IC à 10 matchs peut rester large ; un `jaune` à 60 – 85 ne prouvera pas l'absence d'effet.
- **Niveau** : propriétaire.
- **Statut** : validée par le propriétaire le 18/12/2026 : « Document et D-25 à D-27 acceptés — avec une réserve inscrite dedans. »
- **Historique** :
  - 18/12/2026, réserve du propriétaire à l'acceptation d'`ATT-01`.

### DEC-117 — SCE-01 : S1 mesuré en fenêtre observée sur des matchs entiers, sans injection d'état initial (validée par le propriétaire)
- **Date** : 18/12/2026
- **Ticket** : `methode/SCE-01` (mesure seule, aucun code moteur)
- **Question** : comment mesurer S1 (« l'équipe mène 1-0 à la 85e ») alors que l'injection d'un état initial demande du code moteur ?
- **Contexte** : `simulate_match` (`v2engine/match.py:2131`) part toujours du coup d'envoi, à 0-0, énergie pleine, sans paramètre d'état initial ; le moteur ne lit le score nulle part pour le jeu (seul `added_time.added_minutes` compte les buts) ; V2 n'a ni carton rouge ni exclusion. DEC-092 prévoit l'arrêt du lot si le runner exige du code moteur : arrêt et question au propriétaire.
- **Décision** : S1 (et S2 par la même voie) se mesure en **fenêtre observée** : matchs joués en entier (graines d'indice 201 à 210, `AUDIT_SEED + k` comme le banc), fenêtre de la 85e minute jouée au coup de sifflet final, chaque équipe classée par son score réel à la 85e (mène, égalité, mené) ; appelé « S1 observé », jamais « S1 injecté ». Le runner d'injection est une dette (D-29, lot porteur `L78`) ; S3 et S4 une dette (D-30, lot porteur `L91`) ; S5 à S8 seront des scènes repérées dans les traces de matchs entiers, définitions écrites avant leur série.
- **Justification** : le moteur ne lit pas le score, donc « mène 1-0 » et « 0-0 » donnent le même jeu ; la fatigue de fin de match n'est réelle que si le match est joué depuis le début ; la fenêtre observée donne la référence contre laquelle `L78` se mesurera ; juste-à-temps (DEC-108).
- **Alternatives** : B, buts fictifs ajoutés à la trace depuis `scripts/` (écartée : rustine, fausse le temps additionnel) ; C, ticket moteur créant un point d'entrée d'état initial maintenant (écartée : rien ne change à l'écran avant `L78`, contraire au juste-à-temps).
- **Risques** : effectif de chaque groupe non maîtrisé ; biais de sélection (l'équipe qui mène est plus souvent la plus forte) ; une fatigue mal modélisée resterait à lire dans la fenêtre, pas dans un état figé.
- **Critère d'arrêt** : au moins 5 équipes « mène » et 5 équipes « égalité » à la 85e ; sinon la référence est déclarée non lisible et la série est étendue aux indices 211 à 260, sans interprétation des chiffres avant.
- **Niveau** : propriétaire (avis de Fred, niveau 3, option A).
- **Statut** : validée par le propriétaire le 18/12/2026 : « Option A comme Fred, mesure S1 sur matchs entiers ».
- **Historique** :
  - 18/12/2026, arrêt du lot `SCE-01` avant le code (injection impossible sans code moteur), avis de Fred, décision du propriétaire.

### DEC-118 — Buts du build staging : moyenne 6,02 (100 matchs), 5,1 gardé comme référence appariée de CAL-01 (validée par le propriétaire)
- **Date** : 18/12/2026
- **Ticket** : réserve du propriétaire après la clôture de `methode/SCE-01`
- **Question** : la baseline staging (5,1 buts, 20 matchs, graines 1 à 20) est-elle la moyenne du build ?
- **Contexte** : SCE-01 mesure 6,52 buts sur 60 matchs du même build (indices 201 à 260) ; même moteur que 928393f et mêmes affiches (indices 1 à 20 rejoués à l'identique). Série de contrôle : 100 matchs, indices 21 à 120, 6,02 buts, IC à 95 % [5,54 ; 6,50] : exclut 5,1 (critère posé avant la série).
- **Décision** : moyenne du build staging = 6,02 (100 matchs) dans `docs/SANITY_BAND.md`, `docs/CAL_01_PROTOCOLE.md` et D-01 ; 5,1 reste la référence appariée de CAL-01 (graines 1 à 20, comparaison graine par graine) ; les 60 matchs de SCE-01 ne sont pas réunis à cette moyenne ; dette D-33 (+ 5,6 % de buts staging contre main, lot porteur `POOL-01`).
- **Justification** : une moyenne de build se lit sur un grand échantillon ; une comparaison de porte reste appariée sur les mêmes graines.
- **Niveau** : propriétaire.
- **Statut** : validée par le propriétaire le 18/12/2026 : « Oui : remplace la moyenne du build par 6,02 (100 matchs), mais garde 5,1 comme référence appariée de CAL-01 (graines 1–20, comparaison par graine). Mets D-01 à 6,02, crée D-32 (+5,6 % de buts staging vs main, porteur POOL-01), ne pool pas SCE-01. » La dette est numérotée D-33, D-32 étant déjà prise par S5 à S8 de SCE-01.

### DEC-119 — ATT-01b exécuté avant POOL-01 et CAL-01 (dérogation, validée par le propriétaire)
- **Date** : 18/12/2026
- **Ticket** : `methode/ATT-01b` (mesure seule, aucun code moteur)
- **Question** : ATT-01b peut-il passer avant POOL-01 et CAL-01 exécuté, que le tableau des lots lui fait attendre ?
- **Décision** : dérogation (règle 3 de l'ordre des phases), valable pour ce seul ticket : « ATT-01b exécuté avant POOL-01 et CAL-01, mesure seule, 60→85 sur les 7 attributs visibles ». POOL-01 attend toujours `L142`.
- **Justification** : mesure seule, même outil qu'ATT-01 (`scripts.measure_v2.run` avec `levels`), aucune dépendance réelle à POOL-01 ni à CAL-01 exécuté.
- **Niveau** : propriétaire.
- **Statut** : validée par le propriétaire le 18/12/2026 : « Dérogation accordée pour ATT-01b seul : mesure seule, même outil qu'ATT-01, aucun code moteur, aucune dépendance réelle à POOL-01 ni à CAL-01 exécuté. Lance-le maintenant. Écris la dérogation datée (DEC-119) : « ATT-01b exécuté avant POOL-01 et CAL-01, mesure seule, 60→85 sur les 7 attributs visibles ». POOL-01 attend toujours L142. »

### DEC-120 — VIS-01 : grille acceptée ; un rouge couvert par une dette portée avant L80 ne crée pas de ticket (validée par le propriétaire)
- **Date** : 18/12/2026
- **Ticket** : `methode/VIS-01` (aucun code)
- **Question** : un rouge vu au visionnage, déjà couvert par une dette, crée-t-il un ticket ?
- **Décision** : grille de `docs/GRILLE_VISIONNAGE.md` acceptée (match fixé par créneau, indice 700 + n, rejouable par `scripts/record_v2_trace.py` et `/v2?fixture=` ; repères mesurés par item ; suivi des créneaux). Un rouge ne crée pas de ticket s'il est couvert par une dette ouverte dont le lot porteur passe avant `L80`, ou par un ticket déjà prévu ; une dette « renvoyée post-cal » ou « acceptée » ne couvre pas et le rouge compte dans les deux tickets du visionnage ; le numéro de la dette est noté dans la ligne rouge. Précision (réserve A1 de l'expert, acceptée par le propriétaire le 18/12/2026 : « Accepter A1 ») : le lot porteur doit passer après le créneau et ne pas être encore exécuté ; une dette portée par le visionnage lui-même (« premier VIS-xx ») ou par la porte du créneau ne couvre pas.
- **Justification** : éviter de recréer des tickets déjà portés (juste-à-temps, DEC-108) sans faire disparaître de la grille un défaut visible renvoyé après la calibration.
- **Niveau** : propriétaire.
- **Statut** : validée par le propriétaire le 18/12/2026 : « Acceptée, avec une précision : la dette qui couvre un rouge doit être ouverte avec un lot porteur avant L80 (ou un ticket déjà prévu). Une dette « renvoyée post-cal » ou « acceptée » ne couvre pas — sinon un rouge visible sur un défaut post-cal disparaîtrait de la grille. Note le numéro de dette dans la ligne rouge du tableau ; si elle est post-cal, elle compte dans les 2 tickets. »

### DEC-121 — `L169` : classement des contre-pressings longs par une copie de la règle DEC-074 rejouée dans la sonde, vérifiée à l'empreinte contre le `L08c` (validée par le propriétaire)
- **Date** : 18/12/2026
- **Ticket** : v2-realisme/L169 (phase 1, diagnostic, mesure seule)
- **Question** : comment classer par cause les épisodes de plus de 10 s de la règle DEC-074, dont le code n'a jamais été commité, alors que le moteur actuel garde `TRIGGER_S` = 5 s ?
- **Décision** : mode contrefactuel de `scripts/sonde_courses_pressing.py` (`--contrefactuel`) : règle DEC-074 rejouée par substitution dans le processus de la sonde, texte repris des modifications du `L08c` conservées dans la transcription de session du 17/12/2026, dépôt moteur inchangé, aucun tirage ni constante ; palier 0 : lecture de `L08c-sonde-apres-100.json` ; palier 1 : empreintes des graines 0 à 9 identiques au `L08c`, sinon accord statistique sur 100 matchs (C3 contre-pressing dans [6,2 ; 6,9] %, déclencheurs 5,8 % ± 0,7 point, 1 153 contre-pressings longs ± 10 %, fins et changements de porteur à p > 0,05) ; palier 2 : chronologie par épisode et cause dominante selon la règle écrite dans le ticket avant la série, parts avec IC par bootstrap par match ; hypothèse DEC-108 écrite dans le ticket avant la série.
- **Justification** : l'observation du moteur actuel (repli après 5 s) biaise les durées sans point de comparaison ; la copie est vérifiable match par match, la règle ne tirant rien et `v2engine/` étant identique à `f654b23` (diff vide, vérifié le 18/12/2026).
- **Alternatives** : observation seule du moteur actuel (option A, rejetée : biais non mesurable) ; copie de travail reconstruite dans un worktree (rejetée, plus lourde ; transcription gardée comme texte source) ; classement depuis le seul JSON du `L08c` (rejeté : pas de chronologie).
- **Risques** : copie fidèle en moyenne seulement ; script pris pour une référence moteur (garde-fou : mode signalé contrefactuel, jamais importé par `v2engine/` ; la reprise de la règle repart de la proposition validée, pas du script).
- **Critères d'arrêt** : palier 1 manqué ou « autre » au-delà de 20 % : arrêt et retour au propriétaire, sans seconde copie ni règle de cause retouchée après coup.
- **Niveau** : 3 (Fred)
- **Statut** : validée par le propriétaire le 18/12/2026 : « Option B comme Fred » ; écart assumé à la lettre de DEC-079 (« sonde gardée en lecture seule ») pour ce seul ticket.
- **Historique** :
  - 18/12/2026, proposée par Fred (niveau 3) ; validée.

### DEC-122 — `L169` : règle de sortie du pressing d'équipe, partie (a) seule : fin à l'arrêt de jeu ; reprise du `L08c` au `L170` (validée par le propriétaire)
- **Date** : 18/12/2026
- **Ticket** : v2-realisme/L169 (phase 1, diagnostic) ; crée `v2-realisme/L170` (phase 1, systémique, ajouté à la fin de la phase, avant `L142`)
- **Question** : au vu du diagnostic des contre-pressings longs, quelle règle de sortie complète du pressing d'équipe ?
- **Décision** : DEC-074 gardée (course « temps d'arrivée contre temps de vol » à chaque changement de porteur, tirage Teamwork unique par épisode, style Pressing sur la seule cote d'engagement, DEC-073) et complétée par la seule partie (a) de la proposition de Fred : **l'épisode de pressing d'équipe se termine dès que le ballon est mort** (`ball.restart` non nul : touche, sortie de but, corner, faute, coup franc), puisqu'une remise en jeu n'est ni une perte ni une récupération (`situation.py`) et que tous les joueurs se replacent (`cerveau.py`). Partie (b) de Fred (après un changement de porteur, fin sauf si au moins un suiveur gagne sa course, donc aussi sans receveur à `FOLLOW_M` ou moins) **non adoptée** : la question reste ouverte en dette D-34, portée par `L170`, et se tranche sur données après la mesure du résiduel post-(a). Le texte du `L08c` est gardé pour le reste (sans receveur proche : l'épisode continue ; sans suiveur engagé ou toutes courses perdues : fin). `TRIGGER_S` retiré à la reprise ; aucun plafond, aucune constante, aucun tirage ni attribut nouveau.
- **Justification** : sonde contrefactuelle (PC, 100 matchs, graines 0-99, `.scratch/v2-realisme/mesures/L169-sonde-100.*`, copie exacte : 100 empreintes sur 100), 1 153 contre-pressings de plus de 10 s : ballon mort ou libre 60,8 % [58,1 ; 63,5] (81 % du temps en jeu arrêté, médiane 34,8 s), pressing tenu 32,4 % [29,6 ; 35,3], porteur qui garde 3,9 %, aucun receveur proche 2,7 % ; H = 67,4 % [64,6 ; 70,3]. Propriétaire : une cause, un correctif ; une régression de la porte 1 doit rester attribuable (le `L08c` avait déjà dégradé la compacité de 5,9 %).
- **Alternatives** : règle de Fred complète, (a) + (b) (non adoptée : deux changements à la fois) ; courses jugées au tireur d'un arrêt de jeu (état fantôme, rejeté par Fred) ; plafond ou `TRIGGER_S` (rustine, rejeté).
- **Risques** : C3 pourrait rester au-dessus de 5 % avec (a) seul (pressings tenus et cas sans receveur proche intacts) ; compacité et couverture déjà dégradées au `L08c`.
- **Critères d'arrêt** (posés au `L170`, avant le code) : C0, palier d'entrée sans code (règle (a) rejouée par la sonde contrefactuelle, 100 matchs, graines 0-99, PC) : contre-pressings au-delà de 10 s ≤ 5 % (seuil DEC-078) ; après code : C3 même seuil, C4 0 pas de simulation en pressing d'équipe pendant un arrêt de jeu, C2 0 receveur inatteignable gardé, instrument ≥ 95 % des courses gagnées à 0-1 m, porte 1 : compacité autour du ballon et couverture du presseur dans ± 5 % ; témoins en bande ± 5 % : buts, tirs, face-à-face, récupérations en 5 s. Un critère manqué : arrêt et retour au propriétaire, sans seconde version.
- **Niveau** : 3 (Fred) ; décision du propriétaire.
- **Statut** : validée par le propriétaire le 18/12/2026 : « (a) seulement. Deux raisons : la confirmation de l'hypothèse est fragile (IC bas 64,6 sous le seuil 66,7 — l'hypothèse n'est pas robustement établie) et L08c a déjà dégradé la compacité de 5,9 %. Adopter deux changements à la fois rendrait toute régression inattribuable — contraire à la règle « une cause, un correctif ». (a) traite la cause dominante (60,8 %, ballon mort) et c'est une loi générale : le pressing s'arrête à l'arrêt de jeu, point. (b) est un second mécanisme (32,4 %, pressings réellement tenus) : ticket séparé, après mesure du résiduel post-(a). Si le résiduel > 10 s reste porté par les « vrais pressings tenus », alors (b) se justifiera sur données. Pas avant. »
- **Historique** :
  - 18/12/2026, proposée par Fred (niveau 3), parties (a) et (b) ; partie (a) seule validée. Précision de Claude au propriétaire, même jour : la partie (b) visait les changements de porteur sans receveur proche (2,7 % des épisodes longs), pas les pressings réellement tenus (32,4 %), inchangés dans les deux options ; décision inchangée, le résiduel post-(a) dira quelle part reste et de quelle cause.

### DEC-123 — DIST-01 : pré-audit de distribution des 34 attributs branchés, avec lecture de 3 à 4 mappings attribut → effet (validée par le propriétaire)
- **Date** : 18/12/2026
- **Ticket** : `methode/DIST-01` (mesure seule, aucun code moteur ; section « Outillage et méthode »)
- **Question** : sur quelle distribution réelle des notes s'appuiera toute normalisation ou non-linéarité future du passage attribut → effet ?
- **Décision** : lot `DIST-01` (1 h), « Pré-audit de distribution des attributs branchés », démarrable, sans prérequis. Pour chacun des 34 attributs branchés (onglet « Fait », section 3 : 7 physiques, 10 mentaux, 9 techniques, 7 de gardien, 1 autre), sur l'ensemble des joueurs de la base : moyenne, écart-type, médiane, percentiles 10, 25, 50, 75 et 90 ; une colonne verdict `homogène` / `hétérogène` (seuil : écart-type inter-attributs au-delà de 5 points) ; une note sur la plage réellement peuplée (attributs avec peu de joueurs sous 40 ou au-dessus de 80). Sortie : `.scratch/v2-realisme/mesures/dist-01.md`. Pré-tâche incluse, sans ticket propre : lecture dans le code de 3 à 4 mappings attribut → effet, au moins un par famille (physique, mental, technique, gardien), chacun classé `linéaire`, `saturant`, `seuil` ou `autre`, consignés dans `dist-01.md` (ou `dist-01-mappings.md`). Paramètre de toute normalisation ou non-linéarité future. Rang : avant `ATT-01c`, puis `SCURVE-01` (DEC-124, DEC-125).
- **Écarts à la demande, signalés au propriétaire et tranchés le 18/12/2026** : la demande plaçait DIST-01 immédiatement avant ATT-01 et faisait attendre DIST-01 à ATT-01 ; ATT-01 est livré depuis le 18/12/2026 (exécuté le 17/12), ATT-01b aussi : DIST-01 est rangé démarrable, avant le test 70 contre 80 (`ATT-01c`). La demande parlait de 44 attributs branchés ; l'onglet « Fait » en compte 34 (écart déjà relevé à DEC-094) : le lot part de l'onglet. `L169` était donné en cours ; il est livré (`f553607`). Aucun démarrage maintenant.
- **Justification** : une forme de mapping (S-curve, saturante, asymétrique) ne se choisit pas sans connaître où vivent les notes ; ATT-01b a montré une saturation de First Touch au-dessus de 60, d'où la lecture des mappings.
- **Niveau** : propriétaire.
- **Statut** : validée par le propriétaire le 18/12/2026 : « DIST-01 créé le 18/12/2026 (1 h). Pré-audit de distribution des 44 attributs branchés. Paramètre de toute normalisation ou non-linéarité future. » ; « lecture de 3–4 mappings inclus, classe linéaire/saturant/seuil/autre » ; rang : « Démarrable, avant 70/80 ».
- **Historique** :
  - 18/12/2026, ajout à la feuille de route par le propriétaire (chaîne « mapping attribut → effet »), rang corrigé après signalement des écarts.

### DEC-124 — ATT-01c : test 70 contre 80, « 10 points d'écart sont-ils visibles ? » (validée par le propriétaire)
- **Date** : 18/12/2026
- **Ticket** : `methode/ATT-01c` (mesure seule, aucun code moteur ; section « Outillage et méthode »)
- **Question** : un écart de 10 points entre deux joueurs se voit-il ? ATT-01 teste 20 contre 80, ATT-01b 60 contre 85 : ni l'un ni l'autre ne répond à l'écart ordinaire de 10 points.
- **Décision** : lot `ATT-01c` (1 h), test 70 contre 80, 5 + 5 matchs (graines d'affiche 306 à 310, chacune jouée deux fois rôles inversés, indices fixés au lancement), même protocole et mêmes métriques qu'ATT-01 (DEC-115) ; critère : au moins un attribut passe le test 70 contre 80 ; attributs testés fixés au lancement, avant la série. Attend `DIST-01`. ATT-01 reste à 3 h, livré, inchangé.
- **Écart à la demande, signalé au propriétaire et tranché le 18/12/2026** : la demande ajoutait ce critère à ATT-01 (3 h → 4 h) ou, à défaut, créait un lot `ATT-01b` ; ATT-01 est clos et le nom `ATT-01b` est déjà pris (60 contre 85, livré le 18/12/2026) : lot séparé `ATT-01c`.
- **Niveau** : propriétaire.
- **Statut** : validée par le propriétaire le 18/12/2026 : « Test 70 vs 80 ajouté à ATT-01 (1 h) ou en lot séparé ATT-01b. » ; puis : « Nouveau lot ATT-01c ».
- **Historique** :
  - 18/12/2026, ajout à la feuille de route par le propriétaire ; nom et rattachement corrigés après signalement des écarts.

### DEC-126 — `L170` : porte 1 manquée (compacité + 6,0 %, couverture - 5,8 %, pressings suivis d'une récupération en 5 s - 19 %) ; code gardé sur la branche, mesure de décomposition avant le choix A ou B (validée par le propriétaire)
- **Date** : 18/12/2026
- **Ticket** : `v2-realisme/L170` (phase 1, systémique)
- **Question** : les écarts de porte 1 du `L170`, égaux à ceux du `L08c` (+ 5,9 / - 6,0 %), sont-ils l'effet réaliste de la fin des pressings perdus (moins de temps en pressing d'équipe) ou un défaut à part ?
- **Décision** : aucune retouche du moteur ; code gardé sur la branche, non fusionné ; mesure seule de décomposition (M1), confirmation de C4 (M2), lecture des courses perdues (M3) ; règle écrite avant la série (DEC-108), rendue contraignante par le propriétaire. Strates : pressing d'équipe de l'équipe qui défend actif ou non (base : `trigger_until` dans le futur ; L170 : `pressing_since`) × situation de l'équipe qui défend × moitié du ballon (propre ou adverse, vue de l'équipe qui défend), sur les échantillons du banc (`Collector._geometry`, une fois par seconde, mêmes fonctions `local_compactness` et `pressing_cover`). Strate jugée : au moins 1 % des échantillons de l'indicateur dans chaque série. Écart d'une strate : écart relatif après - avant, IC 95 % par match apparié (Student, matchs où la strate existe dans les deux séries) ; « hors bande » = estimation au-delà de 5 % dans le mauvais sens (compacité en hausse, couverture en baisse) et IC qui exclut 0. Décomposition de l'écart global (échantillons regroupés) : effet de composition = somme des (part après - part avant) × moyenne avant ; effet dans les strates = somme des part après × (moyenne après - moyenne avant) ; part expliquée = composition / écart global. **Positif** (option A, dette nommée : lignes 7, 9 et 10 de la porte 1 lues contre la base `L170`, porte de relecture désignée ; recul de couverture concentré dans la moitié adverse -> dette « couverture du presseur dans la moitié adverse », lot porteur désigné par le propriétaire, aucun ticket créé) : pour les deux indicateurs, part expliquée d'au moins 80 % et aucune strate jugée au-delà de 2 % dans le mauvais sens avec un IC qui exclut 0. **Négatif** (option B : retrait comme au `L08c`, dette, leçon en section 9, pas de seconde version) : une strate jugée **sans** pressing d'équipe hors bande pour l'un des deux indicateurs. **Ambigu** (tout autre cas, dont une strate entre 2 et 5 %, une strate avec pressing hors bande ou une part expliquée entre 50 et 80 %) : graines 100 à 199 rejouées, puis décision du propriétaire, défaut B. M2 : pas où un pressing d'équipe est encore ouvert après la mise à jour des rôles alors que le ballon était déjà mort au début de cette mise à jour (branche `L170`) ; 0 -> C4 présenté comme tenu sous cette lecture ; autre chose -> C4 manqué. M3 : écart (temps d'arrivée - vol de la passe) des courses perdues, tranches de 0,25 s, lecture sans seuil. Séries : base `a440ba1` (moteur identique à `f654b23`) dans `C:\simulafoot-series\L170-base`, branche `L170` dans le dépôt ; graines 0 à 99, PC, 18 processus ; sonde `.scratch/v2-realisme/mesures/l170_strates.py` (mesure seule, aucun fichier de `v2engine/`).
- **Justification** : C3 (3,6 %), C2 (0) et l'instrument (97,7 %) tenus ; écart attribuable à DEC-074, non à la partie (a) ; le rôle COUVERTURE n'existe que dans la moitié défendue (`v2engine/defense.py`) ; une référence bâtie sur une durée fixe de 5 s (C2 violé) peut rendre la bande intenable pour toute règle de sortie.
- **Alternatives** : A immédiate (seuil déplacé après coup, cause non mesurée) ; B immédiate (règle conforme jetée, durée fixe gardée) ; diagnostic de la couche de couverture (correctif présumé, plus large que la cause).
- **Risques** : décomposition trompeuse (un défaut réel du bloc caché jusqu'à la porte 2 ou au visionnage ; la dette le rend retrouvable) ; témoins écrits « en bande ± 5 % » au ticket hors bande (buts - 10,7 %, tirs - 9,0 %, face-à-face - 16,6 %), lecture non tranchée.
- **Critères d'arrêt** : la règle ci-dessus, 100 matchs appariés, graines 0 à 99, PC ; ambigu -> graines 100 à 199 puis propriétaire.
- **Niveau** : 3 (Fred), tranché par le propriétaire.
- **Statut** : validée par le propriétaire le 18/12/2026 : « D — la règle reste sur la branche, la mesure part, et la règle de décision de Fred est rendue contraignante. »
- **Historique** :
  - 18/12/2026, proposée par Fred (niveau 3) après la série « après » du `L170` ; règle de décision rendue contraignante par le propriétaire.
  - 18/12/2026, mesure jouée (100 matchs appariés, PC) : **négatif** ; composition - 7 % (compacité) et - 21 % (couverture) de l'écart ; strates sans pressing hors bande (couverture, défense placée, moitié adverse - 30 % ; compacité, défense placée, moitié propre + 5,7 %) ; M2 = 0 (C4 tenu sous cette lecture) ; option B appliquée : code retiré, `L170` clos sans correction, dette D-35, leçon en section 9.

### DEC-125 — SCURVE-01 : mapping non linéaire attribut → effet, conditionnel, non activé (validée par le propriétaire)
- **Date** : 18/12/2026
- **Ticket** : `methode/SCURVE-01` (conditionnel, non démarré ; section « Outillage et méthode »)
- **Question** : que faire si un écart d'attribut réaliste ne se voit pas à l'écran ?
- **Décision** : lot `SCURVE-01`, « Mapping non linéaire attribut → effet (conditionnel) », estimation 3 h + 15 h de reprise de la calibration, **conditionnelle, non comptée dans le total tant que non activé**. **Activation sur seule décision du propriétaire, jamais automatique**, après lecture d'`ATT-01c` (70 contre 80 conclu « invisible ») ou des résultats d'ATT-01 et d'ATT-01b déjà disponibles. Si activé : livré avant `L80` (calibration). Contenu si activé : choisir la forme sur données (S-curve centrée sur la moyenne et l'écart-type de DIST-01, saturante en 1 − exp(−k·x), asymétrique à pente forte en haut ; jamais par défaut), implémenter, mesurer sur 100 matchs, refaire l'audit ATT-01 sur le nouveau mapping. Attend `ATT-01c` et `DIST-01`. Non démarrable.
- **Écart à la demande, signalé au propriétaire et tranché le 18/12/2026** : la demande conditionnait l'activation à « ATT-01 conclut 20 contre 80 invisible sur au moins un attribut » ; ATT-01 est déjà lu : aucun attribut n'y est établi invisible (8 `jaune`, 18 `non mesuré`), et First Touch sature au-dessus de 60 (ATT-01b) ; condition retenue : lecture d'ATT-01c ou des résultats d'ATT-01 et d'ATT-01b.
- **Risques** : un mapping global touche tous les comportements à la fois (couche unique par comportement, `docs/REGISTRE_COUCHES_V2.md`) ; toute constante de forme reste au propriétaire ; un mapping choisi pour la visibilité ne doit pas devenir une rustine de volume (règle d'or avant `L80`).
- **Niveau** : propriétaire.
- **Statut** : validée par le propriétaire le 18/12/2026 : « SCURVE-01 créé le 18/12/2026, conditionnel à ATT-01. Non activé. Si activé, avant L80. Forme à choisir sur données (S-curve / saturante / asymétrique). » ; condition : « ATT-01c invisible ou lecture ».
- **Historique** :
  - 18/12/2026, ajout à la feuille de route par le propriétaire ; condition d'activation reformulée après signalement des écarts.

### DEC-127 — Chaîne de blocage `L08b` / DEC-073 : le style Pressing se pose sur le tirage d'engagement existant ; D-35 sort des prérequis de `L08b-d` ; références de la porte 1 pour les métriques liées au pressing (validée par le propriétaire)
- **Date** : 18/12/2026
- **Ticket** : diagnostic de la chaîne de blocage `L08b` / DEC-073 (lecture seule, aucun code moteur) ; concerne `v2-realisme/L08b-d`, `L142`, D-34, D-35
- **Question** : `L08b` attend-il une sortie du pressing par condition (`docs/NEXT_ACTIONS.md`, point 7 ; D-35), ou seulement que le style ne soit pas posé sur `TRIGGER_S`, `FOLLOW_M` ni `REST_DEFENDERS` (DEC-073) ?
- **Décision** : (1) le style Pressing multiplie la cote du tirage d'engagement Teamwork, unique par déclenchement (`v2engine/defense.py:523`, `follow_probability`), tirage que DEC-074 désignait déjà et qui ne dépend pas de la règle de sortie ; `TRIGGER_S` n'est ni lu ni multiplié ; (2) l'ordre de DEC-073 est tenu (`L08c` clos, DEC-079) ; le prérequis restant est `L08d` (décision « quitter sa place pour suivre », à la place de `FOLLOW_M` et `REST_DEFENDERS`) ; (3) D-35 et D-34 sortent des prérequis de `L08b-d` et restent ouvertes, lot porteur à nommer à la porte 1 (`L142`) ; « Blocked by : `L169` » est rempli (`L169` livré) ; (4) le contrat de `L142` nomme le moteur de référence de chaque métrique et dit, pour la compacité autour du ballon, les pressings suivis d'une récupération en 5 s et la couverture du presseur, si la référence est bâtie sur la fenêtre fixe de 5 s ; toute strate de comparaison se définit par un état identique dans les deux séries (situation de l'équipe qui défend, moitié du ballon), jamais par un indicateur interne du moteur jugé (`trigger_until`, `pressing_since`).
- **Justification** : DEC-073 n'écrit aucune condition de sortie ; DEC-074 : « multipliera la cote du seul tirage d'engagement, jamais la course » ; le tirage ne lit pas `TRIGGER_S` (`defense.py:519` contre `:523`) ; la condition « attend une sortie par condition » apparaît le 18/12/2026 (`NEXT_ACTIONS.md`, `17cbc09` ; `DETTES.md`, D-35) sans citation du propriétaire ; boucle `L08b-d` -> D-35 -> `L142` -> `L08b-d` (colonne « Attend » du tableau, `DETTES.md`, `L142`) ; DEC-126 : une référence bâtie sur une durée fixe de 5 s peut rendre la bande intenable pour toute règle de sortie.
- **Alternatives** : `L08b` attend une sortie par condition (rejetée : condition absente de DEC-073, interblocage de la phase 2) ; lot porteur de D-35 nommé maintenant (rejetée : cause non établie, anticipe `L142`) ; `L08b-d` retiré des prérequis de `L142` (rejetée : DEC-086) ; style sur la durée du pressing (rejetée : valeur cible, DEC-073, DEC-074).
- **Risques** : effet du style mesuré sous la fenêtre fixe de 5 s ; série de 200 matchs du `L08b` à rejouer si une sortie par condition est adoptée plus tard (environ 40 min de machine, pas de code à refaire) ; suiveurs qui gardent un receveur hors d'atteinte un peu plus nombreux chez les équipes Pressing tant que D-35 est ouverte (ordre de grandeur de Fred, + 2,5 à + 5 % relatif, extrapolé de la cote, non mesuré) ; hypothèse écrite de DEC-073 (« `L08c` supprime `TRIGGER_S` ») démentie par DEC-079.
- **Critères d'arrêt** : ceux de DEC-073 pour le `L08b`, inchangés ; le rapport du `L08b` dit que son effet est mesuré sous la fenêtre fixe ; à la lecture : aucun prérequis de `L08b-d`, `L44`, `L162b` ne pointe vers une dette dont le lot porteur dépend de `L142` ; contrat de `L142` refusé s'il juge une métrique liée au pressing contre une référence à fenêtre fixe sans le dire.
- **Niveau** : 3 (Fred) ; décision du propriétaire.
- **Statut** : validée par le propriétaire le 18/12/2026 : « Option 1 comme Fred »
- **Historique** :
  - 18/12/2026, proposée par Fred (niveau 3) au diagnostic de la chaîne de blocage `L08b` / DEC-073 ; validée par le propriétaire (option 1).

### DEC-128 — `L08d` : suiveurs du pressing engagés par la course (temps d'arrivée contre temps de passe), joueurs restés derrière à la perte alignés sur 09g ; `FOLLOW_M` gardé pour les receveurs et leur lâcher (dette) (validée par le propriétaire)
- **Date** : 18/12/2026
- **Ticket** : v2-realisme/L08b-d (partie `L08d`, phase 1, systémique)
- **Question** : par quelles conditions individuelles remplacer `FOLLOW_M` et `REST_DEFENDERS` dans le suivi du pressing d'équipe, en gardant un tirage d'engagement Teamwork unique pour la cote du style (DEC-127) ?
- **Décision** : tirage d'engagement Teamwork inchangé (`defense.start_team_press`, `follow_probability`), seul point du style ; une nouvelle affectation d'un suiveur à un receveur n'a lieu que si son temps d'arrivée à son point de marquage côté ballon (`movement.time_to_reach_s`, délai de réaction d'Anticipation compté seulement là où le mouvement le paie : au contre-pressing, le reste du délai depuis la perte, `cerveau.think` gardant l'action offensive pendant ce délai ; aux déclencheurs, aucun) est au plus le temps de passe du porteur au receveur (`possession.pass_travel_s`), sans marge ; elle remplace l'exclusion des joueurs à plus de `FOLLOW_M` du ballon à la perte ; un suiveur déjà affecté à ce receveur n'est pas retesté (aucune sortie nouvelle) ; à la perte, les `rest_defense_count` joueurs de champ les plus reculés (règle 09g de la possession, entre 2 et 4) ne suivent pas, à la place des `REST_DEFENDERS` fixes ; Positioning non lu ; `FOLLOW_M` gardé pour la liste des receveurs et leur lâcher (dette, lot porteur à nommer à la porte 1, `L142`) ; aucune constante nouvelle.
- **Justification** : 26,6 % des courses des suiveurs gagnées (sonde du L163, 100 matchs, PC), 76 % des courses à plus de 6 m de leur point à l'entrée du `L08c` ; le rayon côté receveurs sert aussi à lâcher le receveur suivi : y toucher, c'est toucher la sortie du pressing (D-34, D-35) ; une seule règle « qui reste derrière » (09g, `defense.rest_defense_count`).
- **Alternatives** : A complète, rayon remplacé aussi côté receveurs (rejetée : troisième essai de sortie, risque D-35) ; B, porte Positioning (rejetée : hors du rôle de l'attribut, R1, double couche avec 09g et 10b) ; C, rayon seul (rejetée : deux règles des joueurs restés derrière) ; temps de contrôle du receveur ajouté (rejetée : terme nouveau).
- **Risques** : couverture du presseur en baisse ; pressing trop affaibli si le temps de passe est court (sonde d'entrée avant le code) ; délai de réaction : vérifié au lancement (payé à la perte, pas aux déclencheurs).
- **Critères d'arrêt** : 100 matchs appariés, graines 0 à 99, PC, 18 processus ; courses gagnées par les suiveurs nouvellement affectés en hausse (IC95 hors de 0) ; part des nouvelles affectations à plus de 6 m de leur point en baisse ; compacité autour du ballon et couverture du presseur dans ± 5 % ; buts, tirs et face-à-face en témoins (± 5 %) ; échec : arrêt, retrait, retour au propriétaire, sans seconde version.
- **Niveau** : 3 (Fred) ; décision du propriétaire.
- **Statut** : validée par le propriétaire le 18/12/2026 : « A comme Fred »
- **Historique** :
  - 18/12/2026, proposée par Fred (niveau 3) au lancement du `L08d` ; option A validée par le propriétaire. Candidat de Fred pour la dette `FOLLOW_M` (`L149`) écarté : reporté après la calibration (DEC-082) ; lot porteur à nommer à `L142`.

### DEC-129 — `L08d` clos sans correction ; couverture du presseur absente dans la moitié adverse nommée cause probable des trois échecs à signature identique ; aucune règle sur les suiveurs avant la porte 1
- **Date** : 18/12/2026
- **Ticket** : v2-realisme/L08b-d (partie `L08d`, phase 1, systémique) ; concerne `L142`, D-34, D-35, D-36
- **Question** : après l'échec de DEC-128 (C3 manqué, même signature que `L08c` et `L170`), que faire du `L08d` et du lot `L08b-d` ?
- **Décision** : (1) `L08d` clos sans correction, code retiré (`v2engine/`, `tests/`, `docs/REGISTRE_COUCHES_V2.md` identiques à `b41d054`), patch gardé (`.scratch/v2-realisme/mesures/L08d-code-retire.patch`) ; (2) diagnostic de lecture demandé par le propriétaire avant la clôture (`.scratch/v2-realisme/mesures/L08d-diagnostic-couverture.md`) : le rôle `COUVERTURE` n'existe que porteur dans la moitié défendue (`v2engine/defense.py:681-682`, constante validée par le propriétaire le 30/10/2026 au `v2-collectif/07`, avant le pressing d'équipe) ; couverture de base environ 0,78 en moitié propre contre 0,32 à 0,45 en moitié adverse (strates du `L170`) ; la perte des règles retirées s'y concentre ; la compacité monte aussi en moitié propre (question distincte) ; (3) dette D-36, lot porteur à nommer à `L142`, avec deux questions actionnables (Q1 couvreur du presseur haut, réponses A, B, C et leur suite ; Q2 compacité) et une sonde de rôle sur l'ellipse, hypothèse écrite (DEC-108) ; (4) aucune règle d'entrée ou de sortie des suiveurs avant que la porte 1 ait tranché Q1 ; `FOLLOW_M` et `REST_DEFENDERS` restent (D-17, D-19) ; (5) `L08b` démarre sur le tirage d'engagement existant (DEC-127), son rapport dit que les suiveurs ne sont pas filtrés ; (6) le contrat de `L142` ne redéfinit pas la compacité autour du ballon ni la couverture du presseur pour faire passer une règle sur les suiveurs ; l'avis de Fred sur la référence (DEC-127, point 4) est nuancé : la référence porte une fonction réelle, pas seulement un défaut.
- **Justification** : trois règles différentes, même signature (`L08c` + 5,9 % / - 6,0 % ; `L170` + 6,0 % / - 5,8 % ; `L08d` + 5,3 % / - 6,4 %) ; pressings suivis d'une récupération en 5 s - 18 % au `L08d` (événement, pas géométrie) ; strates du `L170` : moitié adverse - 0,15 à - 0,30, moitié propre - 0,04 à + 0,06 sauf une strate de 2 % ; DEC-108 (pas de diagnostic sans hypothèse actionnable).
- **Alternatives** : décomposition par strate du `L08d` (rejetée : ne change pas la décision de clore) ; redéfinir les métriques ou la référence (rejetée : masquerait une fonction absente) ; seconde version avec le temps de contrôle (rejetée sans décision du propriétaire, échec probable sans couvreur haut) ; garder seulement `rest_defense_count` (rejetée : effet non séparé, seconde version) ; ticket « couvreur haut » maintenant (rejetée : juste-à-temps, anticipe `L142`).
- **Risques** : cause non isolée pour le `L08d` (rattachement par la signature) ; part du bloc, des compensations et des indisciplinés dans la couverture haute inconnue ; courses lointaines un peu plus nombreuses chez les équipes Pressing au `L08b` (+ 2,5 à + 5 % relatif, ordre de grandeur de Fred, non mesuré) ; série du `L08b` à rejouer si une règle sur les suiveurs est adoptée plus tard.
- **Critères d'arrêt** : `v2engine/`, `tests/`, `docs/REGISTRE_COUCHES_V2.md` identiques à `b41d054` ; D-36 inscrite avec son lot porteur « à nommer à `L142` » ; leçon en section 9 de `docs/agents/revision-feuille-de-route.md` ; aucun prérequis du `L08b` vers D-36.
- **Niveau** : 3 (Fred) ; décision du propriétaire.
- **Statut** : validée par le propriétaire le 18/12/2026 : « avant de clore L08d, un diagnostic de lecture qui vérifie la ligne de Fred, identifie ce qui produit réellement la couverture, et écrit la question pour la porte 1 sous forme actionnable. Puis clore L08d, puis L08b. »
- **Historique** :
  - 18/12/2026, proposée par Fred (niveau 3) après l'échec du `L08d` (DEC-128) ; diagnostic de lecture fait avant la clôture, à la demande du propriétaire ; origine de la condition « moitié propre » trouvée (`v2-collectif/07`, 30/10/2026), inconnue dans l'avis de Fred.

### DEC-130 — `L08b` clos sans correction : style Pressing sans contraste mesurable sur une base d'engagement saturée ; lot `L08b-d` clos sans correction ; dette D-37 (validée par le propriétaire)
- **Date** : 18/12/2026
- **Ticket** : v2-realisme/L08b-d (partie `L08b`, phase 1, systémique) ; concerne `L142`, D-36
- **Question** : après l'échec de C2 (récupérations dans le tiers adverse des équipes Pressing 5,79 -> 5,72, - 1,3 %, IC95 de l'écart [- 0,61 ; + 0,47] ; 200 matchs appariés, PC), que faire du `L08b` et du lot `L08b-d` ?
- **Décision** : (1) `L08b` clos sans correction ; code retiré (`v2engine/`, `tests/`, `scripts/bench_series.py` et sa neutralisation `L08b`, `docs/REGISTRE_COUCHES_V2.md` identiques à `b41d054`), patch gardé (`.scratch/v2-realisme/mesures/L08b-code-retire.patch`) ; (2) lot `L08b-d` clos sans correction (`L08d`, DEC-129 ; `L08b`), compté comme prérequis rempli de la porte 1 (`L142`) ; (3) dette D-37 (« base pressing saturée à environ 87 %, style Pressing invisible », formulation du propriétaire du 18/12/2026 ; distincte de D-36, couverture du presseur absente dans la moitié adverse, `v2engine/defense.py:681-682`, vérifié) : cause probable, base d'engagement saturée (part des éligibles engagés 0,868 chez les équipes Pressing et 0,879 chez les autres, passes laissées par action défensive 6,11 et 6,18) ; lot porteur à nommer à `L142` ; hypothèse de reprise : patch rejoué tel quel seulement si l'engagement de base descend sous environ 0,7 après la porte 1 et D-36, C2 dimensionné par un calcul de puissance avant la série, garde « récupérations hautes de l'adversaire » déclarée ; base encore saturée -> emplacement du levier soumis au propriétaire (déclencheurs exclus par DEC-073) ; (4) + 9 % de récupérations hautes chez les adversaires des équipes Pressing (4,70 -> 5,12, IC [+ 0,08 ; + 0,76]) non établi (z environ 2,4, 24 indicateurs lus, ne passe pas Bonferroni), noté dans D-37.
- **Justification** : critère d'arrêt de DEC-073 ; C1 tenu (engagés par pressing 7,45 -> 7,57, IC [+ 0,10 ; + 0,14]) et C3 tenu (équipes sans le style : engagés + 0,1 %, pressings d'équipe - 0,0 %, contre-pressings - 0,8 %), mais + 1,3 point d'engagement seulement, conforme au calcul (0,87 -> 0,885 à L = 1,15) ; effet attendu sur C2 environ + 0,09 récupération par match contre une demi-largeur d'IC d'environ 0,54 à 200 matchs (de l'ordre de 7 000 matchs pour le voir) ; écart d'engagement entre équipes Pressing et non Pressing - 0,106 -> + 0,004 par pressing : le style comble l'écart d'effectif sans créer de contraste.
- **Alternatives** : garder le code et déclarer C2 hors d'atteinte (rejetée : critère réécrit après la série, constante sans effet démontré) ; dose plus forte L^k (rejetée : seconde version exclue par DEC-073, L de 2 à 3 nécessaire, volume visé) ; diagnostic du + 9 % d'abord (rejetée : DEC-108, décision inchangée).
- **Risques** : cause de D-37 non isolée ; compte des pressings lancés (environ 410 par équipe et par match) non vérifié (épisodes ou relances) ; le + 9 % pourrait être réel (dommage évité par le retrait).
- **Critères d'arrêt** : diff vide contre `b41d054` sur `v2engine/`, `tests/`, `scripts/bench_series.py`, `docs/REGISTRE_COUCHES_V2.md` ; D-37 inscrite avec son hypothèse ; leçon « calcul de puissance avant de déclarer un critère d'effet » en section 9 de `docs/agents/revision-feuille-de-route.md` ; suite complète au compte attendu.
- **Niveau** : 3 (Fred) ; décision du propriétaire.
- **Statut** : validée par le propriétaire le 18/12/2026 : « A, retirer (Recommandé) » ; lot compté comme prérequis de la porte 1 : « Oui, prérequis rempli (Recommandé) »
- **Historique** :
  - 18/12/2026, proposée par Fred (niveau 3) après l'échec de C2 du `L08b` ; option A et prérequis de la porte 1 validés par le propriétaire.

### DEC-131 — Diagnostic « base pressing » (`L171`) avant toute nouvelle version du style Pressing ; aucune série du style avant lui ; aucune dose au-delà de DEC-073 ; règle reprise par l'expert (décision du propriétaire)
- **Date** : 18/12/2026
- **Ticket** : projet/suite-L08b (après la clôture du lot `v2-realisme/L08b-d`) ; crée `v2-realisme/L171`
- **Question** : après DEC-130 (style Pressing invisible, base d'engagement saturée, D-37), que faire avant de revenir au style Pressing ?
- **Décision** : (1) D-37 formulée « base pressing saturée à environ 87 %, style Pressing invisible », lot porteur à nommer à la porte 1, patch rejoué seulement si l'engagement de base descend sous environ 0,7 (fait au `L08b-d`) ; (2) ticket `L171`, diagnostic « base pressing » (pourquoi 87 %, constantes et attributs, distribution par équipe, marge nécessaire pour un style visible), phase 1, avant `L142`, dérogation à DEC-108 point 1 ; (3) aucune série du style Pressing avant la livraison de `L171` ; (4) aucune dose de style au-delà de DEC-073 (levier de 2 ou 3, L^k) : saturation et buff ; (5) `defense.py:681-682` (couverture du presseur seulement porteur dans la moitié défendue) vérifié et cité avant D-36 et D-37 (fait au `L08b-d`) ; (6) règle permanente : les points (3) et (4) sont des refus automatiques de l'expert (`.claude/agents/expert.md`, refus 6) et une règle de gouvernance (`docs/NEXT_ACTIONS.md`).
- **Justification** : DEC-130 (+ 1,3 point d'engagement à L = 1,15 sur une base de 0,87 ; C2 hors d'atteinte par la puissance) ; une dose plus forte viserait un volume sur une base saturée (rustine).
- **Alternatives** : laisser D-37 attendre son lot porteur sans diagnostic (DEC-108 point 1 ; écartée par le propriétaire) ; diagnostic après la porte 1 (écartée : placement « Phase 1, avant L142 »).
- **Risques** : porte 1 retardée d'environ 2 h.
- **Critères d'arrêt** : `L171` créé avec son hypothèse actionnable (DEC-108 point 3) ; refus 6 dans `.claude/agents/expert.md` ; règle de gouvernance dans `docs/NEXT_ACTIONS.md` ; tableau des tickets à jour.
- **Niveau** : décision du propriétaire (sans avis de Fred).
- **Statut** : validée par le propriétaire le 18/12/2026 : « Crée un ticket diagnostic « base pressing » avant toute nouvelle version du style : pourquoi l'engagement de base est à 87 %, quelles constantes/attributs, distribution par équipe, headroom nécessaire pour un style visible. Ne pas relancer de série de style Pressing avant ce diagnostic. Ne pas augmenter la dose (2 ou 3) : saturation/buff. » ; placement : « Phase 1, avant L142 (Recommandé) »
- **Historique** :
  - 18/12/2026, décision du propriétaire après la clôture du `L08b-d`.

### DEC-132 — `L162b` : clôture en dette nommée, côté faible resserré en largeur rattaché à `PER-01` (validée par le propriétaire)
- **Date** : 18/12/2026
- **Ticket** : v2-realisme/L162b (phase 1, mesure seule)
- **Question** : au vu de la sonde (100 matchs, PC), clore le lot en dette nommée, rejouer les graines 100 à 199 (clause « ambigu ») ou ouvrir une autre cause ?
- **Contexte** : R1 fausse (ailier opposé à plus de 15 m de tout défenseur : écart médian 6,6 m en longueur, 17,4 m en largeur) ; R2 fausse (défenseur le plus proche à moins de 0,5 m/s vers le receveur au départ 59,7 % [58,7 ; 60,8], seuil 60 % ; receveur libre à la réception 17,2 %, seuil 50 % ; la défense regagne 6,3 m pendant le vol) ; R3 fausse (plus proche : milieu du côté faible 52,7 %, latéral 29,2 %, autre 18,1 %, seuil 50 %) ; latéral et milieu du côté faible à environ 5 m de l'axe ; cause du resserrement déjà nommée au `L96` (`BLOCK_SHIFT`, `SLIDE_FAR_TUCK`, garde de 1 m, D-16) et traitement fixé par DEC-105.
- **Décision** : clôture en dette nommée selon la suite déclarée (DEC-084), partie correctif retirée ; pas de rejeu (R2 est une conjonction dont la seconde condition est à 33 points de son seuil : aucun rejeu ne peut la rendre vraie) ; dette D-39 rattachée à D-16, lot porteur `PER-01` (DEC-105), relue à `L142` en non-régression.
- **Justification** : l'effet que visait la lecture du renversement (receveur libre à l'arrivée) est absent ; la seule cause lisible est déjà gouvernée par DEC-105.
- **Alternatives** : rejeu 100 à 199 (sans issue décisive possible) ; correctif du placement du côté faible maintenant (contraire à DEC-105) ; cible « 5 m de l'axe » (mesure actuelle, pas un repère).
- **Risques** : défaut de lecture du renversement clos trop tôt, si le témoin à `L142` le contredisait ; repère réel conditionnel (largeur ballon sur une aile) non trouvé.
- **Critères d'arrêt** : à `PER-01`, largeur de l'équipe qui défend en défense placée, ballon dans un couloir extérieur (100 matchs, graines 0 à 99, PC, critère déclaré avant la série) : dans la bande réelle 35 à 48 m, dette acceptée ; sous 35 m, ticket « biais doux » (DEC-105) avec garde de ± 5 % sur la compacité autour du ballon et la couverture du presseur.
- **Niveau** : 3 (Fred), confiance élevée sur la clôture, moyenne sur la dette
- **Statut** : validée par le propriétaire le 18/12/2026 : « Clore maintenant (Recommandé) »
- **Historique** :
  - 18/12/2026, proposée par Fred (niveau 3) ; validée par le propriétaire (« Clore maintenant (Recommandé) »).

### DEC-133 — `L171` : base pressing, aucun correctif du tirage ; D-37 reformulée (style à poser hors du tirage d'engagement) ; relances versées à D-36 (validée par le propriétaire)
- **Date** : 18/12/2026
- **Ticket** : v2-realisme/L171 (phase 1, mesure seule)
- **Question** : H1 et H2 établies (suite « positif » écrite avant la série), mais Q4 et la lecture C montrent qu'aucun correctif du tirage ne rend le style Pressing visible : quel correctif proposer, ou aucun ?
- **Contexte** : 100 matchs appariés, PC : part engagée 0,873 = probabilité moyenne au tirage 0,873, Teamwork effectif médian 70 (H1) ; 53,4 % des pressings lancés pendant un épisode actif, 2,15 tirages par épisode, 237 épisodes de 8,3 s par équipe et par match (H2) ; engagement par club de 0,775 à 0,930 ; avec les suiveurs, récupérations dans le tiers adverse + 1,01 (IC [+ 0,54 ; + 1,48]), écart d'engagement nécessaire pour un effet détectable à 200 matchs 0,67 contre + 0,035 au plus avec le levier de DEC-073 (facteur 19, au minimum) ; par pas d'épisode, 7,37 engagés disponibles, 2,71 receveurs à 15 m, 2,76 suiveurs réalisés (C vraie).
- **Décision** : aucun correctif ; clôture sans ticket (DEC-108 point 1) ; D-37 reformulée (la base n'est pas la cause de l'invisibilité, le pressing réalisé est limité par les receveurs proches ; patch du `L08b` abandonné comme piste, condition « sous 0,7 » retirée ; emplacement du style au propriétaire au contrat de `L142`, parmi les grandeurs non saturées : fréquence des déclenchements, hauteur, rayon ou orientation sur l'homme, durée de l'épisode) ; constat H2 versé à D-36 (chaque relance refait le tirage, redonne `TRIGGER_S` à l'épisode et vide `followed`, `v2engine/defense.py:519-520` : cause candidate des sauts de cible, à mesurer).
- **Justification** : C et Q4 concordent ; aucun repère réel trouvé pour une autre forme de `_FOLLOWS` ; baisser la base retirerait des suiveurs (même signature que `L08c`, `L170`, `L08d`) sans rendre le style visible.
- **Alternatives** : décision par pressing (tirage par épisode) maintenant : motif D-36, cause non établie ; nouvelle forme de `_FOLLOWS` : sans repère, constante nouvelle, invisible ; style posé tout de suite sur le déclenchement ou le rayon : phase 1 non close, choix du propriétaire.
- **Risques** : style Pressing absent plus longtemps ; relances instables laissées en place jusqu'au diagnostic de D-36 ; réalisme de la base 0,87 non confirmé par un repère.
- **Critères d'arrêt** : au contrat de `L142`, D-36 et D-37 portent un lot porteur nommé et l'emplacement du style est choisi (ou reporté après `L82`) ; toute proposition de style montre avant le code, par une sonde, une grandeur non saturée et un effet attendu au-delà de 0,77 récupération haute par équipe et par match à 200 matchs (écart-type apparié 3,67, `L08b`) ; DEC-131 reste en vigueur jusqu'à ce choix.
- **Niveau** : 3 (Fred), confiance élevée sur l'absence de correctif du tirage, moyenne sur le rattachement à D-36
- **Statut** : validée par le propriétaire le 18/12/2026 : « A, rien dans le moteur (Recommandé) »
- **Historique** :
  - 18/12/2026, proposée par Fred (niveau 3) ; validée par le propriétaire (« A, rien dans le moteur (Recommandé) »).
  - 18/12/2026, réserve A1 de l'expert acceptée par le propriétaire (« Accepter A1 ») : la lecture C est qualifiée, sans changer la décision ; les comptes « suiveurs réalisés » (cumulatif depuis le dernier lancement) et « receveurs proches » (receveurs marqués compris) sont des majorants ; seul « engagés disponibles bien plus nombreux que les receveurs » est établi, et le tirage reste un facteur de qualité (proximité du suiveur choisi) ; la décision repose sur Q4 (facteur 19) ; si `L142` s'appuie sur C, il remesure les suiveurs actifs par pas contre les receveurs proches non marqués.

### DEC-134 — Audit de la feuille de route, lot 1 : dépendances des portes 2 et 3 complétées ; E01 annoté (validée par le propriétaire)
- **Date** : 18/12/2026
- **Ticket** : `projet/audit-lot1` (clôture hors chantier, aucun code moteur ; tableau `tickets-restants-2026.xlsx`, hors git)
- **Question** : les portes 2 (`L54`) et 3 (`L106`) attendent-elles tous les lots ouverts de leur phase ?
- **Contexte** : `L54` attendait `L20, L23, L52, L152, L164` seulement ; `L99`, `L93`, `L65`, `L55` et `L57` sont en phase 2 et ouverts. `L106` n'attendait pas `L56` (phase 3, ouvert). `E01` (« Écran et mise en scène, en parallèle ») attend `L49`, `L86` et `L89`, tous d'après la calibration.
- **Décision** : `L54` attend `L20, L23, L52, L55, L57, L65, L93, L99, L152, L164` et passe en vague 3 (`L57` est en vague 2) ; `L106` attend aussi `L56` ; fiches `L54` et `L106` alignées (« Blocked by »). `E01` reste dans sa section (écran hors de l'ordre des phases, `CLAUDE.md`), annoté « attend des lots d'après la calibration » : il ne démarre qu'après `L82`, comme `E02` à `E06` et `E09` qui l'attendent en chaîne.
- **Justification** : une porte mesure sa phase entière (règle 1, `L136`) ; aucune dépendance ajoutée ne pointe vers une phase ultérieure.
- **Niveau** : propriétaire (décision d'audit du 18/12/2026).
- **Statut** : validée par le propriétaire le 18/12/2026 : « Ajoute à la colonne « Attend » de L54 les lots qui satisfont (a)+(b)+(c) » ; « E01 doit être « Après la calibration » ou annoté « attend des lots post-calibration » ».

### DEC-135 — Audit de la feuille de route, lot 1 : étiquette « Urgent » retirée de `L102` ; `L62` à `L64` notés (validée par le propriétaire)
- **Date** : 18/12/2026
- **Ticket** : `projet/audit-lot1`
- **Question** : un lot d'importance 3 rangé après la calibration peut-il rester « Urgent » ?
- **Contexte** : `L102` portait « Urgent » (visionnage du 09/12) en importance 3, après la calibration. `L100a2`, cité par l'audit, ne portait déjà plus l'étiquette dans la colonne « Urgent » (prémisse inexacte, aucun changement). `L62`, `L63` et `L64` sont en importance 3 mais avancés avant la calibration par DEC-099 ; leur colonne « Thème » était vide.
- **Décision** : colonne « Urgent » de `L102` vidée ; `L102` et `L100a2` restent après la calibration. `L62` à `L64` : importance 3 inchangée, note « avancés par DEC-099 du 17/12/2026 (CPA avant calibration) ; l'importance 3 n'est pas mise à jour » dans la Synthèse ; « Thème » aligné sur « Phase 5 », comme les autres lots de la phase.
- **Niveau** : propriétaire (décision d'audit du 18/12/2026).
- **Statut** : validée par le propriétaire le 18/12/2026 : « Décision d'audit : retirer l'étiquette « Urgent » (l'importance 3 prime) » ; « Ne pas changer l'importance ».

### DEC-136 — Audit de la feuille de route, lot 1 : SCURVE-01 non démarrable sans décision du propriétaire (validée par le propriétaire)
- **Date** : 18/12/2026
- **Ticket** : `projet/audit-lot1` ; `methode/SCURVE-01`
- **Question** : la colonne « Démarrable » du tableau peut-elle dire « Oui » pour un lot conditionnel non activé ?
- **Contexte** : le tableau disait « Oui » ; la fiche du lot et DEC-125 le disent non démarrable, activé sur seule décision du propriétaire. ATT-01c n'établit pas le besoin : écarts compatibles avec une croissance proportionnelle entre 60 et 85, sans distinguer une droite d'une courbe en S (Anticipation seule invisible au seuil).
- **Décision** : « Démarrable » = « Non — décision propriétaire » ; estimation 0 h au total (3 h + 15 h si activé, non budgétées) ; DEC-125 inchangée.
- **Niveau** : propriétaire (décision d'audit du 18/12/2026).
- **Statut** : validée par le propriétaire le 18/12/2026 : « SCURVE-01 : non démarrable sans décision propriétaire ; aucune preuve de nécessité (ATT-01c) ; 18 h conditionnelles non budgétées. »

### DEC-137 — Audit de la feuille de route, lot 1 : cible de calibration écrite depuis la moyenne du build staging (validée par le propriétaire)
- **Date** : 18/12/2026
- **Ticket** : `projet/audit-lot1`
- **Question** : de quel point part la cible de calibration de 2,7 buts par match ?
- **Contexte** : `docs/CAL_01_PROTOCOLE.md` et `docs/SANITY_BAND.md` écrivaient « 5,7 → 2,7 » (main, 100 matchs, post-L43b) ; DEC-118 a fixé la moyenne du build staging à 6,02 (100 matchs). Aucune occurrence dans les fiches `L80`, `L81`, `L82`, `L124`, `L144` ni dans `docs/NEXT_ACTIONS.md` ; D-01 (`docs/DETTES.md`) déjà juste. La justification de DEC-089 (« 5,7 buts ») reste telle quelle (historique).
- **Complète** : DEC-087 (justification et citation du propriétaire du 17/12/2026 « 5,7 → 2,7 », gardées telles quelles, historiques ; ligne d'historique de renvoi vers DEC-137 ajoutée le 18/12/2026, réserve A1 de l'expert acceptée par le propriétaire).
- **Décision** : écrire « staging 6,02 → 2,7 » (main 5,7 rappelé) dans les deux documents ; la cible 2,7 et la bande 2,3 – 3,2 ne changent pas.
- **Niveau** : propriétaire (décision d'audit du 18/12/2026).
- **Statut** : validée par le propriétaire le 18/12/2026 : « Corrige en « staging 6,02 → 2,7 » (source : DEC-118 […]) ».

### DEC-138 — Audit de la feuille de route, lot 2 : `L172` créé, sonde de rôle « couvreur du presseur » avant la porte 1 (validée par le propriétaire)
- **Date** : 18/12/2026
- **Ticket** : `projet/audit-lot2` (clôture hors chantier, aucun code moteur ; tableau `tickets-restants-2026.xlsx`, hors git) ; `v2-realisme/L172`
- **Question** : la porte 1 doit-elle trancher D-36 sur une sonde écrite le jour même, ou sur une sonde mesurée avant elle ?
- **Contexte** : DEC-129 demandait à `L142` une sonde de rôle sur l'ellipse de couverture avant de trancher Q1 (`.scratch/v2-realisme/mesures/L08d-diagnostic-couverture.md`, section 4). Prémisse vérifiée dans le code : le rôle `COUVERTURE` n'est attribué que porteur dans la moitié défendue (`v2engine/defense.py:681-682`) ; le seul autre couvreur attribué est le couvreur réservé d'une sortie de central (`_reserve_coverer`, `10b2`).
- **Décision** : `L172` créé, phase 1, après `L171`, avant `L142` (ordre `L171` → `L172` → `L142`), mesure seule, 2 h ; question « dans la moitié adverse, qui couvre le presseur, par rôle, avec quels attributs, et à quelle fréquence ? » ; catégories attitré / accidentel (suiveur, bloc, marquage, indiscipliné) / personne ; règle de décision : rôle absent et couverture accidentelle majoritaire → D-36 confirmée, `L173` activable à `L142` ; rôle existant mal affecté ou bloc majoritaire → D-36 requalifiée ; ambigu → sonde étendue (graines 100 à 199), pas de conclusion. Dérogation à DEC-108 point 1 (règle 3 du `L136`), valable pour ce seul ticket.
- **Niveau** : propriétaire (décision d'audit du 18/12/2026).
- **Statut** : validée par le propriétaire le 18/12/2026 : « Crée le ticket, phase 1 (Structure d'équipe et collectif), avant L142 (porte 1), mesure seule, 2 h ».

### DEC-139 — Audit de la feuille de route, lot 2 : `L142` étendu à 3 h, ordre du jour de la porte 1 et règle de sortie binaire (validée par le propriétaire)
- **Date** : 18/12/2026
- **Ticket** : `projet/audit-lot2` ; `v2-realisme/L142`
- **Question** : la porte 1 peut-elle trancher cinq dettes (D-34 à D-38) et ses métriques en 2 h, sans ordre du jour écrit ?
- **Contexte** : les commentaires de `L142` (DEC-127 à DEC-133) lui demandaient de « nommer le lot porteur » de D-34 à D-37, sans ordre ni règle de sortie ; D-38 avait `L142` pour seul porteur.
- **Décision** : `L142` passe de 2 h à 3 h ; attend `L171` (livré) et `L172` ; ordre du jour : (1) métriques de la porte 1 (seuils figés, graines 0 à 99, rejeu 100 à 199 si alerte) ; (2) D-36 sur le résultat de `L172` ; (3) D-35, D-34 et D-38 suivent le verdict sur D-36, sans décision séparée, et **aucune quatrième règle de sortie du pressing avant que le rôle couvreur existe** (leçon des `L08c`, `L170`, `L08d`) ; (4) D-37 sur le résultat de `L171`. Règle de sortie : chaque décision (D-34 à D-38) est inscrite ici ou dans `docs/DETTES.md` à la clôture, avec un verdict binaire (corriger, dette acceptée, retrait) ; pas de « à revoir plus tard ».
- **Niveau** : propriétaire (décision d'audit du 18/12/2026).
- **Statut** : validée par le propriétaire le 18/12/2026 : « Estimation : 2 h → 3 h (raison : cinq dettes + métriques de porte, pas deux heures) ».

### DEC-140 — Audit de la feuille de route, lot 2 : lots conditionnels `L173` (couvreur du presseur) et `L174` (style Pressing) ; D-34, D-35 et D-38 rattachées à D-36 (validée par le propriétaire)
- **Date** : 18/12/2026
- **Ticket** : `projet/audit-lot2` ; `v2-realisme/L173`, `v2-realisme/L174`
- **Question** : quel lot porte D-34 à D-38, maintenant qu'aucune dette ne doit garder une porte pour seul porteur (une porte n'est pas un lot correctif) ?
- **Contexte** : D-34 à D-38 avaient `L142` pour seul porteur (`docs/DETTES.md`). D-34, D-35 et D-38 sont des symptômes de D-36 (trois règles de sortie retirées avec la même signature, contacts liés aux suiveurs).
- **Décision** : `L173`, couvreur du presseur dans la moitié adverse, phase 2, 3 h 50, conditionnel, attend `L142` et `L172`, porteur de D-36 et de D-34, D-35, D-38 (« symptômes de D-36 ; ne pas traiter séparément ; pas de quatrième règle de sortie avant le rôle ») ; un rôle comme le couvreur existant, pas un seuil ; `L54` l'attend. `L174`, style Pressing visible sur une grandeur non saturée, phase 5, 3 h 50, conditionnel, attend `L171` (livré), `L142` et `L54` ; aucun buff, aucune dose (DEC-131, DEC-133) ; porteur de D-37 avec `L171`. Chaque lot est retiré si `L142` tranche sa dette « dette acceptée » (aucune ligne orpheline). Dérogation à DEC-108 point 1 (règle 3 du `L136`) pour ces deux tickets ; un seul conditionnel par lot porteur (DEC-108 point 2).
- **Portée** : la règle « aucune dette ne garde une porte pour seul porteur » est générale et délibérée (doctrine de l'audit : la porte est un rendez-vous, pas un fourre-tout) ; réserve A1 de l'expert tranchée par le propriétaire le 18/12/2026 : « option B. La règle générale est voulue — c'est la doctrine de l'audit (la porte est un rendez-vous, pas un four-tout). Ne restreins pas DEC-140 : garde la formulation générale et ajoute une ligne indiquant qu'elle est délibérée. » Cas restants : D-08 et D-12, sans lot candidat évident en phase 1 ou 2, inscrites « carrier à nommer — cas restant » dans `docs/DETTES.md`, avec un rendez-vous (porte 1 ou lot 3 de l'audit) ; aucun ticket créé.
- **Points de lancement** : Teamwork n'est lu par `L173` qu'après vérification de la carte des attributs et avis de Fred (il règle déjà l'engagement des suiveurs, `_FOLLOWS`) ; le couvreur existant lit Pace et Acceleration (temps d'arrivée), Anticipation (titulaire) et Positioning (place).
- **Niveau** : propriétaire (décision d'audit du 18/12/2026).
- **Statut** : validée par le propriétaire le 18/12/2026 : « Lot conditionnel « couvreur du presseur » […] Phase 2 (Défense), 3 h 50, conditionnel » ; « Lot conditionnel « Style Pressing » […] Phase 5 (Match complet et calibration), 3 h 50, conditionnel ».

### DEC-141 — Arbitrages d'audit du 18/12/2026, lot 2 : architecture de D-36 et de la porte 1 (validée par le propriétaire)
- **Date** : 18/12/2026
- **Ticket** : `projet/audit-lot2`
- **Question** : quels arbitrages structurants l'audit du 18/12/2026 pose-t-il sur le pressing et la porte 1 ?
- **Décision** (une entrée de synthèse ; détail dans DEC-138 à DEC-140) :
  - D-36 d'abord : le défaut est un rôle manquant (couvreur du presseur dans la moitié adverse), pas une quatrième règle de sortie du pressing ;
  - D-34, D-35 et D-38 rattachées à D-36 (lot `L173`), décidées avec elle à la porte 1 ;
  - `L172` créé avant `L142` (DEC-138) ;
  - `L142` étendu à 3 h, avec son ordre du jour et sa règle de sortie binaire (DEC-139) ;
  - deux lots conditionnels créés, `L173` (couvreur) et `L174` (style Pressing) (DEC-140) ;
  - base de calibration : staging 6,02 → 2,7 (rappel de DEC-137, inchangée) ;
  - alignements documentaires : `docs/PLAN_V2.md` (ligne de `L106`) aligné sur le tableau (`L56` ajouté, `L100a2` et `L37b` retirés) ; note « décision au lancement » ajoutée à `POOL-01` (100 paires ≈ 17 % de puissance ; 800 paires ou intervalle tranchés par le propriétaire au lancement ; calcul de puissance écrit avant la série ; estimation inchangée).
- **Niveau** : propriétaire (décision d'audit du 18/12/2026).
- **Statut** : validée par le propriétaire le 18/12/2026 : « inscris une entrée d'audit (DEC-xxx, « arbitrages d'audit du 18/12/2026 ») qui consigne en une entrée les décisions structurantes du lot 2 ».

### DEC-142 — Audit de la feuille de route, lot 3 : go/no-go de la calibration sur les buts à `L124` ; découpage de `L148` au lancement (validée par le propriétaire)
- **Date** : 18/12/2026
- **Ticket** : `projet/audit-lot3` (clôture hors chantier, aucun code moteur ; tableau `tickets-restants-2026.xlsx`, hors git) ; `v2-realisme/L124`, `v2-realisme/L148`
- **Question** : la calibration (`L80` à `L82`) peut-elle partir d'un moteur dont les buts restent loin de la cible ? Un lot de 6 h qui mêle diagnostic et correctif peut-il démarrer d'un bloc ?
- **Contexte** : `L124` ne portait aucune cible de buts (le lot 1 n'y avait rien trouvé à corriger, DEC-137) ; la règle de l'annexe des leviers (DEC-109) dit qu'un volume hors bande après la calibration signale un levier manquant. `L148` (6 h, au-delà du seuil de 4 h) décrit un diagnostic sans code puis un correctif « dans un ticket enfant ».
- **Décision** : (1) en tête de l'ordre du jour de `L124`, lecture du CAL-01 « buts par match » : au-dessus de 4,5, no-go (`L80` à `L82` ne démarrent pas ; diagnostic de levier manquant, référentiel CAL-01-LEVIERS, question actionnable et règle de décision écrites d'avance, financé par `RESERVE-CAL`) ; à 4,5 ou moins, go avec la cible staging 6,02 → 2,7 (rappel de DEC-137). Le go/no-go ne refuse pas la porte : il décide du démarrage de `L80`. (2) `L148` découpé au lancement en `L148a` (diagnostic, 2 h, mesure seule) et `L148b` (correctif, 4 h, conditionnel au verdict de `L148a`, retiré s'il est négatif), sur le modèle de `L157` (DEC-101) ; aucun des deux créé avant ; total inchangé (6 h) ; pas de code avant le diagnostic.
- **Niveau** : propriétaire (décision d'audit du 18/12/2026).
- **Statut** : validée par le propriétaire le 18/12/2026 : « si buts > 4,5 : pas de passage à L80–L82 ; diagnostic de levier manquant avant » ; « découpe au lancement en L148a (diagnostic, 2 h, mesure seule) et L148b (correctif, 4 h, conditionnel au verdict de L148a, retiré si le diagnostic est négatif), comme L157 ».
- **Complément** (réserve A2 de l'expert, acceptée par le propriétaire le 18/12/2026 : « A2 : option A — ajoute au ticket L124, comme règle binding pré-enregistrée ») : si l'intervalle à 95 % de la moyenne du CAL-01 (20 matchs) contient 4,5, la décision se lit sur la moyenne des 100 matchs de la porte `L124` (graines 0 à 99, déjà joués) ; si l'intervalle à 100 matchs contient encore 4,5, la décision revient au propriétaire, sans rejeu (graines 100 à 199) ni série supplémentaire sans son GO.

### DEC-143 — Audit de la feuille de route, lot 3 : réserve de calibration conditionnelle `RESERVE-CAL` (10 h) ; dette D-40 de re-calibration après les cartons (validée par le propriétaire)
- **Date** : 18/12/2026
- **Ticket** : `projet/audit-lot3` ; `methode/RESERVE-CAL`
- **Question** : où se finance un levier manquant découvert à `L124` ou après `L82` ? La calibration faite sans cartons ni infériorité numérique reste-t-elle juste après `L86` et `L91` ?
- **Décision** : (1) `RESERVE-CAL`, ligne budgétaire de 10 h conditionnelles, sur GO du propriétaire seulement, comme `RESERVE-VIS` (DEC-111) ; conditions : go/no-go négatif à `L124` montrant un levier manquant, ou calibration qui échoue à la bande de sanity après `L80` à `L82` ; contenu : diagnostic de levier, correctif, remesure ; sans activation, 0 h consommée. (2) Dette D-40 (`docs/DETTES.md`) : re-contrôle CAL-01 « buts/tirs » après `L86` et `L91` ; si dérive hors bande, correctif de volume ; porteur : CAL-01 (contrôle) après `L91`, lots `L86` et `L91` cités ; aucun ticket créé (DEC-108).
- **Point ouvert** : `L86` et `L91` sont rangés après la calibration ; l'échéance « avant de clore la phase 5 » de la demande ne peut pas s'appliquer telle quelle ; D-40 la lit « avant la clôture de `L91` », à confirmer par le propriétaire.
- **Niveau** : propriétaire (décision d'audit du 18/12/2026).
- **Statut** : validée par le propriétaire le 18/12/2026 : « Créer RESERVE-CAL (réserve de calibration, 10 h conditionnelles, activable sur GO seulement, comme RESERVE-VIS) » ; « Dette de re-calibration post-cartons : crée une dette nommée dans docs/DETTES.md ».
- **Source de la citation** : citation issue du prompt d'audit du 18/12/2026, lot 3 (texte exact fourni à l'expert au second passage).

### DEC-144 — Audit de la feuille de route, lot 3 : test de légitimité au contrat de `L23` et `L152` ; D-23, D-08 et D-12 selon DEC-140 (validée par le propriétaire)
- **Date** : 18/12/2026
- **Ticket** : `projet/audit-lot3` ; `v2-realisme/L23`, `v2-realisme/L152`
- **Question** : le « plafond d'engagement » de `L23` et l'« écart de risque gagnant / raté » de `L152` peuvent-ils être codés sans classement préalable ?
- **Décision** : (1) les contrats de `L23` et `L152` classent ces nombres avant le code : loi (fonction continue d'attributs, `paramètre de loi`), constante physique sourcée (`loi physique`), ou constante de réglage (rustine candidate) ; une constante de réglage sans attribut ni repère réel fait refuser le ticket (DEC-113) ; toute constante retenue est inscrite au registre `CON-01` (`docs/REGISTRE_CONSTANTES.md`). (2) D-23 : porte 2 pour seul porteur ; aucun lot candidat évident, inscrite « carrier à nommer — cas restant », rendez-vous au lancement de `L54`, sinon prochain lot d'audit. D-08 : `L65` écarté par écrit (il change la décision de l'arbitre assistant, pas la cause de la hausse des hors-jeu). D-12 : regroupement possible avec D-10 et D-24 sous un même instrument (candidat `scripts/sonde_hauteur_ligne.py`, à vérifier) ; « carrier à nommer — cas restant » maintenu. D-09 et D-10 inchangées (relectures aux portes, compatibles avec DEC-140).
- **Niveau** : propriétaire (décision d'audit du 18/12/2026).
- **Statut** : validée par le propriétaire le 18/12/2026 : « Écris que si c'est une constante de réglage sans attribut ni repère réel, le ticket est refusé (DEC-113) » ; « D-23 : […] applique la règle de DEC-140 ».
- **Source de la citation** : citation issue du prompt d'audit du 18/12/2026, lot 3 (texte exact fourni à l'expert au second passage).

### DEC-145 — Audit de la feuille de route, lot 3 : ménage documentaire, cellules numériques et totaux du tableau ; totaux conditionnels visibles (validée par le propriétaire)
- **Date** : 18/12/2026
- **Ticket** : `projet/audit-lot3`
- **Question** : le tableau et `docs/PLAN_V2.md` disent-ils le même état que les fiches ?
- **Décision** : (1) tableau : « 1 » en texte de `L124` (Nb tickets, Importance) et vague « 1 » en texte de `L164` remis en nombres ; Synthèse : total, dont réserves, dont conditionnels et hors conditionnels écrits (réponse du propriétaire du 18/12/2026 : `L173` et `L174` gardés à 3 h 50, marqués conditionnels, leur coût visible, à la différence de SCURVE-01, non activé, à 0 h) ; importance de `L174` alignée sur ses lots frères de style (`L09`, `L10`, `L12`, tous à 2) : 2 ; écart de totaux expliqué (le calcul « + 10 h 20 → 394 h 25 » de la demande est inexact : 2 h + 1 h + 3 h 50 + 3 h 50 = 10 h 40 et 382 h 05 + 10 h 40 = 392 h 45, total inscrit au lot 2 et égal à la somme de la table). (2) `docs/PLAN_V2.md` : ligne 7 (`L170` à `L174`, `L158`, `L160`, `L162`), ligne de `L54` (prérequis de DEC-134 et `L173`), statuts de `L158`, `L160`, `L162` et `L166` alignés ; autres écarts signalés au rapport sans correction.
- **Niveau** : propriétaire (décision d'audit du 18/12/2026).
- **Statut** : validée par le propriétaire le 18/12/2026 : « garde L173 et L174 à 3 h 50, marqués conditionnels, et rends les deux totaux visibles dans la Synthèse » ; « aligne l'importance de L174 sur les lots frères de style (L09, L10, L12) — si eux sont à 2, reste à 2 » ; « remets en nombres les cellules texte « 1 » de L124 (Nb tickets, Importance) et la vague texte de L164 ».
- **Source de la citation** : citation issue du prompt d'audit du 18/12/2026, lot 3 (texte exact fourni à l'expert au second passage).

### DEC-146 — Audit de la feuille de route, lot 4 : échéance et conséquence de la dette D-40 ; renvoi de CAL-01 (validée par le propriétaire)
- **Date** : 18/12/2026
- **Ticket** : `projet/audit-lot4` (clôture hors chantier, aucun code moteur) ; `v2-coach-et-gestion-de-match/L91`, `v2-realisme/L124`
- **Question** : quand se fait le recontrôle CAL-01 des buts et des tirs après les cartons (`L86`) et le jeu à dix (`L91`), et que se passe-t-il s'il est hors bande ?
- **Contexte** : DEC-143 avait laissé ouverte l'échéance « avant de clore la phase 5 », inapplicable (`L86` et `L91` sont rangés après la calibration) et lue « avant la clôture de `L91` ».
- **Décision** : (1) échéance confirmée : avant la clôture de `L91` ; (2) conséquence écrite d'avance : hors bande, un lot correctif est créé et placé immédiatement après `L91` dans « Après la calibration » (règle 2 du `L136`) ; réouverture explicite de la phase 5 possible seulement sur décision écrite et datée du propriétaire (règle 3) ; dans la bande, D-40 close sans correctif ; (3) même définition et même bascule qu'à `L124` (CAL-01, 20 matchs, graines 1 à 20 ; intervalle à 95 % qui contient une borne de la bande : lecture sur la série « après » de `L91`, déjà jouée, puis propriétaire, sans série supplémentaire sans son GO) ; (4) critère de clôture ajouté à la fiche `L91` ; (5) `docs/CAL_01_PROTOCOLE.md`, section 5 : renvoi « le seul test tiré de CAL-01 est le go/no-go de `L124` » (réserve A1 facultative de l'expert au lot 3).
- **Justification** : rouvrir en bloc la phase 5 après `L91` rouvrirait des lots sans rapport ; une dette sans conséquence écrite d'avance serait un vœu.
- **Alternatives** : réouverture en bloc de la phase 5 après `L91`, écartée par le propriétaire (« disproportionné »).
- **Systèmes concernés** : `docs/DETTES.md` (D-40), fiches `L91` et `L124`, `docs/CAL_01_PROTOCOLE.md`.
- **Niveau** : propriétaire (décision d'audit du 18/12/2026).
- **Statut** : validée par le propriétaire le 18/12/2026 : « Confirmé : échéance « avant la clôture de L91 ». » ; « si le contrôle CAL-01 (buts/tirs, même définition qu'à L124) est hors bande avant la clôture de L91 → un lot correctif est créé et placé immédiatement après L91 dans « Après la calibration » (règle 2) ; la réouverture explicite de la phase 5 reste possible, mais seulement sur décision écrite du propriétaire (règle 3). Si dans la bande → D-40 close sans correctif. »
- **Source de la citation** : citation issue du prompt d'audit du 18/12/2026, lot 4 (texte exact fourni à l'expert).

### DEC-147 — Audit de la feuille de route, lot 4 : ménage documentaire, totaux vérifiés, `PLAN_V2` et fiches alignés (validée par le propriétaire)
- **Date** : 18/12/2026
- **Ticket** : `projet/audit-lot4` (tableau `tickets-restants-2026.xlsx`, hors git)
- **Question** : les anomalies relevées au lot 3 sont-elles corrigées, et les totaux de la Synthèse tiennent-ils par somme ?
- **Décision** : (1) tableau : vagues de `L161`, `L165`, `L166` et `L167` remises en nombres ; astérisque « > 4 h » ajouté à `L152`, `L157` et `L161` (18 lots marqués ; la note disait 16 pour 15) ; aucune autre cellule numérique en texte ; phrase du lot 2 écrite deux fois dans le contexte de la Synthèse, doublon retiré ; (2) totaux vérifiés par somme de la table, cohérents : 119 lots, 185 tickets, 402 h 45, dont 25 h de réserve (`RESERVE-VIS`) et 17 h 40 conditionnelles (`L173`, `L174`, `RESERVE-CAL`), 385 h 05 hors conditionnels, 360 h 05 hors réserve et hors conditionnels ; (3) `docs/PLAN_V2.md` : `L143` retiré (DEC-080), y compris dans la liste de la phase 2 ; `L149` rangé après la calibration (DEC-082), comme au tableau ; `L49` retiré des prérequis de `L124` (reporté après la calibration, DEC-082 ; `L124` reste la porte 5) ; (4) fiche `L166` : rangée après la calibration, ne bloque plus la porte 1 ; (5) fiche `L09` : le bloc bas est couvert par le style Défensif (`13c`) ; le style Pressing est déclaré dans `v2engine/consignes.py` mais sans effet visible (`STYLE_LEVERS` vide, D-37) : `L174` le rend visible, il ne le crée pas.
- **Niveau** : propriétaire (décision d'audit du 18/12/2026).
- **Statut** : validée par le propriétaire le 18/12/2026 : « Les anomalies signalées sont acceptées et passent au lot 4 (vagues texte, `PLAN_V2.md`, fiche L166, astérisques « > 4 h », renvoi `CAL_01_PROTOCOLE.md:58`, vérification des totaux). »
- **Source de la citation** : citation issue du prompt d'audit du 18/12/2026, lot 4 (texte exact fourni à l'expert).

### DEC-148 — Audit de la feuille de route du 18/12/2026, lots 1 à 4, clos ; règles de gouvernance (validée par le propriétaire)
- **Date** : 18/12/2026
- **Ticket** : `projet/audit-lot4` ; lots `projet/audit-lot1` (`b9f41ea`), `projet/audit-lot2` (`e3e9225`), `projet/audit-lot3` (`a16982d`), `projet/audit-lot4`
- **Question** : quelles décisions structurantes l'audit laisse-t-il, et quelles règles de méthode en tire-t-on ?
- **Synthèse des décisions de l'audit** :
  - portes réparées : `L54` attend tous les lots ouverts de la phase 2, `L106` attend `L56` (DEC-134) ;
  - étiquettes : `L102` sans « Urgent », `E01` annoté (DEC-135) ;
  - `SCURVE-01` : « Non — décision propriétaire », 0 h tant que non activé (DEC-136) ;
  - cible de calibration écrite « staging 6,02 → 2,7 » (main 5,7) (DEC-137) ;
  - porte 1 : sonde `L172`, `L142` à 3 h avec ordre du jour et sortie binaire par dette, lots conditionnels `L173` (couvreur du presseur, phase 2) et `L174` (style Pressing visible, phase 5), arbitrages d'audit et règle « une porte n'est jamais seul porteur » (DEC-138 à DEC-141) ;
  - go/no-go de la calibration à `L124` (4,5 buts par match), lecture près du seuil sur l'intervalle à 95 % puis les 100 matchs de la porte ; `L148` découpé au lancement (DEC-142) ;
  - `RESERVE-CAL` (10 h conditionnelles) et dette D-40 (DEC-143), test de légitimité au contrat de `L23` et `L152`, D-23, D-08, D-12 (DEC-144), ménage du lot 3 (DEC-145) ;
  - D-40 : échéance « avant la clôture de `L91` » et conséquence écrite d'avance (DEC-146) ; ménage du lot 4 (DEC-147) ;
  - gouvernance : la présente entrée.
- **Décision (gouvernance)** :
  1. **Réserves de l'expert `FOND` ou `RÉDACTION`** (`.claude/agents/expert.md`, section « Seuils » et format des anomalies ; `docs/agents/validation-tickets.md`) : seules les réserves `FOND` remontent au propriétaire, une par une ; les réserves `RÉDACTION` sont corrigées par la session principale et vérifiées par l'expert au passage suivant, sans solliciter le propriétaire (application de la règle « les améliorations facultatives ne demandent pas d'acceptation »). Aucune décision du registre ne la contredit (la règle de délégation est DEC-017, ticket `L129` ; DEC-129 porte sur `L08d`) ; la ligne de `CLAUDE.md` « chaque réserve de l'expert est soumise au propriétaire une par une » reste à préciser (question au propriétaire) (levé le 18/12/2026 : voir « Complément (alignement de `CLAUDE.md`) » ci-dessous).
  2. **Décisions de niveau 3 de Fred regroupées aux portes** (`docs/agents/portes.md`, règle commune) : celles qui ne bloquent pas le ticket en cours sont inscrites au point « décisions de niveau 3 en attente » de la prochaine porte et soumises en une seule séance ; celles qui le bloquent restent posées une par une. **Contradiction signalée, non appliquée à `CLAUDE.md`** : sa ligne « **3** le ticket s'arrête et la question part au propriétaire » ne connaît pas de niveau 3 non bloquant ; tant qu'elle n'est pas alignée, elle prévaut et le regroupement ne s'applique pas (levé le 18/12/2026 : voir « Complément (alignement de `CLAUDE.md`) » ci-dessous). Texte minimal proposé au propriétaire : « **3** si la question bloque le ticket en cours, le ticket s'arrête et elle part au propriétaire (pas de saut au ticket suivant) ; sinon elle est inscrite au point « décisions de niveau 3 en attente » de la prochaine porte (`docs/agents/portes.md`) et soumise en une seule séance (DEC-148). »
  3. **Contrôle de clôture : légitimité, puissance, dénominateur** (`docs/agents/validation-tickets.md`, `.claude/agents/expert.md`) : tout nouveau seuil, durée ou marge est classé (loi, constante physique, constante de réglage) avant le code, une constante de réglage sans attribut ni repère réel est refusée (DEC-113) ; tout critère d'arrêt sur un volume ou un comportement déclare son calcul de puissance avant la série (sinon il n'est pas déclaré, ou la série est dimensionnée) ; toute métrique de ratio déclare son dénominateur avant la série. Coût annoncé : environ 10 min par ticket. Le contrôle qualité (`.claude/agents/controle-qualite.md`) n'est pas modifié : le contrôle revient à l'expert.
- **Complément (alignement de `CLAUDE.md`)** : décision du propriétaire du 18/12/2026, après la clôture du lot 4 : « Aligner CLAUDE.md ». La ligne « niveau 3 » de `CLAUDE.md` (section « Sous-agents », `fred`) reprend le texte minimal proposé au point 2 ; sur sa seconde décision du même jour (« Aligner aussi (Recommandé) »), la ligne de `CLAUDE.md` sur les réserves de l'expert (section « Délégations et réserves de l'expert ») ne soumet plus au propriétaire que les réserves `FOND`, les réserves `RÉDACTION` étant corrigées puis vérifiées par l'expert au passage suivant (point 1) ; le regroupement des questions de niveau 3 non bloquantes à la porte s'applique (`docs/agents/portes.md`, règle commune).
- **Questions laissées au propriétaire, sans ticket** : choix de `POOL-01` au lancement (environ 800 paires en tranches, ou 100 paires publiées avec leur intervalle, sans verdict binaire) ; décision de recalibration explicite (réouverture de la phase 5) si le contrôle de D-40 est hors bande.
- **Vérification finale** : aucun fichier de `v2engine/` dans le diff de l'audit (lots 1 à 4, depuis `d236f0c`) ; la branche se fusionne sans conflit dans `main` ; la fusion attend la porte 1 et le GO du propriétaire.
- **Niveau** : propriétaire (décision d'audit du 18/12/2026).
- **Statut** : validée par le propriétaire le 18/12/2026 : « Seules les `FOND` remontent au propriétaire, une par une. » ; « les décisions de niveau 3 qui ne bloquent pas le ticket en cours sont regroupées et soumises au propriétaire à la porte (ou à la fin d'une phase), en une seule séance » ; « tout critère d'arrêt portant sur un volume ou un comportement déclare, avant la série, le calcul de puissance (effet attendu vs incertitude à N matchs) » ; « toute métrique de ratio déclare son dénominateur avant la série ».
- **Source de la citation** : citation issue du prompt d'audit du 18/12/2026, lot 4 (texte exact fourni à l'expert).

### DEC-149 — Audit de la feuille de route, lot 5 : chaîne Pressing du 18/12/2026 (`L173` → `L175` → `L176` → `L174`) (validée par le propriétaire)
- **Date** : 18/12/2026
- **Ticket** : `projet/audit-lot5` (documentation seule, aucun fichier de `v2engine/`) ; `v2-realisme/L175`, `L176`, `L174`, `L142`, `L54`
- **Question** : dans quel ordre traiter le pressing (base, couvreur, sortie, style), pour que chaque étape soit mesurée avant et après et que le style ne se pose plus sur une base saturée ?
- **Contexte** : `L171` (DEC-133) : 87 % des éligibles s'engagent dans chaque pressing d'équipe, environ 33 min par match en épisode, levier de volonté 19 fois trop faible ; trois règles de sortie retirées avec la même signature (`L08c`, `L170`, `L08d`) faute de couvreur du presseur dans la moitié adverse (D-36) ; `L173` et `L174` créés conditionnels au lot 2 (DEC-140).
- **Décision** : (1) chaîne Pressing en quatre étapes, chacune conditionnelle au verdict de `L142` et mesurée avant et après (ordre corrigé par la réponse A3 ci-dessous ; la demande disait base → couvreur) : **couvreur** `L173` (inchangé) → **base** `L175` (loi d'engagement continue des suiveurs, phase 2, 4 h, attend `L142` et, en option (b), `L173`) → **sortie par condition** `L176` (phase 2, 2 h 30, attend `L175` et `L173`) → **style** `L174` (re-cadré : modificateur authored borné de la loi `L175` sur déclenchement, hauteur et rayon ; attend `L142`, `L54`, `L175`, `L173`, `L176` ; 3 h 50, importance 2) ; (2) question au propriétaire à `L142`, en effet à l'écran : (a) base saturée gardée et style sur déclenchement, hauteur et rayon seuls ; (b) chaîne complète (**recommandée**) ; (c) base désaturée sans style ; plus le statut de D-25 à D-28 (porteur `VIS-02` ou « carrier à nommer — cas restant » avec rendez-vous) ; (3) métriques pré-enregistrées de `L175` : PPDA (base 11–12, Pressing 8–9, bloc bas 13–14, pour information ; critère : ne baisse pas), part des joueurs qui pressent réellement par moment de pressing (25–40 %), durée des épisodes (médiane 4–6 s, queue ≤ 10–12 s, témoin dans `L175`, critère dans `L176`), récupérations hautes (8–12, témoin), décroissance avec la fatigue, `VIS-02` et `VIS-03` ; définition, dénominateur et calcul de puissance écrits avant la série (DEC-148) ; (4) interdits : aucun buff (DEC-131), aucun seuil (D-17, D-19), pas de Teamwork × 1,15, aucune quatrième règle de sortie ; (5) règles de décision binding : `L175` gardé si la part réellement engagée va vers sa bande sans dégrader la compacité ni la couverture et que le PPDA ne baisse pas (réponse 1 ci-dessous), sinon retrait, dette nommée, re-diagnostic ; `L176` : signature changée (bloc qui ne se desserre plus, presseur couvert, durée médiane des épisodes vers 4–6 s) → D-35 close et `TRIGGER_S` devient une loi, sinon D-36 mal résolue, re-diagnostic ; (6) `L54` attend `L175` et `L176` ; dettes : D-37 portée par `L171`, `L175` et `L174`, reformulée ; D-35 portée par `L176` ; D-19 scindée en D-19a (`TRIGGER_S`, `L176`) et D-19b (`HESITATION_S`, `OFFSIDE_OUT_S`, `REST_DEFENDERS`, `PER-01`) ; D-17 inchangée (rattachée à D-36, pas touchée avant `L172`) ; (7) tableau : `L173` (vague 1, rang 36), `L175` (vague 2, rang 41, après `L173` qu'il attend), `L176` (vague 3, rang 43), `L54` (vague 4, rang 44) ; conditionnels 24 h 10, total 409 h 15, hors conditionnels 385 h 05 (inchangé, l'ajout étant entièrement conditionnel), 360 h 05 hors réserve ; broutilles : onglet « Fait », « staging 6,02 → 2,7 » ; Synthèse, `L171` : « suite : L172, puis porte 1 (L142) ».
- **Prémisses de la demande corrigées** (signalées, pas forcées) : hors conditionnels 385 h 05 et non 391 h 35 (= 409 h 15 − l'ancien 17 h 40) ; `L176` ne peut pas être rangé avant `L173`, qu'il attend ; couverture du presseur « ~60 % » = toutes moitiés (0,604), « 23 % » = 0,235 avec la règle du `L170` retirée, base en moitié adverse 0,32 à 0,45 (défense placée 0,334), témoin de la moitié propre ≈ 0,78 ; PPDA du moteur ≈ 6,1 (« passes laissées par action défensive » du `L08b`, définition à rapprocher), donc sous la bande de base : désaturer le fait monter, pas baisser ; « la base, sans elle le style reste invisible » : `L171` établit que la base seule n'explique pas le style invisible (aucune base atteignable ne rend visible un levier de volonté) ; l'intérêt de `L175` pour le style reste à établir par la sonde de non-saturation de `L174` ; `L175` affectait aussi le rôle couvreur, que `L173` crée : frontière écrite (une seule couche) ; part des joueurs engagés (réserve A1 de l'expert) : compter les joueurs qui pressent réellement donne déjà 37,6 % au plus (presseur et 2,76 suiveurs par pas, majorant, `L171`), dans la bande ; seule la part des volontaires au tirage (74 à 87 %) est saturée ; fait versé à l'option (b) de `L142`.
- **Avis de Fred** (niveau 3, 18/12/2026) : Q1, PPDA défini dans `docs/INDICATEURS_V2.md` avant la série, sens « ne baisse pas » ; bande 11–12 informative (le PPDA dépend aussi de la relance et de la passe) ; récupérations hautes 8–12 incompatibles avec une désaturation, témoin en bande. Q2, prérequis de `L176` = critère de `L173` atteint (niveau du témoin de la moitié propre, même définition, ± 5 %), 85 % étant un seuil sans repère. Q3, consigne d'équipe réservée dans `L175`, branchée par `L174` seul ; fatigue lue seulement par le temps d'arrivée (sinon double comptage) ; score et minute réservés au ticket coach.
- **Réponses du propriétaire** (18/12/2026, sur l'avis de Fred, chacune « A ») : (1) « Critère = le PPDA ne baisse pas (IC de l'écart pas entièrement sous 0) ; 11–12 en information seulement ; définition du PPDA écrite dans INDICATEURS_V2 avant la série. » ; (2) « Témoin en bande (8–12), jamais cible avant L80 ; une baisse réelle des récupérations hautes est attendue et ne bloque pas L175. » ; (3) « Prérequis = couverture en haut au niveau de la moitié propre (critère de L173, même mesure, ±5 %) ; 85 % reste un repère indicatif. » ; (4) « Consigne → L174 ; fatigue lue seulement par le temps d'arrivée (« peut-il arriver avant la passe ? ») ; score et minute → ticket coach. Une couche par comportement. » Appliquées dans `L175` et `L176`.
- **Réserves FOND de l'expert à la clôture du lot** (passage 1, APPROVED_WITH_RESERVATIONS), soumises une par une avec l'avis de Fred (niveau 3 : d'accord avec l'expert sur les quatre), réponses du propriétaire du 18/12/2026 : A1, numérateur de la part engagée : « Joueurs qui pressent (Recommandé) » (deux bases écrites ; retour au propriétaire avant le code si la remesure la place déjà dans 25–40 %) ; A2, durée des épisodes : « Témoin L175, critère L176 (Recommandé) » ; A3, ordre : « L175 attend L173 (Recommandé) » (couvreur → base → sortie → style en option (b), sans heure de plus ; en option (c) ou D-36 en dette acceptée, le risque d'un bloc desserré sans couvreur reste entier, écrit dans `L175`) ; A4, périmètre : « Suiveurs seuls (Recommandé) » (le presseur garde sa loi ; frontière avec `L173` tranchée à son lancement avec Fred contre la carte ; usages de `FOLLOW_M` `:531` et `:747` nommés, D-17 mise à jour à la clôture de `L175` ; contrôle de l'effet cumulé Teamwork et Work Rate au contrat). Règle de décision de `L175` : part réellement engagée vers 25–40 %, PPDA qui ne baisse pas, compacité et couverture dans ± 5 %.
- **Niveau** : propriétaire (décision d'audit du 18/12/2026).
- **Statut** : validée par le propriétaire le 18/12/2026 : « le pressing se traite en chaîne base → couvreur → sortie par condition → style, chaque étape mesurée avant/après » ; « L175 — « Loi d'engagement continue du pressing » (phase 2, 4 h, conditionnel au verdict L142 « désaturer la base » sur D-37 ; retiré si L142 tranche « dette acceptée », sans ligne orpheline ; Attend : L142) » ; « L176 — « Sortie du pressing par condition, avec couvreur » (phase 2, 2 h 30, conditionnel, Attend : L175, L173) » ; « Recommander (b), par étapes mesurées ».
- **Source de la citation** : citation issue du prompt d'audit du 18/12/2026, lot 5 (texte exact fourni à l'expert).

### DEC-150 — Audit de la feuille de route, lot 6 : visibilité des attributs du 19/12/2026 (validée par le propriétaire)

- **Date** : 19/12/2026
- **Ticket** : `projet/audit-lot6` (documentation seule, aucun fichier de `v2engine/`) ; `v2-realisme/L177` à `L181`, `L142`, `L54`, `L175` ; `methode/SCURVE-01`
- **Question** : comment rendre visibles sur le terrain les écarts de notes dans la plage 60–85, où vit la majorité des joueurs (`DIST-01`), sans buff, sans seuil et sans couche de plus ?
- **Contexte** : `ATT-01` (20 contre 80) : 7 attributs visibles à l'extrême, 8 jaunes, Vision dans le mauvais sens, 18 non mesurés (D-25 à D-27) ; `ATT-01b` (60 contre 85) : Aggression, Tackling, Decisions visibles, Anticipation et Passing faibles, First Touch et Long Shots non concluants (D-28) ; `ATT-01c` (70 contre 80) : écarts compatibles avec une croissance proportionnelle à la note, sans distinguer une droite d'une courbe en S ; `SCURVE-01` (mapping global) non activé faute de preuve (DEC-125, DEC-136).
- **Décision** : (1) moyen retenu : **sigmoïde sur le percentile de chaque attribut** (pas sur la note brute), appliquée **une seule fois, à l'entrée**, courbes locales des attributs transformés retirées, une couche par attribut au registre des couches ; (2) **diagnostic d'abord** : `L177` (SCURVE-01-DIAG, phase 1, avant `L142`, 3 h demandées, 3 h 45 après la réserve A1, mesure seule, non conditionnel) : percentiles par attribut depuis `DIST-01`, forme des courbes lue dans le code, calcul de puissance avant les critères, série 65 contre 80 sur 19 attributs, sortie par attribut (effet, cause, cible, `k` proposé) ; (3) **cibles observables 65 contre 80** (binding) : Passing ≥ 8 points de réussite sous pression, Tackling ≥ 10 points de duels gagnés, Pace ≥ 0,4 m/s sur 30 m, Anticipation ≥ 0,15 s de réaction, Decisions : écart de choix risqués (seuil à chiffrer avant la série) ; (4) **règle de décision par cause** : « courbe plate » → famille activable ; « branchement faible » ou « mauvais sens » → pas de sigmoïde, ticket de re-branchement hors du lot, créé à la reprise ; « visible » → rien ; ambigu → extension proposée ; (5) **4 lots conditionnels par famille**, phase 2, avant `L175`, avant `L124` dans tous les cas : `L178` mental (5 h), `L179` technique (5 h), `L180` physique (5 h), `L181` gardien (4 h), chacun retiré sans ligne orpheline si `L177` ne classe aucun attribut de sa famille « courbe plate » ; `k` et forme proposés au propriétaire avant d'être codés ; **test automatique « 65 contre 80 »** ajouté à la suite par chaque lot ; mesure avant/après sur 100 matchs appariés ; (6) dépendances : `L142` attend `L177` ; `L175` attend `L178` à `L181` ; `L54` attend `L178` à `L181` (`L175` et `L176` déjà, DEC-149) ; `L124` les attrape par sa formule (« tous les lots des phases 0 à 5 placés avant lui »), sans ajout ; (7) `SCURVE-01` : « Non — décision propriétaire », 0 h, note de remplacement : ne pas l'activer ; (8) dettes : D-25 à D-28 portées par `L177` et, selon son verdict, `L178` à `L181` ; D-26 (Vision) va au re-branchement si la cause est « mauvais sens » ; `VIS-02` garde l'œil du propriétaire (D-28) ; (9) interdits : aucun buff, aucun seuil, transformation monotone, test « attribut 99 contre 11 » inchangé ; (10) tableau : `L177` (phase 1, rang 28, avant `L142`), `L178` à `L181` (phase 2, vague 1, rangs 42 à 45, avant `L175`, rang 46) ; + 3 h fermes et + 19 h conditionnelles : total 431 h 15, dont 43 h 10 conditionnelles, hors conditionnels 388 h 05, hors réserve et hors conditionnels 363 h 05 ; après la réserve A1 (+ 45 min sur `L177`) : total 432 h 00, hors conditionnels 388 h 50, hors réserve et hors conditionnels 363 h 50 ; onglet « Fait », section 3 : « diagnostic SCURVE-01-DIAG en cours ».
- **Dérogations** (règle 3 du `L136`, décision écrite du propriétaire du 19/12/2026, valables pour les seuls `L177` à `L181`) : DEC-108 point 1 (tickets créés avant le diagnostic), DEC-108 point 2 (quatre lots conditionnels portés par un même diagnostic, au lieu de deux au plus), règle 2 (rang des lots `L178` à `L181` avant `L175` et non à la fin de la phase 2) ; `L181` (gardien) rangé en phase 2 et non en phase 3, pour mesurer les quatre familles ensemble avant la base du pressing.
- **Prémisses de la demande corrigées** (signalées, pas forcées) : total 431 h 15 et non 412 h 15 (le total du tableau inclut les conditionnels : 409 h 15 + 3 h + 19 h ; 412 h 15 − 43 h 10 = 369 h 05 contredirait les 388 h 05 de la même demande, eux justes) ; « 17 attributs » : la liste en compte 18 distincts (Work Rate est parmi les 8 jaunes et cité à nouveau), et Pace porte une cible sans figurer dans la liste : 19 attributs mesurés ; « seuils D-17 concernés » : D-17 porte sur des seuils de distance des comportements défensifs (`FOLLOW_M` 15 m et 20 autres), aucun n'est une courbe d'attribut ; D-17 reste à `PER-01`, les lots n'y touchent pas ; « témoins des portes 2 à 4 relus, portes non rouvertes » : aucune de ces portes n'est jouée ; les lots relisent les témoins de la règle 4 et les métriques de la porte 1, et les portes 2 à 4 se joueront sur la carte transformée ; phase du diagnostic : la demande dit phase 1 (correctif 1) et phase 2 (correctif 4) ; rangé en phase 1, à la fin, avant `L142` (règle 2) ; Heading, cité dans la famille technique, n'est pas branché (onglet « Fait ») ; frontière avec `L175` : la courbe d'engagement `_FOLLOWS` (Teamwork) reste l'objet de `L175`, `L178` transforme Teamwork et Work Rate à l'entrée seulement ; risque d'estimation : Pace, Teamwork et Positioning n'ont pas de métrique (D-25, outil estimé 6 à 8 h par Fred), `L177` confiance faible.
- **Réserves FOND de l'expert à la clôture du lot** (passage 1, APPROVED_WITH_RESERVATIONS), soumises une par une avec l'avis de Fred (niveau 3 : d'accord avec l'expert, calcul d'A1 vérifié ; le percentile est déjà une courbe en S sur la note, une sigmoïde centrée sur la médiane comprime la queue haute où vit la plage 60–85 des attributs de métier : Tackling 0,10 contre 0,153 pour la droite ; un percentile par poste serait une exception par poste, refusée), réponses du propriétaire du 19/12/2026 : A1, faisabilité du moyen : « Accepter A1 (Recommandé) » (`L177` : centre `c` et `k` paramètres de loi selon une règle unique, deux centres tabulés, médiane et percentile de la note 72,5 ; population : joueurs de champ, gardiens seuls pour leurs attributs, jamais par poste ; table de faisabilité 65 → 80 et 80 → 95 sans machine ; cause « transformation inadéquate », retour au propriétaire sans lot ; `L177` à 3 h 45) ; A2, haut de l'échelle : « Garde r = 0,95 (Recommandé) » (écart 80 → 95 transformé ≥ 0,95 × écart actuel, dans la table de `L177` et le test automatique des lots ; constante produit fixée par le propriétaire) ; A3, critère : « Estimé ≥ cible, borne > 0 (Recommandé) » (écart estimé ≥ cible et borne basse de l'IC 95 % > 0, dénominateur déclaré avant la série ; séries des lots d'au moins 100 matchs selon la puissance de `L177`, 80 %). Réserve RÉDACTION A4 (test de légitimité au contrat de `L178` à `L181`, `c`, `k` et `r` de type `loi`) corrigée sans solliciter le propriétaire ; amélioration facultative A5 (table des percentiles figée et versionnée) appliquée.
- **Niveau** : propriétaire (décision d'audit du 19/12/2026).
- **Statut** : validée par le propriétaire le 19/12/2026 : « Décision d'audit : les écarts de notes doivent être visibles sur le terrain, en priorité dans la plage 60–85 où vit la majorité des joueurs. Moyen retenu : sigmoïde sur le percentile par attribut (pas sur la note brute), appliquée une seule fois à l'entrée, courbes locales retirées. » ; « Créer le diagnostic SCURVE-01-DIAG (3 h, mesure seule, avant L175) » ; « Créer 4 lots conditionnels par famille » ; « SCURVE-01 (mapping global) reste non activé ; ne pas l'activer. »
- **Source de la citation** : prompt d'audit du 19/12/2026, lot 6 (texte exact fourni à l'expert).

### DEC-151 — `L172` : sonde de rôle « couvreur du presseur » ; D-36 confirmée par la règle déclarée, `L173` activable à `L142`
- **Date** : 19/12/2026
- **Ticket** : v2-realisme/L172 (phase 1, mesure seule)
- **Question** : dans la moitié adverse, qui couvre le presseur, par rôle, avec quels attributs, et à quelle fréquence ?
- **Contexte** : 100 matchs, PC, graines 0 à 99, sonde neutre (empreintes identiques au `L171`, 100 sur 100) ; moitié adverse : couverture 39,8 %, couvreur attitré dans 0,3 % [0,2 ; 0,3] des échantillons couverts ; pendant le pressing d'équipe, suiveurs 61,7 % [60,9 ; 62,6] des couvreurs (atteignable 34,7 %, hors d'atteinte 27,0 %), bloc 14,4 % [13,9 ; 14,9], presseur désigné 17,9 %, indiscipliné 5,7 % ; sans pressing, bloc 62,1 % ; témoin moitié propre : couverture 74,1 %, attitré présent dans 83,4 % des échantillons couverts.
- **Décision** : application de la règle de décision déclarée avant la série (DEC-108 point 3) : part attitré sous 10 %, suiveurs majoritaires devant le bloc, non ambigu (écart + 47,3 points, intervalles disjoints) : D-36 confirmée ; `L173` devient activable à `L142`, qui tranche Q1 (A partout, B pendant le pressing d'équipe, ou dette acceptée). Aucun code moteur, aucun ticket créé.
- **Justification** : la règle était écrite et chiffrée avant la série ; le résultat est loin des seuils.
- **Alternatives** : aucune (règle binding) ; l'hypothèse écrite n'est que partiellement confirmée (les suiveurs qui couvrent sont plus souvent atteignables que hors d'atteinte), ce qui ne change pas la branche de la règle.
- **Risques** : la catégorie « presseur désigné » (18 %) n'était pas prévue au ticket ; elle n'entre pas dans la règle, et elle est signalée à `L142` avec D-38.
- **Critères d'arrêt** : sans objet (mesure) ; `L173` reprend la sonde comme témoin.
- **Niveau** : règle déclarée au ticket ; décision sur le rôle au propriétaire, à `L142`.
- **Statut** : appliquée (règle du ticket) ; aucune décision du propriétaire requise avant `L142`.

### DEC-152 — `L177` : sigmoïde sur le percentile inadéquate ; L177 clos sur la table de faisabilité, sans série ; `L178` à `L181` retirés (validée par le propriétaire)
- **Date** : 19/12/2026
- **Ticket** : v2-realisme/L177 (SCURVE-01-DIAG, phase 1, mesure seule)
- **Question** : jouer la série 65 contre 80 alors que la table de faisabilité exclut la cause « courbe plate » pour les 19 attributs et que les métriques des cibles manquent ?
- **Contexte** : percentiles empiriques (6 290 joueurs de champ, 848 gardiens, `L177-percentiles.json`) : p(80) entre 0,86 et 0,98, p(95) ≥ 0,986 ; aucune sigmoïde sur le percentile ne passe la garde du haut (r = 0,95) au centre 0,5 ; au centre p(72,5), 15 attributs sur 19 aucune, les 4 autres (Aggression, Flair, Work Rate, Teamwork) seulement par une courbe qui ramène 1–65 vers environ 1–14 à 1–20 (T(65) de 14,3 à 20,2 ; joueur médian vers 2 à 16) ; avec une garde du bas à 0,95, toute transformation monotone plafonne à + 28 % sur 65 → 80 ; formes lues dans le code : aucune formule plus raide entre 80 et 95, sauf Decisions (`_ERROR_POINTS`), sans courbe admissible non plus dans l'espace de l'effet ; Anticipation − 0,183 s (cible 0,15 s atteinte) ; Pace + 0,31 m/s sur 30 m (cible 0,4 non atteinte, amplitude de la table linéaire).
- **Décision** : `L177` clos sur la table, sans série ni sonde nouvelle ; 19 attributs classés « transformation inadéquate » ; `L178`, `L179`, `L180`, `L181` retirés (aucune famille avec un attribut « courbe plate ») ; aucune courbe locale ajoutée ; D-25 à D-28 rendues à la porte 1 (`L142`, point 6 : porteur nommé ou « carrier à nommer — cas restant ») ; un écart trop faible se corrige dans le branchement de l'attribut, par un ticket créé à la reprise (DEC-108) ; `SCURVE-01` reste non activé.
- **Justification** : la plage 80 → 95 ne porte que 1 à 14 % des joueurs ; toute transformation sur le rang la comprime ; la seule manière de gagner sur 65 → 80 sans garde du bas est d'écraser la majorité des joueurs ; la série n'activerait aucun lot.
- **Alternatives** : B, garde du bas et table refaite (au plus + 28 %, sans doute sous les cibles) ; C, série complète (environ 30 min de machine et plusieurs heures de sondes, aucune activation).
- **Risques** : un lot utile retiré à tort (formule en seuil non vue) ; couvert par la lecture du point 2 avant la question ; un retrait se rouvre par une décision datée.
- **Critères d'arrêt** : sans objet (clôture) ; à la reprise d'un attribut, son ticket de re-branchement porte sa cible et sa métrique.
- **Niveau** : 3 (Fred) ; décision du propriétaire.
- **Statut** : validée par le propriétaire le 19/12/2026 : « A : clore, retirer L178-L181 (Recommandé) »

### DEC-153 — `L142` : contrat de la porte 1 (27 tests contre `df572f6`, ligne 14 contre `L53b-apres-100`) (validée par le propriétaire)
- **Date** : 19/12/2026
- **Ticket** : v2-realisme/L142 (porte 1, mesure seule)
- **Question** : quelles lignes testées, références, exceptions et lectures seules pour la porte 1 ?
- **Décision** : lignes 1 à 15 de la porte A contre `df572f6` (relevés `L156-B-*-100`), plus la ligne 16 (retournements de la dernière ligne, hausse hors + 5 % de 8,88) et la ligne 17 (sauts de la ligne sans ballon, hausse hors + 5 %), soit 27 tests, Holm à 0,05 ; ligne 14 en exception contre `L53b-apres-100.json` (hausse du `L53b` acceptée comme dette, rattachée à D-08), écart contre `df572f6` en information ; lignes 7, 9, 10 bâties sur `TRIGGER_S` 5 s dans les deux séries, sans strate (DEC-127) ; témoins buts, tirs, face-à-face contre `df572f6` selon la réserve A1 du `L51b` ; D-12 chiffrée par un décompte par poste de `sonde_trace_sans_ballon` (lecture seule, porteur inchangé) ; lectures seules D-39, D-24, n° 4, n° 17, candidats au pressing, demi-tours du gardien, appels en arc ; contrôle des graines 0 à 4 avant la série ; alignement de la dernière ligne déclaré non couvert, renvoyé à la porte 2. Contrat : `docs/agents/portes.md`, section « Porte 1 ».
- **Justification** : règle commune (`portes.md`, leçon du `L121`) : pas de ligne rouge par construction sur une hausse voulue ; l'exception garde un verdict sur l'aggravation par le reste de la phase.
- **Alternatives** : ligne 14 stricte (rouge certain, rejeu inutile) ; lecture seule (aucun verdict) ; bande dans un seul sens (asymétrie choisie après coup) ; mesure d'alignement créée le jour de la porte (ni référence ni seuil réel).
- **Risques** : une hausse du hors-jeu qui serait un défaut, masquée à cette porte ; couverte par la porte 2 et la calibration.
- **Critères d'arrêt** : rouge confirmé sur les graines 100 à 199 ou témoins en hausse confirmée : arrêt, retour au propriétaire, aucun correctif dans `L142`.
- **Niveau** : 3 (Fred) ; décision du propriétaire.
- **Statut** : validée par le propriétaire le 19/12/2026 : « A : dette, aggravation seule (Recommandé) » ; « Valider le contrat (Recommandé) »

### DEC-154 — `L142` : porte 1 verte avec trois dettes acceptées (ballons libres, course rapide DC et MDC) ; ordre du jour de la porte tranché (validée par le propriétaire)
- **Date** : 19/12/2026
- **Ticket** : v2-realisme/L142 (porte 1, mesure seule)
- **Question** : que faire des rouges confirmés des lignes 13 (ballons libres disputés − 5,9 % [− 6,8 ; − 5,1] sur 200 graines), 15 DC (+ 8,3 % [+ 6,3 ; + 10,2]) et 15 MDC (+ 6,9 % [+ 4,1 ; + 9,7]) ; verdicts de l'ordre du jour (D-36 avec D-34, D-35, D-38 ; question pressing avec D-37 ; D-25 à D-28 ; D-12 ; D-08 ; alignement de la dernière ligne)
- **Contexte** : attribution par les séries des tickets : `L163` − 5,3 % (ballons libres), + 9,8 % (DC) ; MDC : `L53b` + 5,2 %, `L163` + 2,5 % puis + 2,3 % entre ses deux séries (bissection, puis Newton livré ; divergence de trajectoires du même moteur, non significative : ordre de grandeur du bruit entre deux séries) ; au `L163`, issues des ballons libres inchangées, changements de chasseur − 5,7 par match ; lignes d'oscillation vertes ou en baisse (2, 4, 16, 17) ; DC et MDC sous le repère réel (586-716 m, 857-1 001 m, `INDICATEURS_V2`) ; MDC au niveau du `L117` ; ballons libres revenus près du niveau d'avant la dette n° 18 ; D-12 : DC 17,1 contre 17,3 tous postes
- **Décision** : trois dettes acceptées (n° 18 étendue ; n° 22 / D-41 nouvelle ; n° 4 et 17 étendues), porteurs `L164`, `L173`, `L175`, relecture à la porte 2 contre le candidat de la porte 1 (DC hors + 5 % ou retournements de la dernière ligne hors + 5 % : diagnostic des sorties du central avant la phase 3) ; D-36 option B (rôle couvreur pendant le pressing d'équipe), `L173` activé ; D-34, D-35, D-38 avec D-36, sans quatrième règle de sortie ; question pressing (b), `L175` activé avec son garde-fou, `L176` et `L174` à la suite ; D-37 avec (b) ; D-26 portée par `L157` ; D-25 et D-27 « carrier à nommer — cas restant » avec rendez-vous par phase ; D-28 : `VIS-02`, Anticipation close ; D-12 versée à D-36 et à la dette n° 13 (acceptée) ; D-08 renvoyée à la calibration avec une garde de 3 à 5 relue à chaque porte ; alignement de la dernière ligne mesuré au contrat de la porte 2, référence sur le candidat de la porte 1 ; porte 1 verte : la phase 2 s'ouvre
- **Justification** : rouges nés de corrections faites à la cause (`L163` : 98 % de courses gagnées à 0-1 m contre 72 %), sans signature d'oscillation ; deux d'entre eux défont des dettes acceptées ; la phase 2 reprend les mêmes mécanismes
- **Alternatives** : diagnostic par rôle avant la phase 2 (1 h 30, état transitoire) ; retrait du `L163` ; D-36 option A ou dette acceptée ; question pressing (a) ou (c) ; D-12 gardée à part
- **Risques** : sorties du central qui trouent la ligne (relu à la porte 2) ; part de la baisse des ballons libres due à l'étiquette, non établie ; ventilation par rôle des sprints non mesurée
- **Critères d'arrêt** : à la porte 2, DC au-dessus de 19,8 km/h hors + 5 % contre le candidat de la porte 1, ou retournements de la dernière ligne hors + 5 % : diagnostic des sorties du central avant la phase 3
- **Niveau** : 3 (Fred) ; décisions du propriétaire
- **Statut** : validée par le propriétaire le 19/12/2026 : « A : trois dettes, relues porte 2 (Recommandé) » ; « B : rôle pendant le pressing (Recommandé) » ; « (b) chaîne complète (Recommandé) » ; « Valider tout (Recommandé) »

### DEC-155 — Corrections de méthode après la porte 1 : base d'abord, batterie de non-dégradation, bande contre le bruit, gardes exécutables des dettes (validée par le propriétaire)
- **Date** : 19/12/2026
- **Ticket** : v2-realisme/L173 (intégration, pas de ticket nouveau) ; suite du `L142`
- **Question** : comment appliquer la décision du propriétaire du 19/12/2026 : « L142 suite — trois corrections de méthode, sans nouvelle refonte, intégrées à L173 (critères de verdict inchangés) et à la note de méthode : 1. Batterie de non-dégradation fixe : 12 indicateurs écrits avant la série, bande = max(±5 %, ±1,96·SE) ; rapportée dans toute série d'un lot systémique ; référence = moteur d'aujourd'hui. ~2 h, une fois. 2. Les trois rouges de L163 (sprints centraux, demi-tours de la ligne, ballons libres) rapportés dans la série de L173 contre la référence d'aujourd'hui, avant L175. ~0. 3. Garde exécutable par dette acceptée dans la suite de tests (échec si l'écart dépasse la bande). ~30 min par dette, 3 dettes. 4. Règle de méthode : tout ticket qui change un comportement mesure d'abord la base sur laquelle il agit ; la bande de garde se définit contre le bruit (SE), pas en ±5 % fixe. Pas de nouveau ticket. Mettre à jour la note de méthode et le contrat de L173 avant le code. »
- **Contexte** : clés du banc lues dans `L142-cand-banc-100.json` ; `scripts/porte.py` calcule déjà la SE appariée ; prémisse signalée : les rouges propres du `L163` étaient ballons libres, DC et demi-tours du gardien en sortie (0,22 → 0,58 par match) ; les retournements de la dernière ligne étaient verts à la porte 1 (− 4,5 %), mais dans le critère d'arrêt de DEC-154
- **Décision** : 12 clés du banc figées dans `docs/agents/portes.md` (compacité, défense-milieu, hauteur du bloc sans ballon, récupération en 5 s, couverture du presseur, défense préventive en possession installée, tirs adverses dans les 15 s d'une perte, hors-jeu, part au-dessus de 19,8 km/h, buts, tirs par équipe, face-à-face du gardien) ; SE de la différence appariée par graine, en part de la référence ; séries non appariées refusées ; sortie de bande traitée comme une alerte (rejeu sur les graines 100 à 199) ; rapport dans la série de `L173` de DC, MDC, ballons libres, retournements de la ligne et demi-tours du gardien ; gardes des dettes n° 18, 22 / D-41 et 4-17 (MDC) contre `L142-cand-banc-100`, dans les deux sens, registre versionné, série périmée = échec ; règle courte dans `CLAUDE.md` (section « Méthode »), instrument dans `docs/agents/portes.md`, renvoi dans `.scratch/methode/spec.md` ; seuils des portes inchangés ; `L173` réestimé à 7 h 30, quatre étapes internes, une seule clôture
- **Justification** : banc seul, sans série de plus ; formule décidée équivalente à l'alerte des portes sans Holm ; prémisse ambiguë couverte par un rapport plus large ; batterie fixe indépendante des dettes ; garde qui ne peut pas être sautée
- **Alternatives** : SE de la référence seule ; Holm sur la batterie ; dettes dans la batterie ; garde en avertissement (série périmée) ou marquée `integration` ; sous-ticket d'outillage
- **Risques** : fausses alertes sur les lignes bruitées (témoins, hors-jeu : 1,96·SE ≈ 10,7 % à la porte 1) ; une série de 100 matchs (environ 10 min) à chaque changement de `v2engine/`, même local
- **Critères d'arrêt** : garde verte sur la référence contre elle-même, rouge sur une série modifiée (DC + 10 %) ; batterie de la référence contre elle-même : 12 écarts nuls
- **Niveau** : 1 (Fred : clés, SE, rapport, placement, estimation) ; 3 (série périmée), tranché par le propriétaire
- **Statut** : validée par le propriétaire le 19/12/2026 (texte ci-dessus) ; réponses du même jour : « (a) Échec jusqu'à nouvelle série (Recommandé) » ; « Rapporter les deux (Recommandé) »

### DEC-156 — `L173` : choix du couvreur du presseur pendant le pressing d'équipe, moitié adverse (validée par le propriétaire)
- **Date** : 19/12/2026
- **Ticket** : v2-realisme/L173 (phase 2, systémique)
- **Question** : pendant un pressing d'équipe, porteur dans la moitié adverse, parmi qui choisir le couvreur du presseur, et lit-on Teamwork ?
- **Décision** : (1) même loi que dans la moitié propre (premier arrivé au point de couverture, Pace, Acceleration ; titulaire gardé par `_keep`, Anticipation ; placement par `bloc.placement_error`, Positioning), parmi tous les libres non réservés, attribué avant les suiveurs ; Teamwork n'est pas lu ; condition `own_half or` pressing d'équipe en cours (`trigger_until`, contre-pressing compris), `v2engine/defense.py`
- **Justification** : une seule couche « Couvrir » sur tout le terrain ; couvrir est une tâche de position, pas l'engagement dans le pressing ; lire le tirage `follows` ferait décider deux rôles par Teamwork (effet cumulé, R1, DEC-067)
- **Alternatives** : (2) couvreur parmi les suiveurs, rejetée (Teamwork hors de son rayon, exclusions du contre-pressing) ; (3) sans objet (un rôle par tick)
- **Risques** : moins de receveurs fermés (suiveur retiré) ; oscillation du titulaire au contre-pressing
- **Critères d'arrêt** : K1 (couverture de 41,0 % à au moins 57 %, hausse significative appariée, part attitré ≥ 50 %, minutes de pressing en moitié adverse dans la bande) ; K2 dans la bande ; K5 (changements de couvreur en moitié adverse ≤ taux en moitié propre) ; K6 (receveurs proches marqués et récupérations hautes dans la bande ou en baisse d'au plus la bande, PPDA qui ne baisse pas) ; K3 sans alerte ; un critère manqué : arrêt et retour au propriétaire
- **Niveau** : 2 (Fred) ; soumise avant application (restriction transitoire, DEC-020 : 2 sur 3 depuis la réévaluation du 15/12/2026, après DEC-071)
- **Statut** : validée par le propriétaire le 19/12/2026 : « Valider (Recommandé) » ; appliquée, puis **retirée** avec le code du couvreur le même jour (DEC-157)
- **Historique** :
  - 19/12/2026, proposée par Fred (niveau 2) ; soumise au propriétaire avant application ; validée.
  - 19/12/2026, retirée avec le couvreur (DEC-157).

### DEC-157 — `L173` : couvreur du presseur en moitié adverse retiré après la série (décision du propriétaire)
- **Date** : 19/12/2026
- **Ticket** : v2-realisme/L173 ; suites : L176, L175, L174
- **Question** : critère d'arrêt K6 franchi (receveurs proches marqués pendant le pressing en moitié adverse − 8,7 % sur les graines 0 à 99, − 9,2 % sur 100 à 199, bande 5 %) alors que K1 est tenu (couverture 41,0 → 62,7 %) : garder le couvreur et nommer la baisse en dette (`L175`), ou le retirer ? Et, avec le couvreur, quelle référence pour la garde MDC (− 8,6 % sur 0 à 99, − 3,2 % sur 100 à 199) ?
- **Contexte** : M1 (réussite des passes vers les receveurs proches) + 1,1 % et + 0,1 %, dans la bande ; PPDA + 1,9 % et − 0,9 % ; récupérations dans le tiers adverse + 3,9 % et + 4,1 % ; batterie sans alerte sur les deux tranches ; patch du `L08d` rejoué sur le moteur avec couvreur : couverture − 0,9 %, compacité + 6,1 %, tirs par équipe − 8,6 %
- **Décision** : couvreur retiré, moteur revenu à `236986c` ; outillage de DEC-155 gardé ; question MDC sans objet (garde verte contre `L142-cand-banc-100`) ; par les règles écrites : `L176` retiré (D-35 redevient un symptôme de D-36, D-19a revient à `PER-01`), `L175` continue sans couvreur avec le risque A3 dit avant sa série, `L174` perd `L173` et `L176` de ses dépendances, porteurs de la dette MDC : `L164`, `L175`
- **Justification** : choix du propriétaire, contre l'avis de Fred (« garder, dette portée par `L175` »)
- **Alternatives** : garder le couvreur et nommer la baisse des receveurs marqués en dette (Fred)
- **Risques** : le presseur reste couvert environ 4 fois sur 10 dans le pressing haut ; D-36 sans correctif
- **Niveau** : 3 (Fred) ; décision du propriétaire
- **Statut** : validée par le propriétaire le 19/12/2026 : « Retirer le couvreur » (question A) ; « Référence 725 m (Recommandé) » (question B, sans objet après le retrait)

### DEC-158 — `L173` retiré : statut de D-36, diagnostic dédié `L182` (décision du propriétaire)
- **Date** : 19/12/2026
- **Ticket** : v2-realisme/L173 ; création de v2-realisme/L182
- **Question** : après le retrait du couvreur, que devient D-36 (avec D-34, D-35, D-38 et D-12) : A ouverte et portée par `L175` (couverture en garde), B dette acceptée jusqu'après `L82`, ou C diagnostic dédié avant `L175` ?
- **Décision** : C : `L182` (diagnostic de la couverture du presseur dans le pressing haut, mesure seule, 1 h 30, phase 2, avant `L175` ; dérogation à la règle 2 du `L136` et à DEC-108 point 1, valables pour ce seul ticket) ; hypothèse et règle de décision écrites à la création (DEC-108 point 3) : disponibles mal placés → A ; effectif saturé → B ; ambigu → palier d'entrée de `L175` ; `L175` attend `L182`
- **Justification** : choix du propriétaire, contre l'avis de Fred (A) ; quatre essais retirés sur D-36 (`L08c`, `L170`, `L08d`, `L173`)
- **Alternatives** : A (Fred) ; B
- **Niveau** : 3 (Fred) ; décision du propriétaire
- **Statut** : validée par le propriétaire le 19/12/2026 : « C : diagnostic dédié »

### DEC-159 — Chaîne pressing après le `L173` : ordre, gardes et porteurs ; fusion de la branche de staging (décision du propriétaire)
- **Date** : 19/12/2026
- **Ticket** : suivi de v2-realisme/L173 ; v2-realisme/L182, L175, L174, porte 2 (`L54`)
- **Question** : après le retrait du couvreur (DEC-157) et la création de `L182` (DEC-158), quel ordre, quelles gardes et quels porteurs pour la chaîne pressing ; fusion de `claude/v2-realisme-staging` dans `main`
- **Décision** : proposition retenue sans changement de fond. (1) `L182` lie `L175` : `L182` puis `L175` immédiatement, avant tout autre lot de la phase 2, sans dérogation à l'ordre des phases. (2) `L175` : couverture du presseur en « garde dure : ne baisse pas » (intervalle à 95 % de l'écart apparié pas entièrement sous 0, même lecture que le PPDA ; jamais un objectif). (3) D-34 et D-38 suivent D-36. (4) D-35 : porteur `L175` pour la mesure de la durée des épisodes, en témoin ; décision à la porte 2 (`L54`). (5) `L176` reste retiré. (6) `L174` reste en phase 5, après `L175` et `L54` (« Attend » : `L54`, `L175`), sur le déclenchement, la hauteur et le rayon, sans dose ni buff. (7) Si `L182` ne trouve aucun joueur disponible : D-36 acceptée, `L175` continue avec la couverture en garde « ne baisse pas » (son ticket relu avant le code pour l'inscrire). (8) GO de fusion de la branche de staging dans `main`, sous réserve que D-35 et D-36 aient un porteur nommé dans `docs/DETTES.md` et que les « Attend » de `L175`, `L54` et `L174` soient à jour (vérifié avant la fusion)
- **Justification** : décision du propriétaire ; l'issue « effectif saturé » de la règle de `L182` (DEC-158 : dette jusqu'après `L82`) est remplacée par (7)
- **Alternatives** : —
- **Niveau** : décision du propriétaire
- **Statut** : validée par le propriétaire le 19/12/2026 : « Fusion staging → main : GO, sous réserve que D-35 et D-36 aient un porteur nommé dans DETTES.md et que les « Attend » de L175, L54 et L174 soient à jour. […] Priorité pressing : L182 puis L175 immédiatement, avant tout autre lot de la phase 2. […] Pas de dérogation à l'ordre des phases. Si L182 ne trouve aucun joueur disponible → D-36 acceptée, L175 continue avec couverture en garde « ne baisse pas ». »

### DEC-160 — `L182` : définitions de lecture « à temps » et « disponible » (Fred, niveau 1)
- **Date** : 19/12/2026
- **Ticket** : v2-realisme/L182
- **Question** : quel seuil de temps pour qu'un coéquipier atteigne le point de couverture du presseur, et qui compte comme disponible ?
- **Décision** : à temps = `arrival_time_s(d, P) + reaction_delay_s(d) <= arrival_time_s(porteur, P)`, avec P = `_goal_side(porteur, but, COVER_DEPTH_M)` (règle de comblement d'un trou, `defense.py:914` à `924`) ; lignes de sensibilité 1,0, 1,5 et 2,0 s, vol de la passe vers le receveur proche, sans délai de réaction, ellipse ; verdict sur la ligne principale seule. Disponible = sans marquage d'un receveur proche, suiveurs de receveurs hors d'atteinte inclus (hypothèse écrite du ticket) ; lecture stricte rapportée à côté avec la répartition par catégorie ; presseur désigné et zone de surface exclus, comptés à part
- **Justification** : le seuil de 1,5 s n'avait pas d'origine ; l'échéance vient des attributs et le moteur l'utilise déjà ; hypothèse écrite du ticket
- **Alternatives** : 1,5 s fixe ; vol de la passe comme seuil ; lecture stricte en règle (contredit le ticket)
- **Niveau** : 1 (Fred)
- **Statut** : autorisée (N1), appliquée sans solliciter le propriétaire

### DEC-161 — `L182` : verdict et statut de D-36 (décision du propriétaire)
- **Date** : 19/12/2026
- **Ticket** : v2-realisme/L182 ; suite : v2-realisme/L175, porte 2 (`L54`)
- **Question** : la règle déclarée donne « négatif » (1,1 % [1,0 ; 1,3] des échantillons non couverts ont un disponible à temps, définition effective, ligne principale, DEC-160), mais sa lecture « effectif saturé » est démentie : 0,0 % des échantillons sans disponible, 6,45 joueurs du bloc libres par échantillon, disponible du bloc le plus rapide 2,81 s en médiane contre 1,26 s pour le porteur ; la condition de DEC-159 (« si `L182` ne trouve aucun joueur disponible ») n'est pas remplie. Que devient D-36 ?
- **Décision** : verdict « négatif » inscrit tel que la règle le donne, libellé « effectif saturé » remplacé par « bloc trop loin du point de couverture » ; D-36 reste **ouverte**, requalifiée « le bloc est trop loin derrière le pressing (profondeur ou largeur à établir) » (réserve A1 de l'expert, acceptée par le propriétaire le 19/12/2026 ; d'abord « le bloc ne monte pas assez derrière le pressing »), rendez-vous à la porte 2 (`L54`) ; porteur : lot de phase 2 « bloc trop loin derrière le pressing d'équipe », qui commence, avant tout code, par décomposer le retard du disponible du bloc le plus rapide en profondeur et en largeur (sonde du `L182` étendue aux positions, part en profondeur avec son intervalle par grappes au contrat) et choisit son levier sur ce résultat, créé à la reprise (DEC-108), tiré de la vitesse et de l'anticipation des joueurs, jamais d'une distance fixe ; le critère « joueur libre à temps » du `L182` reste une mesure, pas une règle ; `L175` démarre immédiatement avec la garde « la couverture ne baisse pas », sans porter D-36
- **Justification** : hypothèse écrite avant la série confirmée (disponibles trop loin) ; dans un pressing haut réel, la couverture vient de la deuxième ligne qui monte avec le presseur, pas d'un rôle prélevé sur un marqueur (`L173`) ; `L175` (engagement des suiveurs) et `L174` (style) ne règlent pas la hauteur du bloc (avis de Fred, niveau 3)
- **Alternatives** : dette acceptée jusqu'après `L82` (prémisse de DEC-159 démentie) ; verdict ambigu par la sensibilité (la ligne principale est déclarée seule) ; porteur `L175` ou `L174` (autre mécanisme)
- **Niveau** : 3 (Fred), décision du propriétaire
- **Statut** : validée par le propriétaire le 19/12/2026 : « L182 : 1. D-36 reste ouverte, reformulée « le bloc ne monte pas assez derrière le pressing », rendez-vous à la porte 2 (L54) ; correctif de phase 2 créé à la reprise, tiré de la vitesse et de l'anticipation, jamais d'une distance fixe. D-36 a un porteur nommé dans DETTES.md. L175 démarre immédiatement avec la garde « la couverture ne baisse pas ». Le critère « joueur libre à temps » de L182 reste une mesure, pas une règle. »
- **Réserve A1 de l'expert (FOND, clôture du `L182`)** : le libellé « le bloc ne monte pas assez » dépasse la mesure, qui ne donne que des temps et pas la direction du retard ; réponse du propriétaire du 19/12/2026 : « Reformuler et conditionner (Recommandé) » : D-36 devient « le bloc est trop loin derrière le pressing (profondeur ou largeur à établir) » et le lot porteur commence par décomposer le retard en profondeur et en largeur avant tout code

### DEC-162 — `L175` : garde-fou du palier d'entrée déclenché ; sort de `L175`, D-37 et D-35 (décision du propriétaire)
- **Date** : 19/12/2026
- **Ticket** : v2-realisme/L175 ; suite : lot de phase 2 « cycle de vie du pressing d'équipe » (créé à la reprise), v2-realisme/L174, porte 2 (`L54`)
- **Question** : la remesure (100 matchs, PC, sonde neutre 100/100) donne une part réellement engagée de 32,1 % [31,8 ; 32,4] (moitié adverse 33,3 %, propre 31,1 %), 80,6 % des pas avec 2 à 4 engagés ; les suiveurs (2,21 par pas) sont plafonnés par les receveurs proches (2,72, dont 0,45 non marqués), 3,47 volontaires restent libres ; le garde-fou du ticket se déclenche. Que deviennent `L175`, D-37 et D-35 ?
- **Décision** : `L175` retiré par sa règle ; D-37 reformulée « base d'engagement en joueurs dans la cible ; excès soupçonné dans le temps passé en pressing d'équipe (237 épisodes par équipe et par match, 53,4 % des lancements pendant un épisode actif, durée fixe de 5 s, 37,1 min par match avec porteur adverse), à diagnostiquer » ; porteur commun du volet temps de D-37 et de D-35 : lot de phase 2 « cycle de vie du pressing d'équipe » (déclenchement, relance, fin), créé à la reprise (DEC-108), après le lot de D-36, avant la porte 2, diagnostic d'abord, aucune durée fixe nouvelle ; les suiveurs lancés vers des receveurs hors d'atteinte restent dans D-36 ; `L174` se pose sur la loi existante (option (a)), sonde de non-saturation gardée
- **Justification** : le suiveur choisi est déjà le volontaire le plus proche (`v2engine/defense.py:761-763`) et le nombre de suiveurs est plafonné par la géométrie (`:745-751`) ; une loi continue sur le tirage changerait peu de chose à l'écran, et son seul effet visible (retirer les suiveurs hors d'atteinte) reproduit la signature des `L08c`, `L170`, `L08d` avant le correctif de D-36 ; le temps passé en pressing et le PPDA de 6,1 désignent la fréquence et la durée, à diagnostiquer (avis de Fred, niveau 3)
- **Alternatives** : `L175` recentré sur la qualité de l'engagement (peu d'effet, garde de couverture menacée) ; `L175` recentré sur le temps (changement d'objet, avant le correctif du bloc) ; dette acceptée jusqu'après `L82` (fausse la fatigue et les distances avant la calibration) ; volet temps rattaché au lot de D-36 (deux mécanismes)
- **Niveau** : 3 (Fred), décision du propriétaire
- **Statut** : validée par le propriétaire le 19/12/2026 : « A. Retirer L175 (Recommandé) »

### DEC-163 — Chaîne pressing après `L175` : lots porteurs de D-36 (`L183`) et de D-37 / D-35 (`L184`) (décision du propriétaire)
- **Date** : 19/12/2026
- **Ticket** : suivi de v2-realisme/L175 ; v2-realisme/L183, L184, L174, porte 2 (`L54`)
- **Question** : après `L182` (DEC-161) et le retrait de `L175` (DEC-162), quand et comment créer les lots porteurs de D-36 et de D-37 / D-35 ?
- **Décision** : `L183` (« Bloc trop loin derrière le pressing d'équipe », porteur de D-36) créé maintenant, en tête de la phase 2, avant les autres lots de la phase (dérogation à la règle 2 du `L136`, valable pour ce seul lot, règle 3) ; il commence par un diagnostic, mesure seule, qui décompose le retard d'environ 1,5 s en profondeur et en largeur, hypothèse écrite avant la série ; aucun code avant ce résultat ; correctif tiré du résultat, jamais de distance fixe. `L184` (« Cycle de vie du pressing d'équipe », porteur du volet temps de D-37 et de D-35) créé ensuite, après le correctif de D-36, avant la porte 2, commençant par un diagnostic. `L174` reste en phase 5 ; `L175` et `L176` restent retirés. Création à la reprise sur décision du propriétaire (DEC-108 point 1 : le ticket du correctif de chaque lot ne se crée qu'avec le résultat de son diagnostic)
- **Justification** : décision du propriétaire ; D-36 et D-37 / D-35 ont désormais chacune un porteur nommé dans `docs/DETTES.md`
- **Alternatives** : —
- **Niveau** : décision du propriétaire
- **Statut** : validée par le propriétaire le 19/12/2026 : « Prochaine étape pressing : créer à la reprise le lot de phase 2 porteur de D-36, avant les autres lots de phase 2, commençant par un diagnostic mesure seule — décomposer le retard de 1,5 s en profondeur et largeur, hypothèse écrite avant la série ; aucun code avant ce résultat, correctif tiré du résultat, jamais de distance fixe. Créer ensuite le lot porteur de D-37/D-35 (cycle de vie du pressing), après le correctif D-36, avant la porte 2, commençant par diagnostic. Vérifier que D-36 et D-37/D-35 ont un porteur nommé dans DETTES.md. L174 reste en phase 5 ; L175 et L176 retirés. »

### DEC-164 — `L183` étape 1 : définition de la part du retard due à la profondeur et à la largeur (Fred, niveau 1)
- **Date** : 19/12/2026
- **Ticket** : v2-realisme/L183
- **Question** : quelle définition de la part du retard due à la profondeur (et à la largeur) lire pour appliquer la règle à quatre issues, déclarée avant la série ?
- **Décision** : décomposition symétrique (Shapley, deux facteurs) du temps de course A = `arrival_time_s(d, P)` du disponible du bloc le plus rapide en retard (R = A + délai − T > 0), entre profondeur (axe porteur → but défendu) et largeur, avec des positions fictives du même joueur (même vitesse, mêmes attributs, même énergie) ; π = Σ S_prof / Σ A et ρ = Σ min(R, A) / Σ R, intervalles par grappes match ; σ = part de S_prof sur les échantillons « trop bas ». Ordre de la règle : issue 4 si ρ a son intervalle sous 1/2 ; profondeur dominante si π ≥ 2/3 avec intervalle au-dessus de 1/2, puis sens « trop bas » (σ, intervalle au-dessus de 1/2), sinon retour au propriétaire ; largeur dominante si π ≤ 1/3 avec intervalle sous 1/2 ; mixte sinon, ou si la ligne sur les axes du terrain diverge. Lignes rapportées : tous les joueurs du bloc en retard, sans délai de réaction, géométrique, pondérée par le retard, axes du terrain, écart à `bloc.reference` (retiré s'il rompt la neutralité de la sonde)
- **Justification** : A(P) = 0 (`movement.time_to_reach_s`, distance nulle), donc R(X) − R(P) = A(X) : une part rapportée à R dépasserait 100 % ; A est la seule grandeur que la position fait varier ; la décomposition est exacte et tient compte de l'élan et de la montée en vitesse du `L163` ; le sens sépare une référence trop basse d'une course de repli
- **Alternatives** : contrefactuel sur un seul facteur (non additif) ; part géométrique pure (ignore l'élan et la montée en vitesse, gardée en sensibilité) ; décomposition de R (part hors position négative, issue 4 mal définie)
- **Niveau** : 1 (Fred)
- **Statut** : autorisée (N1), appliquée sans solliciter le propriétaire

### DEC-165 — `L183` : issue « mixte » de la règle ; création de `L183b` et clôture de l'étape 1 (Fred, niveau 1)
- **Date** : 19/12/2026
- **Ticket** : v2-realisme/L183 ; suite : v2-realisme/L183b, L184, porte 2 (`L54`)
- **Question** : après le diagnostic (ρ 100 %, π 55,4 % [55,0 ; 55,8], mixte ; axes du terrain 55,2 % ; sens « trop bas » 87,4 % ; référence 10,4 m sous P, joueur 2,5 m au-dessus de sa référence), faut-il revenir au propriétaire ou créer le correctif ?
- **Décision** : appliquer la règle écrite avant la série. On crée `L183b` (correctif de la référence du bloc pendant le pressing d'équipe, en hauteur et en coulissement, couche `bloc.reference`, levier tiré des temps d'arrivée et du délai de réaction, jamais de distance fixe ni de rôle désigné ; diagnostic préalable de la couche qui place le joueur au-dessus de sa référence ; classification systémique, attend la porte 2 ; critère d'arrêt : part des non-couverts avec un disponible à temps en hausse, intervalle disjoint de 1,1 %, gardes dures tenues, sinon retour au propriétaire). On clôt `L183` (mesure seule) avec `L183b` dans son diff ; `L184` attend `L183b`
- **Justification** : issue et levier désignés par une règle écrite avant la série ; résultat robuste sur l'axe (même classe sur les axes du terrain) et sur le sens ; cause dans la référence, pas dans le suivi du joueur ; DEC-108 point 1 et DEC-163 (« correctif tiré du résultat »)
- **Alternatives** : retour au propriétaire (rien d'ambigu à trancher à ce stade) ; étape 2 dans le même fichier (mélange mesure seule et code moteur à la clôture) ; correctif de hauteur seule (la largeur pèse 45 %)
- **Niveau** : 1 (Fred) ; le modèle du levier se fixe au lancement de `L183b`, et toute constante revient au propriétaire
- **Statut** : autorisée (N1), appliquée sans solliciter le propriétaire

### DEC-166 — `L183b` : modèle du correctif de la référence du bloc pendant le pressing d'équipe (Fred, niveau 3)
- **Date** : 19/12/2026
- **Ticket** : v2-realisme/L183b ; suite : v2-realisme/L184, porte 2 (`L54`)
- **Question** : quel modèle pour rapprocher la place de référence du bloc du point de couverture du presseur pendant le pressing d'équipe, en hauteur et en coulissement, sans distance fixe ni couche ni lecture d'attribut nouvelles ?
- **Décision** : proposée (option A reformulée) : pendant le pressing d'équipe, porteur adverse sans couvreur attribué, `Bloc.update` calcule une fois par tick un déplacement d'équipe : le point de norme minimale de l'union des disques (P − R_j, r_j) sur les candidats sans rôle, r_j = distance depuis laquelle `arrival_time_s` (joueur fictif à l'arrêt sur sa place) + `reaction_delay_s` ≤ `arrival_time_s(porteur, P)`, coupée par 0 ≤ montée ≤ marge sous le plafond existant (attaquant le plus avancé + `TRAP_DEPTH_M` − gain) ; montée ajoutée à la hauteur de ligne avant le plafond, composante latérale ajoutée à `cy` sans ballon ; en défense placée comme en transition défensive ; déplacement tenu pendant une passe adverse en vol ; `release_pressure` gardé (la loi agit comme un plancher), son remplacement hors périmètre (dette à nommer) ; aucune constante nouvelle ; P = `COVER_DEPTH_M` étendu à la moitié adverse (à valider) ; précédée de la sonde neutre M1 (ampleur du déplacement, part limitée par le plafond)
- **Justification** : cause mesurée dans la référence (`L183` ; diagnostic de couche du `L183b`, issue 1, `.scratch/v2-realisme/mesures/L183b-couche-100.log`) ; calcul sur les places, pas sur les positions : pas de boucle, stabilité sans constante d'hystérésis ; limite de profondeur déjà existante : pas de seconde couche ; aucun rôle pris à un marqueur (DEC-157) ; Pace et Anticipation lues par leurs seules fonctions de temps
- **Alternatives** : deux leviers séparés (double réglage d'un même retard) ; forme centrée sur P sans temps (contraire à DEC-161) ; calcul sur les positions (oscillation) ; remplacement de `release_pressure` (constante validée, hors cause mesurée) ; seconde limite fondée sur les temps (deuxième couche)
- **Niveau** : 3 (Fred) : contradiction possible avec DEC-161 (« le critère joueur libre à temps reste une mesure, pas une règle »), extension de `COVER_DEPTH_M` hors de la moitié défendue validée le 30/10/2026 (`v2-collectif/07`), ampleur du changement (estimée à 10 à 17 m par pressing, non mesurée)
- **Statut** : modèle accepté sous réserve de la sonde M1 ; réponses du propriétaire du 19/12/2026 : « 1) a. Pas de valeur cible ni de seuil dans le moteur : la comparaison continue des temps d'arrivée peut servir de loi du bloc, sans chiffre à atteindre (pas de 2,0 s, pas de 1,1 %). Le « joueur libre à temps » reste une définition de mesure, pas un seuil. 2) Oui. Le point de couverture à 6 m derrière le porteur sert aussi dans la moitié adverse, comme définition commune aux L182/L183. Vérifier qu'il est bien classé au registre (loi/constante existante), pas réintroduit comme seuil. 3) Oui. Lancer la sonde d'ampleur réelle du déplacement avant tout code : mesure seule, ~12 min, hypothèse et critères pré-enregistrés. Elle dira si le déplacement de 10–17 m estimé par Fred est réel et si le côté opposé se vide » ; registre des constantes : `COVER_DEPTH_M` sorti des seuils binaires et rangé « paramètre de loi (géométrique) » (seul usage : position du point P) ; question 3 (ampleur) tranchée après M1

### DEC-167 — `L183b` : après la sonde M1, compression du bloc rejetée ; retrait de la partie correctif et requalification de D-36 (Fred, niveau 3)
- **Date** : 19/12/2026
- **Ticket** : v2-realisme/L183b ; suite : L184, lot de hauteur de ligne de phase 2 (aucun lot ouvert : `L53` à `L53c` livrés, `L53c` clos sans correction ; à nommer), porte 2 (`L54`)
- **Question** : après M1 (plafond de la dernière ligne limitant 79,6 % [78,9 ; 80,4], marge 0,23 m contre 8,55 m de montée requise, déplacement latéral 15,4 m, côté opposé + 27,8 points [26,5 ; 29,1]), faut-il laisser le bloc se compresser, la dernière ligne restant au plafond et les lignes au-dessus montant vers P ?
- **Décision** : proposée : non ; ce serait un étirement (trou défense-milieu d'environ + 8,5 m, sans borne sans ballon : `gap_knots` n'agit qu'avec ballon), et le volet latéral seul vide le côté opposé ; aucune loi propre dans le périmètre de `L183b` ; partie correctif de `L183b` retirée sans code moteur ; D-36 requalifiée (dernière ligne tenue à son plafond par l'attaquant le plus avancé pendant le pressing en moitié adverse) ; porteur : lot de hauteur de ligne (« ballon couvert », loi de temps remplaçant `release_pressure` et le plafond fixe, diagnostic d'abord) ; D-36 ouverte jusqu'à la porte 2 ; `L184` démarre sans `L183b` codé
- **Justification** : M1 ; cause à deux niveaux (référence et plafond de ligne) ; corriger la seule référence déplace le défaut vers l'entre-lignes ou le côté opposé ; pas de seuil ni de valeur cible dans le moteur (réponse du propriétaire du 19/12/2026)
- **Alternatives** : étirement (trou entre les lignes) ; latéral seul (côté opposé vidé) ; ballon couvert dans `L183b` (constantes validées remplacées, hors périmètre et budget) ; dette acceptée sans porteur
- **Niveau** : 3 (Fred) ; leçon section 9 : un contrefactuel de place doit porter les bornes existantes de la loi corrigée (DEC-164 et DEC-166 l'omettaient)
- **Statut** : validée par le propriétaire le 19/12/2026 : « L183b : A. Clôture en mesure seule (diagnostic de couche + sonde M1), aucun code. D-36 requalifiée : « la défense ne monte pas derrière le pressing parce que l'attaquant le plus avancé fixe sa hauteur ». Dette ouverte, porteur nommé : lot de hauteur de ligne « ballon couvert », diagnostic d'abord, avant la porte 2 ; si le lot n'est pas encore créé, porteur « à nommer — cas restant » avec rendez-vous porte 2. L184 démarre ensuite. Le « ballon couvert » ne remplace pas la montée fixe de 5 m ni la limite de la dernière ligne sans diagnostic préalable et sans décision explicite. »

### DEC-168 — `L184` : définitions de lecture du diagnostic du cycle de vie du pressing d'équipe et lecture de l'issue « pas d'excès » (Fred, niveaux 1 et 3)
- **Date** : 19/12/2026
- **Ticket** : v2-realisme/L184 ; suite : étape 2 de `L184` ou dettes D-37 et D-35 ; porte 2 (`L54`)
- **Question** : quelles définitions fixer avant la série pour que la règle à quatre issues s'applique sans ambiguïté, et comment établir l'excès sans repère réel complet ?
- **Décision** : définitions (niveau 1) : temps actif = fenêtre ouverte avec porteur adverse ou passe adverse en vol vers un receveur adverse (seul temps où le moteur lit la fenêtre, `defense.py:616-626` et `:741`) ; dénominateur = pas de jeu où l'équipe défend face à un porteur ou une passe adverse, fenêtre ouverte ou non ; partition sans recouvrement du temps actif en temps mort (raison du dernier lancement éteinte : ballon mort, ballon à l'équipe qui presse, terrain repris après une passe en retrait, fin de la transition défensive après un contre-pressing), relances (contrefactuel « une relance ne prolonge pas », instants de lancement fixes) et lancements initiaux ; issue = part ≥ 50 % ; à défaut, part majoritaire séparée par son intervalle : propriétaire ; sinon extension aux graines 100 à 199 ; option A (cinq premières secondes au lancement initial) en information, comme majorant. Issue 4 (niveau 3) : option (a), 17 % du temps sans ballon en pressing haut ou en contre-pressing (FIFA, Coupe du monde féminine 2023) comme borne basse de lecture, jamais cible
- **Justification** : le temps en fenêtre est l'union des fenêtres de 5 s ; les options A et B comptent aux relances du temps qu'un lancement couvrirait de toute façon ; le temps de fenêtre sans effet (ballon à l'équipe qui presse) ne se lit pas ; aucun seuil nouveau ; aucun repère complet trouvé
- **Alternatives** : option A (majorant) ; option B (gonfle l'hypothèse) ; temps mort lu sur tout le temps ; extinction par seuil de temps ou de distance (4e règle de sortie, D-34) ; issue 4 : (b) excès jamais établi, (c) PPDA comme preuve
- **Niveau** : 1 (définitions) et 3 (issue 4)
- **Statut** : validée par le propriétaire le 19/12/2026 : « L184 : 1 (a). La borne de 17 % (temps sans ballon en pressing haut / contre-pressing, FIFA Women's WC 2023) est un repère de lecture enregistré comme borne basse, pas une cible de volume dans le code. Au-dessus de 17 % : suivre la part dominante. Le pressing qui continue alors que sa raison a disparu est un défaut en soi, corrigé sans repère de volume. Aucun correctif ne vise des minutes de pressing ; les gardes couverture et PPDA restent dures. PPDA classé en information, pas en preuve. »

### DEC-169 — `L184` : issue « lancements initiaux dominants » ; étape 2 créée (`L184b` : atteinte du receveur, diagnostic puis correctif conditionnel) (Fred, niveau 3)
- **Date** : 19/12/2026
- **Ticket** : v2-realisme/L184 ; suite : v2-realisme/L184b (2a diagnostic, 2b correctif conditionnel), lot de hauteur de ligne « ballon couvert », porte 2 (`L54`), `L174`
- **Question** : après l'issue « lancements initiaux dominants » (P = 75,6 % [75,2 ; 76,0] ; temps actif : lancements initiaux 75,8 %, relances 17,2 %, temps mort 7,0 % ; 508 lancements par équipe et par match), quel correctif des déclencheurs, dans la loi existante, sans seuil, durée ni cible de minutes ?
- **Décision** :
  - 2a, mesure seule : pour les lancements « passe en retrait » et « réception en reculant » (69,7 % du temps actif), mesurer s'ils sont atteignables (défenseur le plus rapide : temps d'arrivée plus délai de réaction, contre le temps observé du receveur avec le ballon) et l'orientation du receveur. Hypothèse : non atteignables ≥ 50 %. Règle à trois issues (positif, négatif, ambigu).
  - 2b, si 2a est positif : condition d'atteinte au lancement dans `_watch_triggers` (une seule couche), par des fonctions existantes. Attributs : Pace et Acceleration, Anticipation, Agility du receveur. Orientation à la place de la vitesse de recul si B ≥ 50 %. Systémique, attend la porte 2.
  - Seuils de 3 m et 0,5 m/s gardés comme détection de l'événement.
  - Temps mort remesuré après 2b, décision à la porte 2 ; D-35 reste ouverte.
- **Justification** : les déclencheurs sur porteur sont inconditionnels (`defense.py:557-559`) ; en réel, un déclencheur ne s'exploite que si la pression arrive à temps ; correctif ramené à la cause mesurée (contre-pressing et contrôle raté exclus).
- **Alternatives** : régler 3 m ou 0,5 m/s (rustine de volume) ; plafond ou délai entre lancements (durée fixe, cible de minutes) ; rayon de pression fixe ; correctif sans diagnostic ; toucher au contre-pressing ; corriger le temps mort dans la même série
- **Niveau** : 3 (Fred) : constantes existantes sans origine (`BACKWARD_PASS_M`, `BACKWARD_MPS`), lecture nouvelle d'Anticipation (R1 à vérifier par l'expert), sort du temps mort (D-35, DEC-168) ; dessin de la sonde 2a : niveau 1
- **Statut** : validée par le propriétaire le 19/12/2026, trois réponses selon l'avis de Fred :
  - seuils : « Avis de Fred (Recommandé) » ;
  - Anticipation au déclenchement : « Oui, Anticipation (Recommandé) » ;
  - temps mort : « Après 2b, porte 2 (Recommandé) ».

### DEC-170 — `L184b` : issue « négatif » ; clos en mesure seule ; volet temps de D-37 porté par le diagnostic « ballon couvert » (Fred, niveau 3)
- **Date** : 19/12/2026
- **Ticket** : v2-realisme/L184b ; suite : lot de hauteur de ligne « ballon couvert » (à créer, porteur de D-36), porte 2 (`L54`), `L174`
- **Question** : après 31,7 % [31,2 ; 32,3] de temps actif hors d'atteinte (règle « négatif »), quelle suite pour le volet temps de D-37, et où passe la frontière avec `L174` ?
- **Décision** :
  - `L184b` clos en mesure seule ; déclencheurs inchangés (`defense.py:557-559`) ; 2b non créée ;
  - D-37 reformulée : l'excès ne vient pas de l'atteinte ; hypothèse de cause, testée par le lot porteur : il viendrait d'un déclencheur sur l'événement (le ballon recule) et non sur la difficulté du receveur (85,8 % des réceptions en reculant face au jeu, 98,5 % des passes en retrait, toutes les passes en retrait de 3 m déclenchent, 50,7 % des receveurs sans adversaire à moins de 5 m) ;
  - porteur : le lot « ballon couvert », déjà attendu par la porte 2 ; son diagnostic écrit avant la série l'hypothèse « la majorité du temps actif ouvert par les deux déclencheurs suit des réceptions où le ballon est découvert », règle à trois issues contre 50 % (intervalle par grappes, 100 matchs, graines 0 à 99, PC) ; si l'issue est négative, D-37 (volet temps) est jugée à la porte 2 (dette acceptée ou non) ;
  - frontière : la phase 2 décide quand une situation est objectivement favorable au pressing (loi de base, attributs) ; `L174` règle avec quelle facilité une équipe de style Pressing l'accepte (une couche, DEC-131) ;
  - aucun ticket créé maintenant (DEC-108) ; aucune durée, distance ni seuil nouveau (D-19) ; aucune cible de minutes (DEC-168).
- **Justification** : l'atteinte ne fait pas la différence (récupérations pendant la fenêtre 15,9 % des lancements atteignables contre 13,8 % des non atteignables) ; le temps actif vaut à peu près fréquence × 5 s, la sortie a déjà échoué deux fois (`L08c`, `L170`) ; un ballon couvert justifie à la fois la montée de la ligne et le pressing : une seule lecture, une seule couche.
- **Alternatives** : (b) tout le déclenchement au style `L174` en phase 5 (loi de base dans le style ; phases 3 et 4 mesurées sur une défense en pressing 75 % du temps) ; (c) diagnostic séparé sur le signal (doublon avec « ballon couvert »).
- **Niveau** : 3 (Fred) : retour au propriétaire exigé par la règle « négatif », périmètre d'un lot non créé, frontière avec `L174` (DEC-169, DEC-131). Confiance de Fred : moyenne (lien ballon couvert / déclencheur tiré de la connaissance générale du jeu, non mesuré).
- **Statut** : validée par le propriétaire le 19/12/2026 : « A. Ballon couvert (Recommandé) ».

### DEC-171 — `L185` (« Ballon couvert ») : création du lot et définitions de son diagnostic (Fred, niveau 1)
- **Date** : 19/12/2026
- **Ticket** : v2-realisme/L185 ; suite : porte 2 (`L54`), `L174`
- **Question** : quelle définition opérationnelle du « ballon couvert » le diagnostic mesure-t-il, sans seuil ni constante nouvelle, pour tester en une seule lecture D-36 (hauteur de ligne) et le volet temps de D-37 (déclenchement) ?
- **Décision** :
  - lot créé à la reprise, sur demande du propriétaire du 19/12/2026 (« créer le lot « ballon couvert » (phase 2, avant la porte 2, L54 l'attend) : étape 1 diagnostic mesure seule, aucun code avant le résultat ») ;
  - ballon **couvert** = le défenseur le plus rapide arrive à portée de tacle (`TACKLE_RADIUS_M`, `match.py:112`) avant la fin du temps de décision restant du porteur (`ball.next_decision_s`, `match.py:1720`), délai de réaction compris, **et** le porteur n'est pas tourné vers le but adverse (`facing_to_goal_deg` > 90°, `reception.py:43`) ; découvert sinon ; sensibilités : porteur pressé du bloc (`free` = 0), version « ou », sans délai de réaction ; option « lignes de passe dans le dos » rejetée (couche de plus) ;
  - H1 (D-36) : au plafond (domaine M1 du `L183b`), ballon couvert la majorité du temps ; H2 (D-37, « receveur en difficulté ») : la majorité du temps actif ouvert par les deux déclencheurs sur porteur (attribution au dernier lancement) suit une réception découverte ; trois issues contre 50 % chacune, intervalle par grappes, 100 matchs, graines 0 à 99, PC ; issues croisées écrites au ticket ; puissance : SE ≈ 0,3 point, effet minimal détectable ≈ 0,8 point (H2) et ≈ 1,1 point (H1) ;
  - espace dans le dos défini par la sonde (distance entre le joueur de champ le plus bas et son gardien), aucune clé du banc n'existant ;
  - point de niveau 3 en attente, sans effet sur l'étape 1 : sens de la garde PPDA à l'étape 2 (Fred recommande les deux sens, en bande DEC-155), soumis au propriétaire au contrat de l'étape 2.
- **Justification** : « et » plutôt que « ou » : un porteur face au jeu atteint à temps peut encore jouer dans le dos, un porteur dos au jeu mais libre a le temps de se retourner ; avec « ou », H1 serait jouée d'avance. La lecture du temps de décision calculé et de l'arrivée à portée de tacle corrige les deux limites du `L184b` (A2 de l'expert).
- **Alternatives** : porteur pressé du bloc seul (distance sans orientation ni temps) ; lignes de passe dans le dos (modèle absent du moteur).
- **Niveau** : 1 (Fred) : conception d'une mesure, sans effet sur le moteur et sans constante nouvelle.
- **Statut** : autorisée (niveau 1) ; création du lot demandée par le propriétaire le 19/12/2026.

### DEC-172 — `L185` : issue tenue par la définition ; clos en mesure seule ; D-36 et D-37 (volet temps) jugées à la porte 2 (Fred, niveau 3)
- **Date** : 19/12/2026
- **Ticket** : v2-realisme/L185 ; suite : porte 2 (`L54`), `L174`
- **Question** : l'issue « H1 négative, H2 positive » (règle écrite avant la série) permet-elle de lancer le correctif du déclencheur ?
- **Mesure** (100 matchs, graines 0 à 99, PC, neutre) : au plafond, couvert 4,9 % [4,7 ; 5,1] ; temps actif découvert 98,5 % [98,4 ; 98,6] ; avec « ou » : 81,6 % et 58,5 % ; récupérations pendant la fenêtre : « et » 12,9 % (couvert) contre 15,0 %, « ou » 15,3 % contre 14,9 %, porteur pressé du bloc 17,5 % contre 14,3 % (+ 3,2 points [+ 2,6 ; + 3,8], seule lecture qui sépare les pressings qui récupèrent, réserve A1 de l'expert acceptée) ; montée requise et espace dans le dos identiques, couvert ou non.
- **Décision** : L185 clos en mesure seule ; étape 2 non créée ; aucune relance ; D-36 et D-37 (volet temps) restent des dettes ouvertes, jugées à la porte 2 avec ces chiffres ; aucun ticket créé (DEC-108).
- **Justification** : l'issue tient à la liaison « et » de DEC-171 (un correctif supprimerait environ 99 % des lancements sur ces deux déclencheurs) ; la définition « ou », proposée après la mesure, ne sépare pas non plus les pressings qui récupèrent le ballon, et une relance sur d'autres graines du même moteur ne corrige pas un choix de définition fait après coup.
- **Alternatives** : (A, recommandée par Fred) redéfinir « couvert » en « pressé à temps OU dos au jeu », relance sur les graines 100 à 199 ; (B) appliquer l'issue telle quelle (pressing sur passe en retrait presque supprimé).
- **Niveau** : 3 (Fred) ; confiance de Fred : moyenne.
- **Statut** : validée par le propriétaire le 19/12/2026 : « C. Clore L185 en mesure seule (avis de Claude) ».

### DEC-173 — `L20` découpé en `L20a` et `L20b` ; `L20a` découpé en `L20a1`, `L20a2`, `L20a3` ; conception du marquage sur la passe (Fred, niveau 3)
- **Date** : 19-20/12/2026
- **Ticket** : v2-realisme/L20, L20a ; suite : L20a1, L20a2, L20a3, L20b
- **Question** : quelle conception, en une couche par comportement, pour la conduite du marqueur sur la passe et la contrainte du receveur pris dans le dos ?
- **Mesure** (base et M1, M2, 100 matchs chacune, PC, neutres) : avec contact dans le dos, réception dos au jeu 0,5 % ; marqueur à 6,16 m du receveur en médiane à la réception ; jamais presseur pendant le vol dans 81,4 % des cas (le receveur sort des attaquants marqués, `defense.py:620-629`) ; au départ de la passe, marqueur à 7,17 m (écart médian 4,38 m à sa distance de marquage) ; atteinte du contact avant le ballon 1,6 %.
- **Décision** : contrainte du receveur d'abord (`L20a1`) ; tenue du marquage ensuite, diagnostic d'abord (`L20a2`, systémique) ; conduite du marqueur (coller, rester, passer devant) après, remesurée (`L20a3`) ; contact dans le dos = `TACKLE_RADIUS_M` (1,5 m, repère réel non trouvé) ; contrôle orienté bloqué au contact jusqu'au `L24`.
- **Alternatives** : une conduite « coller » ajoutée au marquage (refusée par Fred : seconde couche « fermer sur le receveur » à côté du presseur) ; laisser le contrôle orienté (option B).
- **Niveau** : 3 (Fred) ; mesures M1 et M2 au niveau 1.
- **Statut** : validée par le propriétaire : « GO découpage L20a puis L20b, lancer L20a » (19/12/2026) ; Q1 « 1,5 m, distance de tacle (Recommandé) », Q2 « A. Bloquer jusqu'au L24 (Recommandé) » (19/12/2026) ; « GO découpage L20a1, L20a2, L20a3, lancer L20a1 » (20/12/2026).

### DEC-174 — `L20a1` : receveur pris dans le dos, troisième version retenue (Fred, niveau 3)
- **Date** : 20/12/2026
- **Ticket** : v2-realisme/L20a1
- **Question** : comment le receveur d'une passe sait-il qu'un adversaire sera au contact dans son dos, sans règle qui change d'avis en cours de vol ?
- **Mesure** (100 matchs, graines 0 à 99, PC) :
  - v1 (lecture à chaque pas, délai de réaction recompté) : avec contact dans le dos, dos au jeu 9,9 % (critère « plus de 50 % » mal posé : dans 72 % des cas la géométrie l'interdit) ; à géométrie possible, la règle se retourne en vol (vraie au dernier pas 52,3 %) ;
  - v2 (lecture au départ de la passe et aux tours de tête, délai compté une fois) : vraie au dernier pas 23,6 % ;
  - v3 (v2, plus un adversaire qui entre à 2 m dans le dos le fait passer à « pris », à sens unique) : vraie au dernier pas 75,2 % [72,6 ; 77,7], dos au jeu quand elle est vraie 63,7 % [60,0 ; 67,4], avant-centre dos au jeu 11,7 % (base 1,1 %), contrôles orientés au contact 0 % (base 58,7 %) ; 12 indicateurs de la batterie dans leur bande.
- **Décision** : v3 retenue d'abord ; à la clôture (passage 1 : expert REJECTED, QC REFUSÉ, test de légitimité et registre des constantes manquants), réserve A2 de l'expert acceptée (le rayon senti de 2 m ne sert plus de rayon de contact : entre deux tours de tête, la même loi est relue sur ce que le receveur perçoit, à sens unique) et réserve A3 tranchée par le retrait du blocage du contrôle orienté (D-42, candidat `L24`) ; **v4 retenue** : règle vraie au dernier pas 75,5 % [72,6 ; 78,4], dos au jeu quand elle est vraie 69,9 % [67,1 ; 72,8], avant-centre dos au jeu 9,4 % ; 12 indicateurs dans leur bande ; `TACKLE_RADIUS_M` et `SENSED_RADIUS_M` inscrits au registre des constantes (`inconnu`, source à chercher ; classement révisé au passage 2, voir Statut).
- **Alternatives** : garder v1 et reformuler le critère ; retirer le correctif et reprendre après `L20a2` (repli prévu si la v3 échouait).
- **Niveau** : 3 (Fred).
- **Statut** : validée par le propriétaire le 20/12/2026 : « Mesurer avant de trancher (Recommandé) », « A. Seconde version ciblée (Recommandé) », « Troisième version (Recommandé) », « Accepter A2 (Recommandé) », « Retirer le blocage » (A3, contre l'avis de Fred et de Claude, qui recommandaient de le garder à titre provisoire) ; passage 2 de la clôture, réserve A1 de l'expert (avis de Fred, niveau 3) : « A1 accepté (option A). Classe les 1,5 m de L20a1 en « paramètre de loi » : point d'arrivée d'une course, non déclencheur, non sourcé, à calibrer à CAL-01 » ; registre en deux lignes (usage du `L20a1` : paramètre de loi ; tacle debout : `inconnu`, dette D-43) ; la validation de Q1 n'est pas une preuve (DEC-113).

### DEC-175 — `L20a2` : modèle de mesure du délai de réaction (élan gardé, A) et conditions
- **Date** : 20/12/2026
- **Ticket** : v2-realisme/L20a2
- **Question** : pendant son délai de réaction à la passe, le marqueur reste-t-il immobile (B, calcul initial), continue-t-il sur sa lancée (A) ou comprend-il la passe instantanément (C) ?
- **Mesure** : essai de 2 matchs (ne sert à aucune décision) : en B, capacité d'un marqueur bien placé 1,9 %, Q0 0,4 % : artefact du délai compté à l'arrêt (0,72 s pour un joueur moyen, vol de 0,5 à 0,8 s).
- **Alternatives** : B (test aveugle) ; C (Anticipation supprimée).
- **Niveau** : 3 (Fred, qui recommandait A).
- **Statut** : validée par le propriétaire le 20/12/2026 : « A. Pendant le délai de réaction, le marqueur continue de courir sur sa lancée, puis corrige vers son point. B refusé : l'immobilité est un artefact de calcul, pas un comportement […]. C refusé : compréhension instantanée = Anticipation supprimée, avantage sans attribut. » ; conditions : vérifier que le moteur fait A (lu : le corps garde son élan, la loi A existe dans `movement.time_to_reach_s` mais les estimations de la défense comptent un temps mort, dette D-44 ; le vrai marqueur reprend sa cible sans délai) ; symétrie du receveur (receveur réel du moteur, variante A en information) ; Anticipation seule pour la durée ; pré-enregistrement au ticket, seuils et règle inchangés. Ordre de la phase 2 fixé le même jour (`docs/NEXT_ACTIONS.md`) ; D-42 portée par `L24` ; D-43 portée par `L23` (ajout chiffré, + 1 h 30). **Résultat** (100 matchs, PC) : Q0 négative, 2,8 % [2,6 ; 3,0] ; cause non confirmée, instrument limité (délai au moins égal au vol, tolérance de 1 m ; réserve A1 de l'expert acceptée par le propriétaire : « Accepter A1 (Recommandé) ») ; pas de correctif, dette D-45 portée par `L20a3`, qui mesure d'abord la proximité à la réception. Réserve A2 (critère 1 du `L186` tautologique) acceptée : « Accepter A2 (Recommandé) ».

### DEC-176 — `L186` : lot porteur de D-37, déclenchement du pressing collectif sur la difficulté du receveur
- **Date** : 20/12/2026
- **Ticket** : v2-realisme/L186 (création, documentation seule)
- **Question** : quel lot porte D-37 (volet temps) avant la porte 2, malgré la règle du 19/12/2026 « pas de nouveau lot pressing isolé avant la porte 2 » ?
- **Décision** : `L186`, phase 2, vague 1, rang 48 (après `L57`, juste avant `L54`) ; le pressing d'équipe ne part sur passe en retrait ou réception en reculant que si le receveur est en difficulté (dos au jeu, ou défenseur le plus proche arrivant avant la fin de son temps de contrôle et de jeu), sans seuil de distance ; ne touche ni D-36, ni la montée de 5 m, ni la limite de la dernière ligne ; contrat pré-enregistré (hypothèse, dénominateur, critères : part des lancements avec receveur en difficulté, récupération dans l'épisode, 12 gardes ; règle) ; une seule série, retrait si échec, pas de deuxième version. D-35 acceptée en phase 2, porteur `L186`, rendez-vous porte 2, sans code. Contrôle des dettes orphelines : D-22 et D-36 sans porteur actif, passées en « porteur à nommer — cas restant », rendez-vous porte 2.
- **Niveau** : propriétaire.
- **Statut** : validée par le propriétaire le 20/12/2026 : « Crée dans la roadmap phase 2 le lot porteur D-37 « Déclenchement du pressing collectif sur la difficulté du receveur », phase 2, vague 1, rang juste avant L54 (après L57), documentation seule, aucun code moteur à ce stade. » ; vaut dérogation écrite pour ce seul lot (règle 3 de l'ordre des phases).

### DEC-177 — `L20a3` étape 1 : contrat de mesure C0 et Q2 (Fred, niveau 1)
- **Date** : 20/12/2026
- **Ticket** : v2-realisme/L20a3
- **Décision** : contrat retenu (option a) : C0 = condition du `L20a` remesurée en modèle A (DEC-175 ; point de contact à `stop_distance_m`, seuil 5 %, trois issues), modèle B en information pour reproduire M2 ; Q2 = parmi les marqueurs à leur distance au départ et passes reçues, part encore à leur distance à la réception, contre 50 %, sur des marqueurs observés. Ajouts à Q2 en information seulement : témoin sans passe (retour vers la moyenne), décomposition receveur / marqueur de la variation pendant le vol, part des passes non reçues et coupées par le marqueur, distance de marquage relue à la réception ; issues de Q2 reformulées (négative : cause non attribuée ; positive : ne vaut que pour les départs pas à leur distance).
- **Alternatives rejetées** : (b) contrefactuel « marqueur tenu » simulé (conduite inventée) ; (c) C0 en modèle B (contredit DEC-175).
- **Critère d'arrêt** : sonde neutre 100 sur 100, autotest vert, reproduction de M2 (20,7 % ; B 5,0 % dans l'intervalle), sinon lecture arrêtée. Atteint.
- **Niveau** : 1 (Fred).
- **Statut** : autorisée (niveau 1), appliquée avant la série.

### DEC-178 — `L20a3` : aucun correctif après C0 et Q2 positives ; clos en mesure seule ; « coller » candidat du `L20b` (Fred, niveau 3)
- **Date** : 20/12/2026
- **Ticket** : v2-realisme/L20a3
- **Question** : quel correctif (coller, rester, aucun) après C0 7,9 % [7,2 ; 8,6] et Q2 77,7 % [76,2 ; 79,2] (100 matchs, PC) ?
- **Mesure** : `L20a3-sonde-100.json` : perte pendant le vol portée par le receveur (+ 1,15 m) ; écart de la base hérité du départ (D-45) ; « coller » environ 1,1 cas par match avec passe reçue.
- **Décision** : option C : aucun correctif dans `L20a3`, clos en mesure seule ; « coller » volet candidat du `L20b` (couche du presseur), mesuré à son lancement ; D-45 ouverte, porteur à nommer — cas restant, rendez-vous porte 2 ; lien D-44 (`L164`).
- **Alternatives** : (a) conception complète (titre gardé pendant le vol et « coller ») ; (b) « rester » seul.
- **Niveau** : 3 (Fred recommande C ; écart à la règle pré-enregistrée « C0 positive : contrat de l'étape 2 »).
- **Statut** : validée par le propriétaire le 20/12/2026 : « C, rien dans L20a3 ».

### DEC-179 — `L20b` étape 1 : contrat du diagnostic H1 à H4 corrigé avant la série (Fred, niveau 1)
- **Date** : 20/12/2026
- **Ticket** : v2-realisme/L20b
- **Décision** : H1 devient le contraste « cible `press_point` moins approche directe », intérieur moins extérieur, contre + 5 points (la compacité du bloc fixait la négative) ; H2 devient « à portée de tacle dans la seconde, sans soutien moins avec soutien », contre − 5 points (la distance d'arrêt fixait la positive) ; H3 mesure la vitesse de rapprochement divisée par la vitesse maximale, dos au jeu moins de face, par tranches de distance (la règle du `L20a1` biaisait vers la négative) ; H4 lit le presseur au dernier pas avant la réception, graines 0 à 199 ; anciennes statistiques en information ; deux autotests ajoutés.
- **Alternatives rejetées** : contrat tel quel ; direction du porteur comme critère de H1 (autre couche).
- **Niveau** : 1 (Fred). **Statut** : autorisée (niveau 1), appliquée avant la série.

### DEC-180 — `L20b` : découpage de l'étape 2 après H1 à H3 positives et H4 négative (Fred, niveau 3)
- **Date** : 20/12/2026
- **Ticket** : v2-realisme/L20b
- **Mesure** : `L20b-sonde-200.json` (PC) : H1 − 20,3 points (fermer l'intérieur absent) ; H2 + 0,0 point (temporiser absent) ; H3 − 0,107 (sortir fort absent) ; H4 37,6 % (un autre défenseur presse le point de réception).
- **Décision** : L20b1 (fermer l'intérieur : côté fermé = menace la plus dangereuse, passe lue ou conduite vers le but, par `decision.danger` ; Anticipation seule ; retrait de `SHOT_LANE_RANGE_M`), étape 2 du `L20b`, systémique ; L20b3 (diagnostic de cause de sortir fort et coller, mesure seule) en fin de phase 2 avant `L54` ; L20b2 (temporiser : principe accepté, mesure à situations comparables avant toute loi), dette D-46, ticket créé à la reprise ; au plus deux conditionnels actifs (DEC-108).
- **Alternatives** : un correctif unique sur `press_point` ; trois correctifs ouverts ensemble ; tout en dette.
- **Niveau** : 3. **Statut** : validée par le propriétaire le 20/12/2026 : « Plan de Fred (Recommandé) » ; « La menace la plus forte (Recommandé) » ; « Oui, mesurer d'abord (Recommandé) » ; « Retirer (Recommandé) ».

### DEC-181 — `L20b1` : menace « conduite » lue à la portée des conduites du porteur (Fred, niveau 3)
- **Date** : 20/12/2026
- **Ticket** : v2-realisme/L20b (étape 2, L20b1)
- **Décision** : le presseur compare le danger (`danger.danger`) du receveur lu à celui du point atteint par une conduite de `DRIBBLE_REACH_M` (10 m) vers le centre du but défendu, borné au but (`defense.carry_point`) ; `DRIBBLE_REACH_M` est un paramètre partagé, importé de `decision.py` où il borne déjà les conduites évaluées par le porteur : ni constante nouvelle, ni seuil qui force l'issue. Garde de bascule : changements du côté fermé par épisode contre la base (0,706).
- **Alternatives rejetées** : danger à la position du porteur (comparaison dégénérée) ; `decision.free_point` (dépend du presseur lui-même, import croisé, lecture d'Anticipation de plus) ; portée propre au défenseur (constante nouvelle sans repère).
- **Niveau** : 3. **Statut** : validée par le propriétaire le 20/12/2026 : « Oui, 10 m — mais inscris-le comme paramètre partagé déjà utilisé par le porteur, pas comme nouvelle constante ni seuil qui force l'issue ; mêmes critères et critère d'arrêt écrits avant la série, retrait si plus de passes en profondeur ou de face-à-face. »

### DEC-182 — `L20b1` : critères 1 et 2 jugés sur un instrument démenti ; mesure corrigée pré-enregistrée, correctif non fusionné (Fred, niveau 3)
- **Date** : 20/12/2026
- **Ticket** : v2-realisme/L20b (étape 2, L20b1)
- **Mesure** : `L20b1-apres-sonde-100.json` (PC) : critère 1 − 17,1 [− 18,2 ; − 16,0] points (seuil + 5), critère 2 + 3,1 [+ 2,1 ; + 4,0] (sens inverse) ; critères 3 (0,640 contre 0,706) et 4 tenus, batterie dans sa bande ; témoins buts 6,26 → 4,70, tirs − 25 % (règle 4, sans alerte).
- **Diagnostic (Fred)** : `h1_sign` mesure le sens de rotation de la cible depuis l'approche directe, pas sa position finale par rapport à la ligne porteur → centre du but ; un presseur venu de l'axe qui rejoint cette ligne est compté « extérieur ». Conclusion H1 de l'étape 1 : non établie ; critères 1 et 2 sans valeur ; critères 3 et 4 valides.
- **Décision** : option A sous conditions : mesure corrigée pré-enregistrée (situations, dénominateur, définition « entre le porteur et le but », comparaison ancien/nouveau moteur) ; séries échouées conservées ; pas de seuil binaire non justifié ; correctif sur la branche, non fusionné ; défaut non confirmé : retrait ; confirmé : clôture sur cette mesure, sans nouvelle version.
- **Alternatives** : (B) retrait immédiat du correctif ; (C) seconde version du correctif sans nouvelle mesure.
- **Niveau** : 3. **Statut** : validée par le propriétaire le 20/12/2026 : « A, sous condition : la mesure corrigée est pré-enregistrée avant de tourner (situations, dénominateur, définition « entre le porteur et le but », comparaison ancien/nouveau moteur) ; la série échouée reste au dossier, non effacée. Le seuil « moins d'une fois sur deux » de Fred n'est pas une loi : soit il est justifié avant la mesure comme fréquence minimale d'intérêt, soit la mesure reste descriptive sans seuil binaire. Le correctif reste sur la branche, non fusionné. Si la mesure corrigée ne confirme pas le défaut, retrait ; si elle le confirme, clôture sur cette mesure, sans nouvelle version. »

### DEC-183 — `L20b1` : contrat de la mesure corrigée (« entre le porteur et le but ») avant la série (Fred, niveau 1)
- **Date** : 20/12/2026
- **Ticket** : v2-realisme/L20b (étape 2, L20b1)
- **Décision** : « fermé » = cible du presseur dont la projection sur le segment porteur → point de conduite (`carry_point`) tombe dans ]0 ; longueur] et à au plus `TACKLE_RADIUS_M` (1,5 m, rayon de contact du moteur, seuil de sonde, valeur sans source D-43) de ce segment ; « dépassé » = projection ≤ 0 ; « ouvert » sinon (côté en information) ; classement par signe d'angle en sensibilité. S1 (part « ouvert » de la cible, écart apparié par graine) = vérification que la loi agit ; S2 (porteur vers le but à 0,5 m/s ou plus) jugé brut et standardisé sur deux strates (élan au pas précédent ; distance au but < 30, 30 à 50, > 50 m ; poids des deux moteurs réunis). Défaut confirmé si S1, S2 brut et S2 standardisé ont leur intervalle entièrement sous 0 ; sinon retrait (DEC-182). Aucun seuil d'ampleur ; ampleur rapportée en pas par match. Receveur de référence : le plus proche du but défendu (premier de `_lane`). Arrêt de l'instrument : neutralité 100 sur 100 sur les deux moteurs, code du candidat identique à la série échouée, autotests verts, au moins 2 000 pas S et 100 pas par strate et par moteur.
- **Alternatives rejetées** : signe d'angle avec tolérance nulle (tranche à quelques centimètres) ; demi-plan à 90° (« côté but », pas « entre ») ; jugement sur la position réelle (autre couche) ; fréquence minimale (écartée par DEC-182) ; S2 brut seul (biais de composition).
- **Niveau** : 1 (Fred). **Statut** : autorisée (niveau 1), appliquée avant la série.

### DEC-184 — `L20b1` : « chemin libre » = côté ou derrière le porteur ; la réaction du porteur seule tranche (Fred, niveau 3)
- **Date** : 20/12/2026
- **Ticket** : v2-realisme/L20b (étape 2, L20b1)
- **Mesure** : essai graines 0 et 1 (PC, sans valeur de décision) : cible « ouvert » 0,0 % sur les deux moteurs ; base « derrière » 30,4 %, candidat 0,5 %. Cause géométrique : cible à `stop_distance_m` (0,8 à 1,6 m), distance au segment ≤ 1,6 m contre un seuil de 1,5 m : « ouvert » presque inatteignable (erreur de la correction C1, DEC-183). S2 vu sur l'essai (base 87,8 %, candidat 92,3 %), signalé, non utilisé.
- **Décision** : « chemin libre » = côté ou derrière le porteur (composantes rapportées séparément) ; S1 descriptif, hors de la règle ; défaut confirmé si S2 brut et S2 standardisé ont leur intervalle entièrement sous 0, sinon retrait, sans nouvelle version ; centres et passes de côté (issue de la possession, cônes à 45°) ajoutés en description ; atteignabilité de chaque classe pour Aggression 1, 50, 99 et validation sur l'ancien moteur sur cas vérifiés à la main, avant la série ; l'essai ne fixe aucun seuil.
- **Alternatives rejetées** : contrat tel quel (issue fixée par l'instrument) ; seuil latéral relatif à la distance d'arrêt (seuil nouveau posé après l'essai).
- **Niveau** : 3. **Statut** : validée par le propriétaire le 20/12/2026 : « A, avec conditions : regroupement « chemin libre = côté ou derrière le porteur » écrit au ticket avant la série (DEC-184, essai signalé) ; règle de décision inchangée ; vérification d'atteignabilité par catégorie (Aggression 1/50/99) avant la série ; sonde validée sur l'ancien moteur sur cas vérifiés à la main ; l'essai 2 matchs ne fixe aucun seuil ; l'indicateur reste descriptif, seule la réaction du porteur tranche ; ajouter centres et passes de côté à la mesure ; si la série ne confirme pas le défaut, retrait ; pas de nouvelle version. »

### DEC-185 — Méthode : validation de toute sonde de comportement avant série (propriétaire)
- **Date** : 20/12/2026
- **Origine** : instruments démentis du `L20b1` (DEC-182, DEC-184).
- **Décision** : règle en cinq points (validation sur l'ancien moteur et cas vérifiés à la main, chiffres de la base retrouvés ; atteignabilité de chaque catégorie et seuil sur données réelles ; essai de 2 matchs = contrôle technique, jamais décision ; correction d'instrument écrite au ticket avant la série suivante, essai vu signalé, série échouée archivée ; pas de comportement absent du moteur simulé par la sonde sans le dire, sinon dette nommée). Inscrite dans `docs/agents/portes.md` (section « Validation des sondes de comportement avant série », après la règle commune) et dans la checklist de lancement de `docs/agents/poste-pc.md` (point 5 « Avant de lancer »). Documentation seule ; ni lot, ni ticket.
- **Niveau** : propriétaire. **Statut** : décidée par le propriétaire le 20/12/2026 : « Ajoute à la méthode, en documentation seule (aucun code moteur), la règle de validation de sonde, à appliquer à toute sonde de comportement avant série […] Pas de nouveau lot, pas de nouveau ticket. »

### DEC-186 — `L20b1` : validation partielle déclarée ; catégorie rare ou vide = « cause non confirmée — instrument limité », sans retrait (propriétaire)
- **Date** : 20/12/2026
- **Ticket** : v2-realisme/L20b (étape 2, L20b1)
- **Décision** : le rapport écrit « validation partielle — mesure nouvelle, aucun chiffre de comportement de base retrouvé » ; il donne la fréquence de « chemin libre » et « fermé » sur la série de base et vérifie à la main des occurrences réelles de « chemin libre » ; si une de ces deux catégories est rare (moins de 100 pas S sur la base, seuil de puissance de DEC-183) ou vide, verdict « cause non confirmée — instrument limité », jamais « pas de défaut », pas de retrait du correctif sur cette base. Écrit pendant la série « base », avant lecture de tout résultat.
- **Niveau** : propriétaire. **Statut** : décidée par le propriétaire le 20/12/2026 : « Trois ajouts obligatoires au rapport de L20b1 : (1) écrire noir sur blanc « validation partielle — mesure nouvelle, aucun chiffre de comportement de base retrouvé » ; (2) donner la fréquence observée de chaque catégorie sur la série de base (« chemin libre » / « fermé »), et vérifier à la main au moins quelques occurrences réelles de « chemin libre » ; (3) si une catégorie est rare ou vide, le verdict est « cause non confirmée — instrument limité », jamais « pas de défaut », et pas de retrait du correctif sur cette base. »

### DEC-187 — Méthode : l'indicateur qui décide du verdict mesure l'effet attendu à l'écran (propriétaire)
- **Date** : 20/12/2026
- **Origine** : réserve A2 de l'expert au `L20b` (S2, progression vers le but, ne distinguait pas le porteur poussé vers la touche ; D-47).
- **Décision** : point 6 ajouté à la règle de validation des sondes (DEC-185) : tout indicateur qui décide du verdict mesure l'effet attendu à l'écran, pas un proxy géométrique ; le ticket écrit en une ligne l'effet attendu et l'indicateur qui le mesure ; un proxy est autorisé s'il est déclaré et accompagné d'un indicateur direct (direction, pertes) ; un indicateur incapable de distinguer l'effet visé ne peut fonder ni un retrait ni une validation. Inscrit dans `docs/agents/portes.md` (section « Validation des sondes de comportement avant série », point 6) et dans la checklist de lancement de `docs/agents/poste-pc.md` (point 5 « Avant de lancer »). Documentation seule ; ni lot, ni ticket.
- **Niveau** : propriétaire. **Statut** : décidée par le propriétaire le 20/12/2026 : « Ajoute au point 6 de la section « Validation des sondes de comportement avant série » de docs/agents/portes.md, et à la checklist de lancement : tout indicateur qui décide du verdict mesure l'effet attendu à l'écran, pas un proxy géométrique. […] Documentation seule, DEC-xxx, aucun lot ni ticket. »

### DEC-188 — `L186` : contrat exécutable du déclenchement du pressing sur la difficulté du receveur (Fred, niveaux 1 et 3 ; propriétaire)
- **Date** : 20/12/2026
- **Ticket** : v2-realisme/L186 (lancé sur dérogation du propriétaire du 20/12/2026, règle 3) ; suites : porte 2 (`L54`), `L164` (D-44)
- **Décision** : receveur en difficulté = (a) dos au jeu au contact, définition du contrôle (`timed_kind` : contrôle à l'aveugle ou corps à plus de 120° du but ; paramètres de définition existants, aucun second seuil), gardé dans l'état du ballon au contrôle réussi et remis à `None` à toute autre attribution du ballon ; OU (b) loi d'atteinte du `L185` (`arrival_time_s` jusqu'au point à `TACKLE_RADIUS_M` + `reaction_delay_s`, min sur les joueurs de champ, contre le temps de décision restant ; une seule loi, sans `reacted_s`) ; relances comprises ; test d'intestabilité écrit avant la base ; critère 1 = baisse de P (part du temps de défense en fenêtre de pressing d'équipe) et des joueurs-secondes de suivi, intervalle apparié sous 0, prédiction mécanique et règle d'ambiguïté (moitié de la baisse prédite) ; critère 2 = taux de récupération par lancement sans baisse ; garde = récupérations totales par match sans baisse ; puissance et effet minimal détectable déclarés avant la série pour chacun ; gardes du `L185` reprises (espace et courses dans le dos) ; PPDA attendu en hausse vers la bande réelle, alerte seulement si sortie de bande ou baisse ; sens prédit de la batterie écrit avant la série (vitesse haute et hauteur du bloc en baisse, compacité incertaine) ; sonde sous-classe du `L185` validée sur le moteur du `L185` (`9133a47`).
- **Alternatives** : recalcul de l'orientation au pas du déclencheur (cap déjà tourné, ballon dans le dos perdu) ; `ReceptionEvent.kind` seul ; atteinte au point exact du receveur ; critère « baisse ≥ X points » (cible de minutes, DEC-168) ; récupérations totales en information seulement ; PPDA en garde « ne se dégrade pas » (contredirait le critère 1).
- **Niveau** : 3 (Fred) pour l'orientation, les critères, la garde, les gardes du `L185` et la batterie ; 1 pour l'atteinte et la sonde. **Statut** : validée par le propriétaire le 20/12/2026 : « Q1 — A. « Dos au jeu » = même définition que le contrôle […] Pas de second seuil. » ; « Q2 — A. […] « Sans ampleur visée » n'exempte pas du calcul de puissance. » ; « Q3 — A pour l'espace dans le dos et les courses adverses dans le dos. Réserve sur le PPDA. […] PPDA en hausse vers la bande réelle ; alerte seulement si sortie de bande ou baisse. » ; « Q4 — A. Prédiction écrite avant la série […] jamais réinterprétée après coup. »
- **Suite** (20/12/2026) : série unique (100 matchs, graines 0 à 99, PC) : critères 1a, 1b et 2 tenus, garde des récupérations totales en échec (108,7 → 100,7 par équipe et par match, − 8,0 [− 10,0 ; − 6,0], bande ± 5,4) ; correctif retiré par la règle déclarée (« retrait si l'un manque »), archivé `.scratch/v2-realisme/mesures/L186-correctif-retire.patch` ; D-37 et D-35 à la porte 2 (`L54`).

### DEC-189 — `L186` : paire Anticipation + Teamwork déclarée sur la cible de « tenir sa place » (test 99 contre 11) (Fred, niveau 3 ; propriétaire)
- **Date** : 20/12/2026
- **Ticket** : v2-realisme/L186
- **Constat** : après le code du `L186`, le test « attribut 99 contre 11 » signale Anticipation + Teamwork sur la cible de « tenir sa place » (instant 73 des graines 0 à 3) ; cas préexistant : le filtre `defense.in_difficulty` n'est pas appelé à cet instant et le forcer ne change rien ; déjà vu au `L138a` (graines 32 à 63), jamais tranché ; révélé par le changement de trajectoires. Mesure M1 (Fred, niveau 1) : 100 % de l'écart d'Anticipation (+ 1,30 m) passe par la ligne de passe lue (`bloc._update_lanes`, contexte « placement sur une ligne de passe ») ; 0 % par le délai de réaction.
- **Décision** : paire déclarée dans la table « Paires déclarées » de `docs/CARTE_ATTRIBUTS_V2.md` pour `tenir sa place` seulement (seule action prouvée) : Anticipation choisit l'endroit (la ligne de passe fermée), Teamwork le moment (retard à suivre la ligne) ; scène rare déterministe `_lane_read_on_reception` (DEC-037) avec mutation de chaque attribut ; test `test_anticipation_et_teamwork_gardent_chacun_leur_role_sur_la_place` (Teamwork ne change pas la ligne lue ; Anticipation, ligne figée, ne change pas la place) ; aucun code moteur.
- **Alternatives** : un seul attribut sur cette cible (change le jeu) ; exemption par contexte dans le test (rustine sur l'instrument, prémisse fausse : Teamwork n'est pas dans le contexte).
- **Niveau** : 3 (Fred). **Statut** : validée par le propriétaire le 20/12/2026 : « A. Déclarer la paire : Anticipation choisit l'endroit (la ligne de passe fermée), Teamwork règle le moment (le retard à suivre la ligne). Inscrire la ligne dans la table « Paires déclarées » avec la scène rare qui le prouve, écrite avant la série ; vérifier qu'aucun des deux n'exerce aussi le rôle de l'autre (pas de double comptage réciproque) ; aucun code moteur. Si la scène rare ne peut pas être produite, laisser la paire « non tranchée » et ne pas s'en servir comme preuve — sans retirer la ligne. »
- **Suite** (20/12/2026, réserve A1 de l'expert à la clôture du `L186` : scène rare écrite pendant la série, pas avant) : acceptée par le propriétaire avec étiquetage obligatoire : « A, avec étiquetage obligatoire au ticket et dans la table « Paires déclarées » : « preuve post-hoc — scène déterministe (graine 12) trouvée pendant la série ; existence seulement, fréquence non revendiquée ; rôles séparés vérifiés par mutation sur moteur actuel ». L'écart d'ordre est inscrit à la leçon. La scène reste au test de non-régression. Toute future utilisation de la paire comme critère (fréquence, typicalité) exigera une scène pré-enregistrée avant série. Sans effet sur le verdict L186, qui reste retiré sur la garde des récupérations. »

### DEC-190 — `L20b2` : rectification, cadrage du lot « Temporiser en un contre un » et porteurs de D-46, D-37 et D-35 (propriétaire)
- **Date** : 20/12/2026
- **Ticket** : v2-realisme/L20b2 (créé) ; suites : `L54` (porte 2)
- **Décision** : `L20b2` est un lot (DEC-180 fait foi ; l'« option A » rappelée par le propriétaire est DEC-182, mesure du `L20b1`), à son rang ; étape 1 diagnostic seul à situations comparables (seul contre soutenu, même distance, même vitesse d'attaquant), soutien (coéquipier à moins de 10 m) et dénominateur définis avant la série, sonde validée (DEC-185) ; non confirmé : mesure seule, D-46 acceptée ; confirmé : un seul correctif, une seule série, retrait si échec ; aucune bande de distance fixe (paramètre de loi à calibrer ou temps d'arrivée) ; critère écrit avant la série : reculer sans que l'attaquant arrive plus facilement aux 16 m ; D-46 portée par `L20b2`, rendez-vous porte 2 ; D-37 et D-35 portées par la porte 2 (`L54`) avec la question ouverte du `L186` ; pas de fusion sur `main` avant la porte 2 (`L20a1` systémique).
- **Niveau** : propriétaire. **Statut** : décidée par le propriétaire le 20/12/2026 : « 1. Mon erreur, à corriger au dossier : le classeur du jour et DEC-180 font foi — L20b2 existe, porteur D-46 ; DEC-182 porte sur la mesure du L20b1. Je retire mon « L20b2 n'existe pas ». Inscris cette rectification au ticket L20b2. 2. L20b2 reste un lot, à son rang — mais étape 1 = diagnostic seul, aucun code avant résultat : mesurer à situations comparables (seul contre soutenu, même distance, même vitesse d'attaquant), définir « soutien » (coéquipier à moins de 10 m) et le dénominateur avant la série ; sonde validée (DEC-185) ; si le défaut n'est pas confirmé, clôture en mesure seule et D-46 acceptée ; s'il est confirmé, un seul correctif, une seule série, retrait si échec. 3. Pas de bande fixe 1,5–3 m : si une distance est proposée, elle est paramètre de loi à calibrer ou émerge du temps d'arrivée — jamais un seuil qui force le comportement. Reculer sans que l'attaquant arrive plus facilement aux 16 m est le critère à écrire avant la série. 4. D-46 : porteur L20b2, rendez-vous porte 2, ligne dans DETTES.md — pas de dette orpheline. D-37/D-35 restent renvoyées à la porte 2 avec la question ouverte (« par quel chemin un pressing sur un receveur tranquille récupère-t-il le ballon ? »), porteur nommé. 5. Fusion main : pas de GO — d'accord, L20a1 systémique attend la porte 2. »

### DEC-191 — `L20b2` : contrat de l'étape 1, indicateur direct de l'approche du presseur ; confirmation sur le comportement seul (Fred, niveau 1)
- **Date** : 20/12/2026
- **Ticket** : v2-realisme/L20b2 (étape 1, diagnostic)
- **Décision** : effet attendu : seul face à un attaquant lancé, le défenseur ne monte pas sur lui ; indicateur du verdict : part des épisodes où la vitesse du presseur projetée vers le porteur, moyennée sur la phase d'approche (de l'ouverture au premier pas à 1,5 m ou moins, coupée à 1 s ou à la fin de l'épisode), est positive, seul moins soutenu, standardisée sur les 9 cases d0 × v0 (d0 ≤ 1,5 m exclus, au moins 30 par groupe), intervalle par bootstrap par grappes de match ; règle contre − 5 points (confirmé au-dessus, non confirmé en dessous, ambiguë sinon ou moins de 1 000 seuls : graines 100 à 199, puis le propriétaire) ; « à portée dans la seconde » (indicateur du `L20b`) devient un proxy déclaré, en information ; soutien « à moins de 10 m » du porteur, strict, validation en « ≤ » du `L20b` ; censure avant 1 s rapportée ; garde de prémisse (moins de 50 % des soutenus montent : retour à Fred) ; enjeu (entrée dans les 16 m dans les 10 s, ouvertures dans la surface exclues, strates avec la distance au but, écart-type par graine) = base du critère de l'étape 2, jamais condition de la confirmation (option A) ; validation DEC-185 complétée.
- **Alternatives rejetées** : proxy « à portée dans la seconde » pour le verdict (incapable de distinguer l'effet, DEC-187) ; indicateur continu avec une marge (seuil nouveau) ; option B, enjeu requis (sélection, contrefactuel absent du moteur) ; distance au but dans le verdict (puissance).
- **Niveau** : 1 (Fred). **Statut** : appliquée (N1), écrite au ticket avant tout essai et toute série.

### DEC-192 — `L20b2` : réponses du propriétaire à Q1 à Q5 du contrat de l'étape 2 ; M1 pré-enregistrée avant le code (propriétaire)
- **Date** : 20/12/2026
- **Ticket** : v2-realisme/L20b2 (étape 2)
- **Décision** : contrat de Fred retenu en A sur les cinq questions : Q1 loi par temps d'arrivée (instant du contact réglé sur l'arrivée du couvreur), sans attribut mental ; Q2 arrêt de la temporisation à l'approche de la surface (16,5 m) ; Q3 bande des entrées dans la surface sur la différence appariée par graine (environ ± 1,2 point), pas 4,2 points ; Q4 C1 à C4 en échec = retrait, une garde de la batterie ou des dettes hors bande = rejeu du même code sur les graines 100 à 199 puis décision du propriétaire ; Q5 limite « aucune variation mentale du choix de temporiser » inscrite dans D-46. M1 avant le code, pré-enregistrée (dénominateur, définition de « part trop grosse », règle de décision écrits avant la série), sinon elle ne peut pas bloquer le code. `COVER_DEPTH_M` (6 m) étiqueté paramètre de loi et `PENALTY_AREA_DEPTH_M` (16,5 m) paramètre de géométrie, pas des constantes physiques. Aucun code avant M1.
- **Niveau** : propriétaire. **Statut** : décidée par le propriétaire le 20/12/2026 : « Oui, je suis Fred sur les cinq, en A : Q1 loi par temps d'arrivée, sans attribut mental ; Q2 arrêt à l'approche de la surface (16,5 m) ; Q3 bande sur différence graine par graine ± 1,2 point, pas 4,2 ; Q4 C1–C4 = retrait, gardes = rejeu 100–199 puis décision propriétaire ; Q5 limite « aucune variation mentale du choix de temporiser » inscrite dans D-46. M1 avant code, mais pré-enregistrée : dénominateur, définition de « part trop grosse », règle de décision écrits avant la série ; sinon elle ne peut pas bloquer le code. 6 m et 16,5 m étiquetés paramètres de loi/géométrie, pas constantes physiques. Pas de code avant M1. »

### DEC-193 — `L20b2` : instant de la rencontre à vitesse relative comme référence de la loi du contact (variante A) (Fred, niveau 3 ; propriétaire)
- **Date** : 20/12/2026
- **Ticket** : v2-realisme/L20b2 (étape 2, systémique)
- **Question** : la loi de DEC-192, codée avec t_c = temps du presseur jusqu'à un point de contact supposé immobile, a une marche à l'exécution (scène S3 : sauts de 0,2 à 0,3 s ; freinage d'environ h au basculement) ; quelle référence ?
- **Décision** : t_m = (d − stop)/(own + h), own = (d − stop)/t_p, t_p = `arrival_time_s(presseur, press_point)` (instant de la rencontre, à vitesse relative) ; T = t_m + max(0, min(t_s, t_b) − t_m) · h/(own + h) ; tests d'entrée sur t_m ; aucune constante, aucun attribut nouveau, D-44 non touchée. La durée d'attente réduite (environ moitié moins) est la conséquence de la loi corrigée, pas une réécriture de DEC-192 : l'ancienne attente reposait sur un modèle faux (attaquant immobile). Les temps de S3 (2,0 à 3,2 s) sont des observations de scène, pas des constantes. Critère S3 écrit avant le prototype de A' : contacts finis à l'horizon de 10,6 s, aucun écart de plus d'un pas vers le haut ni vers le bas, couvreur à 20 m au moins 2 pas plus tard que sur le point. Puissance de C1 vérifiée avant la série ; C1 en échec : retrait, D-46 ouverte, pas de variante suivante.
- **Alternatives rejetées** : A' (rencontre, poids h/own) : échoue au critère pré-écrit et présente une inversion (aide plus loin → engagement plus tôt) ; B (définition d'origine) : saccade ; exécutions mélangées (effet effacé ; écart jamais refermé).
- **Niveau** : 3 (Fred). **Statut** : décidée par le propriétaire le 20/12/2026 : « A acceptée. Inscris au ticket et en DEC que la durée d'attente réduite (environ moitié moins) est la conséquence de la loi corrigée — temps de rencontre à vitesse relative — et non une réécriture de DEC-192 : l'ancienne attente reposait sur un modèle faux (attaquant immobile). Les temps 2,0–3,2 s de S3 sont des observations de scène, pas des constantes. Vérifie avant la série que la puissance de C1 reste suffisante avec l'attente réduite ; si C1 échoue, retrait, D-46 reste ouverte, pas de variante suivante. A' écartée (échoue au critère pré-écrit et présente une inversion : aide plus loin → engagement plus tôt) ; B écartée (saccade). »

### DEC-194 — `L20b2` : arrêt sans série sur prédiction de puissance de C1 (Fred, niveau 3 ; propriétaire)
- **Date** : 20/12/2026
- **Ticket** : v2-realisme/L20b2 (étape 2, systémique)
- **Question** : le contrôle de puissance (DEC-193) a validé le rejeu : contraste de base + 8,0 contre + 9,1 en réel, accord 95,5 % sur 25 190 épisodes, 100 matchs, PC. Il prédit pour la loi A un contraste de + 7,4 [+ 6,3 ; + 8,4] points, au-dessus de − 5. Faut-il jouer la série, l'arrêter ou redéfinir C1 ?
- **Décision** : arrêt sans série. Le correctif est retiré et archivé (`L20b2-correctif-retire.patch`), sans variante, et C1 n'est pas redéfini maintenant. D-46 reste ouverte avec deux questions : le comportement de base entre 5 et 10 m, et la définition réelle d'une couverture. La limite « aucune variation mentale » est maintenue. Porteur : `L20b3`, rendez-vous à la porte 2.
- **Justification** : le contrat avait placé C1 là où la loi ne peut pas agir. Avec un attaquant à 5 m ou moins, la rencontre arrive en 0,2 à 0,6 s, et la reprise du recul demande 0,7 à 1 s (ordres de grandeur de Fred, non mesurés). De plus, la loi A traitait presque pareil seuls et soutenus (− 4,7 contre − 4,2 points), avec deux lectures possibles : un défaut de la loi ou un défaut de l'instrument. Le contrôle de puissance fait avant la série a fonctionné.
- **Alternatives rejetées** : jouer la série (échec attendu, information faible, risque de lecture post-hoc) ; redéfinir C1 entre 5 et 10 m (critère changé après le résultat, une seconde version déguisée).
- **Niveau** : 3 (Fred). **Statut** : décidée par le propriétaire le 20/12/2026 : « Oui, retrait sans jouer la série, avis de Fred. Inscris au ticket : C1 échoue par prédiction de puissance (contraste prédit +7,4 contre seuil −5), code archivé, aucune série, pas de variante, C1 non redéfini maintenant. Note au dossier que le contrat avait placé C1 là où la loi ne peut pas agir (attaquant à ≤ 5 m : rencontre en 0,2–0,6 s, reprise du recul en 0,7–1 s) et que le contrôle de puissance avant série a fonctionné — leçon conservée. D-46 reste ouverte avec ses deux questions (comportement de base entre 5 et 10 m ; définition réelle d'une couverture) et un porteur nommé — candidat : le prochain lot de la chaîne L20 ou L23 — rendez-vous porte 2 ; pas de dette orpheline. Reprends l'ordre de la phase 2 (L23 en tête, ou L20b3 s'il est classé avant — vérifier le classeur du jour). »

### DEC-195 — `L23a` : portée du tacle debout, source partielle (portée de jambe sans pas d'appel), rayon du moteur gardé « inconnu », D-43 précisée, couplage déclaré (Fred, niveau 3 ; propriétaire)
- **Date** : 20/12/2026
- **Ticket** : v2-realisme/L23a (étape 1, recherche de source ; mesure seule) ; suite : porte 2 (`L54`)
- **Question** : les mesures réelles trouvées (portée de jambe pied d'appui fixé, pas maximal) sont-elles une source pour `match.TACKLE_RADIUS_M` (1,5 m, `inconnu`), distance centre à centre défenseur–porteur, ballon au point du porteur, tacle tranché d'un coup ?
- **Décision** : composante sourcée seulement : portée de jambe pied d'appui fixé ≈ 0,85 à 0,90 m jusqu'au centre du ballon pour 1,83 m (Chen et al. 2021, *Applied Sciences* 11(16):7193, citant Rasool et George 2007 ; Y-Balance antérieur, 76 à 84 % de la longueur de jambe ; longueur de jambe = `portee.HIP_SHARE` × taille), variation d'environ 0,11 m entre 1,70 et 1,95 m, inscrite comme constante candidate dans D-43 ; borne qualitative de Chen : à 1,2 m (orteil de l'attaquant → thorax du défenseur), ballon difficile à prendre. Les 1,5 m actuels comptent environ 0,6 m de pas d'appel sans source. Donnée manquante : la distance de départ d'un tacle debout, mesurée, ou la durée (ou longueur) du pas d'appel. `TACKLE_RADIUS_M` reste `inconnu`, aucun code ; `L23a` clos en mesure seule. Le rayon est couplé à `defense._STOP_M` (distance d'arrêt du presseur selon Aggression : 0,8 / 1,2 / 1,6 m) et à `duel.SLIDE_DISTANCE_POINTS` / `duel.slide_candidates` (zone du tacle glissé, validée le 07/12/2026) : tout changement du rayon est systémique ; toute réduction future se fait en un seul lot avec ces deux réglages, jamais en correctif isolé. Porteur et rendez-vous : porte 2 (`L54`).
- **Justification** : les sources mesurent une jambe sans pas ; le moteur, sans pas d'appel modélisé, lit portée + pas. Transposer la portée seule supprimerait la fente réelle, ferait d'Aggression un seuil (distance d'arrêt au-delà du rayon : R1 à diagnostiquer) et déplacerait la zone du glissé.
- **Alternatives rejetées** : A, rayon d'environ 0,85 m selon la taille (pas d'appel supprimé, Aggression devenue seuil, zone du glissé élargie de 1,0 à 1,65 m) ; B, pas maximal de Schulz et al. 2007 (11 jeunes femmes non sportives, pas d'équilibre, choix fait après coup qui retombe sur 1,5 m, cas interdit par le propriétaire) ; C, aucune source (composante sourcée et borne de Chen perdues).
- **Niveau** : 3 (Fred). **Statut** : décidée par le propriétaire le 20/12/2026 : « Choix 1. L23a se clôt en mesure seule, aucun code. Inscris dans D-43 la mesure sourcée de la jambe (85–90 cm, variation ~11 cm selon la taille) comme constante candidate, et précise que les 1,5 m actuels comptent ~60 cm de pas sans source ; la donnée manquante reste la distance de départ du tacle ou la durée du pas d’appel. Corrige la fiche : le rayon est systémique (distance d’arrêt du presseur selon Aggression, zone du tacle glissé), pas local. Rendez-vous porte 2 ; pas de dette orpheline. Toute réduction future du rayon devra être un seul lot avec ces deux réglages, pas un correctif isolé. »

### DEC-196 — `L23b` : protocole du diagnostic « premier touché, premier servi » au ballon libre au sol (Fred, niveau 1)
- **Date** : 20/12/2026
- **Ticket** : v2-realisme/L23b (étape 1, mesure seule)
- **Décision** : épisode = première touche au sol dans `_step_loose_ball`, hors receveur désigné (strate rapportée à part), joueurs de champ ; B = adversaire non écarté au plus petit temps d'atteinte selon la loi DEC-188 (`arrival_time_s` jusqu'à `TACKLE_RADIUS_M` plus `reaction_delay_s`, D-43 référencée sans modification ; sensibilité à `CONTROL_RADIUS_M`, verdict identique exigé) ; disputé si t_B ≤ délai de réception de A ; issue à la première décision de A (sinon premier porteur suivant ou arrêt), canal journalisé ; terciles ; indicateur direct : part gagnée par l'équipe du premier toucheur dans les épisodes disputés et ses contrastes selon Strength, élan, avance, plus part contrée ; verdict par contraste, placebo (non disputés) et contrôle positif, bootstrap par match ; positif : contrat limité aux variables muettes ; négatif : dette, rendez-vous porte 2 ; ambigu : une extension sur les graines 100 à 199, puis le propriétaire ; sonde neutre, validée selon DEC-185.
- **Alternatives rejetées** : tranches fixes 0,25 / 0,5 / 1 s (durées sans attribut) ; distance observée après t0 (ballon placé au centre du porteur) ; portée de 0,85 à 0,90 m (seconde main) ; horizon fixe de 1 s ; comparaison disputé contre non disputé seule (une gêne n'est pas un duel) ; seuil de taux réel non sourcé.
- **Niveau** : 1 (Fred) ; question R1 sur Strength et Aggression annoncée en niveau 3 pour l'étape du contrat de loi. **Statut** : appliquée (niveau 1).

### DEC-197 — `L23b` : amendement d'instrument avant la série, contrôle positif et placebo (Fred, niveau 1)
- **Date** : 20/12/2026
- **Ticket** : v2-realisme/L23b (étape 1, mesure seule ; amendement selon DEC-185, point 4)
- **Décision** : le contrôle positif C_FT(D) de DEC-196 est remplacé par C_PC(D), contraste de K selon les terciles de la chance de contrôle de A lue par `possession.control_probability` au contact, sans tirage ; l'instrument n'est valide que si l'intervalle de C_PC(D) exclut 0 dans le bon sens ; « muette » : intervalle de DiD_X contenant 0, borne haute sous l'estimation de C_PC(D) ; le placebo n'agit que par DiD_X, C_X(N) rapporté sans condition ; First Touch et Composure de A secondaires. Raison structurelle (dilution de First Touch dans K, critère inatteignable), lisible dans le code ; essai des graines 0 et 1 vu et signalé, sans effet sur le choix.
- **Alternatives rejetées** : garder C_FT (règle bloquée en « ambigu ») ; Tackling ou Aggression de B (canal mineur, côté testé) ; distance de B (c'est la variable testée) ; condition propre sur C_X(N) (dégénérée : Strength agit aussi hors dispute).
- **Niveau** : 1 (Fred) ; réserve de Fred : la règle change après un essai vu, l'expert vérifie que la justification tient sans l'essai, sinon niveau 3. **Statut** : appliquée (niveau 1).

### DEC-198 — `L23b` : amendement d'instrument, plafond de la chance de contrôle et groupes à point de masse (Fred, niveau 1)
- **Date** : 20/12/2026
- **Ticket** : v2-realisme/L23b (étape 1, mesure seule ; amendement de DEC-197 selon DEC-185, point 4)
- **Décision** : C_PC(D) = K(p_A au plafond de sa loi, `possession._SUCCESS`) − K(p_A sous le plafond) ; règles de validité et de « muet » inchangées. Groupes de toute variable : terciles sur les disputés de la série, un ex aequo sur une borne allant au groupe du dessous ; en cas de dégénérescence constatée (bornes égales ou groupe extrême vide), trois groupes autour du point de masse (0 pour une différence, sinon la valeur commune des bornes) ; contraste entre les groupes extrêmes ; effectifs rapportés ; aucun seuil de proportion ni effectif minimal ; repli d'office. Essai des graines 0 et 1 vu et signalé (`L23b-essai2.json`), sans décision.
- **Alternatives rejetées** : terciles « robustes » avec un quart minimal (proportion posée à la main) ; départage aléatoire des ex aequo (bruit ajouté) ; pente de régression (change le format du verdict tard) ; abandon du contrôle positif (instrument sans témoin de sensibilité).
- **Niveau** : 1 (Fred) ; réserve de Fred pour l'expert : vérifier que le repli s'applique d'office, sans choix après lecture des contrastes. **Statut** : appliquée (niveau 1).

### DEC-199 — `L23b` : suite du verdict positif, élan de B sans canal, cause dans la gêne lue en distance (Fred, niveau 3 ; décision du propriétaire)
- **Date** : 20/12/2026
- **Ticket** : v2-realisme/L23b (fin de l'étape 1) ; suite : porte 2 (`L54`)
- **Décision** : option A. `L23b` se clôt en mesure seule, aucun code. Dette D-48 « la gêne ignore la vitesse d'approche » (`possession.pressure`, gêne commune lue dans 5 fichiers du moteur (`possession`, `decision`, `cerveau`, `restart`, `scan` : contrôle, délai de réception, erreur de passe, décisions, remises en jeu, perception) ; le tir a sa propre loi de gêne, elle aussi en distance (`shooting.shot_pressure`, `shooting.py:146-161`) ; `match` ne lit que le rayon `PRESSURE_RADIUS_M`, pour le journal des décisions (`match.py:1271-1273`) ; périmètre corrigé le 20/12/2026 (réserve A1 de l'expert, acceptée par le propriétaire)), porteur à nommer — cas restant, rendez-vous porte 2, aucun ticket créé (DEC-108 point 1) ; le correctif futur sera un seul diagnostic puis une seule loi sur cette mesure, jamais un correctif par fichier ; la question « tir inclus ou non dans la loi unique » est portée par le diagnostic de la porte 2, qui mesure d'abord les deux mesures, puis la pose au propriétaire ; le tir n'est pas inclus d'ici là. Strength et l'avance, actives, restent exclues d'une nouvelle loi (R1, DEC-196). Bekkers (arXiv:2501.04712), lu en résumé : repère de lecture, jamais preuve.
- **Alternatives rejetées par le propriétaire** : B, gêne en temps d'atteinte pour le contrôle seul (deux mesures de la même chose, registre des couches) ; C, duel d'impact gagné par le plus lancé (Strength et Balance comptés deux fois).
- **Niveau** : 3 (Fred). **Statut** : validée par le propriétaire le 20/12/2026 : « A. Clôture L23b en mesure seule, aucun code. Inscris la dette « la gêne ignore la vitesse d'approche » avec porteur nommé — soit le diagnostic dédié créé maintenant (numéro libre, phase 2, avant L54), soit « porteur à nommer — cas restant » avec rendez-vous porte 2 (DEC-108) ; pas de dette orpheline. Note au dossier : la gêne est mesurée par distance dans 7 fichiers (contrôle, passe, tir, décisions) — le correctif devra être un seul diagnostic puis une seule loi sur cette mesure, pas sept rustines. L'article de Bekkers n'est lu qu'en résumé : repère de lecture, jamais preuve. B est refusé (deux mesures de la même chose dans le moteur — registre des couches) ; C est refusé (Strength et Balance comptés deux fois). L'écart 95 % contre 98,4 % est modeste et reste visible jusqu'à la porte 2, c'est assumé. »

### DEC-200 — Porteurs des dettes de la phase 2 : pressing à la porte 2, `L20b3` porteur unique de D-45 à D-47, lot `L187` « gêne = temps d'arrivée » (décision du propriétaire)
- **Date** : 20/12/2026
- **Ticket** : projet (documentation seule, aucun code) ; suite du `L23b`, avant `L23c`
- **Décision** : (1) D-35, D-36, D-37 : porteur à nommer — cas restant, rendez-vous porte 2 (`L54`), décision du propriétaire ; aucun lot pressing en phase 2 ; la porte 2 porte la décision binaire : accepter le pressing actuel, ou autoriser la montée de dernière ligne (5 m / limite) pour un lot coordonné ultérieur ; elle n'attend plus le lot « ballon couvert ». (2) `L20b3` élargi : porteur unique de D-45, D-46, D-47 ; diagnostic seul, avant `L54`, une seule série, sonde validée (DEC-185), indicateur = effet attendu (direction du porteur, pertes, distance au départ) ; cause non confirmée : clôture en mesure seule, dettes acceptées, rendez-vous phase 5 ; pas de correctif sans hypothèse actionnable ; fiche créée au lancement (DEC-108). (3) Lot systémique `L187` « Gêne = temps d'arrivée », porteur de D-48, phase 3 (fin de phase, avant `L106`, règle 2), vague 1 ; une seule définition de la gêne (distance → temps d'arrivée), scènes de test, test de légitimité avant code, aucun seuil fixe ; ne démarre pas avant la porte 2 verte ; il reprend les conditions des réserves A1 et A2 du `L23b` (deux gênes mesurées d'abord, question du tir au propriétaire, puissance avant la série). (4) D-44 reste sur `L164`, D-42 sur `L24` ; aucune dette orpheline.
- **Niveau** : décision du propriétaire. **Statut** : validée par le propriétaire le 20/12/2026 : « DETTES.md : D-35, D-36, D-37 → « porteur à nommer — cas restant, rendez-vous porte 2, décision propriétaire ». Aucun lot pressing en phase 2. Inscris à L54 que la porte 2 porte la décision binaire : accepter le pressing actuel, ou autoriser la montée de dernière ligne (5 m / limite) pour un lot coordonné ultérieur. 2. L20b3 : élargis son périmètre — porteur unique de D-45, D-46, D-47. Diagnostic seul, avant L54, une seule série, sonde validée (DEC-185), indicateur = effet attendu (direction du porteur, pertes, distance au départ). Cause non confirmée → clôture en mesure seule, dettes acceptées, rendez-vous phase 5. Pas de correctif sans hypothèse actionnable. 3. Crée un lot systémique « gêne = temps d'arrivée » (numéro libre), porteur de la dette « la gêne ignore la vitesse d'approche », phase 3 (ou après L54 — rang selon le classeur), vague 1. Contenu : une seule définition de la gêne (distance → temps d'arrivée), scènes de test, test de légitimité avant code, aucun seuil fixe. Il ne démarre pas avant la porte 2 verte. 4. D-44 reste sur L164 ; D-42 sur L24 ; aucune dette orpheline. 5. Mets à jour Synthèse, Lots restants, NEXT_ACTIONS, DEC. Documentation seule, aucun code. »

### DEC-201 — `L23c` : protocole de l'étape 1, excès à 10 m attribué par mécanisme et mêlées mesurées contre le réel (Fred, niveau 1 ; point de niveau 3 annoncé)
- **Date** : 20/12/2026
- **Ticket** : v2-realisme/L23c (étape 1, mesure seule)
- **Décision** : catégories (i) à (vi) des défenseurs à moins de 10 et 15 m ; mêlée = au moins 3 joueurs de champ à moins de 2 m du ballon en jeu, 10 Hz, épisodes sans tolérance de trou, sensibilité 1,5 et 2,5 m ; indicateur = part du temps de ballon en jeu passée en mêlée, moteur contre Metrica et SkillCorner ; témoin = épisodes disputés contre non disputés du `L23b` ; issues négative, positive et ambiguë écrites à la fiche avant la série ; série de décision `L23c-base-100`.
- **Alternatives rejetées** : (b) mêlées seules (cause de l'excès à 10 m non nommée, dette orpheline) ; (c) clôture immédiate (cause des mêlées non mesurée) ; tolérance de trou ou durée minimale d'épisode (durée posée à la main).
- **Niveau** : 1 (Fred) ; décalage entre le levier de la fiche et la cause à 10-15 m annoncé en niveau 3 pour la fin de l'étape 1 (options A et B). **Statut** : appliquée (niveau 1).

### DEC-202 — `L23c` : clos en mesure seule ; grappes (D-49) portées par la porte 2, repli `L149` ; `L187` porte D-43 et D-48
- **Date** : 21/12/2026
- **Ticket** : v2-realisme/L23c (étape 1, mesure seule) ; concerne `L54`, `L187`, `L149`, D-43, D-48, D-49
- **Contexte** : verdict positif de l'étape 1 (mêlées : moteur 7,95 % [7,83 ; 8,07] du temps en jeu contre un intervalle réel [0,56 ; 1,30], même verdict à 1,5 et 2,5 m) ; catégorie dominante des joueurs au-delà des deux premiers : pressing attribué (ii), 41,3 % ; 11 782 épisodes de 1 s et plus sur 13 249 sans duel tracé ; défenseurs à moins de 10 m au tiers médian 2,87 contre 1,85 (pressing attribué 1,30). Fred (niveau 3) retire l'alternative A / B de DEC-201 (prémisse de B démentie).
- **Décision** : aucun correctif dans `L23c` ; D-49 « grappes » créée, porteur porte 2 (`L54`), repli `L149` après la calibration, rendez-vous porte 2 ; `L187` porte D-43 et D-48 (journal des tacles debout tentés en condition d'instrument) ; décision pressing de la porte 2 (DEC-200) inchangée ; critère d'arrêt : à la porte 2, la même sonde rejouée ; si le pressing (ii) baisse et que le total reste au-dessus du réel, le reste part au `L149`.
- **Réserve** : le réel n'est pas découpé par rôle — le pressing est la piste la plus forte, pas une preuve ; l'argument « banc sans presseurs contre réel avec presseurs » est retiré.
- **Alternatives rejetées** : B (levier vers le marquage ou la compacité en phase 2 : prémisse démentie, report DEC-082) ; loi d'engagement dans `L23c` (règle d'issue (ii), risque de rustine).
- **Niveau** : 3 (Fred). **Statut** : validée par le propriétaire le 21/12/2026 : « 1. Oui — L23c clos en mesure seule, aucun code moteur. […] 3. D-49 « grappes » créée avec porteur nommé : porte 2, puis L149 en repli après calibration ; rendez-vous porte 2 ; aucune dette orpheline. 4. L187 porte D-43 et D-48 ; mettre à jour la note porte 2 de L54 et nommer L149 comme repli ; inscrire la réserve : « le réel n’est pas découpé par rôle — le pressing est la piste la plus forte, pas une preuve » ; retirer l’argument « banc sans presseurs contre réel avec presseurs ». 5. La décision pressing de la porte 2 (DEC-200) reste inchangée. Si Fred se trompe : même sonde rejouée à la porte 2, puis L149 après calibration ; les grappes restent visibles jusque-là. »
- **Amendement du 21/12/2026 (réserve A1 de l'expert, clôture du `L23c`)** : à la porte 2, la sonde sépare presseur et couverture dans la catégorie (ii) ; si le pressing attribué ne baisse pas, la question de l'engagement du presseur (quel lot, quelle phase) est posée à part au propriétaire ; le `L149` ne garde que la part marquage. Validé par le propriétaire le 21/12/2026 : « Je choisis a : à la porte 2, la sonde sépare presseur et couverture, la question sur l’engagement du presseur vous revient à part, et L149 ne garde que la part marquage. »

### DEC-203 — `L99` : protocole de l'étape 1, risque des passes à travers un groupe décomposé en perception, modèle, exécution et choix (Fred, niveau 1 ; points de niveau 3 annoncés)
- **Date** : 21/12/2026
- **Ticket** : v2-realisme/L99 (étape 1, mesure seule)
- **Décision** : passes de jeu au sol ; adversaires comptés entre 3 m d'avancée et le receveur, à moins de 2 m (sensibilité 4 m) du segment passeur → receveur au lancement ; groupes 0, 1, 2, 3 et plus, porte ou file, strates de longueur et de densité ; quatre maillons : perception (p_vu − p_vrai à la décision), modèle (p_lancement − part non perdue), exécution (atteignables non lecteurs, loi DEC-188, contrefactuel au taux des lecteurs), choix (décalage de groupe 0-1 à valeur réelle au moins égale, sans seuil) ; pivots en différence contre le groupe 0 (ou 0-1), bootstrap par match ; repère R1 (part des passes réussies 2+, SkillCorner, suivi présent), R2 sous réserve du fichier d'événements ; extension de la sonde L139a validée selon DEC-185 ; issues écrites à la fiche avant la série ; correctif éventuel systémique ; une seule série de 100 matchs.
- **Alternatives rejetées** : écart évaluée / réussie seul (table ajustée sur le moteur) ; seuil de « décalage libre » ; bande fixe d'atteinte ; nouvelle sonde de zéro ; comptage près du passeur en principal (gêne D-48, grappes D-49).
- **Niveau** : 1 (Fred). Niveau 3 annoncé : téléchargement des événements SkillCorner ; suite de toute branche positive ; reformulation du critère « forte baisse ». **Statut** : appliquée (niveau 1). Téléchargement autorisé par le propriétaire le 21/12/2026 : « Oui, télécharge les 20 fichiers {id}_dynamic_events.csv dans data/externe/, même source et même licence que le suivi. »

### DEC-204 — `L99` : amendement d'instrument avant la lecture, atteinte = éligibilité à la lecture, contrôle positif par la marge (Fred, niveau 1)
- **Date** : 21/12/2026
- **Ticket** : v2-realisme/L99 (étape 1, mesure seule ; amendement selon DEC-185, point 4)
- **Contexte** : série 1 (`L99-sonde-100.json`) : empreintes 100/100, témoin tenu, contrôle positif C8 en échec (− 0,123 [− 0,146 ; − 0,101]) ; aucun pivot calculé. Cause d'instrument : `reaction_delay_s` (changement de situation de l'équipe) appliqué à une passe en vol.
- **Décision** : « atteignable » = condition de `pass_readers` sans tirage (ni délai de réaction ni portée ajoutée ; DEC-188 abandonnée pour la passe en vol) ; contrôles de reproduction (100 % des lecteurs éligibles, taux de lecture conforme à Anticipation) ; terciles d'avancée selon DEC-198, Mantel-Haenszel, bootstrap par match ; contrôle positif = marge d'avance des lecteurs éligibles ; E = lecteurs contre non-lecteurs éligibles ; le contrôle ne conditionne que E ; composantes stockées pour la sensibilité ; une série unique (la vitesse de pointe effective manque à la série 1). Constat K1 (2 tranches hors IC, écart global − 0,04) renvoyé à la porte 2, en niveau 3 (fiche `L54`).
- **Alternatives rejetées** : délai de réaction gardé et portée au contact (`READER_REACH_M` / `CONTROL_RADIUS_M`) ajoutée (délai hors de son domaine, seuil posé après l'échec) ; strates d'avancée de 6 et 12 m (bornes choisies à la main) ; abandon du contrôle positif (instrument sans témoin de sensibilité).
- **Niveau** : 1 (Fred) ; réserve : la règle change après un essai vu, l'expert vérifie que la justification tient sans lui, sinon niveau 3. **Statut** : appliquée (niveau 1).

### DEC-205 — `L99` : clos en mesure seule ; plusieurs maillons (M, P, C), E non concluant ; dettes D-50 (porte 2), D-51 et D-52 (phase 4) ; critère « forte baisse » reformulé (Fred, niveau 3 ; propriétaire)
- **Date** : 21/12/2026
- **Ticket** : v2-realisme/L99 (fin de l'étape 1) ; concerne `L54`, la phase 4 (avant `L144`), `L164` (D-21)
- **Contexte** : série 2 (`L99-sonde2-100.json`, 100 matchs, PC) ; validation DEC-185 / DEC-204 tenue sauf le contrôle positif de E ; pivots M + 0,041 [+ 0,015 ; + 0,067], P + 0,166 [+ 0,154 ; + 0,180], C vu + 0,327 [+ 0,300 ; + 0,352] ; même population à la décision : surestimation 20,4 points = perception 17,4 + délai 0,6 + modèle 2,4 ; part jouée 2+ moteur 0,87 % contre réel 0,98 à 1,25 % ; réussite 2+ moteur 0,31 à 0,37 contre réel environ 0,43 à 0,54 (SkillCorner, 20 matchs, ordre de grandeur) ; R1 non positif ; aucune clause d'ambiguïté.
- **Décision** : L99 clos en mesure seule, aucun fichier de `v2engine/` ; D-50 (modèle de risque) portée par la porte 2 avec le constat K1, réajustement par la méthode L38b si confirmé (constante au propriétaire, systémique) ; D-51 (perception) et D-52 (choix) : porteur à nommer — cas restant, rendez-vous phase 4, en fin de phase avant `L144`, créé à la reprise, diagnostic d'abord ; aucune dette côté exécution défensive (E non concluant, R2 sous le réel ; D-21 sur `L164`) ; critère « forte baisse » remplacé, pour le lot porteur, par : part jouée 2+ pas sous la borne basse réelle, R1 vers le réel, réussite 2+ qui se rapproche du réel (sens et intervalle, sans bande dure), part jouée contre sa propre lecture vers la référence 0-1, écart évaluée / issue compatible avec 0 et K1 tenu, témoins dans leur bande (DEC-155).
- **Alternatives rejetées** : correctif de la perception et du choix en phase 2 (cause côté passeur, base défensive mouvante) ; réajustement immédiat de la table (gain faible, invalidé par les lots suivants) ; exécution défensive plus sévère (R2 : le moteur est déjà sous le réel) ; garder « forte baisse » (part jouée déjà au niveau du réel).
- **Niveau** : 3 (Fred). **Statut** : validée par le propriétaire le 21/12/2026 : Q1 « Clore, 3 dettes (Recommandé) » ; Q2 « Reformuler (Recommandé) ».

### DEC-206 — `L152` : faute liée à l'issue du tacle, deux facteurs fixes k_g / k_r, rapport ρ = 1/3, conservation sur la population des tacles (Fred, niveau 3 ; propriétaire)
- **Date** : 21/12/2026
- **Ticket** : v2-realisme/L152 (contrat, avant le code)
- **Contexte** : faute tirée sans lien avec l'issue (`duel.py:365-368`) ; `L146` : 46,5 % des tacles en faute, 8,55 gains annulés sur 16,92 par match ; DEC-046 : faute liée à l'issue, même total, un bon tacleur commet un peu moins de fautes. Fred relève qu'une conservation « à chaque tacle » annulerait l'effet de Tackling (contraire à DEC-046). Mesure M1 sur `L146-faute-100.json` (100 matchs, PC, hors moteur) : s_w = 0,430 (4 314 tacles) ; ρ = 1/3 : k_r = 1,402, k_g = 0,467, faute | gagné 0,236, faute | raté 0,603, gains annulés 3,99 par match, masse écrêtée au plafond 5,4 %, fautes attendues - 2,7 % ; ρ = 0,5 : 0,322 / 0,560, 5,44 annulés, écrêtée 3,4 %, - 1,1 %.
- **Décision** : dans `duel.resolve_tackle` seul, faute = min(`TACKLE_FOUL_MAX`, fp_brut × k), k = k_g si le tirage de réussite gagne, k_r sinon (même tirage, aucune lecture d'attribut ajoutée) ; ρ = k_g / k_r = 1/3 ; k_r = 1 / (1 − (1 − ρ)·s_w), s_w = 0,430 mesuré (normalisation dérivée, recalculée au `L80`) ; plafond appliqué une seule fois, après le facteur. Type au registre : ρ `paramètre de loi` (sens sourcé : loi 12 de l'IFAB, Tscholl et al. 2007, Br J Sports Med 41 suppl. 1 ; valeur à calibrer, CAL-01) ; s_w normalisation dérivée. Ablation : ρ = 1 redonne le défaut du `L146` ; ρ = 0 contredit la loi 12. Plafond 0,90 gardé tel quel, sans source : dette D-53. Effet indirect de Strength du porteur sur les fautes subies (il fait rater plus de tacles) accepté. Critère d'arrêt : C1 à C3 du contrat du ticket (graines 0 à 99, PC) ; C4 de Fred (écrêtement ≤ 2 %) remplacé par la dette D-53 sur décision du propriétaire.
- **Alternatives rejetées** : conservation à chaque tacle (Tackling sans effet sur la faute) ; loi continue sur la marge du tirage (paramètres de forme sans source) ; aucune faute sur un tacle gagné (contraire à la loi 12) ; ancrage sur le duel médian (+ 6 à + 9 % de fautes) ; ρ = 0,5.
- **Niveau** : 3 (Fred). **Statut** : validée par le propriétaire le 21/12/2026 : « Trois fois moins (Recommandé) » ; plafond « Garder, inscrire en dette (Recommandé) » ; Strength « Accepter (Recommandé) ».
- **Amendement (21/12/2026, avant le code et la série « après »)** : s_w remesuré sur la base « avant » du ticket (PC, `f7bf4354`, 100 matchs) : 0,441 ; k_r = 1,416, k_g = 0,472 ; prévision : fautes de tacle − 4,0 %, masse écrêtée 5,5 %.

### DEC-207 — `L164` : découpage en diagnostic (`L164a`), lecteurs sur le temps d'arrivée commun (`L164b`), délai de réaction unifié en phase 2 (`L164c`) (Fred, niveau 3 ; propriétaire)
- **Date** : 21/12/2026
- **Ticket** : v2-realisme/L164 (lancement, phase 2, systémique)
- **Question** : quel découpage pour le `L164`, qui porte désormais D-21, D-41, n° 18, D-44 et la réserve A3 du `L163`, estimé à environ 9 h contre 2 h 30 à l'origine ?
- **Décision** :
  - `L164a`, mesure seule : écart entre l'estimation actuelle, `movement.time_to_reach_s` et l'avance par `movement.step`, par lecteur (`pass_readers`, `meeting_point`, `aerial_attack`) ; cas A3 ; bases D-21, D-41 et n° 18 ; grosses occasions avec les deux formules de `occasion._arrival_s` (instrument, lecture seule). Hypothèses H1 et H2 et leurs issues écrites avant la série.
  - `L164b` (créé si H1 est positive) : `pass_readers`, `meeting_point`, `aerial_attack` et `occasion._arrival_s` sur `time_to_reach_s`, `delay_s = 0`, côté ballon de `pass_readers` inchangé ; une série.
  - `L164c`, créé à la clôture du `L164b` (juste-à-temps) : un seul modèle du délai (élan gardé pendant `reaction_delay_s`, Anticipation) pour `reception.py:111`, `defense.py:602/844/924` et `cerveau.py:167` ; reprise de cible du marqueur (`defense.py:620-626`) seulement sous 400 lignes, sinon dette ; `decision.py` reste au `L165` (DEC-076).
  - A3 : prérequis du `L164b` si H2 est positive (question au propriétaire), sinon dette nommée portée par le `L164c`.
- **Justification** : un changement de comportement par série ; diagnostic avant correctif systémique ; pas de délai selon Anticipation dans `pass_readers`, qui la lit déjà par le tirage de lecture (double comptage, R1) ; `occasion` est un instrument en lecture seule ; contradiction relevée entre D-44 (qui cite `decision.py:58-69`) et DEC-076 (qui range `REACTION_S` au `L165`), tranchée pour DEC-076.
- **Alternatives** : correctif direct des lecteurs sans diagnostic (rejeté) ; lot unique (rejeté : trois changements de comportement, responsabilité non isolable à la porte 2) ; délai D-44 dans les lecteurs du `L164b` (rejeté, R1) ; `decision.py` dans le `L164c` (rejeté, DEC-076).
- **Risques** : lecteurs raréfiés pour une mauvaise raison (ballon supposé à vitesse constante dans `pass_readers`) ; course du receveur modifiée en phase 2 ; coût de calcul ; A3 qui déplace la loi déjà lue par la défense.
- **Critères d'arrêt** (`L164a`) : sonde validée (DEC-185 : empreintes 100/100, 10 appels vérifiés à la main, référence `step` et `time_to_reach_s` d'accord à 0,05 s près pour un joueur arrêté) ; H1 négative sous 2 % de lecteurs basculés et 5 % de points déplacés de plus de 1 m ; H2 positive à partir de 5 % des appels et 0,2 s d'erreur médiane ; 100 matchs, graines 0 à 99, PC. Seuils d'instrument, pas des constantes produit.
- **Niveau** : 3 (Fred). **Statut** : validée par le propriétaire le 21/12/2026 : « Découpage de Fred (Recommandé) ».

### DEC-208 — `L164a` : H2 (réserve A3) non concluante, instrument limité ; référence corrigée et H2 rejouée seule avant le `L164b` (Fred, niveau 3 ; propriétaire)
- **Date** : 21/12/2026
- **Ticket** : v2-realisme/L164a (diagnostic, mesure seule)
- **Question** : H2 est-elle négative (+ 0,038 s contre 0,2 s) alors que la référence `step` s'arrête au plan perpendiculaire au point (décalage latéral médian 1,04 m au franchissement, plus de 1 m dans 51,4 % des appels de lecture vérifiés, `L164a-verif-main.log`) ?
- **Décision** : H2 classée « non concluante, instrument limité » ; référence corrigée écrite au ticket avant exécution : copie du joueur telle quelle ; cible ré-visée à chaque pas à 40 m au-delà du point sur la droite position courante → point (la loi d'arrivée ne freine jamais) ; arrêt au premier instant, interpolé, où le joueur est à `radius_m` du point ; plafond max(tts + 3 s, 8 s), compté « non atteint » avec l'erreur bornée au plafond ; H2 rejouée seule (une série de sonde, graines 0 à 99, PC, même échantillonnage et même pondération) ; seuils et issues de DEC-207 inchangés ; **second et dernier instrument pour H2, verdict final quel qu'il soit**.
- **Justification** : biais connu et orienté vers « négative » (`time_to_reach_s` ignore la vitesse latérale, `movement.py:273` ; la référence comptait arrivé un joueur à côté du point) ; un `L164b` construit sur une loi fausse serait à remesurer ; H1 ne dépend pas de la référence et reste acquise.
- **Alternatives** : H2 négative telle quelle (rejetée, instrument biaisé) ; A3 en dette portée par le `L164c` avec remesure obligatoire (repli) ; seuil ou sous-ensemble modifié après lecture (rejeté).
- **Risques** : pêche au verdict (bornée par l'écriture préalable, l'accord sur les cas droits et le verdict final) ; part « non atteint » qui rendrait l'instrument faux.
- **Critères d'arrêt** : instrument valide si la nouvelle et l'ancienne référence s'accordent à 0,05 s pour un joueur arrêté et à 0,02 s en médiane sur les appels droits (latéral < 0,2 m/s, pas d'éloignement), si la nouvelle référence est plus lente que `time_to_reach_s` pour un joueur latéral à 3 m/s et pour un joueur lancé à l'opposé, et si la part « non atteint » reste sous 2 % (sinon H2 impossible à mesurer, question au propriétaire, A3 en dette portée par le `L164c`) ; empreintes 100/100 ; 10 appels vérifiés à la main, dont au moins 3 latéraux entre 2 et 3 m/s et 2 lancés à l'opposé ; H2 positive si l'erreur médiane pondérée (réf. − tts) du sous-ensemble A3 est d'au moins 0,2 s et que son IC à 95 % (bootstrap par match, 2 000 tirages) exclut 0,2 s ; ambiguë : graines 100 à 199, puis le propriétaire tranche.
- **Niveau** : 3 (Fred). **Statut** : validée par le propriétaire le 21/12/2026 : « Corriger l'outil, remesurer (Recommandé) ».

### DEC-209 — `L164a` : H2 impossible à mesurer avec une référence par `step` (repli de DEC-208) ; A3 en dette (D-54) portée par le `L164c` ; `L164b` créé (Fred, niveau 3 ; propriétaire)
- **Date** : 21/12/2026
- **Ticket** : v2-realisme/L164a (diagnostic, mesure seule)
- **Question** : la référence corrigée de DEC-208 passe R5 à l'autotest mais se révèle hypersensible au rayon d'arrêt (joueur arrêté avec 3 m/s de vitesse latérale : à 20 m, 5,87 s contre 3,27 s pour `time_to_reach_s`, alors qu'à 30 m 4,53 s contre 4,42 s ; un passage à 0,34 m du point au lieu de 0,30 m coûte plus de 2 s) ; faut-il la préciser encore (arrêt au premier minimum local à `TOUCH_M`) ou appliquer le repli ?
- **Décision** : repli de DEC-208, aucune série H2 ; H2 « impossible à mesurer avec une référence par `step` » (ni négative ni positive) ; A3 en dette nommée D-54 (`docs/DETTES.md`) portée par le `L164c` : sens du biais établi par le code (`movement.py:273`, composante latérale ignorée, vitesse opposée ramenée à 0 sans coût), ampleur non mesurée, instrument exigé indépendant de la loi de pilotage de la sonde et de tout rayon d'arrêt (verdict inchangé à 0,3 / 0,41 / 0,6 m), validé sur des cas faits à la main avant sa série ; remesure des lecteurs du `L164b` si la loi commune change ; `L164b` créé (H1 positive, 63,1 %).
- **Justification** : la référence mesure la poursuite pure de la sonde (dépassement, retour, oscillation), pas le coût réel d'un élan latéral ; un écart de 4 cm sur le rayon change le résultat de plus de 2 s contre un seuil de 0,2 s ; une troisième version après lecture des valeurs d'autotest serait une pêche au verdict, contraire au « second et dernier instrument » de DEC-208.
- **Alternatives** : arrêt au premier minimum local à `TOUCH_M` (rejeté : seuil toujours décisif, ratés gardant l'artefact, grandeur comparée différente de `time_to_reach_s`, troisième retouche) ; cible au point avec loi d'arrivée (rejeté pour le `L164a` : troisième instrument, échec par construction de l'accord sur l'arrêté ; versé comme piste au `L164c`) ; série avec l'instrument actuel (rejeté : biais connu vers « positive »).
- **Risques** : `L164b` bâti sur une loi optimiste pour les courses latérales et opposées (remesure prévue) ; ampleur de A3 inconnue jusqu'au `L164c`.
- **Critères d'arrêt** : valeurs de l'autotest (2, 5, 10, 20, 30 m) et trace à 20 m inscrites à la fiche ; D-54 dans `docs/DETTES.md` avec les quatre points et le lot porteur `L164c` ; `L164b` créé avec sa ligne de remesure ; aucun fichier de `v2engine/` dans le diff ; aucune mention « H2 négative ».
- **Niveau** : 3 (Fred). **Statut** : validée par le propriétaire le 21/12/2026 : « Dette au L164c, L164b maintenant (Recommandé) ».

### DEC-210 — `L164b` : côté ballon de `pass_readers` sur le temps de parcours freiné, avec le joueur réel (Fred, niveau 2 ; propriétaire)
- **Date** : 21/12/2026
- **Ticket** : v2-realisme/L164b (contrat, avant le code)
- **Question** : au passage de `anticipation.pass_readers` sur `movement.time_to_reach_s`, corriger aussi le côté ballon (vitesse constante, `along / speed`) dans le même ticket (réserve A1 du `L164a`) ?
- **Décision** : oui, les deux corrections ensemble : `time_to_reach_s(adversaire, point)` (`delay_s = 0`) comparé à `freinage.travel_time_s(along, speed)` (au sol, `dt = 0`) ; `None` (ballon arrêté avant le point) = temps infini, adversaire éligible (convention de la sonde du `L164a`) ; critère strict gardé ; `pass_readers` n'est appelé que sur les passes au sol (`match.py:857`, `:1472`).
- **Justification** : une seule comparaison, donc un seul changement de comportement ; même loi du ballon que `meeting_point`, `aerial_attack` et `reception.flight_time_s` ; joueur seul = lecteurs raréfiés de 18,4 points pour une raison connue fausse (63,1 % contre 44,7 %, `L164a-analyse.log`) ; aucune constante ni lecture d'attribut nouvelle. DEC-207 (« côté ballon inchangé ») est remplacée sur ce point par la réserve A1 acceptée le même jour.
- **Alternatives** : joueur seul (rejeté : biais connu, seconde série sans gain de réalisme) ; ballon au pas du moteur (rejeté : écart d'environ 2 ms) ; `None` au temps d'arrêt comme `reception.flight_time_s` (rejeté : compare le joueur à un instant où le ballon n'est pas au point).
- **Risques** : retour dynamique non mesuré ; points de course au-delà du point d'arrêt (rapportés, dette si plus de 2 % des appels) ; D-54 (latéral) ouverte.
- **Critères d'arrêt** : chute des lecteurs par passe au sol entre 35 et 55 % (prévision 44,7 %) ; D-21 en hausse avec un IC à 95 % qui exclut 0,585, sans borne basse au-delà de 0,801 ; ballons libres et course au-dessus de 19,8 km/h des DC et MDC dans la bande DEC-155 ; batterie des 12 indicateurs ; durée d'un match au plus + 5 % ; 100 matchs, graines 0 à 99, PC. Échec : retour au propriétaire (niveau 3), sans seconde version. Seuils d'instrument, pas des constantes produit.
- **Niveau** : 2 (Fred) ; soumise avant application (restriction transitoire, DEC-020 : 3 sur 3 depuis la réévaluation du 15/12/2026, après DEC-071 et DEC-156). **Statut** : validée par le propriétaire le 21/12/2026 : « Les deux, comme Fred ».

### DEC-211 — `L164b` : critère d'arrêt de DEC-210 en échec sur les gardes des dettes et la batterie ; suite du ticket (Fred, niveau 3 ; propriétaire)
- **Date** : 21/12/2026
- **Ticket** : v2-realisme/L164b (après la série, critère d'arrêt de DEC-210 lu)
- **Question** : C1 et C2 tenus, mais gardes n° 18 et MDC hors bande et alerte « pressings suivis d'une récupération en 5 s » : garder le `L164b`, le mettre en attente ou le retirer ?
- **Constat** (PC) : graines 0 à 99 : lecteurs par passe au sol - 44,7 % ; D-21 0,585 -> 0,632 [0,624 ; 0,641] ; ballons libres + 44,0 %, MDC - 11,1 %, DC - 4,8 % ; pressings récupérateurs - 17,5 %. Rejeu graines 100 à 199, base contre après le même jour : ballons libres + 42,5 %, MDC - 11,7 %, DC - 7,2 % (hors bande), pressings récupérateurs - 17,7 % (alerte confirmée), course au-dessus de 19,8 km/h - 5,6 % (alerte) ; témoins dans leur bande (buts - 6,2 %, tirs - 1,8 %, face-à-face - 3,2 %). Durée : pas de ralentissement (chrono d'un match, graine 1 : 122,7 s base, 123,0 s après ; optimisation exacte `movement.reaches_by`, `occasion._arrives_by`, indicateurs identiques match par match). Sonde des chasseurs, 100 matchs : prises du rôle `BALLON_LIBRE` pendant une passe adverse en vol 392,1 -> 640,2 par match (+ 63 %), vrais ballons libres 248,9 -> 244,4 (- 1,8 %, dans la bande).
- **Diagnostic** : la hausse des « ballons libres » vient de `cerveau.interpret` (branche `BALLON_LIBRE` quand `ball.holder is None`, `cerveau.py:298-301`, antérieure au `L164b`) : le joueur sans rôle le plus proche poursuit une passe adverse qui a un receveur comme un ballon libre. Le `L164b` ne crée pas ce défaut ; il le révèle en retirant des lecteurs que l'ancienne loi rendait éligibles à tort.
- **Proposition de Fred** : option A : garder le `L164b` sans seconde version ; ré-accepter à titre provisoire, au niveau du `L164b`, les gardes n° 18 et MDC (et l'alerte des pressings) ; créer maintenant un ticket de phase 2 « poursuite d'une passe adverse non lue », qui bloque la porte 2 : correctif à la cause (un joueur sans rôle pendant une passe adverse avec receveur suit la même branche que lorsque le receveur a le ballon, `cerveau.py:290-297`), précédé d'un diagnostic de double comptage d'Anticipation ; critère d'arrêt : vrais ballons libres dans la bande, poursuites au plus 5 % de 640 par match, D-21 non dégradée.
- **Alternatives** : B, `L164b` en attente jusqu'au correctif des poursuites (rejeté par Fred : bloque un changement juste pour un défaut qui lui est antérieur, empile les branches) ; C, retrait du `L164b` (rejeté par Fred : rétablit une loi connue fausse, 63,1 % d'adversaires éligibles à tort au `L164a`).
- **Risques** : si le diagnostic du nouveau ticket montre que les poursuites ne sont pas la cause de la baisse des pressings récupérateurs, le `L164b` porte une régression non expliquée jusqu'à la porte 2 ; il ne fusionne pas avant elle (systémique).
- **Suite écrite** : gardes n° 18 et MDC ré-acceptées à titre provisoire (`docs/agents/gardes-dettes.json`, référence `L164b-apres-100.json`, référence précédente gardée) ; dette D-55 (`docs/DETTES.md`) ; ticket `L188` créé (phase 2, fin de phase avant `L54`, bloque la porte 2).
- **Niveau** : 3 (Fred). **Statut** : validée par le propriétaire le 21/12/2026 : « A : garder, ticket (Recommandé) ».

### DEC-212 — `L164b` : légitimité de `movement.REACH_BOUND_TOLERANCE` (tolérance de calcul) (Fred, niveau 1)
- **Date** : 21/12/2026
- **Ticket** : v2-realisme/L164b (refus du contrôle qualité : test de légitimité, DEC et registre absents)
- **Question** : comment légitimer la tolérance relative 1e-9 de la borne inférieure de `movement.reaches_by`, optimisation exacte de `time_to_reach_s(...) <= t_s` ?
- **Décision** : garder la constante sans modifier le code ; test de légitimité écrit au contrat (amendement A3), type « constante de calcul » (précédent `_SLIDE_BLEND_M`), ligne au registre des constantes ; légitimité conditionnée au test d'équivalence `test_reaches_by_is_the_exact_comparison_on_a_grid_of_cases`.
- **Justification** : la tolérance ne règle aucun comportement : elle ne peut qu'envoyer plus de cas au calcul exact (Newton, pas < 1e-12 s) et absorbe l'arrondi flottant sur la borne distance / max(vitesse actuelle, vitesse atteignable) ; identité prouvée (1 260 cas ; indicateurs de 100 matchs, graines 0 à 99, PC, identiques match par match, DEC-211) ; ni constante produit ni rustine.
- **Alternatives** : retirer la tolérance (rejeté : équivalence seulement presque sûre, empreinte revue rompue, nouvelle preuve sans gain) ; décision générale du propriétaire en préalable (rejeté comme condition de clôture ; inscrite en question non bloquante à la porte 2, DEC-148).
- **Risques** : `t_s` de l'ordre de la milliseconde, où la marge relative rejoint la précision de Newton (distance < 1 cm, couvert en partie par la grille à 0,05 s) ; le type « constante de calcul » n'est pas encore dans la liste des types du registre ni dans le (a) d'`AUTHORED_RULES.md`.
- **Critères d'arrêt** : test d'équivalence vert ; identité des indicateurs match par match sur les graines 0 à 99 (PC), déjà mesurée. Échec : la constante repasse en `inconnu`, retour au propriétaire.
- **Niveau** : 1 (Fred). **Statut** : autorisée (N1). Question générale (type officiel « constante de calcul », règle de légitimité par identité avec le calcul exact) inscrite aux décisions de niveau 3 en attente de la porte 2 (`L54`, DEC-148).

### DEC-213 — `L188` : diagnostic par attribution, puis porteur virtuel pour le joueur sans rôle pendant une passe adverse (Fred, niveaux 1 et 2)
- **Date** : 21/12/2026
- **Ticket** : v2-realisme/L188 (contrat, avant le code)
- **Question** : comment établir sans code moteur si la poursuite d'une passe adverse non lue explique la baisse des pressings récupérateurs et de la course rapide MDC du `L164b`, et que fait le joueur de champ sans rôle ni lecture pendant une passe adverse avec receveur ?
- **Décision** : Q1 (niveau 1) : M0, écarts appariés des séries existantes (`L152-apres-100.json` contre `L164b-apres-100.json`) ; M1, sonde d'attribution sans tirage (`.scratch/v2-realisme/mesures/l188_sonde_attribution.py` : enveloppes de `cerveau.interpret`, `match.pass_readers` et `Collector._pressing`), base `9416403c` contre `fee27bc2`, graines 0 à 99, PC ; numérateur « pressings suivis d'une récupération en 5 s » et mètres MDC au-dessus de 19,8 km/h ventilés par canal (L lecture, A ballon libre pendant une passe adverse, C vrai ballon libre, R rôle de défense, O autre) ; poursuites du contexte A classées (éligible au tirage raté, non éligible) ; gains du ballon par les éligibles par canal et par tiers d'Anticipation ; issues écrites avant la série (ticket). Q2 (niveau 2, si l'issue est positive) : pendant une passe adverse avec receveur, le joueur sans rôle suit la branche du porteur adverse (`cerveau.py:290-297` et `:602-616`) avec pour porteur le porteur virtuel de `defense.update` (receveur à son point de réception, `defense.py:620-626`, source unique) ; ballon libre seulement après un contact (`match.py:1676`) ou une passe morte (`match.py:1574-1575`).
- **Justification** : une sonde contrefactuelle par enveloppe de `interpret` enverrait le presseur sans affectation vers le ballon (`cerveau.py:613-616`) et mesurerait un faux correctif ; une seule référence pendant le vol pour toute l'équipe ; ni constante, ni délai, ni lecture d'attribut nouvelle.
- **Alternatives** : contrefactuel par enveloppe (rejeté) ; REPLACEMENT pendant le vol (rejeté : contredit la réserve A2 du ticket 09, saut collectif à la réception) ; BALLON_LIBRE vers le point de réception (rejeté : couche de plus, lecture en double d'Anticipation) ; critère d'arrivée du receveur avant l'arrêt du ballon (rejeté : réintroduit la poursuite).
- **Risques** : diagnostic négatif probable (M0 : pertes de balle - 38,7 par match [- 42,9 ; - 34,5], pressings - 3,5 [- 10,7 ; + 3,6], part récupératrice - 0,036 [- 0,040 ; - 0,033]) ; course rapide MDC et DC en baisse supplémentaire après le correctif ; `CHASE_RADIUS_M` sans origine (placeholder D-V08), question inscrite aux décisions de niveau 3 en attente de la porte 2 (DEC-148).
- **Critères d'arrêt** : sonde valide (empreintes identiques à la série de référence, numérateur égal au collecteur match par match, prises du contexte A à ± 0,5 % de 392,1 et 640,2, 10 épisodes vérifiés à la main) ; correctif : prises de BALLON_LIBRE en contexte A au plus 32 par match, vrais ballons libres dans la bande DEC-155, D-21 non dégradée ; si positive : part des pressings récupérateurs en hausse d'au moins 0,018, IC hors de 0 ; 100 matchs, graines 0 à 99, PC. Échec : retour au propriétaire, sans seconde version. Seuils d'instrument, pas des constantes produit.
- **Niveau** : 1 (Q1), 2 (Q2) (Fred). **Statut** : autorisée (N1) pour Q1 ; conditionnelle (N2) pour Q2, appliquée seulement si l'issue de M1 est positive.

### DEC-214 — `L188` : diagnostic négatif ; correction de la poursuite quand même (Fred, niveau 3 ; propriétaire)
- **Date** : 21/12/2026
- **Ticket** : v2-realisme/L188 (après M1, avant tout code)
- **Question** : M1 négative (la baisse des pressings récupérateurs et de la course rapide MDC du `L164b` vient de la lecture des passes devenue juste, pas de la poursuite) : corriger quand même la poursuite d'une passe adverse non lue, ou la garder et ouvrir un diagnostic des pressings seul ?
- **Constat** (M1, 100 matchs, graines 0 à 99, PC, base `9416403c` contre `fee27bc2`) : numérateur - 31,2 par match, canal lecture - 48,5 (155 % de la baisse), canal poursuite + 5,4 ; MDC au-dessus de 19,8 km/h - 103,0 m par match (presseur - 89,9), poursuite + 16,1 ; double comptage d'Anticipation non confirmé (canal poursuite 2,3 % des gains par les éligibles, en baisse avec Anticipation).
- **Décision** : option A de Fred : corriger quand même la poursuite selon Q2 de DEC-213 (porteur virtuel de `defense.update` pour le joueur sans rôle pendant le vol) ; la baisse des pressings récupérateurs et de la course rapide MDC du `L164b` est lue à la porte 2 comme conséquence de la lecture juste.
- **Alternative** : B, garder la poursuite et ouvrir un diagnostic des pressings seul (non retenue).
- **Risques** : course rapide MDC et récupérations en baisse supplémentaire (poursuite : + 5,4 récupérations et + 16,1 m MDC par match aujourd'hui) ; la baisse des pressings reste sans correctif jusqu'à la porte 2, qui la lit.
- **Critères d'arrêt** : ceux de DEC-211 et DEC-213 (poursuites au plus 32 par match, vrais ballons libres dans la bande DEC-155, D-21 non dégradée) ; le critère de causalité de l'issue positive (+ 0,018) ne s'applique pas. Échec : retour au propriétaire, sans seconde version.
- **Niveau** : 3 (Fred). **Statut** : validée par le propriétaire le 21/12/2026 : « A : corriger quand même ».

### DEC-215 — `L188` : gardes des dettes après le correctif des poursuites ; registre sur `L188-apres-100.json` (Fred, niveau 3 ; propriétaire)
- **Date** : 21/12/2026
- **Ticket** : v2-realisme/L188 (après la série, critère d'arrêt de DEC-211 et DEC-214 tenu)
- **Question** : gardes n° 18, MDC et DC hors bande sur `L188-apres-100.json` : quelles références, quel statut pour D-55 ?
- **Constat** (PC, graines 0 à 99, puis rejeu 100 à 199) : n° 18 684,1 -> 125,3 (- 81,7 %), rejeu - 81,9 %, changement de contenu (base `9416403c` : 392,1 prises du rôle en contexte A, passe adverse, contre 248,9 en contexte C) ; MDC 705,0 -> 661,8 (- 6,1 %), rejeu - 2,3 % (n = 78), dont - 36,2 m par match de poursuites retirées (sonde) ; DC - 7,0 % contre `L142-cand-banc-100.json` (cumul `L164b` + `L188`), mais - 2,3 % contre `L164b` (394,7 -> 385,6) et + 1,1 % au rejeu : le « non reproduit » du premier dossier comparait un cumul à un incrément (relevé de Fred).
- **Décision** : n° 18 : clé gardée, référence `L188-apres-100.json`, référence précédente retirée (rupture de contenu ; `L142-cand-banc-100.json` cité pour mémoire), dette ouverte relue à la porte 2 sur le nouveau contenu ; MDC (n° 4 et 17) : ré-acceptée au niveau du `L188` comme effet attendu du correctif (DEC-214), référence `L188-apres-100.json`, référence précédente `L142-cand-banc-100.json` (cumul - 16,6 % lu à la porte 2) ; DC (n° 22 / D-41) : ré-acceptée au niveau du `L188` (dérive cumulée due au `L164b`, effet du `L188` seul dans la bande), référence `L188-apres-100.json`, référence précédente `L142-cand-banc-100.json`, solde de D-41 proposé à la porte 2 après le `L164c` ; série courante du registre `L188-apres-100.json` ; D-55 soldée à la clôture du `L188`. Aucune garde classée en bruit.
- **Alternatives** : B, tout provisoire avec les anciennes références (rejeté : n° 18 rouge en permanence par rupture, test des gardes en échec) ; C, refus (rejeté : pas de seconde version, DEC-214) ; MDC et DC classées bruit (rejeté) ; clé nouvelle « vrais ballons libres » (rejeté : coût sans gain de mesure) ; D-41 soldée maintenant (rejeté : le `L164c` peut encore modifier DC).
- **Risques** : hausse réelle des vrais ballons libres antérieure au `L188` invisible sur la nouvelle référence ; baisse MDC hors poursuites acceptée à tort (lisible dans le cumul contre `L142` à la porte 2).
- **Critères d'arrêt** : `tests/test_gardes_dettes.py` vert avec la série courante `L188` ; `test_guard_turns_red…` inchangé ; porte 2 : n° 18 contre `L188`, MDC et DC contre `L188` et `L142`. Question inscrite aux décisions de niveau 3 en attente de la porte 2 (DEC-148) : lecture de la ligne 13 de la porte (ballons libres), rompue par le changement de contenu (avis de Fred : la lire contre `L188-apres-100.json`, seuil inchangé).
- **Niveau** : 3 (Fred). **Statut** : validée par le propriétaire le 21/12/2026 : « A, comme Fred ».

### DEC-216 — `L20b3` : contrat du diagnostic, une série de 200 graines, quatre hypothèses décisionnelles, pas de découpage (Fred, niveau 1)
- **Date** : 21/12/2026
- **Ticket** : v2-realisme/L20b3 (diagnostic, mesure seule ; porteur de D-45, D-46, D-47, DEC-200)
- **Décision** : une fiche, une série (`fb274824`, graines 0 à 199, PC), sonde composite issue des sondes `L20a2`, `L20b`, `L20b1` et `L20b2`, validée selon DEC-185 (neutralité contre `L188-l99-sonde-100.json` et `L188-apres-rejeu-100-199.json`, lignes identiques sur 2 graines de l'ancien moteur `cc01e79d`, 10 cas à la main par catégorie nouvelle, atteignabilité pour Aggression 1, 50 et 99). Quatre critères déclarés : H-D45, classes Q1 du `L20a2` (C5 scindée selon `follow_intensity`) sur les départs avec un écart de plus de 2 m, règle des 50 % ; H-D46, dépassement seul − soutenu standardisé entre 5 et 10 m, au moins 1 000 épisodes seuls ; H-D47, progression du porteur, presseur réel « fermé » − « libre », standardisée (strates DEC-183), pertes associées ; H3, contraste dos − face standardisé sur l'écart à la distance d'arrêt, la vitesse et le rôle. Une issue ambiguë donne « cause non confirmée — instrument limité », sans seconde série ; les issues qui nomment un porteur ou acceptent une dette sont soumises au propriétaire à la porte 2 ; ordre des propositions de correctif : D-45, D-46, D-47, H3 (deux au plus actives, DEC-108).
- **Alternatives rejetées** : cinq blocs décisionnels (H4 déjà négative) ; découpage en deux séries (contraire à DEC-200) ; H3 en information seule (rétrograde DEC-180) ; 100 matchs (strates de H3 trop maigres).
- **Niveau** : 1 (Fred). **Statut** : autorisée (niveau 1) ; contrat présenté au propriétaire, accepté le 21/12/2026 : « Oui, comme Fred ».
### DEC-217 — `L52` : découpage en `L52a` (centre en retrait) puis `L52b` (trou au milieu), base mesurée d'abord (propriétaire)
- **Date** : 21/12/2026
- **Ticket** : v2-realisme/L52 (lot de la phase 2, tickets fusionnés `10h` et `10i`)
- **Décision** : estimation reprise au lancement à 5 h, au-dessus du seuil indicatif de 4 h : le lot est découpé en `L52a` (défense du centre en retrait, `10h`) puis `L52b` (compensation d'un trou au milieu, `10i`), chacun avec sa base mesurée avant tout code (sonde validée selon DEC-185), son correctif à la cause seulement si le défaut est confirmé, et sa propre clôture. Estimations : `L52a` 3 h 50, `L52b` 3 h 20 (validation des sondes comptée).
- **Alternatives rejetées** : un seul lot (au-dessus du seuil, deux mécanismes distincts : zones de la surface et compensations).
- **Niveau** : propriétaire. **Statut** : validée par le propriétaire le 21/12/2026 : « Oui, découper ».
### DEC-218 — `L52a` : contrat de la base « défense du centre en retrait » (Fred, niveau 1)
- **Date** : 21/12/2026
- **Ticket** : v2-realisme/L52a (étape 1, mesure seule)
- **Décision** : une série (graines 0 à 99, PC ; 100 à 199 si ambiguë ou puissance insuffisante). Strate A : porteur adverse de champ, ballon tenu, à 6 m ou moins de sa ligne, écart latéral 9,16 à 20,16 m (définition du retrait d'American Soccer Analysis, 2021) ; A0 (9,16 m ou moins) et B (20,16 à 25,16 m) rapportées ; état réel des zones relevé. Indicateur décisif I1 : part des épisodes de A sans défenseur de champ dans Z (9 à 20 m, écart latéral 9,16 m ou moins) au pas où le porteur lâche ou perd le ballon ; rapportés : I1b attaquant dans Z (libre à 3 m), I1c ligne porteur → point de penalty coupée (1,5 m), I4 défenseurs libres au calcul des zones, I2, I3 (volumes, jamais décisifs). Issues : positive (I1 ≥ 30 %, borne basse > 20 %, A − B ≥ 10 points avec IC excluant 0, I4 médian ≥ 1) → contrat du correctif ; défaut à cause ailleurs (I1 ≥ 30 % sans les deux autres conditions) → dette et propriétaire ; négative (borne haute < 30 %) → dette ; ambiguë → 100 à 199 puis propriétaire. Puissance : demi-largeur d'IC à 95 % ≤ 7,5 points, bootstrap par match. Validation DEC-185 : empreintes égales à `L188-l99-sonde-100.json`, contrôle de recalcul des zones à 0 écart, autotest, 10 pas vérifiés par catégorie.
- **Alternatives rejetées** : mesure au premier pas (défense pas encore réagie) ; décision sur A − B seul (B elle-même peu tenue, section 58 de `docs/INDICATEURS_V2.md`) ; strate A sur toute la largeur de la surface (mêle frappe et retrait) ; I1b décisif (trop rare, dépend de l'attaque).
- **Niveau** : 1 (Fred). **Statut** : autorisée (niveau 1).
### DEC-219 — `L189` : diagnostic du jeu trop axial joué en avance, sur dérogation (propriétaire)
- **Date** : 21/12/2026
- **Ticket** : v2-realisme/L189 (créé ; lot de la phase 4, diagnostic, mesure seule)
- **Décision** : constat du propriétaire (« le jeu est beaucoup trop axial, les ailiers et latéraux sont rarement servis même démarqués […] un des défauts les plus visibles ») ; aucun lot ne portait ce défaut (pièces voisines en phase 4 : D-51, D-52, `L45`, `L72`, `L161`, `L39`). Dérogation à la règle 1 de l'ordre des phases (règle 3) : le diagnostic `L189` est joué juste après le `L52a`, avant le `L52b` ; mesure seule ; la correction qui en sortirait reste en phase 4 sauf nouvelle dérogation écrite.
- **Alternatives rejetées** : garder l'ordre (environ 40 h de travail avant l'ouverture de la phase 4) ; correctif direct sans diagnostic (méthode du 10/12/2026).
- **Niveau** : propriétaire. **Statut** : validée par le propriétaire le 21/12/2026 : « Oui, dérogation pour le diagnostic après L52a ».
### DEC-220 — `L189` : contrat du diagnostic du jeu axial, échelle contrefactuelle sans tirage (Fred, niveau 1)
- **Date** : 21/12/2026
- **Ticket** : v2-realisme/L189 (contrat, avant la série ; dérogation DEC-219)
- **Question** : quel contrat pour mesurer si et pourquoi un porteur dans l'axe ne sert pas un ailier ou un latéral démarqué sur le côté ?
- **Décision** : population P = décisions au pied, hors coup franc et remise, porteur hors couloir extérieur, tiers médian ou offensif, avec une option de côté évidente (`obvious_options` : libre à 9 m, passe au sol ≥ 0,7, pas hors-jeu ; poste AG, AD, LB, RB, LWB ou RWB ; couloir extérieur) ; I1 = part servie (par décision et par épisode) ; échelle S0 (valeur réelle), S1 (perçue 08d), S2 (+ goût du risque), S3 (+ tirages notés = choix du moteur) ; causes de l'option principale non servie et décomposition additive de l'écart de valeur (I4) ; seuils H1 (≥ 20 %, borne basse ≥ 15 % / borne haute < 10 %), H2 (≥ 50 %, borne basse ≥ 45 % / borne haute < 30 % ; sous-lecture H2a ou H2b à 50 % de l'écart, médiane relative ≤ 0,25), H3 (Δtotal ≤ − 3 points, borne haute < 0 / IC dans [− 2 ; + 2]), terme porteur ≥ 2 points et ≥ 40 % ; bootstrap par match 2 000, graines 0 à 99, PC ; sensibilités S1 à S5 et contrôle P_ax rapportés.
- **Justification** : `_cause` (`joueur_libre.py`) confond goût du risque et bruit ; la suite du receveur n'a pas de centre (`decision.py:848-853`) ; l'espace n'est compté que si le receveur est devant le porteur, droit vers le but (`:834-839`, `:877`) ; `zone_penalty` vaut 0 pour une option évidente ; le goût du risque ne majore que les passes qui gagnent au moins 15 m (`:412-423`).
- **Alternatives rejetées** : causes de `_cause` seules ; Monte Carlo avec générateur propre (repli seulement) ; repère réel (part centrale des occasions, The Analyst) comme indicateur décisif (définitions différentes, règle d'or) ; ailiers seuls (le constat cite les latéraux).
- **Critères d'arrêt** : sonde valide (empreintes 100/100 identiques à `L188-l99-sonde-100.json`, reconstitution du choix à 100,0 %, autotest, 10 cas à la main, atteignabilité) ; puissance (au moins 3 000 décisions P, 2 000 options non servies, demi-largeurs ≤ 3 et ≤ 1,5 point), sinon extension unique aux graines 100 à 199 ; suites : négatif, `L45` (+ `L161`) ; H1, D-51 ; H2a, lot créé (règle 2) ; H3, D-52 ; ambigu, regroupement D-51 / D-52.
- **Niveau** : 1 (Fred). **Statut** : autorisée (niveau 1).
### DEC-221 — `L189` : suite d'une H2 positive « mixte » et porteur de H1 ; lot `L190` créé (Fred, niveaux 1 et 3 ; propriétaire)
- **Date** : 21/12/2026
- **Ticket** : v2-realisme/L189 (après la série, contrat DEC-220)
- **Question** : quelle suite pour H2 positive « mixte » (case + suite + espace 0,700 de l'écart, médiane relative 0,295 > 0,25), non prévue au contrat, et quel porteur pour H1 positive ?
- **Décision** : H1 (Fred, niveau 1, dans le contrat) : porteur de D-51, pas `L161` (côté opposé 51 %, pas de concentration) ; dette distincte D-58 « coéquipiers non vus » (`visible_teammates`), au même porteur, ventilée : hors portée de Vision 26,5 %, passe clé non repérée 0,1 %. H2 (Fred, niveau 3, hors contrat, soumis au propriétaire) : option (a), lot `L190` « valeur de la passe vers un receveur libre » créé en fin de phase 4, avant `L144` (règle 2) ; diagnostic d'abord (5 cas « espace nul » à la main, bonus de plan par couloir, suite sans centre) ; grille xT hors de portée ; systémique.
- **Justification** : écart venu du modèle de valeur (case + suite + espace 0,700, plan 0,167) et non de la sûreté de la passe (chance et keep + perte 0,128) ; puissance déjà tenue (une extension ne tranche rien) ; H3 négative (regroupement avec D-52 inadapté).
- **Alternatives rejetées** : (b) traiter comme ambiguë, graines 100 à 199 et regroupement D-51 / D-52 ; (c) dette avec porteur à trancher à l'ouverture de la phase 4 (pas de porteur nommé, DEC-108).
- **Risques** : case moyenne juste et écart réaliste (le lot se clôt alors en dette sans code moteur) ; espace nul à confirmer à la main avant tout correctif.
- **Précision (réserve A1 de l'expert au `L189`, acceptée par le propriétaire le 21/12/2026 : « Accepter A1 »)** : sur les 0,700, la case (0,515) vient de la grille xT validée, hors de portée de `L190` ; la part dans son champ (suite + plan + espace) vaut environ 0,35 de l'écart décomposé, et la décomposition couvre 51,9 % des « moins bien notées » : environ 11 % des options de côté non servies sont directement concernées.
- **Niveau** : 1 (H1) et 3 (H2) (Fred) ; propriétaire pour H2. **Statut** : H1 autorisée (niveau 1) ; H2 validée par le propriétaire le 21/12/2026 : « Créer le lot comme Fred le recommande ».
### DEC-222 — `L52b` : contrat de la base « trou au milieu », réception dans l'axe selon l'état du MDC, cause par recalcul de `_compensate` sans tirage (Fred, niveau 1)
- **Date** : 21/12/2026
- **Ticket** : v2-realisme/L52b (étape 1, mesure seule)
- **Question** : quel contrat de mesure pour décider si le MDC sorti laisse l'axe devant la surface vide quand un attaquant y reçoit, et si la cause est l'absence de sa place dans la détection des trous (`defense._HOLE_POSTES`) ?
- **Décision** : une série (moteur `fb274824`, graines 0 à 99, PC, 18 processus ; 100 à 199 si l'issue est ambiguë ou la puissance insuffisante). S = réception adverse en jeu courant dans Zaxe (16,5 à 30 m de la ligne, écart latéral `PITCH_WIDTH_M / 6` au plus ; Zaxe' à 20,16 m en sensibilité). Strates au premier pas de la passe en vol, place = `bloc.reference(…, DEFENSE_PLACEE, now_s)` : S1 au moins un MDC sorti (`line_exit`), décisive ; S0 chaque MDC à 5 m ou moins de sa place, témoin ; Sint, équipes sans MDC, nombre de MDC et rôle du MDC sorti rapportés. I1 décisif : réceptions de S1 sans défenseur de champ à 5 m ou moins du receveur. Rapportés : I1 à 3 m, place vide, Zaxe vide, défenseur le plus proche, tir en 3 s, buts, entrées sans ballon. Cause : clone sans tirage de `_compensate` avec MDC surveillé (candidats MC, puis DC si un autre DC tient sa place ; acceptation attendue 1 − Π(1 − p)), classement C4 (trou non détecté, clause rapportée), C1 (candidat libre à temps), C2 (candidat pris ailleurs), C3 (personne à temps). Issues : positive (I1(S1) ≥ 30 % avec borne basse > 20 %, S1 − S0 ≥ 10 points avec IC excluant 0, C1 ≥ 50 %) → contrat du correctif, nouvel avis de Fred, propriétaire ; défaut à cause ailleurs → dette avec porteur selon la cause dominante, propriétaire à la porte 2 ; négative (borne haute < 30 %) → dette, pas de correctif ; ambiguë → 100 à 199 puis propriétaire. Puissance : au moins 300 réceptions en S1 et en S0, demi-largeur ≤ 7,5 points, sinon extension unique, puis « situation rare ». IC : bootstrap par match, 2 000 tirages, graine 20261221. Validation DEC-185 : empreintes identiques à `L188-l99-sonde-100.json` ; recalcul à 0 écart (compensateurs DC, LB, RB réels retrouvés par le clone ; places égales) ; autotest en scène (I1, C1 à C4, S0) ; 10 cas à la main par catégorie ; atteignabilité sur les graines 100 à 109 ; aucun appel à `_willing`, `placement_error`, `leaves_the_bloc`, `PLACEMENT` ni `PERCEPTION`. Seuils d'instrument sans repère réel, aucune constante produit.
- **Justification** : DEC-187 (l'indicateur décisif mesure l'effet à l'écran : un receveur seul, pas une place vide) ; contraste S1 − S0 pour attribuer le défaut à l'absence du MDC ; marquage à 25 m (`DANGER_M`) attribué avant `_compensate`, d'où le besoin de séparer « candidats pris ailleurs » ; tirages Teamwork exclus pour garder la neutralité.
- **Alternatives rejetées** : place vide comme indicateur décisif (proxy, DEC-187) ; zone fixe sans strate MDC (mêle D-57, `10d2` et marquage) ; entrée sans ballon comme événement décisif ; recalcul avec tirage (non neutre) ; S1 limité au MDC presseur (rôle rapporté pour restreindre un éventuel correctif).
- **Critère d'arrêt** : une série, aucune seconde version de la sonde après lecture ; extension aux graines 100 à 199 seulement si l'issue est ambiguë ou la puissance insuffisante.
- **Niveau** : 1 (Fred). **Statut** : autorisée (niveau 1).

### DEC-223 — `L93` découpé au lancement : `L93a` diagnostic, partie 3 en dette D-60 (décision du propriétaire)
- **Date** : 22/12/2026
- **Ticket** : v2-realisme/L93 (découpage), v2-realisme/L93a
- **Question** : le `L93` (interception déviée, dégagement du pied, Passing ressenti sur la passe en profondeur), écrit le 08/12/2026, se lance-t-il tel quel ?
- **Constat de Claude** : le dégagement au pied existe depuis le `L43b` ; le critère « touches et corners en nette hausse » vise un volume (interdit avant `L80`) ; le défaut « le ballon sort trop peu » vient de plusieurs couches (systémique : diagnostic d'abord) ; estimation au-delà de 4 h ; la partie 3 (passe en profondeur, Passing) relève de l'attaque (phase 4, règle 1 du `L136`).
- **Décision du propriétaire (22/12/2026)** : « Oui, lance L93a avec la partie 3 en dette ». `L93a` = diagnostic, mesure seule (aucun fichier de `v2engine/` ni de `tests/`) ; correctifs des parties 1 et 2 créés à la reprise seulement sur issue positive (DEC-108) ; partie 3 : dette D-60, porteur à nommer en phase 4.
- **Statut** : validée par le propriétaire (citation ci-dessus).

### DEC-224 — `L93a` : contrat du diagnostic « interception maîtrisée et dégagement absent » (Fred, niveau 1)
- **Date** : 22/12/2026
- **Ticket** : v2-realisme/L93a (mesure seule)
- **Question** : quel contrat de mesure pour décider si les interceptions difficiles sont trop souvent contrôlées proprement (H1) et si un défenseur pressé dans ses 35 m sans passe sûre dégage trop rarement et perd le ballon (H2) ?
- **Décision** : une série (moteur `fb274824`, graines 0 à 99, PC, 18 processus ; 100 à 199 si une issue est ambiguë ou la puissance insuffisante). H1 : S1 = premier contact au sol d'un joueur de champ adverse avec une passe en vol, jeu courant ; I1 = part contrôlée des interceptions Sd (ballon ≥ 14 m/s et au bout de la portée ≥ 0,7, lancé ≥ 5,5 m/s, latéral ou dans le dos) ; témoin Sf (ballon < 8 m/s, de face, écart / portée < 0,5, non lancé) ; positive si I1 ≥ 75 % (borne basse > 70 %), négative si borne haute < 60 % (dette, porteur `L124`), ambiguë sinon. H2 : par épisode (première décision S2 d'une possession du porteur), S2s = pressé dans ses 35 m sans passe au sol ≥ 0,7 (sans tirage ; sensibilités 0,6 et 0,8), témoin S2t ; I2a dégagement, I2b perte dans son tiers en 5 s ; positive si I2a borne haute < 15 %, I2b ≥ 30 % (borne basse > 25 %), S2s − S2t ≥ 10 points (IC excluant 0) et cause Cv ≥ 50 % ; Cp dominante : dette, porteur à la porte 2 ; négative si I2a borne basse ≥ 15 % ou I2b borne haute < 30 %. H3 : origine des sorties, lecture seule. Constats de code : effort absent de `control_difficulty` ; dégagement jamais vers la touche (`clearance_point`, partagé tête et pied, direction rattachée au `L57`). Puissance : 300 cas par strate, demi-largeur 5 points (I1, I2b), 7,5 points (I2a) ; bootstrap par match, 2 000 tirages, graine 20261222. Validation DEC-185 : empreintes identiques à `L188-l99-sonde-100.json` ; part contrôlée observée égale à la moyenne de `control_probability` par strate ; Ce = 0 ; autotest en scène ; 10 cas à la main par catégorie ; atteignabilité sur les graines 100 à 109.
- **Justification** : DEC-187 (effet à l'écran) ; DEC-108 (issues écrites avant) ; la déviation existe déjà par le contrôle raté, donc un futur correctif agit sur la loi du contrôle, sans couche nouvelle.
- **Alternatives rejetées** : écart Sd − Sf comme critère décisif (connu d'avance par le code) ; volumes de touches, corners ou dégagements ; mesure des dégagements en touche (impossibles par construction) ; `possession.deflect` pour un futur correctif ; comptage par décision dans H2 (gardé en sensibilité).
- **Critère d'arrêt** : une série, graines 0 à 99, PC ; graines 100 à 199 seulement si une issue est ambiguë ou la puissance insuffisante ; aucune seconde version de la sonde après lecture.
- **Niveau** : 1 (Fred). **Statut** : autorisée (niveau 1).

### DEC-225 — `L65` découpé au lancement : `L65a` arbitre qui voit, gravité de la faute en dette D-62, portée par `L86` (décision du propriétaire)
- **Date** : 22/12/2026
- **Ticket** : v2-realisme/L65 (découpage), v2-realisme/L65a
- **Question** : le `L65` (arbitre qui décide sur ce qu'il voit, ancien `21a` ; gravité de la faute selon l'action, ancien `21b`), estimé 4 h, se lance-t-il tel quel ?
- **Constat de Claude** : le moteur V2 n'a ni cartons ni expulsions (`L86`, d'après la calibration) ; la gravité (`duel.foul_severity`, parts fixes 12 % et 0,5 %) n'est qu'écrite dans la trace (`FoulEvent.severity`) : la calculer selon l'action ne changerait rien à l'écran avant `L86` ; la faute tactique citée par le `21b` relève du `L68`. Le volet arbitre change le jeu dès maintenant (fautes non sifflées, hors-jeu mal jugés). Estimation du lot au seuil de découpage (4 h).
- **Décision du propriétaire (22/12/2026)** : « Oui, lance L65a ». `L65a` = arbitre et assistants placés, décision sur ce qu'ils voient (ancien `21a`), base mesurée d'abord, constantes au propriétaire avant le code ; gravité selon l'action (ancien `21b`) : dette D-62, porteur `L86` (cartons), aucun ticket créé (DEC-108).
- **Statut** : validée par le propriétaire (citation ci-dessus).

### DEC-226 — `L65a` : décision de l'assistant par flash-lag, retrait de `OFFSIDE_TOLERANCE_M` du jugement, fautes et sorties en identité (Fred, niveau 3, proposée)
- **Date** : 22/12/2026
- **Ticket** : v2-realisme/L65a
- **Question** : comment modéliser « l'arbitre décide sur ce qu'il voit » sans rustine, alors que les sources disent que l'angle et la distance expliquent peu les erreurs (Helsen 2006 pour le hors-jeu ; Vater 2024, Hossner 2019 pour les fautes) ?
- **Recommandation de Fred** : option C+ : fait au centimètre ; décision de l'assistant = position de l'attaquant perçue en avance (vitesse vers le but × latence flash-lag) ; `OFFSIDE_TOLERANCE_M` (origine « inconnu », DEC-113) retirée du jugement ; assistants tracés ; fautes et sorties : décision égale au fait, faute non vue en dette ; arbitre central en dette. Classification systémique. Critère d'arrêt : drapeaux à tort 10 à 26 % des décisions serrées, plus nombreux que les hors-jeu non signalés, batterie dans la bande DEC-155 ; un seul essai.
- **Alternatives rejetées par Fred** : modèle géométrique complet (effet contredit par les sources, constantes sans repère) ; fautes masquées (aucun chiffre) ; taux plats (rustine).
- **Décision du propriétaire (22/12/2026)** : « Option (a), proposée » : option C+ retenue, hausse probable des hors-jeu par match acceptée (D-08) ; la latence reste à proposer au propriétaire après la base.
- **Statut** : validée par le propriétaire (citation ci-dessus), constante de latence en attente.

### DEC-227 — `L65a` après la base : clore en dette (critère d'arrêt mal posé, receveurs immobiles, tolérance couplée au passeur) (Fred, niveau 3, proposée)
- **Date** : 22/12/2026
- **Ticket** : v2-realisme/L65a
- **Base** (moteur `41e177bb`, graines 0 à 99, PC, sonde neutre 100/100, `L65a-base-100.log`) : 45,2 situations serrées (|e| ≤ 1 m) par match ; vitesse médiane du receveur vers le but 0,12 m/s (≥ 3 m/s : 10,9 %) ; 18,9 % [17,7 ; 20,1] des situations serrées entre 0 et 0,3 m au-delà (hors-jeu de fait, non signalés par la tolérance) ; décision changée à L = 0,08 s : 21,0 % [19,7 ; 22,3] (issue positive au contrat, portée surtout par le retrait de la tolérance) ; drapeaux à tort 3,6 à 9,6 % des situations serrées pour L de 0,05 à 0,15 s ; hors-jeu sifflés 4,56 par match.
- **Recommandation de Fred** : ne pas coder C+. Le critère 10-26 % comparait des taux sur des dénominateurs différents (Helsen : 337 situations en 64 matchs, environ 5 par match ; ici 45) ; par match, le modèle ferait environ 4,4 erreurs contre environ 1,4 (2002) et 0,4 (2006) ; les receveurs servis sur la ligne sont presque immobiles (le flash-lag n'a rien à lire : défaut des appels, phase 4) ; la tolérance de 0,3 m est couplée au plancher de la marge du passeur (`tests/test_v2engine_offside.py:227`) : la retirer touche le passeur et les appels. Bruit gaussien de l'assistant rejeté (aucun écart-type publié). Dettes : décision de l'assistant (flash-lag) et retrait de la tolérance, portées par le lot des appels de la phase 4, rattachées à D-08 ; faute non vue.
- **Décision du propriétaire (22/12/2026)** : « Oui, clore en dette » : `L65a` clos en mesure seule, aucun fichier de `v2engine/` ; tolérance de 0,3 m inchangée ; dettes D-63 (décision de l'assistant), D-64 (tolérance couplée au passeur), D-65 (faute non vue).
- **Statut** : validée par le propriétaire (citation ci-dessus).

### DEC-228 — `L55` découpé au lancement : `L55a` loi de sortie, `L55b` état au contact, `L55c` timing du saut et hauteur de contact (décision du propriétaire)
- **Date** : 22/12/2026
- **Ticket** : v2-realisme/L55 (découpage), v2-realisme/L55a, L55b, L55c
- **Question** : le `L55` (physique de la tête et remise de la tête), réestimé à environ 7 h avec le timing du saut demandé par le propriétaire, se lance-t-il tel quel ?
- **Avis de Fred et de Claude** : découper (seuil de 4 h) ; une série par changement de comportement ; le timing touche le duel aérien, donc systémique, à part.
- **Décision du propriétaire (22/12/2026)** : « 4. a) » (découpage), puis « Tout valider » (trois sous-tickets) : `L55a` (local), `L55b` (local), `L55c` (systémique, ajouté à la fin de la phase 2, avant la porte 2, règle 2).
- **Statut** : validée par le propriétaire (citation ci-dessus).

### DEC-229 — `L55` : modèle de la tête (choc tête lourde contre ballon, cou tordu, élan, timing du saut porté par Heading) et constantes (Fred, niveau 3)
- **Date** : 22/12/2026
- **Ticket** : v2-realisme/L55a, L55b, L55c
- **Question** : quel modèle physique et quelles lectures d'attributs pour l'exécution d'une tête, sans rustine ni double comptage ?
- **Recommandation de Fred** : première formule (part restituée en cos²/sin² de la demi-déviation + poussée du cou) retirée après l'objection du propriétaire (« La force de la tête dépend d'où vient le ballon et de où le joueur veut placer sa tête [...] une passe qui va dans le sens du but adverse [...] ce ne sera qu'une déviation [...] un centre en retrait [...] il y aura plus de puissance ») : elle ajoutait la poussée du cou à un ballon qui s'éloigne déjà de la tête. Modèle retenu : choc tête lourde contre ballon dans le repère de la tête, tête animée de la vitesse du corps + u·cos φ le long de la normale de frappe n (φ angle entre n et le corps, nul au-delà de 90°), composante normale renversée × e, tangentielle conservée, n cherchée sans tirage pour la direction visée ; départ à la hauteur du contact ; précision par le contexte « remise de la tête » à la place de `one_touch_precision` ; décision évaluée avec la même loi. `L55b` : facteur d'état au contact sur les écarts-types. `L55c` : écart de timing Δt ~ N(0, σ_t) par joueur et par ballon aérien, plafond effectif − ½·g·Δt² commun à l'atteinte, au duel et à la force ; force réduite près du sommet de la portée ; contact au front quand le joueur est seul. Strength écartée (déjà dans le duel aérien ; Heading porte la puissance, carte). Classification : `L55a` et `L55b` locaux, `L55c` systémique.
- **Constantes** : e = 0,7 (étude de Konstanz, un joueur ; Townend 1988 vers 0,8) ; u = 2,5 m/s (Heading 11) à 5 m/s (Heading 99), repère partiel 3,6 à 4,1 m/s debout (Konstanz) ; σ_t = 0,15 s à 0,03 s, M_cou = 0,20 m, F0 = 0,3 (non trouvés) ; contexte « remise de la tête » Heading 0,7, Passing 0,3 (proposition du `L14` : 0,6 / 0,4).
- **Décision du propriétaire (22/12/2026)** : « 2. b) je vois plus passing comme la passe au pied mais 30% me semblent correct » ; « 3. a) » (Strength écartée) ; « exact je suis d'accord » (cou tordu et élan dans le `L55a`) ; demande du timing (« Le timing du saut joue énormément chez les bons joueurs de tête ») ; « Tout valider » (timing porté par Heading, Heading dans le duel aérien, contact au front, découpage, toutes les constantes).
- **Statut** : validée par le propriétaire (citations ci-dessus).

### DEC-230 — `L55b` : état au contact de la remise de la tête (déséquilibre avant le geste, sensibilité S de la loi du choc) et constante S_ref (Fred, niveau 3)
- **Date** : 22/12/2026
- **Ticket** : v2-realisme/L55b
- **Question** : quelle forme pour le facteur qui multiplie les écarts-types de la remise de la tête selon l'état au contact (déséquilibre, duel, déviation, vitesse reçue), sans rustine ni double comptage ?
- **Recommandation de Fred** : écart de direction × (1 + off_balance) × S / S_ref, écart de longueur × (1 + off_balance) ; contexte « geste en déséquilibre » existant (« écart de la frappe × (1 + pénalité) », carte des attributs) ; contact perdu (`match._unsettle`) des perdants du contact du duel aérien appliqué avant le geste de la tête (le contact précède le ballon ; retiré de `_land`, appel unique) ; S = sensibilité de la direction de sortie à l'orientation du front, dérivée de `tete.strike` (normale imposée par la sortie voulue, vitesse de la tête le long de n gardée ; renvoi, corps immobile : 1 + |v_in|/|v_out|) ; décision et exécution lisent la même loi. Écartés : pentes inventées sur la déviation et la vitesse (option du ticket, quatre constantes sans source), facteur « disputé » (la pression le porte : double comptage), facteur propre de la tête décroisée, S borné (rustine). Classification : local. Trou hors périmètre : `off_balance` non lu par les passes au pied (dette D-66).
- **Mesures avant la question (PC, 100 matchs, graines 0 à 99, sonde neutre `l55b_sonde.py`)** : S médiane 1,891, p95 2,43, p99 2,62 ; gagnant du duel qui laisse descendre : 0 sur 1 691 duels ; plafond recalculé avec la vitesse perdue au contact sous la vitesse jouée : 32 remises sur 346 de perdants au corps (9,2 %, au-dessus du seuil de 5 % de Fred, soumis au propriétaire).
- **Constantes** : S_ref = 1,90 (médiane mesurée arrondie à 0,05 : le niveau moyen de précision ne bouge pas ; repli physique 2,0) ; aucune autre (e, u : DEC-229 ; pénalité 0 à 0,30 et `OFF_BALANCE_S` : `v2-attributs-contextes/06`).
- **Critère d'arrêt** : 100 matchs PC, graines 0 à 99 ; écart tiré « perdu au corps » et « déséquilibré » plus grand que « seul » de 5 % au moins ; chez les seuls, écart croissant avec la vitesse reçue et en renvoi ; écart moyen global dans ± 5 % de la base ; batterie des 12 indicateurs sans alerte, gardes DEC-155.
- **Décision du propriétaire (22/12/2026)** : « Modèle de Fred avec S_ref 1,90, je valide » (option a, élan réduit compris).
- **Statut** : validée par le propriétaire (citation ci-dessus).

### DEC-231 — `L55b` : C3 global non tenu par la seule hausse voulue du déséquilibre ; acceptation avec C3 relu sur les remises sans déséquilibre ni contact perdu (Fred, niveau 3)
- **Date** : 22/12/2026
- **Ticket** : v2-realisme/L55b
- **Question** : C3 (écart tiré moyen sur toutes les remises dans ± 5 % de la base) non tenu (+ 7,6 %, RMS + 8,6 %) : accepter ?
- **Recommandation de Fred** : première hypothèse (S du moteur calculé autrement que le S qui a fixé S_ref) démentie par la mesure (S moteur / S sonde médian 0,995 ; S/1,90 moyen 1,003 ; erreur tirée / σ appliqué 0,90 à 1,07 par tranche de S, 50 matchs PC) ; C3 était mal posé (il incluait la hausse voulue sur les remises déséquilibrées ou perdues au corps, environ 25 %) ; remises sans déséquilibre ni contact perdu : + 4,0 % (RMS + 4,9 %), dans la bande appariée par graine max(± 5 %, ± 1,96·SE) = ± 6,0 % (± 6,2 %). Accepter avec C3' ; C2 en renvoi tenu faiblement (4,11 contre 3,98°), remises par match − 10 %, perdus au corps privés de la vitesse voulue 5,1 %, rapportés.
- **Décision du propriétaire (22/12/2026)** : « Oui, accepter avec C3 relu comme Fred ».
- **Statut** : validée par le propriétaire (citation ci-dessus). Leçon (section 9 de `docs/agents/revision-feuille-de-route.md`) : un critère de neutralité de niveau se pose sur la population que la normalisation règle, pas sur l'ensemble qui contient l'effet voulu.

### DEC-232 — `L55b` : réserve A1 de l'expert (gagnant du duel aérien qui capte sans tête après le déplacement de `_unsettle`) (Fred, niveau 3)
- **Date** : 22/12/2026
- **Ticket** : v2-realisme/L55b
- **Question** : `_unsettle` appelé avant le geste prend la branche « sans ballon » pour un gagnant qui contrôle ou capte : prise × (1 − pénalité), plus de délai de décision ni de touche lâchée ; corriger ou inscrire en dette ?
- **Recommandation de Fred** : garder la prise réduite (loi du contexte « geste en déséquilibre », contact avant la prise) ; perte bornée à l'excédent du délai après contact sur `LANDING_S` ; rejet de « avant le geste seulement si tête » (exception par cas) ; compter les cas : au plus 1 par match → dette nommée portée par la phase 3 ; plus de 1 → correction à la cause dans le `L55b`.
- **Mesure (PC, 100 matchs, sonde neutre `l55b_sonde_a1.py`, 100/100, `L55b-a1-100.log`)** : 1 538 duels aériens, 0 gagnant perdant du contact sans tête : le cas n'arrive pas dans le moteur actuel (règle : dette ; aucun écart observable).
- **Décision du propriétaire (22/12/2026)** : « Oui, comme Fred ».
- **Statut** : validée par le propriétaire (citation ci-dessus).

### DEC-233 — Apports du 22/12/2026 : `L191` et `L192` créés, ordre `L191` → `L148` → `L192` en tête de la phase 2 (dérogation du propriétaire)
- **Date** : 22/12/2026
- **Ticket** : projet (documentation seule, aucun fichier de `v2engine/` ni de `tests/`) ; apports d'une ancienne copie du projet (`fc8b8e7`), remesurés sur `2b83ca6b` sur un autre poste (`.scratch/v2-realisme/apports-22-12-2026/README.md`)
- **Décision** : (1) `L191` (ligne défensive derrière le ballon près du but, ex-`10k`) et `L192` (attaquants laissés seuls entre 25 et 40 m, marqueurs en retard, diagnostic, ex-`10l` et `10m`) créés ; numéros vérifiés libres. (2) Ordre demandé par le propriétaire : `L191` → `L148` → `L192`, en tête de la phase 2, avant `L93b`, `L55c` et `L57` ; `L148` avancé de la phase 4 (« QI foot » du porteur jugé urgent) ; porte 2 (`L54`) attend les trois. (3) Note du README ajoutée au `L148` (passes en retrait, forme de l'erreur de `decision.choose_action`, constats du `04k`). (4) Rien n'est recopié depuis `originaux/` ; mesures indicatives, à rejouer sur 100 matchs (PC) au lancement de chaque ticket.
- **Niveau** : décision du propriétaire, dérogation au sens de la règle 3 du `L136`, valable pour ces trois tickets seulement (placement de `L191` et `L192` en tête de phase, avancement de `L148`).
- **Statut** : validée par le propriétaire le 22/12/2026 (réponse citée : « Votre ordre, avec dérogation » ; libellé de l'option choisie, rédigé par Claude : L191, puis L148, puis L192 en tête de la phase 2, avant L93b, L55c et L57). Réserve A1 de l'expert à la clôture (marge fixe de 8 m du `L191` refusée, écart tiré de la loi existante ou d'un repère réel) acceptée par le propriétaire le 22/12/2026 : « Oui, accepter A1 ».

### DEC-234 — `L191` : la dernière ligne sans ballon bornée par le ballon (écart nul) ; piège du hors-jeu conservé sous le ballon (Fred, niveau 2)
- **Date** : 22/12/2026
- **Ticket** : `v2-realisme/L191`
- **Question** : près de son but, comment la hauteur de la dernière ligne sans ballon (`bloc.Bloc.update`) doit-elle tenir compte du ballon, avec quel écart et quel sort pour le piège du hors-jeu ?
- **Contexte** : base de 100 matchs (PC, moteur `3eefd3f3`, graines 0 à 99, `L191-base-100.log`) : ligne prévue devant le ballon 69,0 % [67,1 ; 71,0] des instants (porteur adverse à moins de 25 m), joueurs de champ derrière le ballon 2,42 [2,35 ; 2,49], tirs à moins de 30 m avec 0 ou 1 défenseur devant le but 47,6 % [46,0 ; 49,3] ; retard des joueurs sur la ligne 1,4 % des instants : la cause est la place prévue ; marge fixe de 8 m refusée (DEC-113, réserve A1 de `projet/apports-22-12-2026`).
- **Décision** : option A, `hauteur = min(terme du ballon + pression, plafond de l'attaquant le plus avancé, progression du ballon)`, puis le plancher de 5 m inchangé ; aucune constante nouvelle (écart nul : définition géométrique de « côté but ») ; plafond de l'attaquant (`L51c`, `TRAP_DEPTH_M` − `gain`) conservé ; même couche (`Bloc.update`), aucune lecture d'attribut nouvelle.
- **Justification** : loi 11 de l'IFAB (un attaquant derrière le ballon est toujours en jeu : une ligne au-dessus du ballon ne piège personne et ouvre l'espace dans son dos) ; principe du placement côté but ; la borne n'agit d'elle-même que près du but (ballon plus près du but que la ligne calculée), donc restreinte à la cause mesurée.
- **Alternatives** : B (écart tiré de la loi du `gain` appliquée au porteur : presque toujours nul en conduite, une lecture de plus ; repli si A échoue) ; C (temps de réaction × vitesse du porteur : double comptage du délai d'Anticipation, R1) ; D (seuil « près du but » ou constantes validées retouchées) ; marge fixe (DEC-113).
- **Risques** : défense pas assez nombreuse derrière le ballon (erreur de Positioning de part et d'autre de la ligne) ; bloc trop bas (leçon de `10m1`).
- **Critères d'arrêt** : 100 matchs, graines 0 à 99, PC : C1 ligne prévue devant le ballon ≤ 1 % (ballon à 5 m ou plus du but) ; C2 joueurs de champ derrière le ballon ≥ 3,5 ; C3 tirs à moins de 30 m avec 0 ou 1 défenseur ≤ 35 % ; C4 hors-jeu 3 à 5 par match ; C5 batterie sans alerte non prédite, gardes dans la bande. Un échec de C2 à C5 arrête le ticket et remonte au propriétaire, sans seconde version. Seuils validés par le propriétaire le 22/12/2026 (réponse citée : « Seuils de Fred »).
- **Niveau** : 2 (Fred), appliqué avec son critère d'arrêt (restriction transitoire levée, DEC-020).
- **Statut** : critère d'arrêt atteint (C2 et C3 non tenus, 22/12/2026) ; borne gardée sur décision du propriétaire (DEC-235, puis DEC-236 : « Clore, dette au L192 »).

### DEC-235 — `L191` : suite du diagnostic du suivi : sous-ticket `L191b` (allure du repli urgent pour le défenseur en replacement devant le ballon) ; C2 relu en C2' (Fred, niveau 3)
- **Date** : 22/12/2026
- **Ticket** : `v2-realisme/L191` (phase 2), sous-ticket `v2-realisme/L191b`
- **Question** : après la borne du `L191` (DEC-234 ; C2 et C3 non tenus), faut-il corriger le suivi des défenseurs, clore en dette vers le `L192`, ou relire C2 ?
- **Contexte** : sonde de 100 matchs (PC, `L191-suivi-100.log`) : 2,31 défenseurs devant le ballon par instant (ballon adverse à moins de 25 m), dont 1,04 en replacement ; parmi eux, R4 (en route vers sa cible) 54,5 % [52,6 ; 56,5] ; allure médiane 0,59 de la vitesse max : en replacement, l'urgence (`defense.retreat_urgent`) ne donne que la course (`_REPLACE_INTENSITY`, `defense.py:301`), alors qu'en repli elle donne le sprint (`retreat_intensity`, `_PRESS_INTENSITY`, `defense.py:292`) ; lecture ambiguë de l'hypothèse écrite avant la série (part du replacement 44,8 %).
- **Décision** : `L191b`, qui bloque le `L191` (règle 2 du `L136`) : en replacement, urgent, plus loin de son but que le ballon et place côté but du ballon, il prend l'allure du repli urgent (`retreat_intensity`, Work Rate) ; sortie par le mécanisme existant (`read.sprinting`) ; aucune constante ni distance nouvelle, la cible ne change pas. C2 relu en **C2'** : défenseurs en replacement devant le ballon ≤ 0,5 par instant (base 1,04) ; C2 (joueurs de champ derrière le ballon) gardé en témoin ; C3 (tirs à 0 ou 1 défenseur) laissé au `L192` ; presseurs et marqueurs devant le ballon renvoyés au `L192`.
- **Justification** : cause mesurée dans la couche « Revenir à sa place » ; une seule loi d'urgence au lieu de deux allures pour la même situation ; restreint à la cause (la place derrière le ballon exclut les milieux dont la place est devant) ; C2 mal posé (plafond géométrique d'environ 3,5 : 5,23 joueurs par instant sont devant le ballon parce que leur place y est).
- **Alternatives** : (a) sprint pour tout replacement urgent (milieux touchés, course rapide, leçon `L140c`) ; (b) clore en dette (cause mesurée laissée en place) ; C2 inchangé.
- **Risques** : course rapide des défenseurs en hausse ; défense plus basse (`10m1`) ; gain nul si le retard vient de la montée en vitesse.
- **Critères d'arrêt** : 100 matchs, graines 0 à 99, PC : C2' ≤ 0,5, part de R4 divisée par deux au moins, C1 à 0 %, hors-jeu 3 à 5 par match, batterie sans alerte non prédite ; sinon retrait et retour au propriétaire.
- **Niveau** : 3 (Fred).
- **Statut** : validée par le propriétaire le 22/12/2026 (réponses citées : « Oui, ouvrir L191b » et « Oui, critère de Fred » ; libellés des options rédigés par Claude : le défenseur devant le ballon près de son but sprinte pour repasser derrière lui, puis reprend son allure normale ; au plus 0,5 défenseur par instant devant le ballon en rejoignant sa place, 3,5 joueurs derrière en témoin, tirs mal défendus au L192).
- **Historique** : 22/12/2026, `L191b` codé et mesuré (100 matchs, PC) : C2' 1,02 (≤ 0,5) et C6 51,3 % (≤ 27,3 %) non tenus, 1 alerte de batterie (course au-dessus de 19,8 km/h + 6,1 %) ; correctif retiré par son critère d'arrêt ; cause : place visée devant le ballon dans 76 % des instants (borne à écart nul du `L191` + retard de Teamwork, erreur de Positioning, décalage de rôle) ; C2' reste le critère du `L191`.

### DEC-236 — `L191` : clôture avec la borne, C2' en dette D-68 (porteur `L192`), retard de Teamwork à la montée seulement en première hypothèse (Fred, niveau 3)
- **Date** : 22/12/2026
- **Ticket** : `v2-realisme/L191`
- **Question** : après l'échec du `L191b` (DEC-235), que faire du `L191` ?
- **Contexte** : avance moyenne de 5,2 m sur le ballon des défenseurs en replacement devant lui : place du bloc 1,4 à 1,5 m, retard de Teamwork 0,6 m, cible décalée 0,3 m, en route 2,5 à 2,9 m ; place visée devant le ballon dans 76,1 % des instants ; `bloc._line_for` applique le retard aussi au recul, alors que la directive « piège collectif » du 28/10/2026 et la docstring de `line_lag_s` le limitent à la montée (constat de code vérifié).
- **Décision** : borne du `L191` gardée (C1, C4, C5 tenus) ; C2, C3 (témoins) et C2' non tenus inscrits en dette nommée **D-68** (`docs/DETTES.md`), lot porteur `L192` ; première hypothèse H1 du `L192` : hauteur perçue = min(ligne actuelle, ligne retardée), sans ballon seulement ; aucun ticket créé (DEC-108).
- **Justification** : le reste du retard ne vient plus de la place prévue ; aucune loi d'écart sans double comptage (R1) ni marge (DEC-113) ; H1 rend le code fidèle à la directive sans constante ; même famille de défauts que le `L192` (suivi des défenseurs près de leur but).
- **Alternatives** : option B de DEC-234 (gain presque nul en conduite) ; vitesse du porteur × délai (R1) ; marge fixe (DEC-113) ; H1 dans le `L191` (gain d'environ 0,6 m, C2' hors d'atteinte) ; retrait de la borne.
- **Risques** : défenseur lent à redescendre moins visible si H1 est codée (reste porté par Work Rate et Acceleration) ; dette de suivi près du but jusqu'au `L192`.
- **Critères d'arrêt** (H1, au `L192`) : 100 matchs, graines 0 à 99, PC : terme du retard de Teamwork ≤ 0,15 m (base 0,6) ; C2' en baisse d'au moins 0,1 (base 1,04) ; hors-jeu 3 à 5 par match ; batterie sans alerte non prédite ; sinon retrait et retour au propriétaire.
- **Niveau** : 3 (Fred).
- **Statut** : validée par le propriétaire le 22/12/2026 (réponse citée : « Clore, dette au L192 » ; libellé de l'option rédigé par Claude : clôturer le L191 avec la correction ; le défaut restant devient une dette portée par le L192, qui testera d'abord le retard de Teamwork à la montée seulement). DEC-234 passe de « conditionnelle en cours » à : borne gardée, C2 et C3 non tenus, relus par DEC-235 et DEC-236.

### DEC-237 — `L148a` : contrat de mesure du diagnostic de la prudence du porteur (Fred, niveau 2)
- **Date** : 22/12/2026
- **Ticket** : `v2-realisme/L148a` (phase 2, dérogation DEC-233), parent `L148`
- **Question** : quels indicateurs, quelle attribution aux quatre causes et quels seuils négatif / positif / ambigu pour le diagnostic, sans code moteur ?
- **Décision** : option C (description I1 à I4, puis rejeu contrefactuel de chaque décision : c1 garde de la conduite à la perte réalisée, c2 coût de la perte au coût réalisé après la perte, c3a / c3b forme et absence de l'erreur de perception, c4 sans goût du risque) ; seuils : négatif si rapport I1 déf / off ≤ 0,5 pour chaque famille (remonte au propriétaire) ou aucune baisse d'I1 déf d'au moins 20 % ; positif si baisse ≥ 30 % (intervalle au-dessus de 20 %), rapport > 0,7 chez GK ou DC, I1 off à ± 10 % ; ambigu sinon, graines 100 à 199. Mise en œuvre : rejeu exact (état des flux relevé et rétabli) au lieu de la réplique approchée de Fred, même intention, plus strict.
- **Critère d'arrêt** : réplique qui ne retrouve pas le vrai choix, ou empreintes changées par la sonde : arrêt, niveau 3.
- **Niveau** : 2 (Fred).
- **Statut** : validée par le propriétaire le 22/12/2026 (réponse citée : « Seuils de Fred, je valide »).

### DEC-238 — `L148a` : correction d'instrument avant le rejeu corrigé (Fred, niveau 2)
- **Date** : 22/12/2026 (déclarée à 19:30, avant la série corrigée)
- **Ticket** : `v2-realisme/L148a`
- **Question** : les biais de c1 (perte réalisée censurée par le lâché volontaire) et de c2 (table en marches au lieu de la grille lissée) sont-ils réels, et quelle suite ?
- **Décision** : biais réels ; c1 en Kaplan-Meier par case (gêne × tiers, lâché volontaire = sortie d'observation) ; c2 multiplicatif (grille × réalisé / prévu de la case) devient la variante qui compte, c2 brut et c2-témoin rapportés ; gardien décrit sans voter (critère « > 0,7 » lu sur les DC) ; seuils DEC-237 inchangés ; rejeu sur graines 0 à 99 puis 100 à 199, puis le propriétaire tranche (brut et corrigé).
- **Critère d'arrêt** : réplique à 100 % et empreintes identiques ; perte Kaplan-Meier au moins égale à la perte brute dans chaque case ; sinon arrêt et retour.
- **Niveau** : 2 (Fred).
- **Statut** : critère d'arrêt tenu (réplique 100 %, empreintes identiques, contrôle de la survie tenu dans chaque case, 22/12/2026) ; verdict ambigu tranché par le propriétaire (DEC-239).

### DEC-239 — `L148a` : verdict ambigu après les graines 100 à 199 ; ouverture du `L148b` sur le coût de la perte (Fred, niveau 3)
- **Date** : 22/12/2026
- **Ticket** : `v2-realisme/L148a`, enfant `v2-realisme/L148b`
- **Question** : après un verdict ambigu (rapport I1 déf / off des DC 0,694 puis 0,695, à cheval sur 0,7 ; I1 off des DC sous c2 + 7 %, intervalle au-delà de 10 % sur les graines 100 à 199), ouvrir le correctif ou clore en dette ?
- **Contexte** : sonde corrigée (DEC-238), réplique 100 %, empreintes identiques ; c2 multiplicatif : baisse d'I1 déf GK 72,8 % puis 76,2 %, DC 47,2 % puis 47,4 % ; c2 brut au-dessus de 30 % aussi ; c1 en sens inverse (perte en conduite surestimée près de son but) ; c3a 5 à 9 %, c4 nul.
- **Décision** : ouvrir `L148b` sur la cause 2 : le coût de la perte tiré de l'état du jeu (gardien sorti, défenseurs derrière le ballon), partout sur le terrain, sans recalage global de la grille ni règle de zone ou de poste ; c1 en dette D-69, c12 rapporté à chaque mesure ; retraits (passes reculant de 10 m ou plus, retraits sous gêne vers sa surface) en témoins avant et après ; toute constante proposée au propriétaire avant le code.
- **Critère d'arrêt** (L148b) : baisse d'I1 déf des DC sous 20 %, ou I1 off hors de ± 10 % : arrêt, retour au propriétaire, sans seconde version.
- **Niveau** : 3 (Fred).
- **Statut** : validée par le propriétaire le 22/12/2026 (réponse citée : « Ouvre le L148b comme le recommande Fred ») ; relue après la réserve A1 de l'expert à la clôture du `L148a`, acceptée par le propriétaire le 22/12/2026 (« J'accepte ») : la baisse de 47 % des DC vient surtout des passes rendues bon marché loin de son but (coût en partie artefact d'horizon), pas du levier du `L148b` ; celui-ci mesure d'abord « c2 déf seul » et « c2 gardien sorti seul » et revient au propriétaire si la baisse des DC est sous 20 %.

### DEC-240 — `L148b` : levier mesuré sans effet chez les centraux, ticket recentré sur le but laissé ouvert (Fred, niveau 3)
- **Date** : 22/12/2026
- **Ticket** : `v2-realisme/L148b` (parent `L148`, diagnostic `L148a`)
- **Question** : la première étape échoue chez les centraux et réussit chez le gardien ; quelle suite ?
- **Contexte** : « c2 déf » (PC, graines 0 à 99, réplique 100 %) : DC - 0,3 % [- 1,9 ; 1,1], GK 45,0 % [40,7 ; 49,0] ; les 47,2 % des DC venaient de l'horizon de 15 s. Gardien sorti sans défenseur derrière : 12 buts sur 93 pertes (0 à 99), 7 sur 110 (100 à 199), facteur groupé environ 1,9 [1,2 ; 2,8] : surcoût probable, ampleur non établie. Rectificatif au `L148a` : buts après une perte du gardien, graines 100 à 199 : 4 (3 + 1), et non 1.
- **Décision** : partie DC close en dette nommée ; ticket recentré sur le coût de la perte selon l'ouverture du but (`shooting.keeper_position_factor`, loi existante, aucune constante nouvelle, ni poste ni zone) ; un seul rejeu sans code moteur, graines 0 à 199, avec l'origine des décisions du gardien hors de sa surface ; c12 rapporté.
- **Alternatives rejetées** : clore tout de suite (repli) ; « c2 déf action » (règle de zone, 19,4 %) ; facteur 2,6 calé sur le moteur (trop peu de cas) ; diagnostic séparé des sorties du gardien (cause principale connue, `L140a`).
- **Critère d'arrêt** : sur 200 matchs, baisse de la part risquée du gardien dans son tiers sous 20 %, ou coût prévu hors de l'intervalle à 95 % du coût réalisé (gardien hors de sa surface, ou porteur dans sa surface), ou part risquée d'un autre poste hors de ± 10 %, ou réplique sous 100 % ou empreintes différentes : clôture en dette, sans autre variante.
- **Niveau** : 3 (Fred) : seconde tentative après un critère d'arrêt atteint (DEC-239), nouveau périmètre.
- **Statut** : validée par le propriétaire le 22/12/2026 (réponse citée : « 1 » ; libellé de l'option rédigé par Claude : « Essai sur le gardien, avec les critères ci-dessus, et centraux en dette ») ; critère d'arrêt atteint le 22/12/2026 (200 matchs, PC, `L148b-geo-200`) : baisse du gardien 37,9 % (tenu), autres postes à - 9,9 % au plus (tenu), mais coût prévu hors de l'intervalle dans les deux cas (0,033 contre 0,091 [0,059 ; 0,138] gardien hors de sa surface ; 0,142 contre 0,080 [0,057 ; 0,111] gardien porteur dans sa surface) ; la loi du tir change de sens selon que le ballon est aux pieds du gardien (environ 1,5) ou 0,3 m devant lui (environ 0,3) ; `L148b` et `L148` clos en dettes D-70, D-71 et D-72, sans autre variante.

### DEC-241 — `L192` : contrat du diagnostic, repère réel SkillCorner, essai de H1 séparé (Fred, niveau 2)
- **Date** : 23/12/2026 (avant la série)
- **Ticket** : `v2-realisme/L192` (phase 2, dérogation DEC-233)
- **Question** : quelles définitions et quels seuils figer pour les attaquants libres et les marqueurs en retard, et H1 (D-68) a-t-elle sa place ici ?
- **Contexte** : proposition initiale de Claude (part brute de l'xG passant par une réception libre, retard >= 20 % des instants) corrigée par Fred ; H1 à tester ici d'après DEC-236.
- **Décision** : E1 (part libre à la réception entre 25 et 40 m, moteur moins réel), E2 (part de la qualité des tirs due au caractère libre), E1b (même écart à 25 m ou moins), cinq causes exclusives du retard des marqueurs ; seuils au ticket ; H1 en copie jetable, après A et B, verdict séparé.
- **Justification** : un repère réel est mesurable (20 matchs SkillCorner déjà sur le PC) ; presque toute attaque traverse la zone, la part brute ne prouve rien.
- **Alternatives rejetées** : 15 % d'xG brut ; retard >= 20 % (sans repère) ; H1 hors du ticket (contraire à DEC-236).
- **Risques** : suivi réel partiel (positions estimées hors caméra) ; E2 associatif ; H1 en tension avec DEC-035 et la carte des attributs (Teamwork garde le suivi de la ligne qui recule), ce que DEC-236 ne signalait pas.
- **Critère d'arrêt** : empreintes changées par la sonde ; pour H1, C2' en baisse de moins de 0,1 ou intervalle contenant 0.
- **Niveau** : 2 (Fred) ; tout correctif, H1 comprise : 3.
- **Statut** : contrat appliqué (empreintes 100 sur 100 identiques) ; A négative, B ambiguë (échantillon réel) ; critère d'arrêt de H1 atteint (C2' - 0,041 [- 0,079 ; - 0,004] pour - 0,1 exigé ; une alerte de batterie, tirs + 5,8 %) : H1 rejetée. Suite : DEC-242.

### DEC-242 — `L192` : clôture sans correctif, H1 abandonnée, dettes D-73 et D-74, D-68 à la porte 2 (Fred, niveau 3)
- **Date** : 23/12/2026
- **Ticket** : `v2-realisme/L192`
- **Question** : quelle clôture après A négative, B ambiguë faute de réceptions réelles, et H1 en échec ?
- **Contexte** : libres à la réception entre 25 et 40 m, moteur 29,7 % contre réel 63,3 % ; sans ballon, 54,9 % contre 41,4 % (ajout après lecture, à confirmer) ; retard des marqueurs sans cause dominante (distance de départ 34,8 %, relais 34,5 %, allure 23,3 % ; sans exclusivité, désignation tardive au plus 50,8 %).
- **Décision** : clore sans correctif ni série supplémentaire (les graines 100 à 199 prévues au contrat pour B n'ajoutent aucune réception réelle) ; D-73 (marqueurs en retard) et D-74 (attaquants seuls sans ballon) séparées ; D-68 relue à la porte 2, sans hypothèse suivante ; aucun ticket créé (DEC-108).
- **Alternatives rejetées** : confirmer d'abord l'écart sans ballon dans ce ticket (retarde la phase 2) ; rejouer les graines 100 à 199 ; une seule dette pour les deux défauts (zones et mécanismes différents).
- **Risques** : le défaut vu à l'écran reste visible jusqu'à la porte 2 ; l'écart sans ballon n'a pas de confirmation indépendante.
- **Niveau** : 3 (Fred).
- **Statut** : validée par le propriétaire le 23/12/2026 (réponse citée : « Clore avec dettes (Recommandé) » ; libellé de l'option rédigé par Claude).

### DEC-243 — `L93b` : pas de constante sur l'interception, clôture en dette, surnombre de contacts diagnostiqué d'abord (Fred, niveau 3)
- **Date** : 23/12/2026
- **Ticket** : `v2-realisme/L93b`
- **Question** : faut-il rendre le contrôle plus difficile à l'interception, et de combien ?
- **Contexte** : moteur 95,5 % de contacts adverses contrôlés (128,0 par match, 100 matchs, PC) ; réel 0,436 [0,414 ; 0,455] (StatsBomb, Ligue 1 2015/16, 60 matchs, règle écrite avant lecture), environ 43 contacts par match ; SkillCorner écarté (témoin de bruit en échec, premier chiffre de 74,5 % retiré). Rapporté aux passes au sol : environ 10 % touchées par l'adversaire dans le moteur (dénominateur reconstitué) contre 7,5 % au réel ; au moins la moitié de l'excès en nombre vient du volume de passes, renvoyé à la calibration.
- **Décision** : aucun code ; dettes D-75 (maîtrise) et D-76 (part des passes touchées), D-76 diagnostiquée avant la porte 2, D-75 seulement après.
- **Écart à la règle écrite** : elle demandait un correctif calé sur 0,436, donc D = 56 ; écartée par Fred et par le propriétaire.
- **Alternatives rejetées** : D = 56 (9 % de ballons gardés sous 50 en First Touch, 72 ratés par match, 18 au réel) ; une autre constante choisie après lecture ; un terme d'effort (aucun appui réel) ; un essai immédiat, à refaire après D-76.
- **Risques** : l'interception trop parfaite reste visible ; l'écart de D-76 (rapport voisin de 1,4, et non 3 comme l'écrivaient l'avis de Fred et la question posée au propriétaire, en nombre par match) dépend de deux annotations différentes.
- **Niveau** : 3 (Fred).
- **Statut** : validée par le propriétaire le 23/12/2026 (réponse citée : « Clore », à la question « clore le L93b en dette et créer le ticket de diagnostic avant la porte 2, ou essayer la constante à 56 »). Réserve A1 de l'expert (part des passes, pas nombre par match) acceptée par le propriétaire le 23/12/2026 : « J'accepte ».

### DEC-244 — `L193` : contrat du diagnostic des passes touchées, StatsBomb décide, SkillCorner répartit (Fred, niveau 2)
- **Date** : 23/12/2026 (avant la série)
- **Ticket** : `v2-realisme/L193` (phase 2)
- **Question** : quel contrat de mesure pour décider de D-76 avant la porte 2 ?
- **Contexte** : les 14 % bruts de SkillCorner sont un artefact (`high_pass` vide pour les 2 551 passes ratées) ; ballon sous 1 m, environ 3,9 % de touches strictes ; StatsBomb 7,5 % ; moteur environ 10 %, dénominateur à remesurer.
- **Décision** : StatsBomb seul décide de l'excès (borne basse au-dessus de 5 % de T StatsBomb) ; SkillCorner répartit entre une borne stricte et une borne large, tri par la hauteur seule ; classe (f) coupée à 8 m ; une famille à 50 % n'ouvre un correctif que si un mécanisme y porte 50 % ou plus.
- **Justification** : tri du réel dépendant de l'issue ; familles C1 et C2 à plusieurs causes ; bruit de position du même ordre que les classes.
- **Alternatives rejetées** : exiger les deux sources ; SkillCorner seul ; définition stricte seule ; graines 100 à 199 en cas d'ambiguïté due au réel.
- **Risques** : environ 500 touches réelles ; A-League ; partage interne sans repère réel.
- **Critère d'arrêt** : empreintes changées ou somme inexacte : aucun verdict ; famille retenue seulement à 50 % ou plus, borne basse au-dessus de 30 %, dans tous les cas de sensibilité ; sinon propriétaire, ou dette si aucune famille n'atteint 30 %.
- **Niveau** : 2 (Fred) ; tout correctif : 3.
- **Statut** : appliquée au `L193` ; issue : excès non confirmé (DEC-245).

### DEC-245 — `L193` : excès de D-76 non confirmé, clôture sans correction ; proximité du porteur en dette D-77 (Fred, niveau 3)
- **Date** : 23/12/2026
- **Ticket** : `v2-realisme/L193`
- **Question** : que conclure de D-76, et que faire de l'adversaire au contact du passeur ?
- **Contexte** : E_SB + 2,54 points [+ 2,08 ; + 2,98] (sol), − 0,07 [− 0,67 ; + 0,52] (sol et mi-hauteur) ; après un contrôle, adversaire le plus proche à la passe 1,30 m contre 3,98 m au réel (lecture après coup, passes au sol des deux côtés).
- **Décision** : clore sans code ; D-76 reformulée et acceptée ; D-77 créée, diagnostic avant `L54`, ticket à son lancement.
- **Alternatives rejetées** : déclarer l'excès « confirmé au sol » (change la règle après lecture) ; graines 100 à 199 (l'ambiguïté vient du réel) ; fusion dans D-49 ; réglage de la distance d'arrêt du presseur ou du délai de réception avant diagnostic.
- **Risques** : lecture après coup ; championnat différent (A-League) ; cause non établie.
- **Critère d'arrêt** : pour D-77, une série ; aucune cause à 30 % : dette jugée à la porte 2.
- **Niveau** : 3 (Fred).
- **Statut** : validée par le propriétaire le 23/12/2026 (réponse citée : « Clore, puis mesurer (Recommandé) », contre « Clore, juger à la porte 2 »).

### DEC-246 — `L194` : contrat du diagnostic de D-77, partage en trois causes et témoins (Fred, niveau 2)
- **Date** : 23/12/2026 (avant la série)
- **Ticket** : `v2-realisme/L194` (phase 2)
- **Question** : le partage réception, garde, rapprochement mesure-t-il ce que demande D-77, sans piège de population ou de définition ?
- **Contexte** : excès 91,2 % contre 36,8 % après un contrôle (`L193`) ; dans le moteur, aucune décision d'un joueur de champ avant environ 0,69 s après un contrôle (`possession.reception_delay_s`), donc classe de garde « moins de 0,5 s » vide ; part en une touche 16,2 % contre 19,2 %.
- **Décision** : Shapley à trois facteurs, population de D-77 ; cases à moins de 20 passes remplies par la distance observée au même instant dans les possessions en cours, reste affiché ; possessions du même joueur coupées par sa propre touche fusionnées ; trois témoins (une touche comprise, toutes fins de possession, distance plafonnée à 5 m) et une condition propre à R et à A, qui peuvent seulement renvoyer au propriétaire.
- **Justification** : le taux de la ligne sous-estimerait la garde et gonflerait le rapprochement ; le seuil de 3 m sature ; la population des passes peut cacher une sélection.
- **Alternatives rejetées** : quatrième facteur « une touche » (au plus environ 4 % de l'excès) ; toutes les possessions comme population principale ; classes plus larges ; autre seuil que 3 m.
- **Risques** : A-League, 20 matchs, joueurs hors caméra estimés ; définition de `frame_start` non trouvée ; décomposition, pas preuve de cause.
- **Critère d'arrêt** : seuils de DEC-245 inchangés (50 %, borne basse 30 %, tous les cas) ; empreintes changées, `L193` non redonné, somme inexacte ou reste au-dessus de 1 point : aucun verdict ; deux causes retenues, meilleure cause entre 30 et 50 %, ou témoin en désaccord : propriétaire ; une seule série.
- **Niveau** : 2 (Fred) ; tout correctif : 3.
- **Statut** : appliquée au `L194` ; issue : rapprochement pendant la garde, condition propre non tenue (DEC-247).

### DEC-247 — `L194` : D-77 vient surtout du rapprochement pendant la garde, clôture sans correction, porteur `L27` (Fred, niveau 3)
- **Date** : 23/12/2026
- **Ticket** : `v2-realisme/L194` (phase 2)
- **Question** : que faire de D-77 quand le rapprochement domine mais que sa condition propre (défenseur) n'est pas tenue ?
- **Contexte** : 100 matchs, PC, empreintes 100 sur 100 ; excès 91,2 % contre 36,8 % ; réception 0,25, garde 0,15, rapprochement 0,60 (0,54 à 0,63 sur huit cas ; trois témoins d'accord) ; excès de rapprochement dû au défenseur + 0,08 m, au porteur + 0,90 m ; après coup, la moyenne du défenseur cache une compensation (négative sous 4 m, positive au-delà) ; pendant sa réception, le porteur vise le but adverse sans lire l'adversaire (`cerveau.py:352-355`).
- **Décision** : clore sans code ; D-77 reste ouverte, reformulée ; porteur `L27` (ancien ticket `36`), contrôle non orienté compris ; la porte 2 (`L54`) la lit sans régler le pressing dessus ; aucun ticket créé (DEC-108).
- **Justification** : mécanisme déjà décrit au ticket `36` ; cause probable côté porteur, donc phase 4 ; part née pendant la réception non mesurée.
- **Alternatives rejetées** : correctif avant la porte 2 (dérogation, cause non confirmée) ; renvoi à D-46 et à la distance d'arrêt (condition non tenue) ; `L11` comme porteur (garde 0,15) ; nouvelle pondération après lecture.
- **Risques** : défenseur non mis hors de cause (gardes courtes, départs à 4 m et plus) ; défense jugée à la porte 2 face à des porteurs peu réalistes ; A-League, 20 matchs ; cumul possible First Touch, délai et gêne, à diagnostiquer au `L27`.
- **Critère d'arrêt** : `L27` mesure d'abord, en une série, la part de l'excès du porteur née pendant la réception (50 % ou plus et borne basse au-dessus de 30 % : correctif ; sous 30 % : aucun ; entre les deux : propriétaire) ; correctif retiré s'il ne réduit pas cet excès d'au moins moitié, par classe de distance, ou s'il sort des bandes ; seuils à confirmer par le propriétaire au lancement.
- **Niveau** : 3 (Fred).
- **Statut** : validée par le propriétaire le 23/12/2026 (réponse citée : « Avec le L27 (Recommandé) », contre « Avant la porte 2 »).

### DEC-248 — `L55c` : instant de prise de la tête (front, adversaire, sortie du rayon), tirage du timing et critères de lecture (Fred, niveau 3)
- **Date** : 23/12/2026 (avant le code)
- **Ticket** : `v2-realisme/L55c` (phase 2)
- **Question** : comment appliquer DEC-229 (« seul : au front ; disputé : premier ») et comment juger l'effet de Heading ?
- **Contexte** : sonde neutre, 3 matchs : marge sous 5 cm pour 10 contacts seuls sur 11 et 26 disputés sur 30 ; `duel_aerien.rival` compte un adversaire qui atteint le ballon après le premier, un petit collé à un grand l'aurait donc empêché d'attendre.
- **Recommandation de Fred** : prise à max(t1, min(front, premier instant d'un adversaire à son plafond nominal, gardien compris, sortie du rayon)) ; front jamais sous l'épaule ; ballon montant : premier instant ; un tirage par joueur et par vol, vidé au premier contact ; perte bornée par la détente ; plafond effectif commun à l'atteinte, au duel et à la marge ; gagnant à min(z du contact, son plafond effectif) ; mains du gardien et anticipations au plafond nominal ; marge portée par le double de la tête, lue par `tete.head_speed_mps` seul ; tir (`L56`) et dégagement (`L57`) inchangés.
- **Justification** : force continue selon l'avance réelle sur l'adversaire, sans constante nouvelle ; aucun joueur ne connaît l'erreur de timing d'un autre.
- **Alternatives rejetées** : marge nulle dès qu'un adversaire est à 1 m ; classement binaire ; plafond effectif du rival ; attente limitée au pas.
- **Risques** : cumul de Heading (hauteur, force, précision : gagner le duel et viser à ± 3°, environ × 3,2 à 99 contre 11, × 1,5 à 75 contre 45, calcul à la main) ; point d'attaque nominal trop haut pour frapper du front ; glissement des remises vers le tir et le dégagement ; σ_t, M_cou, F0 sans source.
- **Critère d'arrêt** : A1 à A6 de la fiche (100 matchs PC, graines 0 à 99) ; échec : propriétaire, pas de seconde version.
- **Précision du critère A5 (23/12/2026, Fred niveau 2, après un essai de 6 matchs, avant la série)** : seul compte le ballon perdu par l'attente elle-même (ni geste choisi, ni duel, ni faute, ni touche d'un autre) ; A5b ajouté (laisser-descendre jamais retouchés, pas de hausse hors bande) ; lecture d'origine à l'essai 5,1 % (6 sur 118), rapportée à côté.
- **Décision du propriétaire (23/12/2026)** : « Oui, selon son avance (Recommandé) » (attente face à un adversaire plus bas) ; « Oui, sur le cou (Recommandé) » (critère des 45 % lu sur la vitesse du cou, en moyenne sur les marges de 0 à 5 cm).
- **Statut** : validée par le propriétaire (citations ci-dessus) pour ces deux points ; le reste de niveau 1 ou 2.

### DEC-249 — `L57` : découpage en trois, ballon laissé descendre seulement si possible, direction du dégagement non corrigée faute de cause (Fred, niveau 3)
- **Date** : 23/12/2026 (avant le code)
- **Ticket** : `v2-realisme/L57` (phase 2), découpé en `L57a`, `L57b`, `L57c`
- **Question** : quel modèle, sans rustine, pour le dégagement, les seconds ballons et le ballon laissé descendre ?
- **Contexte** : base de 100 matchs, PC (`L57-base-100.log`), et 60 matchs StatsBomb, Ligue 1 2015/16 (`L57-reel-60.log`) : dégagement de la tête parti de l'axe et resté dans l'axe 98,7 % contre 39,5 %, premier toucher à 29,7 m contre 17,1 m, départ du sol à la vitesse d'une passe au pied ; second ballon au gagnant du duel 72,0 % contre 45,0 % ; ballon laissé descendre repris 51,4 %.
- **Décision** : `L57a` (local) : laisser descendre n'est offert que si le ballon arrive à la poitrine avant de sortir de la portée. `L57b` (systémique) : exécution de la tête (vitesse totale du choc, 45°, hauteur du contact, écart selon Heading seul) et contre au départ du pied (`launch_blocked`). `L57c` : seconds ballons, mesure seule d'abord.
- **Direction (M2 et M4)** : la grille de danger ne sort pas de l'axe (angle médian 10°, 17 % à plus de 30° contre 67,5 % au réel) ; chance de garder selon les temps d'arrivée non discriminante (31,0 ; 30,8 ; 15,7 %) ; prix de la perte remplacé par l'xG réel à 10 s : tête 37 % et 1,4 m, pied 6 % et - 2,7 m, règle écrite avant (40 % et 2 m) non tenue. Aucun éventail, aucun bonus latéral ; dette D-80.
- **Alternatives rejetées** : bonus vers l'extérieur (rustine) ; deuxième chasseur (essaim, DEC-213) ; Strength pour la distance (« 3. a) », 22/12/2026) ; lot unique ; touche à prix nul (77 % des dégagements au pied en touche).
- **Risques** : têtes plus courtes et encore dans l'axe au `L57b`, tirs adverses (témoin à 10 s) ; cumul de Heading.
- **Leçon** : une part d'arrivées dans l'axe ne juge pas un choix de direction, car elle dépend de la portée ; lire l'angle.
- **Critère d'arrêt** : contrats des fiches ; échec : propriétaire, pas de seconde version.
- **Niveau** : 3 (découpage, Heading seul, direction) ; 2 (condition du `L57a`, exécution) ; 1 (mesures).
- **Statut** : validée par le propriétaire le 23/12/2026 pour le découpage (« Découper en trois (Recommandé) ») et la précision (« Heading seul (Recommandé) ») ; `L57b` sans correction de la direction : validé par le propriétaire le 23/12/2026 (« lance l57b », en réponse à la question posée à la fin du `L57a`).

### DEC-250 — `L57b` : dégagement de la tête impossible vers l'avant (Fred, niveau 2)
- **Date** : 23/12/2026 (après la première série, avant la série qui fait foi)
- **Ticket** : `v2-realisme/L57b` (phase 2), anomalie A1 de l'expert (passage 1, `REJECTED`)
- **Question** : que fait le joueur quand la loi du choc ne peut pas envoyer le ballon vers l'avant ?
- **Contexte** : 18 dégagements de la tête sur 604 partaient à vitesse nulle (`L57b-nuls.log`) : `tete.header_max_speed_mps` rend 0 pour « direction impossible », lu comme une vitesse ; le plus souvent, le joueur court vers son but plus vite que le ballon. Vitesse non nulle la plus basse : 4,85 m/s.
- **Décision** : règle du `43i` étendue. Plafond nul : ni dégagement, ni remise vers ce coéquipier. Dégagement impossible : remise de dernier recours, sans limite de distance, dans les deux moitiés. Aucun geste possible : il ne touche pas le ballon ; un duel gagné reste gagné, ses joueurs retombent.
- **Alternatives rejetées** : ne pas toucher le ballon sans chercher de remise (s'écarte du `43i`) ; déviation vers la direction possible la plus proche (choix de direction, D-80) ; vitesse plancher (rustine).
- **Risques** : remises longues vers son but ; duel répété par la même paire.
- **Critère d'arrêt** : 0 départ de la tête à vitesse nulle, 0 duel répété sur un même vol, critères du `L57b` tenus (graines 100 à 199), batterie sans alerte confirmée, gardes dans la bande ; sinon, propriétaire.
- **Niveau** : 2
- **Résultat** : 0 départ nul sur 543 dégagements et 1 805 remises, 0 duel répété, critères du `L57b` tenus (100 matchs, graines 100 à 199, PC), alerte hors-jeu non confirmée et acceptée par le propriétaire (23/12/2026), gardes dans la bande.
- **Statut** : conditionnelle tenue (23/12/2026, à la clôture du `L57b`)

### DEC-251 — `L57c` : définitions et lectures de la mesure des seconds ballons (Fred, niveau 1)
- **Date** : 23/12/2026 (avant la série)
- **Ticket** : `v2-realisme/L57c` (phase 2)
- **Question** : le contrat permet-il de trancher entre réaction, placement et temps trop court ?
- **Contexte** : second ballon au gagnant du duel 74,0 % contre 45,0 % au réel ; durée médiane 1,3 s quand le gagnant récupère ; « arrivable » part des places au moment du duel, donc juge la réaction après le duel, pas le placement avant ; après une remise, le camp perdant ne poursuit pas le ballon, après un dégagement si.
- **Décision** : lieu du second ballon seul jugé contre 30 / 15 (seuils de DEC-249 inchangés), trajectoire entière en témoin ; 30 % ou plus : réaction ou course ; 15 % ou moins : placement avant le duel si le camp gagnant (sans gagnant ni toucheur) est démontré plus souvent arrivable, sinon placement non démontré et remise à diagnostiquer ; lecture par geste ; sonde validée à délai nul (90 % des vrais toucheurs du camp perdant). Partie 2 : ballons de son équipe, joueur non visé, tirs exclus ; 68 % gardé, et zone intermédiaire jusqu'à la base relue (95,2 % [91,6 ; 98,1]), ajoutée par Claude. Partie 3 : 50 / 25 gardés, 30 cas au moins, et adversaire plus souvent prévisible sur les ballons perdus que sur les autres.
- **Alternatives rejetées** : trajectoire entière contre 30 / 15 (part gonflée) ; validation avec délai (le moteur fait partir le chasseur sans délai) ; part prévisible sans les ballons non perdus (ne montre pas une cause).
- **Risques** : lieu connu dès le duel (borne haute) ; lieu choisi parce qu'un gagnant y était (lu par la symétrie) ; environ 40 cas en partie 3.
- **Critère d'arrêt** : une série de 100 matchs, graines 0 à 99 ; intervalle contenant un seuil de la partie 1, zones opposées selon le geste, ou lecture sensible à un pas : propriétaire ; aucune seconde définition après lecture.
- **Niveau** : 1 (mesure) ; tout correctif ou clôture en dette : 3.
- **Résultat** : sonde validée (100 %) ; partie 1 entre les seuils, remise et dégagement opposés ; partie 2, perte partielle ; partie 3 non lue (29 cas) ; suite : DEC-252.
- **Statut** : autorisée (N1), appliquée le 23/12/2026

### DEC-252 — `L57c` : seconds ballons clos sans correction, remise de la tête disputée trop sûre (Fred, niveau 3)
- **Date** : 23/12/2026 (après la série)
- **Ticket** : `v2-realisme/L57c` (phase 2)
- **Question** : corriger la course ou le placement du camp perdant, ou clore en dette ?
- **Contexte** : 100 matchs, PC, graines 0 à 99 (`L57c-lecture.log`) ; second ballon au gagnant 71,1 % contre 45,0 % au réel ; camp perdant arrivable 18,6 % [16,3 ; 20,7], après une remise 9,5 %, après un dégagement 70,6 % ; camp gagnant hors toucheur moins perdant - 3,4 points [- 5,5 ; - 1,3] ; au gagnant après une remise 89,5 % contre 49,6 %, après un dégagement 35,8 % contre 47,6 %.
- **Décision** : clore sans code ; aucun modèle de placement ni de poursuite ; dette D-81 (remise de la tête disputée presque toujours réussie), porteur `L56`, relue à la porte 2 (`L54`) sans régler la défense dessus ; D-78 gardée ouverte (perte partielle, 95,2 → 76,9 %, environ 0,3 ballon par match ; partie 3 non lue, 29 cas), relue à la porte 2 ; écart du dégagement noté dans D-80 ; aucun ticket créé (DEC-108).
- **Hypothèse de D-81** (non prouvée) : la remise de la tête part avec les écarts d'une passe au pied, `tete.S_REF` ramenant sa difficulté médiane à 1 ; concurrentes : le choix du coéquipier le plus libre ; des adversaires trop loin des cibles avant le duel (8,96 m contre 4,97 m ; réserve A1 de l'expert, acceptée par le propriétaire le 23/12/2026 : « Accepter A1 (Recommandé) »), à écarter avant tout correctif.
- **Alternatives rejetées** : gêne supplémentaire de l'adversaire battu (pression et déséquilibre déjà comptés dans `possession.pass_error_sigmas`, double comptage) ; meilleure poursuite du camp perdant (le dégagement est déjà moins gardé qu'au réel) ; `L58` comme porteur (après la calibration) ; correctif de D-78 (gain non démontré).
- **Risques** : porte 2 lue avec environ 4 ballons par match rendus trop facilement au gagnant du duel ; placement avant le duel non innocenté ; « passe » de StatsBomb plus large que la remise du moteur.
- **Critère d'arrêt** : au `L56`, première étape sans série : passes de la tête réelles disputées contre non disputées, par longueur, seuils écrits avant ; cause non séparée : propriétaire, aucun correctif ; 49,6 % n'est jamais une cible.
- **Niveau** : 3
- **Statut** : validée par le propriétaire le 23/12/2026 (« Avec le L56 (Recommandé) » pour D-81, « Garder en dette (Recommandé) » pour D-78)

### DEC-253 — `L54` : découpage, contrat de la porte 2 et rang du `L164c` (Fred, niveau 3 ; propriétaire)
- **Date** : 23/12/2026 (avant toute série de la porte)
- **Ticket** : `v2-realisme/L54`, puis `L54a` (phase 2)
- **Question** : quel découpage, quel contrat, et que faire du `L164c`, lot de la phase 2 (DEC-207) resté sans fiche ?
- **Décision** : `L54a` (porte), `L54b` (`10j` et `41`), `L54c` (`40`), phase 3 après les trois ; `L164c` en phase 3 juste avant le `L187`, par dérogation valable pour ce seul ticket, la porte 3 relisant les lignes de défense ; 28 tests contre le candidat de la porte 1 (`236986c`), exceptions 9, 13 et 15 contre `L188-apres-100.json` avec cumul en information (dette D-82 créée, dette n° 17 étendue) ; ligne 18, alignement de la dernière ligne ; règle 4 sur 200 graines : baisse démontrée exigée pour les tirs et les face-à-face, écart moyen sous 0 pour les buts.
- **Justification** : estimation de 4 h 45 sans la porte ; baisses des lignes 9 et 15 attribuées à la lecture des passes devenue juste (DEC-214) ; une vraie baisse des buts de 8 % serait manquée près d'une fois sur deux sur 200 matchs.
- **Alternatives rejetées** : `L164c` avant la porte (règle 1) ; phase 3 dès la porte verte ; lignes 9 et 15 contre la porte 1 (rouge mécanique sur une cause connue) ; preuve exigée pour les trois témoins.
- **Risques** : la porte juge une défense que le `L164c` modifiera ; banc du candidat déjà lu en partie, rejeu compris ; ligne 18 sans repère réel.
- **Critères d'arrêt** : rouge confirmé, DC ou retournements au-delà de + 5 % contre `236986c`, témoin manqué : propriétaire.
- **Niveau** : 3 (Fred). **Statut** : validée par le propriétaire le 23/12/2026 : « En phase 3, avec le L187 (Recommandé) », « Trois, phase 3 après les trois (Recommandé) », « Les accepter en dettes visibles (Recommandé) », « Preuve pour tirs et face-à-face (Recommandé) », puis « Valider le contrat (Recommandé) ».

### DEC-254 — `L54a` : deux rouges de la porte 2, une cause principale commune, correctif `L195` (Fred, niveau 3 ; propriétaire)
- **Date** : 23/12/2026 (après le rejeu)
- **Ticket** : `v2-realisme/L54a` (phase 2)
- **Question** : accepter en dette les lignes 2 (allers-retours de rôle) et 6 (coulissement), ou corriger avant la porte ?
- **Contexte** : rouges confirmés sur 200 graines (+ 25,1 % ; − 5,7 %) ; hypothèse de Claude (va-et-vient ancien démasqué par le `L164b`) contredite par Fred sur les relevés (suivis repris après 0,1 s : 90 → 363 par match au `L164b`, durées longues inchangées) ; essai M1, seuils écrits avant : `meeting_point` seul remis à son ancienne loi, ligne 2 à 2,512 (seuil 2,68), ligne 6 à 0,2665 (environ 78 % de l'écart rendu ; reste − 1,3 % [− 2,4 ; − 0,3], non expliqué ; sur cette ligne, l'effet apparaît surtout au `L188`, − 3,7 %, contre − 1,8 % au `L164b`).
- **Décision** : défaut né au `L164b`, dans `anticipation.meeting_point` ; ticket `L195` (phase 2, systémique) avant la porte ; la porte 2 s'arrête, rouge, et se rejoue sur le nouveau moteur. K1, D-50 et les dettes de niveau 3 se décident à ce moment-là ; aucun recalage de la table avant.
- **Alternatives rejetées** : dette immédiate (étendre la n° 21 et D-09) ; retour du `L164b` (sa lecture des passes est juste) ; ancienne loi de `meeting_point` (vitesse de pointe immédiate) ; marge ou durée minimale de rôle (rustine).
- **Risques** : effet du correctif non mesuré ; les références `L188` contiennent le défaut ; une série de porte de plus.
- **Critère d'arrêt** : celui du `L195` (une seule série, un critère manqué : propriétaire).
- **Niveau** : 3 (essai M1 : 1). **Statut** : validée par le propriétaire le 23/12/2026 : « Créer le ticket, arrêter là » ; le `L195` n'est pas lancé.

### DEC-255 — `L54a` : paire Anticipation + Pace déclarée pour « se replacer » (Fred, niveau 3 ; propriétaire)
- **Date** : 23/12/2026
- **Ticket** : `v2-realisme/L54a` (phase 2)
- **Question** : le contrôle complet « attribut 99 contre 11 » signale Anticipation + Pace sur la place d'un défenseur (graine 24, instant 14) : double comptage ou deux règles ?
- **Contexte** : Pace agit par la hauteur de la ligne (défenseur le plus lent ; même effet avec le Pace d'un partenaire, 3,08 m), Anticipation par la couverture de la profondeur (`10c`, 3,00 m) ; les deux reculs s'additionnent contre la même menace, le ballon dans le dos ; le joueur reste 3 m derrière ses partenaires.
- **Décision** : déclarer la paire dans la carte, pour « se replacer » seulement, avec une scène dédiée (DEC-037) ; aucun code moteur ; cumul relevé au `L54b`.
- **Alternatives rejetées** : retirer l'un des deux effets ; laisser le contrôle rouge.
- **Risques** : défenseur un peu trop bas, espace devant lui ; 3 m et 30 m sans repère réel.
- **Critère d'arrêt** : la paire sur une autre action ou une autre grandeur échoue encore au contrôle.
- **Niveau** : 3. **Statut** : validée par le propriétaire le 23/12/2026 : « Garder les deux (Recommandé) ».

### DEC-256 — Priorité à la qualité du rendu, règle des trois tickets, dérive cumulée bloquante dès la porte 3 (propriétaire)
- **Date** : 24/12/2026
- **Ticket** : `projet/audit-methode-24-12-2026` (audit de la méthode du 23/12/2026 ; aucun fichier de `v2engine/`)
- **Question** : comment empêcher qu'une suite de petites baisses acceptées une par une dégrade le moteur, sans fixer d'objectif de débit ?
- **Contexte** : la bande de garde compare chaque lot au précédent ; les pressings suivis d'une récupération sont ainsi passés de 0,2075 (porte 1) à 0,1674 (porte 2), − 19,3 %, sans lot rouge. Au moment du GO, la porte 2 était commitée (`4427971d`) mais **rouge et arrêtée** (DEC-254), pas verte : la session a appliqué les huit points parce qu'aucun ne touche au moteur, et l'a dit au propriétaire.
- **Décision** : (1) qualité du rendu et fidélité aux attributs FM d'abord ; ni plafond de temps, ni objectif de débit. (2) Après trois tickets de suite sans code gardé sur une même question : cause nommée, ou dette avec porteur et rendez-vous ; pas de quatrième. (3) Dès la porte 3, dérive cumulée **bloquante** : 12 lignes de la batterie, bande existante max(± 5 %, ± 1,96·SE appariée), contre une référence fixe, la porte 1 (`236986c`, `L142-cand-banc-100.json`, rejeu `L142-cand-banc-g100-199.json`) ; sortie de bande dans le sens de la dégradation, confirmée sur les graines 100 à 199 : porte bloquée. (4) La référence ne se déplace que si la mesure a changé de contenu ou si la cause est prouvée, par décision **datée avant la série** ; premier déplacement : ballons libres et courses rapides (parts et DC, MDC), référence `L188-apres-100.json` (DEC-214, DEC-215), **provisoire** : ces séries contiennent le défaut de `meeting_point` (DEC-254), la référence est redécidée après le `L195`, avant la série de la porte 3 (réserve A1 de l'expert, 24/12/2026).
- **Justification** : une référence qui suit le moteur ne voit pas une dérive lente ; la bande existante évite un seuil nouveau sans source.
- **Alternatives rejetées** : 10 % fixe (sans source) ; plafond de 50 % du temps sans code ; objectif de débit ; accepter la dérive en dette à chaque porte.
- **Risques** : une vraie amélioration lue comme une dérive ; la date avant la série oblige à le dire avant de voir le chiffre.
- **Critère d'arrêt** : deux déplacements de référence demandés après avoir vu une série : la règle est revue avec le propriétaire.
- **Niveau** : propriétaire. **Statut** : validée par le propriétaire : « validé sur les huit points, une fois la porte 2 clôturée et commitée » (propriétaire, 23/12/2026), puis « La porte 2 est clôturée tu peux y aller » (23/12/2026). Caractère provisoire de la référence `L188` : « Provisoire (Recommandé) » (propriétaire, 24/12/2026).

### DEC-257 — `ATT-02`, lecture unique de la fidélité aux attributs ; fidélité bloquante aux portes 3 et 4 ; D-82 au `L187` (propriétaire)
- **Date** : 24/12/2026
- **Ticket** : `projet/audit-methode-24-12-2026` (audit de la méthode du 23/12/2026 ; aucun fichier de `v2engine/`)
- **Question** : qui porte les attributs qui ne se voient pas, et à quel moment cela bloque-t-il ?
- **Contexte** : 34 attributs branchés, 16 mesurés entre 20 et 80, 7 entre 60 et 85 dont 3 visibles (Aggression, Tackling, Decisions), 2 à effet faible, 2 sans assez de matchs (`docs/ATTRIBUTS_VISIBLES.md`) ; D-25, D-27 et D-28 sans porteur ferme ; D-28 portée par un visionnage retiré.
- **Décision** : (1) `methode/ATT-02` porte seul la **lecture** de D-25, D-27 et D-28 : un tableau attribut / effet visible / mesure entre 60 et 85 / cause (mesure absente, trop peu de matchs, saturation, mauvais branchement) / lot correcteur. La **correction** reste au lot qui touche l'attribut : First Touch `L27`, Long Shots `L32`, Vision et Decisions `L157` (D-26 y reste). Passing (sans porteur avant la calibration), Marking et Positioning doivent recevoir un porteur, sinon `ATT-02` est refusé. (2) `ATT-02` est terminé avant la phase 3 (**modifié par DEC-280, 25/12/2026** : sauf `ATT-02c`). (3) **Porte 3** : rouge si un attribut de défense ou de gardien n'a pas d'effet établi dans le bon sens entre 60 et 85, ou si un attribut déjà visible ne l'est plus (seuil de 15 % inchangé). Deux précisions du propriétaire du 24/12/2026 (réserves de l'expert) : pour les trois **tendances** (Rushing Out, Eccentricity, Aggression), un effet visible suffit, sans « bon sens » ; un attribut **non tranché faute de matchs** n'est pas rouge d'office : scène fixe ou 100 autres matchs, puis le propriétaire tranche ; une absence d'effet démontrée reste rouge. **Porte 4** : même critère pour l'attaque. (4) D-82 : porteur `L187`, rendez-vous bloquant à la porte 3, référence porte 1 sans exception ; repère réel à tirer de StatsBomb avant la porte 3 si les définitions concordent.
- **Justification** : une mesure ne corrige rien et un porteur qui ne touche pas l'attribut non plus ; une lecture « pour information » n'oblige personne.
- **Alternatives rejetées** : quatre dettes séparées ; `L54c` comme porteur (sous-lot de porte, DEC-140) ; exiger l'attaque dès la porte 3 (rouge d'office, `L27`, `L32` et `L157` viennent après).
- **Risques** : gestes rares du gardien impossibles à trancher ; cause commune à plusieurs attributs (un seul lot correcteur serait alors proposé).
- **Critère d'arrêt** : un attribut classé « cause inconnue » à la fin d'`ATT-02` : retour au propriétaire, la phase 3 attend.
- **Niveau** : propriétaire. **Statut** : validée par le propriétaire : « validé sur les huit points, une fois la porte 2 clôturée et commitée » (propriétaire, 23/12/2026), puis « La porte 2 est clôturée tu peux y aller » (23/12/2026). Précisions : « Effet visible suffit (Recommandé) » et « Remesurer, puis tu tranches (Recommandé) » (propriétaire, 24/12/2026).

### DEC-258 — Tableau de bord d'effet écran : quatre indicateurs et une information (propriétaire)
- **Date** : 24/12/2026
- **Ticket** : `projet/audit-methode-24-12-2026` (audit de la méthode du 23/12/2026 ; aucun fichier de `v2engine/`)
- **Question** : comment savoir ce qu'un lot change à l'écran, sans visionnage régulier du propriétaire ?
- **Contexte** : le propriétaire ne peut pas regarder les matchs régulièrement et doute de la fiabilité de l'exercice ; quatre instruments ont déjà été démentis après coup (DEC-182 à DEC-187).
- **Décision** : lot `methode/ECRAN-01`, construit **avant le prochain lot systémique** (`L195`) : (1) course inutile après une passe ; (2) porteur orienté ou dévié par son adversaire ; (3) attaquant laissé seul (distance, puis réception libre suivie d'un tir) ; (4) hésitation, allers-retours en 2 s sur la trajectoire affichée. Information : « délai de réaction (moteur) », comptée comme effet écran seulement si le retard se voit aussi dans la trajectoire affichée. Lu à chaque lot systémique et à chaque porte. Chaque sonde retrouve d'abord un défaut connu sur l'ancien moteur et passe des cas relus à la main (DEC-185). Extraits de 12 s en aveugle seulement si deux indicateurs se contredisent.
- **Justification** : mesurer ce que l'œil verrait, avec des sondes déjà écrites et des défauts connus pour les contrôler.
- **Alternatives rejetées** : visionnage à chaque porte ; temps de réaction présenté comme une mesure d'écran (l'image avance par 0,5 s).
- **Risques** : un défaut évident à l'écran n'entre dans aucun des quatre indicateurs.
- **Critère d'arrêt** : une sonde qui ne retrouve pas son défaut connu : elle sort du tableau et le propriétaire est informé.
- **Niveau** : propriétaire. **Statut** : validée par le propriétaire : « validé sur les huit points, une fois la porte 2 clôturée et commitée » (propriétaire, 23/12/2026), puis « La porte 2 est clôturée tu peux y aller » (23/12/2026).
- **Suite** (24/12/2026, `ECRAN-01`) : critère d'arrêt appliqué. Gardés : (1) et (3). Sortis, défaut connu non retrouvé : (2) et (4), dette D-84. L'information (délai de réaction) est sortie pour une autre raison : 0,37 s, hors de la fourchette écrite de 0,4 à 1,0 s ; hors de D-84.

### DEC-259 — Visionnages `VIS-02` à `VIS-06` retirés ; `VIS-07` remplacé comme porte dure (remplace DEC-110) (propriétaire)
- **Date** : 24/12/2026
- **Ticket** : `projet/audit-methode-24-12-2026` (audit de la méthode du 23/12/2026 ; aucun fichier de `v2engine/`)
- **Question** : que devient la porte dure finale si les visionnages disparaissent ?
- **Contexte** : cadence de DEC-093 jamais tenue (`VIS-02` dû depuis la porte 1) ; `VIS-07` était le seul contrôle visuel final.
- **Décision** : `VIS-02` à `VIS-06` retirés. `VIS-07` garde son nom et devient : « La calibration (`L82`) n'est déclarée verte que si : (a) chaque indicateur validé du tableau de bord d'effet écran est dans l'intervalle des matchs réels quand un repère comparable existe, et sinon non dégradé contre l'instantané de la porte D, sur les graines 0 à 99 puis 100 à 199 ; (b) chacune des neuf catégories de la grille de visionnage a au moins une mesure, ou porte la mention « non couverte » acceptée par le propriétaire ; (c) une séance en aveugle de 16 paires d'extraits de 12 s, moteur calibré contre porte D, tirées au sort, plus 4 paires répétées, ne désigne pas le moteur calibré comme moins crédible 12 fois ou plus sur 16. Lecteur : le propriétaire ou une personne qu'il désigne. Séance nulle si 2 répétitions sur 4 se contredisent : elle est refaite. Un seul point manqué bloque la clôture. Remplace DEC-110. Après deux séances nulles, il n'y en a pas de troisième. Le contrôle visuel est déclaré non concluant et le propriétaire tranche par écrit : accepter la calibration sur (a) et (b), avec cette réserve inscrite en dette, ou la refuser en nommant le défaut. » `RESERVE-VIS` (25 h, sur GO) n'est plus alimentée que par `VIS-07`.
- **Justification** : deux matchs entiers signés ne se reproduisent pas ; 12 sur 16 est la limite d'un tirage à pile ou face à moins de 5 %.
- **Alternatives rejetées** : supprimer `VIS-07` sans remplaçant ; visionnage obligatoire à chaque porte.
- **Risques** : cette porte prouve la proximité au réel sur ce qui est mesuré et l'absence de dégradation visible, pas que le match « passe l'œil d'un connaisseur ».
- **Critère d'arrêt** : deux séances nulles : décision écrite du propriétaire.
- **Niveau** : propriétaire. **Statut** : validée par le propriétaire : « validé sur les huit points, une fois la porte 2 clôturée et commitée » (propriétaire, 23/12/2026), puis « La porte 2 est clôturée tu peux y aller » (23/12/2026).

### DEC-260 — Agents : revue selon le contenu du ticket, script de forme, contrôleur de sonde, deux agents retirés (propriétaire)
- **Date** : 24/12/2026
- **Ticket** : `projet/audit-methode-24-12-2026` (audit de la méthode du 23/12/2026 ; aucun fichier de `v2engine/`)
- **Question** : quelles revues apportent encore quelque chose ?
- **Contexte** : du 13/12 au 23/12, le contrôle qualité a refusé 5 lots moteur sur 22, dont 4 pour de la pure forme ; `simulafoot-architect` et `simulafoot-reviewer` ne sont plus appelés.
- **Décision** : (1) `forme.py` contrôle la forme à chaque clôture ; un défaut donne `BLOQUÉ`. (2) Ticket avec code moteur ou dispositif de validation : expert, script et QC réduit aux cas limites du code et aux tests manquants ; QC retiré si, sur 10 lots moteur, il ne trouve aucun défaut confirmé que l'expert ou le script aurait manqué. (3) Autres tickets : expert et script ; **effectif seulement quand le propriétaire aura appliqué lui-même** `.scratch/expert-dispositif/verrou-revue-unique.patch`, le QC reste exigé d'ici là. (4) `simulafoot-test-advisor` devient contrôleur de sonde avant chaque série. (5) `simulafoot-architect` et `simulafoot-reviewer` retirés. (6) Fred écrit un contrat mais ne conclut plus dessus. (7) L'expert reçoit les seuls documents du ticket, sans résumé de la session.
- **Justification** : la forme se vérifie par script ; le jugement reste aux agents ; la session n'allège pas elle-même le verrou qui la contrôle.
- **Alternatives rejetées** : retirer le QC partout ; garder deux revues complètes partout.
- **Risques** : un défaut que seul le second avis aurait vu ; un script ne juge pas le sens d'une constante.
- **Critère d'arrêt** : compteur des 10 lots moteur tenu dans `docs/agents/validation-tickets.md`.
- **Niveau** : propriétaire. **Statut** : validée par le propriétaire : « validé sur les huit points, une fois la porte 2 clôturée et commitée » (propriétaire, 23/12/2026), puis « La porte 2 est clôturée tu peux y aller » (23/12/2026).

### DEC-261 — Calibration à blanc : la réponse avant la phase 5 (propriétaire)
- **Date** : 24/12/2026
- **Ticket** : `projet/audit-methode-24-12-2026` (audit de la méthode du 23/12/2026 ; aucun fichier de `v2engine/`)
- **Question** : peut-on seulement approcher 4,5 puis 2,7 buts par match avec les leviers existants, et les attributs restent-ils visibles ?
- **Contexte** : environ 6 buts par match (DEC-118) ; le premier contrôle prévu est le go/no-go de `L124`, en fin de phase 5.
- **Décision** : lot `methode/CAL-BLANC` (environ 3 h) : essais dans une copie jetable du moteur ; rien n'est gardé sauf la réponse écrite. Aucun réglage n'est repris dans `v2engine/`, aucun lot n'est jugé dessus avant `L80` (règle d'or).
- **Justification** : si aucun levier ne suffit, mieux vaut le savoir avant de construire la suite.
- **Alternatives rejetées** : attendre `L124` ; garder les réglages trouvés.
- **Risques** : un moteur encore changeant : la réponse vaut pour la faisabilité, pas pour les valeurs.
- **Critère d'arrêt** : 3 h dépassées ou 4,5 buts jamais approchés : réponse écrite « non atteint, levier manquant ».
- **Niveau** : propriétaire. **Statut** : validée par le propriétaire : « validé sur les huit points, une fois la porte 2 clôturée et commitée » (propriétaire, 23/12/2026), puis « La porte 2 est clôturée tu peux y aller » (23/12/2026).

### DEC-262 — `L195` : paire Anticipation + Teamwork déclarée pour « se replacer » (Fred, niveau 3 ; propriétaire)
- **Date** : 24/12/2026
- **Ticket** : `v2-realisme/L195` (phase 2)
- **Question** : le test « attribut 99 contre 11 » signale Anticipation + Teamwork sur la place d'un défenseur (graine de scène 2, instant 41) : double comptage ou deux règles ?
- **Contexte** : `L195-paire.log` : Anticipation par la couverture de la profondeur (`10c`, 3,00 m), Teamwork par le retard à suivre la ligne (3,88 m), effets indépendants ; le moteur d'avant le `L195` donne les mêmes cibles sur le même instant : le cumul n'est pas né au ticket.
- **Décision** : déclarer la paire dans la carte, pour « se replacer » par ce mécanisme, avec une scène dédiée (DEC-037) ; aucun code moteur ; le retard appliqué au recul de la ligne n'est pas validé par là (D-68) ; cumul à la montée relevé au `L54b`.
- **Alternatives rejetées** : dette sur l'un des deux effets ; test laissé rouge.
- **Risques** : à la montée, un défenseur attentif mais peu collectif cumule 3 m et son retard du même côté, et peut couvrir un attaquant hors-jeu (non mesuré).
- **Critère d'arrêt** : paire sur une action non déclarée ; effet d'un attribut qui dépend de l'autre au rejeu ; scène qui garde la paire quand l'un des deux est neutralisé ; contrôle complet (graines 0 à 31) non vert.
- **Niveau** : 3. **Statut** : validée par le propriétaire le 24/12/2026 : « Garder les deux (Recommandé) ».

### DEC-263 — `L195` : correctif gardé malgré la ligne 6 manquée, coulissement en dette D-09 (Fred, niveau 3 ; propriétaire)
- **Date** : 24/12/2026 (après la série)
- **Ticket** : `v2-realisme/L195` (phase 2)
- **Question** : tous les critères tenus sauf le coulissement (ligne 6, 0,2538 pour 0,2575) : garder, diagnostiquer avant de clore, ou retirer ?
- **Contexte** : ligne 2 3,218 → 2,552, suivis repris après 0,1 s 378,8 → 72,6 par match ; ligne 6 0,2554 → 0,2538, porte 1 0,2711 ; trois alertes de batterie non confirmées sur les graines 100 à 199 ; témoins de la règle 4 tenus sur 200 graines. La prémisse de DEC-254 (une cause commune aux deux rouges) est démentie pour la ligne 6 : le saut supprimé, elle ne bouge pas.
- **Décision** : garder le correctif, critère inscrit **manqué** ; D-09 étendue, porteur `L54b`, rendez-vous porte 3 ; pas de seconde version. La porte 2 ne se rejoue pas sans une décision datée du propriétaire sur la ligne 6 (rouge presque certain) ; elle n'est pas prise ici.
- **Alternatives rejetées** : diagnostic avant de clore (`L125` : non attribuable) ; retrait (le va-et-vient revient sans rendre le coulissement).
- **Risques** : un vrai retard de l'équipe côté faible entre en phase 3 (− 0,0067 [− 0,0090 ; − 0,0043], **né au `L195`** ; réserve A1 de l'expert, propriétaire : « Accepter A1 (Recommandé) ») ; petite hausse des tirs probable (+ 3,6 % sur 200 graines, sous la bande).
- **Leçon** : un essai qui remet l'ancienne loi dit où naît l'écart, pas quel défaut de cette loi le cause ; chaque ligne visée se vérifie à part.
- **Critère d'arrêt** : ligne 2 au-dessus de 2,68 au rejeu de la porte, ou témoin manqué : propriétaire.
- **Niveau** : 3. **Statut** : validée par le propriétaire le 24/12/2026 : « Garder, retard en dette (Recommandé) ».

### DEC-264 — Porte 2 rejouée : coulissement (ligne 6) mesuré sans bloquer (Fred, niveau 3 ; propriétaire)
- **Date** : 24/12/2026 (avant la série du rejeu)
- **Ticket** : `v2-realisme/L54a` (phase 2)
- **Question** : la ligne 6, à 0,2538 après le `L195` (− 6,4 % de la porte 1, bande ± 5 %), doit-elle bloquer la porte 2 ?
- **Décision** : non ; lecture seule, hors de la famille testée (27 tests), écart contre `236986c` rapporté. Le `L195` ne devient pas sa référence. Les autres lignes gardent leurs seuils.
- **Alternative rejetée** : ligne bloquante, phase 3 en attente d'une cause que le `L125` n'a pas établie.
- **Risques** : une équipe un peu lente à coulisser entre dans la phase du gardien.
- **Critère d'arrêt** : D-09 mesurée au `L54b`, relue à la porte 3 ; exception valable pour ce seul rejeu.
- **Niveau** : 3. **Statut** : validée par le propriétaire le 24/12/2026 : « Oui, sans bloquer ».

### DEC-265 — `L54a` : décisions de niveau 3 de la porte 2 rejouée (Fred, niveau 3 ; propriétaire)
- **Date** : 24/12/2026 (après le tableau, avant le verdict de la porte)
- **Ticket** : `v2-realisme/L54a` (phase 2)
- **Question** : que deviennent K1 et D-50, le pressing (DEC-200), les grappes (D-49) et les dettes relues à la porte 2 ?
- **Contexte** : moteur du `L195` ; 27 lignes vertes, aucune alerte ; K1 non tenue (− 3,60 points, 7 tranches, deux séries) ; temps en grappe 7,95 → 7,61 % depuis le `L23c`, mais 6,59 → 7,61 % au `L195`, non mesuré à sa clôture (réel 0,56 à 1,30 %).
- **Décision** : (1) table du risque de passe recalée une seule fois, après `L164c` et `L187`, avant la série de la porte 3 ; D-50 fondue avec K1 ; valeurs soumises au propriétaire avant le code. (2) Pressing actuel gardé : D-35, D-36, D-37 acceptées, D-34 et D-38 suivent ; `L174` gardé ; D-82 reste bloquante à la porte 3. (3) D-49 : `L187` (presseur, couvreur, duel), `L149` (marquage), `L27` (attaque) ; rendez-vous porte 3. (4) D-47, D-68 acceptées ; D-23 acceptée jusqu'après la calibration, rouverte si `ATT-02` la met en cause ; D-22 `L164c` ; D-46 `L187` ; D-56, D-66 `L24` ; D-57, D-59, D-73, D-74 lues au `L54b` ; D-61, D-80 un lot « dégagement » en phase 4 ; D-75 `L27` ; D-78 `L56`. (5) `CHASE_RADIUS_M` au registre, `inconnu`, avec D-17 ; tolérance de calcul permise seulement si un test prouve un résultat identique au calcul exact.
- **Avis de Fred retirés ou corrigés** : D-49 « déjà tranchée », D-50 dette distincte, D-25 et D-27 au `L54c` (`ATT-02` les porte, DEC-257), rendez-vous sans porteur, D-68 « garder ».
- **Alternatives rejetées** : recaler tout de suite (à refaire après deux lots) ; monter la ligne (aucun repère réel) ; diagnostic des grappes avant la phase 3 (aucune hypothèse actionnable) ; tout au `L149` (16 % des joueurs en trop).
- **Risques** : passeurs un peu trop prudents et paquets autour du ballon visibles pendant la phase 3 ; `L187` et `L54b` chargés.
- **Critère d'arrêt** : K1 au plus 1 tranche et 1 point après le recalage, sur d'autres graines que l'ajustement ; grappes au-dessus de 7,99 % à la porte 3, confirmées sur les graines 100 à 199 ; couverture du presseur hors de sa bande, ou D-82 non remontée : propriétaire.
- **Niveau** : 3. **Statut** : validée par le propriétaire le 24/12/2026 : « Fin de phase 3 (Recommandé) », « Garder (Recommandé) », « L187, puis porte 3 (Recommandé) », « Tout valider (Recommandé) ».

### DEC-266 — `L54a` : ligne Off the Ball + Pace retirée des paires déclarées, DEC-077 rectifiée, dette D-85 sur la sonde du contrôle (Fred, niveau 3 ; propriétaire)
- **Date** : 24/12/2026 (après le premier contrôle complet, rouge, et avant le verdict de la porte)
- **Ticket** : `v2-realisme/L54a` (phase 2)
- **Question** : que faire de la ligne Off the Ball + Pace (« se démarquer », `think.cible`), qu'aucun cas des graines 0 à 31 n'emploie et qu'aucune scène honnête ne montre ?
- **Contexte** : tirages attribués à chaque joueur, 200 jeux (`L54a2-pace-tirages.log`) : Pace change la cible 0 fois dans les trois cas connus, dont celui du `L163` ; Off the Ball 182, 197 et 191 fois ; témoin positif (Anticipation + Pace) 200 sur 200. Sur 1 000 graines (`L54a2-recherche-paires.log`) : 2 cas conditionnels, sonde sans conclusion. L'appel ne lit pas les rôles défensifs ; ceux-ci changent le nombre de tirages pris dans le flux « placement » (`bloc.placement_error`), que `off_ball.depth_run` lit ensuite.
- **Décision** : ligne retirée de la carte, note datée ; DEC-077 rectifiée sur ce point (sa trace s'arrêtait aux affectations). Dette D-85 sur la sonde de DEC-067, porteur `methode/ATT-02`, rendez-vous à sa clôture, avant la phase 3. Aucun code moteur, aucun seuil de porte changé, aucune graine changée.
- **Alternatives rejetées** : scène dédiée (elle montrerait un décalage de tirages) ; retrait sans dette (d'autres lignes peuvent tenir par le même biais, nombre non mesuré).
- **Risques** : retour de la paire en faux « non déclaré » (au plus environ 9 % par contrôle, moteur inchangé) ; chemin possible jamais observé (latéral ou piston qui appelle avant d'avoir perçu la récupération, `bloc.py:639` et `bloc.py:780`) ; effet sur plusieurs pas non mesuré.
- **Critère d'arrêt** : contrôle complet (graines 0 à 31) non vert après le retrait ; paire revenue ; autre ligne déclarée qui ne tient que par le biais : propriétaire.
- **Niveau** : 3. **Statut** : validée par le propriétaire le 24/12/2026 : « Retirer (Recommandé) ».

### DEC-267 — `L54b` : découpage et contrat de mesure du rapport défensif (Fred, niveau 3 ; propriétaire)
- **Date** : 24/12/2026 (avant toute mesure du moteur)
- **Ticket** : `v2-realisme/L54b`, puis `L54b1` et `L54b2` (phase 2)
- **Question** : quel découpage et quelles définitions pour le rapport défensif et les six dettes ajoutées à la porte 2 ?
- **Contexte** : estimation de 4 h 45 ; repères réels lus d'abord (20 matchs SkillCorner, 2 Metrica, 1 517 StatsBomb), trois défauts signalés par Fred et corrigés avant la série (positions estimées, lieu des pertes, buts contre son camp).
- **Décision** : `L54b1`, ce qui se compare au réel (rapport du `10j` et du `41`, D-57, D-59, D-74) ; `L54b2`, mécanismes (D-09, D-84 (b), D-73, cumuls de DEC-255 et DEC-262, part « gardé en jeu par son marqueur ») ; seuils de lecture de la fiche `L54b1` ; trois issues autour de ± 20 % ; D-84 (b) validée sur une scène vue à l'écran (`L131`), pas sur un écart de moyennes ; D-09 par la variation du retard, avec un repère réel.
- **Alternatives rejetées** : un seul ticket ; rapport d'un côté et toutes les dettes de l'autre ; verdict à deux issues, qui confond accord et manque de données.
- **Risques** : biais de caméra du suivi réel ; championnats et saisons différents du moteur ; puissance faible sur D-09 ; 20 % sans source.
- **Critère d'arrêt** : définition inapplicable au réel, ou moins de 30 cas : pas de lecture ; dette sans lecture valide : propriétaire.
- **Niveau** : 3. **Statut** : validée par le propriétaire le 24/12/2026 : « Deux tickets (Recommandé) », « Valider les seuils (Recommandé) ».

### DEC-268 — Suites du `L54b1` : hauteur de la ligne près du but avant la phase gardien (Fred, niveau 3 ; propriétaire)
- **Date** : 24/12/2026 (après la série)
- **Ticket** : `v2-realisme/L54b1` (phase 2)
- **Question** : quels écarts du rapport défensif se corrigent avant la phase gardien, lesquels deviennent des dettes ?
- **Contexte** : ballon à 30-35 m, ligne à 29,5 m contre 21,1 au réel (place demandée 27,9) ; au milieu (50 à 70 m), la place demandée est presque juste, les joueurs restent environ 4 m trop haut ; lecture non déclarée, une source. `CAL-BLANC` (ligne à 28 m partout, 20 matchs) : tirs en hausse, hors-jeu 2,5 ; `10m1` (recul à la perte) dégradé quatre fois.
- **Décision** : lot `L196` « hauteur de la ligne près du but » en fin de phase 2, avant `L54b2`, par dérogation valable pour ce seul lot : diagnostic sans code moteur (courbe réelle, part de la pression, seconde source Metrica, `sonde_hauteur_ligne.components` remis d'accord avec la borne du `L191`), puis un seul correctif ; valeurs et seuils soumis au propriétaire. Dettes : D-86 (axe vide rattaché, hypothèse testée), D-87 (alignement) et D-88 (trous), lues au `L54b2` ; D-89 (tir après une perte), `L150` ; D-57 et D-74 closes ; D-59 requalifiée, `L190` ; D-04 et D-39 complétées. Ordre : `L196`, `L54b2`, `L54c`, `ATT-02`, phase 3.
- **Justification** : le placement du gardien, les face-à-face et le recalage unique du risque de passe (DEC-265) dépendent de l'espace derrière la ligne.
- **Alternatives rejetées** : dans ou après la phase 3 ; pente changée sans diagnostic ; `LINE_HEIGHT_M` abaissée (fausse le milieu) ; marge fixe derrière le ballon (rustine, `L191`).
- **Risques** : tirs en hausse, hors-jeu en baisse, receveurs encore plus serrés ; phase 3 retardée ; D-57 et D-74 closes trop tôt (le rapport se rejoue à la porte 3).
- **Critère d'arrêt** (seuils proposés, à valider au lancement) : excès de hauteur sous 2 m en borne haute, dette close ; correctif : hauteur dans ± 20 % du réel à 25-40 m, axe vide divisé par deux, hors-jeu 3 à 5 par match, D-89 sans hausse, batterie et porte 2 sans dégradation confirmée ; sinon retrait et retour au propriétaire, sans seconde version.
- **Niveau** : 3. **Statut** : validée par le propriétaire le 24/12/2026 : « Avant le gardien (Recommandé) », « Valider le rangement (Recommandé) ».

### DEC-269 — `L196` : cause jugée par un essai à blanc, part du ballon 0,50 vers 0,63 (Fred, niveau 3 ; propriétaire)
- **Date** : 24/12/2026 (après un contrôle technique sur 18 matchs déjà vus, avant toute graine neuve)
- **Ticket** : `v2-realisme/L196` (phase 2)
- **Question** : comment établir que la règle de hauteur cause la ligne trop haute près du but, et que changer ?
- **Contexte** : écart 5,86 m [5,09 ; 6,61] à 25-40 m ; part de la règle 42 ou 56 % selon le dénominateur : critère retiré. Joueurs contre joueurs, ballon de 10 à 70 m : hauteur au centre égale (35,46 contre 35,13 m), part du ballon suivie 0,50 contre 0,63 [0,61 ; 0,66]. Au-delà de 75 m, les deux sources réelles se contredisent (+ 5,6 et - 6,3 m autour de la règle proposée à 90-95 m).
- **Décision** : essai à blanc à 0,63, graines 100 à 135 ; cause retenue si descente d'au moins 2 m (borne basse) et axe vide au plus 0,67 fois la base (borne haute) ; écartée si descente sous 1,3 m (borne haute) ou axe vide au-dessus de 0,67 (borne basse) ; sinon propriétaire. Correctif : `BLOCK_SHIFT[0]` 0,50 vers 0,63 seul, jugé sur les sept critères de la fiche. Remplace, dans DEC-268, « ± 20 % du réel » (rapporté sans décider) et « axe vide divisé par deux ».
- **Alternatives rejetées** : part comptable ; pression recalée (écart non établi) ; 35 m abaissés (niveau juste au centre) ; marge, zone ou compensation du retard (rustines).
- **Risques** : pente lue sur des joueurs, pas sur des consignes ; ligne plus haute ballon loin ; plafonds qui absorbent la baisse ; seuils écrits après avoir vu 18 matchs ; D-86 réduite, non close (environ 3,5 m restants, D-77 et `L54b2`).
- **Critère d'arrêt** : essai ou un critère du correctif manqué : pas de code ou retrait, retour au propriétaire, aucune autre valeur essayée.
- **Niveau** : 3. **Statut** : validée par le propriétaire le 24/12/2026 : « Essayer 0,63 (Recommandé) ».

### DEC-270 — `L196` : essai insuffisant, D-86 gardée en deux parts (Fred, niveau 3 ; propriétaire)
- **Date** : 24/12/2026 (après l'essai de DEC-269)
- **Ticket** : `v2-realisme/L196` (phase 2)
- **Question** : que devient D-86 quand la part du ballon seule ne suffit pas ?
- **Contexte** : écart 6,09 m [5,39 ; 6,69] ; essai à 0,63, 36 matchs : descente 0,71 m [0,47 ; 0,93], axe vide 0,82 fois la base [0,79 ; 0,86] ; sur 2,54 m demandés, les plafonds reprennent 1,18 m, les joueurs 0,55 m.
- **Décision** : aucun code. (a) Joueurs au-dessus de leur place (1,63 m) : `L54b2`, deux mesures ajoutées, porte 3. (b) Part du ballon à 0,63 : `L27`, même essai (valeur, seuils) sur graines neuves une fois D-77 traitée, porte 4 ; second échec : fermée. (c) Porteur plus souvent serré (1,46 m) : D-77 (`L27`). (d) Pression et plafonds : pas de part propre, relus avec (b). Aucun ticket créé (DEC-108). Ordre inchangé (`L54b2`, `L54c`, `ATT-02`, phase 3) ; aucune valeur du gardien ne se cale sur l'espace derrière la ligne avant (b).
- **Alternatives rejetées** : garder 0,63 (critères manqués) ; fermer la piste (écart réel établi) ; autre valeur (balayage) ; plafonds ou pression abaissés (rustine) ; D-77 avancée avant le gardien (ordre des phases).
- **Risques** : phase 3 jouée avec une ligne environ 6 m trop haute, contre l'intention de DEC-268 ; rien ne démontre que des porteurs moins serrés rendront l'essai concluant ; retard peut-être normal au réel.
- **Critère d'arrêt** : issues écrites à la fiche du `L54b2` pour (a) ; seuils de DEC-269 inchangés pour (b).
- **Niveau** : 3. **Statut** : validée par le propriétaire le 24/12/2026 : « Chercher le retard d'abord (Recommandé) ».

### DEC-271 — `L54b2` : découpage et règle pour nommer une cause (Fred, niveau 3 ; propriétaire)
- **Date** : 24/12/2026 (avant toute série)
- **Ticket** : `v2-realisme/L54b2`, puis `L54b2a` et `L54b2b` (phase 2)
- **Question** : quel découpage, et comment attribuer le retard et les trous de la dernière ligne à une cause ?
- **Contexte** : 3 h 50 pour sept lectures ; retard sur la médiane, ballon à 25-40 m, 3,0 m contre 1,0 au réel (médianes) ; seuil de l'indicateur égal au recul du couvreur (3 m) ; `L196` : une cause calculée à positions inchangées perd l'essentiel de son effet en jeu.
- **Décision** : `L54b2a`, dernière ligne (D-86 (a), D-87, D-88, cumuls de DEC-255 et DEC-262, marqueur) ; `L54b2b`, glissement et hésitation (D-09, D-39, D-84 (b), D-73) ; les deux avant la phase 3. Partage exact en mètres ; cause nommée si sa borne basse atteint un tiers de l'excès au réel et si elle dépasse la suivante (différence appariée excluant 0) ; une seule ablation à blanc, sur le terme dominant de D-87 (36 matchs), confirmée au même tiers. D-86 (a) : 0,8 m, et rythme du recul (part déjà faite à 1 et 2 s) au lieu du recul brut, qui confondrait la pente et le retard (modifie DEC-270).
- **Alternatives rejetées** : un seul ticket ; « sans lui / lui seul » comme règle (seuil égal au recul du couvreur, termes qui se compensent) ; aucun essai avant le lot correcteur ; essai sur chaque terme.
- **Risques** : un tiers sans repère réel ; marquage et course non coupables à blanc ; puissance limitée par 20 matchs réels.
- **Critère d'arrêt** : règle non remplie, ou ablation entre les deux : propriétaire à la porte 3 ; aucun quatrième diagnostic sur la hauteur de la ligne (DEC-256).
- **Niveau** : 3. **Statut** : validée par le propriétaire le 24/12/2026 : « Deux tickets (Recommandé) », « Un tiers (Recommandé) », « 0,8 m et plus lents (Recommandé) », « Oui, un seul essai (Recommandé) ».

### DEC-272 — `L54b2a` : causes nommées et rang des corrections de la dernière ligne (Fred, niveau 3 ; propriétaire)
- **Date** : 24/12/2026 (après la série)
- **Ticket** : `v2-realisme/L54b2a` (phase 2)
- **Question** : quels lots corrigent le défenseur qui traîne et les trous entre voisins, et quand ?
- **Contexte** : ballon à 25-40 m. D-87 : rôle « marquer » 1,18 m, 61,8 % de l'excès [57,4 ; 67,0] ; ligne 0,71 m plus basse (essai du `L196`), retard inchangé (- 0,01 m [- 0,07 ; 0,06]). D-88 : place dans la forme 1,47 m, 65,7 % [56,9 ; 72,2] ; joueurs contre joueurs, lignes à deux centraux, tout ballon : centraux 11,0 m contre 8,6, central-latéral 8,6 contre 9,3, largeur 27,5 contre 27,2 ; ballon dans l'axe, largeur 28,1 contre 23,0. D-86 (a) : 0,75 m [0,74 ; 0,77], sous 0,8.
- **Décision** : D-88, lot « écart entre centraux sans ballon », créé à la clôture du `L54b2b`, essai à blanc d'abord ; largeur ballon dans l'axe lue avec D-39 au `L54b2b`. D-87, lot « cible du marqueur », créé à la suite, repère réel d'abord (le vrai défenseur suit-il l'attaquant derrière la ligne, ou la tient-il ?). Les deux avant la phase 3, par dérogation valable pour ces deux lots ; un échec ne la bloque pas. D-86 (a) fermée ; lenteur à 40-70 m transmise à D-09. Ordre : `L54b2b`, lot D-88, lot D-87, `L54c`, `ATT-02`, phase 3.
- **Alternatives rejetées** : resserrer toute la ligne (premier avis de Fred, retiré : il comparait des places à des joueurs ; largeur juste en moyenne) ; D-87 au `L27` (premier avis, retiré : lien avec la hauteur non confirmé) ; marqueur borné à la ligne (rustine) ; les deux après le gardien ; rouvrir D-86 (a) pour 5 cm.
- **Risques** : trou déplacé entre central et latéral ; effet absorbé par les joueurs (`L196`) ; attaquant lâché trop tôt ; phase 3 retardée de deux lots.
- **Critère d'arrêt** : D-88 : essai sur 36 matchs sous 0,75 m de baisse du plus grand écart (borne basse), ou garde rompue : aucun code, pas de second jeu de valeurs ; D-87 : pas de loi tirée du réel ou d'un attribut : dette à la porte 3. Seuils à valider par le propriétaire au lancement de chaque lot.
- **Précision (réserve A1 de l'expert, 24/12/2026 ; propriétaire : « Accepter la réserve (Recommandé) »)** : la largeur n'est « juste » qu'en moyenne : trop large de 5 m ballon dans l'axe, trop étroite d'environ 1 m hors de l'axe. L'essai du lot D-88 lit séparément central-central et central-latéral, ballon dans l'axe et hors de l'axe, à composition égale.
- **Niveau** : 3. **Statut** : validée par le propriétaire le 24/12/2026 : « Avant le gardien (Recommandé) » (centraux), « Avant le gardien (Recommandé) » (marqueur).

### DEC-273 — `L54b2b` : règles de lecture du glissement, de la largeur, de l'hésitation et des marqueurs (Fred, niveau 3 ; propriétaire)
- **Date** : 24/12/2026 (avant toute série)
- **Ticket** : `v2-realisme/L54b2b` (phase 2)
- **Question** : quelles règles de lecture pour D-09, D-39, D-84 (b) et D-73, et quel porteur pour la largeur ?
- **Contexte** : la largeur des places rétrécit quand le ballon va sur le côté (`bloc.slide_offset`, environ 40 -> 32,7 m, calcul de Fred) ; joueurs, ballon à 25-40 m, 34,5 -> 32,4 m contre 32,3 -> 35,7 au réel (`L54b1`, toutes situations, sans intervalle). Le recul du coulissement côté faible depuis la porte 1 vaut 20 cm pour 20 m de ballon.
- **Décision** : D-09, le réel l'emporte sur l'écart entre moteurs (modifie la suite écrite dans DEC-267) ; un suivi trop fort passe à D-39. D-39, sens de variation axe -> couloir au lieu du seuil de 35 m (DEC-105) ; partage appliqué à cette variation ; un seul lot avec D-88, avant le gardien, si la place est nommée, deux essais séparés. D-84 (b), 1 m / 1 m / 90°, 6 retrouvés sur 8 et 2 en trop au plus, trois issues à ± 20 %. D-73, témoin du lot D-87, bande de DEC-155. Détail : fiche.
- **Alternatives rejetées** : écart entre moteurs prioritaire ; clore si nos joueurs suivent plus ; seuil de 35 m (le réel est à 35,7) ; règle du tiers sur le niveau de largeur ; deux lots sur la même place.
- **Risques** : biais de caméra côté faible (qui reste large sort de l'image) ; règle de largeur écrite après avoir vu les moyennes ; bruit du suivi réel sur les demi-tours ; lot unique plus long.
- **Critère d'arrêt** : sonde qui ne retrouve pas ses chiffres connus, Metrica de sens contraire, ou moins de 30 cas par case : pas de lecture, propriétaire à la porte 3 ; pas de nouveau diagnostic de D-39 (DEC-256).
- **Niveau** : 3. **Statut** : validée par le propriétaire le 24/12/2026 : « Le vrai match décide (Recommandé) », « Juger le sens (Recommandé) », « Un seul ticket (Recommandé) », « 1 m, 1 s, 90° (Recommandé) ».

### DEC-274 — `L54b2b` : porteur des demi-tours, retard côté ballon et contrat du lot largeur (Fred, niveau 3 ; propriétaire)
- **Date** : 24/12/2026 (après la série)
- **Ticket** : `v2-realisme/L54b2b` (phase 2)
- **Question** : qui corrige les demi-tours et le retard côté ballon, et comment essayer la largeur sans casser le suivi du côté faible ?
- **Contexte** : demi-tours 754 contre 220 (SkillCorner) et 729 contre 110 (Metrica) ; rôle changé 38,1 % de l'excès, place retournée 33,8 % (chiffres d'après la correction de la sonde ; la décision a été prise sur 746, 718, 38,7 et 34,3 %, issues identiques) ; ventilé après la série, le rôle domine à 10 m ou moins du ballon, la place au-delà de 25 m. Coulissement : côté faible - 14,6 et - 8,0 %, côté fort - 34,4 et - 31,1 %. Largeur de l'axe au couloir - 2,92 m contre + 5,35 m au réel.
- **Décision** : (1) D-84 (b) réelle, fondue avec la dette n° 13 de `portes.md` ; porteur : lot « aller au bout de sa course », premier rang de la phase 4, créé à la reprise (DEC-108), qui reprend la mémoire du marquage du `L149` ; témoin jusqu'à la porte 3. Première étape : deux essais à blanc séparés (près du ballon, un rôle pris est gardé tant que sa raison existe ; loin du ballon, le joueur répond au déplacement durable du jeu, pas à chaque passe). (2) D-09 : côté faible en garde ; côté fort ouvert, même porteur, relu à la porte 3. (3) D-39 et D-88 : `L197`, avant le gardien ; essai centraux, puis essai largeur en couloir dont la valeur est tirée de la courbe réelle, avec une garde sur le suivi du côté faible (complète DEC-273). (4) D-73 : base 28,2 %.
- **Alternatives rejetées** : `L149` tel quel (défense seule, après la calibration) ; `L164c` porteur (n'efface que les changements plus courts que le délai de réaction) ; demi-tours avant le gardien (`L164c` et `L187` rechangent les rôles ensuite) ; côté fort dans D-39 (la place bouge déjà assez) ; durée minimale de rôle, zone morte, lissage fixe (rustines).
- **Risques** : phase du gardien jouée avec des joueurs agités, face-à-face et risque de passe à revérifier après le lot ; une passe peut causer les deux événements à la fois ; essai largeur bloqué par la garde du côté faible.
- **Critère d'arrêt** : demi-tours : un tiers de l'excès de la zone visée, en borne basse, sinon propriétaire ; côté fort encore sous - 20 % après le lot : propriétaire ; largeur : fiche du `L197`. Seuils à valider par le propriétaire au lancement de chaque lot.
- **Niveau** : 3. **Statut** : (1) et (2) validées par le propriétaire le 24/12/2026 : « Au début de l'attaque (Recommandé) », « Le même lot que les demi-tours (Recommandé) » ; (3) lot unique et rang déjà validés (DEC-272, DEC-273), valeurs et garde ajoutée à valider au lancement du `L197` ; (4) application de DEC-273.

### DEC-275 — `L197` : clos sur table de faisabilité, largeur sans ballon regroupée en un lot (Fred, niveau 3 ; propriétaire)
- **Date** : 24/12/2026 (avant toute série d'essai)
- **Ticket** : `v2-realisme/L197` (phase 2)
- **Question** : jouer deux essais quand le gain possible du premier est sous son seuil, et que la clause d'arrêt du second est remplie ?
- **Contexte** : centraux rapprochés de 1,5 m chacun (règle joueurs contre joueurs, 1,48 et 1,60 m sur deux moitiés du réel) : à positions inchangées, plus grand trou réduit de 0,61 m [0,44 ; 0,76] pour 0,75 m exigés (ballon à 25-40 m ; axe 0,19, hors de l'axe 0,97 ; 18 matchs). En couloir, la vraie équipe s'élargit seulement du côté du ballon ; variation manquante chez nous : 4,02 m côté ballon (places bonnes, joueurs en retard), 4,10 m côté opposé (rentrée `SLIDE_FAR_TUCK` 0,5 ; valeur tirée du réel : 0). La largeur des places ne dépend pas de la distance du ballon au but ; la vraie équipe perd environ 3 m par côté près du but.
- **Décision** : aucun essai, aucun code. D-88, D-39 (côté opposé, largeur selon la distance) et D-16 : un seul lot « largeur de la forme sans ballon tirée du réel », phase 4, après « aller au bout de sa course », créé à sa reprise (DEC-108) ; au plus trois valeurs, ajustées sur 10 matchs réels et vérifiées sur 10, table de faisabilité d'abord, un seul essai groupé, puis une relecture sans chaque valeur. D-39 côté du ballon : lot « aller au bout de sa course ». D'ici là, aucune valeur du gardien ne se cale sur la largeur de la défense ni sur ses trous. Remplace le point (3) de DEC-274 et le rang avant la phase 3 donné à D-88 par DEC-272.
- **Alternatives rejetées** : 3,0 m par central (places comparées à des joueurs, centraux collés devant le but) ; essai groupé maintenant (garde du suivi côté faible probablement rompue tant que les joueurs sont en retard) ; critère limité au hors-axe ou à 40-70 m (seuil changé après lecture) ; garde du suivi assouplie.
- **Risques** : phase du gardien jouée avec ces trous et ce tassement ; « une seule loi de largeur » reste une hypothèse ; une part des trous dans l'axe vient de la dispersion des joueurs, que ce lot n'effacera pas.
- **Critère d'arrêt** : table ou essai groupé négatif au futur lot : piste fermée, propriétaire à la porte 4 (`L144`). Gain non confirmé sur 36 autres matchs : retour au propriétaire (confirmé le 25/12/2026 : 0,64 m [0,52 ; 0,76]).
- **Précision (réserves A1 et A2 de l'expert, 25/12/2026 ; propriétaire, même jour : « Accepter (Recommandé) », puis « Maintenir Attendre (Recommandé) »)** :
  - (A1) Le partage par côté comparait des moyennes de couloir alors que le vrai ballon est plus près de la touche. À distance égale du ballon (pas de 5 m, poids du réel ; 25-40 m, défense placée, 36 matchs), il manque 2,01 m [1,29 ; 2,78] côté ballon et 5,59 m [4,75 ; 6,32] côté opposé. En couloir, nos joueurs sont à la bonne largeur côté ballon (- 0,06 m [- 0,49 ; 0,31]) et trop rentrés de 3,32 m [2,78 ; 3,93] côté opposé. « Places bonnes, joueurs en retard » est retiré : le manque côté ballon vient surtout d'une équipe trop large ballon dans l'axe, et les places y dépassent les vrais joueurs de 2,36 m [2,00 ; 2,67] en couloir (places contre joueurs : pas une valeur de correction). « Environ 3 m par côté près du but » ne vaut que ballon dans l'axe (2,43 et 3,57 m) ; à distance égale, 1,29 m [0,95 ; 1,58] côté ballon et 2,33 m [2,05 ; 2,62] côté opposé.
  - **La largeur des places des deux côtés va au lot « largeur de la forme » ; « aller au bout de sa course » garde D-09 côté fort et D-84 (b)**, et rapporte la largeur côté ballon à distance égale. Au futur lot : écart au réel lu à distance égale du ballon, poids du réel, poids du moteur rapporté (signes contraires : propriétaire) ; gain d'un essai jugé à la répartition du moteur, celle du réel rapportée. Plafond de trois valeurs inchangé.
  - (A2) Gain des centraux si le ballon était dans l'axe aussi souvent qu'au réel (15,4 % des instants contre 47,6 %) : 0,88 m [0,79 ; 0,96], descriptif, à positions inchangées. Le critère écrit avant la série (0,64 m, sous 0,75) n'est pas modifié ; gain à recalculer à la reprise.
- **Niveau** : 3. **Statut** : validée par le propriétaire le 24/12/2026 : « Attendre (Recommandé) » ; précisée et maintenue le 25/12/2026.

### DEC-276 — `L198` : contrat de mesure de la cible du marqueur, plafond et part de suivi amendés après un pilote (Fred, niveau 3 ; propriétaire)
- **Date** : 25/12/2026 (contrat avant toute mesure ; amendements après un pilote du moteur, avant la série et avant toute lecture du réel)
- **Ticket** : `v2-realisme/L198` (phase 2, dérogation de DEC-272)
- **Question** : le vrai défenseur suit-il l'attaquant derrière la ligne ou la tient-il, et corriger le marqueur peut-il assez réduire D-87 ?
- **Contexte** : retard 3,58 m contre 1,67 au réel, part de « marquer » 1,18 m ; décision du propriétaire du 30/10/2026 (marquage côté but à 25 m ou moins). Pilote (graines 0 à 17, 15 min par match) : tous les marqueurs alignés 0,88 m [0,73 ; 1,02] ; attaquant derrière la ligne 0,51 ; marqueurs derrière la ligne 0,49 ; cible plus basse que sa place 0,35 ; le plus reculé est un marqueur dans 33 % des instants.
- **Décision** : couple choisi en largeur (5 m), ligne sans le marqueur, zone qui décide : ballon à 25-40 m, attaquant à 25 m ou moins du but et 0 à 8 m derrière la ligne. Essai seulement si le gain possible atteint 0,80 m en moyenne. **Amendements** : (1) le plafond est le plus grand des trois gains qu'une loi peut produire, sans les marqueurs placés devant la ligne ; fermer se lit sur tous les marqueurs, bornes hautes comprises, ouvrir sur les marqueurs côté but seuls (le rôle « marquer » contient aussi les suiveurs du pressing, `defense.py:774`) ; (2) la part de suivi se lit sur la place moyenne du défenseur à situation égale, étalonnée entre nos marqueurs et nos joueurs à leur place, et non sur une pente (demi-largeur 3,7 au pilote, contre environ 0,2) ; lue aussi avec « il tient » = 0 m, les deux lectures devant conclure pareil ; pas de troisième définition ; série sur les graines 36 à 71. Sans essai possible : réel lu une fois pour choisir le porteur de D-87, dette à la porte 3.
- **Justification** : reculer un marqueur devant la ligne abaisse la médiane sans déplacer le plus reculé, donc sans mettre un attaquant de plus hors-jeu (18,0 % des instants pour le cas utile, 18,1 % pour tous) ; un essai exige 0,64 m en borne basse, plus que le gain moyen du pilote.
- **Alternatives rejetées** : garder le 0,88 m (gain sans effet visible) ; faire reculer les marqueurs devant la ligne (attaquants lâchés) ; abaisser le seuil ; couple par distance (la courbe suit par construction) ; marqueur borné à la ligne (rustine, DEC-272) ; part de suivi lue sur Positioning (double comptage).
- **Risques** : règle amendée après avoir vu un pilote, dans le sens de la fermeture ; calcul à positions inchangées, qui ne voit pas l'attaquant se recaler sur le marqueur ; phase du gardien jouée avec ce défaut.
- **Critère d'arrêt** : plafond sous 0,80 m : aucun code, dette à la porte 3 (`L106`), pas de quatrième ticket sur D-87 (DEC-256).
- **Niveau** : 3. **Statut** : seuil d'essai validé par le propriétaire le 25/12/2026 : « Oui, 0,8 m (Recommandé) » ; réouverture du choix du 30/10/2026 entre la surface et 25 m : « Oui, sur preuve (Recommandé) », sans objet, aucun essai ; mise en dette validée (voir Suite).
- **Résultat (25/12/2026, 36 matchs, graines 36 à 71, PC)** : plafond (a) 0,56 m [0,50 ; 0,62], (b) 0,54, (c) 0,38 : aucun essai. Tous les marqueurs alignés, 0,85 m, écarté avant la série. Réel : indécis (40 % des couples couverts ; au poids du réel, p 0,84 et 0,63 selon le repère « il tient »).
- **Limite** : à blanc, le moteur comparé à lui-même est indécis aussi (0,80 et 0,70) ; la seconde lecture ne pouvait pas conclure « il suit » pour un réel identique au nôtre.
- **Exploratoire** : à 25 m ou moins, aucun écart établi à situation égale (- 0,11 m [- 0,62 ; 0,36]) ; au-delà, le réel 1,95 m plus bas [1,33 ; 2,67] ; à 16,5 m ou moins, 1,02 m plus haut [0,28 ; 1,66], 17 % couverts ; attaquant derrière la ligne 46,8 % contre 25,3 %.
- **Suite** : aucun code. D-87 en dette, cause non nommée ; relue à la porte 3 sans bloquer, porteur de lecture `L27` avec D-86 (b), jugée à la porte 4. Choix du 30/10/2026 inchangé. Pas de quatrième ticket (DEC-256). Validé par le propriétaire le 25/12/2026 : « Oui, remesurer plus tard (Recommandé) ».

### DEC-277 — `L54c` : contrat de mesure des niveaux et profils de défenseurs (Fred, niveau 3)
- **Date** : 25/12/2026 (avant toute série)
- **Ticket** : `v2-realisme/L54c` (phase 2)
- **Question** : quel contrat permet de dire qu'un défenseur fort se distingue d'un faible et que quatre profils se reconnaissent, sans refaire `ATT-02` ?
- **Contexte** : notes réelles des titulaires (41 centraux, 34 latéraux) ; courbe des notes aplatie au-dessus de 62 : un vrai stoppeur tente environ 13 % de tacles de plus qu'un central médian, 93 % de plus qu'un défenseur de couverture (calcul) ; 9 affiches distinctes seulement ; Bravery et Concentration non branchés ; cadrage de l'ailier absent du moteur.
- **Décision** : tous les centraux (ou latéraux) d'une équipe réglés après la construction des joueurs, rôle et intensité de style gardés, autres défenseurs à la médiane du poste ; notes au dixième centile et au neuvième décile réels ; une signature et une contrepartie par profil, jugées contre les autres profils (latéral : contre un latéral aux notes inversées) ; reconnu si l'intervalle à 95 % exclut 0 et l'écart atteint 15 % contre chacun ; niveau sur quatre dimensions, 3 établies dont 2 visibles, Holm ; pilote de 18 matchs sur le seul bras neutre pour la puissance ; 54 graines (2205 à 2258), 810 matchs ; une extension au plus, jugée seule.
- **Justification** : reconnaître un profil, c'est le distinguer des autres ; contre un central médian, le stoppeur serait non reconnaissable par construction.
- **Alternatives rejetées** : 85 contre 59 et neutre à 72 (notes inexistantes, contraste écrasé) ; équipe entière (refait `ATT-01`) ; verdict en scène fixe (prouve une loi, pas qu'elle se voit) ; fiche du club modifiée (change qui joue) ; garde sur toutes les confrontations (toujours verte).
- **Risques** : signatures sous 15 % pour le relanceur et la couverture ; latéral trop rare en match ; effets par le style non mesurés ; défauts D-86 à D-88 qui peuvent masquer une signature (relecture à 40-70 m, sans changer le verdict).
- **Critère d'arrêt** : série et une extension ; profil sans signature ou sans contrepartie : dette nommée, porteur de lecture `ATT-02`, aucun ticket (DEC-108) ; aucun réglage. Garde : au niveau haut, le porteur gagne au moins 20 % des duels disputés (borne basse ; seuil d'instrument, sans source).
- **Amendement (25/12/2026, avant le pilote et avant toute lecture d'un bras en série, contrôleur de sonde)** : latéral lu sur « lui à 3 m » (la part « sans lui », environ 94 %, était saturée) ; une seule perte par conduite ; puissance calculée sur le rapport agrégé, par match et par équipe ; pilote de 36 matchs (2259 à 2294) ; agrandissement 2331 à 2384, extension 2450 à 2503 ; après le pilote (duels gagnés : écart détectable 26,6 % à 54 graines), relanceur, stoppeur et couverture portés à 108 graines, soit 1 134 matchs, et leur extension à 108 (2450 à 2557) ; une contrepartie ambiguë ou non jugeable est « non tranchée », jamais « sans faiblesse ».
- **Niveau** : 3. **Statut** : appliquée sous la délégation du propriétaire du 25/12/2026 : « Go l54c puis enchaine automatiquement sur les suivants. Considére que je valide automatiquement toutes les recommandations d'experts ».
- **Résultat (25/12/2026, PC, 1 134 matchs puis 216 d'extension)** : niveau haut contre bas, « se distingue » (place - 16,2 %, soit 0,62 m, duels + 36,0 %, pertes sous pression - 9,9 % ; passes coupées - 4,3 % [- 12,6 ; + 4,3], non tranché au sens du contrat) ; relanceur et stoppeur reconnus avec leur contrepartie ; couverture négatif (coupe moins que le stoppeur) ; latéral défensif non tranché après extension, contrepartie non tranchée au sens du contrat (écart détectable prévu au-dessus de 13 % ; intervalles entiers dans ± 15 % aux deux séries, précision obtenue meilleure que prévu). Garde tenue : le porteur gagne 51,4 % [46,6 ; 56,1] des duels disputés.
- **Suite** : aucun code, aucun ticket ; dettes D-90 (lecture du jeu, défenseur de couverture) et D-91 (latéral défensif), porteur de lecture `ATT-02`.

### DEC-278 — `ATT-02` : découpage et contrat de mesure de la fidélité entre 60 et 85 (Fred, niveau 3)
- **Date** : 25/12/2026 (avant toute série)
- **Ticket** : `methode/ATT-02` et ses sous-lots (mesure seule, aucun code moteur)
- **Question** : quel découpage et quel contrat classent les attributs branchés entre 60 et 85 sans série démesurée ni conclusion fausse ?
- **Contexte** : DEC-257 rend ce tableau bloquant aux portes 3 et 4 ; au `L54c`, la sonde imprimait « absent » alors que la puissance prévue ne le permettait pas ; gestes du gardien rares ; Heading branché depuis le `L55a`, absent de la liste des 34.
- **Décision** : quatre sous-lots (02a défense, avec D-90 et Marking de D-91 ; 02b gardien ; 02c attaque et physique, Heading compris, avec Passing de D-91 ; 02d D-85). Défense : dix joueurs de champ à 85 contre dix à 60, même match, rôles inversés. Gardien : rejeu des gestes réels à 60 et à 85, contrôle en match sans vote. Une mesure principale par attribut ; une mesure proxy ne donne « visible » que si son indicateur direct est établi. Taille : 36, 54 ou 108 graines, écart détectable de 13 % ou moins. « Absence démontrée » : puissance prévue au pilote, intervalle à 95 % contenant 0 et entier dans ± 15 %, confirmée sur une seconde série jugée seule. Holm sans vote : un résultat fragile passe à l'extension. Cause unique par table ordonnée.
- **Justification** : comparable à `ATT-01b` ; le 13 % découle du seuil de 15 % et d'une puissance de 80 % ; le rejeu garde les situations du match.
- **Alternatives rejetées** : bras séparés (double de matchs) ; scènes fixes pour tous (prouvent une formule) ; plusieurs attributs par match (effets mélangés) ; correction de Holm sur le verdict (plus de « non tranché »).
- **Risques** : équipe entière plus contrastée qu'un joueur seul ; défauts D-86 à D-88 ; rejeu aveugle aux choix du tireur.
- **Critère d'arrêt** : 02a, 1 200 matchs et 600 d'extension au plus ; Tackling ou Aggression non visible : forçage suspect, arrêt ; rejeu à la vraie note non identique au match : arrêt ; sens inverse ou cause inconnue : propriétaire. Aucun ticket pour un attribut non tranché (DEC-108).
- **Amendement (25/12/2026, avant le pilote et toute série, contrôleur de sonde)** : cause « effet dilué » ajoutée (compteur établi, écran non) ; Anticipation « visible » seulement si les passes coupées lues le sont dans le même sens, l'attribut agissant aussi en attaque ; indicateur direct imprécis : extension, jamais « absence » ; règle de réduction des tailles au plafond ; extension sur graines neuves, vérifié par la sonde ; « inverse » fragile à l'extension.
- **Niveau** : 3. **Statut** : appliquée sous la délégation du propriétaire du 25/12/2026 : « Go l54c puis enchaine automatiquement sur les suivants. Considére que je valide automatiquement toutes les recommandations d'experts donc ne me sollicite pas tant que tu n'auras pas d'infos contraire. » Fred proposait de lui poser la question avant la série ; les listes et la règle d'absence lui sont rapportées à la fin du sous-lot.
- **Amendement (25/12/2026, avant le pilote et toute série du gardien, contrôleur de sonde et Fred, niveau 1)** : `ATT-02b`, Kicking et Throwing : mesure qui vote, seuils et indicateurs directs inchangés ; temps de trajet et chute pris sur le ballon réellement joué ; libellé « détour imposé au receveur » ; erreur de frappe seule et part due à la course enregistrées sans vote. Rejetés : vote de l'erreur seule (restitue la formule, choisie après un essai vu plus flatteur) ; vote de l'indicateur direct (puissance insuffisante, sept notes à la fois). Essai vu : 12 longs ballons, − 20,3 % et − 46,5 %.
- **Résultat de `ATT-02a` (25/12/2026, PC, 864 matchs)** : cinq attributs visibles (Tackling, Marking, Positioning, Teamwork, Aggression), deux établis et peu visibles (Anticipation + 7,3 %, Work Rate + 9,8 %, effet dilué) ; aucun rouge prévisible à la porte 3 par absence d'effet, Marking au ras du seuil. Le contrat ne prévoyait pas la suite d'un « effet dilué » : dette avec porteur existant, aucun ticket (Fred, niveau 3 ; appliqué sous la délégation du 25/12/2026, rapporté au propriétaire). D-90 : cause inconnue ; décision du propriétaire : « Clôture, puis gardien » (25/12/2026 ; option proposée : clôturer `ATT-02a`, lancer le gardien, reprendre le défaut des passes coupées en phase 4) ; porteur `L27`. Dettes D-92 et D-93 créées ; D-25, D-27, D-28 et D-91 mises à jour.

### DEC-279 — `ATT-02b` : Throwing suspendu et reporté, porteur de Reflexes, Kicking en dette (Fred, niveau 3 ; propriétaire pour Throwing)
- **Date** : 25/12/2026 (**après** lecture de la série)
- **Ticket** : `methode/ATT-02b` (mesure seule, aucun code moteur)
- **Question** : que faire d'un contrôle en match établi en sens inverse, d'un effet dilué et d'un indicateur direct non tranché ?
- **Contexte** : 108 matchs rejoués, 108 de contrôle. Visibles : One on Ones, Handling, Rushing Out, Eccentricity. Throwing : détour − 6,8 % au rejeu, relances gardées − 4,4 % [− 8,8 ; − 0,2] au contrôle, sept notes ensemble. Reflexes + 13,9 % [+ 11,5 ; + 16,5]. Kicking : détour − 32,1 %, longs ballons gardés − 8,7 % [− 19,2 ; + 2,4].
- **Décision** : (1) Throwing reste SUSPENDU ; propriétaire : « Gardons cela pour plus tard » (25/12/2026, à la question : « Veux-tu que je rejoue 216 matchs où seul Throwing change ? ») ; dette D-94, à trancher avant l'ouverture de la phase 3. Contrôle proposé, non lancé, amendement postérieur au résultat : Throwing seul à 85 contre 60, autres notes vraies, rôles inversés, 108 graines, 216 matchs, jugé seul. Intervalle entier sous 0 : inverse confirmé, propriétaire ; intervalle contenant 0 ou au-dessus et borne basse au-dessus de − 4,4 % : le verdict du rejeu revient ; tout le reste : suspendu, porte 3, pas de troisième série. (2) Reflexes : D-95, porteur `L100a1` ; le contrôle en match ne retrouve pas l'effet (+ 3,1 % [− 6,4 ; + 12,8]) et le gardien à 85 subit 595 tirs cadrés contre 741, cause non établie (réserve A1 de l'expert). (3) Kicking : D-96, question inscrite au `L106`. (4) `L106` : contrôle attribut par attribut, règle contre le bruit étendue à One on Ones.
- **Justification** : aucun calcul fait après coup ne lève une suspension (Fisher p = 0,085 ; écart dans la moitié des graines) ; la loi du moteur n'annonce qu'environ 0,5 à 0,9 ballon perdu de moins pour 100 lancers (calcul de Fred, à la main) : le contrôle ne pouvait pas établir le bon sens, faiblesse du contrat.
- **Alternatives rejetées** : lever par un test choisi après coup ; rejouer les sept notes ensemble ; `L100b` pour Reflexes ; relever une courbe ; plus de 1 000 matchs pour Kicking.
- **Risques** : petite baisse non exclue par le contrôle proposé ; `L100a1` sans correction prête pour Reflexes ; aucun lot de phase 3 ne touche la relance à la main.
- **Critère d'arrêt** : une seule série de plus pour Throwing ; ambiguë ou inverse : propriétaire.
- **Niveau** : 3. **Statut** : (1) décision du propriétaire, reportée ; (2) à (4) appliqués sous sa délégation du 25/12/2026 (DEC-278) et rapportés le même jour.

### DEC-280 — `ATT-02c` (attaque et physique) déplacé au début de la phase 4 (propriétaire)
- **Date** : 25/12/2026 (avant toute mesure d'`ATT-02c`)
- **Ticket** : `methode/ATT-02` (mesure seule, aucun code moteur) ; modifie le point (2) de DEC-257
- **Question** : faut-il mesurer la fidélité des attributs d'attaque avant la phase 3, alors que l'attaque reste à construire ?
- **Contexte** : remarque du propriétaire : « n'aurait il pas été judifcieux de controler l'effet des attributs à la fin du projet? Car là tu vas faire pour l'attaque mais le chantier offensif est loin d'être fini ». `L27`, `L32` et `L157` (phase 4) changent First Touch, Long Shots, Vision et Decisions ; la porte 4 rejoue déjà le tableau.
- **Décision** : (1) `ATT-02c` ouvre la phase 4, avant ses autres lots ; il sert de base à ces lots et à la porte 4, et nomme le porteur de Passing. (2) La phase 3 attend `ATT-02a` et `ATT-02b` (livrés), `ATT-02d` (D-85) et la réponse du propriétaire sur Throwing (D-94) ; plus `ATT-02c`. (3) Critères des portes 3 et 4 inchangés.
- **Justification** : mesurée avant la phase 3, l'attaque le serait deux fois pour rien ; mesurée à la fin seulement, un attribut sans effet serait découvert trop tard, sans savoir quel lot est en cause.
- **Alternatives rejetées** : tout contrôler à la fin du projet ; garder `ATT-02c` avant la phase 3 ; ne mesurer l'attaque qu'à la porte 4.
- **Risques** : un attribut physique qui sert aussi en défense (Pace, Strength) pourrait mal agir pendant la phase 3 sans être vu. Proposé, non décidé : un dernier contrôle de tous les attributs après la calibration.
- **Critère d'arrêt** : si un ticket de phase 3 dépend d'un attribut physique non mesuré, il mesure lui-même sa base (règle « base d'abord ») ou revient au propriétaire.
- **Niveau** : propriétaire. **Statut** : validée par le propriétaire : « Oui, déplace-le » (25/12/2026, à la question : « Veux-tu que je déplace `ATT-02c` au début de la phase 4 et que la phase 3 puisse s'ouvrir sans lui ? »). Fred non consulté.

### DEC-281 — `ATT-02d` : sonde du contrôle « attribut 99 contre 11 », valeur propre pour un tirage non reçu (Fred, niveau 2)
- **Date** : 25/12/2026 (avant la série)
- **Ticket** : `methode/ATT-02d` (mesure seule, test seul, aucun code moteur)
- **Question** : comment corriger la sonde quand elle ne conclut pas, sans cacher un vrai double comptage ni compter un décalage du hasard comme un effet ?
- **Contexte** : D-85 ; essai sur les graines 40 et 41 : 2 cas sans conclusion sur 165, une scène rare sans conclusion, 1 désaccord sur 171 avec le contrôle indépendant (chance d'Off the Ball, expliqué).
- **Décision** : tirages servis de DEC-067 gardés ; valeur propre (sha256) seulement pour un tirage non reçu au profil 11/11, 20 jeux, verdict rendu jeu par jeu puis le plus sévère, fréquence publiée ; `gauss` servi par son écart réduit, au bit près ; note des contextes communs calculée à 11/11 ; tirage sans joueur : rejeu brut (N4) ; cas négatifs N5 à N7 ajoutés ; contrôle indépendant à 40 jeux, sans vote.
- **Justification** : correctif ramené à la cause mesurée ; un effet vu sur des tirages identiques dans les quatre profils n'est pas un décalage.
- **Alternatives** : tirages propres pour tous les cas (rejuge des cas sains, remplace DEC-067) ; « écarté » par défaut (cache des paires).
- **Risques** : clé d'attribution sensible aux joueurs voisins ; effet présent dans moins de 14 % des jeux environ manqué ; vraie paire rare révélée.
- **Critère d'arrêt** : graines 0 à 31, PC. Ligne déclarée qui tombe ou qui ne tient que par des tirages sans joueur, paire non déclarée, scène rare en défaut, désaccord non expliqué : propriétaire. Cas déjà concluant qui change de verdict, ou un cas N1 à N7 en défaut après la série : correction annulée, propriétaire, sans seconde version.
- **Niveau** : 2 (Fred) ; confiance élevée sur la méthode. **Statut** : appliquée ; critère d'arrêt non atteint (25/12/2026) : 0 cas sans conclusion au lieu de 16, 0 ligne tombée, 0 paire nouvelle, 0 cas concluant changé sur 2 776.

### DEC-282 — `ATT-02e` : suspension de Throwing levée, effet dilué en dette (règle de DEC-279 ; Fred, niveau 3 pour la suite)
- **Date** : 25/12/2026 (**après** lecture de la série ; règle écrite avant)
- **Ticket** : `methode/ATT-02e` (mesure seule, aucun code moteur)
- **Question** : quel statut pour Throwing et D-94, et l'effet restant demande-t-il un porteur ?
- **Contexte** : 216 matchs, Throwing seul, lancés par le propriétaire : « Oui, rejoue » (25/12/2026, à la question : « Je rejoue 216 matchs où seul Throwing change ? »). Relances gardées 5 s : 94,7 % à 85 (22 pertes sur 418), 96,3 % à 60 (16 sur 428), − 1,6 % [− 4,29 ; + 1,14].
- **Décision** : (1) règle de DEC-279 appliquée telle quelle : suspension levée, « établi, peu visible » sur la même relance, non retrouvé en match ; D-94 soldée ; marge de 0,1 point citée avec le verdict. (2) Effet dilué : dette D-97, rang inférieur, porteur proposé `L77`, question au propriétaire au `L106` avec D-96 ; aucun ticket. (3) Proposé au contrat du `L106` : le rejeu vote ; contrôle en match de Throwing refait seulement si la phase 3 change la relance à la main ou le choix du partenaire.
- **Justification** : la règle couvre le cas ; erreur du lancer − 47 %, mais part due à la course du partenaire inchangée (2,93 m), car l'avance lit Passing (`possession.py`, `dosage_quality` et `pass_aim`).
- **Alternatives rejetées** : garder suspendu pour marge étroite (condition ajoutée après lecture) ; solder sans dette (contrat d'`ATT-02b`, précédents D-92 et D-95) ; `L102` (ne touche pas le lancer).
- **Risques** : le verdict tient à un ballon : sans les 3 relances jouées au pied à 60 (trop loin pour son bras, une perdue), − 1,8 % [− 4,55 ; + 0,86], la règle dirait « reste suspendu » ; elles restent comptées, définition fixée avant la série ; petite baisse non exclue (borne au-dessus du seuil 156 fois sur 200 autres tirages du même calcul ; deux séries additionnées, 38 pertes sur 631 contre 23 sur 634, p d'environ 0,05, sans vote et biaisé : la première série a déclenché la seconde) ; `L77` passe après la calibration, alors que le contrat d'`ATT-02b` voulait un lot de phase 3.
- **Critère d'arrêt** : pas de troisième série sur ce moteur ; porte 3 : détour au rejeu établi dans le bon sens, sinon `portes.md`, fidélité aux attributs ; aucune courbe relevée pour atteindre 15 %.
- **Niveau** : 3, non bloquant. **Statut** : (1) règle appliquée ; (2) et (3) proposées, à soumettre au propriétaire au `L106`.

### DEC-283 — `L164c` : diagnostic, puis loi du virage, puis délai de réaction (Fred, niveau 3 ; propriétaire)
- **Date** : 25/12/2026 (avant tout code et toute série)
- **Ticket** : `v2-realisme/L164c` (phase 3, systémique)
- **Question** : quel découpage, quelle loi du virage et quel périmètre pour le délai unique ?
- **Contexte** : D-54, D-44, D-22 ; DEC-207 à DEC-209, DEC-253, DEC-265 ; tension entre le `L117` (délai comme avance à battre, « GO option 1, accepte la règle B », 11/12/2026) et DEC-207 (élan gardé pendant le délai, `_keep` et chasseur compris).
- **Décision** : `L164c1` en mesure seule ; puis `L164c2` (loi du virage : loi B, freinage selon Agility, visée ; loi A si elle suffit) ; puis `L164c3` (délai ; D-22 en patch et série séparés) ; chacun créé seulement si le précédent le justifie. Cap du corps hors de la loi, mesuré à part. `_keep` et chasseur changés seulement si les relais n'augmentent pas de plus de 5 %. Contre-pressing hors de D-22 (délai déjà appliqué par la situation perçue). Reprise de cible du marqueur : proposée en dette, à trancher au `L164c3`.
- **Justification** : un changement de comportement par série ; l'effet du délai dépend de la loi ; la loi A laisse 0,3 à 0,4 s d'erreur sur les cas forts.
- **Alternatives rejetées** : loi et délai ensemble (échec inattribuable) ; lot unique (code avant diagnostic) ; simuler `step` dans le moteur (coût).
- **Risques** : joueur agile avantagé deux fois si la loi pénalise plus que `step` ; chasseur qui oscille ; récupérations en baisse (D-82) ; forme latérale de la loi B introuvable.
- **Critère d'arrêt** : règles et issues de la fiche `L164c1`, écrites avant la série ; aucun coefficient ajusté ; échec du `L164c2` : D-54 en dette, sans quatrième ticket (DEC-256).
- **Niveau** : 3 (Fred), confiance moyenne. **Statut** : validée par le propriétaire le 25/12/2026 : « Trois étapes (Recommandé) ».

### DEC-284 — `L164c1` : critère du pressing d'équipe et lecture des relais, amendés avant la série (Fred, niveau 2)
- **Date** : 25/12/2026 (**avant** la série ; après les essais techniques des graines 200 à 217)
- **Ticket** : `v2-realisme/L164c1` (mesure seule)
- **Question** : comment juger « ils partent tous au même pas » (D-22) sans critère vrai par construction, et que vaut une hausse de relais mesurée à blanc (D-44) ?
- **Contexte** : contrôle de sonde `À CORRIGER` : l'avance des seuls joueurs partis avant leur délai est positive par définition ; à blanc, le titulaire délogé revient au pas suivant et gonfle les relais.
- **Décision** : (1) D-22 positive si au moins 20 % des pressings (borne basse) voient deux partenaires partir ensemble avant leur délai et s'écarter chacun d'au moins 1 m de leur élan, et si les partis s'écartent plus souvent que les partenaires proches qui ne suivent pas (borne basse de la différence au-dessus de 0). (2) Relais : majorant probable ; borne haute d'au plus 5 % : DEC-207 essayable au `L164c3` ; sinon « non conclu », `L117` gardée, propriétaire. (3) Une famille de D-54 positive seulement sur les vrais choix ne crée pas seule le `L164c2`.
- **Justification** : le critère peut échouer, et il porte sur ce qui se voit.
- **Alternatives rejetées** : avance médiane de tous les suiveurs (compte des joueurs entrés après avoir eu le temps de réagir) ; avance des seuls partis avant leur délai (toujours positive).
- **Amendement** (25/12/2026, avant la série, second contrôle de sonde) : 1 m est hors d'atteinte pour un délai de 0,4 à 0,5 s (un tiers des partis) ; une part sous 20 % ou une différence nulle se lit « non conclu, question au propriétaire », et non « négative ». Seuil et calcul inchangés ; valeur déjà vue à deux essais (9,3 % et 10,4 %).
- **Risques** : la première lecture était négative, celle-ci peut être positive : le renversement est montré au propriétaire avant tout patch.
- **Critère d'arrêt** : aucune autre lecture après la série.
- **Niveau** : 2 (Fred), confiance moyenne. **Statut** : appliquée (25/12/2026) ; D-22 non conclue, relais non conclus, propriétaire saisi (DEC-285).

### DEC-285 — `L164c1` : loi du virage B ; sort du délai de réaction et du départ groupé (Fred, niveau 3 ; propriétaire)
- **Date** : 25/12/2026 (avis de Fred après la série 0 à 99 et **avant** la lecture du rejeu ; décision du propriétaire après)
- **Ticket** : `v2-realisme/L164c1` (mesure seule)
- **Question** : quelles suites pour D-54, D-44 et D-22 ?
- **Contexte** : virage : chasseur 5,1 % [4,3 ; 5,8] et lecteur 4,0 % [3,3 ; 4,6] de décisions changées ; loi B 0,024 s d'erreur médiane et 0,126 s au 90e centile, loi A deux critères manqués. Délai : 0,6 %, 0,6 % et 1,7 % [1,3 ; 2,1], puis 1,3 % [0,9 ; 1,7] au rejeu (négatif) ; relais non conclus. Départ groupé 10,8 % [9,8 ; 11,8], non conclu.
- **Décision** : (1) `L164c2` créé, loi B seule, sans coefficient. (2) Pas de `L164c3` : D-44 acceptée pour les estimations de la défense ; `decision.py` reste au `L165`. (3) Règle du `L117` gardée pour presseur, couvreur et chasseur ; remplace DEC-207 sur ce seul point. (4) D-22 et reprise de cible du marqueur ouvertes, porteur « aller au bout de sa course » (premier rang de la phase 4), sans nouveau diagnostic.
- **Justification** : règles écrites avant la série ; un changement par série ; D-82 bloquante à la porte 3, et un départ différé réduirait probablement le pressing.
- **Alternatives rejetées** : loi A ; élan gardé dans les relais ; D-22 acceptée, ou essayée en phase 3.
- **Risques** : récupérations en baisse avec la loi B ; départ groupé visible pendant la phase 3 ; hausse réelle des relais jamais établie.
- **Critère d'arrêt** : loi B hors critères sur les graines 50 à 99 : retrait, D-54 en dette ; batterie hors bande : propriétaire. Futur essai de D-22 : délai compté depuis l'ouverture, jamais relancé, série séparée, récupérations hors bande : retrait.
- **Niveau** : 3 (Fred), confiance moyenne. **Statut** : (1) application de DEC-283 ; (2) à (4) validées par le propriétaire le 25/12/2026 : « Fermer (Recommandé) », « Garder la règle (Recommandé) », « Début de l'attaque (Recommandé) » (pressing), « Début de l'attaque (Recommandé) » (marqueur).

### DEC-286 — `L164c2` : Agility avec Pace et avec Acceleration dans le temps d'arrivée, paires voulues (Fred, niveau 3 ; propriétaire)
- **Date** : 25/12/2026 (avant la série)
- **Ticket** : `v2-realisme/L164c2` (phase 3, systémique)
- **Question** : Agility + Pace et Agility + Acceleration sur le temps d'arrivée commun : double comptage ou paires voulues ?
- **Contexte** : contrôle « attribut 99 contre 11 », 30 cas par paire sur `movement.time_to_reach_s` et `defense.arrival_time_s` ; loi B (DEC-283, DEC-285) ; R1, R5.
- **Décision** : quatre lignes dans la table « Paires déclarées », pour ces deux fonctions seulement. Agility : freiner l'élan contraire ; Acceleration : montée en vitesse ; Pace : vitesse atteignable.
- **Justification** : phases successives, aucune seconde comptée deux fois ; même freinage à la décision et à l'exécution ; l'estimation règle le choix du joueur, pas sa vitesse.
- **Alternatives rejetées** : `CUMULS_HORS_REGISTRE` (exempte la paire dans toutes les fonctions) ; freinage à note moyenne (erreur remise, loi jugée modifiée).
- **Risques** : agile envoyé trop souvent si l'estimation crédite Agility plus que la course ; nouvelles paires sur la décision, visibles seulement aux graines 0 à 31.
- **Critère d'arrêt** : avant la série, joueurs à élan contraire des graines 0 à 49, Agility 11 contre 99 : médiane de (écart estimé − écart exécuté par l'instrument) d'au plus + 0,02 s (M1, `l164c2_m1.py`) ; sinon arrêt et propriétaire, sans coefficient. Toute autre paire avec Agility : propriétaire.
- **Niveau** : 3 (Fred), confiance moyenne (élevée sur la formule). **Statut** : validée par le propriétaire le 25/12/2026 : « Oui, la garder (Recommandé) ».
- **Complément** (25/12/2026, contrôle complet, 32 graines) : Agility + Pace et Acceleration + Agility aussi sur `think.cible`, action « venir au ballon » (cas 505 et 630) : le point de rencontre du receveur (`anticipation.receiving_point`) lit le même temps d'arrivée. Même grandeur, sans autre lecture d'attribut : deux lignes déclarées pour cette seule action, une scène avec mutation par ligne. M1 ne couvre pas le receveur. Toute autre action ou grandeur avec Agility : propriétaire. Validé par le propriétaire le 25/12/2026 : « Oui, le garder (Recommandé) ».

### DEC-287 — `L164c2` : loi B gardée, alertes en dettes, cible en mouvement dans un ticket séparé (Fred, niveau 3 ; propriétaire)
- **Date** : 25/12/2026 (après la série 0 à 99 et le rejeu 100 à 199)
- **Ticket** : `v2-realisme/L164c2` (phase 3, systémique)
- **Question** : C1, C2 et C3 tenus, deux alertes C4 confirmées (relais, D-82), puis une garde hors bande (D-41) : que fait-on ?
- **Contexte** : relais du presseur 305 -> 366 par match (graines 100 à 199), dont 0,8 -> 64,2 au contact ; dans 71 % de ces cas le délogé ne s'éloigne pas vraiment, vitesse du porteur comprise. Relais du chasseur + 27,9 %, puis + 36,5 %. Récupérations après pressing − 9,0 %, puis − 7,8 % (− 25,0 % contre la porte 1).
- **Décision** : (1) loi B gardée sur la branche, fusion après la porte 3. (2) Relais en dette D-98 ; D-82 mise à jour, porteur `L187` inchangé, toujours bloquante. (3) Ticket `L164d` « rejoindre une cible en mouvement », avant le `L187` (dérogation à la règle 2 des phases), presseur et couvreur ; chasseur en dette, cause non mesurée. (4) Origine de D-82 mesurée à l'étape 1 du `L187`. (5) D-41 (course rapide des centraux) sort de sa bande : 385,6 -> 420,8 m contre `L188-apres-100.json` (+ 9,1 %), + 10,3 % contre le `L195`, + 11,6 % au rejeu, + 1,5 % contre la porte 1 ; cause non établie. Ré-acceptée au niveau du `L164c2`, non soldée ; plafond de + 5 % contre la porte 1 (435 m), au-delà : diagnostic des sorties du central ; course rapide des centraux ventilée par rôle à l'étape 1 du `L164d`, relue à la porte 3.
- **Justification** : la loi est juste vers un point fixe, l'erreur est chez les appelants ; un changement par série ; le `L187` lira ce même temps d'arrivée.
- **Alternatives rejetées** : étendre le `L164c2` (série unique au contrat) ; retirer la loi B ; accepter les relais sans suite ; vitesse relative dans la loi (vitesse de pointe comptée par rapport au sol) ; garde D-41 laissée rouge ; diagnostic des centraux avant la clôture (seuil écrit non atteint).
- **Risques** : gain plafonné à environ 45 relais sur 64, total encore au bord de la bande ; choix instable si le porteur zigzague ; D-82 probablement non résolue, cause non établie.
- **Critère d'arrêt** (du `L164d`) : à blanc, borne basse de la part nette de relais évités ≥ 50 %, sinon pas de code ; en série, relais au contact et hausse des reprises réduits d'au moins moitié, C1 à C3 du `L164c2` non dégradés ; sinon retrait, propriétaire, sans seconde version.
- **Niveau** : 3 (Fred), confiance moyenne. **Statut** : validée par le propriétaire le 25/12/2026 : (1) à (4) « Garder, corriger ensuite (Recommandé) » ; (5) « Accepter, chercher ensuite (Recommandé) ».

### DEC-288 — `L164d` : maintien du presseur au temps de rencontre, essai en match à la place de M1 (Fred, niveau 3 ; propriétaire)
- **Date** : 25/12/2026 (après l'exploration des graines 0 à 5, avant l'essai décisif et tout code)
- **Ticket** : `v2-realisme/L164d` (phase 3, systémique)
- **Question** : quelle règle porter à la série, et par quoi remplacer M1 ?
- **Contexte** : M1 ne tranche pas (99 % ou 43 % selon la lecture, contrôleur de sonde, 2 matchs). Exploration, 6 matchs, moteur non modifié, relais au contact / total presseur / reprises / couvreur : actuel 65,8 / 362 / 24,8 / 212 ; « tout » 5,5 / 371 / 20,5 / 371 ; « titulaire » 4,2 / 298 / 17,0 / 260 ; « titulaire-presseur » 5,3 / 324 / 21,3 / 225. Origine des reprises (100 matchs, `L164d-reprises.log`) : hausse de 17,3 par match, dont 31 % passent par un relais au contact et 60 % partent d'une passe en vol.
- **Décision** : (1) « titulaire-presseur » : seule la comparaison avec le presseur en place (`_keep`) lit le temps de rencontre, défini par « peut y être à l'instant T ». (2) Couvreur exclu. (3) M1 remplacé par un essai en match, graines 200 à 249, un seul passage : K1 (relais au contact réduits d'au moins moitié, borne à 95 %), G1 (part des pas où le presseur en place s'éloigne vraiment du porteur) et G2 (relais du couvreur, total du presseur) sans hausse hors bande DEC-155. G3 ajoutée avant l'essai, sur contrôle de sonde : presseur dépassé alors qu'un partenaire côté but est plus près d'au moins 2 m, sans hausse hors bande ; sans elle, une règle « ne jamais céder » passait tous les critères. (4) K2 séparé (propriétaire) : les reprises en 2 s ou moins ne doivent pas monter hors bande ; l'exigence « 15 au plus » est levée, les reprises nées pendant une passe passent en dette. (5) M3 et base 0 à 99 maintenus. Remplace DEC-287 sur M1, K2 et le couvreur seulement.
- **Justification** : correctif limité à la cause mesurée ; ni marge, ni constante, ni attribut nouveau. K2 mesurait surtout une autre cause.
- **Alternatives rejetées** : « tout » (plus de relais, choix du candidat hors de la cause mesurée) ; « titulaire » (relais du couvreur en hausse) ; graines 100 à 149 (réserve du rejeu des alertes) ; K2 gardé à 15 (avis de Fred, donné avant la mesure d'origine : « K2 ne change pas »).
- **Risques** : critère assoupli en cours de route, sur décision du propriétaire ; candidat encore choisi au point fixe, donc défenseur dépassé gardé si personne n'est plus proche ; variante choisie sur 6 matchs.
- **Critère d'arrêt** : un critère de l'essai manqué, ou G3 qui ne rejette pas la règle « ne jamais céder » : pas de code, D-98 en dette, propriétaire. Série 0 à 99 : K1 à K3, G1, G2 ou G3 manqué, ou verdict différent sur 6 à 99 : retrait, propriétaire. Aucune autre variante reprise, aucun coefficient.
- **Résultat** (26/12/2026) : essai 200 à 249 et série 0 à 99 (rejouée après correction du calcul) tenus, batterie sans alerte, garde MDC sortie puis non confirmée (DEC-289) ; règle codée, sur la branche jusqu'à la porte 3.
- **Niveau** : 3 (Fred), confiance moyenne. **Statut** : validée par le propriétaire le 25/12/2026 : « Juger chaque défaut à part (Recommandé) ».

### DEC-289 — `L164d` : garde « course rapide MDC » ré-acceptée au niveau du `L164c2` (Fred, niveau 3 ; délégation du propriétaire)
- **Date** : 26/12/2026 (après la série rejouée 0 à 99 et le rejeu 100 à 199)
- **Ticket** : `v2-realisme/L164d` (phase 3, systémique)
- **Question** : la garde MDC (dettes n° 4 et 17) sort de sa bande sur 0 à 99 et y revient au rejeu : quel statut écrire ?
- **Contexte** : contre `L188-apres-100.json`, 661,8 -> 697,6 m (+ 5,4 %) ; rejeu + 4,3 % ; 200 graines + 32,3 ± 17,3 m (+ 4,8 %). Contre le `L164c2` : + 11,4 ± 17,7 m (200 graines). Porte 1 : 793,4 m, soit − 12 %. `L164d-garde-mdc.log`.
- **Décision** : alerte non confirmée, critère du `L164d` tenu. Dette ré-acceptée, non soldée ; référence `L164c2-banc-100.json` (680,8 m, bande 646,8 à 714,8 m). Pas de plafond au registre. Aucun second déplacement vers le haut avant la porte 3 sans diagnostic. Porteur `L187` (rapport), relecture à la porte 3 (`L106`).
- **Justification** : hausse réelle mais sous 5 % ; environ deux tiers antérieurs au `L164d`, part de celui-ci non démontrée. Écart assumé à `portes.md` (« référence = la série qui l'a montrée ») : choix plus strict.
- **Alternatives rejetées** : garde laissée rouge ; lecture sur 200 graines (outil changé après le résultat) ; référence `L164d` (697,6 m) ; plafond à 833 m (135 m au-dessus du niveau actuel, sans effet).
- **Risques** : cause non établie ; environ 5 % de fausse alerte au prochain lot ; le test ne connaît pas l'alerte non confirmée (D-101).
- **Critère d'arrêt** : plus de 714,8 m sur 0 à 99 et plus de 731,0 m sur 100 à 199 : ventilation par rôle, propriétaire, pas de nouvelle référence.
- **Niveau** : 3 (Fred), confiance moyenne. **Statut** : appliquée le 26/12/2026 sous la délégation du propriétaire du même jour : « Je valide systématiquement les recommandations des experts donc ne me sollicite pas tant que je ne reprends pas le contrôle » ; à lui signaler à son retour.

### DEC-290 — `L187` : loi de la gêne en temps d'arrivée, découpage en mesure puis code (Fred, niveau 3 ; délégation du propriétaire)
- **Date** : 26/12/2026 (avant toute mesure)
- **Ticket** : `v2-realisme/L187`, découpé en `L187a` (mesure seule) et `L187b` (code, si M1 est positive)
- **Question** : quelle définition unique de la gêne lit l'élan de l'adversaire, et comment la juger ?
- **Décision** : gêne = max(0 ; 1 − distance équivalente / 5 m), forme et rayon inchangés. À 1 m ou moins, la distance réelle ; au-delà, 1 m plus ce qu'un corps de référence (note 55) couvrirait, parti arrêté, dans le temps qu'il lui faut pour arriver à 1 m du joueur en mouvement. Ni délai de réaction ni capacité propre. Tir hors de la loi. Récupération des causes de D-82 (M2) et lecture des vrais matchs (M3) au même ticket.
- **Justification** : un adversaire planté garde exactement sa gêne d'aujourd'hui ; aucun nombre nouveau ; la vitesse propre de l'adversaire compte déjà dans sa course.
- **Alternatives rejetées** : capacités réelles de l'adversaire dans la gêne (double comptage) ; seuil fixe en secondes (nombre sans origine) ; tir inclus d'office (loi calée au ticket 28a).
- **Risques** : gêne moyenne changée par usage ; porteur dont l'allure varie davantage ; D-43 (rayon de tacle) n'est pas portée par cette loi, autre porteur à désigner.
- **Critère d'arrêt** : issues de la fiche `L187a`.
- **Niveau** : 3 (Fred). **Statut** : appliquée le 26/12/2026 sous la délégation du propriétaire du même jour : « Finis ce ticket puis enchaine automatiquement sur les tickets suivants logiques. Je valide systématiquement les recommandations des experts donc ne me sollicite pas tant que je ne reprends pas le contrôle » ; à lui signaler à son retour.

### DEC-291 — `L187a` : critères amendés après le pilote, lecteur de passe après le `L187b` (Fred, niveau 3 ; délégation du propriétaire)
- **Date** : 26/12/2026 (après le pilote des graines 200 à 205, avant la série 0 à 99)
- **Ticket** : `v2-realisme/L187a` (mesure seule)
- **Question** : contraste brut ou net, sort du critère d'allure, niveau de gêne au contrôle, suite de M2 ?
- **Contexte** : contraste d'élan non nul sous la loi actuelle (− 7,4 % au contrôle) ; inversions 11,2 -> 18,9 par minute à 0,1 de gêne ; gêne au contrôle + 57 % ; récupérations par lecteur − 21,5 ± 9,5 par match, en partie compensées. Chiffres de M2 pris avant une correction de sonde (causes anciennes attribuées à tort, trouvées par le contrôleur) ; refaits sur les graines 0 à 5 : − 18,3 ± 5,3.
- **Décision** : (1) le net décide, le brut contraire rend ambigu. (2) Critère d'arrêt sur l'allure levé, remplacé par une garde du `L187b` sur la vitesse réelle, 0,5 m/s, moteur modifié. (3) Loi gardée au contrôle, sous le test M1 bis. (4) Lecteur admis à portée de jambe (`anticipation._in_reach_by`), correctif séparé après le `L187b`, avant le recalage du risque de passe, porté par D-82 jusqu'à sa reprise. (5) K1 et K2 du `L187b` lus sur les chances calculées, plus sur les issues tirées.
- **Justification** : mêmes situations sous deux lois ; une boucle ouverte ne dit rien d'une oscillation ; une seule définition de la gêne ; même contact à 1 m que le receveur depuis le `L195`.
- **Alternatives rejetées** : décider sur le brut (composition) ; seuil de 0,1 de gêne (0,1 m/s, invisible) ; gêne propre au receveur (deux définitions) ; lecteur avant le `L187b` (prédiction de M1 périmée) ou dans le `L187b` (deux causes, une série).
- **Risques** : critère levé après un résultat vu ; receveur trop pressé si son élan est mal supposé ; trop de passes coupées ; D-82 probablement encore sous la porte 1.
- **Critère d'arrêt** : issues de M1, M1 bis et M2 écrites avant la série ; aucune autre lecture après elle.
- **Niveau** : 3 (Fred), confiance moyenne. **Statut** : appliquée le 26/12/2026 sous la délégation du propriétaire du même jour : « Finis ce ticket puis enchaine automatiquement sur les tickets suivants logiques. Je valide systématiquement les recommandations des experts donc ne me sollicite pas tant que je ne reprends pas le contrôle » ; à lui signaler à son retour.

### DEC-292 — `L187a` : porteur de D-43, lecteur à portée de jambe à diagnostiquer, conditions du `L187b` (Fred, niveau 3 ; délégation du propriétaire)
- **Date** : 26/12/2026 (après la série 0 à 99 du `L187a`, avant le code du `L187b`)
- **Ticket** : `v2-realisme/L187a` ; concerne `L187b`, `L21`, D-43, D-48, D-82
- **Question** : qui porte D-43, que vaut la règle « ballon à portée de jambe », et comment coder la gêne ?
- **Contexte** : M1 et M2 positives, M1 bis « loi gardée » ; admis à la lecture 770, 607 et 1 162 par match selon la loi (d'avant le `L164c2`, actuelle, actuelle à portée de jambe) ; allure demandée, inversions à 0,5 de gêne 0,86 -> 3,43 par minute.
- **Décision** : (1) D-43 portée par `L21`, rendez-vous porte 4. (2) La règle à portée de jambe n'est pas validée telle quelle : partage des 555 admis en plus et essai sans code d'abord, dans le ticket porté par D-82. (3) `L187b` : `time_to_meet_s` généralisée (portée, corps de référence), empreintes identiques avant d'y brancher la gêne. (4) Essai d'allure du porteur, moteur modifié, bloquant avant la série. (5) Tir hors de la loi : 6,5 % des tirs sans pression mais gênés avec la gêne en temps, contre 7,3 % aujourd'hui.
- **Justification** : protection du ballon et portée du tacle posent la même question ; 51 % d'admis de plus que l'ancienne loi dépasse la cause mesurée ; un changement par série.
- **Alternatives rejetées** : D-43 à la porte 3 seule (DEC-140) ; coder la portée de jambe telle quelle (trop de passes coupées probable) ; seconde formule du temps de rencontre.
- **Risques** : extrapolation grossière sur D-82 et D-76 ; allure du porteur instable ; D-82 encore sous la porte 1 à la porte 3.
- **Critère d'arrêt** : essai d'allure hors critère, pas de série, propriétaire ; D-76 au-dessus de 10,8 % à l'essai du lecteur, pas de code.
- **Niveau** : 3 (Fred), confiance moyenne. Révise le point 4 de DEC-291 (la règle n'est plus tenue pour acquise). **Statut** : appliquée le 26/12/2026 sous la délégation du propriétaire du même jour (texte cité à DEC-290) ; à lui signaler à son retour.

### DEC-293 — `L187b` : gêne en temps d'arrivée retirée, D-48 portée par le `L21` (Fred, niveau 3 ; délégation du propriétaire)
- **Date** : 26/12/2026 (après la série 0 à 99 et le rejeu 100 à 199)
- **Ticket** : `v2-realisme/L187b` (phase 3, systémique)
- **Question** : K1 et K2 tenus, gardes sorties de leur bande et confirmées au rejeu : retirer ou garder la loi ?
- **Contexte** : K1 net + 16,3 puis + 15,4 ; K2 + 17,1 puis + 16,7. Face-à-face 17,82 -> 20,52, puis 17,53 -> 21,50 ; tirs adverses dans les 15 s d'une perte 7,46 -> 8,77, puis 7,21 -> 8,89 ; course rapide des centraux 447,6 puis 444,3 m (plafond 435 m). Milieux défensifs 731,4 puis 717,6 m : confirmée selon le ticket (714,8 m), non confirmée selon DEC-289 (731,0 m au rejeu). Conduites avec une gêne de 0 à 0,1 : 27,2 -> 100,3 par match, perte réelle 1,74 % pour 0,54 % évalués (rejeu : 25,8 -> 102,7 ; 1,62 % pour 0,54 %).
- **Décision** : (1) loi retirée, généralisation de `time_to_meet_s` comprise ; moteur de référence : `L164d` ; diff conservé pour le diagnostic (`L187b-code-retire.patch`). (2) Aucun plafond ni référence déplacé. (3) D-48 ouverte, porteur `L21` (phase 4), rendez-vous porte 4, citée à la porte 3 sans bloquer. (4) D-82 : ticket du lecteur de passe (DEC-292), prochain lot, base `L164d`, porte 3 toujours bloquante. (5) D-49, duel non tranché : `L21` ; D-49 (presseur, couvreur), D-46, D-99 et garde des milieux défensifs : porteur demandé à la porte 3.
- **Justification** : critère d'arrêt écrit avant le code, sans latitude hors du propriétaire ; la loi efface la baisse des face-à-face acquise à la porte 2 (18,92 et 18,24 au `L195`, 20,59 et 21,69 à la porte 1) ; dans la classe « presque libre », le porteur perd trois fois plus de ballons que prévu.
- **Alternatives rejetées** : garder avec dettes et plafonds relevés (cause inconnue, DEC-289) ; diagnostic immédiat (ticket de plus sans code gardé) ; loi limitée au receveur et au passeur (seconde version, deux définitions de la gêne) ; minimum de gêne dans le dos ou saut lissé (rustine).
- **Risques** : le défenseur lancé ne gêne toujours pas plus qu'un défenseur arrêté jusqu'à la phase 4 ; grappes à 7,12 % au lieu de 6,37 % ; cause (adversaire dépassé compté presque nul) supposée, non établie, et **trop petite pour tout expliquer** (expert, A1) : environ + 1,6 puis + 1,5 perte par match, au plus 58 % puis 38 % de la hausse des face-à-face ; piste concurrente, le receveur qui joue plus vite (délai de réception − 8,5 %, passes en une touche + 15 %).
- **Critère d'arrêt** (reprise au `L21`, sans code, moteur courant, graines 0 à 199 ; quatre moteurs : base, loi complète, loi sans les lecteurs du porteur, loi pour eux seuls ; les deux copies partielles ne sont jamais candidates) : part de la hausse des face-à-face due aux lecteurs du porteur ; borne basse d'au moins la moitié : cause nommée, une seule loi au propriétaire ; borne haute sous la moitié : D-48 proposée acceptée ; sinon propriétaire, sans extension. **Avant cette série (expert, A2)** : puissance calculée et écrite dans la fiche `L21` ; à 200 graines, la part ne se tranche qu'au-dessus d'environ 78 % ou sous environ 22 % ; nombre de matchs ou indicateur plus fréquent, lié aux face-à-face et déclaré d'avance, à ajuster alors ; lire aussi l'origine des face-à-face (perte en conduite, perte sur passe, autre). Toute loi future : risque évalué et perte réelle compatibles pour une gêne de 0 à 0,1.
- **Niveau** : 3 (Fred), confiance élevée sur le retrait, moyenne à faible sur la cause. **Statut** : complétée après la revue de l'expert (A1, A2) ; appliquée le 26/12/2026 sous la délégation du propriétaire du même jour (texte cité à DEC-290) ; à lui signaler à son retour.

### DEC-294 — `L199` : lecteur à portée de jambe refusé si l'essai le confirme, repère réel de D-82 avant la porte 3 (Fred, niveau 3 ; délégation du propriétaire, sauf le point 4)
- **Date** : 26/12/2026 (avant la lecture de l'essai officiel)
- **Ticket** : `v2-realisme/L199` ; concerne D-82, `L106`, `L27`
- **Question** : si l'essai est négatif, que devient D-82 ?
- **Contexte** : contrôle préalable, 6 matchs : T 9,88 -> 23,54 %, toute la hausse à moins de 0,5 m du passeur. Cause de D-82 connue : la lecture des passes, devenue juste au `L164b` (- 48,5 récupérations de lecteurs par match, DEC-214), puis au `L164c2` (- 23,2, `L187a`).
- **Décision** : (1) issue négative : clôture sans code, aucun nouveau ticket. (2) D-82 ouverte et bloquante à la porte 3, référence porte 1 inchangée. (3) Repère réel mesuré à la préparation du contrat de la porte 3, sur le suivi SkillCorner, même définition des deux côtés, règle de lecture écrite avant (fiche `L106`). (4) **Déplacer la référence revient au propriétaire en personne** : DEC-257 dit « référence porte 1 sans exception » ; DEC datée avant la série.
- **Justification** : un défenseur collé au passeur ne lit pas la passe, il contre ou il tacle ; le moteur a déjà trop de contacts à moins de 3 m du passeur (3,2 % au `L193`, réel 1,0 à 1,4 % ; 2,8 % à l'essai officiel, ajouté après lecture). La porte 1 comptait des interceptions impossibles ; le signe de l'écart au réel reste inconnu.
- **Alternatives rejetées** : règle bornée aux coupes en route (environ 6 coupes de plus par match au-delà de 0,5 m pour 40 récupérations manquantes, calcul de Fred sur les 6 matchs) ; nouveau diagnostic des baisses anciennes (fait au `L188`) ; référence remplacée d'office (contraire à DEC-257).
- **Risques** : 20 matchs réels, autre championnat ; indicateur sensible à D-75 et D-77.
- **Ce qui rouvrirait la règle bornée** : à l'essai officiel, coupes à plus de 1 m du départ, rapportées aux passes encore en jeu à 1 m, en hausse établie d'au moins 20 par match : au propriétaire, sans essai automatique.
- **Résultat** (26/12/2026, 100 matchs, graines 2 300 à 2 399) : T 9,27 % [9,08 ; 9,44] -> 24,31 % [23,67 ; 24,89], négatif ; 201 des 202 coupes en plus à moins de 0,5 m du départ. Réouverture : + 8,5 par match [+ 5,6 ; + 11,3] pour + 20, non atteinte. Règle bornée refusée comme réponse à D-82, sur ce seuil ; elle n'est pas déclarée fausse. Fred retire son argument « T se rapprocherait de sa limite » : elle resterait vers 10,0 %. Déficit de coupes en route non confirmé, inscrit à D-76.
- **Critère d'arrêt** : instrument refusé, moteur sous le réel ou issue ambiguë (fiche `L106`) : référence porte 1 gardée, propriétaire, sans correctif.
- **Complété après la revue de l'expert** (26/12/2026, A1, A2) : trois issues au lieu de deux, puissance avant la mesure, candidat mesuré après la décision du propriétaire, même définition des deux côtés ; D-82 portée par le `L27`, la porte 3 restant son rendez-vous bloquant (DEC-140 : jamais une porte pour seul porteur).
- **Niveau** : 3 (Fred), confiance élevée sur le refus, moyenne sur la suite. **Statut** : points 1 à 3 appliqués le 26/12/2026 sous la délégation du propriétaire du même jour (texte cité à DEC-290) ; point 4 en attente de lui.

### DEC-295 — `L101` : le gardien sort s'il touchera le ballon le premier (propriétaire, sur conception de Fred)
- **Date** : 26/12/2026
- **Ticket** : `v2-realisme/L101` (phase 3, systémique)
- **Question** : sur un ballon en profondeur, quand le gardien sort-il, et la correction de sa course couvre-t-elle aussi les moments où il ne peut pas toucher le ballon ?
- **Contexte** : ancien moteur, 11 % des ballons prenables pris par le gardien, 57,5 % [42,9 ; 71,1] encore gagnables après son temps de réaction (étape 0, 100 matchs). M1 : 9 demi-tours sur 10 dus au calcul ; course droit vers le point sans compenser l'élan de côté, 211 ballons touchés normalement sur 400 contre 400 avec l'élan compensé.
- **Décision** : (1) une seule règle pour tout ballon libre : il sort s'il touchera le ballon, sur son vrai vol, avant tout adversaire (marge de Rushing Out) et tout partenaire, une fois la passe lue (Anticipation). (2) Il court dans la direction que suppose son temps d'arrivée (`movement.way_to`). (3) Personne n'est crédité d'un contact avant de pouvoir toucher le ballon (`portee.can_touch_from_s`, commune au contact et à la course). Aucune constante nouvelle.
- **Citations du propriétaire (26/12/2026)** : (1) « Oui, applique la règle avec le temps de réaction » ; (2) « Oui, corrige ce défaut avant l'essai » ; (3) « Oui, corrige aussi ».
- **Alternatives rejetées** : relever le seuil d'abandon de 0,3 s, durée minimale de sortie, garde des demi-tours élargie (rustines, Fred) ; direction seule et dette pour (3).
- **Risques** : gardien passif sur un ballon qu'il vient de relâcher ; gardien qui ne se trompe presque jamais (erreur de jugement : question du propriétaire, après la règle de base).
- **Critère d'arrêt** : critères K1 à K3 et gardes G1 à G4 de la fiche, lus selon DEC-296 ; un critère manqué ou une garde confirmée, règle retirée, pas de seconde version.
- **Niveau** : 3. **Statut** : validée par le propriétaire ; codée ; gardée par DEC-297.

### DEC-296 — `L101` : règles de lecture des mesures (propriétaire, sur avis de Fred)
- **Date** : 26/12/2026 (après 18 matchs de contrôle, avant l'essai court)
- **Ticket** : `v2-realisme/L101`
- **Question** : quelles sorties perdues juger, que faire d'un résultat incertain, quand arrêter l'essai court ?
- **Contexte** : l'ancien moteur compte beaucoup de sorties d'un instant, invisibles à l'écran ; moins d'une sortie perdue par match, + 25 % est à la portée du hasard.
- **Décision** : (a) garde G1 sur les sorties d'au moins 1 m courues, compte brut à côté ; (b) K1 à K3 tenus, manqués ou incertains selon tout l'intervalle ; incertain : règle retirée sauf décision du propriétaire au vu des chiffres, aucun match ajouté sans son accord ; (c) essai court (50 matchs) arrêté si les sorties perdues dépassent la bande DEC-155 ou si la part de ballons gardés ne monte pas ; le passer ne valide rien.
- **Citations du propriétaire** : « Au moins 1 m (Recommandé) » ; « Retirer, sauf votre avis (Recommandé) » ; « Au-delà du hasard (Recommandé) ».
- **Risques** : règles écrites après 18 matchs déjà lus ; défaut possible sur les très petits déplacements (compte brut) ; bonne règle retirée faute de preuves.
- **Niveau** : 3. **Statut** : validée par le propriétaire le 26/12/2026.

### DEC-297 — `L101` : règle gardée malgré un critère incertain (propriétaire, sur avis de Fred)
- **Date** : 26/12/2026 (après la série de 200 matchs et la batterie)
- **Ticket** : `v2-realisme/L101`
- **Question** : K1 et K3 tenus, K2 incertain (DEC-296 b) : garder ou retirer la règle ?
- **Contexte** : graines 2 500 à 2 699. K1 6,8 -> 58,6 % (+ 51,8 [+ 40,6 ; + 62,9], seuil + 10) ; K3 86,6 % [78,0 ; 94,3], seuil 50 ; K2 90,9 -> 72,7 % (- 18,2 [- 27,8 ; - 8,6], seuil - 15) ; G1 à G4 tenues, batterie 12 sur 12 au vert, `ECRAN-01` dans la bande ; ballons relâchés repris par l'adversaire 1,86 -> 2,08 par match, + 0,22 [- 0,05 ; + 0,47], dans la bande de peu.
- **Décision** : règle gardée, sans retouche ni match ajouté. Recul d'avant la lecture de la passe : D-103. Hausse possible des ballons relâchés repris : relue à la porte 3. Fusion après la porte 3 (`L106`).
- **Citation du propriétaire** : « Garder (Recommandé) ».
- **Justification** : la baisse du recul est établie, sa taille ne l'est pas ; puissance de K2 annoncée limitée avant la série (environ 0,75 même avec une règle parfaite) ; sur les ballons encore gagnables, recul après lecture 96 -> 22 %, mesure annoncée sans seuil.
- **Alternatives rejetées** : retrait (règle par défaut) ; matchs ajoutés ; correction du recul dans ce ticket (seconde version).
- **Risques** : l'avis vient de l'auteur du contrat ; le gardien calcule presque sans erreur, quel que soit son niveau (0,13 sortie perdue par match, sans repère réel) : limite connue, erreur de jugement à traiter à part, sans compter Anticipation deux fois.
- **Niveau** : 3. **Statut** : validée par le propriétaire le 26/12/2026.

### DEC-298 — `L200` : erreur de jugement du gardien reportée après le `L100a1` (propriétaire, sur avis de Fred)
- **Date** : 26/12/2026 (après M1, 100 matchs, graines 2 800 à 2 899)
- **Ticket** : `v2-realisme/L200` ; concerne `L100a1`, `L100a2`
- **Question** : les quatre critères de M1 sont tenus ; faut-il coder l'erreur de jugement maintenant ?
- **Contexte** : attribut Decisions choisi par le propriétaire (« Decisions, lance la mesure sur 100 matchs »). À k = 0,13 et Decisions 55 : attaquant qui devance de justesse 0,025 par match (un match sur 40), renoncement à tort 0,200 (un sur 5), sortie plus hardie mais gagnée 0,357 (un sur 3).
- **Décision** : pas de code maintenant. `L100a1` d'abord, puis reprise du `L200` avant la porte 3, M1 rejouée si le moteur a changé. k = 0,13 non validé. Attribut Decisions gardé.
- **Citation du propriétaire** : « Oui, commence par le plongeon dans les pieds ».
- **Justification** : la scène demandée (devancé de justesse, contact) vient du face-à-face avec un porteur, pas de la course au ballon libre ; codée maintenant, la règle donnerait surtout un gardien qui reste à tort.
- **Alternatives rejetées** : coder maintenant ; monter k pour voir la scène (réglage de volume) ; abandonner.
- **Risques** : gardien trop parfait sur les ballons libres jusqu'à la reprise.
- **Non couvert** : avancer la faute du gardien (`L100a2`, après la calibration depuis le 09/12/2026) reste à décider par le propriétaire.
- **Niveau** : 3. **Statut** : validée par le propriétaire le 26/12/2026.

### DEC-299 — `L201` : un ballon tenu franchit les lignes comme un ballon libre (propriétaire, sur avis de Fred)
- **Date** : 26/12/2026 (après le comptage, 100 matchs, graines 3 600 à 3 699)
- **Ticket** : `v2-realisme/L201`
- **Question** : que devient le ballon qu'un joueur conduit hors du terrain ? Le moteur le bornait à la ligne (simplification de la Phase 1) : ballon au pied, le joueur restait contre un mur.
- **Décision** : même jugement que le ballon libre (`geometry.exit_point`, déplacé de `restart` et posé exactement sur la ligne) ; entre les poteaux, but, contre son camp compris ; ailleurs, touche, corner ou sortie de but. L'adversaire qui touche le ballon dans le même pas annule la sortie ou le but, sans prendre encore le ballon : celui-ci est jugé sorti au pas suivant (D-108) ; ballon en main et coup franc exclus ; joueur presque arrêté : le ballon reste sur la ligne. Le porteur le sait : sortir se paie comme une perte, entrer entre les poteaux par un chemin libre vaut un but (`decision.goal_entry`). Aucune constante, aucun attribut de plus.
- **Citation du propriétaire** : « Oui, corrige d'abord le mur de la ligne de but ». L'extension aux touches vient de l'avis de Fred et du périmètre de la fiche (même cause, même fonction) ; aucune question à part ne lui a été posée sur elles.
- **Alternatives rejetées** : marge ou frein devant la ligne (rustine) ; juger seulement la ligne de but.
- **Risques** : plus de buts tant que le gardien ne plonge pas (DEC-300).
- **Niveau** : 3. **Statut** : codée, mesurée (K1, K2 et K4 tenus).

### DEC-300 — `L201` : buts en plus gardés jusqu'au plongeon, fusion liée au `L100a1` (propriétaire)
- **Date** : 26/12/2026 (essai de 18 matchs, puis séries de 200 matchs par moteur, graines 4 000 à 4 199 et 4 200 à 4 399)
- **Ticket** : `v2-realisme/L201` ; concerne `L100a1`, `L100c`, `L106`
- **Contexte** : moteur livré : + 0,93 but par match [+ 0,52 ; + 1,36], dont 1,58 balle au pied (+ 0,88 et 1,47 montrés au propriétaire, avant une correction d'arrondi) ; dans 73 % des entrées en conduite, le ballon passe à portée d'un gardien debout sans geste de sa part (K3 « non tenu, cause gardien passif »).
- **Décisions** :
  1. Hausse gardée dans la version de travail : « Oui, garde ces buts jusqu'au plongeon ». Le `L201` ne fusionne pas dans `main` sans le `L100a1`, qui devra montrer une baisse établie de cette part ; s'il échoue, retour au propriétaire.
  2. But d'un joueur qui entre en contrôlant le ballon, sans l'avoir choisi : « Oui, accepte ces buts pour l'instant » (D-105, porteur proposé `L100c`, à confirmer).
  3. Gardien qui entre dans son but en contrôlant le ballon, un but tous les 12 à 13 matchs : « Oui, accepte ces buts pour l'instant » (D-106, à corriger avec les contrôles de balle ; pas d'exception pour le gardien).
  4. Tirs à 16 m ou moins, 21,1 -> 19,6 par match, hors de leur bande : « Oui, accepte cette baisse des tirs proches ». L'ancien moteur laissait tirer après un ballon déjà sorti ; sans ces tirs, le taux par 90 min exposées ne bouge pas (22,9 -> 23,0).
  5. Buts par tir hors entrées (D-83), 16,07 -> 14,82 % sur le moteur livré, hors de la bande et dans la baisse prévue par Fred avant la série : « Oui, accepte cette petite baisse de réussite des tirs ».
- **Alternatives rejetées** : règle propre au gardien qui contrôle (rustine) ; compenser les buts ailleurs.
- **Niveau** : 3 (avis de Fred sur les trois). **Statut** : validée par le propriétaire le 26/12/2026.

### DEC-301 — le développement passe en session cloud (propriétaire, 27/12/2026)
- **Ticket** : `projet/reprise-cloud` (clôture hors chantier, aucun code moteur)
- **Contexte** : le propriétaire ne pourra plus utiliser le PC pour développer.
- **Décision** : « Fais en sorte que je puisse continuer tous les chantiers après ce ticket dans le cloud. Je ne pourrais plus utiliser le pc pour ca ». Environnement `projet-foot`, branche `claude/v2-realisme-staging`, guide `docs/agents/poste-cloud.md`. Remplace le poste PC du 01/12/2026. Critères, tailles de série et contrôles inchangés ; les séries avant/après se jouent toutes deux dans le cloud.
- **Non vérifié à cette date** : aucune session cloud n'a été ouverte sur cet état ; le contrôle de départ du guide le fait à la première.
- **Statut** : validée par le propriétaire le 27/12/2026.

### DEC-302 — le tableau des tickets restants passe sur GitHub (propriétaire, 27/12/2026)
- **Ticket** : `projet/tableau-tickets` (clôture hors chantier, aucun code moteur)
- **Contexte** : le développement passe en session cloud (DEC-301), qui ne voit pas les fichiers restés sur le PC ; le tableau doit être mis à jour à chaque fin de ticket. Le dépôt est public : le propriétaire en a été prévenu dans la question.
- **Décision** : « Oui, mets le tableau Excel sur GitHub ». `tickets-restants-2026.xlsx` est suivi par Git, mis à jour avant la revue de chaque clôture et inscrit dans `FICHIERS`. Remplace la mention « hors git » des décisions antérieures. Le nom du propriétaire a été retiré des propriétés du fichier ; aucune cellule n'a changé.
- **Statut** : validée par le propriétaire le 27/12/2026.

### DEC-303 — `L100a1` : règle du plongeon dans les pieds, fixée avant l'ombre (Fred, niveau 3 ; délégation du propriétaire)
- **Date** : 27/12/2026 (avant l'ombre et la base du cloud)
- **Ticket** : `v2-realisme/L100a1` ; concerne `L100a2`, `L201`, `L106`
- **Question** : quelle règle complète jouer en ombre, puis coder ?
- **Contexte** : B1 à B6 (26/12/2026), DEC-300. B1, B2, B4 et B5 corrigés par Fred après lecture du code.
- **Décision** : contact dès que le ballon tenu est à portée du gardien, temps compté depuis la touche ou son relevé ; pas si le porteur s'éloigne du but ; One on Ones contre Dribbling, 0,50 à notes égales ; prise par Handling dans la surface (part captée du tir facile), sinon repoussé ; au sol sauf capté ; il retente une fois relevé ; il ne tacle plus ; choix du porteur inchangé.
- **Justification** : lois existantes, aucune constante neuve, une seule couche pour le gardien face au porteur.
- **Alternatives rejetées** : `ball.engaged` et 3 m ; temps d'arrivée du défenseur ; facteurs d'approche du tacle ; `parry_velocity`.
- **Risques** : Dribbling en trois étapes (touche, perte, duel) ; prise reprise du tir sans repère réel ; attaquant qui ignore encore le plongeon.
- **Critère d'arrêt** : ombre T et E (seuil 50 %), T entre les deux : propriétaire ; critères d'après code de la fiche, un manqué : retrait.
- **Niveau** : 3 (Fred), confiance moyenne. **Statut** : validée par le propriétaire le 27/12/2026, règle présentée en mots simples : « Je valide la règle » (d'abord appliquée sous une délégation transmise par une autre session, citée dans la fiche).

### DEC-304 — Gardes des dettes : références rejouées dans le cloud, mêmes révisions, mêmes graines
- **Date** : 27/12/2026 (avant les séries)
- **Ticket** : `v2-realisme/L100a1` ; concerne `L106`
- **Question** : les trois gardes de dettes se comparent à des séries du PC ; que lire pour une série du cloud ?
- **Décision** : rejouer dans le cloud les deux références, graines 0 à 99, sur leurs révisions livrées : `fb274824` (`L188`, ballons libres) et `6d52f4a0` (`L164c2`, courses rapides DC et MDC). Bandes et plafond inchangés ; les dettes ne changent pas de statut.
- **Justification** : application de `docs/agents/poste-cloud.md` (« toute comparaison avant/après joue les deux séries dans le cloud ») ; ce n'est pas un déplacement de référence, la révision et les graines restent les mêmes.
- **Alternatives rejetées** : comparer au PC ; prendre le moteur d'avant le ticket pour référence (remettrait les dettes à zéro).
- **Risques** : le plafond de 435 m (DC) vient du PC ; s'il est franchi dans le cloud, le dire avec cette réserve.
- **Critère d'arrêt** : une garde sortie de sa bande : propriétaire, comme avant.
- **Statut** : application d'une règle écrite, aucune décision nouvelle du propriétaire.

### DEC-305 — Séries de matchs sur GitHub Actions, exception du verrou pour les branches `mesure/…` (propriétaire, 27/12/2026)
- **Date** : 27/12/2026
- **Ticket** : `v2-realisme/L100a1` (outillage) ; concerne toutes les séries
- **Question** : dans le cloud, 100 matchs prennent environ 1 h 50 ; propriétaire : « Plus de 7h par ticket n'est juste plus possible ».
- **Décision** : les séries se jouent sur les machines gratuites de GitHub (dépôt public, 20 travaux à la fois). Le verrou laisse passer sans clôture une seule forme de commande, `git push origin <commit>:refs/heads/mesure/<nom>`, entière et seule ; journal et intégrité restent contrôlés ; `main`, la branche de travail et tout `git commit` restent fermés.
- **Justification** : propriétaire, 27/12/2026 : « Oui, mets en place les séries sur GitHub Actions », puis, la modification exacte montrée : « Oui, applique l'exception et envoie l'essai ». Mesuré : 308 matchs en 34 min ; 8 matchs identiques à ceux du poste.
- **Alternatives rejetées** : raccourcir les séries (preuve plus faible) ; PyPy ou Python 3.14 (gain de 15 à 30 %, essai approximatif) ; ouvrir le réseau du poste à l'hébergeur des fichiers de GitHub (le journal suffit).
- **Risques** : le code essayé est public avant validation ; une machine de GitHub peut se bloquer (un cas sur 128 lots, relancé) ; une image ou une version qui change peut changer un match (8 matchs témoins).
- **Critère d'arrêt** : un match témoin différent : la série ne se compare qu'à une série de GitHub, et le propriétaire est prévenu.
- **Statut** : validée par le propriétaire (citations ci-dessus).

### DEC-306 — `L200` : erreur de jugement du gardien classée en dette, sans code (propriétaire, 27/12/2026)
- **Date** : 27/12/2026 (après le rejeu de M1, 100 matchs, graines 2 800 à 2 899, moteur `164def07`, cloud)
- **Ticket** : `v2-realisme/L200` ; concerne `L100a2`, `L106`
- **Question** : coder l'erreur avec k = 0,13 (sans unité, environ 13 % du temps restant, soit 0,13 s pour un ballon attendu dans une seconde) à Decisions 55, ou la classer en dette ?
- **Contexte** : quatre critères de M1 tenus. À 55, par match : devancé de justesse 0,030 (un match sur 33), reste à tort 0,190 (un sur 5), sort de plus et arrive premier 0,315 (un sur 3). k vient d'une étude sans gardien, confiance faible (Fred).
- **Décision** : dette D-112, aucun code ; k = 0,13 n'est pas validé. Remplace la reprise avant la porte 3 prévue par la DEC-298.
- **Citation du propriétaire** : « classe le L200 en dette et lance le L100b ».
- **Alternatives rejetées** : coder avec k = 0,13 (conseil de Claude dans la session du ticket ; la session d'origine conseillait la dette) ; monter k pour voir la scène (réglage de volume, DEC-298).
- **Risques** : gardien trop parfait sur les ballons libres jusqu'à la reprise ; Decisions du gardien sans effet sur ses sorties.
- **Statut** : validée par le propriétaire le 27/12/2026.

### DEC-307 — `L58` (gardien dans les airs) complété et remis avant la calibration, en phase 4 (propriétaire, 27/12/2026)
- **Date** : 27/12/2026
- **Ticket** : `v2-attributs-restants/L58` ; concerne `L144`, `L78`, `L80` ; modifie la DEC-082 pour ce seul lot
- **Question** : le lot reporté après la calibration couvre-t-il les sorties aériennes voulues par le propriétaire, et faut-il le remettre avant ?
- **Contexte** : le moteur n'a ni décision de sortie propre au centre (la course générale `gardien.race` s'y applique, fréquence non mesurée depuis le `L101`), ni ballon boxé, ni lutte en l'air du gardien ; la fiche ne prévoyait ni le moment de la sortie, ni la déviation, ni cette lutte.
- **Décision** : périmètre complété (moment de la sortie et sorties manquées, déviation du bout des doigts, lutte avec l'attaquant, rôle d'Anticipation à préciser) ; lot rendu à sa place d'origine du `L136` (phase 4, rang 24, après `L39` et `L56`, avant la porte 4). Estimation revue à environ 8 h, à découper au lancement. Aucun code, aucun lancement.
- **Citation du propriétaire** (session d'origine) : « oui, complète le L58 et remets-le avant la calibration ».
- **Alternatives rejetées** : le garder après la calibration (elle réglerait les buts sans gardien qui boxe, dévie ou lutte sur les centres, puis serait à refaire).
- **Risques** : environ 8 h de plus avant la calibration ; les autres lots de la DEC-082 ne changent pas de statut.
- **Non décidé** : phase 4 proposée au propriétaire par la session d'origine, sa réponse ne la nomme pas ; faute du gardien en sortie aérienne (`21c7`), question à part.
- **Statut** : validée par le propriétaire le 27/12/2026.

### DEC-308 — `L100b` : en face-à-face, le gardien court à sa place, avec son erreur de Positioning, que le tireur ne voit pas (propriétaire, 27/12/2026)
- **Date** : 27/12/2026 (avant le code et la série)
- **Ticket** : `v2-realisme/L100b` ; concerne `L100c`, `L106`
- **Question** : (1) coder l'allure du placement en face-à-face ; (2) y garder l'erreur de Positioning, alors que la règle écrite avant M1 disait « ambigu : aucun code » ; (3) rattacher « fermer l'angle » à Positioning ou à One on Ones ; (4) le porteur voit-il l'erreur de placement (Fred, niveau 3) ?
- **Contexte** : M2 (300 matchs, jeu inchangé) : chance de but par tir suivi 0,285 → 0,233 en ombre, avec les deux effets ensemble ; gardien arrêté au tir 97 → 68 %. Le côté visé est tiré au sort, sans lire le gardien.
- **Décision** : (1) oui ; (2) oui, par exception écrite à la règle de Q2 ; (3) Positioning, One on Ones reste au duel ; (4) non, même lecture qu'en placement, la frappe se joue sur la vraie place. Lecture de la série : gardien arrêté au tir, intervalle entier au-dessus de 50 % ; hausse des tirs ou des buts hors bande : alerte, rejeu, puis propriétaire, sans retrait d'office ; baisse rapportée seulement.
- **Citations du propriétaire** : « oui aux trois, ouvre la session dans projet-foot » (points 1 à 3) ; « non, et j'accepte les trois précisions. Par contre si l'attaquant ignore un but ouvert ce sera un défaut a corriger dans une optique de réalisme poussé » (point 4 et lecture).
- **Justification** : lecture continue entre placement et face-à-face ; Positioning compté une fois ; lire la vraie place ferait tirer plus, sans viser le côté ouvert.
- **Alternatives rejetées** : porteur qui lit la vraie place ; lecture selon un attribut du tireur ; masquer seulement la part réalisée de l'erreur.
- **Risques** : attaquant qui ignore un gardien visiblement décalé (dette D-114, à corriger) ; place fictive lue quand le gardien est en route ; gain flatté par le gardien dépassé (D-115).
- **Critère d'arrêt** : un des critères 1 à 5 de la fiche manqué : retrait, sans seconde version.
- **Complément du 27/12/2026, avant la série** (Fred, niveau 1, après le contrôle de sonde) : critère 4 réécrit, le correctif ne retire pas 15 % ou plus de l'effet de One on Ones sur la chance de but ; intervalle à cheval : propriétaire. L'ancienne mesure baissait quand le gardien arrêtait mieux.
- **Résultat** (300 matchs par moteur, cloud) : critères 1 à 5 tenus, tirs et buts dans la bande ; chance de but au tir en face-à-face 0,292 → 0,242 ; correctif gardé.
- **Statut** : validée par le propriétaire le 27/12/2026 ; complément de niveau 1.

### DEC-309 — Chantier « modèle de frappe », tirs et passes, en phase 4 (propriétaire, 27/12/2026)

- **Décision** : « Oui, crée le chantier modèle de frappe en phase 4 ». Demandes d'origine, même jour : « Concernant les frappes il faut prendre en compte la course d'élan, l'angle etc en prenant en compte le pied fort des joueurs, les mouvements, trajectoires de frappes etc tout ceci doit être coherent » ; « Ça vaut pour les passes aussi ».
- **Contenu** : `.scratch/v2-modele-de-frappe/spec.md` ; un ticket créé (`01`, cadrage sans code moteur), puis `L30`, `L31`, `L32`, `L83` (partie pied) et `L84`.
- **Dérogation à l'ordre du `L136`** (règle 3) : `L31`, `L83` (partie pied) et `L84` passent d'après la calibration à la phase 4, avant la porte 4. Les postes naturels (`L83`, `04b`) et le lob (`L100d`) ne bougent pas.
- **Raison** : calibrer les buts sur un seul type de frappe obligerait à recommencer après.
- **Risques** : la calibration arrive plus tard ; tous les tirs et toutes les passes changent, donc un lot et une série par effet ; double comptage de Finishing, Long Shots, Passing et Technique, à écarter au `01`.
- **Statut** : validée par le propriétaire le 27/12/2026.

### DEC-310 — `L100c` : le tireur choisit son côté, avec erreur, pour tous les tirs (propriétaire, 27/12/2026)

- **Date** : 27/12/2026 (question 1 avant le code ; question 2 avant la série)
- **Ticket** : `v2-realisme/L100c` ; concerne D-114, DEC-308 (point 4), `L106`
- **Question** : quelle loi pour le côté visé, pour quels tirs, avec quelles notes ?
- **Décision** : le tireur vise plus souvent le côté où sa chance de but est la meilleure, avec l'erreur de ses autres décisions (Φ(écart / (√2 σ))), pour tous les tirs ; il lit la vraie place du gardien. Au pied dans la surface, l'erreur lit Decisions 0,7 et Finishing 0,3 ; de loin et de la tête, Decisions seule.
- **Citations du propriétaire** : « Oui, code la règle du côté visé pour tous les tirs. » (hausse annoncée de 0,6 à 0,9 but par match jusqu'à la calibration) ; « Oui, la finition compte pour 30 % ». Demande d'origine : « Une bonne finition devrait améliorer la pertinence du choix final ».
- **Justification** : 1,45 cas par match [1,30 ; 1,60] (300 matchs, cloud), surtout hors du face-à-face ; sans la règle, la porte 3 jugerait le gardien contre des tireurs qui visent au hasard.
- **Alternatives rejetées** (Fred, niveau 3) : face-à-face seul (exception par cas, rustine) ; côté sans la décision de tirer (deux lois pour un tir) ; report en phase 4 ; Long Shots hors de la surface.
- **Revient sur** : le point 4 de la DEC-308 (le porteur ne voyait pas l'erreur de placement).
- **Risques** : buts en hausse ; D-83 aggravée ; cumul de Finishing (précision, envie de tirer, côté) ; poids sans repère réel.
- **Critère d'arrêt** : critères 1 à 5 de la fiche ; hausse des buts entièrement au-dessus de + 1,0 : arrêt et diagnostic.
- **Résultat** : critères 1 à 5 tenus ; alerte sur les tirs (+ 9 %, de loin) acceptée jusqu'à la calibration : « Oui, j'accepte la hausse des tirs, clôture le L100c » (27/12/2026) ; alerte sur les tirs dans les 15 s d'une perte (6,90 → 8,01 par match, 200 matchs) acceptée : « Oui, j'accepte ce tir de plus, relu à la porte 3 » (27/12/2026).
- **Statut** : validée par le propriétaire le 27/12/2026.

### DEC-311 — Duel de l'attaquant avec le gardien avant la porte 3 (propriétaire, 27/12/2026)

- **Décision** : « Oui, fais le duel avec le gardien avant la porte 3 ». Le lot `v2-realisme/L100e` (dribble ou feinte contre le gardien, plongeon pris en compte dans le choix) entre en phase 3 et bloque le `L106`.
- **Origine** : réserve A2 de l'expert au `L100c` ; confirme le point B6 de la DEC-303 (« avant la porte 3 »).
- **Raison** : la porte 3 jugerait sinon le gardien contre un attaquant qui ne le dribble jamais et ignore son plongeon (D-110).
- **Conséquence** : les anciens critères du `L100c` sur la feinte passent au `L100e`.
- **Hors de la décision** : loi du duel et constantes, à soumettre avant code ; « fixer le gardien » et « frapper tôt », proposés en phase 4 après diagnostic, à soumettre.
- **Risque** : porte 3 retardée d'un lot pour des situations peu fréquentes (environ deux tirs en face-à-face par match).
- **Statut** : validée par le propriétaire le 27/12/2026.

### DEC-312 — Délégation : enchaîner les tickets sans solliciter (propriétaire, 27/12/2026)

- **Date** : 27/12/2026 (pendant le `L100e`, avant sa série)
- **Décision** : « Finis ce ticket puis enchaîne automatiquement avec les tickets suivant. Je valide automatiquement les recommandations des experts donc enchaine sans me solliciter jusqu'à indication contraire »
- **Portée** : `v2-realisme/L100e` et les tickets suivants, dans l'ordre des phases, jusqu'à indication contraire. Recommandations de l'expert et de Fred, niveau 3 compris, appliquées et rapportées.
- **Hors de la délégation** : la fusion dans `main`, toujours sur « GO » explicite ; les critères d'arrêt, les portes, les deux verdicts et le verrou, inchangés.
- **Statut** : validée par le propriétaire le 27/12/2026. **Terminée le 29/12/2026**, à la clôture du `L205`, sur sa décision : « J'accepte et je reprends le contrôle des tickets et des décisions ». À partir du ticket suivant, réserves et décisions de niveau 3 lui sont de nouveau soumises, et aucun ticket ne démarre sans son accord.

### DEC-313 — `L100e` : le porteur compte le prix du plongeon et peut choisir d'éliminer le gardien (Fred, niveau 3 ; délégation DEC-312)

- **Date** : 27/12/2026 (après le diagnostic, avant le code)
- **Ticket** : `v2-realisme/L100e` ; concerne D-105, D-110, `L106`, `L27`, `L21`, `L150`, `L165`
- **Question** : Q1 positif, Q2 ambigu : coder la loi 2, la loi 1 seule, ou garder la dette ?
- **Contexte** : 300 matchs, graines 6 500 à 6 799. Q1 1,06 à 1,08 par match ; Q2 0,16 [0,12 ; 0,21] (seuils 0,05 et 0,2) ; possessions au contact 1,08 → 0,445 par match, soit 0,56 → 0,23 pour un tir seul face au gardien (plafond 0,278).
- **Décision** : loi 2 telle que mesurée, prévision pas à pas dans `gardien.py`, lois du contact et du duel partagées avec `match`. `arrival_s` lit le temps au sol, transmis pour le gardien seulement. Aucune constante, aucun goût du risque ajouté.
- **Justification** : le porteur ignore le prix et le gain d'un duel que le moteur joue déjà ; la loi réduit les contacts et les rapproche du réel.
- **Alternatives rejetées** : loi 1 seule (il fuirait) ; dette ; forme fermée (autre loi, non mesurée) ; tir dans le but vide compté (non mesuré).
- **Risques** : effet cumulé de Dribbling (choix et réussite), sans repère réel, relu à la porte 4 ; gardien compté aussi par la gêne (dette, `L21`) ; élimination sous-estimée ; loi, seuils et avis du même auteur.
- **Critère d'arrêt** : critères 1 à 5 révisés de la fiche, 300 matchs par moteur ; un manqué : retrait, sans seconde version ; buts entièrement au-dessus de + 1,0 : arrêt et diagnostic.
- **Porteurs** : D-105 confirmée au `L27`. Dettes neuves : D-118 (ballon à peine pris près du gardien, `L150`), D-119 (joueur de champ au sol cru debout, `L165`), D-120 (gardien compté par la gêne et par le plongeon, `L21`).
- **Statut** : appliquée sous la délégation DEC-312 (« Je valide automatiquement les recommandations des experts », 27/12/2026) ; **loi retirée le 28/12/2026, DEC-316**.

### DEC-314 — `L100e` : la garde « seul à 8 m, il tire » n'est pas réécrite sans mesure (Fred, niveau 3 ; délégation DEC-312)

- **Date** : 28/12/2026 (loi codée, avant la série)
- **Ticket** : `v2-realisme/L100e` ; concerne D-27, D-110, `L37`, `ATT-02c`, `L106`
- **Question** : la loi 2 fait échouer une garde permanente : défaut de la loi, ou scène à réécrire ?
- **Contexte** : à 8 m, notes neutres, tir 0,401 contre conduite 0,489. Seul face au gardien, de 6 à 9 m, part des tirs 0,51 → 0,37 et des contacts 0,20 → 0,37. Réel, toutes distances : 0,111 duel pour un tir. Le plafond 2b mélange « seul » et « pas seul ». La loi ne compte pas le choc avec le gardien au sol (`match._resolve_player_collisions`), effet non mesuré.
- **Décision** : garde et test de Decisions inchangés jusqu'à deux mesures. M1 : scène jouée, 1 000 graines par bras. M2 : fréquence seul à 10 m ou moins, moteur contre StatsBomb, règle de refus du contrat. Les deux tenues : scènes réécrites, critère 2d ajouté, série. M2 refusée : retrait. M1 seule manquée : une correction (contourner le corps du gardien au sol, rayons existants) si le bras sans choc la justifie, avec diagnostic refait ; sinon retrait.
- **Justification** : la garde vient d'une demande du propriétaire et le réel global la soutient ; l'auteur de la loi ne la réécrit pas sur son seul avis.
- **Alternatives rejetées** : réécriture immédiate ; correction sans cause mesurée ; retrait immédiat ; série sans contrôle de la bande ; marge ou baisse de q.
- **Risques** : peu de cas dans M2 ; mesures et règles du même auteur que la loi (relues par le contrôleur de sonde, vérifiées par l'expert).
- **Critère d'arrêt** : tableau M1 / M2 de la fiche ; puis critères 1 à 6 et 2d ; un critère 1 à 5 ou 2d manqué : retrait.
- **Statut** : appliquée sous la délégation DEC-312 ; **loi retirée, garde d'origine conservée (DEC-316)**.

### DEC-315 — `L100e` : M1 seule décide de la loi, 2d juge les occasions gâchées (Fred, niveau 3 ; délégation DEC-312 ; modifie la DEC-314)

- **Date** : 28/12/2026 (M1 en cours, sortie non lue ; 80 graines d'essai connues)
- **Ticket** : `v2-realisme/L100e` ; concerne DEC-313, DEC-314, `L37`, `L106`
- **Question** : M2 ne peut pas trancher ; qui juge la garde « seul à 8 m, il tire », et que devient 2d ?
- **Contexte** : à 10 m ou moins, 28 tirs réels comparables en 377 matchs, et StatsBomb ne dit pas si le duel était seul. Selon le dénominateur, le refus est impossible ou acquis d'avance. L'ancien 2d avait le même défaut.
- **Décision** : M2 est descriptive. M1 tenue : série, garde encore rouge ; garde réécrite seulement si 1 à 5 et 2d sont tenus, sans arrêt au 6. M1 ambiguë après 4 000 graines : retrait. M1 manquée : une correction (corps du gardien au sol) si elle est permise, avec contrôles refaits et M1 tenue ; sinon retrait. Nouveau 2d : possessions seul face au gardien à 10 m ou moins, part avec but de son équipe dans les 4 s, après moins avant ; baisse établie : retrait. Fréquence des duels seul : rapportée sans verdict.
- **Justification** : aucun repère réel dans la bande ; une hausse des duels est attendue (2c), une perte d'occasions ne l'est pas ; aucun seuil nouveau.
- **Alternatives rejetées** : troisième dénominateur ; hausse tolérée sans source ; retrait immédiat (perd la baisse des contacts, 1,08 → 0,445 possession par match) ; garde réécrite avant la série.
- **Risques** : réalisme du choix à 8 m non prouvé ; 2d ne voit qu'une forte baisse (environ 0,18) ; loi et règles du même auteur.
- **Critère d'arrêt** : M1, puis 1 à 6 et 2d ; un critère 1 à 5 ou 2d manqué : retrait.
- **Statut** : appliquée sous la délégation DEC-312 ; **loi retirée, question sur la garde sans objet (DEC-316)**.

### DEC-316 — `L100e` : loi 2 retirée, duel avec le gardien en dette (Fred, niveau 3 ; délégation DEC-312, sauf le point 3)

- **Date** : 28/12/2026 (après la série)
- **Ticket** : `v2-realisme/L100e` ; concerne DEC-311, DEC-313 à DEC-315, D-110, D-118 à D-120, `L25`, `L56`, `L106`, `L144`
- **Question** : que devient le duel après le critère 1b manqué, et la porte 3 peut-elle se jouer sans lui ?
- **Contexte** : 300 matchs par moteur, graines 6 800 à 7 099, cloud. 1b : 63 plongeons prévus sur 143, 0,441 [0,362 ; 0,521] pour 0,50 exigés. Lecture après coup : plongeons prévus 0,730 → 0,210 par match ; plongeons après un choix jugé sans contact 0,070 → 0,143, mais sur 537 → 890 conduites jugées sans contact, soit 3,9 → 4,8 % : dégradation de la prévision non établie (relecture de clôture, réserve A1 de l'expert, 28/12/2026).
- **Décision** : (1) retrait, règle écrite avant la série ; moteur `e4d0bf49`. (2) D-110 portée par le `L25`, rendez-vous à la porte 4 ; D-118 inchangée, D-119 et D-120 réécrites ; aucun ticket créé. (3) Le `L56` démarre ; la série du `L106` attend la réponse du propriétaire : porte 3 sans le duel, métrique 6 incomplète ?
- **Justification** : critère d'arrêt appliqué tel quel ; la DEC-311 n'est pas satisfaite par un essai retiré, et les portes sont hors de la délégation.
- **Alternatives rejetées** : relire 1b ; seconde version ; lever seul le blocage du `L106` ; porteur `L27` (contrôle) ou `L21` (gêne).
- **Risques** : l'attaquant ignore le plongeon jusqu'à la phase 4 ; porte 3 lue avec trop de plongeons ; loi, seuils et avis du même auteur.
- **Critère d'arrêt** : au `L25`, prévision jugée par le taux de plongeons parmi les conduites jugées sans contact, hausse établie : aucune loi (remplace « sans cause nommée des plongeons non prévus » ; réserve A1 de l'expert, acceptée par délégation DEC-312).
- **Statut** : points 1 et 2 appliqués (règle écrite ; délégation DEC-312), à rapporter ; point 3 tranché par le propriétaire le 28/12/2026 : « oui, on joue la porte 3 sans le dribble » (dérogation à la DEC-311 ; métrique 6 incomplète, sans verdict pour les gestes contre le gardien ; reprise au `L25`, phase 4).

### DEC-317 — `L56` : tête au but par la loi du choc, gardien sorti dans le jeu de tête (Fred, niveau 3 ; délégation DEC-312)

- **Date** : 28/12/2026 (avant le code)
- **Ticket** : `v2-realisme/L56`, découpé en `L56a` et `L56b` ; concerne D-78, D-79, D-81, D-83, DEC-229, DEC-230, DEC-249, DEC-250, DEC-310, `L58`
- **Question** : quelle loi pour le tir de la tête, et le gardien hors de sa surface dispute-t-il le ballon de la tête ?
- **Contexte** : tir de la tête joué à 30 m/s, du sol, sans Heading. Réel (StatsBomb, Ligue 1 2015/16, 377 matchs) : 10,2 m/s contre 19,5 au pied, 9,7 % de buts.
- **Décision** : `L56a` : vitesse totale du choc et hauteur du contact lues par toutes les lois du tir ; tir impossible non proposé ; visée et côté inchangés ; écart × S / S_REF ; rotation non comptée. `L56b` : gardien hors de sa surface traité en joueur de champ aux cinq endroits du jeu de tête. D-81 : étape réelle seule, règle écrite avant lecture.
- **Constantes** : contexte « tête au but » Heading 0,7, Finishing 0,3 (proposition du `L14` ; repère réel non trouvé).
- **Alternatives rejetées** : vitesse réelle codée en dur ; visée vers le bas ; écart élargi pour rejoindre les cadrés réels ; gardien exclu du duel ; lot unique ; correctif de D-81 ici.
- **Risques** : Finishing sans effet sur les buts (visée réglée pour 30 m/s) ; tirs de la tête plus rares ; cumul de Heading ; cadrés trop nombreux ; loi et critères du même auteur.
- **Critère d'arrêt** : A1 à A8, B1 à B3 ; un critère manqué : arrêt, sans retouche.
- **Porteurs** : D-78 et D-81 au `L58` (porte 4) ; D-79 au `L56a`, sinon porte 3.
- **Statut** : appliquée sous la délégation DEC-312 (« Je valide automatiquement les recommandations des experts », 27/12/2026), à rapporter au propriétaire.
- **D-81, lue le 28/12/2026** : D = + 12,2 points [+ 10,8 ; + 13,6], ambiguë ; dette inchangée (`mesures/L56-d81-reel.log`).

### DEC-318 — `L56a` : loi de la tête au but non gardée, reprise après les centres (Fred, niveau 3 ; délégation DEC-312, sauf le point 4)

- **Date** : 28/12/2026
- **Ticket** : `v2-realisme/L56a`, `L56b` ; concerne DEC-316, DEC-317, D-79, D-83, `L39`, `L58`, `L106`, `L161`
- **Question** : la scène de la tête au but manque deux critères (A3, A5) à cause d'un ballon reçu trop lent : corriger le centre maintenant, déplacer le lot, livrer quand même, ou clore sans code gardé ?
- **Contexte** : ballon reçu à 9,1 m/s à l'horizontale au contact (522 contacts, 300 matchs, cloud) ; en vitesse moyenne de vol, 12,3 m/s pour un centre de 30 m contre 19,3 au réel (1 502 têtes au but, StatsBomb), environ 1,5 fois trop lent ; tir possible sur 29 % des contacts ; 31,4 % de buts. En calcul d'essai, ballon × 1,8 : tir possible sur 95 %, buts 20,2 %, cadrés 41,0 % (réel 31,3), contrés 20,9 % (réel 10,2) (`mesures/L56a-scene-1.log`, `L56a-essai-ballon.log`).
- **Décision** : (1) `L56a` clos sans code gardé ; loi, tests et scène conservés en patch dans `mesures/`, aucun ticket créé. (2) Dettes D-121 (ballon en l'air dosé comme une passe au sol, porteur `L39`, premier pas), D-122 (tête au but jouée avec la loi du pied, porteur `L39`, ticket créé à sa clôture, avant le `L58`), D-123 (contre à hauteur de tête, porteur `L58`). (3) `L56b` maintenant, référence `e4d0bf4948f0d48e`, avec le plancher sous la racine de `possession.header_clearance_launch`, codé d'abord ; note de Heading du gardien : absente de la base (0 sur 52), le moteur lit 60, contre 52,4 en moyenne pour les joueurs de champ (`mesures/L56b-note-heading.log`), simplification déclarée, jamais déduite de Jumping Reach ni d'Aerial Reach (complété le 28/12/2026, réserve A1 de l'expert au `L56b`). (4) Question au propriétaire avant la série du `L106`, jointe à celle de la DEC-316 : jouer la porte 3 avec la tête au but encore au sol et à 108 km/h ?
- **Reprise de la tête** : nouveau critère **A0**, avant la scène : vitesse moyenne du ballon reçu, médiane entre 16,9 et 21,6 m/s à longueur comparable, sinon pas de scène ; A1 à A4, A6 et A7 gardés ; A5 : bande 4,9 à 19,4 % gardée, buts pondérés par les distances réelles ; A8 : seuil 0,5 gardé, « avant » remesuré après le `L39` ; photos nouvelles. Un second échec compte comme deuxième ticket sans code gardé (limite de trois, DEC-256).
- **Reprise complétée après la revue de l'expert** (réserve A2, 28/12/2026, acceptée sous la délégation DEC-312) : même A0 tenu, A5 est prévu entre 20 et 23 % de buts pour 19,4 au plus, et A3 est à sa borne. Donc, avant la scène : (a) A0 lu par origine (centre en jeu 18,1 m/s, corner 21,1, coup franc 19,3) et par tranche de longueur ; (b) valeur attendue de chaque critère si la loi marche ; (c) diagnostic sans code des cadrés et des buts par distance, cause nommée. A5 garde sa bande, buts par tranche de distance rapportés, et moins de buts au-delà de 10 m qu'à moins de 6 m (réel : environ 4,5 contre 27 %). Interdit : élargir A5, ou l'écart de tir pour y entrer.
- **Justification** : critère d'arrêt appliqué tel quel ; la cause est en amont, déjà rangée en phase 4 ; la corriger seule ne suffirait sans doute pas.
- **Alternatives rejetées** : corriger le centre en phase 3 (systémique, contenu du `L39`) ; déplacer le lot (dérogation du propriétaire) ; livrer malgré l'échec ; élargir A5. Interdits au `L39` : multiplier par 1,8, coder 16 ou 19,3 m/s en dur, régler la vitesse sur les buts de la tête.
- **Risques** : tête au but à 30 m/s, du sol, jusqu'en phase 4 ; cadrés et contrés peut-être encore trop nombreux après le `L39` ; loi et critères du même auteur (l'expert relit A0 et A5).
- **Critère d'arrêt** : à la reprise, A0, puis A1 à A8 ; `L56b` : B1 à B3.
- **Statut** : points 1 à 3 appliqués sous la délégation DEC-312, à rapporter ; point 4 en attente du propriétaire, question reformulée dans la DEC-319.

### DEC-319 — Têtes variées, arrêt du gardien sur tir (pied, rebond, suite), fréquences réalistes (Fred, niveau 3 ; délégation DEC-312 ; rangement du lot : propriétaire)

- **Date** : 28/12/2026
- **Ticket** : `v2-realisme/L56a` ; concerne DEC-307, DEC-309, DEC-317, DEC-318, D-83, D-116, D-122 à D-125, `L32`, `L39`, `L58`, `L82`, `L106`, `v2-modele-de-frappe/01`
- **Demandes du propriétaire (28/12/2026)**, mot pour mot :
  1. « Pense aux diversités des têtes, qui partent en hauteur, tête piquée avec rebond ou pas, croisée, décroisée, cadrée, non cadrée, poteau, barre, claquette gardien qui met en corner, gardien qui bloque, qui repousse, etc tout doit être possible »
  2. « D'ailleurs les réactions des gardiens par rapport aux rebond sont particulières dans la réalité, c'est piegeux et certains se font surprendre »
  3. « Les poteaux, barres, rebonds, le fait que le gardien soit surpris (repousse plutôt que bloque par exemple) doivent avoir des fréquences réaliste »
  4. « Inclu également les arrêts du pied du gardien car parfois c'est la meilleure solution, pareil toujours a fréquence réaliste »
- **Question** : où ranger ces comportements, selon quelle loi, et comment écrire les fréquences sans régler avant `L80` ?
- **Contexte** : issues déjà possibles : but, à côté, au-dessus, poteau, barre, contré, capté, repoussé, claqué en corner, relâché ; côté croisé ou décroisé. Absents : tout rebond d'un tir cadré avant la ligne (pied et tête), arrêt du pied, parade qui repart à sa hauteur, gardien surpris. Livré seul, un rebond aiderait aujourd'hui le gardien (il ralentit le ballon, rien d'autre ne change pour lui). Réel (StatsBomb, 377 matchs) : pied 10,6 % des arrêts [9,3 ; 11,9], 25,8 % en face-à-face, 0 sur 428 au-dessus de 1,5 m, presque jamais bloqués ; montants 1,8 % des tirs du pied, 3,7 % des têtes. Moteur (100 matchs, PC, avant le `L100a1`) : montants non rentrés 2,9 % des tirs ; environ 2,5 % sur le moteur actuel (deux séries de 100 du `L100c`, cloud). Captés : 56,6 % des arrêts [54,5 ; 58,7] sur le moteur actuel (`L100c-comparaison.log`, 300 matchs, cloud), contre 37 à 48 % au réel tous arrêts, 42 à 54 % des mains seules, selon la définition.
- **Décision** :
  1. **Tête haute, piquée, avec ou sans rebond** : au contrat de reprise de la tête (D-122). Le point 5 de la loi devient : « Visée et choix du côté inchangés. Une tête dont la trajectoire touche le sol avant la ligne y rebondit, par la physique du ballon. La tête piquée naît de l'écart de direction ; piquer volontairement n'est pas modélisé. » A2 : l'évaluation compte rebond et ralentissement, au moins 5 des 20 positions avec 20 % de rebonds ou plus. A3 : vitesse moyenne du contact à l'arrivée, rebond compris. A5 : buts avec et sans rebond rapportés à part. **A9, nouveau, présence** : sur environ 10 000 tirs en scène, chaque issue au moins 10 fois, sur au moins 3 contacts : hauteur à la ligne sous 0,6 m, de 0,6 à 1,5 m, au-dessus ; cadrée et non cadrée avec rebond ; croisée, décroisée ; à côté, au-dessus, poteau, barre, contrée, dévissée ; captée, repoussée, claquée en corner, relâchée, but. Issue absente : arrêt, cause cherchée, aucun réglage.
  2. **Tir du pied qui rebondit** : `v2-modele-de-frappe/01` (D-124).
  3. **Arrêt du gardien sur tir : un seul lot**, proposé en première partie du `L58`, après le `L32` et la reprise de la tête (D-125). Principe : chaque partie du corps part de sa place de garde, la première arrivée joue le ballon ; Reflexes règle le temps restant et la correction après un rebond ; la marge (avance sur le ballon) décide entre capter, repousser et claquer, et **remplace** la chance de but et l'excentrement ; Handling pour les mains seulement ; pied et corps dévient le ballon, jamais capté ; le pied se partage la portée debout, il ne l'agrandit pas ; la parade repart à sa hauteur.
  4. **Fréquences réelles : contrôle avant `L80`, jamais réglage ; objectif final au `L82`.** Par tir non contré (montants, de la moitié au double du réel) et par arrêt (encadrement selon les définitions), pied et tête à part.
  5. **`L106`** : relevé sans code, témoin et sans verdict : suites des arrêts par distance et hauteur, montants, arrêts du pied notés « 0 par construction ». Captés, lus par distance de tir et sur 300 matchs (± 2,1 points ; ± 3,7 à 100) : 48 % (tous arrêts) et 54 % (mains seules) sont des plafonds ; sous 48 %, aucun excès établi ; entre les deux, l'excès peut venir du seul manque du pied, sans le prouver ; intervalle entièrement au-dessus de 54 % : la prise des mains est aussi trop facile. **C'est déjà le cas du moteur actuel** : le lot du gardien doit corriger la prise des mains, pas seulement ajouter le pied.
  6. Deux dettes, aucun ticket. `L56b` inchangé.
- **Constantes** : aucune ici. À prévoir au lot du gardien : place de garde des mains, vitesses de la main et de la jambe (non trouvées), à soumettre au propriétaire.
- **Alternatives rejetées** : probabilité « trompé » ou malus de rebond ; pied tiré au sort selon la part réelle ; retouche des parts d'arrêt ou des montants ; attribut propre au pied ; Anticipation ou Concentration ; lot du gardien avec des tirs à 30 m/s pour 19,5 au réel ; après la calibration.
- **Risques** : gardien trop simple jusqu'à la phase 4 ; rebond trop facile pour lui entre la reprise de la tête et le `L58` ; effet cumulé de Reflexes (toucher et capter) ; effet de Handling réduit, à remesurer ; fréquence réelle des rebonds devant le gardien non trouvée ; loi et critères du même auteur.
- **Critère d'arrêt** : reprise de la tête, A0 à A9. Lot du gardien, en scène appariée : rebond loin, aucun effet ; rebond à moins d'une réaction, arrêts et part captée en baisse ; Reflexes 60 → 85 réduit cette perte ; tir sans rebond inchangé. F1 : part du pied en baisse quand le ballon monte ou part de plus loin. F2 : aucun pied au-dessus de 1,5 m. F3 : aucun arrêt du pied capté. F4 : seuils d'A2. F5 : même loi avec et sans le pied, mêmes tirs sans rebond, ballons bas et proches : hausse établie des arrêts = portée comptée deux fois, arrêt ; baisse établie : arrêt aussi. F6 : tirs du pied seulement, part du pied entre 6,0 et 24,1 % des arrêts (moitié et double de 12,1), aux poids réels de distance et de hauteur ; têtes en témoin (2,6 % au réel, 9 cas) ; aucune constante ajustée sur F6. F7 : plus haute en face-à-face. Un manqué : arrêt, sans retouche.
- **Statut** : points 1, 2, 4 et 6 appliqués sous la délégation DEC-312, à rapporter ; loi du point 3 retenue comme principe, à relire au lancement ; **rangement du point 3 et point 5 tranchés par le propriétaire le 28/12/2026 : « Option 1 »** (arrêts du gardien refaits d'un seul bloc en phase 4, porte 3 jouée sans eux avec le relevé témoin ; dérogation à l'ordre des phases pour ce seul lot). Porte 3 sans le duel : tranchée le même jour (DEC-316). Contexte, point 5, F5 et F6 corrigés après la revue de l'expert (réserves A1 et A3, 28/12/2026, acceptées sous la délégation DEC-312).

### DEC-320 — Ligne défensive alignée (`L202`), en tête de la phase 4 (propriétaire)

- **Date** : 28/12/2026
- **Ticket** : `v2-realisme/L202` ; concerne D-87, D-86, DEC-256, DEC-272, DEC-276, `L27`, `L45`
- **Question** : l'alignement de la défense reste un défaut visible à l'écran, et trois tickets n'ont donné aucun code : attendre le réexamen du `L27`, ou le reprendre autrement en tête de la phase 4 ?
- **Contexte** : constat du propriétaire, « des défenseurs qui restent 2-3 mètres derrière la ligne et qui remettent tous les attaquants adverses en jeu » ; ballon à 25-40 m, un défenseur à plus de 3 m derrière la médiane 50,0 % du temps contre 13,0 % au réel.
- **Décision** : ticket `L202` créé, premier de la phase 4, après la porte 3 ; il commence par un diagnostic sans code moteur sur une autre hypothèse (la ligne réglée sur ses voisins et son meneur, tous rôles ensemble). Dérogation à la limite de trois tickets sans code gardé (DEC-256) et à l'ordre des phases, pour ce seul ticket.
- **Alternatives rejetées** : attendre le `L27` ; borner le marqueur à la ligne (DEC-272).
- **Risques** : hypothèse non vérifiée ; un quatrième échec possible.
- **Critère d'arrêt** : celui du `L202`.
- **Statut** : décision du propriétaire du 28/12/2026 : « oui, l'alignement en tête de phase 4 ».

### DEC-321 — Ordre interne de la phase 4, bloc « cœur du jeu » en tête (Fred, niveau 3 ; propriétaire)

- **Date** : 28/12/2026
- **Ticket** : `v2-realisme/L136` ; concerne DEC-082, DEC-098, DEC-265, DEC-274, DEC-275, DEC-280, DEC-285, DEC-309, DEC-318, DEC-319, DEC-320
- **Question** : dans quel ordre jouer la phase 4, et où recaler le risque de passe ?
- **Contexte** : demande du propriétaire du 28/12/2026 : « Bref le coeur du football, le jeu, les combinaisons, les passes, le chantier le plus important ». Bloc placé après le L202. DEC-274 et DEC-285 mettaient « aller au bout de sa course » au premier rang.
- **Décision** : mesures sans code (ATT-02c, diagnostic L202, COUV-01) ; L202 ; D-107/D-108 ; bloc L45, L190, L48, L167, L39, L157, L46, L47, L27, L72 ; « aller au bout de sa course », « largeur de la forme », L150, L21, fiche 33 du L41 si reprise, recalage unique du risque de passe, L11, L165, L40d, L40c, L161 ; L28, L24, L25, frappe/01, L30, L31, L32, L83, L84, « dégagement », tête au but, L58, L49 si repris, L144. La part « temps d'arrivée » du L165 passe avant le correctif du L190 si son diagnostic la désigne. Manques ajoutés aux fiches L157a, L190, L39, L48, L72 et L49, sans ticket nouveau.
- **Justification** : dépendances écrites ; le ballon levé dépend de la table du risque ; un receveur sans temps au contrôle ne montre pas ses notes.
- **Alternatives rejetées** : recalage avant le bloc (à refaire) ou en fin de phase (L40c et L161 réglés sur une table fausse) ; L27 après L72 (profils jugés sous une pression irréelle) ; tout le L165 avant le bloc (cause non établie) ; L150 avant L48 (places à la perte encore changées ensuite).
- **Risques** : bloc construit avec une table prudente ; L27 trop chargé ; pertes derrière les latéraux ; charge de course ; hésitations visibles plus longtemps.
- **Critère d'arrêt** : critère propre à chaque lot ; alerte de batterie confirmée sur les graines 100 à 199 ; course des attaquants au-dessus de 1,6 fois Bradley 2009 ; visionnage sans effet après L39 ou L72 ; recalage : critère de la DEC-265.
- **Niveau** : 3. **Statut** : bloc en tête de la phase 4 et retour du `L72` avant la calibration (remplace la DEC-082 pour ce lot), validés par le propriétaire le 28/12/2026 : « oui aux cinq points », sur l'annonce « Fred vérifie l'ordre exact avant que je l'inscrive » ; ordre exact inscrit à ce titre au `L136`. Trois rangements validés par le propriétaire le 28/12/2026 : « oui, comme Fred sur les trois rangements » : « aller au bout de sa course » après le bloc (remplace le premier rang des DEC-274 et DEC-285) ; fiche 33 du `L41` reprise (remplace la DEC-098 pour elle seule) ; `L49` avant la porte 4 (remplace la DEC-082 pour ce lot).

### DEC-322 — Références de la porte 3 rejouées dans le cloud ; référence `L188` de la course rapide et des ballons libres (Fred, niveau 3)

- **Date** : 28/12/2026 (avant toute série de référence de la porte 3)
- **Ticket** : `v2-realisme/L106` ; concerne DEC-214, DEC-215, DEC-254, DEC-256, DEC-294, DEC-301
- **Question** : quelles références rejouer dans le cloud, et garde-t-on le déplacement provisoire vers le `L188` ?
- **Contexte** : à graine égale, un match diffère entre le PC et le cloud. Le déplacement vers le `L188` devait être redécidé après le `L195`. Le `L195` l'a laissé presque inchangé : ballons libres 125,3 → 125,1 ; course rapide des neuf postes entre − 4,4 et + 2,6 %. Contre la porte 1, la course rapide reste plus basse de 7,9 à 15,9 % selon le poste.
- **Décision** : (1) mêmes révisions, mêmes graines, dans le cloud : `236986c` (0 à 199), `fb274824` (100 à 199), `d26dc1aa` (0 à 99). Changement de machine, pas de référence. (2) Le `L188` devient la référence définitive de la ligne 9 et des ballons libres ; les gardes DC et MDC gardent `6d52f4a0` (DEC-287, DEC-289). Un retour vers la porte 1 n'est pas une dégradation. (3) Aucun déplacement pour D-82. (4) Contrôle de l'instrument D-82 contre le banc cloud, match par match, au lieu des valeurs du PC.
- **Justification** : la baisse vient de la lecture des passes devenue juste (DEC-214), pas du défaut corrigé au `L195`.
- **Alternatives rejetées** : comparer cloud et PC ; revenir à la porte 1 pour la course rapide (rouge sur une dette déjà acceptée) ; prendre le `L195` comme référence de dérive (efface la dérive de la phase 2).
- **Risques** : une petite part du défaut d'avant le `L195` reste dans la référence ; valeurs du candidat déjà presque connues.
- **Critère d'arrêt** : empreintes différentes avec et sans sonde, série refusée ; point 2 refusé, ligne 9 relue contre `236986c`, sans nouvelle série.
- **Statut** : point 1 : règle écrite (DEC-301) ; point 2 validé par le propriétaire : « oui aux cinq points » (28/12/2026), à la question du contrat : « La course rapide serait comparée au moteur du 21 décembre, pas à celui de la porte 1 ».

### DEC-323 — Contrat de la porte 3 (Fred, niveau 3)

- **Date** : 28/12/2026 (avant toute série du candidat de la porte)
- **Ticket** : `v2-realisme/L106` ; concerne DEC-256, DEC-257, DEC-260, DEC-265, DEC-279, DEC-294, DEC-316, DEC-319, DEC-320
- **Question** : quelles lignes jugent la porte 3, contre quelles références, avec quelle règle au ras des seuils ?
- **Contexte** : duel avec le gardien et arrêts refaits en phase 4 (propriétaire, 28/12/2026 : « Option 1 » ; « oui, on joue la porte 3 sans le dribble ») ; Marking et One on Ones au ras de 15 % ; D-82 à environ − 23 % contre la porte 1.
- **Décision** : 8 lignes de défense contre `d26dc1aa`, 12 lignes de dérive contre la porte 1 (ligne 9 contre le `L188`), 3 lignes du gardien, fidélité avec une règle unique (perte rouge seulement si elle est établie et confirmée) ; manques connus en lecture seule ; contrôle du gardien en match réduit à Reflexes et One on Ones.
- **Justification** : chaque ligne change une décision ; aucune ne vise un volume.
- **Alternatives rejetées** : porte 2 rejouée en entier ; exception par attribut ; série « avant » des face-à-face ; sept contrôles séparés.
- **Risques** : batterie du candidat presque connue ; puissance faible sur One on Ones, la couverture du presseur et le hors-jeu ; règles et avis du même auteur.
- **Critère d'arrêt** : premier rouge confirmé : arrêt et retour au propriétaire, aucun correctif dans le `L106`.
- **Décisions liées, même réponse** : (a) SkillCorner et Metrica téléchargés (environ 2 Go, hors Git) ; si notre pressing fait au moins aussi bien que ces matchs, ils deviennent la référence de D-82, sinon la porte 1 reste la règle ; résultat montré au propriétaire avant la mesure du candidat. (b) Recalage de la table du risque de passe (DEC-265, point 1) reporté en phase 4, une seule fois ; date avec l'ordre de la phase (DEC-321). (c) Porteurs des dettes restantes : tableau de la partie 4 du projet (`L106-contrat-propose.md`), dont le `L150` avancé en phase 4 et un petit ticket pour D-107 et D-108 après le `L202`.
- **Statut** : validée par le propriétaire : « oui aux cinq points » (28/12/2026).

### DEC-324 — Pressings récupérateurs (D-82) : la porte 1 reste la référence (règle de la DEC-294)

- **Date** : 28/12/2026, 13 h (heure française), écrite avant toute lecture de D-82 sur le candidat de la porte
- **Ticket** : `v2-realisme/L106` ; applique DEC-294 et DEC-323 (a)
- **Question** : juge-t-on les pressings du candidat contre les vrais matchs ou contre la porte 1 ?
- **Contexte** : 100 matchs par moteur (cloud, graines 0 à 99) contre 20 matchs SkillCorner, même définition (`L106-d82-references.log`). Réel : 21,8 % des pressings suivis d'une récupération dans les 5 s. `L164d` : 16,4 %, E = − 24,5 % [− 28,7 ; − 20,0] : vrai défaut. Porte 1 : 20,6 %, E = − 5,3 % [− 10,2 ; + 0,2] : ambigu. Instrument : 0 écart avec le banc sur 200 matchs, après correction du contrôle à 5 s pile (`L106-d82-banc.log`), la définition qui décide inchangée ; demi-intervalle 4,4 points, sous la limite de 12.
- **Décision** : pas de déplacement ; la ligne 4 de la batterie se lit contre la porte 1, sans exception.
- **Justification** : règle écrite d'avance ; le déplacement n'était possible que si le moteur faisait au moins aussi bien que le réel.
- **À retenir pour le `L27`** : l'écart est près du but de l'équipe qui a le ballon (0,07 à 0,09 contre 0,21 à 0,23 au réel) et au milieu (0,15 à 0,16 contre 0,21), pas près du but adverse (0,25 contre 0,22 à 0,26) ; le moteur ouvre 833 pressings par match contre 325, et le jeu s'y arrête bien moins souvent pendant un pressing (4,7 % contre 21,0 %). Lecture par case, sans intervalle propre.
- **Risques** : porteur et presseur du réel tirés d'images partielles (variante à l'image : même résultat) ; Metrica, 2 matchs, donne un réel plus haut (30,2 %), donc un défaut plus grand.
- **Statut** : application d'une règle validée par le propriétaire (« oui aux cinq points », 28/12/2026) ; aucun avis nouveau demandé.

### DEC-325 — Porte 3 rouge : contrôle court de la ligne 2, puis phase 4 ouverte par dérogation (Fred, niveau 3)

- **Date** : 28/12/2026 (après le verdict de la porte 3 et l'attribution de la ligne 2)
- **Ticket** : `v2-realisme/L106` ; concerne D-82, D-84 (b), D-126, dette n° 21, `L136`, `L149`, `L27`, DEC-256, DEC-287, DEC-312, DEC-321, DEC-323, DEC-324
- **Question** : deux rouges confirmés en défense, gardien tenu : quelle suite, et quel porteur pour la ligne 2 ?
- **Contexte** : ligne 2 + 8,3 % [+ 7,0 ; + 9,5] sur 200 graines, `L164c2` désigné (+ 10,1 % [+ 8,2 ; + 12,0]). D-82 : − 21,2 % et − 23,2 % contre la porte 1, sans correcteur en phase 3. Le suivi du pressing se décide sur un rayon de 15 m, sans engagement (`defense.py`, `FOLLOW_M`) ; pendant une passe, son centre est le point de réception, qui lit la loi du virage. Aucune option ne rend la porte verte.
- **Décision** : (1) un contrôle sans code moteur, en phase 3 : quel lecteur de la loi porte la hausse, et le point de réception est-il moins juste. (2) Erreur du point établie : correctif à la cause, puis parties A, B, D, G1 et G2 rejouées. (3) Sinon, ou une fois le correctif jugé : phase 4 ouverte par dérogation à la règle 1, pour les seuls rouges restants parmi ces deux, jusqu'à la porte 4. (4) D-126 au lot « aller au bout de sa course », D-82 au `L27`, bloquantes à la porte 4 ; ordre de la phase 4 inchangé. (5) Aucune fusion de la phase 3 dans `main`.
- **Justification** : D-82 impose une décision écrite dans tous les cas ; le point de réception sert aussi au receveur, donc au bloc « cœur du jeu ».
- **Alternatives rejetées** : dérogation sans contrôle ; lot avancé en tête (contraire à la DEC-321) ; retrait du `L164c2` (porte toujours rouge, choix faux rendus) ; marge ou durée minimale sur le suivi (rustine).
- **Risques** : assouplit une phrase du projet de contrat, du même auteur (« Tout autre rouge confirmé : arrêt, sans dérogation demandée », `L106-contrat-propose.md`) : à dire au propriétaire ; pressing trop peu payant pendant le bloc ; branche longue.
- **Critère d'arrêt** : un seul contrôle, un seul correctif. Ligne 2 au-dessus de + 5 % contre `d26dc1aa` ou batterie hors bande après correctif, confirmée : retrait, D-126 au lot. En phase 4, ligne 2 relue à chaque lot systémique, + 5 % confirmé contre le candidat : arrêt. L'une des deux dettes encore rouge à la porte 4 : pas de phase 5.
- **Statut** : validée par le propriétaire le 28/12/2026 : « Oui, fais le contrôle court puis ouvre la phase 4 », à la question « Acceptez-vous que je fasse ce contrôle court, avec correction si la cause est nette, puis que j'ouvre la phase 4 malgré ce qui reste rouge ? ». Contrôle : `v2-realisme/L203`.
- **Résultat du contrôle (28/12/2026, 504 matchs, cloud)** : positif. Ancienne loi rendue au seul point de réception : ligne 2 − 7,1 points [− 9,0 ; − 5,2] ; lecteurs de passe et défense non désignés. Point moins juste : 0,63 m contre 0,49 m en moyenne sur le vol, toute la perte dans la dernière demi-seconde (0,91 contre 0,43). Correctif : `v2-realisme/L204`, avant l'ouverture de la phase 4.

### DEC-326 — Point de réception : premier contact réel, un seul calcul (Fred, niveau 2)

- **Date** : 28/12/2026 (avant toute série du `L204`)
- **Ticket** : `v2-realisme/L204` ; concerne D-126, `L167`, DEC-254, DEC-295, DEC-325
- **Question** : par quel calcul remplacer `anticipation.meeting_point`, jusqu'où, et comment juger le résultat ?
- **Contexte** : `meeting_point` exige de passer par un point précis à 1 m du ballon ; erreur de 0,91 m dans la dernière demi-seconde (`L203`, moteur `L164c2`). Le `L101` a écrit `first_touch` sur `ball_track`.
- **Décision** : (1) ballon au sol ou retombé : `receiving_point` lit `first_touch` sur `ball_track`, pour tous ses lecteurs ; `meeting_point` et `_in_reach_by` retirés ; sans contact possible, dernier point du vol sur le terrain. (2) Premier vol inchangé, défaut noté au `L167`. (3) Justesse lue dans le propre jeu de chaque moteur, base rejouée. (4) + 5 % lu sur la moyenne, règle commune des portes.
- **Justification** : mêmes rayon, hauteur et pas que le contact du match ; un seul calcul pour le receveur et le gardien ; aucune constante.
- **Alternatives rejetées** : garder la trajectoire au sol (deux calculs du même contact) ; corriger l'arrondi de la fin (rustine) ; corriger aussi le vol (change le choix des sauteurs) ; juger à jeu inchangé (biais d'un seul côté).
- **Risques** : receveur lancé de côté qui court droit au point et le manque ; point faux mais obéi, invisible dans l'erreur ; vrai écart de 5 à 6 % sur la ligne 2 souvent non vu.
- **Critère d'arrêt** : C1 à C3 du ticket, manqués et confirmés sur 100 à 199 : arrêt, propriétaire. Ligne 2 et batterie : DEC-325, inchangée. Couple d'attributs non déclaré : propriétaire.
- **Niveau** : 2. **Statut** : conditionnelle en cours. Dit au propriétaire avant la série : batterie lue contre le moteur d'avant le ticket, D-82 étant déjà rouge contre la porte 1.
- **Révision (28/12/2026, après constat, avant toute série ; Fred, niveau 3 ; appliquée sous la DEC-312)** : test « aucun ballon perdu, jamais plus tard » non tenu (vrais départs : 1 perdu, 3 gagnés sur 2 414 ; au hasard : 11 perdus, 4 gagnés sur 1 500). Calcul gardé sans compensation d'élan ; test jugé en solde sur des départs neufs (graines 304 à 307), scènes au hasard en témoin ; C1 à C6 inchangés ; vitesse au contact et contrôles ratés relevés sans seuil. Départs neufs : 2 580 passes touchées avant, 2 579 corrigé (2 perdues, 1 gagnée), donc manqué d'une passe ; propriétaire, 28/12/2026 : « Oui, lance la série de 100 matchs ».
- **Résultat (28/12/2026, cloud)** : C1 à C6 tenus, correctif gardé. Fin de passe 0,91 → 0,15 m ; ligne 2 contre `d26dc1aa` + 8,9 → − 1,4 % (graines 0 à 99), + 7,7 → + 0,7 % (100 à 199) ; deux alertes de la batterie (tirs, face-à-face) non confirmées.

### DEC-327 — Phase 4 ouverte par dérogation, D-82 encore rouge

- **Date** : 28/12/2026 (après le résultat du `L204`)
- **Ticket** : `v2-realisme/L204` ; applique DEC-325 (3) et (4) ; concerne D-82, D-126, `L136`, `L27`
- **Question** : la phase 4 peut-elle s'ouvrir après le rejeu partiel de la porte 3 ?
- **Contexte** : parties A, B, D, G1 et G2 rejouées sur le moteur corrigé : la ligne 2 (D-126) est redescendue sous son niveau d'avant la phase 3 ; seul rouge confirmé restant, les pressings suivis d'une récupération (D-82), − 21 et − 23 % contre la porte 1.
- **Décision** : phase 4 ouverte, par dérogation à la règle 1 pour D-82 seul, jusqu'à la porte 4 ; premier lot `methode/ATT-02c`. Ligne 2 relue à chaque lot systémique : + 5 % confirmé contre le moteur du `L204` (2,493 sur 0 à 99 ; 2,533 sur 100 à 199 ; relevés `L204-0-99-trace.json` et `L204-100-199-trace.json`, à apparier par graine) : arrêt. D-82 (`L27`) bloquante à la porte 4 ; D-126, corrigée ici, y est relue. La porte 3 reste rouge : aucune fusion dans `main`.
- **Changement de référence de la ligne 2** : la DEC-325 la lisait contre le candidat de la porte 3 (2,751) ; le moteur corrigé est plus bas, la garde devient donc plus stricte.
- **Statut** : application de la DEC-325, validée par le propriétaire le 28/12/2026 : « Oui, fais le contrôle court puis ouvre la phase 4 ».

### DEC-328 — `ATT-02c` : contrat de fidélité de l'attaque et du physique (Fred, niveau 3)
- **Date** : 28/12/2026 (avant toute série)
- **Ticket** : `methode/ATT-02c` (mesure seule, aucun code moteur) ; complète DEC-278
- **Question** : quelle mesure, quelle méthode et quel découpage pour classer les 21 attributs entre 60 et 85 ?
- **Contexte** : `sonde_profils.with_ratings` ne force ni Acceleration ni Stamina ; Pace, Acceleration et Agility bougent de moins de 15 % par construction ; tirs, centres et têtes rares.
- **Décision** : (1) forçage corrigé et testé avant toute série. (2) `ATT-02c1`, rejeu : Finishing, Long Shots, Crossing, First Touch, Technique, Heading, Jumping Reach, Strength, Balance. (3) `ATT-02c2`, match : Passing, Dribbling, Flair, Decisions, Vision, Off the Ball, Composure, Pace, Acceleration, Agility, Stamina. (4) Taille lue à ± 5 cm, sans vote, son retrait du critère de la porte 4 étant une question au propriétaire (`L144`). (5) Cause « amplitude étroite » ajoutée, distincte de « saturation ». (6) Porteur de Passing : recalage unique du risque de passe si l'effet est dilué, `v2-modele-de-frappe/01` si la frappe change trop peu ; Technique : `L31`.
- **Justification** : le rejeu donne de la puissance aux gestes rares ; le match seul montre les choix, les courses et la fatigue.
- **Alternatives rejetées** : tout en match ; tout en rejeu ; plusieurs attributs par match ; Taille fixe pour tous.
- **Risques** : rejeu aveugle aux choix ; Finishing au ras du seuil sur les cadrés, d'où le vote sur la conversion ; puissance inconnue des courses disputées.
- **Critère d'arrêt** : rejeu différent du match ; Strength ou Decisions non visible ; Composure active sans pression ; sens inverse ou cause inconnue ; 432 matchs (02c1), 1 476 plus 600 hors pilote (02c2).
- **Niveau** : 3. **Statut** : appliquée sous la DEC-312 (propriétaire, 28/12/2026 : « Je valide automatiquement les avis d'experts donc ne me sollicite pas »), sauf la Taille à la porte 4, qui attend sa réponse. Seuils de la DEC-278 inchangés.
- **Amendement (28/12/2026, avant le pilote et toute série, après trois matchs d'essai vus ; contrôleur de sonde et Fred, niveau 3, appliqué sous la DEC-312)** : Balance vote sur la part des contacts perdus qui lui coûtent 0,6 m ou plus (largeur d'un joueur, 2 × `PLAYER_RADIUS_M`) vers là où il court, une seconde après ; sens −, seuils de la DEC-278 inchangés. « Visible » exige aussi au moins 20 cas de moins par match à 85 qu'à 60 (un par joueur de champ) ; sinon « établi, peu visible », effet dilué. Le 15 % étant presque acquis par la formule, c'est ce plancher qui juge. Sans vote : perte et avance moyennes (m), écart de position, contacts qui l'avancent de 0,6 m ou plus, touches lâchées du porteur, nombre de contacts. Rejetés : moyenne en mètres (verdict selon le dénominateur, 38 % de pertes négatives) ; 0,5 m (sans origine, lu à l'essai) ; vote sur la touche lâchée (porteur seul, Dribbling mêlé). Essai vu : 47 à 54 cas par match à 0,5 m à 60, 0 à 85 ; 0,6 m non lu, issue incertaine. Ni 0,6 m ni 20 ne changent après le pilote.
- **Correction (même jour, contrôleur de sonde)** : « Finishing au ras du seuil sur les cadrés, d'où le vote sur la conversion » est démenti par des tirs plantés : l'effet sur les buts est plus petit que sur les cadrés, le vote sur le but est donc le plus sévère. Mesure inchangée.

### DEC-329 — `ATT-02c2` : porteurs des attributs non visibles, cause d'Off the Ball (Fred, niveau 3)
- **Date** : 29/12/2026 (**après** lecture de la série et de l'extension)
- **Ticket** : `methode/ATT-02c2` (mesure seule, aucun code moteur) ; applique DEC-278 et DEC-328 ; concerne D-25, D-27, D-78, D-98, D-127, D-131, `L144`
- **Question** : à quel lot de la phase 4 confier chaque attribut non visible entre 60 et 85, et quelle cause écrire pour Off the Ball ?
- **Contexte** : 1 404 matchs et 360 d'extension. Visibles : Decisions, Vision, Stamina. Établis, peu visibles : Passing, Dribbling, Flair, Composure, Acceleration. Absence démontrée : Off the Ball, Agility. Non tranché : Pace.
- **Décision** : (1) Dribbling et Agility `L25` ; Flair `L72` ; Composure `L157` ; Off the Ball `L45` ; Acceleration et Pace « aller au bout de sa course » ; Passing inchangé (recalage unique du risque de passe). (2) Off the Ball : cause « effet dilué », sortie de la règle figée, avec sa réserve : compteur + 0,8 % [+ 0,1 ; + 1,5] sur la série, − 0,1 % [− 0,8 ; + 0,7] à l'extension ; cause réelle à diagnostiquer à l'ouverture du `L45`, avant son code. (3) Dette unique D-131, aucun ticket (DEC-108). (4) Aucune loi élargie, aucune courbe relevée.
- **Justification** : chaque lot touche la situation que lit la mesure. Le premier arrivé au ballon libre ne le prend pas dans 19 à 29 % des cas ; le point visé (`anticipation.loose_ball_target`) ne lit ni hauteur ni rebond (lu dans le code ; lien avec la perte à diagnostiquer).
- **Alternatives rejetées** : Acceleration au `L25` (ne touche pas les ballons libres) ; Pace au `L28` (receveur, pas chasseur) ; Flair « choix assumé » (décision du propriétaire) ; Off the Ball « mauvais branchement » (attribut lu, compteur plafonné par `CALLER_CAP`) ; une dette par attribut.
- **Risques** : `L45` sans effet sur la mesure d'Off the Ball (`25a` annonce « qui appelle : inchangé ») ; Composure sans porteur si `L157b` n'est pas créé ; « aller au bout de sa course » trop chargé, à découper à sa création ; Agility lue sur un tiers des virages.
- **Critère d'arrêt** : à la clôture de chaque lot porteur, même mesure à 85 contre 60, sonde et seuils de la DEC-278. Off the Ball ou Agility toujours sans effet établi : retour au propriétaire avant la porte 4, pas de seconde version.
- **Niveau** : 3. **Statut** : appliquée sous la DEC-312 (27/12/2026, redite le 28/12/2026 : « Je valide automatiquement toutes les recommandations des experts »), rapportée à la clôture. Hors délégation, en attente au `L144` : Flair compte-t-il comme une tendance à la porte 4 (effet visible exigé) ?

### DEC-330 — `L202` : pas de correction par remontée des défenseurs sans raison à 25-40 m, plafond sous 0,80 m ; D-87 reste en dette (Fred, niveau 3)
- **Date** : 29/12/2026 (règle écrite avant toute lecture du réel avec ces raisons ; amendée une fois après un pilote du moteur)
- **Ticket** : `v2-realisme/L202` (aucun code moteur) ; concerne D-87, D-86 (b), DEC-256, DEC-272, DEC-276, DEC-320, `L27`, `L144`
- **Question** : aligner sur leurs voisins les défenseurs qui n'ont pas de raison d'être bas peut-il assez réduire le retard du plus reculé ?
- **Contexte** : retard 3,58 m contre 1,67 au réel. Raisons lues sur positions et vitesses : ballon à hauteur, course à suivre, porteur tenu, partenaire sorti, ligne pas reformée, attaquant dans le dos. Pilote (36 matchs de 15 min, graines 0 à 35, cloud) : aucune raison 26,5 % [24,5 ; 28,4] ; remontée du dernier homme au plus 0,76 m [0,68 ; 0,85] ; baisse du retard au plus 0,66 m [0,58 ; 0,73] ; passes au plus 8,5 points [7,5 ; 9,6].
- **Décision** : pas de série contre le réel qui décide, pas d'essai, aucun code. Le plafond écrit (0,85 en borne haute) ne fermait pas ; le contrôle d'atteignabilité a échoué (faux réel favorable : 0,26 m [0,18 ; 0,33], positif attendu), ce qui renvoie au propriétaire. Le plafond exact, calculé ensuite, explique cet échec. Confirmation : 36 matchs de 90 min, graines 72 à 107, borne haute exigée sous 0,80 m : **0,59 m [0,55 ; 0,64], tenue**.
- **Portée** : seule la remontée est jugée. Remonter ou redescendre vers la ligne baisserait le retard d'au plus 1,28 m [1,19 ; 1,38] (pilote ; confirmation : 1,19 m [1,12 ; 1,27]). Mais redescendre abaisse la médiane sans faire remonter le dernier homme ni mettre un attaquant hors-jeu (faux gain, `L198`). La clôture ne dit donc pas qu'aucune loi de ligne commune ne peut servir. Piste non établie, transmise au `L27` avec D-86 (b) : les défenseurs trop avancés, à lire avec la hauteur de la ligne.
- **Ce que la clôture n'écarte pas** (réserve A1 de l'expert, mesuré sans critère écrit avant) : à 40-70 m, la même remontée rendrait au plus 0,91 m [0,87 ; 0,96], au-dessus du seuil ; passes avec un attaquant remis en jeu, 27,1 contre 15,5 % au réel, baisse au plus 8,1 points [7,4 ; 9,0] pour 3,1 exigés (majorant ; faux réel favorable : aucun gain).
- **Justification** : à 25-40 m, aucune remontée des défenseurs sans raison n'atteint le seuil du propriétaire, quel que soit le réel.
- **Alternatives rejetées** : abaisser le seuil ; retirer « attaquant dans le dos » des raisons après lecture ; partage de l'excès comme règle ; distances réglées sur le réel ; plafond exact mis à la place de l'ancien après coup.
- **Lecture unique du réel** (20 matchs SkillCorner, règle figée avant, explicative) : avec un attaquant dans le dos, nos derniers hommes sont plus bas que les vrais, 4,15 contre 2,02 m, soit 0,96 m de l'excès [0,82 ; 1,10] pour un repère de 0,64 : **piste renforcée**, mais fragile : pesé par la fréquence du réel, l'écart vaut 0,72 m [0,59 ; 0,86]. Ce n'est pas une cause prouvée : le défenseur, la place des attaquants et le ballon à hauteur de la ligne ne sont pas séparés. **Résultat contraire du `L198` (DEC-276)** : à situation égale, attaquant à plus de 25 m du but, le vrai défenseur descend 1,95 m de plus que le nôtre [1,33 ; 2,67] ; la place de nos attaquants derrière la ligne est donc à lire avant celle du défenseur (réserve A2 de l'expert).
- **Risques** : défaut toujours visible ; conclusion dépendante de la raison « attaquant dans le dos », appuyée par le `L198` mais non prouvée ; positions inchangées ; 40-70 m non jugé.
- **Suite** : D-87 reste ouverte. Seuils de son rendez-vous au `L27` à revoir avant toute série ; jugée à la porte 4 (`L144`), avec la question au propriétaire : revenir ou non sur son choix du 30/10/2026 (marquage côté but, sans tenir la ligne).
- **Critère d'arrêt** : confirmation à 0,80 m ou plus en borne haute : propriétaire, sans nouvelle définition (non rencontré). Aucun autre ticket sur D-87 sans sa décision.
- **Niveau** : 3. **Statut** : appliquée sous la DEC-312 (27/12/2026, redite le 28/12/2026 : « Je valide automatiquement toutes les recommandations des experts »), rapportée à la clôture.

### DEC-331 — `L205` : un ballon libre qui entre dans le but est un but, contacts jugés jusqu'à la ligne (Fred, niveau 3)
- **Date** : 29/12/2026 (après un essai de 8 matchs, avant le comptage de base et tout code)
- **Ticket** : `v2-realisme/L205` ; concerne D-107, D-108, D-106, D-125, D-127, DEC-299, DEC-300, DEC-323, DEC-327, `L27`, `L58`
- **Question** : un ballon libre qui entre dans le but compte-t-il pour toutes ses origines, et que faire des ballons rendus au gardien que le moteur cache derrière un corner ?
- **Contexte** : ballon libre jugé sorti avant tout contact. Entrées sous la barre hors claqué : 6 en 8 matchs, 0,95 à 1,40 par match sur les séries du `L201` ; claqués entre les poteaux : 8 en 8 matchs. Ballons rendus au gardien, quatre scènes relues : deux passes jamais jointes (il freine au point de réception, puis en poursuivant le ballon) et deux contrôles ratés vers son but, suivis de 0,5 s sans rejouer ; parts non mesurées.
- **Décision** : (1) contacts d'avant la ligne d'abord, puis but entre les poteaux et sous la barre, sinon sortie ; même jugement que le ballon tenu. (2) Claqué entre les poteaux : corner gardé, le ballon passe au-dessus de la barre par sa hauteur. (3) Tir cadré contré qui entre sans autre touche : but du tireur, issue « but », contre gardé en trace ; tir non cadré dévié : contre son camp. (4) Pas de but direct dans son propre but sur remise, ni dans le but adverse sur une touche. (5) Ballons rendus au gardien : comptés comme buts, aucun correctif ici. Passes jamais jointes : D-127 complétée, lot « aller au bout de sa course ». Contrôles ratés : dette nouvelle, `L27`, avec D-106. Ordre de la phase 4 inchangé. Le comptage de base donne leur fréquence. Classification : systémique. Aucune constante, aucun attribut de plus.
- **Justification** : un défaut visible reste à l'écran jusqu'à sa cause ; cacher ces buts fausse le score et la mesure de la future correction.
- **Alternatives rejetées** : corriger le gardien dans le même ticket (deux causes distinctes ; la course touche tous les receveurs, une règle pour le seul gardien serait une rustine) ; le corriger d'abord (faux corners gardés) ; marquer le claqué sans hauteur (ballon au sol dans le but, corner à l'écran) ; toucher à `MISS_RETRY_S` (partagée par les tirs, tacles, parades et le contre-pressing).
- **Risques** : environ un but de plus par match, dont des buts contre son camp irréalistes jusqu'à la correction du gardien ; alerte probable de la batterie sur les buts ; lecteurs de l'issue « contré » à contrôler.
- **Critère d'arrêt** : C1 à C3 à zéro (sinon erreur de code) ; buts hors ballons libres, ligne 2 (+ 5 % contre 2,493) ou batterie hors bande, confirmés sur 100 à 199 : arrêt, propriétaire. Alerte sur les buts : propriétaire, sans compensation.
- **Niveau** : 3. **Statut** : appliquée sous la DEC-312 (propriétaire, 28/12/2026 : « Je valide automatiquement toutes les recommandations des experts donc ne me sollicite pas jusqu'à nouvel ordre »), rapportée ; hausse des buts acceptée par le propriétaire le 29/12/2026 : « J'accepte et je reprends le contrôle des tickets et des décisions ».

### DEC-332 — `L45` : clos sans code, `25a` et `25c` retirés tels qu'écrits ; le `L190` s'ouvre par la mesure de l'espace perdu avant ou pendant la passe (Fred, niveau 3)
- **Date** : 29/12/2026 (après lecture de la série et de l'extension du `L45a`)
- **Ticket** : `v2-realisme/L45a`, `L45` ; concerne D-20, D-44, D-49, D-59, D-77, D-131, `L190`, `L24`, `L27`, `L46`, `L47`, `L48`, DEC-108, DEC-256, DEC-321, DEC-329
- **Question** : que devient le `L45` après son diagnostic, et par quel changement commencer ?
- **Contexte** : `25a` inutile (part de l'espace gagné gardée en fin de course 23,0 % [21,7 ; 24,2], un tiers exigé ; plafond + 8,7 points et + 13,6 %, seuils 10 et 15, près de celui de distance) ; `25c` inutile, près du seuil (+ 4,3 points [3,3 ; 5,4] à répartition égale, seuil 5) ; Off the Ball non tranché. Appelant servi : adversaire à environ 6,7 m au départ de la passe, 4,2 m à la réception. Reçu d'un coéquipier, adversaire à 3 m ou moins : 27,2 % contre 14,6 % au réel (`L194`, avant le `L195`) ; aucun repère réel au départ de la passe.
- **Décision** : (1) `L45` clos sans code. (2) Ordre de la DEC-321 inchangé ; le `L190` commence par une mesure sans code, moteur contre réel, de l'espace du receveur au départ et à la réception (question de D-59). (3) D-131 reste ouverte, sans cause écrite, porteur `L190`. (4) Deux dettes nouvelles : coéquipiers trop près du porteur (D-135, `L27`), appels trop courts et trop lents (D-136, `L47`, charge remesurée avant). (5) Décalage quand l'axe est fermé au `L190` ; corps ouvert avant la passe au `L24`. (6) `L46`, `L47`, `L48` ne dépendent plus du `25a` ; `25d` à relire avant son code.
- **Justification** : la plus grosse perte mesurée est pendant la passe ; le `25c` ajouterait un joueur près d'un porteur déjà trop entouré.
- **Alternatives rejetées** : coder `25a` et `25c` ; la course d'abord (suite prévue au contrat : au plus 0,8 m en fin de course, tolérance de 2 m non séparée, constante et charge) ; distance imposée au porteur (rustine) ; corriger le vol sans repère réel ; D-77 avancée (ordre du propriétaire).
- **Risques** : défauts visibles plus longtemps ; `25c` écarté de peu ; bases réelles limitées à 20 matchs.
- **Critère d'arrêt** : une série, une extension ; part née pendant le vol ≥ 50 % (borne basse > 30 %) : propriétaire avant tout code ; < 30 % en borne haute : `L190` comme écrit ; ambigu : dette, sans autre diagnostic.
- **Niveau** : 3. **Statut** : validée par le propriétaire le 29/12/2026 : « A », en réponse à la question « A, fermer le `L45` sans code et commencer le `L190` par une mesure ; B, travailler d'abord la course ; C, avancer le porteur toujours pressé ». Appliquée le même jour (`L190a`).

### DEC-333 — `L190a` ambigu : « avant ou pendant la passe » en dette ; le `L190` continue par la course du receveur, puis le choix du passeur (Fred, niveau 3)
- **Date** : 29/12/2026 (après lecture de la série du `L190a`)
- **Ticket** : `v2-realisme/L190a`, `L190` ; concerne D-59, D-60, D-131, D-137, `L24`, `L27`, `L48`, `v2-socle/01`, DEC-108, DEC-256, DEC-321, DEC-326, DEC-332
- **Question** : par quoi continuer le `L190` après un verdict ambigu, ou quel lot passe avant lui ?
- **Contexte** : écart à la réception 1,87 m [1,69 ; 2,03], au départ 0,82 [0,66 ; 0,95], part née pendant le vol 0,56 [0,51 ; 0,62] ; huit cas sur onze « pendant », trois ambigus ; pas d'extension. Sans vote : à passe égale, rapprochement dû au receveur, réel − moteur, − 2,53 m [− 2,62 ; − 2,45], stable à ± 5 images ; espace perdu en trop pendant le vol, environ 1,05 m ; choix du receveur + 1,04 m [0,92 ; 1,17], de signe changeant à ± 5 images. Devant la surface, même perte pendant le vol des deux côtés (22 points, lecture brute).
- **Décision proposée** : (1) question du moment en dette (D-137), aucun autre diagnostic sur elle. (2) `L190` gardé à son rang, élargi à la course du receveur. (3) `L190b`, mesure sans code : l'écart vient-il de l'élan au départ ou de la correction pendant le vol ? (4) Correction désignée : règle proposée au propriétaire avant le code ; sinon, aucun code sur la course. (5) Ensuite la partie « choix », avec deux points ajoutés : gêne nulle au-delà de 5 m, place jugée au départ et non à la réception. D-59 y reste.
- **Justification** : signal le plus stable ; un meilleur choix risque de se perdre pendant le vol (`L45a`) ; `L48`, `L72` et `L27` dépendent de l'espace à la réception.
- **Alternatives rejetées** : `L190` comme écrit d'abord ; coder la course sans cause établie ; les deux ensemble ; dette et `L48`.
- **Risques** : troisième ticket de suite sans code gardé, sur une question voisine de celle que le contrat fermait (pourquoi le receveur se rapproche, et non quand l'espace se perd) : frontière à accepter par le propriétaire ; le diagnostic du choix ne doit pas en devenir un quatrième (DEC-256) ; lectures sans vote à l'origine du choix ; règle du receveur validée par le propriétaire le 25/10/2026 (`v2-socle/01`) à revoir si elle est désignée ; ballon coupé plus souvent si le receveur l'attend ; essai voisin retiré au `L40b`.
- **Critère d'arrêt** : une série, sans extension ; part de la correction ≥ 50 % (borne basse > 30 %) : règle au propriétaire ; < 30 % en borne haute : aucun code sur la course ; entre les deux : dette, puis partie « choix ». Code éventuel : écart du receveur réduit de moitié au moins, réceptions à 3 m ou moins en baisse établie, passes perdues, batterie et ligne 2 (+ 5 % contre 2,493) tenues ; sinon retrait, propriétaire.
- **Niveau** : 3. **Statut** : **validée par le propriétaire** le 29/12/2026 : « A » (une dernière mesure sur la course du receveur, puis une règle proposée ou le choix du passeur) ; point (3) appliqué au `L190b`.
- **Amendement (29/12/2026, avant la série du `L190b`, aucun chiffre d'élan ni de correction lu ; contrôleur de sonde et Fred, niveau 2)** : la correction est partagée entre l'axe du ballon (A, venir ou attendre) et le travers (T, imposé par la visée), en parts de l'écart total. Règle du receveur proposée seulement si A ≥ 50 % (borne basse > 30 %) dans les six cas ; T ≥ 50 % (borne basse > 30 %) : cause « visée de la passe », présentée au propriétaire ; sinon, ou si les deux passent : aucune règle, dette, partie « choix ». Raison : le code devrait réduire l'écart de moitié, l'axe doit donc en porter au moins la moitié. « Élan » se dit « à vitesse tenue » et ne ferme pas la dette ; l'élan qui s'éteint en 1 s reste sans vote (verdict presque inatteignable, durée sans origine).

### DEC-334 — `L190b` : le receveur reste sur sa course et laisse venir le ballon, sauf menace (Fred, niveau 3)
- **Date** : 29/12/2026 (après lecture de la série du `L190b`)
- **Ticket** : `v2-realisme/L190b`, `L190` ; concerne `v2-socle/01`, D-20, D-59, D-136, D-137, DEC-256, DEC-326, DEC-327, DEC-333
- **Question** : quelle règle proposer pour la course du receveur pendant la passe ?
- **Contexte** : verdict « correction, course du receveur » dans les six cas ; écart − 2,51 m, dont axe du ballon 0,66 [0,63 ; 0,68], élan 0,46, travers − 0,12. Vers le passeur pendant le vol : moteur + 3,13 m, réel − 0,24. Point visé à − 0,12 m de la place prévue par l'élan, dans l'axe ; ballon pris 3,13 m avant. S de justesse (0,51 dans deux cas ; ambigu dans deux décalages de 5 images et au tiers 1) ; A jamais sous 0,53 en borne basse.
- **Décision proposée** : (1) passe au sol vers un joueur de champ : parmi les points du ballon qu'il touche avant tout adversaire perçu, celui qui change le moins sa course ; aucun : premier contact. (2) Gardien, passe en l'air et passe en profondeur inchangés. (3) Un seul point pour tous ses lecteurs. (4) Un ticket, systémique : calcul à blanc, puis code. (5) Révise la règle du propriétaire du 25/10/2026 (`v2-socle/01`). (6) Piste « s'écarter du défenseur » de la DEC-333 retirée : le réel ne le fait pas après le départ du ballon.
- **Justification** : c'est la venue au ballon qui sépare le moteur du réel dans l'axe, pas la visée ; aucune constante ; calculs existants.
- **Alternatives rejetées** : s'écarter du défenseur (démenti) ; attendre toujours (ballons offerts) ; aller au point visé (le receveur ne le connaît pas) ; distance ou délai fixe (rustine) ; vraies positions des adversaires (omniscience) ; choix du passeur d'abord.
- **Risques** : passes coupées ; boucle entre presseur et receveur ; table du risque de passe trop optimiste (recalage unique, non retouchée ici) ; Vision et Anticipation comptent aussi dans la posture du receveur (une lecture d'attribut de plus, à accepter par le propriétaire) ; 46 % de l'écart, l'élan, non traité ; « sauf menace » non mesuré au réel.
- **Critère d'arrêt** : calcul à blanc, baisse prévue sous 50 % en borne haute : pas de code, propriétaire. Série (0 à 99, alerte rejouée sur 100 à 199) : écart à − 1,25 m ou plus près de zéro, réceptions à 3 m ou moins en baisse établie, passes perdues, contrôles ratés, batterie et ligne 2 (+ 5 % contre 2,493) tenus ; sinon retrait, propriétaire, pas de seconde version.
- **Niveau** : 3. **Statut** : **validée par le propriétaire** le 29/12/2026 : « A », en réponse à « Voulez-vous changer la règle du receveur (A), ou la garder et passer au choix du passeur (B) ? », la question disant que Vision et Anticipation règlent déjà la position de son corps à la réception, « donc elles compteraient deux fois : dire A, c'est aussi l'accepter ». Appliquée au `L190c`.
- **Précisions (29/12/2026, avant le calcul à blanc du `L190c`, aucun chiffre lu ; Fred, niveau 2, mise en place niveau 1)** : (1) sa course est celle du départ de la passe, à vitesse tenue et figée ; point choisi : le plus proche de cette course au même instant, le plus tôt à égalité, parmi ceux qu'il peut atteindre depuis sa place du moment (`way_to`, dont l'élan s'éteint, écarté). (2) Allure : celle qu'il faut pour y être quand le ballon y est, plafonnée à sa vitesse ; pleine intensité seulement sans point valable. (3) Menace : premier contact possible de tout adversaire perçu, gardien compris, sans délai ni marge ; receveur strictement avant ; lecteurs de la passe (`ball.readers`) non lus. Aucun délai ajouté après lecture. (4) Un point par pas, calculé avant la défense, lu par tous. (5) Calcul à blanc : receveur seul rejoué pas à pas jusqu'au contact à portée de jambe, règle actuelle rejouée en contrôle, baisse lue avec la mesure du `L190b` ; borne haute sous 50 % : pas de code, propriétaire ; intervalle contenant 50 % : code, la série tranche. Aucune constante, aucun attribut de plus que ceux déjà acceptés. Conditionnelle en cours.
- **Demande du propriétaire (29/12/2026)** : « Un receveur devrait juger s'il vaut mieux attaquer le ballon ou l'attendre selon le contexte, la pression et la qualité de la passe ». La règle ci-dessus couvre la pression, et la qualité en partie (passe courte ou derrière sa course ; pas la passe lente qui arrive jusqu'à un joueur libre, qu'il attend) ; elle ne couvre pas le contexte. **Proposé (Fred, niveau 3, soumis au propriétaire, aucun code avant sa réponse)** : `L190c` garde cette règle comme première brique, calcul à blanc et seuil de 50 % inchangés ; le jugement complet devient une dette portée par le `L190`, traitée après le `L190c` et avant le choix du passeur. Lectures jointes sans vote, réel et moteur : venue au ballon selon l'adversaire, la vitesse initiale de la passe, son sens, la course au départ et le tiers ; elles disent comment le contexte compte, pas s'il sera traité. Rejetés : valeur unique par point dès maintenant (courbe et poids à inventer, attribut de jugement non choisi) ; départage entre points proches (tolérance sans origine). **Validé par le propriétaire (29/12/2026, avant tout chiffre) : « Je valide tes propositions »** : cet ordre, et les six situations du jugement complet (fiche `L190c`). Non soumis à ce jour : la note Decisions, tout poids ou constante.

### DEC-335 — `L190c` : arrêt atteint à blanc ; règle du receveur codée sur décision du propriétaire, jugée sur la part qu'elle peut changer (Fred, niveau 3)
- **Date** : 29/12/2026 (**après** lecture du calcul à blanc)
- **Ticket** : `v2-realisme/L190c`, `L190` ; concerne D-59, D-136, D-137, `L24`, `L47`, DEC-256, DEC-333, DEC-334
- **Question** : que faire de la règle du receveur, dont la baisse prévue est sous le seuil ?
- **Contexte** : baisse 0,466 [0,434 ; 0,497], seuil 0,50 en borne haute : pas de code, non robuste (0,52 et 0,51 dans les deux autres lectures) ; plafond sans menace 0,58. Écart restant − 1,35 m, dont élan − 1,24, hors de portée de la règle ; correction − 1,34 → − 0,10 (calcul fait après lecture). Vers le passeur, correction + 3,12 → + 1,07 m, réel − 0,19. Adversaire à 3 m ou moins 28 → 26 % ; vol 1,26 → 1,54 s, réel 1,29. Réel : seul, 11 % viennent sur une passe lente comme sur une rapide ; serré et passe lente, 25 % (règle 21 %).
- **Décision proposée** : (1) arrêt constaté ; code seulement sur décision écrite du propriétaire. (2) Règle de la DEC-334 inchangée. (3) **Critère changé après lecture, à dire comme tel** : le seuil portait sur l'écart entier alors que l'élan était connu hors de portée (erreur de Fred). (4) Moitié de l'écart entier due à la clôture du `L190`. (5) « Seul, passe molle » : il reste sur sa course. (6) Le jugement complet ne suit plus tout de suite : « laisser le ballon » en dette au `L190`, remise dos au but au `L24` ; aucune note ajoutée. (7) Dette nouvelle : passes au sol plus lentes que les vraies, masquées par le receveur qui vient ; cause à diagnostiquer. (8) Suite : choix du passeur, puis courses d'avant la passe (`L47`).
- **Justification** : cause nommée ; la règle retire presque tout ce qui dépend d'elle ; environ 70 % des vrais receveurs restent à 1 m près de leur course, contre 78 % des nôtres qui viennent de plus de 1 m.
- **Alternatives rejetées** : clore sans code ; attendre l'élan pour juger l'ensemble (cause non établie) ; alléger la menace pour passer le seuil (réglage après lecture) ; accélérer les passes dans le même ticket (deux changements).
- **Risques** : gain d'espace petit, peut-être absorbé par les défenseurs ; ballon plus long à arriver ; passes coupées ; table du risque de passe trop optimiste ; menace surestimée.
- **Critère d'arrêt** : 0 à 99, alerte rejouée sur 100 à 199. C1 : écart de correction à − 0,67 m ou plus près de zéro, borne la plus éloignée comprise. C2 : correction vers le passeur à + 1,46 m au plus. C3 : réceptions à 3 m ou moins en baisse établie. Baisse établie de l'écart entier ; passes perdues, contrôles ratés, batterie et ligne 2 tenus. Sinon retrait, propriétaire, pas de seconde version.
- **Niveau** : 3. **Statut** : validée par le propriétaire le 29/12/2026 : « A », en réponse à la question qui disait que ce choix revient à changer le critère après avoir vu le résultat, que la suite devient le choix du passeur puis les courses d'avant la passe, et que le jugement complet attend.

### DEC-336 — `L190c` : règle du receveur retirée et close ; le `L190` passe au choix du passeur, vitesse du ballon en dette (Fred, niveau 3)
- **Date** : 29/12/2026 (après lecture de la série de l'étape 2 ; corrigée le même jour après la réserve `FOND` de l'expert, avant soumission)
- **Ticket** : `v2-realisme/L190c`, `L190` ; concerne `14a2a`, `L161`, D-59, D-137, D-138, DEC-256, DEC-333, DEC-334, DEC-335
- **Question** : quelle cause nommer après l'échec de la règle, et quelle suite ?
- **Contexte** : C1, C2, C4, G1, G2 tenus ; C3 manqué et confirmé (30,3 → 38,3 % ; 30,1 → 38,2 %) ; trois alertes de batterie confirmées. Calcul fait après lecture, 200 matchs : à longueur et espace au départ égaux, la règle ajoute 5,8 à 6,0 points sur 8 ; la part de la durée va de 0,4 à 5,4 points selon le sens, et la durée dépend de la règle.
- **Cause** : (a) établi par construction : la règle demande seulement d'être premier, même de justesse, et accepte donc une réception serrée ; sa part dans la hausse n'est pas mesurée. (b) Possible, non établi : ballon plus lent que le vrai (D-138). Le relevé ne les départage pas. Aucune des deux n'explique le manque d'espace d'origine.
- **Décision proposée** : (1) règle retirée (DEC-335) et close : pas de second essai, pas de marge ajoutée après lecture. (2) Part du vol de D-137 : dette, relue à la porte 4 (`L144`). (3) Suite : choix du passeur, ordre de la DEC-335, dans un lot qui code ; base et calcul à blanc en première étape, pas de ticket de mesure seule. Pistes de la DEC-333, à vérifier : gêne nulle au-delà de 5 m, place jugée au départ et non à la réception. Règle et constantes soumises au propriétaire avant le code. (4) D-138 reste ouverte ; porteur proposé : `L161`, même formule de vitesse, à la place du `L190`. Aucun seuil fixé ici.
- **Justification** : ordre déjà validé ; vise directement qui reçoit le ballon ; sans la règle, la durée moyenne du vol est proche de la vraie (1,31 contre 1,29 s).
- **Alternatives rejetées** : vérifier la vitesse d'abord (travail sans code de plus, sans promesse sur l'espace) ; rejuger la règle après correction de la vitesse (manquerait probablement encore C3) ; ajouter une marge (réglage après lecture) ; tout mettre en dette (la part du départ n'a encore reçu aucun essai).
- **Risques** : part née au départ fragile (16 à 58 % de l'écart à ± 2 images) ; gain reperdu pendant le vol ; passes plus prudentes ; lenteur du ballon introduite dans le choix si la durée théorique est lue ; double comptage à contrôler (R1).
- **Critère d'arrêt** : à figer au contrat du lot, avant toute série. Proposé : receveur choisi plus libre que la moyenne de ses coéquipiers, en hausse établie vers le réel (+ 0,46 m contre + 1,63) ; réceptions à 3 m ou moins en baisse établie ; passes perdues, contrôles ratés, batterie et ligne 2 (+ 5 % contre 2,493) tenus ; graines 0 à 99, manqué ou alerte rejoué sur 100 à 199. Calcul à blanc sans gain sur le premier point : pas de code. Dans les deux cas d'échec : retrait s'il y a du code, D-137 en dette, pas d'autre essai au `L190` sur cette question, propriétaire.
- **Niveau** : 3. **Statut** : **validée par le propriétaire** le 29/12/2026 : « A » (choix du passeur maintenant ; règle du receveur close ; vitesse des passes en dette).

### DEC-337 — `L190d` : le passeur juge le temps libre du receveur à l'arrivée du ballon (Fred, niveau 3)
- **Date** : 29/12/2026 (avant toute mesure du ticket)
- **Ticket** : `v2-realisme/L190d` ; concerne D-59, D-137, A9, DEC-256, DEC-336
- **Question** : quelle règle pour que le passeur serve un joueur vraiment libre ?
- **Contexte** : gêne lue au départ, nulle dès 5 m ; receveur plus libre que ses coéquipiers de + 0,46 m contre + 1,63 au réel (passes reçues) ; 2,8 m perdus pendant le vol.
- **Décision proposée** : gêne = 1 − temps libre / 2,3 s, au point de contact calculé comme celui du receveur ; poids mesuré au réel à la place de 0,5 ; passes au sol ordinaires ; aucun attribut nouveau du passeur. Les vrais choix tranchent entre cette forme, la gêne prolongée à 5 m et la règle actuelle. Règle et valeurs soumises au propriétaire avant le code.
- **Justification** : c'est ce que juge un passeur ; distingue 6 m de 14 m sans rayon nouveau ; poids tiré du réel.
- **Alternatives rejetées** : table mesurée au moteur (apprend ses défauts) ; garder 0,5 (origine non trouvée, dévalue toutes les passes) ; élargir le rayon de 5 m (valeur sans repère) ; First Touch ou Anticipation en plus (second changement).
- **Risques** : passes prudentes ou conduites en hausse ; joueur serré moins évité si le poids est petit ; adversaire compté dans la coupe et dans la gêne ; gain reperdu pendant le vol ; vraies notes physiques inconnues.
- **Critère d'arrêt** : étape 1, V1, V2 ou calcul à blanc manqué : pas de code. Étape 2, C1 ou C2 manqué et confirmé, ou garde non tenue : retrait, D-137 en dette, pas d'autre essai au `L190`, propriétaire.
- **Niveau** : 3. **Statut** : proposée ; étape 1 jouée le 29/12/2026 : V1 établi, V2 manqué, donc **pas de code** ; suite : DEC-338.

### DEC-338 — `L190d` : V2 manqué ; dernier essai sur la place du receveur au départ, valeur tirée du risque réel (Fred, niveau 3)
- **Date** : 29/12/2026 (**après** lecture de l'étape 1)
- **Ticket** : `v2-realisme/L190d`, `L190` ; concerne D-59, D-137, A9, `L47`, DEC-256, DEC-335, DEC-336, DEC-337
- **Question** : que faire après un verdict « pas de code » dont la prémisse est établie ?
- **Contexte** : 20 vrais matchs, 10 178 passes. V1 établi : 12 m et plus contre 5-8 m, + 1,93 [1,86 ; 2,03], stable de − 5 à + 5 images et dans les trois tiers. V2 manqué : temps libre contre gêne actuelle − 0,0115, + 0,0166 à − 2, − 0,0383 à + 2. La gêne du moteur est nulle dès 5 m.
- **Décision proposée** : (1) verdict constaté, formes « à l'arrivée » non codées. (2) Exception à « pas d'autre forme », seulement sur accord écrit du propriétaire, dans le même ticket : gêne remplacée par la part de ballons gardés 5 s au réel, selon l'adversaire au départ, rapportée à celle de 12 m et plus. (3) Avant le code : P1, P2, courbe soumise au propriétaire, calcul à blanc du contrat. (4) Préférence de V1 : juge, jamais réglage. (5) Temps libre lu avant le départ : noté dans D-137, à vérifier sur d'autres matchs.
- **Justification** : cause nommée pour la part née au départ ; valeur fondée sur un risque réel ; remplace un 0,5 dont l'origine n'a pas été trouvée.
- **Alternatives rejetées** : temps libre à − 2 ou − 5 images (choisi après lecture) ; coefficients de V1 convertis en valeur (réglage par imitation) ; rayon de 5 m élargi (valeur sans repère) ; dette tout de suite (cause nommée, jamais essayée).
- **Risques** : forme choisie après lecture, sur les mêmes 20 matchs ; association et non cause ; joueur serré moins évité ; passes en retrait ; recouvrement avec la suite du receveur et la zone saturée ; gain reperdu pendant le vol.
- **Critère d'arrêt** : P1, P2 ou calcul à blanc manqué : pas de code. C1 ou C2 manqué et confirmé, ou garde non tenue : retrait. Dans tous ces cas : D-137 en dette, question close au `L190`, aucun autre essai, propriétaire.
- **Niveau** : 3. **Statut** : **validée par le propriétaire** le 29/12/2026 : « A » (dernier essai, exception à « pas d'autre forme », choisie après lecture ; si l'essai échoue, la question est close). La courbe et le calcul à blanc lui sont montrés ensemble, avant le code.

### DEC-339 — `L190d` : le passeur juge le risque réel ; ce que coûte une réception serrée se corrige au `L27` (Fred, niveau 3)
- **Date** : 29/12/2026 (après P1, P2 et la courbe du moteur ; **avant** lecture du calcul à blanc)
- **Ticket** : `v2-realisme/L190d`, `L190` ; concerne `L21`, `L24`, `L27`, D-48, D-77, D-137, DEC-140a, DEC-256, DEC-293, DEC-338
- **Question** : coder la règle du passeur avec un risque que le match ne produit presque pas, ou corriger d'abord ce risque ?
- **Contexte** : ballon gardé 5 s selon l'adversaire au départ, de 0-3 m à 12 m et plus : réel 71,7 ; 77,4 ; 80,3 ; 84,7 ; 88,7 %, moteur 84,2 ; 84,4 ; 85,9 ; 86,4 ; 86,2 %. Préférence pour 12 m et plus contre 5-8 m : moteur + 0,15, réel + 1,93.
- **Décision proposée** : (1) si tous les points du calcul à blanc sont tenus : règle codée avec la courbe réelle (0,809 ; 0,873 ; 0,906 ; 0,955 ; 1), valeurs soumises au propriétaire, étape 2 du contrat inchangée. (2) Un point manqué : pas de code, question close au `L190`. (3) Dans les deux cas, dette nouvelle « une réception serrée ne coûte presque rien », porteur `L27`, première étape sans code selon la distance à la réception. (4) Courbe jamais retouchée pour compenser ; relue après le `L27`.
- **Justification** : défaut établi dans le choix lui-même ; valeurs réelles, encore justes quand le `L27` aura corrigé le coût ; punir d'abord des receveurs que l'on continue de servir ferait monter les pertes.
- **Alternatives rejetées** : corriger d'abord la réception (cause non diagnostiquée, pertes en hausse, ordre changé) ; courbe du moteur (sans effet) ; courbe mélangée réel et moteur (sans repère).
- **Risques** : passeur trop prudent pour notre match jusqu'au `L27` ; receveur à moins de 3 m moins évité qu'aujourd'hui ; conduites en hausse ; effet trop petit pour se voir ; dette oubliée.
- **Critère d'arrêt** : calcul à blanc : un point manqué, pas de code. Étape 2 : C1 ou C2 manqué et confirmé, ou garde non tenue : retrait, D-137 en dette, aucun autre essai au `L190`, propriétaire.
- **Niveau** : 3. **Statut** : calcul à blanc refusé le 29/12/2026 (quatre points manqués) : le point (2) s'applique, **pas de code, question close au `L190`** (prévu par la DEC-338, validée) ; point (3), porteur `L27` : validé avec la DEC-340 (propriétaire, 29/12/2026).

### DEC-340 — Chantier « circuits de jeu », avant tout le reste : jugement du passeur d'abord, ordre des lots de passes revu (Fred, niveau 3 ; propriétaire)
- **Date** : 29/12/2026
- **Ticket** : `L190` (reste), `L48`, `L27`, `L167`, `L39`, `L161`, `L157`, `L46`, `L47`, `L72` ; concerne D-39, D-72, D-121, D-135, D-138, D-139, DEC-221, DEC-256, DEC-321, DEC-339
- **Question** : comment organiser le chantier des passes, devenu prioritaire ?
- **Contexte** : propriétaire, 29/12/2026 : « le chantier des passes, des choix de passes et de la variété de passes devrais je pense être ultra prioritaire maintenant. Il est crucial que ce chantier soit qualitatif afin d'avoir un moteur réaliste et des circuits de jeu cohérent ». Cinq tickets sans code gardé (`L45a`, `L190a` à `L190d`). Lecture simple, sans intervalle (`mesures/L190-portrait-passes.log`) : passes reçues dans l'axe 43 % contre 24 % au réel (jeu courant), sur les ailes 17 contre 43 % ; passes au sol qui reculent de 10 m ou plus 24 contre 11 %.
- **Décision** : (1) un seul chantier, avant tout autre lot ; ordre : jugement du passeur, passe et va (`L48`, première moitié), `L27` (avec D-77, D-135, D-139), dédoublement (`L48`, seconde moitié), `L167`, `L39` avec `L161`, `L157`, `L46`, `L47`, `L72`. (2) Portrait des passes fait une seule fois, en première étape du premier lot, avec le partage offre / choix ; si l'offre (qui se trouve sur les côtés) fait plus de la moitié de l'écart, le premier code porte sur le placement. (3) Aucun ticket de mesure seule dans le chantier. (4) Parts par couloir et par sens : comportements, elles jugent un lot et ne règlent jamais une valeur ; nombres par match : témoins avant `L80`. (5) Grille `danger` inchangée. (6) La règle du premier lot est présentée au propriétaire avant le code.
- **Justification** : les circuits dépendent d'un passeur qui voit ce qu'ils offrent ; il note aujourd'hui une place, pas ce que son partenaire y fera (`decision._pass_option` : case, espace tout droit et seulement devant, une passe au sol ensuite).
- **Alternatives rejetées** : ordre DEC-321 gardé (latéral lancé, souvent ignoré) ; `L27` en tête (cause non nommée) ; bonus de côté (rustine) ; grille rouverte (vraie en moyenne).
- **Risques** : portée petite (la part corrigeable de la note ne touchait qu'environ 11 % des options de côté non servies, `L189`) ; valeur du centre fondée sur un 0,5 fixe (D-121) ; suite comptée dans la grille et dans l'action imaginée (R1) ; temps de calcul ; réel d'une autre saison.
- **Critère d'arrêt** : celui du premier lot (`L190`, « Suite : premier lot du chantier ») ; échec : retrait, pas de seconde version, lot suivant.
- **Niveau** : 3. **Statut** : validée par le propriétaire le 29/12/2026 (« A »). Remplace l'ordre du bloc « cœur du jeu » de la DEC-321.

### DEC-341 — `L190e`, étape 1 : partage offre / choix à place du passeur égale (Fred, niveau 2)
- **Date** : 29/12/2026 (avant toute lecture)
- **Ticket** : `v2-realisme/L190e`, `L190` ; concerne D-59, DEC-338, DEC-340
- **Question** : comment partager l'écart de passes vers les ailes, et où ranger la place du passeur ?
- **Contexte** : la place du passeur vient en partie des passes précédentes ; environ 12 % des receveurs réels sont hors caméra ; une seule mesure permise.
- **Décision** : trois parts exactes (place, offre, choix) sur 9 places du passeur ; un modèle de choix par côté, goût du couloir croisé avec ces places ; tous les coéquipiers votent, images − 2, 0, + 2. « Placement » : offre − choix et offre au-dessus de 0, intervalles entiers (condition sur l'offre ajoutée avant lecture, contrôle de sonde). « Choix » : choix − offre au-dessus de 0, intervalle entier, et choix d'au moins la moitié de l'écart quand la place du passeur n'est pas isolée. Sinon ambigu. D-59 : définition du `L190a`, sans vote.
- **Justification** : respecte « à offre égale » (DEC-340) ; la seule suite sans retour immédiat exige la lecture la plus stricte de la règle du propriétaire.
- **Alternatives rejetées** : place du passeur laissée dans l'offre seule (la gonfle) ; suite de passes simulée (loi de déplacement non identifiée) ; un seul goût du couloir (parts fausses par place) ; point seul (hasard de 20 matchs).
- **Risques** : verdict ambigu plausible ; passes hautes exclues ; conduites non vues ; « choix » plus large que la règle de l'étape 2 ; places réelles estimées.
- **Critère d'arrêt** : validité manquée, écart non établi, ambigu ou placement : arrêt, propriétaire ; aucune seconde mesure.
- **Niveau** : 2. **Statut** : appliquée ; lue le 29/12/2026 : placement.

### DEC-342 — `L190e` : largeur en possession d'abord, règle du passeur reportée (Fred, niveau 3)
- **Date** : 29/12/2026 (après lecture de l'étape 1)
- **Ticket** : `v2-realisme/L190e`, `L190`, `L27` ; concerne `04`, `09b`, `36`, D-59, D-77, D-135, D-140, DEC-256, DEC-340, DEC-341
- **Question** : quel premier code pour que les ailes soient occupées et jouées comme au réel ?
- **Contexte** : verdict « placement » dans les trois cas ; écart 16,3 points = place du passeur 7,3, offre 6,2, choix 2,8. Largeur visée unique de 46 m (`v2engine/bloc.py`) ; réel, médianes : 52,2 m en construction, 41,9 m en finition. Par calcul, le latéral d'un 4-3-3 est placé à 18,9 m de l'axe, hors de l'aile.
- **Décision proposée** : (1) largeur visée 52 m en possession installée, fondu existant vers 46 m entre 70 et 80 m de progression, relance et `WIDTH_HOLD_M` inchangés ; (2) base et calcul à blanc avant le code ; (3) ensuite la direction du contrôle (`36`, partie du `L27`), puis la règle du passeur, avec D-140 et D-59.
- **Justification** : règle du propriétaire (DEC-340) ; valeur réelle déjà relevée ; même couche, aucun attribut de plus.
- **Alternatives rejetées** : joueur servi d'abord (part non établie, touche toutes les réceptions) ; règle du passeur d'abord (2,8 points) ; largeur et réception ensemble (effet non attribuable) ; `WIDTH_HOLD_M` seul (un joueur par côté).
- **Risques** : passes plus longues et coupées ; axe dégarni à la perte ; ailier collé à la touche ; effet sur les tirs ; places réelles en partie estimées.
- **Critère d'arrêt** : largeur du moteur déjà au niveau du réel, ou manque de joueurs sur les ailes réduit de moins de moitié à blanc : pas de code. Série : coéquipiers sur les ailes de 1,92 à 2,19 au moins, passes vers les ailes en hausse établie, largeur pas établie au-dessus du réel, gardes tenues ; manqué et confirmé : retrait, pas de seconde valeur, propriétaire.
- **Niveau** : 3 (constante produit, ordre de la DEC-340 modifié). **Statut** : **validée par le propriétaire** le 29/12/2026 : « A » (écarter l'équipe au calme, 52 m au lieu de 46 ; ensuite le joueur servi sur l'aile, puis le jugement du passeur). Calcul à blanc du même jour : B2 manqué (0,211 place contre 0,268), **pas de code** ; suite au point (3).

### DEC-343 — Chantier « circuits de jeu » : enchaînement automatique, recommandations des experts validées d'avance (propriétaire)
- **Date** : 29/12/2026
- **Ticket** : `v2-realisme/L190e` et les lots suivants du chantier (ordre de la DEC-340, modifié par la DEC-342)
- **Décision du propriétaire** : « Enchaine les tickets automatiquement. Je valide toutes les recommandations des experts donc ne me sollicite pas. Pense a toujours viser le réalisme optimal »
- **Portée** : réserves `FOND` de l'expert, décisions de niveau 3 de Fred et valeurs qu'il recommande s'appliquent sans solliciter, chacune citée dans le ticket et au rapport ; entre plusieurs options, la plus réaliste. Remplace, pour ce chantier, la consigne « pas de ticket suivant, de réserve de fond ni de décision de niveau 3 sans mon accord » de son message d'ouverture du même jour.
- **Inchangé** : critères d'arrêt, contrôle de sonde, deux verdicts, verrou, portes, aucune rustine ; fusion dans `main` sur « GO » explicite seulement. Cesse dès qu'il le dit.
- **Statut** : validée par le propriétaire le 29/12/2026.

### DEC-344 — `L190e` : pendant son contrôle, le joueur va vers l'espace libre perçu, sinon loin de l'adversaire (Fred, niveau 3)
- **Date** : 29/12/2026 (après le refus à blanc de la largeur, avant toute lecture de cette règle)
- **Ticket** : `v2-realisme/L190e`, `36`, `L27` ; concerne D-42, D-59, D-77, D-135, D-137, D-139, DEC-247, DEC-340, DEC-342, DEC-343
- **Question** : que doit faire un joueur de champ pendant son temps de contrôle ?
- **Contexte** : il vise toujours le centre du but adverse (`cerveau.decide`). Servi sur une aile, il y est encore à 67,5 % à la réception, 46,2 % au contrôle fini, 45,4 % quand il rend le ballon (réel 97,2 % à la réception, 87,9 % à la fin).
- **Décision** : huit directions au pas de 45° ; parmi celles qui sont libres (`free_point` à l'allure du contrôle, adversaires perçus), la plus dangereuse ; aucune libre, celle que l'adversaire atteint le plus tard ; cap tenu tant qu'il est libre, relu toutes les 0,5 s ; allure de 40 % et gardien inchangés. Vérification sur le réel (A1, aussi avec la règle lue au contact seulement : amendement du contrôle de sonde, avant lecture), puis calcul à blanc (A2), avant le code.
- **Justification** : cause lue dans le code ; calculs et valeurs existants ; aucun attribut lu directement ; remplace une cible, sans couche de plus.
- **Alternatives rejetées** : sa course comme cible (ramène vers le passeur ; comparée en A1) ; fuite systématique ; sur place (contraire au réel) ; options de conduite telles quelles (pas de recul) ; consigne de côté (rustine).
- **Risques** : passes en retrait et rotations en hausse ; ailiers attirés par la grille près du but ; D-139 aggravée ; cumul de First Touch à diagnostiquer ; D-77 non close.
- **Critère d'arrêt** : A1 ou A2 manqué, ou validité manquée : pas de code. C1, C2 ou C3 manqué et confirmé, ou garde non tenue : retrait, pas de seconde version, lot suivant.
- **Niveau** : 3. **Statut** : appliquée au titre de la délégation du propriétaire du 29/12/2026 (DEC-343). A1 lu le même jour : meilleure que la cible d'aujourd'hui, moins bonne que la course du joueur : **pas de code** ; course notée pour le `L27`.

### DEC-345 — `L190e` clos sans code ; `L27a` : le joueur prolonge sa course pendant son contrôle, la règle du passeur ensuite (Fred, niveau 3)
- **Date** : 29/12/2026 (après lecture d'A1, avant toute lecture d'A2 ou de Metrica pour cette forme)
- **Ticket** : `v2-realisme/L190e`, `L27`, `26a`, `36`, `L47`, `L48` ; concerne D-59, D-77, D-136, D-137, D-139, D-140, D-141, DEC-108, DEC-247, DEC-340, DEC-342, DEC-343, DEC-344
- **Question** : quelle suite quand la direction vers l'espace est refusée et que la course du joueur ressemble le plus au réel ?
- **Contexte** : 20 vrais matchs, 6 508 contrôles, écart après 1,0 s : but 1,678 m, espace 1,595, course 1,424. Choix du passeur : 2,8 points sur 16,3.
- **Décision** : (1) `L190e` clos sans code, causes nommées, dettes portées. (2) `L27a` : cap de sa course au début du contrôle, tenu jusqu'à la fin, allure de 40 % inchangée, sur place sous 0,5 m/s, le long de la ligne près du bord ; puis `26a` dans le même ticket. (3) Avant le code : Metrica (matchs 1 et 2) et calcul à blanc ; SkillCorner sans vote. (4) Règle du passeur ensuite, avec D-140 et D-59, si la part du choix est encore établie ; puis la première moitié du `L48`, le reste du `L27`, et la suite de la DEC-340 inchangée.
- **Justification** : forme la plus proche du réel ; ordre déjà prévu par la DEC-342 ; aucune constante nouvelle, aucun attribut ; le passeur doit juger une suite juste.
- **Alternatives rejetées** : règle du passeur d'abord (petite part, suite fausse) ; matchs SkillCorner coupés en deux (tous déjà lus) ; course codée sur la seule foi d'A1 (choisie après lecture) ; mélange course et espace (forme jamais mesurée).
- **Risques** : course d'arrivée fausse chez nous (D-137) ; extrapolation au-delà de 1,0 s ; passes en retrait ; Metrica : deux matchs, population différente.
- **Critère d'arrêt** : Metrica (si jouable) ou calcul à blanc manqué : pas de code, direction close au `L27`, passage au `26a`. Série manquée et confirmée, ou garde non tenue : retrait, pas de troisième forme.
- **Niveau** : 3. **Statut** : appliquée au titre de la délégation du propriétaire du 29/12/2026 (DEC-343). **`L27a` clos sans code gardé le 30/12/2026** (arrêt de Fred au calcul à blanc : direction refusée). **Rectifiée le 30/12/2026** (erreur de sonde trouvée par l'expert ; Fred, même délégation) : la cause de D-141 n'est pas le choix d'espace des appels, `L47` n'en est pas porteur. Point (4) : après le `L27a`, un lot de largeur (intervalle des deux parts du manque d'abord, puis la plus grande, critère en joueurs, un seul essai), puis la règle du passeur, puis la suite inchangée. Points (2) et (3) inchangés.

### DEC-346 — `L27a`, second changement : un contrôle réussi peut laisser le ballon à un pas, l'adversaire plus près le prend (Fred, niveau 3)
- **Date** : 30/12/2026 (après lecture des voies de perte du `L190d`, avant toute lecture corrigée)
- **Ticket** : `v2-realisme/L27a`, `26a`, `L21` ; concerne D-48, D-75, D-128, D-137, D-139, D-141, DEC-256, DEC-336, DEC-339, DEC-343, DEC-345
- **Question** : comment faire qu'une réception serrée coûte ce qu'elle coûte au réel ?
- **Contexte** : direction du contrôle refusée au calcul à blanc (68,7 → 63,2 % encore sur l'aile). Perdu par lui-même, de 0-3 m à 12 m et plus : réel 8,6 → 0,7 %, moteur 2,5 → 1,6 % ; cette voie fait 43 % de l'excès manquant. Nos contrôles ratés n'y étaient pas comptés : biais à corriger d'abord.
- **Décision** : écart gaussien autour du pied, dont l'écart-type se déduit de la chance de contrôle actuelle et de la portée de jambe ; au-delà de cette portée, contrôle raté inchangé ; en deçà, le joueur va chercher le ballon et un adversaire strictement plus près le rend libre. Mesure corrigée et calcul à blanc avant le code.
- **Justification** : aucune constante ni lecture d'attribut nouvelle ; même part de contrôles ratés par construction ; seule la réception serrée devient risquée.
- **Alternatives rejetées** : `26a` tel qu'écrit (ne coûte rien de plus) ; taux de tacle relevé (réglé sur le nombre réel de tacles) ; difficulté sous pression relevée (réglage sans repère) ; diagnostic séparé (voies déjà lues).
- **Risques** : contres et face-à-face en hausse ; cumul de First Touch ; portée limitée au marquage de près ; forme gaussienne non vérifiée au réel ; risque non vu par le passeur.
- **Critère d'arrêt** : B1 ou B2 manqué : pas de code. C1, C2 ou C3 manqué et confirmé, ou garde non tenue : retrait, pas de seconde forme, D-139 en dette, lot de largeur ensuite.
- **Signalé au propriétaire, hors délégation** : la venue au ballon (D-137, close par la DEC-336) est la cause amont la plus probable de la sortie des ailes ; réouverture soumise à sa seule décision, inscrite aux décisions de niveau 3 en attente de la porte 4 (`L144`).
- **Niveau** : 3. **Statut** : règle appliquée au titre de la délégation du propriétaire (DEC-343), codée, jugée sur 200 matchs puis **retirée le 30/12/2026** (C2, C3, ligne 2, ballons libres et course rapide du MDC manqués deux fois) ; D-139 reste en dette. Le point signalé attend la réponse du propriétaire.

### DEC-347 — D-141 : pas de lot de largeur sous le critère actuel ; la règle du passeur passe devant (Fred, niveau 3)
- **Date** : 30/12/2026 (après l'intervalle des deux parts, avant toute mesure des causes)
- **Ticket** : lot « tenir la largeur avec le ballon » (non créé), `L190` (« Suite ») ; concerne D-59, D-121, D-137, D-140, D-141, DEC-028, DEC-108, DEC-256, DEC-340, DEC-342, DEC-343, DEC-345
- **Question** : par quoi commencer pour que les ailes soient occupées comme au réel avec le ballon ?
- **Contexte** : manque de 0,537 joueur = places 0,219 [0,081 ; 0,330] + écart place-joueur 0,318 [0,299 ; 0,337] ; différence non établie (0,100 [− 0,021 ; + 0,242] ; `mesures/L27a-parts-largeur.log`). Critère de D-141 : 0,268 joueur, par un seul correctif.
- **Décision proposée** : (1) pas de ticket de largeur : tous les joueurs exactement à leur place rendraient 0,272, toutes les places au niveau réel 0,219 ; le critère n'est pas abaissé. (2) D-141 reste en dette, complétée : erreur de Positioning écartée (non appliquée avec le ballon, `Bloc.target`) ; piste ajoutée, largeur non tenue pendant la transition offensive. (3) Lot suivant : règle du passeur, contrat du `L190` inchangé, avec D-59 et D-140 ; part du choix établie (2,8 points [1,8 ; 3,9]), moteur inchangé depuis.
- **Justification** : un diagnostic dont l'issue positive est presque impossible est une mesure seule (DEC-108, DEC-340).
- **Alternatives rejetées** : diagnostic puis correctif unique (seuil hors d'atteinte) ; places d'abord (0,219 au plus, ou surcompensation) ; seuil abaissé après lecture ; deux changements ensemble (effet non attribuable).
- **Risques** : ailes encore vides à l'écran ; effet du passeur petit ; plafonds statiques, sans effet en chaîne.
- **Critère d'arrêt** : celui du `L190` : un point manqué à blanc, pas de code ; manqué et confirmé en série, ou garde non tenue, retrait ; pas de seconde version. Compteur DEC-256 : deux tickets sans code gardé sur les ailes (`L190e`, `L27a`) ; le lot du passeur est le troisième, ensuite dette sans quatrième ticket.
- **Hors délégation, au propriétaire (porte 4, `L144`)** : réouverture de D-137 (posée le 30/12/2026) ; critère de D-141 par moitié, si la dette est reprise.
- **Niveau** : 3. **Statut** : appliquée au titre de la délégation du propriétaire du 29/12/2026 (DEC-343), sauf les deux points ci-dessus.

### DEC-348 — `L190f` : le passeur imagine la meilleure suite, passer ou avancer ; centre et retour hors de la règle (Fred, niveau 3)
- **Date** : 30/12/2026 (avant toute lecture)
- **Ticket** : `v2-realisme/L190f`, `L190` ; concerne `L39`, `L48`, `L165`, D-59, D-121, D-137, D-140, D-141, DEC-256, DEC-321, DEC-340, DEC-343, DEC-347
- **Question** : quelle forme exacte pour « le passeur imagine la meilleure action suivante », et quel contrat à blanc ?
- **Contexte** : l'espace devant le receveur est presque toujours nul aujourd'hui (0,0 % de l'écart au `L189`), parce que l'adversaire est supposé courir à sa vitesse maximale pendant tout le vol (`decision.arrival_s`). À la main, valeurs vérifiées avec le vol du moteur : ailier avec 15 m devant lui, passe de 15 m, + 3,2 % ; latéral derrière et milieu serré, inchangés.
- **Décision** : (1) valeur atteinte = case + 0,4 x le meilleur gain entre la passe suivante (calcul actuel) et la course dans cinq directions, adversaires avec montée en vitesse (`race_arrival_s`) ; la course ne compte qu'au-delà de ce que vaut le ballon là où il est. (2) `SPACE_SHARE` et la condition « receveur devant » supprimées ; autres constantes inchangées. (3) Retour au passeur réservé au `L48`, centre au `L39` (relevé sans vote). (4) Calcul à blanc, graines 12488 à 12523, cinq critères et puissance déclarés avant. (5) D-59 : définition du `L190a` ; D-140 : tirs écartés comme au `L43a`, même relevé, constante inchangée dans ce lot.
- **Justification** : courir et passer s'excluent, un seul maximum évite de les additionner ; calculs existants, aucune constante nouvelle, aucun bonus de côté ; pas de prime à la passe en retrait.
- **Alternatives rejetées** : espace et suite additionnés ; poids de 1 ; course comptée pour un joueur derrière ; coût de la seconde perte ajouté (second changement, conduites en hausse) ; centre inclus (0,5 fixe) ; dette sans calcul.
- **Risques** : effet trop petit (refus probable) ; temps de contrôle non compté ; adversaire proche lu dans la gêne et dans la course ; temps de calcul.
- **Critère d'arrêt** : un point manqué à blanc : pas de code. S1 ou S2 manqué deux fois, ou garde non tenue et confirmée : retrait. Dans les deux cas : dette, porte 4 (`L144`), pas de quatrième ticket, lot suivant `L48`.
- **Niveau** : 3. **Statut** : appliquée au titre de la délégation du propriétaire du 29/12/2026 (DEC-343). À dire au rapport : le retour et le centre sortent de la règle validée le 29/12/2026. **Calcul à blanc du 30/12/2026 : B1, B2 et B4 manqués, pas de code** ; dette D-142, lot suivant `L48`.

### DEC-349 — `L27b` : réouverture unique de la venue au ballon ; libre il laisse venir, gêné il attaque (propriétaire ; forme : Fred, niveau 3)
- **Date** : 30/12/2026 (avant toute lecture de cette forme)
- **Ticket** : `v2-realisme/L27b` ; concerne `L190c`, `L27a`, `L190f`, `L48`, D-59, D-137, D-138, D-141, D-142, DEC-256, DEC-334 à DEC-336, DEC-340, DEC-343, DEC-345, DEC-346
- **Question** : comment le receveur vient-il au ballon, et quand passe cet essai ?
- **Contexte** : servi sur une aile, encore sur l'aile à la réception 67,5 % (réel 97,2). `L190c` retiré : réceptions serrées 30 → 38 %, il suffisait d'être premier. Au réel, adversaire à 9 m et plus, 13 % viennent de plus de 1 m, contre 87 % chez nous ; pressé, le vrai vient à peine plus (appui sous 4 m seulement).
- **Décision** : (1) passe au sol, joueur de champ : parmi les points touchés avant tout adversaire perçu, premier contact compris, celui où la gêne prévue est la plus faible ; à gêne égale, le plus proche de sa course ; aucun : premier contact. Point tenu, relu à chaque tour de tête ou s'il devient invalide ; allure qui tient compte de la montée en vitesse. (2) Metrica 1 et 2 votent, SkillCorner non ; puis calcul à blanc où le presseur réagit, qui doit d'abord retrouver l'échec du `L190c`. (3) Après la clôture du `L190f`, avant la première moitié du `L48`. (4) Direction du contrôle (`L27a`) fermée, relue sans vote.
- **Justification** : gêne prévue jamais supérieure à celle d'aujourd'hui ; aucune constante nouvelle, aucun bonus de côté.
- **Alternatives rejetées** : garder sa course toujours ; attendre le temps d'un contrôle ; seuil de 3 m ; délai prêté aux adversaires ; passes plus rapides ; `L48` d'abord.
- **Risques** : « attaquer si gêné » peu appuyé au réel de 4 à 9 m ; rayon de 5 m sans repère réel ; menace surestimée, donc effet petit ; ballon plus long à arriver ; course inutile et couverture du presseur ; Vision et Anticipation lues aussi dans la posture.
- **Critère d'arrêt** : A1, B1, B2, B3 ou validité manqués : pas de code. S1, S2, S3 ou une garde manqués deux fois : retrait. Dans les deux cas : D-137 en dette, question close, `L48` ensuite. Exception à la DEC-256 pour ce seul ticket, compteur non remis à zéro.
- **Niveau** : 3. **Statut** : réouverture **validée par le propriétaire** le 30/12/2026 : « Rouvrir une seule fois » ; règle, contrat et ordre appliqués au titre de sa délégation du 29/12/2026 (DEC-343). **Calcul à blanc du 30/12/2026 : B1 et B3 manqués, pas de code, question close** (DEC-350).

### DEC-350 — `L27b` : règle refusée à blanc, question close ; l'écart des ailes ne vient pas de la seule façon de venir au ballon (Fred, niveau 3)
- **Date** : 30/12/2026 (après lecture du calcul à blanc)
- **Ticket** : `v2-realisme/L27b` ; concerne D-136, D-137, D-138, D-141, DEC-256, DEC-346, DEC-349
- **Question** : que faire d'une règle qui améliore deux mesures mais manque deux critères, et quelle cause garder ?
- **Contexte** : A1 et B2 tenus (− 1,38 m ; réceptions serrées − 2,5 points) ; B1 manqué (0,777 pour 0,823), B3 manqué (+ 0,44 point). Premier contact : 93 à 94 % restent sur l'aile depuis les vrais départs, 66 % depuis les nôtres ; depuis les nôtres, la règle du `L190c` monte à 87 %.
- **Décision** : pas de code, D-137 en dette, question close, aucune exception demandée. La venue au ballon n'est plus dite cause la plus probable des ailes vides (rectifie la DEC-346) : elle compte, comme le départ et le trajet de la passe, partage non établi (expert, 30/12/2026) ; place, élan, visée et vitesse du ballon à diagnostiquer sous D-141, D-136 et D-138, porte 4. Suite : `L48`, première moitié.
- **Alternative rejetée** : coder malgré B1 et B3 (critère changé après lecture, comme à la DEC-335).
- **Risques** : amélioration partielle abandonnée ; relevés et forme restent disponibles.
- **Critère d'arrêt** : sans objet.
- **Niveau** : 3. **Statut** : arrêt prévu par la DEC-349, appliqué au titre de la délégation du propriétaire (DEC-343).

### DEC-351 — `L48`, première moitié : après une passe vers l'avant, le passeur va où son receveur aurait intérêt à lui rendre le ballon (Fred, niveau 3)
- **Date** : 30/12/2026 (avant toute mesure de l'avance du passeur ; comptages SkillCorner des retours déjà lus)
- **Ticket** : `v2-realisme/L48`, `31a` ; concerne D-131, D-135, D-136, D-140, DEC-256, DEC-321, DEC-332, DEC-340, DEC-343, DEC-348
- **Question** : que fait le passeur après sa passe, et comment le juger ?
- **Contexte** : derrière le ballon, il est exclu des appels (`cerveau._call_rank`) et trotte vers sa place. Une-deux : 5,3 à 5,8 par équipe dans les relevés récents, contre 1,58 au ticket ; retours déjà fréquents (5,3 à 5,7 % ; réel 3,8 %, autre définition).
- **Décision** : (1) passe au sol vers l'avant ou à hauteur : six points devant lui, rayon d'Off the Ball, notés par le calcul du porteur ; il y va si le meilleur vaut mieux que sa place, 3 s au plus. (2) Hors du plafond d'appelants, sans plan de passe ni tirage. (3) Avance propre mesurée au réel et chez nous, puis calcul à blanc, puis code. (4) Une-deux : témoin.
- **Justification** : corrige la cause lue dans le code ; calculs existants ; aucune constante nouvelle ; Off the Ball lu une fois.
- **Alternatives rejetées** : plan avec retour au passeur (bonus de 30 %) ; chance de repartir par courbe ; place prise à un appelant ; course comptée dans le choix de la passe (`L190f`) ; passes en retrait incluses (déjà couvertes par les appels).
- **Risques** : départs trop fréquents ; milieu ouvert à la perte ; courses inutiles ; allure sans repère réel ; constante de D-140 dans la valeur.
- **Critère d'arrêt** : A1, A2, B1 à B4 ou validité manqués : pas de code. S1, S2 ou une garde manqués deux fois : retrait. Pas de seconde forme ; dette, puis lot suivant de la DEC-340.
- **Niveau** : 3. **Statut** : appliquée au titre de la délégation du propriétaire du 29/12/2026 (DEC-343). **Arrêtée le 30/12/2026 après A1, avant tout code (DEC-352)** ; rectifiée : les retours au passeur sont trois fois plus rares chez nous (3,2 contre 10,0 % en 3 s, même définition), et S2 visait le mauvais sens.

### DEC-352 — `L48a` : règle du passeur arrêtée après A1, malgré A1 tenu (Fred, niveau 3)
- **Date** : 30/12/2026 (après lecture d'A1, avant A2)
- **Ticket** : `v2-realisme/L48a`, `L27` ; concerne D-135, D-137, D-143, D-144, DEC-108, DEC-260, DEC-343, DEC-351
- **Question** : A1 est tenu, mais notre passeur avance déjà autant que le vrai ; faut-il poursuivre ?
- **Contexte** : avance propre − 0,84 m contre + 0,13 (A1 tenu) ; avance brute 1,68 contre 1,34, réel − nous − 0,34 [− 0,66 ; − 0,06] ; partenaires 2,52 contre 1,21, − 1,31 [− 1,55 ; − 1,08] ; retours en 3 s 3,2 contre 10,0 % ; avance au retour 2,31 contre 0,58 m.
- **Décision** : ni A2 ni code ; ticket clos ; deux constats en dette au `L27` (partenaires qui montent trop, D-143 ; retours trop rares, D-144) ; suite dans l'ordre de la DEC-340.
- **Justification** : la règle compenserait la montée des partenaires par celle du passeur ; A2 et B1, relatifs aux partenaires, ne le verraient pas.
- **Alternatives rejetées** : lire A2 ; plafond ajouté sur l'avance brute (déjà dépassé avant la règle) ; corriger le bloc dans ce ticket (second essai sous un autre nom).
- **Risques** : arrêt décidé après lecture, non prévu au contrat ; la moitié des passes réelles écartées par la caméra ; cause de la montée non établie.
- **Critère d'arrêt** : sans objet.
- **Niveau** : 3. **Statut** : appliquée au titre de la délégation du propriétaire du 29/12/2026 (DEC-343) ; le cas n'étant pas prévu au contrat, l'arrêt lui est signalé au rapport et il peut le lever.

### DEC-353 — `L206` : contrôle à 1,7 s, et premier défenseur qui s'arrête à la distance qui lui laisse le temps de réagir (Fred, niveau 3 ; propriétaire)
- **Date** : 30/12/2026
- **Ticket** : `v2-realisme/L206` ; concerne D-43, D-46, DEC-192 à DEC-194, DEC-323, DEC-343 à DEC-345
- **Question** : comment rendre du temps et de l'espace au joueur qui reçoit ?
- **Contexte** : adversaire à 2 m ou moins 1 s après la réception, 66 % contre 16 au réel ; possession après une passe 2,03 s contre 1,62.
- **Décision** : `RECEPTION_CALM_S` 2,3 → 1,7 s ; distance d'arrêt du presseur = Aggression + ce que le porteur gagnerait en démarrant pendant son délai de réaction (Anticipation), une fois tourné vers le but, jamais prise en reculant, nulle s'il atteint le ballon avant lui ; approche bornée par ce même délai. Direction du porteur fermée.
- **Justification** : causes mesurées par l'analyse d'amont ; une constante calée sur le réel, aucune autre.
- **Alternatives rejetées** : engagement tiré au sort, distance fixe de 5 m (rustines) ; allure de presse réduite (sans repère) ; contrôle × 0,5 ; condition de couverture (toujours vraie dans notre camp) ; freinage seul (première forme, démentie à l'essai).
- **Risques** : tirs et buts en hausse ; récupérations et tacles en baisse ; passes en hausse ; cumul d'Anticipation.
- **Critère d'arrêt** : contrat du ticket.
- **Niveau** : 3. **Statut** : validée par le propriétaire le 30/12/2026, « Oui, lance le L206 avec les deux changements », puis, pour la distance d'arrêt et le seuil à 2 s ramené à un relevé, « Oui, lance la série avec l'écart à 2 s seulement rapporté ».

### DEC-354 — Feuille de route indicative, analyse d'ensemble avant chaque chantier (propriétaire)
- **Date** : 30/12/2026
- **Ticket** : `v2-realisme/L206` ; concerne `L136`, DEC-340
- **Décision du propriétaire** : « Oui la roadmap n'est quindicative. Ton expertise est bien plus fiable et relèvera peut être des points manqués » ; « l'ordre n'est peut être pas optimal et une analyse de ta part avant chaque chantier sera nécessaire pour peut être corriger un défaut qui n'était peut être pas dans la roadmap ».
- **Portée** : l'ordre des phases (`L136`) et des lots devient indicatif ; portes, seuils, double verdict et fusion sur « GO » inchangés. Règle écrite dans `CLAUDE.md`, « Méthode ».
- **Statut** : validée par le propriétaire le 30/12/2026.

### DEC-355 — Amélioration partielle acceptée, sous quatre conditions (Claude ; propriétaire)
- **Date** : 30/12/2026 (pendant la série du `L206`, avant toute lecture ; le `L206` garde ses critères)
- **Ticket** : méthode ; concerne DEC-155, DEC-256, `L27b`
- **Question du propriétaire** : « si une modification est efficace mais pas non plus parfaite pourrait on l'accepter ? », puis « je ne veux pas que tu me donnes raison pour me faire plaisir. L'exigence pour le projet est toujours là ».
- **Contexte** : sur les sept derniers refus, un seul portait sur un progrès établi (`L27b`, 66,4 → 77,7 % pour 82,3 demandés, calcul à blanc) ; les autres étaient sans effet, nuisibles, ou visaient la mauvaise cause.
- **Décision** : gardée si (1) gain vers le réel prouvé, (2) aucune garde dégradée hors bande, (3) cause et non rustine, (4) écart restant en dette chiffrée. Le seuil visé devient un objectif.
- **Suite** : `L27b` rejugé après le `L206`, sur le moteur d'alors, si ce dernier est gardé.
- **Risques** : accumulation de petites dégradations, chacune dans sa bande : la dérive cumulée des portes reste bloquante.
- **Statut** : validée par le propriétaire le 30/12/2026, « Oui, inscris la règle dans la méthode du projet ».

### DEC-356 — `L206` gardé sous condition sur la branche de travail malgré des gardes manquées (Claude ; propriétaire)
- **Date** : 30/12/2026 (après la série et le rejeu)
- **Ticket** : `v2-realisme/L206` ; concerne DEC-353, DEC-355, D-46, D-145 à D-148
- **Question** : critères tenus deux fois, gardes manquées deux fois ; le contrat demande le retrait.
- **Contexte** : pressés à 1 s 65,8 → 33,8 % (réel 15,6) ; face-à-face 15,4 → 21,8 par match ; tirs + 10,6 % ; hors-jeu, rôles, course inutile en hausse, surtout avec 15 % de passes en plus ; tacles 48 → 25.
- **Décision** : gardé, jamais dans `main` avant le ticket suivant, qui corrige la protection de la profondeur ; face-à-face non revenus à leur niveau d'avant (15,4 par match, bande de garde) : les deux sont retirés. Exception au contrat du `L206` et à la DEC-355, valable pour ce seul ticket.
- **Justification** : première correction à la cause ; le pressing au contact masquait un défaut de la défense (hypothèse, non établie).
- **Alternatives rejetées** : retirer les deux (lettre du contrat) ; contrôle seul (porteurs toujours serrés, 62,9 %, et gardes manquées aussi).
- **Risques** : base imparfaite, deux tickets perdus au lieu d'un.
- **À savoir** : la garde de la dette MDC (course rapide, − 16,3 % contre le `L164c2`) est ré-acceptée à titre provisoire dans cette même condition ; ce chiffre précis n'avait pas été donné au propriétaire (il avait la baisse d'ensemble, − 11 %), il lui est signalé au rapport.
- **Complément du même jour** : l'expert a relevé que le propriétaire n'avait pas eu l'attaquant laissé seul (+ 1,3 ; + 0,9 point), les allers-retours (+ 13 %), les sauts de la dernière ligne (+ 6,2 %, non confirmés ensuite au rejeu, + 4,8 %, dans la bande), le MDC (− 16 %) ni la dérive contre la porte 1 (buts + 14,0 et + 19,9 %, tirs + 13,3 et + 10,6 %, course rapide − 20,4 et − 21,5 %, bloquante à la porte 3 en l'état). Donnés, décision reposée : « Maintenir », même condition.
- **Statut** : validée par le propriétaire le 30/12/2026, « Oui », puis « Maintenir ».

### DEC-357 — `L206` : paires d'attributs du presseur déclarées, moteur inchangé (Fred, niveau 3 ; propriétaire)
- **Date** : 30/12/2026
- **Ticket** : `v2-realisme/L206` ; concerne DEC-034, DEC-353, D-146, D-148
- **Question** : le contrôle « 99 contre 11 » voit quatre paires non déclarées sur la distance du presseur ; double comptage ou voulu ?
- **Contexte** : Pace et Acceleration n'entrent que par « il atteint le ballon avant le porteur » ; elles annulent la marge sans passer sous la distance d'arrêt (Aggression). Aggression et Anticipation s'additionnent : environ 1,2 m (99 et 99) à 3,9 m (11 et 11) face à un porteur arrêté de face, calcul à la main.
- **Décision** : quatre lignes déclarées, ligne Aggression + Anticipation complétée ; Acceleration + Anticipation d'abord non déclarée (aucun cas vu), puis vue par la suite complète (un cas, sortie `defense.standoff_margin_m`) et déclarée : même clause que Anticipation + Pace, mêmes trois qualités (avis de Fred).
- **Alternatives rejetées** : changer la clause (série à rejouer, forme fermée).
- **Risques** : mauvais lecteurs trop loin ; à Aggression 99 et Anticipation 55, arrêt vers 2,3 m, hors du tacle debout (1,5 m), sans doute une part de la chute des tacles (D-148) ; marge par tout ou rien, oscillation possible de la cible, non mesurée. À relire au `L207` puis à la porte 4.
- **Statut** : validée par le propriétaire le 30/12/2026, « Oui, on garde les trois qualités ».

### DEC-358 — `L206` : agilité du presseur et champ laissé à un porteur rapide (Fred, niveau 3 ; propriétaire)
- **Date** : 30/12/2026
- **Ticket** : `v2-realisme/L206` ; concerne DEC-034, DEC-286, DEC-353, DEC-357, D-146, D-149
- **Question** : Acceleration + Agility et Agility + Pace sur `defense.standoff_margin_m`, vues par la suite complète : double comptage ou voulu ?
- **Rectification** : la question a d'abord été posée sur le porteur, à tort (prémisse fausse de Claude, reprise par Fred, démentie par l'expert). Le contrôle ne fait varier que le premier paramètre, donc le presseur. Vérifié : graine 1, premier instant, son arrivée au ballon passe de 3,239 à 3,158 s quand son Agility va de 11 à 99, celle du porteur est de 3,186 s.
- **Contexte** : lancé à contresens du ballon, il freine (Agility), relance (Acceleration) et court (Pace) : un seul temps d'arrivée (DEC-286), qui annule la marge s'il arrive avant le porteur, sans passer sous la distance d'arrêt.
- **Décision** : deux lignes déclarées pour le presseur, prouvées par une scène dédiée (DEC-037), moteur inchangé. Pour le porteur, règle gardée aussi : marge d'environ 2,05 m si Pace et Acceleration valent 99, 1,0 m si elles valent 11 (presseur à Anticipation 55, porteur arrêté de face, calcul à la main) ; ce contrôle ne sonde pas les attributs du porteur (D-149).
- **Alternatives rejetées** : changer la règle (séries à rejouer, forme fermée).
- **Risques** : défenseurs vifs un peu trop souvent au ballon, joueurs rapides trop avantagés même sans courir, sans source chiffrée ; bascule par tout ou rien (DEC-357). À relire à la porte 4.
- **Statut** : validée par le propriétaire le 30/12/2026 : porteur, « Oui, on garde cette règle » ; défenseur, « Garder ».

### DEC-359 — Effet secondaire d'un ticket : volume ou comportement (Claude ; propriétaire)
- **Date** : 30/12/2026
- **Ticket** : méthode ; précise la condition (2) de DEC-355 ; concerne DEC-155, DEC-256, DEC-257
- **Question du propriétaire** : un ticket qui améliore sa cible mais dégrade un autre aspect par conséquence est-il problématique, et à partir de quand l'annuler ?
- **Décision** : volume dégradé et expliqué (tirs, buts, passes, corners, distances) : accepté, en dette chiffrée avec son ticket porteur. Comportement dégradé : un seul ticket pour le corriger, sinon retrait. Doute : comportement. Dégradation inexpliquée, attribut qui perd son effet ou agit à l'envers : retrait ou correction avant de garder. Le total des dégradations acceptées se compare à la référence fixe à chaque porte.
- **Pour** : la calibration règle des quantités ; elle ne répare pas un comportement faux, elle le masque.
- **Risques** : appeler « volume » ce qui est un comportement ; dérive lente. Les seuils des portes ne changent pas.
- **Statut** : validée par le propriétaire le 30/12/2026, « Oui, inscris cette distinction dans la méthode du projet ».

### DEC-360 — `L207` : le premier défenseur garde sa distance côté but (Fred, niveau 3)
- **Date** : 30/12/2026
- **Ticket** : `v2-realisme/L207` ; concerne D-47, D-145, DEC-184, DEC-353, DEC-355, DEC-356, DEC-359
- **Question** : de quel côté du porteur le premier défenseur garde-t-il ses distances ?
- **Contexte** : essai exploratoire, 100 matchs par version : face-à-face par match 15,49 avant le `L206`, 21,49 avec lui, 15,91 à l'essai ; porteurs serrés à 1 s 66 / 34 / 43 % (réel 16 ; 34 % lu sur d'autres graines).
- **Décision proposée** : quand il garde une marge, il la prend entre le porteur et son but, arc de passe inchangé ; marge nulle : au plus court, comme aujourd'hui. Une seule forme.
- **Justification** : le `L206` a fixé la distance, jamais le côté ; aucune constante ni lecture d'attribut.
- **Alternatives rejetées** : distance gardée seulement si déjà côté but (18,81 face-à-face) ; contournement à distance (jamais essayé) ; hauteur de ligne (réfutée) ; Positioning (effet nouveau).
- **Risques** : saut de cible quand la marge s'ouvre, porteurs plus serrés qu'au `L206`, mécanisme en partie seulement confirmé (« personne devant » baisse peu) ; règle proche retirée au `L20b1` (DEC-184).
- **Critère d'arrêt** : C1 (face-à-face contre le `L205`) ou C3 (gain du `L206`) manqué sur les deux tranches de graines : retrait du `L206` et du `L207`.
- **Statut** : validée par le propriétaire le 30/12/2026, « Ok », à la question « Le premier défenseur qui garde ses distances doit-il toujours se placer entre le porteur et son but ? » (chiffres d'essai et retrait des deux en cas d'échec donnés).

### DEC-361 — `L206` et `L207` retirés : condition de DEC-356 non remplie (Fred, niveau 3)
- **Date** : 30/12/2026
- **Ticket** : `v2-realisme/L206`, `v2-realisme/L207` ; concerne DEC-353, DEC-355 à DEC-360, D-46, D-145 à D-150
- **Question** : garder avec dette ou retirer ?
- **Contexte** : face-à-face 15,40 → 16,36 par match sur 200 matchs, + 6,20 % pour une bande de 5,33 (critère C1, écrit avant la série) ; pour 1 000 passes 11,8 → 10,8 ; tirs en face-à-face 2,10 → 2,08 ; porteurs serrés à 1 s 66 → 43 % (réel 16) ; hors-jeu + 24 %, course rapide − 9 %, attaquant laissé seul + 1,25 et + 1,64 point (bande 1,00 ; relevé à la revue, après la recommandation de Fred).
- **Décision** : retrait des deux, moteur revenu au `L205` (`c9614606c570ec73`) ; correctif, tests et lignes de la carte archivés (`.scratch/v2-realisme/mesures/L207-correctif-retire.patch`), reprise possible sur la seule décision du propriétaire.
- **Justification** : condition explicite du propriétaire, maintenue après lecture des chiffres ; critère écrit avant la série. La délégation du jour (« Je valide automatiquement toutes les recommandations des experts donc ne me sollicite pas », `L207` et ticket suivant) valide les avis d'experts, elle ne lève pas une condition qu'il a posée.
- **Alternative rejetée** : garde avec dette au titre de DEC-359 : mesure changée après lecture, condition levée sans lui. Avis de fond de Fred, noté sans être appliqué : sans cette condition, il aurait proposé de garder avec dette.
- **Risques** : gain réel abandonné.
- **Conséquences** : DEC-353, DEC-357, DEC-358 et DEC-360 sans objet tant que le correctif n'est pas repris ; DEC-355 et DEC-359 (méthode) restent en vigueur.
- **Statut** : application de DEC-356 (« Oui », puis « Maintenir », 30/12/2026) ; recommandation d'expert couverte par la délégation du 30/12/2026.

### DEC-362 — `L27c` : montée des partenaires après une passe ; `L27b` non rejugé (Fred, niveau 3)
- **Date** : 31/12/2026
- **Ticket** : `v2-realisme/L27c` ; concerne D-143, D-135, D-136, D-148, DEC-256, DEC-349, DEC-350, DEC-355, DEC-359, DEC-361
- **Question** : quel ticket après le retrait du `L206` et du `L207` ?
- **Contexte** : la DEC-355 ne prévoyait de rejuger le `L27b` que si le `L206` était gardé ; le propriétaire l'avait rouvert « une seule fois ». Partenaires du passeur : + 2,52 m en 2 s contre 1,21 au réel (`L48a`).
- **Décision** : D-143, mesure puis une seule forme choisie par une règle écrite d'avance ; `L27b` repris sur la seule décision du propriétaire.
- **Justification** : écart établi, cause plausible dans le code (la ligne avec ballon suit la moitié de l'avance du ballon, vol compris), première tentative.
- **Alternatives rejetées** : `L27b` codé (condition non remplie, un critère dégradé à blanc) ; D-141 (pas de correctif unique) ; D-147 (pas de cause) ; dédoublement ; `L167`.
- **Risques** : excès dû au tri des passes réelles par la caméra ; moins de soutien devant ; tirs et buts en baisse. Chance de garder du code estimée à une sur trois.
- **Critère d'arrêt** : fiche du ticket (retrait sans seconde forme, D-143 en dette à la porte 4).
- **Statut** : recommandation couverte par la délégation du propriétaire du 30/12/2026 (`L207` et ticket suivant), pour ce seul ticket.

### DEC-363 — `L27c` : aucune forme retenue, pas de code ; l'ampleur du suivi du ballon est écartée, son délai n'est pas testé (arrêt prévu par la DEC-362)
- **Date** : 31/12/2026
- **Ticket** : `v2-realisme/L27c` ; concerne D-143, D-151, DEC-362
- **Question** : quelle correction pour des partenaires qui montent trop après une passe vers l'avant ?
- **Contexte** : excès confirmé, + 1,55 m à 2 s [1,28 ; 1,82] ; il existe déjà avant la passe (0,57 m/s) et continue après le contrôle (0,84). La vraie ligne suit le ballon plus que la nôtre (0,620 contre 0,537 m par mètre).
- **Décision** : pas de code ; `LINE_BALL_FOLLOW` reste à 0,5 ; D-143 en dette. Deux pistes, sans vote (4 matchs) : le porteur semble avancer trop avant de passer (D-151), et les partenaires montent de 0,39 m par mètre de ballon contre 0,20 à court terme : leur délai de réponse n'est ni testé ni proposé.
- **Alternatives rejetées** : baisser le suivi du ballon (éloigne du réel) ; tenir la ligne pendant le vol (l'excès n'y naît pas) ; une troisième forme (interdite par le contrat).
- **Risques** : pente de la vraie ligne souvent lue sur des places estimées (caméra) ; association, pas cause.
- **Statut** : application d'un contrat écrit avant la lecture, couvert par la délégation du propriétaire du 30/12/2026, qui s'arrête avec ce ticket.

### DEC-364 — `L206` et `L207` remis en service, limite de 15,4 face-à-face levée (Claude ; propriétaire)
- **Date** : 31/12/2026
- **Ticket** : `v2-realisme/L208` ; annule la DEC-361 ; lève la condition de la DEC-356 ; concerne DEC-353, DEC-357, DEC-358, DEC-360, D-145 à D-150
- **Question du propriétaire** : « Valider le l206 et l207 est vraiment problématique ? Je cherche quelque chose qui se rapproche de la réalité. Pas la réalité pure ».
- **Contexte** : la limite de 15,4 venait de notre ancien moteur, jamais du réel ; proposée par Claude. Défauts donnés avant la décision : attaquant laissé seul 20 → 21,5 %, un hors-jeu de plus, 16 % de passes en plus, 9 % de course rapide en moins, gain d'espace d'une seconde.
- **Décision** : les deux règles reviennent, moteur identique à celui de la série du `L207` (`76f2834e0e753821`) ; défauts en dette ; rien dans `main`.
- **Mesuré après la décision, à lui signaler** : au réel 12,6 face-à-face par match (nous 15,1 puis 16,0) et 2,4 attaquants vraiment seuls (nous 6,8 puis 6,7) ; passes 1 305 puis 1 520 pour environ 950. Écart moyen au réel 0,577 → 0,571 : un léger mieux, pas un grand progrès d'ensemble.
- **Risques** : passes, hors-jeu et tacles plus loin du réel ; base plus vive pour les tickets suivants.
- **Statut** : validée par le propriétaire le 31/12/2026 : « Oui, remets le L206 et le L207 et change la méthode ».

### DEC-365 — Méthode : juger chaque changement sur sa distance au réel (Claude ; propriétaire)
- **Date** : 31/12/2026
- **Ticket** : méthode, inscrite au `L208` ; remplace la condition (2) de la DEC-355 et la règle de retrait de la DEC-359 ; concerne DEC-155, DEC-256, DEC-257, DEC-354
- **Constat** : depuis le `L205`, aucun changement du jeu gardé ; les gardes comparaient chaque essai à notre moteur précédent, pas au réel.
- **Décision** : (1) un changement est gardé si sa cible se rapproche du réel de façon établie, si l'écart moyen de `docs/DISTANCE_AU_REEL.md` n'augmente pas, s'il corrige une cause et s'il ne crée pas de défaut choquant à l'écran ; (2) une marge « assez proche » par indicateur : dedans, on n'y touche plus ; (3) un essai rapide avant tout ticket, un ticket seulement si l'effet est net. Les gardes contre le moteur précédent deviennent un rapport.
- **Inchangé** : aucune rustine ; portes et leurs seuils ; fidélité aux attributs ; déterminisme et tests ; contrat écrit avant la série ; rien dans `main` sans demande.
- **Risques** : accepter une dérive en appelant « moyenne » une compensation : chaque ligne qui s'éloigne est citée au rapport et en dette. Les marges (20 %, 30 % pour les comportements rares) sont proposées, pas encore validées.
- **Statut** : principe validé par le propriétaire le 31/12/2026 : « Oui, remets le L206 et le L207 et change la méthode » ; marges à valider.

### DEC-366 — Nouveau projet : matchs courts, feuille de route et méthode simplifiées (propriétaire)
- **Date** : 31/12/2026
- **Ticket** : `format-court/01` ; remplace l'ordre des phases (`L136`), les portes 4 et 5, la règle d'or « avant `L80` », DEC-108, DEC-109 à DEC-111, DEC-256 à DEC-259 pour la suite du projet ; la DEC-365 reste vraie dans son principe (juger sur le but, pas sur l'ancien moteur)
- **Demande** : « Les mi temps vont maintenant durer 12 min chacunes. Le chrono lui affichera toujours 90 min donc il sera légèrement en avance rapide. On oublie les options résumé et temps fort. Les attributs joueurs doivent toujours être fidèlement représentés et le nombre de buts par match doit osciller entre 2,7 et 3 en moyenne. Il y aura donc moins de temps morts. Le rendu doit demeurer assez réaliste a l'oeil au niveau de 'a variété des situations et la richesse. Refais la roadmap et continuons sur ce nouveau projet plus simple ».
- **Réponses aux huit questions** : statistiques « Ce qui a été joué » ; buts par « Plus d'occasions » ; gardés « Cartons et expulsions, Remplacements, Coups de pied arrêtés, Styles et gestes des joueurs » ; méthode « Oui, l'alléger » ; fatigue « Oui, comme sur 90 min » ; ancien moteur « Seulement en arrière-plan » ; d'abord « Les buts et le rythme » ; surprises : « j'espérais que les attributs pourraient jouer de manière réaliste sans qu'on [généralise] une règle pré établie de ce type. Ici je serai exigeant concernant le réalisme, évidemment les surprises peuvent exister mais a fréquence réaliste et certe fréquence dépendra de l'écart de niveau entre les 2 équipes ».
- **Accélération** : « je ne suis pas contre accélérer très légèrement la vitesse de jeu. Cela doit rester extrêmement léger à l'oeil pour commencer […] Je ne veux pas de larcade ». Choix de Claude : 10 %, à la lecture seulement, moteur en temps réel.
- **Délégation** : « Continue sans moi jusqu'à nouvel ordre » : enchaîner les étapes ; ni `main`, ni acceptation des réserves de fond.
- **Constantes** : 12 min par période, chrono sur 90, `PLAYBACK_SPEED` 1,1, `EFFORT_SCALE` 3 (énergie finale des attaquants dans la cible du 09/12/2026), attentes comptées 3 s et 6 s (durées déjà montrées par l'écran).
- **Statut** : validée par le propriétaire le 31/12/2026 (citations ci-dessus) ; valeurs 10 % et 3 choisies par Claude, confirmées (propriétaire, 31/12/2026 : « Je confirme les trois points, continue l'étape 2 »).

### DEC-367 — Marge du premier défenseur : trois paires déclarées aussi sur la place visée (Claude)
- **Date** : 31/12/2026
- **Ticket** : `format-court/01` ; applique DEC-357 et DEC-358 ; concerne DEC-034, D-148, D-149
- **Constat** : premier contrôle « 99 contre 11 » complet (32 graines) avec la règle côté but (`L207`) : Acceleration + Anticipation (2 cas), Aggression + Agility (1), Agility + Anticipation (1) sur la cible de l'action `presser`. Le critère d'arrêt du `L208` (« une paire d'attributs non déclarée apparaît ») est atteint.
- **Analyse** : aucun mécanisme nouveau. La cible est la distance d'arrêt (Aggression) plus la marge (Anticipation), que le temps d'arrivée du presseur (Pace, Acceleration, Agility) annule s'il atteint le ballon avant le porteur. Le propriétaire a gardé ces qualités sur la marge ; les lignes ne nommaient que la marge ou d'autres paires de la même cible.
- **Décision** : trois lignes déclarées, moteur inchangé.
- **Alternative** : retirer Agility du temps d'arrivée du presseur (nouvelle série, seconde loi d'arrivée, contraire à la DEC-286).
- **Risques** : ceux des DEC-357 et DEC-358 ; élargir une déclaration peut masquer un futur cumul sur cette cible.
- **Statut** : application des réponses du propriétaire du 30/12/2026 (« Oui, on garde les trois qualités », « Garder ») ; retour vers lui prévu par le critère d'arrêt, fait : validée (propriétaire, 31/12/2026 : « Je confirme les trois points, continue l'étape 2 »), les trois points étant l'accélération de 10 %, la fatigue comptée trois fois et ces trois paires.

### DEC-368 — Objectif premier : joueurs reconnaissables et jeu varié (propriétaire)
- **Date** : 31/12/2026
- **Ticket** : `format-court` ; précise la DEC-366, change l'ordre des étapes ; la distance au réel (DEC-365) devient un garde-fou, plus le but
- **Demande** : « Le maître mot n'est plus le réalisme absolu meme si les matchs doivent rester très cohérents et réalistes a l'oeil. Ce sera maintenant le respect des attributs joueurs, ce qui doit vraiment se refléter dans leur style de jeu (ex: quand je vois pedri et Bellingham je dois sentir une vraie différence meme si ce sont 2 très bons joueurs) et aussi la variété du moteur. Je ne veux pas avoir la sensation de voir les mêmes actions et les mêmes buts comme ça peut être le cas dans certains jeux de foot. Les passes, mouvements circuits de jeux, frappes , arrêts doivent tous être très variés comme dans le vrai foot. Ceci sera notre nouvel objectif ».
- **Constat du code** : le style calculé (Pedri meneur de jeu, Bellingham mezzala, Valverde box to box) ne change que la place sur le terrain (`roles`, `bloc.style_expression`), jamais les choix balle au pied ; les gestes préférés ne servent qu'à choisir le style.
- **Décision** : étape 2 consacrée à la personnalité, 3 et 4 à la variété ; deux mesures à chaque lot, identité et variété. Les buts se règlent à la fin.
- **Risques** : caricature (un joueur qui fait toujours la même chose) : la variété se mesure aussi joueur par joueur ; double comptage attribut + style sur une même grandeur : règle R1 et contrôle « 99 contre 11 » maintenus.
- **Statut** : validée par le propriétaire le 31/12/2026 (citation ci-dessus) ; ordre des étapes proposé par Claude.

### DEC-369 — Contrôles et documents allégés (propriétaire)
- **Date** : 31/12/2026
- **Ticket** : `format-court/01` ; complète la DEC-366
- **Demande** : « Fais en sorte d'alléger de manière substantielle les temps de travail suite a ce changement de projet ».
- **Décision** : une clôture par étape ; tests des outils de mesure des tickets clos hors de la suite courante (`scripts/suite_github.ARCHIVES`, 70 % de son temps ; relancés avec `OUTILS=1` ou en nommant le fichier) ; contrôle « 99 contre 11 » complet une fois par étape ; suivi des estimations, `PLAN_V2`, `INDICATEURS_V2` et leçons arrêtés ; feuille de route ramenée à environ 43 h.
- **Risques** : un ancien outil peut se casser sans bruit ; le relancer avec ses tests avant de s'en servir.
- **Statut** : demande du propriétaire du 31/12/2026 (citation ci-dessus) ; moyens choisis par Claude.

### DEC-370 — Personnalité : le style et le profil orientent les choix et les courses (Claude)
- **Date** : 31/12/2026
- **Ticket** : `format-court/02` ; applique la DEC-368 ; étend la DEC des styles du 05/12/2026 (le style ne changeait que la place)
- **Question** : comment faire sentir la différence entre deux très bons joueurs sans changer leur réussite ?
- **Décision** : un penchant par famille de choix, ajouté à la valeur perçue (au plus 0,35 de la meilleure option), et une envie d'appel et un ordre d'attaque de la surface propres au style (la place, elle, reste à la seule loi du bloc). Source : style (0,5), écart des notes à la moyenne du joueur (0,5), gestes préférés (0,15) : le propriétaire pensait « surtout aux attributs et au style ».
- **Alternatives rejetées** : gestes préférés comme source principale (première version, contraire à son message) ; dose forte (0,55 et 1,5) : caricature ; règles écrites par joueur.
- **Risques** : caricature, surveillée par le temps de ballon ; moins de variété des tirs (dribble), étape 3 ; Flair retiré des penchants après la relecture de l'expert (il agissait déjà par le goût du risque).
- **Statut** : constantes provisoires, à confirmer par le propriétaire à l'œil.

### DEC-371 — Anciens tickets et coachs conservés (propriétaire)
- **Date** : 31/12/2026
- **Ticket** : `format-court` ; précise les DEC-366 et DEC-368
- **Demandes** : « Les anciens tickets servant a améliorer et diversifier le jeu sont toujours valable » ; « Les coaching avec leur style doivent toujours être présent exactement comme dans l'ancien projet, le jeu en infériorité numérique, la conscience du score, les styles de coaching par défaut etc » ; « En fait tout ancien ticket apportant une plus value doit rester ».
- **État du moteur, dit au propriétaire** : les consignes du coach sont lues et tracées (`consignes`), sans aucun effet (`STYLE_LEVERS` vide) ; ni conscience du score, ni carton, ni jeu à dix, ni remplacement.
- **Décision** : une étape 4 « Coach et conscience du score », avant les frappes et les coups de pied arrêtés ; infériorité numérique et remplacements du coach à l'étape 7 ; contenu : les fiches de l'ancien chantier `v2-coach-et-gestion-de-match`, telles quelles. Les minutes de ces fiches se lisent au chrono affiché.
- **Conséquences** : plus de liste de réserve ; il reste environ 60 h, étapes 3 à 8.
- **Statut** : demandes du propriétaire du 31/12/2026 (citations ci-dessus) ; ordre proposé par Claude.

### DEC-372 — Frappes et coups de pied arrêtés avant le coach (propriétaire)
- **Date** : 31/12/2026
- **Ticket** : `format-court` ; remplace l'ordre et les numéros d'étape de la DEC-371
- **Demande** : « Les étapes 5 et 6 devraient passer devant l'étape 4 je pense. Qu'en penses tu honnêtement ? » ; avis de Claude : d'accord.
- **Décision** : 4 duels, frappes et arrêts ; 5 coups de pied arrêtés ; 6 coach et conscience du score ; 7, 8 inchangées. Contenu et durées inchangés.
- **Raisons** : les frappes et les arrêts servent directement l'objectif premier (DEC-368) ; le coach règle ensuite un jeu plus riche, juste avant les remplacements qu'il décide.
- **Risque** : les styles d'équipe changeront le nombre de tirs et de buts ; le réglage des buts reste donc à l'étape 8.
- **Statut** : ordre proposé par le propriétaire le 31/12/2026 (citation ci-dessus).

### DEC-373 — Pace + Teamwork : ligne déclarée étendue au repli (propriétaire)
- **Date** : 31/12/2026
- **Ticket** : `format-court/02` ; applique les DEC-034 et DEC-037
- **Constat** : contrôle « 99 contre 11 » complet (32 graines), 2 échecs. (1) Pace + Teamwork sur la place visée de `se replier`, 1 cas (graine 5, Eric Dier). (2) Trois lignes de la DEC-367 employées par aucun cas : la personnalité change les matchs tirés.
- **Analyse** : (1) même fonction (`bloc.Bloc.target`) et même mécanisme que pour `se replacer` et `tenir sa place`, déjà acceptés : retard de ligne à 0, Teamwork ne change plus rien ; Pace neutre dans la hauteur de ligne, Pace ne change plus rien. (2) mécanisme présent, prouvé par une scène dédiée et ses mutations.
- **Décision** : `se replier` ajouté à la ligne Pace + Teamwork ; trois scènes dédiées ; moteur inchangé.
- **Risques** : élargir une déclaration peut masquer un futur cumul sur cette place.
- **Statut** : proposée par Claude ; validée (propriétaire, 31/12/2026 : « Oui, je suis d'accord pour le repli »).

### DEC-374 — Une clôture et un commit par lot de 2 à 4 h (propriétaire)
- **Date** : 31/12/2026
- **Ticket** : `format-court` ; remplace « une clôture par étape » de la DEC-369
- **Demande** : « Gardes tu les lots et tickets? Car traiter des étapes entières ne me semble pas optimal ». Proposition de Claude : lots de 2 à 4 h, chacun testé, validé et commité ; réponse : « Je suis d'accord ».
- **Décision** : l'étape donne le thème et l'ordre, le lot est l'unité de travail, les anciens tickets sont son contenu, cochés ou écartés avec leur raison ; contrôle « 99 contre 11 » complet toujours une fois par étape.
- **Risque** : davantage de clôtures (cinq au lieu d'une à l'étape 3).
- **Statut** : validée par le propriétaire le 31/12/2026 (citation ci-dessus).

### DEC-375 — Grappes, jeu sur les côtés et pressing en premier (propriétaire)
- **Date** : 31/12/2026
- **Ticket** : `format-court/03` ; ordonne les lots de la DEC-374
- **Demande** : « Les chantiers prioritairez selon moi sont le pressing et le jeu latéral qui est quasi inexistant pour le moment » ; puis « Corriger l'effet grappe également est prioritaire. Les joueurs sont un peu trop agglutinés ».
- **Décision** : lot `03a` grappes, `03b` jeu sur les côtés, `03c` pressing ; les autres lots de l'étape 3 suivent. Les styles de coach au pressing (`L174`) restent à l'étape 6.
- **Statut** : priorités du propriétaire du 31/12/2026 (citation ci-dessus) ; ordre entre les trois proposé par Claude.

### DEC-376 — Le jeu s'aère au prix des tacles : lot 03a gardé, pressing juste après (propriétaire)
- **Date** : 31/12/2026
- **Ticket** : `format-court/03a`
- **Constat** : 100 mêmes matchs, contre l'étape 2 : buts 1,86 → 2,52, centres par équipe 1,47 → 4,59, buts nés d'un dribble 52 → 28 % ; mais tacles par match 10,6 → 3,4, fautes 5,9 → 3,4. Courses rapides : défenseurs centraux − 7 %, milieux défensifs + 9 %. Ballons libres disputés 44,3 → 40,9 par match (− 7,7 %).
- **Réponses du propriétaire** : « Garder, pressing juste après » ; « Oui, nouveaux repères » (courses) ; « Oui, nouveau repère » (ballons libres).
- **Décision** : `03a` clos avec la dette D-157 ; le lot pressing (`03c`) passe avant le jeu sur les côtés (`03b`) ; références des gardes déplacées sur la série `f31`.
- **Risque** : tant que le `03c` n'est pas livré, on voit peu de duels.
- **Statut** : validée par le propriétaire le 31/12/2026 (citations ci-dessus).

### DEC-377 — Réglages du lot 03a (Claude, provisoire)
- **Date** : 31/12/2026
- **Ticket** : `format-court/03a`
- **Décision** : `CONTAIN_SLOPE` 0,1 (mètre laissé au porteur par mètre qui le sépare du but, lu sur les vrais matchs) ; `CONTROL_AWAY_SHARE` 2 (essais du moteur seulement, aucun repère réel) ; `LINE_HEIGHT_WITH_BALL_M` 40 → 47 et `LINE_BALL_FOLLOW` 0,5 → 0,65 (ligne avec ballon du `09j`, validée le 16/11/2026 sur un ordre de grandeur, recalée sur 20 matchs SkillCorner ; remplace la DEC-363 sur ce point, qui gardait 0,5) ; pressing d'équipe sur passe en retrait, ou réception en reculant, seulement si le receveur est gêné ; couvreur derrière celui qui contient.
- **Alternatives rejetées** : place des milieux et des latéraux, ligne à 50 m, porteur plus attiré par le but, couverture limitée au dernier tiers (`mesures/03a-essais.log`).
- **Risques** : peu de duels jusqu'au `03c` (D-157) ; une seule source réelle.
- **À relire** : `CONTROL_AWAY_SHARE` contre le réel au `03f` (part des porteurs qui s'éloignent de l'adversaire, D-77 : 45 % au réel) ; propriétaire, 31/12/2026 : « Oui, provisoire ».
- **Statut** : constantes choisies par Claude sous la délégation du 31/12/2026, provisoires, à confirmer par le propriétaire à l'œil.

### DEC-378 — Pressing : plus de duels, un peu moins de buts, gardé (propriétaire)
- **Date** : 31/12/2026
- **Ticket** : `format-court/03c`
- **Constat, sur la première version** : tacles 3,4 → 9,7 par match, fautes 3,4 → 6,5, grappes 21,2 → 16,9 % ; buts 2,42 → 2,24 (392 matchs de chaque), sous le critère d'arrêt écrit (2,3) ; course rapide des défenseurs centraux et des milieux défensifs − 11 %.
- **Réponses du propriétaire** : « Garder le pressing (Recommandé) » (buts en dette, à rattraper au jeu sur les côtés puis aux duels et frappes) ; « Oui, nouveaux repères (Recommandé) » (courses) ; « Oui, on garde les deux (Recommandé) » (Marking avec Pace ou Acceleration sur la place du marqueur ; le cas n'existe plus dans la version livrée, rien n'est déclaré).
- **Suite** : version livrée plus simple (DEC-379), tous effets de même sens et plus petits : tacles 9,5, fautes 6,5, grappes 17,3 %, buts 2,31 (2,27 sur les 200 matchs prévus), courses rapides − 8 %.
- **Décision** : `03c` gardé ; dette D-158 ; références des gardes de course déplacées sur la série `f34`.
- **Risque** : buts au bas de la bande jusqu'au `03b` au moins.
- **Statut** : validée par le propriétaire le 31/12/2026 (citations ci-dessus).

### DEC-379 — Réglages du lot 03c (Claude, provisoire)
- **Date** : 31/12/2026
- **Ticket** : `format-court/03c`
- **Décision** : `_ATTEMPT_BASELINE` 0,047 → 0,165 et `_ATTEMPT_AMPLITUDE` 0,033 → 0,115 (remplace le calage du `11s`, 16/11/2026, fait quand les défenseurs collaient au porteur) ; `TRIGGER_S` 5 → 3 s (remplace la valeur du 02/11/2026).
- **Alternatives rejetées** : sortir plus souvent au contact (tacles presque inchangés) ; pressing d'équipe lancé sur la passe vers l'avant au lieu du retrait (codé, puis retiré : sur 192 mêmes matchs, grappes, tacles et tirs inchangés, buts 2,20 contre 2,36, aucun gain prouvé) ; pressing de 2 s (2,1 buts sur 48 matchs : écart non établi, alors que grappes et contact y sont plus proches du réel).
- **Risques** : le choix de 3 s contre 2 s n'est pas prouvé ; le porteur est encore serré à moins de 1,5 m 12 % du temps, contre 2,8 % au réel : si ce contact baisse, le taux de tentative sera à recaler.
- **À relire** : la durée (2 ou 3 s) quand les buts seront revenus dans la bande, au plus tard à l'étape 6 (`L174`) ; le taux, à l'étape 4 ; les trois valeurs à l'œil par le propriétaire.
- **Statut** : constantes choisies par Claude sous la délégation du 31/12/2026, provisoires.

### DEC-380 — Le match défile à 1,2 fois la réalité (propriétaire)
- **Date** : 31/12/2026
- **Ticket** : `format-court/03i` ; remplace les 10 % de la DEC-366 (`PLAYBACK_SPEED` 1,1)
- **Demande** : « Accélére encore un peu le jeu de 10% ».
- **Décision** : `PLAYBACK_SPEED` 1,2, périodes toujours de 12 minutes à l'écran, donc 28,8 minutes jouées au lieu de 26,4 ; `EFFORT_SCALE` 3 → 2,75, déduit, pour que la fatigue finale ne change pas (« Oui, comme sur 90 min »).
- **Alternative rejetée** : 1,21 (10 % de 1,1) : écart invisible, chiffre moins lisible.
- **Risque** : impression d'arcade, que le propriétaire refuse ; un seul chiffre à changer.
- **Statut** : demande du propriétaire du 31/12/2026 (citation ci-dessus) ; à confirmer à l'œil.

### DEC-381 — Jeu sur les côtés livré, tacles à reprendre, gardien provisoire (propriétaire)
- **Date** : 31/12/2026
- **Ticket** : `format-court/03b`
- **Constat** : ballon dans un couloir 24 → 29 % du temps, cinq joueurs à 8 m du ballon 17,8 → 11,2 %, buts 2,52 → 3,07 ; mais tacles 10,5 → 7,7, course rapide des défenseurs centraux et des milieux défensifs − 10 % environ, centres inchangés ; dans une scène de test, le gardien sort balle au pied 9,5 % du temps contre 7 % au plus.
- **Réponses du propriétaire** : « Oui, livrer (Recommandé) » ; « Oui, provisoirement (Recommandé) ».
- **Décision** : `03b` gardé ; dette D-168 (tacles, étape 4) ; références des gardes de course déplacées sur la série `f39` ; plafond de la scène du gardien 10 %, à ramener sous 7 au `03h`, lot suivant.
- **Statut** : validée par le propriétaire le 31/12/2026 (citations ci-dessus).

### DEC-382 — Réglages du lot 03b (Claude, provisoire)
- **Date** : 31/12/2026
- **Ticket** : `format-court/03b`
- **Décision** : `IDEAL_ARRIVAL_MPS` 6 → 8 m/s (7 500 vraies passes au sol de 10 à 35 m, 750 en l'air ; de 5 à 10 m, 1,6 m/s trop vite) ; `PRESSURE_KEEP_SHARE` 0,5 → 0,3, lue à l'arrivée du ballon et aussi pour la conduite ; table de coupe remesurée sur 37 766 passes du moteur ; engagement, séquence `AUTHORED:` : deux partenaires à 7 m derrière et 7 m de côté, mesurés sur 55 vrais coups d'envoi, le ballon va à l'un d'eux.
- **Conséquence sur des points validés** : passes de 50 m précises à 39, 56 et 72 % à Passing 40, 55 et 70 (47, 69 et 87 validés le 17/11/2026, 47, 64 et 80 depuis le `L38a`) : le receveur a moins de temps pour s'ajuster ; accepté par le propriétaire le 31/12/2026 (« Oui (Recommandé) »).
- **Alternatives rejetées** : voir plus loin, grille de danger plate, arrivée à 9 m/s (4 buts), poids 0,25 à 0,5 (essais du lot).
- **À relire** : le poids au `03d` ; la table à chaque changement du ballon.
- **Statut** : constantes choisies par Claude sous la délégation du 31/12/2026, provisoires.

### DEC-383 — Le propriétaire valide d'avance les recommandations des experts
- **Date** : 01/01/2027
- **Ticket** : `format-court/03h` et lots suivants de la feuille de route, jusqu'à ce qu'il dise d'arrêter
- **Citation** : « Continue automatiquement je valide automatiquement toutes les recommandations des experts donc ne me sollicite pas ».
- **Décision** : les réserves de l'expert sont appliquées dans le lot, ou inscrites en dette quand l'expert le propose, sans question au propriétaire. Un verdict `REJECTED` se corrige toujours. Les choix de constantes et les gardes déplacées restent écrits et lui seront présentés. Rien dans `main` sans demande.
- **Statut** : décision du propriétaire du 01/01/2027 (citation ci-dessus).

### DEC-384 — Réglages du lot 03h (Claude, provisoire)
- **Date** : 01/01/2027
- **Ticket** : `format-court/03h`
- **Décision** : vitesse des frappes selon la distance, le pied ou la tête (tables mesurées, `SHOT_POWER_PER_POINT` 0,003, `SHOT_SPEED_SPREAD` 0,12) ; `KEEPER_DIVE_MPS` 6 → 4,5 ; place du gardien mesurée (`DEPTH_POINTS`, face-à-face 0,25 → 0,2 et 6 → 4 m) ; `EMPTY_GOAL_COST_PER_S` 0,0025 ; erreur de jugement en part de la valeur de chaque option. `freinage._AIR_TABLES_MAX` 64 → 512 : mémoire de calcul des trajectoires, une par vitesse de frappe, résultats identiques. Gardes n° 18 et 22 : nouvelles références (43,6 → 54,7 ballons disputés ; 122,6 → 132,2 m, plafond 138,8).
- **Conséquence sur des points validés** : objectifs du `03b` sur les pertes du gardien (0,36 et 0,58 par match) remplacés par le réel mesuré (2,9 par match court) ; plongeon du `05l` (6 m/s, 22/11/2026) recalé, il compensait des frappes toutes à 30 m/s.
- **Alternatives rejetées** : erreur réduite de moitié ou agrandie ; prix d'un but contre son camp dans la passe en retrait ; plongeon à 4 et 5 m/s (essais du lot).
- **À relire** : à l'étape 4, avec l'élan du tireur et les frappes variées.
- **Statut** : constantes choisies par Claude sous la délégation du 31/12/2026, provisoires.

### DEC-385 — Réglages du lot 03j (Claude, provisoire)
- **Date** : 01/01/2027
- **Ticket** : `format-court/03j`
- **Décision** : portée du gardien réduite sur un ballon haut (`KEEPER_HANDS_M` 1,0) ; plongeon `KEEPER_DIVE_MPS` 4,5 → 5,0 (`KEEPER_DIVE_MPS_PER_POINT` 0,033, `KEEPER_DIVE_BOUNDS_MPS` 3,3 et 5,8), `KEEPER_DIVE_REACH_M` 2,8 → 2,4 avec ses pas chassés comptés à part ; `DEPTH_POINTS` à 30 m 3,5 → 2,9 ; `APPROACH_RANGE_M` et `SET_RANGE_M` 25 → 30.
- **Alternatives rejetées** : plongeon 4,5 m/s (59 % des cadrés arrêtés, 3,1 buts) ; plafond de distance ou malus aux tirs lointains (interdit par l'expert et par la règle « aucune rustine ») ; pas chassés plus lents (chance de 26 m 1,4 à 1,8 fois le réel).
- **À relire** : à l'étape 4, avec les frappes variées.
- **Statut** : constantes choisies par Claude sous la délégation du 31/12/2026, provisoires.

### DEC-386 — Variété des frappes et des gardiens, et fin de la délégation
- **Date** : 01/01/2027
- **Ticket** : étape 4, lots `04b`, `04c`, `04d` (`docs/FEUILLE_DE_ROUTE.md`, « Listes à tenir »)
- **Citations** : « Je reprends le controle » ; « la variété est ultra importante » ; « Long shots pour les frappes a partir d'une certaine distance, plutôt finition pour les plus proches » ; « Rien d'urgent juste je vais que ce soit implementer. Je souhaite la même richesse pour les gardiens. Ballon capté, bloqué, dévié en corner, repoussé dans l'axe , repoussé sur le côté, arrêt en 2 temps etc la to do list doit rendre des gardiens très riches » ; « La qualité des arrêts dépend du niveau du gardien mais aussi de la frappe, certaines sont imparables, d'autres nécessitent de gros réflexes ou une belle détente etc. Modélisé ça proprement ».
- **Décision** : la délégation de DEC-383 prend fin : réserves de fond et constantes sont de nouveau soumises au propriétaire. Tous les gestes de la liste doivent exister à la fin de l'étape 4, sans changer l'ordre des étapes. Long Shots hors de la surface, Finishing dedans : inchangé.
- **Statut** : décision du propriétaire du 01/01/2027 (citations ci-dessus).

### DEC-387 — Feuille de route : la même richesse dans tous les domaines
- **Date** : 01/01/2027
- **Ticket** : `docs/FEUILLE_DE_ROUTE.md`
- **Citations** : « je souhaite avoir cette richesse dans tous les domaines » ; « Oui, réécris la feuille de route dans ce sens » ; « Ceci est urgent » (jeu sur les côtés et centres) ; « Ok enchaîne sur le 03k après ».
- **Décision** : une liste cochée par secteur (passes, mouvements, contrôles, dribbles, défense, tête et seconds ballons, gardiens, frappes, erreurs, rythme) ; premier lot de l'étape 4 : les gestes se voient à l'écran ; défense, jeu de tête et erreurs deviennent de vrais lots ; rythme du match à l'étape 6 ; un match regardé par le propriétaire à la fin de chaque étape ; variété mesurée partout ; lot `03k` (côtés et centres) juste après le `03d`. Durée restante portée de 60 à environ 110 h (100 à 130).
- **Statut** : décision du propriétaire du 01/01/2027 (citations ci-dessus).

### DEC-388 — Feuille de route refondue : une note de priorité par lot
- **Date** : 01/01/2027
- **Ticket** : `docs/FEUILLE_DE_ROUTE.md`
- **Citation** : « prends tout ce qui reste à implémenter dans la roadmap et accorde leur une note de priorité de 1 à 4 pour le moteur. Les 1 sont les prioritaires et passeront devant les 4. Refais la roadmap en implémentant ceci. L'ordre sera plus logique. Fais des lots un tout petit peu moins gros également quite à ce qu'il y en ai plus. Analyse bien avec les experts ». Et : « Ok, avance la fréquence des tacles ».
- **Décision** : 65 lots de 2 à 3 h, notés de 1 à 4 (17, 27, 14 et 7), 200 à 260 h. Repris des deux avis : mesure de la variété et données du pied avancées ; tacles et contrôles réglés ensemble ; défense près du but avant les centres ; gardien et dégagements livrés avec les centres ; lot « défendre un centre », lot « transitions », lot « sortir le ballon sous pression » ; jeu vers l'avant, corners et erreurs remontés ; gros lots coupés ; trois rendez-vous de réglage des buts avec un match regardé. Toutes les dettes ouvertes et tous les anciens tickets ont un lot (contrôlé par programme). Avis consultatifs de Fred et de l'expert pris en compte.
- **Statut** : validée par le propriétaire le 01/01/2027 : « Oui pour la feuille de route et le garde-fou » (garde-fou : course rapide des défenseurs centraux au niveau réel, lot `03d`).

### DEC-389 — Ballons levés : précision, et ballon piqué reporté
- **Date** : 01/01/2027
- **Ticket** : `format-court/03d`
- **Citations** : « Oui, garde la règle aussi pour les longues relances » ; « Ok pour traiter le ballon piqué plus tard ».
- **Décision** : tout ballon levé, centres exclus, est 1,3 fois moins précis qu'une passe au sol (`possession.LOB_ERROR_FACTOR`, `L40c`, 08/12/2026), longues relances du gardien et des défenseurs comprises : à 50 m, 39 % de ballons précis au lieu de 56 pour un passeur moyen. Le ballon piqué, peu réussi (D-173), se traite au lot 1.14.
- **Valeurs validées** : « Oui, je valide ces quatre valeurs, à remesurer au 1.04 » : `AERIAL_WON` (0,93 ; 0,55), `AERIAL_MISSED` (0,79 ; 0,33), `CHIP_KEPT` 0,5, `CLEARANCE_KEEP_SHARE` 0,21. Cette dernière, démentie ensuite par le moteur livré (35 %, `03d-degagements.log`), est gardée en connaissance de cause : « Oui, j'accepte, à remesurer au 1.04 ».
- **Critère non tenu accepté** : « Oui, j'accepte, à corriger au 1.04 » (ballons levés par les joueurs libres et pressés ; objectifs : défenseur libre 6 % au plus, pressé 20 % au moins, gardien libre 11 % au plus).
- **Statut** : décision du propriétaire du 01/01/2027 (citations ci-dessus).

### DEC-390 — Méthode : relire avant la grande série, une seule série par lot
- **Date** : 01/01/2027
- **Ticket** : aucun (méthode), à partir du lot 1.02
- **Citations** : « Pourquoi est ce si long? Je pensais que le fait de passer a des matchs de 12 minutes rendrait les chantiers bien moins long » ; « Je cherche un bon rapport temps efficacité » ; « Oui, j'adopte cette méthode à partir du 1.02 ».
- **Décision** : petits essais (deux réglages au plus), tests verts, relecture de l'idée et du code par l'expert et le contrôle qualité, puis une seule série d'environ 300 matchs ; reconnaissance des joueurs tous les 3 ou 4 lots et à chaque lot qui touche à leur style ; à la clôture, relecture des chiffres et des corrections ; un match regardé par le propriétaire tous les 3 ou 4 lots.
- **Alternatives rejetées** : reconnaissance des joueurs aux seuls rendez-vous (proposée par Claude, refusée par Fred et par l'expert : une lente uniformisation passerait inaperçue) ; relecture de l'idée seule (n'aurait pas montré les défauts de code du `03d`).
- **À vérifier** : durée réelle des lots 1.02 à 1.04, comparée au `03d` ; gain supposé de 1 à 2 h sur un lot difficile, non mesuré.
- **Statut** : décision du propriétaire du 01/01/2027 (citations ci-dessus), sur avis consultatifs de Fred et de l'expert.

### DEC-391 — Notes du second joueur d'un duel : quatre combinaisons gardées
- **Date** : 01/01/2027
- **Ticket** : `format-court/1.02` (D-149)
- **Citation** : « Oui, j'accepte les quatre combinaisons ».
- **Décision** : restent ensemble, chacune avec son rôle : défenseur face au dribble (Tackling, Anticipation, Decisions, Agility) ; porteur pressé (Agility, Acceleration, Pace, Dribbling) ; appel dans le dos (Vision et Passing du porteur) ; gardien face au tir (Reflexes, Agility, One on Ones, Eccentricity, Anticipation). Table « Second joueur d'un duel » de `docs/CARTE_ATTRIBUTS_V2.md` ; toute note ajoutée ou sans effet fait échouer `tests/test_attribut_99_contre_11.py`. Aucun changement du jeu.
- **Statut** : décision du propriétaire du 01/01/2027 (citation ci-dessus), sur avis de l'expert et de Claude.

### DEC-392 — `1.03` : tacles tentés deux fois plus souvent, moins souvent sifflés
- **Date** : 01/01/2027
- **Ticket** : `format-court/1.03`
- **Question** : au contact, comment le défenseur dispute-t-il le ballon sans pluie de fautes ?
- **Décision** : `_ATTEMPT_BASELINE` 0,165 → 0,33 et `_ATTEMPT_AMPLITUDE` 0,115 → 0,23 ; facteur de faute d'approche et de glissé divisé par sa moyenne mesurée (1,65), au tacle seulement (57 → 41 % de tacles sifflés à l'essai ; 30 % pour un tacleur d'Aggression médiane au risque moyen) ; normalisation du `L152` remesurée (0,441 → 0,364) ; facteur d'angle inchangé.
- **Alternatives rejetées** : trois fois plus (9,8 fautes par match court) ; facteur d'angle relevé (tacles par derrière plus fautifs) ; geste « disputer » séparé (DEC-045, constantes sans source) ; place du ballon (D-43, avec le 2.02) ; taux réel de perte par duel comme cible (prises serrées trop fréquentes : 22 % contre 10 dans l'axe, 71 contre 26 devant le but ; par minute de jeu effectif, cinq et six fois trop ; **chiffres réels corrigés au `format-court/1.04`** : 22 contre 23 dans l'axe, 70 contre 57 devant le but ; l'argument ne tient plus, la décision reste).
- **Critère d'arrêt** : plus de 16 tacles tentés ou plus de 8 fautes par match, buts hors de 2,3 à 3,5. Le plafond de 7,0 fautes proposé par Fred est dépassé à l'essai (7,6) : soumis au propriétaire.
- **Statut** : décidée par le propriétaire le 01/01/2027 : « Deux fois plus », sur avis de Fred (niveau 3).

### DEC-393 — `1.04` : ballons levés deux fois moins précis, le reste au 1.14
- **Date** : 01/01/2027
- **Ticket** : `format-court/1.04` (D-175)
- **Question** : un défenseur ou un gardien libre lève deux fois trop le ballon, et un joueur pressé ne perd presque jamais le ballon ; que garde-t-on après trois séries d'essais ?
- **Citation** : « Garder, puis le 1.14 ».
- **Décision** : `possession.LOB_ERROR_FACTOR` 1,3 → 2,6, centres exclus. Les ballons perdus sous pression (D-139) et le défenseur pressé qui lève trop peu (D-175, reste) passent au lot 1.14, fait juste après le 1.04, avant le 1.05.
- **Alternatives rejetées** : jouer avant l'arrivée de l'adversaire (`avant=`, loi de Fred) : moins de ballons serrés, pas plus de pertes ; gain de la pression sur l'erreur de passe x 3 : aucun effet, il choisit une passe plus sûre ; jeu en une touche lié à la pression : de première 8 % au lieu de 9 à 2-4 m (réel 29), moins de tirs ; 2,0 (gardien libre 15,7 %, au-delà des 11) ; 3,5 (défenseur pressé 8,1 %).
- **Critère d'arrêt** : buts hors de 2,3 à 3,5 ; défenseur libre au-delà de 6 % de ballons levés, gardien libre au-delà de 11 %.
- **Statut** : décidée par le propriétaire le 01/01/2027 (citation ci-dessus), sur proposition de Claude ; confirmée le même jour (« Garder le réglage ») en connaissant le coût : à 2-7 m d'un adversaire, 21 → 12-13 % de ballons en l'air (réel 20 à 22) ; 47 → 42 pertes de balle par match.

### DEC-394 — Méthode : un test d'amont au début de chaque lot de comportement
- **Date** : 01/01/2027
- **Ticket** : aucun (méthode), à partir du lot 1.14
- **Question** : « Si un ticket échoue ou n'est pas concluant c'est peut être pour un défaut en amont. Lordre des tickets est donc peut être en cause. Y a t'il un meilleur moyen de gérer ce type de problématique ? Qu'en pensent les experts? »
- **Citation** : « Adopter le test d'amont ».
- **Décision** : avant tout réglage, vérifier le chiffre réel sur une vingtaine d'actions, puis comparer au réel, dans l'ordre, partenaires disponibles, choix, exécution, réception ; le premier maillon nettement faux désigne le lot à faire. Après un essai sans effet, revenir au test. L'ordre des lots reste celui de la feuille de route ; au 1.14 : trop de partenaires libres, 1.05 ou 1.13 d'abord ; mauvais choix, 1.14, joueur pressé d'abord ; réception trop facile, cette partie du 1.16.
- **Alternatives rejetées** : refaire toute la feuille de route ; un audit général d'avance ; multiplier les réglages ; compenser en aval.
- **À vérifier** : durée réelle du test (30 min à 1 h estimées) et essais évités.
- **Statut** : décision du propriétaire du 01/01/2027 (citation ci-dessus), sur avis consultatifs concordants de Fred et de l'expert.

### DEC-395 — Délégation : clôture du 1.04, lot 1.14 et lots suivants de la feuille de route
- **Date** : 01/01/2027
- **Tickets** : `format-court/1.04` (fin) et `format-court/1.14`, test d'amont compris ; puis les lots suivants, dans l'ordre de la feuille de route ou du test d'amont, jusqu'à indication contraire du propriétaire
- **Citation** : « Continue automatiquement. Je valide les recommandations des experts donc ne me sollicite pas » ; puis, le même jour : « Continue tant que je ne donne pas d'indication contraire ».
- **Décision** : les réserves de fond de l'expert sur ces lots sont acceptées quand sa recommandation est suivie ; constantes choisies sur recommandation de Fred ou de l'expert, provisoires, présentées en fin de lot ; l'ordre suit le test d'amont (DEC-394). Jamais `main`. Cesse dès que le propriétaire le dit.
- **Statut** : décision du propriétaire du 01/01/2027 (citation ci-dessus).

### DEC-396 — `1.14` : deux essais retirés, dette, on avance au 1.05
- **Date** : 02/01/2027
- **Ticket** : `format-court/1.14a` (D-139, D-175, D-182, D-183, D-184)
- **Question** : pourquoi un joueur pressé perd-il trop peu le ballon, et que corriger ?
- **Décision** : aucun changement du jeu. Test d'amont : partenaires trop libres, choix trop prudent, suite de la réception trop facile (le plus gros écart, lot 1.16) ; passe elle-même : − 2 à − 3 points, davantage dans ses 35 premiers mètres (− 5 à − 15, part mal séparée des autres maillons). « Doute à la mesure de l'enjeu » et « décalage vers le partenaire proche » atteignent leur arrêt écrit d'avance : retirés. Cinq séries sur la même question : dette, lot suivant 1.05.
- **Alternatives rejetées** : garder le doute malgré ses gains de variété (il défait le 1.04) ; une seconde valeur du décalage.
- **Conséquence** : le critère de sortie de D-182 n'est pas atteint ; `LOB_ERROR_FACTOR` (DEC-393) reste à 2,6 en attendant le propriétaire (avis de l'expert), à trancher au prochain match regardé.
- **Statut** : appliquée sous la délégation du propriétaire (DEC-395), sur avis de Fred (essais) et de l'expert (retrait du premier) ; provisoire, à lui présenter.

### DEC-397 — `1.05` : le marqueur ne suit pas derrière la ligne un attaquant hors-jeu
- **Date** : 02/01/2027
- **Ticket** : `format-court/1.05` (D-87) ; concerne DEC-272, DEC-276, DEC-330
- **Question** : comment aligner la défense près de son but sans livrer des face-à-face ?
- **Décision** : un central ou un latéral qui marque près du but garde la profondeur de sa place quand son attaquant serait hors-jeu si la ligne tenait (loi 11, marqueurs qui suivent pris en compte jusqu'à stabilité) ; passe partie, seulement face à un attaquant hors-jeu au départ ; il remonte après son délai de réaction, redécroche aussitôt. Surface comprise. Ajouté à la relecture du 02/01/2027, après l'accord du propriétaire, à lui signaler : à plus de 10 m de sa place en largeur, il suit comme avant (sortie de ligne non vérifiée, 10b).
- **Revient sur** : le choix du propriétaire du 30/10/2026 (marquage côté but, sans tenir la ligne) et celui du 25/12/2026 (rien ne change dans la surface). Appuyé sur son constat du 28/12/2026 (défenseurs derrière la ligne « qui remettent tous les attaquants adverses en jeu »).
- **Différence avec DEC-272** : le marqueur n'est jamais borné à la ligne face à un attaquant en jeu.
- **Alternatives rejetées** : la même règle hors de la surface seulement (− 7,5 points pour 8 exigés) ; borner tout marqueur à la ligne ; ne plus marquer l'attaquant hors-jeu ; changer `DANGER_M`.
- **Critère d'arrêt** : face-à-face en hausse établie sur 300 matchs neufs (trois issues écrites dans la fiche ; la série ne peut pas exclure une hausse de quelques pour cent), buts hors de 2,3 à 3,5, Marking sans effet.
- **Statut** : proposée par Fred (niveau 3), qui recommandait l'accord du propriétaire pour la surface ; décidée par le propriétaire le 02/01/2027 : « Oui, garde la règle surface comprise », à la condition présentée dans la question : pas de hausse des face-à-face à la grande série.

### DEC-398 — Méthode : un match joué sert à toutes les mesures
- **Date** : 02/01/2027
- **Ticket** : aucun (méthode), à partir du lot qui suit le `format-court/1.05`
- **Question** : « Ces séries doivent elles être si longues? »
- **Citation** : « Oui acte ce changement ».
- **Décision** : un seul jeu de 300 matchs pour presque toutes les mesures, au lieu d'un jeu par outil ; la série finale d'un lot sert d'« avant » au suivant. Environ 400 matchs par lot au lieu de 1 100 au 1.05, soit environ 25 min au lieu d'une heure (estimation).
- **Inchangé** : 300 matchs pour garder (DEC-390), la reconnaissance des joueurs (324) à ses rendez-vous, le banc de 100.
- **Limite** : réutiliser les mêmes graines d'un lot à l'autre ajuste peu à peu le moteur à ces matchs ; un critère décisif se lit sur des graines neuves, dit dans la fiche.
- **À vérifier** : durée réelle au prochain lot ; relevé identique seul ou groupé (`tout.py verifier`).
- **Statut** : décision du propriétaire du 02/01/2027 (citation ci-dessus), sur proposition de Claude.

### DEC-399 — Ordre : le lot 1.13 avant la reprise du 1.06
- **Date** : 02/01/2027
- **Ticket** : `format-court/1.06`, `format-court/1.13`
- **Question** : le test d'amont du 1.06 désigne trois défauts liés du 1.13 (attaquants qui attendent hors-jeu, hauteur de la ligne, couvreur trop bas) ; changer l'ordre ?
- **Citation** : « Oui, fais le 1.13 d'abord ».
- **Décision** : 1.13, puis reprise du 1.06, du 1.14 et de la suite dans l'ordre. Le 3.14 reste en fin de priorité 3 (« Laisse le 3.14 en fin de priorité 3 »).
- **Statut** : décision du propriétaire du 02/01/2027, sur proposition de Claude.

### DEC-400 — `1.13` : qui tient sa place reste en jeu, hauteur de ligne sans ballon lue sur le réel
- **Date** : 02/01/2027
- **Ticket** : `format-court/1.13` (D-161, D-86, D-87) ; concerne DEC-234, DEC-268, DEC-269, DEC-270, DEC-397
- **Question** : comment empêcher les attaquants d'attendre hors-jeu sans ouvrir le dos de la défense ?
- **Contexte** : 96 matchs par essai. A (place tenue en jeu) : hors-jeu 48 → 24 %, échappées 13 → 20 pour 100 min de ballon tenu, retiré. B (A et part du ballon 0,63) : échappées 17, retiré. C : hors-jeu 19 %, échappées 12,8, porteur seul 9,55 → 8,38 par match ; deux limites de retrait franchies (défenseurs côté but 5,90 → 5,26 ; axe vide 12,0 → 15,7 %).
- **Décision** : C. En possession, la place tenue est ramenée à `ONSIDE_MARGIN_M` (1 m) derrière la ligne du hors-jeu, jamais au-delà de la médiane. Sans ballon, dernière ligne à 32 m au lieu de 35 ballon au centre (`LINE_HEIGHT_M`), part du ballon 0,63 au lieu de 0,50 (`BLOCK_SHIFT[0]`), jusqu'à 3,2 m de plus ballon sur la touche (`LINE_TOUCHLINE_M`). Valeurs lues sur 20 matchs SkillCorner.
- **Revient sur** : DEC-268 et DEC-269, qui gardaient 35 m (« niveau juste au centre »).
- **Alternatives rejetées** : tirage d'Off the Ball ; ligne calée sur les seuls attaquants en jeu ; recul plus rapide des défenseurs (hypothèse vérifiée fausse).
- **Critère d'arrêt** : 300 matchs, graines 396 à 695, conditions de la fiche (trois issues pour les face-à-face) ; une seule manquée : tout est retiré.
- **Résultat** : 300 matchs, graines 396 à 695. Hors-jeu 48 → 19 %, porteur seul 8,56 → 8,04 par match, quatre derniers 27,2 → 31,0 m ; échappées 11,4 → 12,3 (+ 0,86 ± 1,20), **non tranché** ; buts 2,80 → 2,51, baisse établie ; enchaînements de passes − 7 % ; attaquants à plat 0,4 → 7,6 % (D-186).
- **Statut** : essais cadrés par Fred (niveau 3) ; propriétaire, 02/01/2027 : « Garder si confirmé », puis, le résultat, le point non tranché, les reculs et les trois valeurs lui ayant été présentés : « Garde le 1.13, puis corrige les attaquants trop alignés ».

### DEC-401 — Garde-fou de course rapide des centraux : plafond au niveau réel
- **Date** : 02/01/2027
- **Ticket** : `format-court/1.13` (D-41) ; concerne DEC-155, DEC-287
- **Contexte** : 138,1 → 175,5 m par match et par central au-dessus de 19,8 km/h (+ 27 %), plafond 150,7 ; au réel 6,52 m par minute, soit 188 m pour 28,8 min. Cause probable, non mesurée : ligne plus haute, retours plus longs.
- **Décision** : référence 175,5 m, plafond 188 m.
- **Alternative rejetée** : chercher la cause avant la clôture.
- **Statut** : décision du propriétaire du 02/01/2027 : « Oui, relève le plafond à 188 m », sur proposition de Claude.

### DEC-402 — `1.13b` : des attaquants échelonnés près de la ligne du hors-jeu
- **Date** : 02/01/2027
- **Ticket** : `format-court/1.13b` (D-186)
- **Question** : comment éviter que les attaquants dont la place dépasse la ligne finissent tous à la même profondeur ?
- **Contexte** : trois attaquants à plat 7,6 % des images (réel 0,8) depuis le 1.13 ; place naturelle du plus avancé 3,9 m au-delà de la ligne en médiane.
- **Décision** : place tenue à moins de `HOLD_EASE_M` (6 m) derrière la ligne, ou au-delà : distance = 6 × exp(d / 6 − 1). Remplace, pour ce rôle, la marge fixe de 1 m de DEC-400.
- **Alternatives rejetées** : resserrer toute la forme avec ballon, ou sa partie avant ; tirage ou décalage de décor.
- **Critère d'arrêt** : ceux de la fiche ; second réglage écrit d'avance, 8 m, seulement si « à plat » reste entre 3 % et la moitié de la base.
- **Résultat de l'essai** (96 matchs) : à plat 7,5 → 4,0 %, pour 3,7 au plus exigés ; aucun retrait.
- **Statut** : proposée par Fred (niveau 3) ; propriétaire, 02/01/2027 : « Garde le 1.13, puis corrige les attaquants trop alignés », puis, le critère manqué lui ayant été présenté : « Oui, garde la correction si confirmé » ; enfin, le résultat et le point non tranché lui ayant été présentés : « Garder le 1.13b ».
- **Résultat** (300 matchs, graines 696 à 995) : à plat 7,6 → 3,9 % ; échappées 13,3 → 14,1 (+ 0,80 ± 1,26), non tranché ; aucun retrait ; 2e et 3e attaquants pas plus échelonnés. Dettes D-186, D-187, D-188.

### DEC-403 — `1.06` : les milieux axiaux glissent avec le ballon
- **Date** : 02/01/2027
- **Ticket** : `format-court/1.06`, partie défense ; concerne DEC-105 et le choix du propriétaire du 04/12/2026 (côté opposé resserré de 50 %)
- **Question** : pourquoi l'ailier reçoit-il sans adversaire proche, et que changer ?
- **Contexte** : part du déplacement du ballon en largeur suivie par les joueurs, moteur contre 20 vrais matchs : défense 0,32 contre 0,32, ailiers 0,30 contre 0,34, pointe 0,38 contre 0,41, milieux axiaux 0,33 contre 0,48.
- **Décision** : sans ballon, les milieux axiaux (MDC, MC, MOC) suivent le ballon à `MIDFIELD_SLIDE` (0,48), des deux côtés, sans resserrement ni garde de l'axe ; la limite « pas au-delà du ballon » reste côté ballon ; rien ne change pour les autres postes.
- **Alternatives rejetées** : toutes les lignes (défenseurs déjà au réel, par compensation) ; place lue au point de réception de la passe (l'allure limite pendant les 3 premières secondes) ; allure seule (latéraux trop loin) : D-189.
- **Critère d'arrêt** : 300 matchs, critères de la fiche ; un retrait atteint ou un gain du côté non établi : tout est retiré. Axe vide : retrait seulement si l'intervalle entier dépasse + 2 points (ballon à 25-40 m) ou + 3 (40-60 m) ; hausse établie en deçà, propriétaire (« Limite chiffrée », 02/01/2027).
- **Résultat de l'essai** (96 matchs) : adversaire au départ de la passe 9,8 → 9,4 m, partenaires côté ballon 8,20 → 7,69 m, établis, sous l'exigence ; axe vide à 40-60 m 55,3 → 57,1 % (+ 1,8 ± 1,6 ; réel environ 51), à 25-40 m 15,2 → 16,1 % (+ 0,9 ± 0,9 ; réel environ 8) ; aucun retrait.
- **Statut** : essai cadré par Fred (niveau 3) ; propriétaire, 02/01/2027, les exigences manquées, l'axe plus vide et son choix du 04/12/2026 lui ayant été présentés : « Garder si confirmé » ; puis, les 300 matchs, les coûts et l'avis de Fred lui ayant été présentés : « Garder avec plafond ».
- **Résultat** (300 matchs, graines 696 à 995) : adversaire au départ de la passe 9,7 → 9,5 m (réel 7,8), partenaires côté ballon 8,14 → 7,68 m (6,3), établis, aussi sur les 204 graines neuves ; axe vide + 0,71 ± 0,51 point à 25-40 m et + 1,23 ± 0,92 à 40-60 m, établis sous leurs limites ; cinq joueurs à 8 m 12,6 → 13,3 % ; aucun retrait. Effet presque invisible à l'écran : base gardée, défaut du côté non corrigé. Plus de réglage de défense avant le 1.13c. Dettes D-189 à D-191.

### DEC-404 — Garde-fou de course rapide des milieux défensifs : référence et plafond au niveau réel
- **Date** : 02/01/2027
- **Ticket** : `format-court/1.06` (dettes n° 4 et 17) ; concerne DEC-155, DEC-401
- **Contexte** : 231,1 → 254,6 m par match au-dessus de 19,8 km/h (+ 10,2 %, bande 6,9 %) ; contre le 1.13b, + 15,8 ± 17,7, non établi, cause non établie ; réel 9,98 m par minute, soit 287 m pour 28,8 min.
- **Décision** : référence 254,6 m, plafond 287 m ; diagnostic par rôle si le plafond est dépassé ou si la prochaine hausse est établie.
- **Alternative rejetée** : relever la référence sans plafond, qui suivrait le moteur de lot en lot.
- **Statut** : proposée par Fred ; propriétaire, 02/01/2027 : « Garder avec plafond ».
