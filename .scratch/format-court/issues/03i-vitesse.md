# 03i: Le match défile un peu plus vite

**Status:** en cours (31/12/2026)

**Origine :** propriétaire, 31/12/2026, après un match vu à l'écran : « Accélére encore un peu le jeu de 10% ».

**Ce que voit le spectateur :** à vitesse normale, tout le match, joueurs et ballon ensemble, défile à 1,2 fois la réalité au lieu de 1,1. Les périodes durent toujours 12 minutes à l'écran : on voit 9 % de jeu en plus. Personne ne court plus vite que ses attributs ; les ralentis ne changent pas.

**Classification :** réglage de présentation, avec un effet mécanique sur les volumes par match. **Critère d'arrêt :** un volume par minute de jeu (buts, tirs, tacles, fautes) hors de sa bande de bruit contre le `03c` ; énergie finale des avant-centres hors de 0,60 à 0,65 ; retour du propriétaire (« ça fait arcade »).

## Test de légitimité

(a) Types : `horloge.PLAYBACK_SPEED`, produit (propriétaire) ; `movement.EFFORT_SCALE`, paramètre de loi, déduit : 3 × 26,4 / 28,8 = 2,75, pour que la fatigue suive toujours le chrono (« Oui, comme sur 90 min »). (b) Aucun volume visé : les volumes par match montent de 9 % parce qu'on joue 9 % de plus. (c) Attributs : aucun touché. (d) Sans l'ajustement de l'effort, les joueurs finiraient plus fatigués qu'avant.

## Contenu

1. `horloge.PLAYBACK_SPEED` 1,1 → 1,2 ; `useMatchPlayback.PLAYBACK_SPEED` de même (un test compare les deux). Le match simulé passe de 26,4 à 28,8 minutes.
2. `movement.EFFORT_SCALE` 3 → 2,75.
3. Durée par défaut des outils de mesure : 26,4 → 28,8 minutes.

## Série `f35` : attendus écrits avant lecture (31/12/2026)

200 matchs, mêmes graines que `f34`, et 192 autres, GitHub. Par match : + 9 % : buts 2,31 → 2,5 (± 0,16 sur 392 matchs) ; tacles 9,5 → 10,3 ; fautes 6,5 → 7,1 ; tirs par équipe 5,9 → 6,4. Par minute : inchangé. Grappes 17 % ± 1. Une hausse de 0,2 but est vue environ une fois sur deux seulement : l'absence d'écart établi ne prouvera rien.
