# L129: Arrêts en possession en tenant sa place après le `L128` : étiquette ou vrais arrêts (diagnostic seul)

**Origine :** porte A rejouée au `L128` (12/12/2026), ligne 3b rouge : arrêts en possession en tenant sa place, 5,05 -> 5,50 par minute (+ 9,0 %, significatif après Holm). Dette n° 11 de `docs/agents/portes.md`. Condition 2 du propriétaire du 12/12/2026 : « GO (c), avec les 5 conditions écrites dans le ticket avant commit » ; « Oui, ces 5 ». **La fusion du `L128` dans `main` attend ce diagnostic.**

**What to build :** diagnostic, **mesure seule, aucune modification du moteur**. La ligne 3b compte les arrêts sous l'étiquette « tenir sa place » (`holds_place`), qui lit encore la tolérance de Teamwork (2 à 9 m). Depuis le `L128`, le joueur colle à sa place et passe plus de temps sous cette étiquette. Séparer : (1) l'effet de **temps sous l'étiquette** (arrêts par minute passée à tenir sa place, et non par minute de match, si c'est le dénominateur) ; (2) les **vrais arrêts** : vitesse sous le seuil d'arrêt après un déplacement, par écart à sa place (moins de 1 m, où la loi du `L128` ralentit en proportion, contre au-delà) ; (3) leur **durée** et leur enchaînement (arrêt, départ, arrêt : leçon `L98c`). Comparer `d35176f` (avant) et la branche du `L128` (après), sur les mêmes graines.

**Blocked by :** `L128` (livré le 12/12/2026, sur sa branche). **Bloque :** la fusion du `L128` dans `main`.

**Status:** livré (12/12/2026), validé expert + QC

## Estimation

**2 h 10** = travail 1 h 30 (lecture de la ligne 3b et de la sonde des traces 20 min, sonde dérivée 30, essai de 2 matchs 10, lecture 20, rapport 10) + clôture allégée 40 min (mesure seule). Confiance : moyenne. Temps machine à part : environ 30 min (deux séries de 100 matchs, avant et après).

## Acceptance criteria

- **Classification** : systémique (cause possible dans la loi du `L128` ou dans la métrique) ; diagnostic sans code moteur.
- **Critère d'arrêt (sortie)** : part de la hausse due au temps sous l'étiquette et part due aux vrais arrêts, chiffrées, ou « non attribuable » écrit ; cycles arrêt-départ comptés. **Pas de correctif dans ce ticket** : options au propriétaire.
- [x] Méthode et règle de conclusion déclarées avant la série (essai de 2 matchs documenté)
- [x] Avant et après, 100 matchs, PC : arrêts par minute de match et par minute sous l'étiquette, par écart à sa place, durée, enchaînements
- [x] Conclusion écrite (artefact, vrais arrêts, mixte ou non attribuable) et options au propriétaire, sans code

## Comments

