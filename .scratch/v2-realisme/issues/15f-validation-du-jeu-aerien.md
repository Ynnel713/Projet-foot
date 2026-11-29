# 15f: Validation du jeu aérien

**Chantier :** `v2-realisme` (audit de réalisme du 05/11/2026, `spec.md`). **Priorité :** P2 (contrôle global). **Catégorie :** validation.

**Constat vérifié :** aucun indicateur aérien.

**What to build:** Indicateurs : duels aériens par match et par poste, gagnés selon l'écart de taille et de Jumping Reach, têtes cadrées, seconds ballons. Rapport sur 50 matchs.

**Attributs :** aucun

**Blocked by:** 15b (Duel aérien : taille, Jumping Reach, Strength au contact); 15c (Qualité de la tête : Heading); 15d (Dégagement défensif de la tête); 15e (Seconds ballons après un duel aérien).

**Bloque :** rien.

**Repris du 15b (réserve A1 de l'expert, acceptée par le propriétaire le 28/11/2026, « A1 au 15f »)** : `AerialDuelEvent.winner` est le gagnant tiré, pas le joueur qui touche le ballon ; ajouter l'indicateur « part des duels suivis du contact du gagnant » et réviser le modèle (projection en ligne droite sur 0,15 s) si la part tombe sous environ 80 %.

**Repris du 15e (réserves de l'expert, acceptées par délégation du propriétaire le 29/11/2026)** :
- A2 : la zone du second ballon (10 m en deçà du duel, côté passeur) s'applique aussi aux corners et aux centres, où elle tombe dans la surface côté drapeau ; quand `ball.set_piece_cross` est posé, ou pour un centre vers la surface, placer la zone à l'entrée de la surface, dans l'axe du duel, côté opposé au but ; test : scène de corner, zone hors de la surface de réparation.
- A4 : l'indicateur des seconds ballons compte les contrôles strictement après la minute du duel (`duel.minute < r.minute`) : le contrôle du gagnant fait dans le même pas n'est pas compté ; à garder en tête à l'interprétation.
- A1 du passage 2 (15e) : le battu du duel est libéré dès la déviation (`_ground` vide `ball.aerial_beaten` avant `match._deflect_in_duel`) et peut rejouer le ballon dévié au pas suivant ; rétablir les battus dans `_deflect_in_duel` (ils restent oubliés au premier rebond) ; test : duel à 50/50 dévié, aucun toucher du battu avant le premier rebond ; **avant** d'analyser la part gagnant / perdant, séparer dans l'indicateur les duels déviés des autres.
- À mesurer : part des seconds ballons pour l'équipe du gagnant et du perdant (37 / 49 % au 15e avant la correction A1), part récupérée par un joueur envoyé (6 %), direction réelle des retombées.

**Status:** à faire

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 10 min |
| Développement | 30 min |
| Tests unitaires et comportementaux | 20 min |
| Intégration et vérifications | 15 min |
| **Total (travail effectif)** | **1 h 15** |

Confiance : élevée. Hypothèses : lecture de la trace.
Temps machine, non compté : suite complète (environ 40 min) ; mesure 50 matchs.

## Tests

- **Statistiques (séries de matchs) :** 50 matchs : rapport publié

## Acceptance criteria

- [ ] Rapport publié
- [ ] Durée réelle relevée, comparée à l'estimation et expliquée si l'écart dépasse 30 % (rapport de clôture et `docs/agents/suivi-estimations.md`)
- [ ] Déterminisme à graine fixée : mêmes empreintes sur deux exécutions
- [ ] Suite V2 verte ; V1 inchangée ; compte de la suite complète comparé à l'attendu de `CLAUDE.md`
