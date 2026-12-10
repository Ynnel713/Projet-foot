# L98b: Diagnostic : changements de rôle et sauts de place

**Origine :** `L98` (09/12/2026, 100 matchs, PC). Le choix A du `L98` a réglé les joueurs figés (344,6 → 41,1 par match), mais pas la distance à la place (défense placée 6,6 m, transition défensive 8,3 m ; 12 à 14 % du temps à plus de 15 m), ni le coulissement (le centre de l'équipe suit 0,19 du déplacement du ballon en largeur, sa place 0,39), ni les joueurs derrière le ballon après la perte (5,54 à + 2 s). Mesures de 10 matchs (scripts hors dépôt) : sur 5 s, les joueurs en `replacement` suivent 0,22 du déplacement du ballon quand leur place en suit 0,40 ; un joueur change de rôle **13,4 fois par minute** et de situation perçue **5,2 fois par minute** ; un quart de ces changements de situation fait **sauter sa place de plus de 9 m** (formes avec et sans ballon de `Bloc.reference`).

**Décision du propriétaire (09/12/2026) :** « Ouvre L98b en diagnostic seul, sans modification : rôle churn 13/min, situations 5/min, 1/4 des sauts >9 m, formes avec/sans ballon. Mesure par rôle et situation, avant/après, 100 matchs, avec buts/xG/tirs en transition, coulissement, distance, derrière ballon, charge/fatigue, effets attaquants/pressing. Pas de cooldown fixe ; continuité/hystérésis émergente via Decisions/Anticipation/Teamwork seulement après diagnostic. »

**What to build (diagnostic seul, moteur inchangé) :**

1. **Changements de rôle** : fréquence par joueur et par minute, par rôle quitté et rôle pris, par poste et par situation ; durée de tenue de chaque rôle ; allers-retours (rôle repris dans les 2 s) ; ce que le joueur faisait (en route vers sa place ou non) et la distance à sa place au moment du changement.
2. **Changements de situation perçue** : fréquence par joueur, paires de situations, saut de la place (`Bloc.reference`) à chaque changement, par poste ; part due au passage entre forme avec ballon et forme sans ballon ; décalage entre joueurs d'une même équipe (chacun perçoit à son délai).
3. **Effets sur le jeu**, par rôle et par situation : distance à sa place, coulissement (joueur et place, sur 2 et 5 s), joueurs derrière le ballon après la perte (+ 0 à + 5 s), buts, xG et tirs en transition, charge et fatigue (distance, sprints, accélérations, énergie en fin de match), effets sur les attaquants (appels, places en possession) et sur le pressing (presseurs, déclenchements).
4. **Avant / après** : 100 matchs sur l'état d'avant le choix A (`5e83a68`) et 100 matchs sur l'état du `L98`, mêmes graines, PC (lecture de Claude de « avant/après » : avant et après le choix A ; à corriger par le propriétaire si besoin).
5. **Rapport** : causes classées par poids, avec chiffres ; pistes de correction proposées au propriétaire, sans code. **Pas de délai fixe entre deux changements** ; une continuité ou une hystérésis, si elle est proposée, doit émerger des attributs (Decisions, Anticipation, Teamwork) et ne se décide qu'après ce diagnostic.

**Attributs concernés (lecture seulement) :** Decisions, Anticipation, Teamwork, Positioning, Work Rate. Rôle de chaque attribut et règle anti double comptage : `docs/CARTE_ATTRIBUTS_V2.md`.

**Blocked by :** aucun lot ouvert.

**Lien :** `L98` (choix A, joueurs figés), `L105` (bascule homogène à la perte), `L107` (validation géométrique), `L54` (validation de la défense), `L70` (fatigue), `L110` et `L111` (buts après une perte).

**Status:** livré (10/12/2026), validé expert + QC

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 30 min |
| Sonde (changements de rôle, de situation, effets) | 1 h 15 |
| Tests de la sonde | 30 min |
| Lecture des mesures et rapport | 1 h |
| Intégration et vérifications | 30 min |
| **Total** | **3 h 45** |

Confiance : moyenne (sonde du `L98` réutilisable ; la lecture des effets par rôle peut demander plusieurs passes). Temps machine à part : deux séries de sonde de 100 matchs (environ 16 min chacune, PC), deux bancs de 100 matchs s'ils manquent (environ 10 min chacun), suite complète.

## Acceptance criteria

- [x] Sonde avec moteur inchangé (empreinte identique avec et sans sonde) et test
- [x] Changements de rôle et de situation chiffrés par rôle, poste et situation (100 matchs par état, PC), sauts de place compris
- [x] Distance à la place, coulissement et joueurs derrière le ballon après la perte repris avec la sonde `scripts/sonde_bloc.py` (réserve A1 de l'expert au `L98`, acceptée par le propriétaire)
- [x] Effets chiffrés : buts, xG et tirs en transition, coulissement, distance à la place, joueurs derrière le ballon, charge et fatigue, attaquants, pressing ; avant / après le choix A
- [x] Causes classées et pistes proposées au propriétaire, sans modification du moteur
- [x] Suite complète passée (PC, en parallèle, 4 392 passés, 5 ignorés NLG, 4 min 39)

## Comments

**10/12/2026, diagnostic (sonde `scripts/sonde_bascules.py`, moteur inchangé, empreinte identique avec et sans sonde ; 100 matchs par état, PC, mêmes graines).** Avant = `5e83a68` (sans le choix A, copie de travail `C:\simulafoot-series\L98b-avant`), après = `a871e72` (choix A). Relevés `mesures/L98b-avant-100.*`, `L98b-apres-100.*`, `L98b-comparaison.log`. Effets du banc : `mesures/L98-comparaison.log` (avant `L08a-2-apres-100.json`, après `L98-apres-100.json`, mêmes états). Les mesures de 6 à 10 matchs citées plus bas viennent de scripts hors dépôt (état après).

*Changements de rôle* (après A ; avant entre parenthèses quand ils diffèrent) :
- 13,5 par joueur et par minute (13,53), soit toutes les 4,4 s. Par poste : MOC 17,7, MC et MDC 15,1, BU 14,9, ailiers 14,3 à 14,4, DC 11,5, latéraux 10,6 à 11,2. Par situation perçue : défense placée 39 %, transition défensive 26 %, possession installée 18 %, dernier tiers 9 %, transition offensive 8 %.
- Paires les plus fréquentes : replacement ↔ marquage 16 % (8,3 + 7,7), replacement ↔ tenir sa place 11,8 %, tenir sa place → appel 5 %, porteur → tenir sa place 4,1 %, repli → replacement 2,8 %, replacement → presseur 2 %, presseur ↔ marquage 3,5 %.
- Tenue (médiane) : replacement 2,6 s, tenir sa place 4,0 s, appel 2,8 s, presseur 1,8 s, repli 1,7 s, marquage 1,4 s, couverture 1,3 s. **Allers-retours** (rôle quitté repris en 2 s ou moins) : 17 % des changements (16 %) ; replacement 28 %, marquage 24 %, appel 21 %, repli 16 %.
- Au changement : le joueur qui quitte `replacement` est en route vers sa place dans 87 % des cas (82 %), à 6,0 m d'elle ; celui qui quitte le marquage est à 9,8 m de sa place.
- Un changement coûte de la vitesse (défense placée, joueur en `replacement` à plus de 3 m de sa cible, 6 matchs) : 2,2 m/s pendant la première seconde, direction de course mal alignée sur la cible au départ (cosinus 0,47), puis 2,8 m/s entre 1 et 2 s et 3,2 m/s au-delà.

*Changements de situation perçue :*
- 5,28 par joueur et par minute (5,33) ; la situation se décide **pour toute l'équipe à la fois** : même fréquence à tous les postes, et une équipe ne perçoit plusieurs situations que 3 % du temps.
- Paires : transition défensive → défense placée et défense placée → transition offensive 0,8 par minute chacune, transition offensive → possession installée 0,67, possession installée → dernier tiers 0,66, possession installée → transition défensive 0,5.
- **Sauts de la place** : médiane 0,9 m, quartile haut 9,6 m, plus de 9 m dans 26 % des changements (27 %). La moitié des changements (48 %) passe entre la forme avec ballon et la forme sans ballon : saut médian 9,9 m, et **tous les sauts de plus de 9 m** sont de ce type. Dans la même forme : 0,3 m.

*Coulissement* (équipe sans ballon, part du déplacement du ballon en largeur suivie par le joueur et par sa place, forme sans ballon) :
- Sur 2 s : joueurs 0,15 (0,14), places 0,39. Par rôle au départ : replacement 0,14 (0,12), marquage 0,12, repli 0,12, couverture 0,20, presseur 0,31.
- Sur 5 s : joueurs 0,25 (0,24), places 0,39 ; replacement 0,22 (0,21), marquage 0,25, presseur 0,41.
- **Fenêtres de 5 s sans changement de rôle ni de situation** (10 matchs) : 24 % des fenêtres seulement ; les joueurs y suivent 0,30 quand leur place suit 0,41. Fenêtres avec un changement (76 %) : 0,23 pour 0,38.
- Allure : en défense placée, le joueur en `replacement` loin de sa cible vise 4,45 m/s en moyenne (trot du `L108b`, hors urgence) et court à 2,85 m/s (64 %, montée en vitesse après chaque changement de cible ou de rôle) ; sa place, elle, glisse à 0,4 fois la vitesse du ballon, soit 4 à 6 m/s sur une passe latérale.

*Effets sur le jeu, avant → après A* (100 matchs par état) :
- Transitions (tirs de l'équipe qui récupère dans le jeu, dans les 15 s) : 219,3 → 217,2 récupérations, **11,38 → 11,19 tirs, 2,05 → 2,04 xG, 2,07 → 2,01 buts par match** ; banc : buts en transition + 0,01 ± 0,36, buts dans les 15 s d'une perte - 0,04 ± 0,36.
- Charge : distance au-dessus de 19,8 km/h en légère baisse (part - 0,0037, significatif ; ailiers - 46 à - 53 m par match), sprints par joueur et par 15 min - 0,19 entre 45 et 60 min (significatif), les autres tranches dans le bruit.
- Attaquants : appels par joueur et par 90 min - 0,39 ± 0,37 (26,35 après), surtout MDC - 1,4 ; autres postes dans le bruit.
- Pressing : pressings d'équipe déclenchés - 1,6 ± 12 (1 007 par match), contre-pressings - 1,5 ± 4,0 : dans le bruit.
- Bloc : longueur - 0,12 m avec et sans ballon, largeur dans le bruit (`L98`).
- Avec la sonde `scripts/sonde_bloc.py` (réserve A1 du `L98` ; `mesures/L98-bloc-100.log` et `L98-bloc-apres-100.log`, mêmes états) : distance à la place, défense placée 6,7 → 6,6 m, transition défensive 8,3 → 8,3 m, plus de 15 m 12 → 12 % et 14 → 14 % ; joueurs derrière le ballon après la perte 5,52 → 5,54 à + 2 s, 5,89 → 5,90 à + 5 s ; coulissement du centre d'équipe 0,18 → 0,19.

*Causes, par poids* (lecture de Claude, à confirmer par le propriétaire) :
1. **Le suivi lui-même est lent** : même sans changer de rôle ni de situation pendant 5 s, le joueur ne suit que 0,30 du ballon quand sa place en suit 0,41 (environ 73 %). Il trotte vers une cible qui, sur un renversement, glisse plus vite que son trot (4,45 m/s visés, 2,85 m/s réels).
2. **Les changements de rôle** (13,5 par minute, 17 % d'allers-retours, surtout replacement ↔ marquage) : trois fenêtres de 5 s sur quatre en contiennent un, et le suivi y tombe de 0,30 à 0,23 ; chaque changement coûte environ une seconde de course lente et mal orientée.
3. **Les sauts de place entre les deux formes** : à chaque changement de possession, toute l'équipe voit sa place sauter d'environ 10 m (forme avec ballon contre forme sans ballon) ; c'est la source du plateau de 8 m de distance à la place après la perte (`L98`). Le décalage entre coéquipiers, lui, est faible (3 % du temps).
4. Le choix A (`L98`) ne change presque rien à ces trois causes (coulissement + 0,01 à + 0,02, transitions dans le bruit) : il ne touche que le joueur qui tient sa place, 1 à 2 % des fenêtres.

*Pistes, sans code, à décider par le propriétaire* (aucun délai fixe ; la continuité naît des attributs) :
- A. **Allure de replacement selon le glissement de sa place** : le joueur lit la vitesse à laquelle sa place s'éloigne (Anticipation) et règle son allure pour la suivre, au lieu du trot fixe hors urgence ; Work Rate borne l'effort.
- B. **Continuité de rôle émergente** : un rôle quitté puis repris dans la seconde (replacement ↔ marquage) se décide avec une erreur de jugement (Decisions) et une préférence pour le rôle en cours qui croît avec Teamwork ; mesure : allers-retours et coulissement.
- C. **Passage progressif entre les formes** : la place glisse de la forme avec ballon à la forme sans ballon à la vitesse à laquelle le joueur lit la perte (Anticipation, Teamwork), au lieu de sauter de 10 m ; à rapprocher du `L105` (bascule homogène).
- Ordre proposé : A (cause la plus lourde, la plus localisée), puis C avec le `L105`, puis B si les allers-retours pèsent encore.

*Clôture (10/12/2026)* : expert APPROVED_WITH_RESERVATIONS (`L98b-expert-1.md`), QC VALIDÉ, clôture journalisée VALIDÉ (base `a871e72`).
- Réserve A1 : les chiffres de la cause n° 1 (suivi 0,30 contre 0,41 en fenêtres stables, allure 2,85 contre 4,45 m/s) viennent de scripts hors dépôt sur 6 à 10 matchs ; le ticket qui ouvrira la piste A les mesure d'abord avec une sonde du dépôt sur 100 matchs. Acceptée par le propriétaire : « Jaccepte ».
- Réserve A2 (case « suite complète » non cochée) : corrigée avant la clôture.
- Amélioration facultative A3 (libellé « en route » fondé sur l'action seule, propriété `_last_action`) : non bloquante, laissée en l'état.
- Durée réelle : environ 3 h 50 pour 3 h 45 estimées (+ 2 %).
