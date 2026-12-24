# L57c: Seconds ballons après un duel aérien (mesure seule d'abord)

**Status:** livré (23/12/2026), validé expert + QC ; clos sans correction, mesure seule, DEC-252

**Origine :** découpage du `L57` (DEC-249). Phase 2, avant la porte 2 (`L54`).

**Blocked by :** `L57b` (le dégagement change les seconds ballons). **Bloque :** porte 2 (`L54`), `L58`, `L80`.

## Hypothèse et mesure (M3 de Fred)

- Constat : second ballon au camp du gagnant du duel 72,0 % [69,6 ; 74,4], contre 45,0 % [42,6 ; 47,4] au réel ; personne du camp perdant à 5 m de la retombée dans 39,3 % des cas.
- Hypothèse actionnable : un joueur du camp perdant, parti au duel après son délai de réaction, serait arrivé avant celui qui touche le ballon.
- Lecture, écrite avant : 30 % ou plus de cas « arrivables » : placement recevable, modèle à concevoir (niveau 3) ; 15 % ou moins : dette avec D-75, lue à la porte 2 ; entre les deux : propriétaire.
- Issue par geste (remise, dégagement, contrôle) contre le réel (50 % après une passe, 48 % après un dégagement).

- **Réserve A1 du `L57a`** (acceptée par le propriétaire le 23/12/2026 : « Accepter A1 (Recommandé) ») : têtes jouées par un joueur seul, à la place d'un ballon qu'il ne pouvait pas laisser descendre ; premier toucher suivant, à part pour « de son équipe, pas receveur visé », par geste (remise, dégagement, tir). Repère : au moteur du `L55c`, 68 à 92 % de ces ballons allaient ensuite à un partenaire (126 cas en 100 matchs). Lire aussi les résidus de D-78 (non-receveurs, ballon adverse). Seuil de lecture à écrire avant la série.

- **Réserve A1 du `L57b`** (acceptée par le propriétaire le 23/12/2026 : « Accepter A1 (Recommandé) ») : ballons laissés descendre, part reprise et part perdue pour deux familles, à part (`l57b_drops.py`) : joueur lancé plus vite que le ballon (80 cas en 100 matchs, 18,8 % perdus) et ballon très plongeant (396 cas, 5,8 % perdus). Hypothèse et seuil de lecture à écrire avant la série.

## Contrat (écrit le 23/12/2026, avant la série ; Fred niveau 1, DEC-251)

**Série :** 100 matchs, graines 0 à 99, PC, moteur de `a3bf67b5` (celui du `L57b`). Essais de la sonde sur les graines 200 et suivantes seulement. Le banc `L57b-apres2-100.json` ne garde pas d'empreintes : neutralité de la sonde vérifiée par 18 matchs rejoués sans sonde (empreintes) et par les buts de chaque match contre ce banc (100 sur 100). Sinon, rien n'est lu. Aucun fichier de `v2engine/` modifié.

**Partie 1, second ballon après un duel aérien.**

- **Définitions (celles du `L57`) :** duel résolu à t0 ; second ballon = premier autre joueur qui touche, à t1 ; P = place de ce joueur. Jeu courant : arrêts exclus et comptés. Duels gagnés sans geste possible (DEC-250) exclus et comptés.
- **Cas jugés :** second ballon touché d'abord par le camp gagnant.
- **« Arrivable » :** joueur de champ du camp perdant, sauf le perdant du duel. Il garde son élan pendant son délai de réaction (`anticipation.reaction_delay_s`), puis court droit (`movement.time_to_reach_s`, place et vitesse à t0). Arrivable s'il a P à son rayon de contact (`match.CONTROL_RADIUS_M`) à t1 au plus tard. Borne haute : il connaît P dès t0.
- **Ce que le critère juge :** la réaction et la course **après** le duel. Il part des places à t0 : un résultat bas n'innocente pas le placement **avant** le duel.
- **Comparaison :** même critère pour le camp gagnant, sans le gagnant du duel ni le toucheur (G1) ; le toucheur gagnant avec son délai (G2) ; mêmes calculs sur les cas repris par le camp perdant.
- **Validation de la sonde, lue d'abord :** à délai nul, au rayon qu'ils avaient et à un pas (0,1 s) près, 90 % ou plus des vrais toucheurs de champ du camp perdant sont arrivables ; sinon la partie 1 n'est pas lue.