- 12/12/2026, **GO du propriétaire avec trois points avant code** : (1) vérifier si d'autres lignes de la porte A (coulissement, compacité) lisent l'étiquette « tenir sa place », qui lit Teamwork ; (2) trancher artefact ou vrai défaut en rejouant la 3b avec l'étiquette corrigée sur la série du `L128`, sans code moteur : si les + 9 % disparaissent, ticket d'outillage ; s'ils restent, diagnostic comportemental, pas de correctif ; (3) réserves de l'expert soumises une par une (voir point 3).
- 12/12/2026, **point 1, lecture du code** (`scripts/porte.py`, sondes) :
  - **3b ne lit pas l'étiquette.** Sa clé est (camp, **rôle**) (`sonde_trace_sans_ballon.py:572`, `_invariants`), pas l'action affichée. Le rôle `TENIR` (« tenir sa place », `cerveau.py:59`) est choisi par `_runs_or_holds` (`cerveau.py:212-259`) : coéquipier du porteur ni appelant ni désigné. Ce choix ne lit ni `holds_place` ni la tolérance de Teamwork. L'action affichée (`holds_place`, `cerveau.py:508, 524, 582`) porte le même nom, d'où la confusion. Elle n'a aucun effet sur le jeu (aucune lecture de `.action` dans `v2engine/`, hors gardien).
  - **Ligne 4** (cibles à 10 m/s ou plus, camp défense) **lit l'étiquette** : `_legit` (`sonde_trace_sans_ballon.py:558`) prend le déplacement du joueur comme déplacement légitime quand l'action est « tenir sa place », et celui de la place sinon. Le partage dépend donc de la tolérance de Teamwork. Au `L128` : + 2,1 %, vert. Dette de mesure à corriger dans l'outillage, sans effet sur le verdict du `L128`.
  - **Ligne 6** (coulissement) : fenêtres stables par (rôle, situation) (`sonde_suivi_place.py:109`), pas d'étiquette. **Ligne 7** (compacité), 8a, 8b, 9 à 15 : banc, positions et événements, pas d'étiquette. Lignes 1, 2, 3a : clé par rôle. Ligne 5 (figés) : définition du `L119d`, ni tolérance ni part (vérifié à la réserve A3 du `L128`). Hors porte : `sonde_suivi_place` (montée en vitesse, vitesses en replacement) et `sonde_figes` filtrent sur l'action « se replacer » ou « tenir sa place ».
