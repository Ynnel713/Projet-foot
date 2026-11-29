# 15b: Duel aérien : taille, Jumping Reach, Strength au contact

**Chantier :** `v2-realisme` (audit de réalisme du 05/11/2026, `spec.md`). **Priorité :** P2 (le duel aérien dépend de la hauteur atteinte et du contact). **Catégorie :** exécution.

**Constat vérifié :** Jumping Reach, Heading et la taille ne sont lus nulle part dans `v2engine/`.

**What to build:** Entre les joueurs sélectionnés (15a), le duel est gagné selon la hauteur atteinte (taille plus Jumping Reach), le placement au contact (Strength) et l'élan ; jamais 0 ni 100 %.

**Attributs :** Jumping Reach, taille, Strength (contact) ; Bravery au 17b

**Lien avec l'existant :** découpe (validée le 05/11/2026) de `v2-attributs-restants/01` : duel.

**Blocked by:** 15a (Qui attaque la trajectoire aérienne); 11b (Collision asymétrique : Strength).

**Bloque :** 15c, 15f.

**Décisions du propriétaire (28/11/2026, avant le code, « Je valide »)** :
- **Jumping Reach** compte dans le duel par la hauteur atteinte (taille + détente, en mètres), la même grandeur que l'éligibilité ; la note n'est pas relue ; carte corrigée en ce sens.
- **Constantes** :

