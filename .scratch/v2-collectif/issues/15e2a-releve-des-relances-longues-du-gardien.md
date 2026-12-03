# 15e2a: Relevé des relances longues du gardien : où elles se perdent et pourquoi elles coûtent si cher

**Découpé le 03/12/2026** du `15e2` (décision du propriétaire : « Je valide »). **Chantier :** `v2-collectif`. **Priorité :** P1. **Catégorie :** mesure.

**Constat vérifié (03/12/2026, PC, 100 matchs, indicateur du `15e1`) :** relance longue du gardien en jeu gardée par son équipe dans 23 % des cas (2,54 par match) ; sortie de but jouée long gardée dans 64 % des cas (7,48 par match). Diagnostic `v2-realisme/44` : 0,50 but par match encaissé après une relance longue choisie et perdue ; relances longues du gardien perdues suivies d'un but dans 25 % des cas, celles des centraux dans 4 %.

**What to build :** relevé en lecture seule (moteur inchangé, mêmes empreintes avec et sans relevé), sur 100 matchs (graines d'audit, PC), pour chaque relance longue : du gardien en jeu (cible du ticket), sortie de but jouée long et relance longue d'un central (comparaisons) :
1. **Au départ** (décisions en jeu) : d'où vient le ballon du gardien (en main après un arrêt, passe d'un coéquipier, récupération, ballon libre), pression, distance à son but, cible (poste, distance, marquée ou non), chance réelle de la passe en l'air, passe courte sûre disponible, valeurs de la meilleure passe courte et de la meilleure relance longue.
2. **À la retombée** : point de retombée (zone, écart au point visé), premier joueur au contact (la cible, un autre coéquipier, un adversaire), duel aérien et son vainqueur, joueurs envoyés au ballon par chaque équipe.
3. **Après** : gardé ou non (définition du `15e1`), tir et but adverses dans les 15 s, position du gardien (distance à sa ligne), coéquipiers de champ entre le ballon et son but, longueur du bloc au moment de la perte.
4. Repères réels sourcés ou « non trouvé ».
5. Conclusion chiffrée : part de chaque cause dans les relances longues du gardien perdues et les buts qui suivent, correction proposée au propriétaire pour le `15e2b` (constantes à valider), sans réglage ici.

**Attributs :** aucun (mesure).

**Blocked by :** rien (`15e1` livré). **Bloque :** `15e2b`.

**Status:** livré (03/12/2026), validé expert + QC

## Seuils de mesure (validés par le propriétaire le 03/12/2026)

| Mesure | Seuil |
|---|---|
| Pression | adversaires à 5 m ou moins du porteur à la décision (`PRESSURE_RADIUS_M`) |
| Cible marquée | adversaire à 5 m ou moins de la cible au départ |
| Passe courte sûre | au sol, 25 m au plus (`LONG_PASS_M`), réussite ≥ 85 % (comme le `44`) |
| Retombée précise | à 5 m ou moins du point visé (la cible au départ) |
| But ou tir après la perte | 15 s (comme le `44`) |
| Gardé | première action qui tranche la possession revient à son équipe (`15e1`, réserve A1 acceptée) |
| Échantillon | 100 matchs de Ligue 1, graines d'audit, PC |

## Estimation

| Poste | Durée |
|---|---|
| Analyse (relance, retombée, trace) | 25 min |
| Développement (relevé) | 50 min |
| Tests du relevé | 20 min |
| Intégration et vérifications (repères réels, rapport, correction proposée) | 35 min |
| **Total (travail effectif)** | **2 h 10** |

Confiance : moyenne. Hypothèses : tout se lit dans la trace (journal, piste du ballon, réceptions, têtes, duels aériens) plus un branchement sans tirage sur la décision, comme au `44`. Temps machine, non compté : relevé de 100 matchs (environ 20 à 25 min), suite complète (environ 2 min), PC.

## Réalisé (03/12/2026, PC)