- 12/12/2026, **point 2, test immédiat sur les relevés existants** (PC, graines 0 à 99, `L121b-cand-trace-100` avant, `L128-apres-trace-100` après, sans code ni série) :
  - Temps dans le rôle « tenir sa place » en possession : 468,5 → 471,9 min de joueur par match (+ 0,7 %) ; part du temps en possession hors porteur 48,2 % → 48,5 %.
  - Arrêts dans ce rôle : 2 368 → 2 600 par match (+ 9,8 %) ; taux 5,05 → 5,51 par minute.
  - Le dénominateur de la 3b est déjà le temps passé dans le rôle. Corriger l'étiquette ne change donc ni le numérateur ni le dénominateur : la hausse **reste**.
  - **Conclusion : vrai changement de comportement, pas un artefact.** Le ticket reste un diagnostic comportemental, sans correctif. Restent les parts (2) et (3) : arrêts par écart à sa place (moins de 1 m contre au-delà), durée, cycles arrêt-départ-arrêt (leçon `L98c`). La part (1) (temps sous l'étiquette) est nulle par construction.
  - La correction de la ligne 4 (étiquette dans `_legit`) relève de l'outillage : ticket à créer ou part de ce ticket, au choix du propriétaire.
- 12/12/2026, **point 3, réserves de l'expert** : la consigne « Je valide les avis d'expert automatiquement donc ne me sollicite pas » avait été donnée pour `L126` et `L125`. Elle a été étendue au `L128` sans accord du propriétaire (réserve A3). Retour à la soumission une par une. Réserve A3 du `L128` soumise au propriétaire le 12/12/2026, en attente. A4 est facultative et ne demande pas d'acceptation. La ligne « Réserves acceptées » du `L128` sera corrigée avec la réponse.
- 12/12/2026, **décision du propriétaire sur les trois points** : « NO GO sur A3 telle qu'elle est formulée — mais elle ne disparaît pas, elle est reformulée » (réserve reformulée écrite dans `docs/agents/portes.md`, dette n° 12) ; « Décision outillage ligne 4 : ticket séparé, pas dans L129 » (`L130` créé) ; « GO pour L129 avec les 3 mesures annoncées (distance <1 m vs au-delà, durée, enchaînements), estimation 1 h 50 + 30 min, mesure seule, pas de code moteur » ; règle de délégation inscrite dans `CLAUDE.md` ; leçon « lire le code de la sonde avant une hypothèse d'artefact » ajoutée à la section 9 de `revision-feuille-de-route.md`.
- 12/12/2026, **méthode et règle de conclusion, déclarées avant la série** :
  - Sonde : `mesures/L129-arrets.py`, dérivée de la sonde de la porte sans la modifier (même clé, même règle d'arrêt, même dénominateur). Essai de 2 matchs (PC, graines 0 et 1, moteur du `L128`) : empreintes et arrêts 3b identiques à `L128-apres-trace-100` (3 116 et 2 667) ; somme des tranches = 3b ; durées closes 3 116 et 2 665 (deux arrêts encore ouverts en fin de match).
  - Séries : avant `d35176f` (worktree `C:\simulafoot-series\`), après branche du `L128` ; PC, graines 0 à 99, 19 processus ; comparaison appariée par graine, IC95 de l'écart.
  - Mesures : (1) arrêts par match et par minute dans la tranche, selon l'écart à sa place au moment de l'arrêt (< 0,5, 0,5-1, 1-2, 2-4, >= 4 m) ; (2) durée de l'arrêt jusqu'au départ suivant ; (3) intervalle entre deux arrêts du même épisode de rôle, cycle court à 3 s ou moins ; (4) écart à sa place au départ.
  - Règle de conclusion (écart moyen apparié des arrêts par match) :
    - **près de la place** si au moins deux tiers de la hausse viennent des arrêts sous 1 m (loi du dernier mètre du `L128`) ;
    - **loin de la place** si au moins deux tiers viennent des arrêts à 1 m ou plus ;
    - **mixte** sinon, chaque part chiffrée ; **non attribuable** si aucune des deux parts n'a un IC95 qui exclut 0 ;
    - **cycle arrêt-départ-arrêt revenu** (leçon `L98c`) si les cycles courts augmentent (IC95 hors de 0) et portent au moins la moitié de la hausse ;
    - durée : lue en complément (arrêts plus courts ou plus longs), sans seuil.
  - Pas de correctif : options au propriétaire.
- 12/12/2026, **séries** (PC, graines 0 à 99, 19 processus). Avant : `mesures/L129-avant-100` (`d35176f`, worktree), après : `L129-apres-100` (branche du `L128`). Comparaison : `L129-comparaison.log`. Contrôle : empreintes et arrêts 3b identiques, match par match, aux relevés de la porte (`L121b-cand-trace-100`, `L128-apres-trace-100`) ; somme des tranches = 3b. Durée machine : 26,7 + 26,5 min, pour 30 min annoncées au total (la sonde de trace tourne à environ 100 s par match).
  - **3b** : 2 368 → 2 600 arrêts par match (+ 9,8 %) ; temps dans le rôle + 0,7 % (non significatif) ; 5,05 → 5,50 par minute.
  - **(1) Écart à sa place à l'arrêt** : sous 1 m, + 228 par match (± 31) ; à 1 m et plus, + 5 (± 20, non significatif). **98 % de la hausse vient des arrêts à moins de 1 m.** Sous 0,5 m : + 467 par match ; entre 0,5 et 1 m : − 239. Le joueur passe 18 % de son temps à moins de 0,5 m de sa place, contre 7 % avant ; le taux d'arrêt par minute passée dans cette tranche est divisé par deux (40,5 → 21,0).
  - **(2) Durée** : 1,34 → 0,79 s en moyenne (− 41 %). Arrêts de moins de 1 s : 802 → 1 497 par match ; de 1 s et plus : 960 → 472.
  - **(3) Enchaînements** : cycles courts (arrêt, départ, arrêt en 3 s ou moins) 227 → 361 par match (+ 59 %, IC95 hors de 0), soit **58 % de la hausse** ; presque tous avec l'arrêt à moins de 0,5 m (+ 127).
  - **(4) Écart au départ** : départs à moins de 1 m 65 → 705 par match ; entre 2 et 4 m 712 → 353. Avant, il repartait une fois sa place éloignée de 2 à 4 m ; après, dès 0,5 à 1 m.
- 12/12/2026, **conclusion selon la règle déclarée** :
  - **Près de la place** : 98 % de la hausse sous 1 m (seuil : deux tiers).
  - **Cycle arrêt-départ-arrêt revenu** (leçon `L98c`) : cycles courts en hausse, IC95 hors de 0, 58 % de la hausse (seuil : la moitié).
  - Ce n'est donc pas un artefact. C'est un vrai comportement nouveau, produit par la loi du dernier mètre du `L128` : le joueur suit sa place de plus près (temps sous 0,5 m multiplié par 2,6), mais **par à-coups** : arrêts plus nombreux et plus courts, et il repart dès 0,5 à 1 m d'écart.
  - Mécanisme lu dans le code, non mesuré ici : dans ce rôle, la cible est sa place, avec une vitesse visée nulle (`target_velocity` par défaut, `cerveau.py:102` ; rien n'est passé à `cerveau.py:524`). Or la place glisse avec le ballon. Il freine pour s'arrêter sur un point qui bouge, s'arrête, puis la place s'éloigne et l'allure demandée remonte vite (part = écart / 1 m). Avant le `L128`, la part se répartissait sur 2 à 9 m : allure faible près de la place, arrêts longs, départ vers 2 à 4 m. La glissade de la place au moment du départ n'est pas mesurée dans ce ticket.
- 12/12/2026, **options au propriétaire** (pas de correctif dans ce ticket) :
  - (a) **Suivre la vitesse de sa place** : dans ce rôle, viser la vitesse de glissement de la place au lieu d'un arrêt, comme le suivi d'un adversaire (`target_velocity`, déjà utilisé pour la couverture et le marquage). Il n'y a ni constante ni attribut nouveau. Correctif systémique (la loi de retour, trois rôles) : contrat, mesure de la glissade d'abord, porte du thème. Garde (A1 de l'expert) : la place saute à chaque passe (`Bloc.reference`). Viser sa vitesse brute remplacerait les à-coups d'arrêt par des à-coups de direction. Mesurer d'abord la distribution de la glissade (ballon en conduite contre ballon en vol), avant de choisir une vitesse lissée ou bornée ; comparer ensuite les cycles courts et les changements de direction de plus de 90° avec cette sonde. **Recommandée** : elle traite la cause (une cible mobile visée à l'arrêt).
  - (b) **Accepter comme dette** : le suivi de la place s'améliore, et les arrêts sont des micro-ajustements de moins de 1 s. Dette n° 11 relue à la porte D, contre la référence du `L128`. Risque : le piétinement de la leçon `L98c`, visible à l'écran.
  - (c) **Bande d'arrivée ou hystérésis** (ne repartir qu'au-delà d'un écart fixe) : rustine (constante sans attribut ni repère), qui recrée le seuil que le `L128` a retiré. Déconseillée.
  - Avant la décision : un contrôle à l'écran (un milieu en possession installée) dira si les à-coups se voient.
- 12/12/2026, **durée réelle** : environ 1 h 55 de travail (trois points avant code 30 min, décisions écrites 20, sonde 25, essai 10, lecture 15, rapport 15), pour 1 h 50 estimées ; temps machine 53 min pour 30 annoncées (+ 77 % : vitesse de la sonde de trace sous-estimée). Clôture allégée à venir.
- 12/12/2026, **clôture allégée** (mesure seule) : expert **APPROVED** (empreinte `16bf69eb`), contrôle qualité **VALIDÉ** ; clôture journalisée VALIDÉ.
  - Remarques facultatives de l'expert (aucune acceptation requise) : A1, risque d'à-coups de direction si l'option (a) vise la vitesse brute de la place (garde ajoutée à l'option a) ; A2, une part des arrêts sous 0,5 m peut ne pas se voir à l'écran (le contrôle visuel prévu reste le garde-fou) ; A3, citer l'accord du propriétaire sur la règle de `CLAUDE.md` : « Sur la délégation : c'est bien. La règle « une délégation ne vaut que pour les tickets qu'elle nomme » est la bonne. À inscrire dans `CLAUDE.md` pour que ça ne dépende pas de la mémoire. » (12/12/2026).
  - Remarque du QC : git non exécuté par le QC (absence de code moteur établie sur le diff fourni).
  - Durée réelle : 1 h 55 de travail + clôture 25 min = 2 h 20, pour 2 h 10 estimées (+ 8 %).
