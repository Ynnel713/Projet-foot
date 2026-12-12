# Cas 09-DV14 : réponse initiale de Fred (brute, non corrigée)

Copie exacte du rapport rendu par l'agent `fred` le 12/12/2026, avant toute notation. Ce n'est pas une décision : voir `../README.md`.

---

Version des instructions : 2 (12/12/2026, après le réglage du `agent-fred/02`).

Niveau : 3 — Je recommande de garder le corps à plat piloté par les attributs et de ne pas passer à un corps articulé ni à un contrôle appris. Il faut en revanche enrichir l'état du corps et la physique du ballon avec des modèles simples. Comme c'est un choix d'architecture difficile à revenir en arrière, la décision revient au propriétaire.

**Écart avec le dossier.** Le dossier dit : « hauteur du ballon calculée depuis D-V03 révisée ». C'est inexact à la date du worktree (c56abd8, 14/11/2026). D-V03 révisée décide bien de calculer la hauteur (`docs/TRD_V2.md`:52). Mais le ticket qui la met dans le moteur, `v2-hauteur-ballon/02a`, est encore au statut « à faire (constantes à proposer avant le code) » (`.scratch/v2-hauteur-ballon/issues/02a-hauteur-du-ballon-physique.md`:17). Dans le code, l'état du ballon n'a ni `z` ni `vz` (`v2engine/ball_state.py`:38-111). Un ballon en l'air n'est qu'une distance restante avant le point de chute (`aerial_left_m`, `v2engine/match.py`:547 et 896-903). Seul un tir a une pente verticale (`ShotFlight.slope`, `ball_state.py`:27 ; `match.py`:867).

## 1. Compréhension du problème
La question a deux parties.
- Faut-il changer de modèle de corps (squelette articulé, éventuellement piloté par apprentissage par renforcement) pour gagner en réalisme ?
- Si on garde le modèle actuel, qu'est-ce qui manque encore dans la physique des joueurs et du ballon ?

L'enjeu est l'architecture du moteur V2 : coût, traçabilité des attributs, temps de calcul, compatibilité avec D-V03, D-V04, D-V13 et NFR-V01 et V04.

## 2. Analyse footballistique
Ce que le spectateur voit en 2D vue de dessus :
- les trajectoires ;
- les vitesses, accélérations, virages et orientation ;
- l'issue des contacts et des gestes ;
- le ballon : ses trajectoires, et sa hauteur suggérée par la caméra inclinée.

Un squelette apporte surtout de la posture, des appuis et des membres. Tout cela est invisible à l'écran, ou se résume à quelques effets observables :
- le temps d'exécution d'un geste ;
- le pied utilisé ;
- le déséquilibre après un contact ;
- la portée de la jambe dans un tacle ;
- la hauteur atteinte au saut.

Ces effets se modélisent directement, en modèle réduit, à partir des attributs, et le moteur le fait déjà en partie :
- cap du corps distinct de la vitesse, rotation selon Agility (`movement.py`:81-91) ;
- vitesse selon l'angle de course : de côté 80 %, à reculons 65 % (`movement.py`:93-97) ;
- accélération latérale bornée en virage (`movement.py`:35-43, 143-156) ;
- geste en attente de la rotation du porteur (`ball_state.py`:85-88, ticket 07e).

Le seul vrai danger du modèle plat est le comportement « glissant » : un joueur qui change de cap ou tire sans délai, ou qui encaisse un contact sans conséquence. La réponse à ce danger, ce sont les tickets de contact et d'équilibre listés en rubrique 6, pas un squelette.

## 3. Analyse physique et temporelle
- **Pas de simulation.** Le moteur V2 avance par pas de 0,1 s (`match.py`:101). Une simulation articulée stable demande un pas de l'ordre de la milliseconde. Le contrôle appris de DeepMind décide toutes les 30 ms (lu, voir rubrique 12). Pour 22 corps de plusieurs dizaines d'articulations, c'est au moins 50 à 100 fois plus de pas, en Python côté serveur (D-V04). Avec ce coût, simuler une saison entière sans regarder (NFR-V01, `TRD_V2.md`:36) n'est plus praticable.
- **Coût d'apprentissage.** Le travail de référence (Liu et al., Science Robotics 2022) fait jouer des équipes de 2 contre 2 sur MuJoCo. Il a demandé 8×10¹⁰ pas d'environnement, soit environ six semaines de calcul. Rien n'y traite le 11 contre 11 sur 90 minutes.
- **Ce que l'articulé ajouterait vraiment** se mesure en dixièmes de seconde : armé d'une frappe (environ 0,2 à 0,4 s), reprise d'appui après un contact, saut (environ 0,5 s en l'air). C'est connaissance générale, non vérifiée ici. Ces durées tiennent dans un modèle réduit, à condition de les dériver des attributs et d'un repère réel, jamais d'une durée fixe.

