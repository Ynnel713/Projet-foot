# L169: Diagnostic : pourquoi des contre-pressings de 26 s avec une sortie par condition ?

**Status:** à faire (17/12/2026) ; phase 1, ajouté à la fin, avant la porte 1 (`L142`) (règle 2) ; créé par la décision du propriétaire du 17/12/2026 au `L08c` : « GO, retire la règle et clos le L08c » (DEC-079).

**Origine :** au `L08c`, la sortie du pressing d'équipe par condition (DEC-074 : à chaque changement de porteur, un suiveur engagé garde son receveur s'il le gagne à la course, sinon il lâche ; fin quand personne ne gagne ou à la récupération ; plus de durée fixe) a tenu C2 (0 receveur inatteignable gardé sur 88 720) mais manqué C3 : 6,5 % [6,2 ; 6,9] des contre-pressings au-delà de 10 s (seuil 5 %), médiane de ces épisodes 26,2 s ; fins : relancé 573, récupération 464, course perdue 114 ; changements de porteur pendant l'épisode : 0 : 311, 1 : 268, 2 : 227, 3 : 243, 4 et plus : 104 (100 matchs, PC, `.scratch/v2-realisme/mesures/L08c-sonde-apres-100.*`). La règle a été retirée ; `TRIGGER_S` (5 s) reste. À l'écran, si la règle revenait telle quelle : une équipe qui reste en mode pressing une demi-minute.

**What to build :** diagnostic sans code moteur (méthode du 10/12/2026), la règle de DEC-074 rejouée dans une sonde (lecture seule, à partir de `scripts/sonde_courses_pressing.py`, simulation **sans** le plafond de 5 s) : pour chaque épisode simulé de plus de 10 s, sa cause dominante : (1) changement de porteur sans receveur à moins de `FOLLOW_M` (l'implémentation du `L08c` laissait l'épisode continuer) ; (2) épisode qui traverse un arrêt de jeu ou un ballon libre long, sans porteur ; (3) porteur qui garde le ballon longtemps, suiveur gagnant ou non engagé ; (4) autre. Part de chaque cause avec IC ; temps pendant lequel des suiveurs marquent réellement pendant ces épisodes. Conclusion : proposition de règle de sortie complète (le cas « aucune course jouée » tranché par écrit, sans plafond ni constante sans attribut), soumise à Fred puis au propriétaire, avec ses propres critères posés avant le code (reprise du `L08c` dans un ticket rangé selon sa phase).

**Classification :** diagnostic (mesure seule). **Critère d'arrêt :** chaque épisode de plus de 10 s attribué à une cause, parts avec IC, ou retour au propriétaire.

**Blocked by :** aucun. **Bloque :** porte 1 (`L142`) ; reprise de la sortie du pressing par condition (`L08b` en dépend : DEC-073).

## Estimation

≈ 2 h (sonde 1 h, lecture 45 min, rapport 15 min), confiance moyenne. Temps machine à part : une sonde de 100 matchs (environ 15 min à 18 processus).

## Acceptance criteria

- [ ] Sonde en lecture seule, règle simulée sans plafond ; épisodes de plus de 10 s classés par cause, parts avec IC
- [ ] Proposition de règle de sortie complète (cas « aucune course jouée » tranché), soumise à Fred puis au propriétaire
- [ ] Durée réelle relevée

## Comments

- 17/12/2026, Claude : créé à la clôture du `L08c` (DEC-079), sur l'avis de Fred (niveau 3). Amélioration facultative A1 de l'expert au `L08c` : la sonde reprise affiche « C2 non relevé » quand aucun marquage n'est vérifié (le relevé dépend du nom `pressing_since`).