- Relevé `scripts/mesure_relances_gardien.py` (lecture seule ; branché sur `match.choose_action` et `match._record_decision`, appels sans tirage ; le reste lu dans la trace) ; passe rattachée à la dernière décision du joueur vers la même cible, 3 s au plus avant (la passe part après la rotation) ; `--relire` refait le résumé depuis le JSON sans rejouer les matchs. Fonction publique `scripts.v2_indicators.long_ball_settler` (l'événement qui tranche, même règle que `long_ball_kept`). Tests `tests/test_mesure_relances_gardien.py` (7, dont mêmes empreintes avec et sans relevé sur 8 min de jeu).
- Série : `.venv\Scripts\python.exe -m scripts.mesure_relances_gardien 100 --processus 19 --json .scratch/v2-collectif/mesures/15e2a-relances.json` ; sortie `.scratch/v2-collectif/mesures/15e2a-relances.txt` ; résumé avec la cause « contré au départ » (ajoutée après la série, données inchangées, `--relire`) : `15e2a-relances-resume.txt` ; le JSON reste local. 12,8 min pour environ 20 prévues.

## Résultats (100 matchs de Ligue 1, graines d'audit, PC ; 6,22 buts par match)

Comptes cohérents avec l'indicateur du `15e1` (série de 100 matchs, mêmes graines) : 2,53 relances longues du gardien en jeu par match (2,54 à l'indicateur, qui compte aussi le coup franc du gardien joué long : réserve A3 du `15e1`), 23 % gardées ; 7,48 sorties de but longues, 64 % gardées (identique).

| | Gardien en jeu | Sortie de but longue | Central en jeu |
|---|---|---|---|
| Par match | 2,53 | 7,48 | 2,60 |
| Gardées | 23 % | 64 % | 26 % |
| **Contrées au départ** (perdues, touchées par un adversaire avant de retomber) | **48 %** (121) | 0 % | 32 % (83) |
| Premier au contact : la cible | 19 % | 56 % | 23 % |
| Duel aérien ; gagné | 23 % ; 44 % | 45 % ; 52 % | 32 % ; 36 % |
| Retombée précise (5 m), parmi les retombées | 65 % | 84 % | 65 % |
| Perdues suivies d'un but en 15 s | 23 % (44) | 2 % (5) | 4 % (7) |
| Buts encaissés par match après une perte | **0,44** | 0,05 | 0,07 |

**Cause principale : le ballon est contré au pied.** Les ballons contrés au départ sont touchés, dans la longueur du terrain, 1,0 m plus loin de son but que le porteur à sa décision (médiane ; quartiles 0,8 à 1,1 m), tous à moins de 5 m : un adversaire au contact touche le ballon au premier pas, avant qu'il prenne de la hauteur. Ils font **62 % des relances longues du gardien perdues et 42 des 44 buts** (0,42 but par match) ; le ballon est alors perdu à 14 m de son but (médiane), avec 0,5 coéquipier de champ entre lui et le but (médiane 0) quand un but suit. Chez les centraux : 43 % des pertes, 7 buts sur 7. Aucune sortie de but n'est contrée (adversaires à 9,15 m).

**Mécanisme (code lu, à confirmer en scène au `15e2b`).** `match._contacts` donne le ballon à tout joueur dont la distance au ballon en début de pas est sous `CONTROL_RADIUS_M`, quelle que soit la direction de la frappe (`entry = 0.0`), et un ballon qui vient de partir est encore sous le plafond de chacun. **Ballon en main** : 42 des 68 relances longues du gardien ballon en main sont contrées (62 %), alors que la Loi 12 punit le joueur qui empêche le gardien de lâcher le ballon des mains ou tente de le jouer pendant qu'il le lâche (coup franc indirect).

**Le choix du gardien.** Il est toujours pressé quand il relance long (1 adversaire à 5 m : 55 % ; 2 ou plus : 45 %), 17 m de son but (médiane 15) ; ballon reçu d'un coéquipier (70 %) ou capté (25 %) ; cible : avant-centre 45 %, ailiers 45 %, meneur 11 %, à 38 m (médiane) ; chance réelle de la passe en l'air 0,9 (le moteur estime que « personne ne la coupe en vol », `decision`, ticket 15a) ; une passe courte sûre existait dans 47 % des cas ; la relance longue valait mieux que la meilleure courte dans 71 %. Le choix long sous pressing est cohérent avec la valeur du moteur ; c'est le contre au pied qui n'y est pas.

**Le reste des pertes du gardien** : duel aérien perdu 17 %, sortie ou coup de sifflet 9 %, adversaire seul à la retombée 11 % (imprécise 6 %, précise 5 %) : 2 buts sur 44. Cible marquée au départ : 21 % (gardées 21 %, contre 23 % libre) ; la position du gardien à la perte (14 m de sa ligne, médiane 12) n'explique pas la gravité, c'est le lieu de la perte (à 14 m de son but).