| Constante | Valeur | Source |
|---|---|---|
| Fenêtre de duel | un adversaire de champ qui peut toucher le ballon dans les 0,15 s après le premier contact | non trouvé (ordre de grandeur d'un saut simultané) |
| Participants | tout joueur de champ adverse dans la fenêtre (pas seulement les retenus du 15a2) ; gardien exclu (Aerial Reach, `v2-attributs-restants/03a`) | conception |
| Hauteur | 0,25 m d'écart (1,95 m contre 1,70 m), le reste égal : 75 % | réel : taille et réussite aérienne corrélées à r = 0,39 seulement (K League, [Kim & Kim](https://www.researchgate.net/publication/385267086_Evaluating_aerial_duel_ability_of_football_players_using_height-adjusted_Elo_rating_model)) ; taux qui monte avec la taille en Premier League ([Tomkins Times](https://tomkinstimes.com/2022/07/tall-teams-short-arse-sides-and-a-weird-summer-of-transfers/), blog) ; pourcentage tête à tête par écart de taille : non trouvé |
| Jumping Reach | découle de la détente validée au 03a (0,35 à 0,75 m) | — |
| Strength | 10 points d'écart : 55 % | non trouvé |
| Élan | vitesse vers le ballon au contact, plafonnée à 7 m/s ; 1 m/s d'écart : 53 % | non trouvé |
| Bornes | 10 % à 90 % | ticket |
| Perdant | il laisse passer ce ballon, qui va au gagnant ; pas de faute aérienne (17b, 21c7) | conception |

Repère indicatif : réussite aérienne moyenne 40 à 50 %, au-delà de 70 % excellente ([HeadingSkills](https://headingskills.com/duels-in-football), sans source citée).
- **Réestimation** à 2 h 50, sans découpage (annoncée et acceptée).

**Status:** livré (29/11/2026), validé expert + QC (réserves A1 et A2 acceptées : « J'accepte A1 et A2, A1 au 15f, A2 au 15c »)

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 20 min |
| Développement | 50 min |
| Tests unitaires et comportementaux | 30 min |
| Intégration et vérifications | 20 min |
| **Total (travail effectif)** | **2 h** |

Confiance : moyenne. Hypothèses : avantage de taille à sourcer (point de vigilance du ticket 01).
**Réestimation du 28/11/2026 (annoncée et acceptée)** : **2 h 50** (analyse 30 min, développement 50 min, tests 30 min, intégration 1 h : série de 50 matchs avant/après et documentation, sous-estimées aux 15a1 et 15a2).
Temps machine, non compté : suite complète (environ 40 min).

## Tests

- **Comportementaux (profils comparés) :** 1,95 m contre 1,70 m, autres notes égales : le grand gagne plus souvent ; Jumping Reach 99 réduit l'écart

## Acceptance criteria

- [x] Constantes produit et chiffres réels (sourcés ou « non trouvé ») validés par le propriétaire avant le code
- [x] Effets mesurés en scène A/B
- [x] Joueur sans taille : taille moyenne du poste
- [x] Rayon des attributs conforme à `docs/CARTE_ATTRIBUTS_V2.md`, sans double comptage ; test de rayon à jour
- [x] Durée réelle relevée, comparée à l'estimation et expliquée si l'écart dépasse 30 % (rapport de clôture et `docs/agents/suivi-estimations.md`)
- [x] Déterminisme à graine fixée : mêmes empreintes sur deux exécutions
- [x] Suite V2 verte ; V1 inchangée ; compte de la suite complète comparé à l'attendu de `CLAUDE.md`

## Comments

**28/11/2026, implémentation.**

*Code* : `duel.aerial_duel_probability(a, b, hauteur_a, hauteur_b, élan_a, élan_b)` : courbe logistique de trois écarts (hauteur atteinte en m, Strength, élan en m/s), bornée à [0,10 ; 0,90], symétrique ; `duel.aerial_momentum_mps` (vitesse vers le point du ballon, 0 à 7 m/s) ; `duel.resolve_aerial_duel` (flux DUEL). `match._wins_aerial_duel`, appelée dans la boucle de contact du ballon en vol (`_step_ball`) pour le premier joueur de champ qui le touche au-dessus de ses pieds (tranche corps ou tête) : `_aerial_rival` cherche l'adversaire de champ qui peut le toucher dans les 0,15 s suivantes (ballon et joueurs prolongés en ligne droite, même plafond `portee.player_ceiling_m`, au-dessus de ses pieds ; le plus tôt arrivé, puis le plus proche, puis le nom). Perdant noté dans `ball.aerial_beaten` : il laisse passer ce ballon jusqu'au premier contact (sol ou joueur) ; le gagnant le touche à son instant (dans le même pas ou au suivant). Hauteurs du duel : plafond de tête (taille + détente), même pour le receveur non contesté qui joue de la poitrine (15a1). Trace : `trace.AerialDuelEvent` (`MatchTrace.aerial_duels`), sans entrée au journal des événements (chaîne des causes du 19b inchangée). Joueur sans taille : médiane du poste (`portee.NEUTRAL_HEIGHT_M`, depuis le 03a). Indicateurs : `duels aériens par match`, `gagnés par le premier arrivé`, `gagnés par le plus haut`, `chance moyenne du plus haut`, `écart de hauteur moyen` (`scripts/v2_indicators.py`, `scripts/measure_v2.py`).

*Rayon* : Strength seule au placement (son rayon : gagner le contact) ; Jumping Reach par la hauteur en mètres, note non relue ; cumul hors registre ajouté à la carte (section « Contextes »). Test de rayon : l'entrée de transition de Jumping Reach, qui pointait le 15b comme second contexte du registre, pointe désormais le `v2-attributs-contextes/08` (le duel n'est pas un contexte du registre).

*Tests* : `tests/test_v2_duel_aerien.py`, 8 tests (9 après la correction A3, voir plus bas). Scènes A/B, 400 tirages (flux DUEL ressemé par essai), ballon qui retombe sur deux adversaires côte à côte : **1,95 m contre 1,70 m, autres notes égales : le grand touche le ballon 76,0 %** (attendu 75 %) ; **le petit à Jumping Reach 99 : 57,5 %** (attendu 60 % : écart de hauteur 0,09 m ; l'estimation « ~55 % » de la proposition supposait 0,20 m de détente gagnée au lieu de 0,159) ; même taille, Strength 99 contre 40 : 78,5 % (attendu 76 %). Repères de la courbe (75 / 55 / 53 %, bornes, symétrie), élan plafonné, duel tracé (perdant battu, chance), déterminisme, pas de duel entre coéquipiers, avec le gardien, au pied, ni seul sous le ballon.

*Série de 50 matchs* (graines 0 à 49, `bench_series 50 --processus 3`) : avant = `62283fc` (worktree), après = ce ticket ; comparaison appariée `15b-comparaison.txt`.

| Indicateur (par match) | Avant | Après |
|---|---|---|
| Duels aériens | — | **8,2** |
| Gagnés par le plus haut (hauteurs différentes) | — | **63,2 %** (chance moyenne du plus haut 66,1 %, écart de hauteur moyen 0,127 m) |
| Gagnés par le premier arrivé | (100 %, implicite) | 56,5 % |
| Réceptions contrôlées de la tête | 9,86 | 8,06 (significatif) |
| Réceptions contrôlées de la poitrine | 4,70 | 6,28 (significatif) |
| Réceptions « centre » | 7,36 | 8,96 (significatif) |
| Passes longues réussies | 61,6 % | 62,7 % (bruit) |
| Buts | 4,74 | 4,36 (bruit) |
| Touches | 11,5 | 11,7 (bruit) |
| Possession, corners, ballons aériens disputés | | dans le bruit |

167 des 2 983 indicateurs (5,6 %) hors de l'intervalle à 95 %, l'ordre du hasard. Écarts expliqués :
- **têtes − 1,8, poitrines + 1,6, « centres » + 1,6** : le premier arrivé ne gagne plus que 56,5 % des duels ; hypothèse, non vérifiée : quand le receveur non contesté (poitrine, 15a1) est devancé d'un rien par un défenseur, il gagne souvent le duel et contrôle de la poitrine au lieu du défenseur de la tête ;
- **passes longues réussies + 1,1 point (bruit)** : cible 45 à 60 % du 15a2 toujours non atteinte (62,7 %) ; hypothèse : le duel rend une partie des ballons que le défenseur gagnait à 100 % en arrivant le premier.

*Constats* (pas de changement ce ticket) :
- 8,2 duels aériens par match : peu, parce que le moteur lance 18,5 ballons aériens par match (pas de centres de jeu, `v2-attributs-restants/01` ; pas de dégagements, 15d ; pas de touches longues, 16f). Repère réel du nombre de duels aériens par match : non vérifié ici.
- La décision du porteur estime encore la retombée d'une relance longue gagnée à 50 % (`LONG_BALL_WON`, ticket `v2-collectif/15a`, « en attendant le duel aérien ») : non relié au duel (hors périmètre), à reprendre au ticket qui révisera le choix court / long.
- Une tête compte toujours comme un contrôle : 15c, 15d.

*Déterminisme* : empreintes complètes (`15b-empreinte.py`, graines 0 et 1) identiques sur deux exécutions : `3a145b6ecae07215`, `206a3c78125c31b1` (`15b-empreintes-1.txt`, `-2.txt`). V1 : aucun fichier touché.

*Suite complète* : **3 683 passés, 0 échoué, 0 ignoré, 14 désélectionnés** (19 min) : 3 675 attendus après le 15a2 + 8 ; après la correction A3 : **3 684 passés**, 0 ignoré, 14 désélectionnés (20 min).

*Durée* : estimée 2 h, réestimée 2 h 50 (annoncée) ; réelle environ 2 h 30 avec la correction A3 (2 h 05 avant), non chronométrée (horloge de la session hors attentes machine) : analyse 30 min (proposition et sources comprises), développement 50 min, tests 30 min, intégration 40 min. − 12 % sur la réestimation (sous 30 %). Temps machine hors total : deux séries de 50 matchs (61 et 58 min), tests V2 (12 min), suite complète (19 min), deux empreintes.

**Points à vérifier à l'écran** : sur une sortie de but longue disputée, le plus grand gagne plus souvent mais pas toujours ; le perdant du duel ne touche pas le ballon (il passe au-dessus de lui).

**28/11/2026, clôture (passage 1)** : expert `APPROVED_WITH_RESERVATIONS` (A1 issue du duel mesurée par le tirage seul ; A2 receveur gagnant joué de la poitrine ; facultatifs A3 test du joueur sans taille, A4 docstrings) ; QC `VALIDÉ`. Pas de clôture journalisée : la liste des fichiers revus comprenait à tort le suivi documentaire (ticket, carte, plan), ce qui interdisait de passer le ticket en livré sans changer l'empreinte.

**Réserves acceptées par le propriétaire (28/11/2026)** : « J'accepte A1 et A2, A1 au 15f, A2 au 15c. »

**28/11/2026, passage 2 de l'expert** (même code, liste des fichiers revus corrigée) : `APPROVED_WITH_RESERVATIONS` ; A1 et A2 inchangées ; **A3 nouvelle** : le perdant redevenait jouable au début du pas où le ballon touche le sol, avant le rebond (liste des battus vidée avant la boucle de contact), donc pouvait toucher le ballon avant le gagnant et rejouer le duel. Décision du propriétaire : « Corrige a3 ».

**29/11/2026, correction A3** : la liste des battus n'est plus vidée au début du pas qui touche le sol ; dans la boucle de contact, un battu est ignoré jusqu'à l'instant du rebond (`contact_s < height.first_contact_s`) ; la liste est vidée après les contacts du pas. Test ajouté (`test_le_battu_laisse_passer_le_ballon_jusqu_au_rebond_du_pas`) : en échec sans la correction (vérifié), vert avec. Série « après 2 » (50 matchs, `15b-apres2`) : **résultats identiques octet pour octet à la série « après »** (hors durée de calcul) : le cas ne se produit pas sur ces 50 matchs ; comparaison `15b-comparaison2.txt` (avant / après 2) identique à `15b-comparaison.txt`, `15b-comparaison-a3.txt` (après / après 2) sans écart. Empreintes (graines 0 et 1) identiques sur deux exécutions et inchangées (`15b-empreintes2-1.txt`, `-2.txt`). Docstring de `_free_to_play` corrigée (`_step_loose_ball`, A5 facultatif du passage 2). Durée : + 25 min de travail (correction, test, documentation), hors total initial ; temps machine : une série, une suite complète.

**29/11/2026, clôture (passage 3)** : expert `APPROVED_WITH_RESERVATIONS` (A3 corrigée ; restent A1 et A2, acceptées par le propriétaire le 28/11/2026 : « J'accepte A1 et A2, A1 au 15f, A2 au 15c » ; facultatifs : test A3 qui ne vérifie pas le vidage de fin de pas, battu exclu de la recherche de rival après le rebond dans le même pas, pas de test propre au joueur sans taille). QC `VALIDÉ` (non bloquant : vidage de fin de pas non atteint après un `return` anticipé, sans conséquence montrée). Clôture journalisée `VALIDÉ`.

**Suites** : A1 au `15f` (indicateur « part des duels suivis du contact du gagnant », révision sous environ 80 %) ; A2 au `15c` (receveur passé en « disputé » dès qu'un rival est trouvé, réception de la tête testée).

