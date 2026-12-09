# L98: Bloc : joueurs décrochés de leur place et bascule à la perte

**Lot créé le 09/12/2026** (visionnage d'un match par le propriétaire : incohérences jugées rédhibitoires ; propositions de tickets analysées et tranchées par Claude, confrontées au code réel). Constat à l'écran : « 11 agents plutôt qu'une équipe organisée » ; des joueurs loin de l'action restent figés dans leur rôle, la bascule à la perte ou à la récupération est disparate.

**Ce qui existe déjà, lu dans le code (09/12/2026), à confirmer par le diagnostic :**

- Le bloc collectif existe (`bloc.py`, tickets `v2-collectif/04`, `05`, `v2-realisme/09e`, `09j`, `10e`) : centre qui suit le ballon (50 % en longueur, 30 % en largeur), forme 32 x 40 m sans ballon et 42 x 46 m avec, écarts entre lignes bornés, coulissement côté ballon, place propre à chaque rôle, Positioning et Teamwork. Mesure du `L43b` (100 matchs, PC) : 33,1 x 39,0 m sans ballon, 35,1 x 44,6 m avec (réel 31-46 x 35-48 m). La proposition « centroïde d'équipe et compacité » est donc déjà en place : elle n'est pas refaite.
- Ce qui reste plausible : la moyenne est juste, mais des joueurs quittent leur place du bloc pour un rôle du cerveau (presseur, marquage, chasseur, appel, garde derrière le ballon) et n'y reviennent qu'au-delà de l'écart toléré par Teamwork (jusqu'à 9 m) ; à la perte, chacun bascule à son propre délai de perception, sans signal commun. Mesure du `L43b` : 84 % de pertes avec 4 joueurs ou plus derrière le ballon 1 s après.
- Fond des propositions L98 (centroïde), L105 (bascule homogène) et L106 (validation géométrique) du document d'analyse : d'abord fusionnées ici ; le 09/12/2026, le propriétaire a sorti la bascule homogène au `L105` et la validation géométrique au `L107` (l'identifiant `L106` sert à la validation des face-à-face). Le `L107` rejoint aussi le `L54`.

**What to build :**

1. **Diagnostic d'abord (mesure, jeu inchangé)** : par poste et par situation (possession installée, transition, défense placée), distance de chaque joueur à sa place du bloc, part du temps à plus de 8 m et à plus de 15 m, rôle du cerveau tenu pendant ce temps ; joueurs « figés » (moins de 1 m/s pendant 3 s ou plus alors que leur place s'éloigne de plus de 5 m) ; à la perte et à la récupération, délai entre le changement de possession et le premier mouvement vers la nouvelle place, dispersion de ce délai dans l'équipe ; suivi latéral du bloc (corrélation entre le déplacement du ballon en largeur et celui du centre du bloc). Repères réels à rechercher (temps de réorganisation après la perte, suivi du centre d'équipe).
   **Paramètres du bloc vérifiés par le même diagnostic** (revue du propriétaire du 09/12/2026, les cinq cibles de sa description « centroïde, compacité, coulissement », déjà en place dans `bloc.py`, sont contrôlées plutôt que refaites ; lecture de Claude des « 5 cibles », à corriger par le propriétaire si besoin) :
   1. centre du bloc (centroïde) : suivi du ballon en longueur et en largeur, retard et lissage ;
   2. ligne de référence liée au ballon (hauteur de la ligne selon la position du ballon) ;
   3. compacité : longueur, largeur, écart entre lignes, écart minimal dans une ligne, en défense et en possession ;
   4. coulissement latéral au renversement (corrélation entre le déplacement du ballon en largeur et celui du bloc ; défenseurs et attaquants séparés) ;
   5. pondération de la cible de chaque joueur hors du ballon entre sa place de rôle et le bloc (écart toléré par Teamwork).
   **Si le diagnostic révèle un paramètre faux, sa correction est dans le périmètre du `L98`** ; le découpage (`L98a`, `L98b`, `L98c`) se décide alors, pas avant (décision du propriétaire du 09/12/2026).
