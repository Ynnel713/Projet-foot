# L169: Diagnostic : pourquoi des contre-pressings de 26 s avec une sortie par condition ?

**Status:** livré (18/12/2026), validé expert + QC ; phase 1, ajouté à la fin, avant la porte 1 (`L142`) (règle 2) ; créé par la décision du propriétaire du 17/12/2026 au `L08c` : « GO, retire la règle et clos le L08c » (DEC-079).

**Origine :** au `L08c`, la sortie du pressing d'équipe par condition (DEC-074 : à chaque changement de porteur, un suiveur engagé garde son receveur s'il le gagne à la course, sinon il lâche ; fin quand personne ne gagne ou à la récupération ; plus de durée fixe) a tenu C2 (0 receveur inatteignable gardé sur 88 720) mais manqué C3 : 6,5 % [6,2 ; 6,9] des contre-pressings au-delà de 10 s (seuil 5 %), médiane de ces épisodes 26,2 s ; fins : relancé 573, récupération 464, course perdue 114 ; changements de porteur pendant l'épisode : 0 : 311, 1 : 268, 2 : 227, 3 : 243, 4 et plus : 104 (100 matchs, PC, `.scratch/v2-realisme/mesures/L08c-sonde-apres-100.*`). La règle a été retirée ; `TRIGGER_S` (5 s) reste. À l'écran, si la règle revenait telle quelle : une équipe qui reste en mode pressing une demi-minute.

**What to build :** diagnostic sans code moteur (méthode du 10/12/2026), la règle de DEC-074 rejouée dans une sonde (lecture seule, à partir de `scripts/sonde_courses_pressing.py`, simulation **sans** le plafond de 5 s) : pour chaque épisode simulé de plus de 10 s, sa cause dominante : (1) changement de porteur sans receveur à moins de `FOLLOW_M` (l'implémentation du `L08c` laissait l'épisode continuer) ; (2) épisode qui traverse un arrêt de jeu ou un ballon libre long, sans porteur ; (3) porteur qui garde le ballon longtemps, suiveur gagnant ou non engagé ; (4) autre. Part de chaque cause avec IC ; temps pendant lequel des suiveurs marquent réellement pendant ces épisodes. Conclusion : proposition de règle de sortie complète (le cas « aucune course jouée » tranché par écrit, sans plafond ni constante sans attribut), soumise à Fred puis au propriétaire, avec ses propres critères posés avant le code (reprise du `L08c` dans un ticket rangé selon sa phase).

**Classification :** diagnostic (mesure seule). **Critère d'arrêt :** chaque épisode de plus de 10 s attribué à une cause, parts avec IC, ou retour au propriétaire.

**Blocked by :** aucun. **Bloque :** porte 1 (`L142`) ; reprise de la sortie du pressing par condition (`L08b` en dépend : DEC-073).

## Lancement (18/12/2026) — méthode et critères posés avant la série

**Méthode (DEC-121, option B de Fred, « Option B comme Fred ») :** la règle DEC-074 est rejouée par la sonde dans son propre processus (`--contrefactuel`), texte repris tel quel des modifications du `L08c` (transcription du 17/12/2026 : `wins_follow_race`, `_play_races`, `_end_team_press`, `pressing_since`, `press_carrier`, `reach`) ; `v2engine/` n'est pas modifié (identique à `f654b23`, diff vide). Dans ce texte, un changement de porteur avec des receveurs proches mais **aucun suiveur engagé** termine l'épisode (`any([])` faux) ; seul le cas « aucun receveur proche » le laisse continuer.

**Palier 0 (lecture de `L08c-sonde-apres-100.json`) :** 17 710 contre-pressings, dont 1 153 au-delà de 10 s ; 89 842 déclencheurs, dont 5 251 au-delà de 10 s ; 3 504 changements de porteur sans receveur proche.

