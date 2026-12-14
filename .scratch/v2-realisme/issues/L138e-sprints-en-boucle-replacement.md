# L138e: Départs et arrêts de sprint en boucle dans le replacement sans ballon (diagnostic, réserve A1 du L138c)

**Status:** à faire (14/12/2026) ; phase 0, ajouté à la fin, avant le `L141` (règle 2) ; diagnostic, aucun code moteur.

**Origine :** réserve A1 de l'expert au `L138c` (14/12/2026), acceptée par le propriétaire le 14/12/2026 : « Oui, A1 en phase 0 ». La sonde M1 du `L138c` (PC, graines 0 à 99, `.scratch/v2-realisme/mesures/L138c-m1-100.log`) compte 235 535 départs au sprint en replacement sans ballon, soit environ 118 par joueur de champ et par match ; 27,6 % des pas de replacement sans ballon jugés urgents ; quand la menace est déjà dans la zone de danger, départ médian à 4,0 m de la place (40 % à 3 m ou moins) ; marge de Work Rate supérieure au délai de réaction dans 58,2 % des départs.

**Hypothèse (expert, non démontrée) :** menace dans la zone (`threat_time_s` = 0, defense.py:329), tout écart au-delà de `ARRIVAL_M` (1 m) donne un temps de retour positif (bloc.py:379-381) et, si la marge dépasse le délai de réaction, un sprint ; `read.sprinting` retombe à 1 m de la place (defense.py:355-358) et se rejuge au pas suivant (defense.py:374) : sprint, arrêt, sprint. À l'écran : des défenseurs qui hachent leur course près de leur place quand le ballon est dans le dernier tiers.

**What to build :** sonde hors moteur qui compte, par épisode sans ballon et par joueur, les bascules de `read.sprinting` (départ, arrêt), leur durée et l'écart à la place à chaque bascule, avec la position de la menace (dans la zone ou non) ; critère d'arrêt posé avant la série (graines 0 à 99, PC) ; conclusion : cause confirmée ou non, et, si confirmée, proposition de correctif au propriétaire (avis de Fred d'abord).

**Interdit avant ce diagnostic :** hystérésis, marge ou seuil sans attribut ni repère (refus automatique n° 1 de l'expert).

**Classification :** diagnostic (mesure seule) ; le correctif éventuel sera classé à son contrat. **Critère d'arrêt :** à poser au contrat, avant la série.

**Blocked by :** `L138c`. **Bloque :** `L141`.

## Estimation

Contrat 20 min ; sonde 40 ; lecture et rapport 40 ; clôture allégée 40. **Total 2 h 20**, confiance moyenne. Temps machine, hors total : série de la sonde (environ 17 min).

## Comments
- 14/12/2026, création (session du `L138c`) après acceptation de la réserve A1 par le propriétaire.