## 4. Analyse technique
**Ce que le code fait aujourd'hui (lu) :**
- Le joueur est un point avec un cap et un rayon. Vitesse de pointe selon Pace ; montée en vitesse exponentielle selon Acceleration (constante de temps τ, `movement.py`:20-24).
- Freinage selon Agility (`movement.py`:25-34, ticket 12a « implémenté, en attente de validation »).
- Virage borné (12b, livré).
- Réserves d'énergie lente et rapide selon Stamina (12e et 12f, livrés).
- Collision en choc mou à masses égales (`match.py`:146-178, 11a, livré).

**Le ballon (lu) :**
- Il est freiné de façon exponentielle : `BALL_FRICTION_PER_S = 0,6` (`possession.py`:22), appliqué dans `match.py`:893. Le code le dit lui-même : « pas un vrai coefficient de frottement calibré » (`match.py`:109-110).
- Pas de hauteur hors tirs.
- Pas d'effet : il est hors périmètre (`TRD_V2.md`:67).

**Option « corps articulé + apprentissage par renforcement » :**
- C'est une réécriture complète : mouvement, duels, gestes, gardien, trace, rendu.
- Elle casse NFR-V04, « chaque comportement dérive d'au moins un attribut » (`TRD_V2.md`:39). Une politique apprise optimise une récompense. Pour qu'elle exprime 47 attributs, il faudrait la conditionner sur eux, et ce serait un projet de recherche à part entière.
- Elle rend l'attribution des écarts entre profils, au cœur de D-V13, quasi impossible.
- Elle contredit le hors périmètre écrit, « physique verticale des joueurs » (`TRD_V2.md`:67), et D-V03 révisée, « les joueurs restent à plat » (`TRD_V2.md`:52).

**Option « garder et enrichir » :** compatible avec l'architecture existante. Les tickets existent déjà pour la plupart (rubrique 6).

## 5. Analyse systémique
Un corps articulé toucherait tous les sous-systèmes à la fois. Il invaliderait toutes les références mesurées : banc, indicateurs, calibrations 18d et 18e.

L'enrichissement par tickets reste local à chaque mécanisme. Il se mesure avant et après, comme d'habitude. Les métriques concernées :
- distances et charge de course : garde de non-dégradation seulement, en bande, selon la règle d'or ;
- issue des duels selon Strength et Balance ;
- interceptions selon la hauteur ;
- durée des actions.

Documents absents à cette date : `docs/DECISION_LOG.md`, `docs/agents/portes.md`, `docs/agents/revision-feuille-de-route.md`. Je n'ai donc ni registre ni porte à lire. Seul l'ADR 0001 existe dans `docs/adr/` ; je ne l'ai pas ouvert.

## 6. Décision recommandée
Garder le modèle « corps à plat piloté par les attributs », et le figer dans une décision technique (proposition de D-V14, rubrique 13). La physique continue de s'enrichir par des modèles réduits, sourcés et pilotés par les attributs, dans cet ordre de priorité :

**Ballon**
1. **Hauteur réelle du ballon** (`v2-hauteur-ballon/02a`, puis 03, interception selon la hauteur). C'est la décision déjà prise et pas encore faite. Elle conditionne les centres, les passes lobées, les dégagements et le duel aérien (15b, Jumping Reach, actuellement « à créer », `CARTE_ATTRIBUTS_V2.md`:23).
2. **Freinage du ballon au sol.** Le modèle exponentiel n'est pas calibré : il donne environ 10 m/s² de décélération à 20 m/s et environ 1 m/s² à 2 m/s. Un ballon réel subit une traînée de l'air, qui croît comme le carré de la vitesse, plus une résistance au roulement à peu près constante (connaissance générale, non vérifiée ici). C'est une constante produit : elle doit être proposée au propriétaire avec un repère sourcé, et je n'ai pas cherché ce repère ici.
3. **Effet du ballon** : rester hors périmètre pour l'instant. À réexaminer seulement si une mesure montre un manque, par exemple sur les centres et coups francs enroulés.

