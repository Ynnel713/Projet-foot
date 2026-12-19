# L44: Pressing et solutions de passe ; contacts entre coéquipiers

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** effet du pressing sur les solutions (mesure puis réglage) ; contacts restants entre coéquipiers (diagnostic d'abord).

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L44` ») :

- **`v2-collectif/27`** (priorité non renseignée, non estimé ; change le jeu, série avant/après à part) : Effet du pressing sur les solutions de passe. Fichier : `.scratch/v2-collectif/issues/27-pressing-et-solutions-de-passe.md`.
  - What to build : comprendre puis corriger pourquoi le pressing coordonné du ticket 08 laisse au porteur un peu plus de solutions de passe faciles (≥ 80 % de réussite, ≤ 40 m) au lieu d'en fermer. Le bloc doit rester compact pendant le pressing, de façon que suiveurs et presseur ne libèrent pas d'autres receveurs.
- **`v2-realisme/11m`** (P1, 2 h 10 ; sans effet sur le jeu (mesure, outil ou structure)) : Contacts restants entre coéquipiers : près de la cible et cibles mobiles. Fichier : `.scratch/v2-realisme/issues/11m-contacts-restants-entre-coequipiers.md`.
  - What to build : À cadrer avant le code, sur un diagnostic plus fin des 106,5 contacts (vitesse et phase de course de chacun, évitement actif ou non, qui percute qui). Pistes du 11f non tranchées : (a) freinage au-delà de 50 % (jusqu'à l'arrêt) quand la cible elle-même est dans le couloir du coéquipier ; (c) horizon plus long à haute vitesse ; et coupure de l'horizon au temps d'arrivée à la cible (réserve A2 du 11f). Chaque piste à proposer au propriétaire avec ses constantes.

**Changements de comportement du moteur :** 1. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** aucun lot ouvert (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** livré (18/12/2026), validé expert + QC

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-collectif/27` | non estimé (compté 2 h) |
| `v2-realisme/11m` | 2 h 10 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 50** |

Confiance : faible. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Lancement (18/12/2026)

**Estimation reprise au lancement** (travail effectif) : diagnostic `27` 1 h (sonde, série, lecture) ; diagnostic `11m` 1 h ; correctifs : non estimables avant les diagnostics (chaque piste et ses constantes vont d'abord à Fred puis au propriétaire) ; clôture 40 min. Total connu : **2 h 40**, confiance faible. Si les correctifs retenus portent le lot au-delà de 4 h, découpage annoncé au propriétaire avant le code. Temps machine, hors total : série appariée de 100 matchs (environ 20 min) par diagnostic ; suite complète.

**Classification** : diagnostics d'abord, sans code moteur. Un correctif éventuel sera classé à sa création (cause), avec son critère d'arrêt.

### Partie 27 : diagnostic (déclaré avant la série)

Question : sur le moteur actuel, le pressing d'équipe ferme-t-il les solutions de passe du porteur, ou en ouvre-t-il ailleurs (constat du 31/10/2026 : 1,42 -> 1,57 solutions faciles) ?

Instrument : `.scratch/v2-collectif/mesures/l44_sonde_pressing_solutions.py`. Chaque match est joué deux fois, même graine : moteur tel quel (« suiveurs ») et même tirage d'engagement sans aucun partenaire engagé (« sans suiveurs »). Graines 0 à 99, 18 processus, PC. Écart apparié par équipe sans ballon et par match, IC 95 %.

Métriques déclarées (critères testés seuls) :
- **M1** : solutions faciles (réussite au moins 0,8, à 40 m au plus) par pas tenu du porteur adverse, pendant le pressing d'équipe (5 s après son lancement) ;
- **M2** : la même chose pour les solutions proches (15 m au plus, rayon de suivi) et lointaines (au-delà) ;
- **M3** : la même chose par sous-fenêtre (0-1 s, 1-3 s, 3-5 s).

Témoins : solutions ouvertes (0,7), suiveurs en place, pressings lancés, buts, tirs.

Hypothèses, avant la série :
- **H1 (placement)** : les suiveurs se placent côté but du receveur et ne ferment pas sa ligne : M2 proche ne baisse pas ;
- **H2 (bloc)** : les suiveurs quittent leur zone et libèrent des receveurs plus loin : M2 lointain monte.

Suites écrites avant la série (DEC-108, point 3) :
- **négatif** (M1 baisse, borne haute de l'IC sous 0, et M2 lointain ne monte pas) : le défaut du `27` n'existe plus sur le moteur actuel ; la partie `27` se clôt sans correction, constat documenté, et le lot passe au `11m` ;
- **positif** (M1 ne baisse pas, ou M2 lointain monte avec un IC hors de 0) : H1 ou H2 désignée par M2 ; correctif à la cause (placement du suiveur ou choix du receveur suivi), soumis à Fred puis au propriétaire avec ses constantes ;
- **ambigu** (IC de M1 couvrant 0) : série étendue une fois aux graines 100 à 199 ; toujours ambigu, la question devient une dette nommée.

Essai de l'instrument (2 matchs, non décisif) : M1 4,01 -> 3,37 ; environ 590 pressings d'équipe lancés par équipe et par match (fenêtre active la plupart du temps, fait transmis au `L171`, Q3).

### Partie 11m : diagnostic (déclaré avant la série)

Question : d'où viennent les contacts francs entre coéquipiers qui restent (175,3 par match sur la série « avant » du `L08c`, PC, 100 matchs ; 106,5 au `11k`, cloud, 50 matchs, moteur plus ancien) : qui percute qui, à quelle vitesse, vers quelle cible ?

Instrument : `.scratch/v2-realisme/mesures/l44_sonde_contacts.py`, graines 0 à 19 (20 matchs, environ 3 500 contacts), 18 processus, PC. Définitions dans l'en-tête de la sonde (percuteur, percuté immobile, cible dans le couloir, tranches de vitesse, rôles dont « suiveur » du pressing d'équipe).

Hypothèses, avant la série :
- **H3 (piste a, couloir)** : le percuteur court vers une place que l'autre occupe (percuté dans son couloir, cible à moins de 3 m de lui) ;
- **H4 (piste c, vitesse)** : le percuteur va à plus de 5,5 m/s ;
- **H5 (attribution des rôles)** : les contacts viennent surtout du pressing (presseur ou suiveur en jeu) avec des cibles à moins de 1 m : deux joueurs envoyés au même endroit, cause dans l'attribution et non dans l'évitement.

Suites écrites avant la série (DEC-108, point 3) :
- H3 ou H4 couvre au moins 50 % des contacts : la piste correspondante (a ou c), avec ses constantes, va à Fred puis au propriétaire avant tout code ;
- H5 couvre au moins 40 % des contacts : cause dans l'attribution des rôles du pressing, correctif soumis à Fred puis au propriétaire, rangé selon son niveau (dans ce lot s'il reste sous 400 lignes et 4 h, sinon ticket à part en phase 1) ;
- aucune ne domine : la partie `11m` se clôt sans correction, avec le relevé comme point de départ d'une dette nommée (lot porteur : `L142`).

### Résultats (18/12/2026, PC)

**Partie 27** (`.scratch/v2-collectif/mesures/L44-27-sonde-100.log`, `.json` ; 100 matchs appariés, graines 0 à 99, 18 processus, 24,8 min) : suite **négative** déclarée. Pendant un pressing d'équipe, avec les suiveurs, le porteur adverse a moins de solutions faciles :
- M1 : 3,881 -> 3,263 (- 15,9 %), IC [- 0,638 ; - 0,599] ;
- M2 : proches 1,384 -> 1,177 (- 15,0 %), lointaines 2,497 -> 2,086 (- 16,5 %), les deux IC sous 0 : ni H1 ni H2 ;
- M3 : - 9,7 % (0-1 s), - 17,8 % (1-3 s), - 26,5 % (3-5 s) ;
- témoins : 2,76 suiveurs en place par pas de fenêtre ; pressings lancés 508 contre 550 sans suiveurs ; tirs par équipe 15,43 -> 17,73 (+ 14,9 %, IC [+ 1,42 ; + 3,17]) et buts 2,55 -> 2,89 (+ 13,3 %, IC [+ 0,02 ; + 0,66]) quand les deux équipes ont des suiveurs ; part concédée ou créée non établie (les deux bras retirent les suiveurs aux deux équipes ; une attribution demanderait une sonde qui les retire à une seule équipe) ; versé à D-36 sous cette forme, jamais une cible avant `L80`.
Le défaut du `27` (constat du 31/10/2026) n'existe plus sur le moteur actuel : la partie se clôt sans correction. Les critères Teamwork et Work Rate du `27` portaient sur le correctif et tombent avec lui.

**Partie 11m** (`.scratch/v2-realisme/mesures/L44-11m-sonde-20.log`, `.json` ; 20 matchs, graines 0 à 19, 3,6 min ; 3 571 contacts, 178,6 par match) : **aucune hypothèse ne domine** au seuil déclaré.
- H3 (couloir) : 41,7 %, sous 50 % ;
- H4 (plus de 5,5 m/s) : 7,3 % ; le percuteur va à moins de 3 m/s dans 51,3 % des cas, de 3 à 5,5 m/s dans 41,4 % ;
- H5 (pressing en jeu et cibles à moins de 1 m) : cibles à moins de 1 m dans 10,8 % de tous les contacts, donc sous 40 %.
- Signal sous le seuil, à garder : 84,5 % des contacts sans ballon ; un suiveur du pressing en jeu dans 46,9 %, un presseur dans 29,3 % ; paires suiveur > suiveur 12,4 %, presseur > suiveur 10,3 %, suiveur > presseur 6,5 % ; percuté immobile 11,8 %.
- Limite de l'instrument : « percuté dans le couloir du percuteur » vaut 100 % par construction (au contact, l'autre est toujours sur la trajectoire) ; seule la définition déclarée de H3 (cible à moins de 3 m du percuté) est lue.
Suite déclarée : la partie se clôt sans correction ; dette D-38 (lot porteur `L142`).

## Comments

- 18/12/2026 — clôture allégée (mesure seule). Expert : APPROVED_WITH_RESERVATIONS (`L44-expert-1.md`). QC : VALIDÉ. Réserve A1 (tirs et buts attribués sans preuve au pressing « transpercé » et versés à D-36 comme fait ; la sonde retire les suiveurs aux deux équipes) : acceptée par le propriétaire le 18/12/2026 (« Accepter A1 ») ; formulation corrigée dans ce ticket et dans D-36. A2 (cases des critères) facultative, faite. Points à surveiller : relire D-38 avec la même sonde après tout changement des affectations des suiveurs ; toute sonde future sur les volumes d'un levier défensif l'applique à une seule équipe.

**Lot** : aucun fichier de `v2engine/` modifié (mesure seule, clôture allégée). Aucun ticket créé (DEC-108, point 1).

## Acceptance criteria

- [x] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [x] Une série avant/après par changement de comportement du moteur, sur la même machine
- [x] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [x] Suite complète passée, compte comparé à l'attendu
- [x] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

