# 09: Attaquants (1) : attaquant de profondeur et pivot

**Chantier :** `v2-styles-joueurs`. **Priorité :** P1. **Catégorie :** comportement.

**Status:** ouvert (05/12/2026, chantier validé par le propriétaire) ; **reporté après la calibration** — décision du propriétaire du 17/12/2026 (DEC-082)

**Catalogue redéfini par le propriétaire le 05/12/2026** (19 styles, qui est le joueur et non une consigne d'équipe, `spec.md`) : ce ticket est mis à jour en conséquence.

**En clair :** l'attaquant très rapide (18/20 en vitesse et accélération) se place sur l'épaule du dernier défenseur et tente plus souvent l'appel dans le dos. Le pivot, grand et costaud, sert de point d'appui : il vient au contact dos au but, et ses partenaires le cherchent davantage sur les ballons longs pour qu'il remise.

**What to build :**
1. Attaquant de profondeur : place sans et avec ballon collée à la ligne du hors-jeu (`bloc.STAY_HIGH_ROLES`) ; volonté de tenter l'appel dans le dos (ticket `v2-collectif/16`, courbe d'Off the Ball) multipliée par un facteur de style **à proposer**. Le respect du hors-jeu reste à Off the Ball (`offside.py`), la vitesse à Pace.
2. Pivot : place avec ballon décrochée (déjà `ROLE_PLACE_WITH_BALL`, − 5 m) ; préférence des partenaires pour le pivot comme cible d'une relance longue en l'air (`v2-collectif/15a`) ; choix de la remise dos au but dans ses options. Le duel aérien reste à la taille, Jumping Reach et Strength (`duel_aerien`).

## Acceptance criteria
- [ ] Deux séries avant/après de 100 matchs, une par style : hors-jeu par match, appels dans le dos, ballons longs gagnés, buts dans le bruit ou écart expliqué
- [ ] Attaquant de profondeur : appels dans le dos par match nettement plus nombreux que les autres styles d'attaquant, à Off the Ball égal (seuil posé au lancement)
- [ ] Pivot : part des relances longues vers lui et duels aériens gagnés, plus élevées que les autres styles d'attaquant
- [ ] Déterminisme, suite complète

## Estimation
Analyse 45 min, développement 1 h 30, tests 30 min, vérifications 30 min. **Total 3 h 15.** Confiance moyenne. Temps machine : trois séries de 100 matchs (≈ 30 min).

**Blocked by :** 02.

## Comments