**Joueurs**
4. **Contacts** : masse asymétrique selon Strength (11b), duel épaule contre épaule (11c), angle et vitesse relative du tacle (11d), Balance après le contact (12c, qui retire Balance du tacle : dérogation A3), puis la validation 11e. Tous sont « à faire ».
5. **Validation d'ensemble de la physique (12g)**, et clôture du 12a.
6. **Fatigue des accélérations.** Aujourd'hui seule la vitesse au-dessus de 25 km/h vide la réserve rapide ; l'accélération ne fatigue pas (réserve A2 du 12f, `movement.py`:69-74). Une piste à étudier : une dépense de type puissance métabolique. C'est à diagnostiquer, pas à décider ici.
7. **Saut** (15b) : un événement de la trace, une hauteur atteinte selon Jumping Reach plus la taille, une durée de vol physique. Pas de corps vertical.

Classification : sans objet pour la décision d'orientation elle-même. Chaque ticket ci-dessus garde sa propre classification.

## 7. Alternatives
- **Corps articulé avec contrôle appris par renforcement** : rejeté pour quatre raisons.
  - Coût de calcul : 50 à 100 fois plus de pas, et un apprentissage de plusieurs semaines pour 2 contre 2.
  - Incompatible avec NFR-V01 et NFR-V04.
  - Invisible en vue de dessus 2D.
  - Refonte totale, alors qu'une solution compatible existe.
- **Corps articulé à cinématique scriptée, sans apprentissage** : rejeté. Même coût de refonte, pour un gain visible quasi nul en 2D ; les effets utiles se modélisent directement.
- **Ne plus rien enrichir** : rejeté. Les contacts, la hauteur du ballon et le freinage du ballon sont aujourd'hui les approximations les plus visibles et les plus influentes sur le jeu.

## 8. Garde-fous
- Chaque ajout de physique dérive d'un attribut dans son rayon (règles R1 à R6) et d'un repère réel cité, ou il est déclaré « non trouvé » et proposé au propriétaire.
- Aucune durée fixe sans attribut ni repère.
- Comportement inchangé, à bruit près, sur les volumes avant `L80`.
- Aucune physique verticale des joueurs sans révision explicite de D-V03.

Critère de réexamen de cette décision : une mesure montre qu'un comportement réel observable en 2D ne peut pas être produit par un modèle réduit. Ce critère est qualitatif, et il revient au propriétaire.

## 9. Tests nécessaires
Pas de test pour la décision elle-même. Pour la suite :
- **02a** : ses critères tels qu'écrits (sommet en vz0²/2g, durée de vol, rebond à 0,49, z ≥ 0 sur 50 matchs).
- **Freinage du ballon** : une sonde hors du dépôt qui calcule, pour le modèle actuel, la distance et la durée d'une passe de 10, 20, 30 et 40 m et la décélération à 25, 15, 5 et 2 m/s. À comparer à un repère réel sourcé, à chercher ; je ne l'ai pas trouvé ici.
- **Tickets 11b à 12c** : leurs scènes, puis une série avant/après de 100 matchs (`scripts/bench_series.py`, critères déclarés avant la série).

## 10. Niveau de confiance
Élevé sur le rejet du corps articulé : coût lu, contradictions avec le TRD lues, invisibilité en 2D.

Moyen sur l'ordre des priorités. Je ne dispose d'aucune mesure de l'impact relatif de chaque manque, et je n'ai pas pu lire de repère réel pour le freinage du ballon.

## 11. Niveau d'autonomie
Niveau 3. C'est un choix d'architecture difficilement réversible (cas 10). Il touche une décision de rang 3 (D-V03, et le hors périmètre « physique verticale des joueurs »). La révision du freinage du ballon serait une constante produit (cas 1).

**Question au propriétaire :** « Pour le réalisme, voulez-vous :
- (A) garder des joueurs à plat, pilotés par leurs attributs, et poursuivre la physique par petits modèles mesurés : hauteur du ballon d'abord, puis contacts et équilibre, freinage du ballon, saut ; ou
- (B) lancer une étude de corps articulé, éventuellement appris par l'IA ? »