**Palier 1 — la copie refait-elle le `L08c` ?** Graines 0 à 9 : 10 empreintes identiques à celles de `L08c-sonde-apres-100.json` → copie exacte. Sinon, 100 matchs et accord statistique sur **tous** ces repères : contre-pressings au-delà de 10 s dans [6,2 ; 6,9] % ; déclencheurs au-delà de 10 s 5,8 % ± 0,7 point ; contre-pressings longs 1 153 ± 10 % ; fins et changements de porteur (0, 1, 2, 3, 4 et plus) des épisodes longs non différents (khi-deux, p > 0,05). Manqué : arrêt et retour au propriétaire, sans lire les causes, sans seconde copie.

**Palier 2 — cause dominante de chaque épisode de plus de 10 s** (durée réelle de l'épisode dans le moteur contrefactuel), règle appliquée dans cet ordre :
1. **(2) ballon mort ou libre** : au moins 50 % de la durée sans porteur (jeu arrêté, `ball.restart`, ou ballon libre) ;
2. sinon **(3) porteur qui garde** : aucun changement de porteur, ou une possession d'au moins 50 % de la durée ;
3. sinon, si les changements de porteur sans course jouée (**1a** aucun receveur à `FOLLOW_M` ou moins) sont au moins aussi nombreux que ceux où une course est gagnée : **(1a)** ;
4. sinon **(4) pressing tenu** (courses gagnées majoritaires) ;
5. **(5) autre** : chronologie incohérente (aucun changement relevé alors que l'épisode en compte), à lire au cas par cas.
(1b, aucun suiveur engagé, termine l'épisode dans la règle copiée : il ne peut pas rendre un épisode long ; il est compté comme fin, pas comme cause.) Lecture principale sur les contre-pressings (C3) ; déclencheurs en second tableau. Parts avec IC à 95 % par bootstrap par match (2 000 tirages, graine 20261218). Relevé aussi : temps pendant lequel au moins un suiveur marque réellement (rôle `MARQUAGE`).

**Hypothèse actionnable (DEC-108, règle 3) :** H : les contre-pressings de plus de 10 s viennent surtout de situations où la règle n'a jamais eu de course à juger (1a, 2, 3), et non de suiveurs qui gagnent réellement leurs courses (4).
- **Positif** : 1a + 2 + 3 à au moins 2/3 des épisodes longs, borne basse de l'IC au-dessus de 50 % → proposition de règle de sortie complète tranchant par écrit chacun de ces cas, sans plafond ni constante sans attribut, soumise à Fred puis au propriétaire ; reprise du `L08c` créée en phase 1 avec ses propres critères.
- **Négatif** : (4) majoritaire, borne basse de l'IC au-dessus de 50 % → pas de correctif ; la question « un pressing tenu 26 s est-il réaliste ? » devient une dette de `docs/DETTES.md`, portée par `L168` ; le propriétaire est informé que C3 mesure alors un comportement voulu.
- **Ambigu** : aucune des deux conditions, ou « autre » entre 10 et 20 % → série étendue une fois aux graines 100 à 199, même règle, puis le propriétaire tranche.
- « Autre » au-delà de 20 %, ou palier 1 manqué : arrêt et retour au propriétaire.

**Classification :** diagnostic (mesure seule, aucun fichier de `v2engine/`). **Critère d'arrêt :** ci-dessus. **Estimation au lancement :** 2 h 30 (écriture de la copie et de la chronologie 1 h 15, paliers 1 et 2 et lecture 45 min, rapport et clôture 30 min), confiance moyenne ; machine : 3 min (palier 1) + 15 min (100 matchs).

## Résultats (18/12/2026, PC)

- **Palier 1 :** graines 0 à 9, mode contrefactuel : 10 empreintes sur 10 identiques à `L08c-sonde-apres-100.json` → copie exacte (`.scratch/v2-realisme/mesures/L169-palier1-10.*`). Série 0 à 99 : **100 empreintes sur 100 identiques** ; contre-pressings au-delà de 10 s 6,5 % [6,2 ; 6,9] (n = 17 710), déclencheurs 5,8 % [5,7 ; 6,0] (n = 89 842) ; 1 153 contre-pressings longs ; fins relancé 573, récupération 464, course perdue 114, fin du match 2 (`L169-sonde-100.*`, 12,1 min, 18 processus). Déterminisme : les graines 0 à 9 donnent les mêmes empreintes aux deux passages (palier 1 et série).
- **Palier 2, causes des 1 153 contre-pressings de plus de 10 s** (IC à 95 %, bootstrap par match) : (2) ballon mort ou libre 60,8 % [58,1 ; 63,5] ; (3) porteur qui garde 3,9 % [2,8 ; 5,1] ; (1a) aucun receveur proche 2,7 % [1,8 ; 3,5] ; (4) pressing tenu 32,4 % [29,6 ; 35,3] ; (5) autre 0,2 % [0,0 ; 0,4]. **H (1a + 2 + 3) = 67,4 % [64,6 ; 70,3] : positive** au seuil déclaré (part ≥ 66,7 %, borne basse > 50 %), de peu sur la part (borne basse sous 66,7 %).
- Déclencheurs (5 251 longs) : (2) 69,0 %, (3) 3,3 %, (1a) 1,9 %, (4) 25,7 %, autre 0,1 % ; H 74,2 % [72,8 ; 75,6].
- Temps des contre-pressings longs : jeu arrêté 66,3 %, ballon libre 13,8 %, ballon tenu 20,1 % ; au moins un suiveur marque réellement 13,7 % du temps. Par cause : (2) médiane 34,8 s, 81 % du temps en jeu arrêté, marquage 5 % ; (4) médiane 11,5 s, marquage 54 %, fins relancé 282 ; (3) médiane 11,5 s ; (1a) médiane 11,7 s.
- Changements de porteur dans les contre-pressings longs : sans receveur proche 120, sans suiveur engagé 2 (fin), au moins une course gagnée 1 197, toutes perdues 109 (fin).
- **Proposition de règle (Fred, niveau 3)** : (a) fin de l'épisode à l'arrêt de jeu ; (b) après un changement de porteur, fin sauf si au moins un suiveur gagne sa course (donc aussi sans receveur proche). **Décision du propriétaire (DEC-122) : (a) seulement** ; (b) en dette D-34, portée par `L170` (reprise du `L08c`, phase 1, créée avec ses critères).
- Code : mode `--contrefactuel` de `scripts/sonde_courses_pressing.py` (règle du `L08c` substituée dans le processus de la sonde, dépôt moteur inchangé ; chronologie par épisode ; cause dominante ; IC bootstrap) ; amélioration A1 du `L08c` (« C2 non relevé ») ; `tests/test_sonde_causes_l169.py` (classement, cas limites à 50 %). Aucun fichier de `v2engine/`.

## Estimation

≈ 2 h (sonde 1 h, lecture 45 min, rapport 15 min), confiance moyenne. Temps machine à part : une sonde de 100 matchs (environ 15 min à 18 processus).

## Acceptance criteria

- [x] Sonde (mode contrefactuel, DEC-121, au lieu de la lecture seule), règle simulée sans plafond, copie exacte ; épisodes de plus de 10 s classés par cause, parts avec IC
- [x] Proposition de règle de sortie complète (cas « aucune course jouée » tranché par Fred), soumise à Fred puis au propriétaire : (a) adoptée seule, (b) en dette D-34 (DEC-122)
- [x] Durée réelle relevée : environ 2 h 30 pour 2 h 30 annoncées au lancement (2 h à la création) ; écart sous 30 %

## Comments

- 17/12/2026, Claude : créé à la clôture du `L08c` (DEC-079), sur l'avis de Fred (niveau 3). Amélioration facultative A1 de l'expert au `L08c` : la sonde reprise affiche « C2 non relevé » quand aucun marquage n'est vérifié (le relevé dépend du nom `pressing_since`).
- 18/12/2026, propriétaire : « Option B comme Fred » (DEC-121) ; puis « (a) seulement » (DEC-122, citation complète au registre) ; `L170` créé, D-34 ouverte.
- 18/12/2026, clôture, passage 1 (clôture allégée, mesure seule) : expert APPROVED (facultatifs : A1 noms ajoutés au module `defense` non retirés par `remove_dec074`, sans effet hors de la sonde ; A2 pas de test d'installation et de restauration ; A3 durée réelle) ; QC VALIDÉ ; clôture VALIDÉ. À surveiller au `L170` (expert) : (a) ne ferme le pressing que sur ballon mort, jamais sur ballon libre.