| Camp perdant arrivable | Comparaison | Lecture |
|---|---|---|
| 30 % ou plus | toutes | Réaction ou course après le duel : modèle à concevoir (niveau 3) |
| 15 % ou moins | G1 au-dessus du camp perdant (différence appariée, intervalle au-dessus de 0) | Placement avant le duel : dette nommée ainsi, porte 2 |
| 15 % ou moins | différence non démontrée | Temps trop court pour tous, remise trop sûre à diagnostiquer : dette nommée ainsi, porte 2 |
| Entre les deux, ou intervalle contenant 15 ou 30 | toutes | Propriétaire |

- **Propriétaire aussi si :** remise et dégagement tombent dans des zones opposées ; t1 à ± 0,1 s change la zone ; témoin « toute la trajectoire jouable » à 30 % ou plus quand P donne 15 % ou moins.
- **Puissance :** environ 1 100 cas, ± 3 points.
- **Lectures sans seuil :** issue par geste contre le réel (50 % après une passe, 48 % après un dégagement) ; remise reçue par le joueur visé ; durée jusqu'au second ballon, par issue, moteur et réel (`l57_reel.py`).

**Partie 2, réserve A1 du `L57a`.**

- **Population :** tête d'un joueur seul (ni duel, ni adversaire dessous) parce que le ballon ne pouvait pas descendre à sa poitrine (`match._chest_instant` ne rend rien). Jugée seulement sur le ballon de son équipe, joueur non visé, tirs exclus et comptés ; le reste est descriptif.
- **Hypothèse :** ces têtes perdent un ballon qui allait à un partenaire.
- **Repères :** 68 % est la borne prudente de l'expert (`L57a`, passage 1 : au plus 30 arrêts supposés). Base relue dans `L57-base-100.json` avant la série : ballon de son équipe, joueur non visé, jeu courant, 95,2 % [91,6 ; 98,1] à son équipe (145 cas).
- **Lecture** (premier toucher suivant par son équipe, jeu courant) : borne haute sous 68 % : perte forte, dette nommée. Borne basse à 91,6 % ou plus : réserve close. Entre les deux : perte partielle, chiffrée en points et en ballons par match dans D-78. Moins de 80 cas : pas de lecture. (Zone du milieu ajoutée par Claude : 68 % seul aurait fermé la réserve avec 20 points de perte.)
- **Puissance :** environ 130 cas, ± 8 points.

**Partie 3, réserve A1 du `L57b` et résidus de D-78.**

- **Population :** ballons laissés descendre ; familles de `l57b_drops.py`, non-receveurs et ballon adverse décrits, jamais jugés à part.
- **Hypothèse :** le joueur laisse descendre un ballon qu'un adversaire peut jouer avant la poitrine, et le moteur pouvait le savoir : `match._opponent_instant` avant `match._chest_instant`, au moment du choix (« prévisible »).
- **Classement des ballons perdus à l'adversaire, dans cet ordre :** aucun geste possible (hors jugement) ; prévisible ; ballon hors de sa portée à l'instant prévu pour la poitrine ; autre.
- **Lecture :** cause établie si 50 % ou plus des ballons perdus étaient prévisibles **et** si l'écart avec les ballons non perdus a son intervalle au-dessus de 0 : correctif décrit dans D-78, soumis au propriétaire. 25 % ou moins : cause ailleurs, D-78 lue à la porte 2. Le reste : non tranché, D-78 lue à la porte 2. Moins de 30 perdus : pas de lecture.
- **Utilité d'un correctif, rapportée :** part perdue quand c'était prévisible, contre part perdue après une tête jouée seul (partie 2).
- **Puissance :** environ 40 cas perdus, ± 16 points.

**Intervalles :** 95 %, tirage par match (1 000 tirages). **Après la lecture :** ni seconde définition, ni rejeu ; toute clôture en dette et tout correctif sont soumis au propriétaire (niveau 3).

**Classification :** mesure seule ; tout correctif serait systémique. **Critère d'arrêt :** une série.

## Résultats (100 matchs, graines 0 à 99, PC, 18 processus ; `L57c-lecture.log`)

**Contrôles, lus d'abord :** 18 matchs rejoués sans sonde, empreintes 18 sur 18 (`L57c-empreintes.log`) ; buts identiques au banc 100 sur 100 (duels aériens et tirs, penaltys compris, aussi) ; validation de la sonde à délai nul 100 % (399 cas ; seuil 90 %).

**Partie 1 : au propriétaire** (entre les deux seuils, et remise et dégagement dans des zones opposées).