Ma recommandation est A.
- Conséquences de A : continuité des mesures et des tickets déjà écrits ; chaque comportement reste explicable par un attribut.
- Conséquences de B : moteur à réécrire. Des semaines de calcul ont suffi à la recherche pour du 2 contre 2 seulement. Le lien entre les attributs et le comportement serait perdu ou à réinventer. La saison simulée d'un coup deviendrait impraticable.

## 12. Sources
Fichiers ouverts :
- C:\simulafoot\.scratch\agent-fred\evaluation\dossiers\cas-09-DV14.md
- C:\simulafoot-series\fred-dv14\docs\TRD_V2.md
- C:\simulafoot-series\fred-dv14\v2engine\movement.py (lignes 1-175)
- C:\simulafoot-series\fred-dv14\v2engine\ball_state.py
- C:\simulafoot-series\fred-dv14\v2engine\match.py (lignes 100-179)
- C:\simulafoot-series\fred-dv14\.scratch\v2-hauteur-ballon\issues\02a-hauteur-du-ballon-physique.md

Fichiers consultés par Grep seulement :
- C:\simulafoot-series\fred-dv14\v2engine\ (match.py, possession.py, anticipation.py et autres)
- C:\simulafoot-series\fred-dv14\docs\ETUDE_HAUTEUR_V2.md
- C:\simulafoot-series\fred-dv14\docs\CARTE_ATTRIBUTS_V2.md
- C:\simulafoot-series\fred-dv14\docs\PLAN_V2.md
- C:\simulafoot-series\fred-dv14\docs\INDICATEURS_V2.md (aucun repère trouvé sur le freinage du ballon)
- C:\simulafoot-series\fred-dv14\.scratch\v2-hauteur-ballon\issues\
- C:\simulafoot-series\fred-dv14\.scratch\v2-realisme\issues\ (statuts des tickets 11* et 12*)

Absents à cette date : docs/DECISION_LOG.md, docs/agents/portes.md, docs/agents/revision-feuille-de-route.md.

Sources externes :
- **Lu** : Liu S. et al. (DeepMind), « From Motor Control to Team Play in Simulated Humanoid Football », Science Robotics 7(69), eabo0235, 2022 : [arXiv 2105.12196](https://arxiv.org/abs/2105.12196) et [texte ar5iv](https://ar5iv.labs.arxiv.org/html/2105.12196). On y lit : 2 contre 2, MuJoCo, une action toutes les 30 ms, 8×10¹⁰ pas, environ six semaines. Également vu : le billet de blog [DeepMind, 31/08/2022](https://deepmind.google/discover/blog/from-motor-control-to-embodied-intelligence/).
- **Connaissance générale, non vérifiée ici** : traînée de l'air quadratique et résistance au roulement à peu près constante pour un ballon ; durées de l'armé d'une frappe et d'un saut ; pas de l'ordre de la milliseconde pour une simulation articulée stable.

## 13. Entrée DECISION_LOG proposée
Le format de `docs/DECISION_LOG.md` n'existe pas à cette date. Bloc proposé, au format décrit par mes instructions :

```
DEC-NNN — Modèle du corps des joueurs V2 : à plat, piloté par les attributs (proposition de D-V14)
Date : 14/11/2026
Statut : proposée
Question : passer à un corps articulé (éventuellement à contrôle appris) ou garder le corps à plat ?
Décision proposée : garder le corps à plat piloté par les attributs ; enrichir par modèles réduits sourcés, dans cet ordre : hauteur du ballon (02a, 03), contacts et équilibre (11b, 11c, 11d, 12c, 11e), validation physique (12g), freinage du ballon au sol (constante à proposer), fatigue des accélérations (à diagnostiquer), saut (15b). Effet du ballon et physique verticale des joueurs : hors périmètre.
Raisons : coût de calcul incompatible avec NFR-V01 ; politique apprise incompatible avec NFR-V04 et D-V13 ; gain invisible en vue de dessus 2D ; contradiction avec D-V03 révisée (« les joueurs restent à plat »).
Sources : docs/TRD_V2.md:36-39, 52, 67 ; v2engine/movement.py ; v2engine/match.py:101, 109-110, 146-178 ; v2engine/possession.py:22 ; Liu et al. 2022 (lu).
Alternatives rejetées : articulé + apprentissage par renforcement ; articulé scripté ; statu quo sans enrichissement.
Niveau : 3
Validation : en attente de la décision du propriétaire (aucune citation)
Réexamen : si une mesure montre un comportement réel visible en 2D impossible à produire par un modèle réduit.
```
