# L56b: Tête du gardien hors de sa surface

**Status:** à faire

**Origine :** découpage du `L56` au lancement (DEC-317, 28/12/2026), phase 3. Reprend le `v2-realisme/15c1b` ; porte la lecture réelle de D-81 et la réaffectation de D-78. Délégation DEC-312.

**Blocked by :** rien (`L56a` clos sans code gardé le 28/12/2026, DEC-318). **Bloque :** `L106`.

**À l'écran :** un gardien sorti de sa surface qui prend un ballon de la tête joue comme un joueur de champ (surtout dégager) ; aujourd'hui il amortit le ballon. Un attaquant qui touche le ballon le premier peut être gêné par lui ; aujourd'hui, le duel ne s'ouvre que si le gardien touche le premier.

**Classification :** local (cause : le jeu de tête lit le poste, pas le droit de jouer à la main). **Critère d'arrêt :** B1 à B3 ; un critère manqué : arrêt, sans retouche.

## Loi (DEC-317)

Hors de sa surface, le gardien est un joueur de champ (loi 12) : le test du poste devient « joue à la main » (`uses_hands`) aux cinq endroits du jeu de tête, trois dans `match.py`, deux dans `duel_aerien.py`. Dans sa surface, rien ne change (`L58`). Note de Heading : aucun gardien n'en a (0 sur 52 en Ligue 1) ; le moteur donne 60 (`attributes.py`), alors que les joueurs de champ sont à 61,3 en moyenne : simplification déclarée, sans doute flatteuse pour le gardien, jamais déduite de Jumping Reach ni d'Aerial Reach (DEC-318).

**Point C, codé d'abord (DEC-318)** : plancher à 0 sous la racine de `possession.header_clearance_launch` (dégagement de la tête) ; un écart de longueur extrême la rendrait impossible à calculer. Test au tirage extrême, empreintes identiques à `e4d0bf4948f0d48e`, puis la loi du gardien.

## Critères (écrits avant le code)

| N° | Critère | Attendu |
|---|---|---|
| B1 | Matchs sans gardien concerné : empreintes identiques à celles du moteur `e4d0bf4948f0d48e` (DEC-318) | 100 % |
| B2 | Scène, 400 tirages. Hors surface : aucun amorti de la tête, duel ouvert avec un attaquant à 1 m ou moins. Dans la surface : inchangé | 0 écart |
| B3 | 300 matchs : batterie et gardes comme A7 du `L56a` | tenu |

Compter d'abord les cas sur la série d'avant (`mesures/l56_sonde.py`). **Un cas** : un ballon touché de la tête par un gardien sorti, ou un duel de la tête où il était à portée (à hauteur ou dessous). Moins de 10 en 300 matchs : la scène juge le comportement, la série la seule neutralité. 10 ou plus : la série rapporte aussi, avant et après, les gestes du gardien sorti et les duels ouverts, sans verdict (trop peu pour un seuil).

Pour B1, un match est « concerné » si l'un des **cinq** endroits changés a vu un gardien sorti : la sonde d'après relève aussi les deux lectures de l'anticipation (`match._opponent_instant`, `match._head_instant`), que celle d'avant ne compte pas.

## Contrat de la série (écrit avant l'envoi, 28/12/2026)

- **Matchs :** 300 par moteur, graines 7 200 à 7 499, GitHub ; ancien moteur `e4d0bf4948f0d48e` (révision `b292fe76`), nouveau = loi et point C. Batterie, effet écran et gardes : 100 matchs par moteur, graines 0 à 99 (`l100a1_trois_releves.py`). Égalité : 4 matchs déjà joués ici.
- **Sonde :** `mesures/l56b_sonde.py` (reprend `l56_sonde.py`, déjà validée ; ajoute les deux lectures de l'anticipation et la suite de chaque ballon touché de la tête par le gardien). Contrôle en scène, 200 graines par cas, flux et ballon identiques avec et sans relevé (`L56b-sonde-controle.log`).
- **B1** se lit sur le relevé du nouveau moteur : tant qu'aucun des cinq endroits n'a vu de gardien sorti, les deux matchs sont le même ; le premier écart ne peut donc naître que là où le relevé le compte. Contrôle croisé avec le relevé de l'ancien moteur.
- **B2** est jugé avant la série, par test : 400 graines, gardien sorti et joueur de champ de mêmes notes, seuls puis disputés, mêmes ballons et mêmes gestes ; dans la surface, aucune tête.
- **B3 :** 12 lignes de la batterie et gardes des dettes, dans leur bande ; une alerte est rejouée sur les graines 100 à 199. Tirs, buts, face-à-face : témoins (règle 4).
- **Rapportés sans verdict** (15 ballons touchés à la base, 10 au moins) : suites de ces ballons et duels où le gardien est engagé, avant et après.
- **Si négatif** (B1 ou B3 manqué) : arrêt, retour à Fred, aucune retouche. **Si ambigu** (alerte non confirmée au rejeu) : rapportée, ticket livrable.
- **Faute du gardien en l'air :** traité en joueur de champ hors de sa surface, il peut être le fautif d'un duel de la tête, avec la loi des autres joueurs ; aucune règle neuve. La faute dans sa surface reste une question posée à part au propriétaire (`21c7`).

## D-81, étape réelle (faite le 28/12/2026, avant le code)

- **Règle écrite avant la lecture** (Fred) : passes de la tête en jeu courant, 377 matchs StatsBomb ; réussite = premier toucher suivant par son équipe ; tranches 5-10, 10-15, 15-25 m, pondérées par les longueurs des disputées ; D = non disputées − disputées. Positive si D ≥ 20 points et borne basse > 10 ; négative si D ≤ 10 et borne haute < 20 ; sinon ambiguë, sans autre découpage.
- **Résultat : ambiguë.** 63,7 % contre 51,5 %, D = + 12,2 points [+ 10,8 ; + 13,6] (`mesures/L56-d81-reel.log`). Le duel gêne donc un peu, bien moins que les 40 points d'écart du moteur. Dette inchangée, porteur `L58` (porte 4), aucun correctif, aucun ticket.
- **À savoir :** le premier passage du script ne trouvait aucune tête disputée (partie du corps vide dans StatsBomb pour ces passes) ; le filtre a été corrigé après que les parts des non disputées s'étaient affichées. Règle et seuils n'ont pas bougé.

**D-78** : non traitée ici, porteur `L58`, rendez-vous porte 4.

## Estimation

Analyse 25 min, développement 20 min, tests 30 min, intégration et vérifications 30 min : **1 h 45**. Confiance : élevée. Machine à part : suite 25 min, série environ 35 min sur GitHub.

## Comments