**Repères réels.**
- Longs ballons d'un gardien réussis : Pickford, 41,2 % sur 776 (Premier League 2024-25, 32 m ou plus, Opta Analyst : https://theanalyst.com/2025/04/premier-league-goalkeeper-stats-2024-25) ; moyenne de ligue des gardiens : non trouvée. Le moteur : 23 % gardées en jeu, 64 % sur sortie de but (définition « gardé » du `15e1`, différente d'une passe réussie).
- Premier contact perdu : environ 10 % de possession utile ensuite ; premier contact gagné : environ 60 % (StatsBomb, longs ballons en général : https://statsbomb.com/?p=206944). Le moteur : 0 % gardé quand un adversaire touche le premier (par définition), 96 % quand la cible touche la première.
- Relances du gardien contrées au pied : fréquence non trouvée. Règle : Loi 12 (IFAB, Lois du jeu), relance à la main protégée.

## Conclusion et correction proposée pour le `15e2b` (constantes à valider, aucun réglage ici)

Les relances longues du gardien coûtent cher parce que la moitié est contrée au pied, à 14 m de son but : 0,42 but par match sur 0,44. Les duels aériens, la précision et la position du gardien pèsent peu.

1. **Ballon en main (gardien)** : aucun adversaire ne touche la relance au départ (Loi 12), et le pressing ne vient pas au contact d'un gardien ballon en main. Cible : 42 des 121 contres du gardien.
2. **Frappe au pied** (gardien et centraux, puis à étendre ou non aux passes au sol) : au départ, un adversaire au contact ne touche le ballon que s'il est devant le frappeur, dans l'axe de la frappe (cône et chance de contre à proposer). Cible : les 79 autres contres du gardien et les 83 des centraux. À vérifier d'abord en scène ; le même mécanisme peut gonfler les « passes au sol interceptées » du `v2-realisme/44` (0,74 but par match), à mesurer avant d'étendre.
3. **Décision** : après 1 et 2, remesurer ; si le contre reste fréquent, le compter dans la valeur d'une relance longue sous pressing.

Gain attendu au plus : environ 0,4 but par match (gardien) et 0,07 (centraux), à mesurer en séries appariées.

Limites : la retombée est le premier retour « au sol » de la piste du ballon (touché ou rebond) ; la distance du contre est mesurée depuis la position du porteur à la décision ; position du gardien et du bloc lues à l'image enregistrée la plus proche (1 s) ; 100 matchs de Ligue 1 seulement.

## Acceptance criteria

- [x] Seuils de mesure validés par le propriétaire avant le code
- [x] Moteur inchangé (mêmes empreintes avec et sans relevé ; aucune différence dans `v2engine/`)
- [x] Relevé de 100 matchs (PC) : départ, retombée, suite, pour les trois origines ; compte et part gardée cohérents avec l'indicateur du `15e1` (2,53 par match et 23 % ; 7,48 et 64 %)
- [x] Repères réels sourcés ou « non trouvé »
- [x] Rapport : part de chaque cause, correction proposée pour le `15e2b`
- [x] Suite complète au compte attendu : 3 903 passés, 5 ignorés (NLG), 0 échec, 1 min 48 en parallèle (PC, 03/12/2026) = 3 896 du `15e1` + 7 tests du relevé

**Durée :** estimée 2 h 10 ; réelle environ 2 h 10 de travail effectif (écart nul) : rattachement des passes aux décisions (rotation) et cause « contré au départ » ajoutés en cours de route, compensés par un relevé plus simple que prévu. Temps machine : relevé de 100 matchs 12,8 min (environ 20 prévues), suite 1 min 48.

## Comments

- 03/12/2026, passage 1 : expert APPROVED ; QC VALIDÉ ; clôture VALIDÉ.
  - A1 (facultatif, corrigé) : contres des centraux comptés parmi les pertes, 83 (32 %), et non 86 relances sans retombée.
  - A2 (facultatif, non fait) : distance du contre et contres ballon en main calculés hors script depuis le JSON local ; à ajouter au résumé du relevé si le `15e2b` en a besoin.
  - A3 (facultatif, corrigé) : 7,7 sorties de but longues par match venait de la série de 50 matchs du `15e1` ; 7,48 sur 100 matchs, identique au relevé.
  - QC, remarques non bloquantes : branchement sur `match._record_decision` (privé, comme au `44`) ; cause « contré au départ » ajoutée après la série (`--relire`, données inchangées) ; fins de ligne et JSON non vérifiés.