2. **Correction ciblée, proposée au propriétaire après le diagnostic** : selon la cause, par exemple le retour à la place plus tôt quand le rôle du cerveau prend fin, ou l'écart toléré du Teamwork resserré en transition défensive. Pas de nouveau modèle de bloc : les cibles restent celles de `bloc.py`. La bascule commune à la perte est sortie au `L105` (décision du propriétaire du 09/12/2026).
3. **Le style reste visible** : un ailier peut rester haut côté opposé si son rôle le demande ; un joueur à Teamwork faible reste plus souvent hors de sa place qu'un joueur à Teamwork élevé.
4. **Mesures géométriques versées au banc** (longueur, largeur, écart entre lignes, joueurs figés, délai de bascule), reprises par le `L54` pour la validation de la défense.

**Attributs :** Teamwork (revenir à sa place), Positioning (place juste), Work Rate (effort du repli), Anticipation (percevoir la perte). Rayons existants. Rayons et règle anti double comptage : `docs/CARTE_ATTRIBUTS_V2.md`.

**Blocked by :** aucun lot ouvert.

**Lien :** `L02` et `L03` (repli et resserrement à la perte, livrés), `L96` (côté faible : même famille, séries à lire ensemble), `L54` (validation de la défense), `L70` (fatigue : la bascule tardive d'un joueur épuisé viendra là).

**Bloque :** `L105`, `L107`, `L54`, `L80`.

**Status:** livré (09/12/2026), validé expert + QC

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 30 min |
| Diagnostic (mesure) | 1 h |
| Développement | 1 h |
| Tests | 30 min |
| Intégration et vérifications | 45 min |
| **Total** | **3 h 45** |

Confiance : faible (la cause n'est pas connue avant le diagnostic ; si plusieurs causes, découpage en L98a, L98b). Temps machine à part : série diagnostic de 100 matchs, série avant/après de 100 matchs (environ 10 min chacune, PC), suite complète.

## Acceptance criteria

- [x] Diagnostic rapporté (100 matchs, PC) : distance à la place par poste et par situation, joueurs figés, délai et dispersion de la bascule ; repères réels « non trouvé »
- [x] Cause et correction validées par le propriétaire avant le code (choix A, « A : suivre le bloc »)
- [ ] Scène : perte du ballon au milieu, les dix joueurs de champ visent leur place du bloc sans défense dans un délai réglé par leur perception. **Non ajoutée** : le diagnostic montre que personne ne reste dans un rôle offensif après la perte (rôle défensif à 0,7 s en médiane, 0 % jamais en 6 s) ; les scènes ajoutées portent sur la correction A (glissement du joueur qui tient sa place)
- [ ] En match (100 matchs, PC) : part du temps à plus de 15 m de sa place et joueurs figés en forte baisse ; dimensions du bloc dans le repère réel ; buts dans le bruit ou écart expliqué. **Critère initial non atteint** (décision du propriétaire, voir Comments) : joueurs figés réglés (344,6 → 41,1 par match) ; distance à la place, coulissement et joueurs derrière le ballon après la perte **non réglés** (inchangés à 0,1 m près), suite au `L98b` ; longueur du bloc - 0,12 m, buts + 0,13 ± 0,70 par match (bruit)
- [x] Déterminisme à graine fixée (deux exécutions, PC, trois matchs de 20 min, mêmes empreintes) ; suite complète passée (PC, en parallèle, 4 391 passés, 5 ignorés NLG, 4 min 33)

## Comments

**09/12/2026, chiffres du diagnostic `L110` (100 matchs, PC) :** après une récupération adverse dans le jeu, joueurs de champ derrière le ballon 6,14 à la récupération, 5,87 à + 5 s, 6,03 à + 10 s (sur `main` avant le `L108a` : 6,22, 5,98, 6,10 ; baisse à + 5 s significative mais faible). Dans les contres qui finissent en but, la moitié des défenseurs derrière le ballon au tir sont à plus de 15 m de leur place de formation. Voir le `L105` pour la bascule.

**09/12/2026, diagnostic (sonde `scripts/sonde_bloc.py`, moteur inchangé, empreinte identique avec et sans sonde, 100 matchs, PC, état `5e83a68`) :** relevé `mesures/L98-bloc-100.json`, `.log`. Place = `Bloc.reference` (sans l'erreur de Positioning), situation perçue par le joueur.

- **Distance à sa place** (joueurs de champ, toutes les 0,5 s) : défense placée 6,7 m (> 8 m : 30 % du temps, > 15 m : 12 %) ; transition défensive 8,3 m (43 %, 14 %) ; possession installée 6,3 m (25 %, 13 %) ; transition offensive 9,6 m (48 %, 21 %) ; dernier tiers 4,9 m. Les ailiers et les latéraux sont les plus loin (transition défensive, > 15 m : AD 25 %, AG 24 %, RB 22 %) ; les centraux les plus près (4 %). Une partie de cet écart est voulue : erreur de Positioning (0,5 à 4 m, tirée toutes les 5 s) et tolérance de Teamwork (2 à 9 m).
- **Rôle tenu loin de sa place.** Défense placée, à plus de 15 m : `replacement` en route 62 %, marquage 16 %, presseur 7 %. Transition défensive, à plus de 15 m : marquage 29 %, repli 23 + 9 %, `replacement` 16 %, presseur 10 %. Personne ne reste figé dans un rôle offensif après la perte.
- **Bascule à la perte** (217,7 changements de porteur dans le jeu par match, 7,9 joueurs à plus de 5 m de leur place) : rôle défensif après 0,7 s (médiane ; quartiles 0,6 / 0,8 s), premier pas vers sa place après 1,4 s (0,8 / 2,0 s), 8 % sans pas vers sa place en 6 s (surtout déjà dans leur tolérance). Dispersion dans l'équipe (dernier moins premier pas) : 3,1 s (2,0 / 4,2 s). Distance moyenne à la place : 10,6 m à la perte, 9,1 à + 1 s, 8,6 à + 2 s, 8,3 à + 3 s, 8,2 à + 5 s (plateau) ; derrière le ballon 6,27, 5,62, 5,52, 5,65, 5,89.
- **« Figés »** (moins de 1 m/s pendant 3 s, place qui s'éloigne de plus de 5 m) : 345 épisodes par match, surtout en possession (« tenir sa place » : centraux 56, latéral gauche 30 par match). C'est la tolérance de Teamwork qui joue : il ne repart qu'au-delà de 2 à 9 m.
- **Coulissement : défaut principal.** Ballon déplacé de 5 m ou plus en largeur sur 2 s : les places du bloc suivent à 0,39 (corrélation 1,0 ; `BLOCK_SHIFT` 0,3 plus les décalages de rôle), **les joueurs à 0,18** (corrélation 0,57 ; essai sur 10 matchs, script hors dépôt). Les joueurs ne suivent que la moitié du glissement de leur place : tant que sa place ne s'est pas éloignée au-delà de sa tolérance, le joueur « tient sa place » à l'endroit où il est, et le bloc glisse sans lui. Même mécanisme pour le plateau de 8 m après la perte et pour les « figés ».
- Repères réels : délai de réorganisation après la perte, suivi du centre d'équipe : non trouvés.

**09/12/2026, choix A du propriétaire (« A : suivre le bloc ») codé et mesuré (100 matchs, PC).** `Bloc.replacement` : un joueur qui tient sa place garde son écart à sa place de référence et glisse avec elle dès qu'elle a bougé de plus de `ARRIVAL_M` (1 m) ; seul le rattrapage de l'écart attend la tolérance de Teamwork ; point tenu oublié après 0,5 s (autre rôle entre-temps) ou au changement de situation. Tests de scène : `test_holding_his_place_he_slides_with_the_block`, `test_a_still_place_keeps_him_where_he_is`, `test_a_forgotten_hold_starts_again_where_he_stands`.

- Sonde (`mesures/L98-bloc-apres-100.*`) : **joueurs figés 344,6 → 41,1 par match** (- 88 %). Le reste est inchangé à 0,1 m près : distance à la place (défense placée 6,7 → 6,6 m, transition défensive 8,3 → 8,3 m ; > 15 m : 12 → 12 %, 14 → 14 %), bascule (0,7 s, 1,4 s, dispersion 3,1 s), joueurs derrière le ballon après la perte (5,52 → 5,54 à + 2 s), coulissement (0,18 → 0,19).
- Banc (`mesures/L98-apres-100.json`, comparé à `L08a-2-apres-100.json`, même moteur `4210b04` ; `L98-comparaison.log`) : buts par match + 0,13 ± 0,70 (bruit), buts en transition + 0,01 ± 0,36 ; longueur du bloc - 0,12 m avec et sans ballon (significatif, faible) ; distance au-dessus de 19,8 km/h en légère baisse (ailiers - 46 à - 53 m par match).
- **Pourquoi le coulissement ne bouge pas** (mesures de 10 matchs, scripts hors dépôt) : sur 5 s, les joueurs en `replacement` suivent 0,22 du déplacement du ballon quand leur place en suit 0,40, ceux en marquage 0,24. Un joueur change de rôle **13,4 fois par minute** (toutes les 4,5 s) et de situation perçue 5,2 fois par minute ; un quart de ces changements fait **sauter sa place de plus de 9 m** (formes avec et sans ballon). Suivi d'un milieu (match 0, 300 à 360 s) : presque toujours « en route » (au-delà de sa tolérance) vers une place qui saute, au trot calme (4,6 m/s). Le joueur qui tient sa place, que corrige A, n'est qu'une petite part du temps loin de sa place.

**09/12/2026, décision du propriétaire après la mesure de A :** « Décision : garde A, commit-le, clôture L98 en documentant que le critère initial n’est pas atteint (figés réglés, distance/coulissement/derrière ballon non réglés). N’élargis pas L98. Ouvre L98b en diagnostic seul, sans modification ». Le `L98` est clos sur ce qu'il a réglé (joueurs figés) ; la distance à la place, le coulissement et les joueurs derrière le ballon après la perte passent au [`L98b`](L98b-diagnostic-changements-de-role-et-sauts-de-place.md) (diagnostic seul : changements de rôle, sauts de place entre situations).

**Durée réelle :** environ 3 h 50 pour 3 h 45 estimées (diagnostic 1 h 15, développement et deux défauts de dérive corrigés 1 h, mesures et analyse du coulissement par rôle 45 min, documentation et clôture 50 min). Écart sous 30 %.

**09/12/2026, clôture (/valider-ticket-simulafoot, passage 1) :** expert `APPROVED_WITH_RESERVATIONS`, QC `VALIDÉ`, décision de clôture `VALIDÉ` (base `5e83a68`).
- A1 (réserve) : critère « en match » non atteint pour la distance à la place, le coulissement et les joueurs derrière le ballon ; condition : le `L98b` reprend ces trois indicateurs avec la même sonde.
- A2 (réserve) : glissement possible par à-coups (point donné au-delà de 1 m de glissement, arrêt à moins de 1 m, cycle d'environ 0,7 s) ; à regarder à l'écran sur un renversement en défense placée ; correction localisée si confirmé (point glissé renvoyé à chaque pas tant que la place bouge).
- A3 (facultatif) : `scripts/sonde_bloc.py` importe `_OFFENSIVE_ROLES`, symbole privé du cerveau. A4 (facultatif) : `HOLD_MEMORY_S` (0,5 s) classée technique, signalée au propriétaire.
- Réserves A1 et A2 acceptées par le propriétaire : « J'accepte ».