| Second ballon après un duel, jeu courant (1 421 cas) | Moteur | Réel (60 matchs) |
|---|---|---|
| Au gagnant du duel | 71,1 % [68,8 ; 73,5] | 45,0 % [42,6 ; 47,4] |
| après une remise | 89,5 % [87,6 ; 91,4] (963) | 49,6 % [46,7 ; 52,2] (1 618) |
| après un dégagement | 35,8 % [31,6 ; 40,3] (399) | 47,6 % [41,4 ; 53,8] (355) |
| Durée médiane, au gagnant | 1,3 s | 1,6 s |
| Touché en 0,2 s ou moins, au gagnant | 14,3 % | 0,7 % |

| Second ballon repris par le gagnant | Camp perdant arrivable | Camp gagnant, hors toucheur (G1) | G1 - perdant (points) |
|---|---|---|---|
| Tous (1 011) | **18,6 % [16,3 ; 20,7]** | 15,2 % | - 3,4 [- 5,5 ; - 1,3] |
| Remise (862) | 9,5 % [7,2 ; 11,7] | 7,3 % | - 2,2 [- 4,1 ; - 0,2] |
| Dégagement (143) | 70,6 % [63,8 ; 77,3] | 60,1 % | - 10,5 [- 17,9 ; - 3,2] |

- **L'excès est porté par les remises de la tête ; aucun défaut de placement n'est démontré.** Après une remise, un adversaire qui réagirait n'arriverait à temps qu'une fois sur dix. Le camp perdant est arrivable un peu plus souvent que le camp gagnant hors toucheur.
- **Après un dégagement,** l'équipe qui dégage récupère moins souvent qu'au réel : pas d'excès à corriger, malgré 70,6 % d'arrivables.
- Témoins : t1 à - 0,1 s, 16,9 % ; à + 0,1 s, 20,6 % ; toute la trajectoire, 18,7 % : même zone. Toucheur gagnant avec son délai de réaction (G2) : 72,7 %, donc plus d'un sur quatre arrive plus tôt que son délai ne le permettrait. Toucheurs du camp perdant avec leur délai : 56,1 %.
- **Distances au lieu du second ballon, au moment du duel** (repris par le gagnant, les deux joueurs du duel exclus) : joueur le plus proche du camp gagnant, toucheur compris, 4,97 m [4,70 ; 5,22] ; du camp perdant, 8,96 m [8,64 ; 9,28]. Indice de placement, pas une preuve : ce lieu est choisi parce qu'un partenaire du gagnant y était (réserve A1 de l'expert).
- **G1 défavorise le camp gagnant par construction :** deux joueurs retirés, dont le toucheur, contre un au camp perdant. Les - 3,4 points n'innocentent donc pas le placement.
- Symétrie, repris par le perdant : camp gagnant arrivable 39,5 %, camp perdant hors toucheur 37,8 %.
- Remise touchée d'abord par le joueur visé : 85,5 % [83,3 ; 87,7].
- **Complément descriptif, lu après coup, sans verdict** (`L57c-remises.log`) : à toute longueur jusqu'à 25 m, la remise est plus sûre qu'au réel (au-delà, 8 cas seulement ; 5 à 10 m, 93,4 % contre 60,5 % ; 10 à 15 m, 87,7 % contre 53,8 % ; 15 à 25 m, 85,4 % contre 42,8 %) ; la longueur n'explique pas l'écart. 17,3 % des remises sont touchées à moins de 2 m du gagnant (réel 2,1 %).

**Partie 2 : perte partielle.** Ballon de son équipe, joueur non visé, tête à la place de la descente : 76,9 % [70,5 ; 82,6] à son équipe ensuite (169 cas), contre 95,2 % à la base : - 18 points, environ 0,3 ballon par match. Remise 93,3 % (120), dégagement 36,7 % (49) : la perte vient des dégagements. 181 têtes, 12 exclues : 12 arrêts de jeu, dont les 4 tirs.

**Partie 3 : pas de lecture** (29 ballons perdus par choix, minimum 30). Descriptif, sans verdict :

- laissés descendre 4,49 par match ; perdus à l'adversaire 37 en 100 matchs, dont 8 sans geste possible (hors jugement) ;
- prévisibles : 55,2 % [39,3 ; 71,4] des perdus, 14,5 % des autres, écart + 40,7 points [+ 21,8 ; + 58,2] ;
- utilité faible d'un correctif : quand c'était prévisible, 21,3 % de perdus (75 cas), contre 16,7 % après une tête jouée seul ;
- joueur lancé plus vite que le ballon : 72 cas, 16 perdus (22,2 %), un seul prévisible ; ballon très plongeant : 331 cas, 18 perdus (5,4 %), dont 13 prévisibles ;
- repris par le joueur : receveur visé 92,8 %, de son équipe non visé 75,5 %, ballon adverse 79,6 %.

**Témoins (règle 4) :** moteur inchangé ; buts 5,41 par match.
**Incidents :** premier lancement arrêté avant tout match (mauvais dossier) ; script de lecture corrigé deux fois après la série, sans toucher aux définitions : cas « aucun geste possible » sans instant de poitrine (arrêt du script), et penaltys oubliés dans la comparaison des tirs au banc (contrôle ajouté, hors contrat).

## Conclusion

- **Clos sans correction** (DEC-252, propriétaire, 23/12/2026). Aucun modèle de placement ni de poursuite.
- **D-81, nouvelle dette** (« Avec le L56 (Recommandé) ») : remise de la tête presque toujours réussie après un duel aérien ; cause non établie (précision, choix de la cible, ou adversaires trop loin des cibles avant le duel) ; porteur `L56`, relue à la porte 2.
- **D-78 gardée ouverte** (« Garder en dette (Recommandé) ») : perte partielle de la partie 2 ; partie 3 sans lecture.
- **D-80 complétée :** ballon dégagé moins repris qu'au réel. Le résultat « 30 % ou plus » du dégagement se lirait « réaction ou course » ; pas de correctif, il creuserait cet écart.
- **Limites :** joueurs supposés connaître le lieu du second ballon dès le duel, mais « borne haute » en ce sens seulement : le critère impose le délai de réaction et le rayon ordinaire (0,41 m), alors que le moteur fait partir le chasseur sans délai et donne 1 m au receveur et au lecteur de la passe ; 56,1 % seulement des vrais toucheurs du camp perdant sont arrivables avec leur délai, donc 9,5 % et 18,6 % ne sont pas un maximum ; placement avant le duel non innocenté ; base de la partie 2 non appariée (moteur du `L55c`) ; « passe » de StatsBomb plus large que la remise du moteur ; rien n'a été vérifié à l'écran.

## Décisions de Fred

- **Niveau 1 (DEC-251), avant la série :** cinq corrections du contrat, toutes appliquées. Écart : empreintes du banc absentes, remplacées par 18 matchs rejoués et les buts des 100 matchs.
- **Niveau 3 (DEC-252), après la série :** clôture, porteur et hypothèse de D-81 ; tranché par le propriétaire.
- **Ajout de Claude, à relire par l'expert :** zone intermédiaire de la partie 2 (68 % à 91,6 %), écrite avant la série.

## Tests

- 4 tests nouveaux (`tests/test_l57c_sonde.py`) : critère « arrivable » contre le temps d'arrivée du moteur, élan avant la réaction, joueur déjà sur place, effet du délai.
- Suite complète (PC, 23/12/2026, 18 processus, 7 min 40) : 4 702 passés, 5 ignorés, 0 échec (`L57c-suite.txt`) ; 4 698 au `L57b`, + 4.
- Aucun fichier de `v2engine/` modifié : pas de batterie ni de garde à rejouer.

## Estimation

1 h 15, confiance moyenne. Machine à part : environ 15 min.

**Réel : environ 50 min** (- 33 %), estimé sur l'horloge, machine déduite ; écart : sondes du `L57` et du `L57b` réutilisées. Machine : série et contrôle 17 min, suite 8 min.

## Comments

- 23/12/2026, passage 1 : expert `APPROVED_WITH_RESERVATIONS` ; contrôle qualité `REFUSÉ`.
  - A1 (FOND) : placement avant le duel absent des causes de D-81, distances non rapportées, biais de G1. **Acceptée par le propriétaire le 23/12/2026 : « Accepter A1 (Recommandé) »** ; ajoutée aux résultats, à D-81, à DEC-252 et à la fiche `L56`.
  - A2 (RÉDACTION) : « borne haute » précisée dans les limites. A3 (facultatif) : « jusqu'à 25 m », au ticket et dans D-81.
  - Contrôle qualité : exclusions de la partie 2 comptées deux fois, corrigées (12 en tout) ; 14,3 % absent des relevés, maintenant imprimé par `l57c_lecture.py` (`L57c-lecture.log` régénéré, mêmes chiffres) ; remarques non bloquantes traitées. Aucun verdict de mesure changé.
- 23/12/2026, passage 2 : expert `APPROVED_WITH_RESERVATIONS` (seule A1, déjà acceptée par le propriétaire ; A4, facultatif, « tous gestes » dans D-81, corrigé) ; contrôle qualité `VALIDÉ` ; clôture `VALIDÉ`.
