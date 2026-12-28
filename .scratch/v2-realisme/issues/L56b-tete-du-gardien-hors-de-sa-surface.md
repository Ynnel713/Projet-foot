# L56b: Tête du gardien hors de sa surface

**Status:** livré (28/12/2026), validé expert + QC

**Origine :** découpage du `L56` au lancement (DEC-317, 28/12/2026), phase 3. Reprend le `v2-realisme/15c1b` ; porte la lecture réelle de D-81 et la réaffectation de D-78. Délégation DEC-312.

**Blocked by :** rien (`L56a` clos sans code gardé le 28/12/2026, DEC-318). **Bloque :** `L106`.

**À l'écran :** un gardien sorti de sa surface qui prend un ballon de la tête joue comme un joueur de champ (dans la série, surtout des passes : 10 sur 15) ; avant ce ticket, il amortit le ballon. Un attaquant qui touche le ballon le premier peut être gêné par lui ; avant, le duel ne s'ouvre que si le gardien touche le premier.

**Classification :** local (cause : le jeu de tête lit le poste, pas le droit de jouer à la main). **Critère d'arrêt :** B1 à B3 ; un critère manqué : arrêt, sans retouche.

## Loi (DEC-317)

Hors de sa surface, le gardien est un joueur de champ (loi 12) : le test du poste devient « joue à la main » (`uses_hands`) aux cinq endroits du jeu de tête, trois dans `match.py`, deux dans `duel_aerien.py`. Dans sa surface, rien ne change (`L58`). Note de Heading : aucun gardien n'en a (0 sur 52 en Ligue 1) ; le moteur lui donne 60 (`attributes.py`), au-dessus de la moyenne des joueurs de champ, 52,4 (`mesures/L56b-note-heading.log`) : simplification déclarée, flatteuse pour le gardien, jamais déduite de Jumping Reach ni d'Aerial Reach (DEC-318, complétée le 28/12/2026 ; moyenne corrigée après la revue, l'ancien chiffre n'avait pas de relevé).

**Point C, codé d'abord (DEC-318)** : plancher à 0 sous la racine de `possession.header_clearance_launch` (dégagement de la tête) ; un écart de longueur extrême la rendrait impossible à calculer. Test au tirage extrême, empreintes identiques à `e4d0bf4948f0d48e`, puis la loi du gardien.

## Critères (écrits avant le code)

| N° | Critère | Attendu |
|---|---|---|
| B1 | Matchs sans gardien concerné : empreintes identiques à celles du moteur `e4d0bf4948f0d48e` (DEC-318) | 100 % |
| B2 | Scène, 400 tirages. Hors surface : aucun amorti de la tête, duel ouvert avec un attaquant à 1 m ou moins. Dans la surface : inchangé | 0 écart |
| B3 | 100 matchs par moteur, graines 0 à 99 : batterie et gardes comme A7 du `L56a` | tenu |

Compter d'abord les cas sur la série d'avant (`mesures/l56_sonde.py`). **Un cas** : un ballon touché de la tête par un gardien sorti, ou un duel de la tête où il était à portée (à hauteur ou dessous). Moins de 10 en 300 matchs : la scène juge le comportement, la série la seule neutralité. 10 ou plus : la série rapporte aussi, avant et après, les gestes du gardien sorti et les duels ouverts, sans verdict (trop peu pour un seuil).

Pour B1, un match est « concerné » si l'un des **cinq** endroits changés a vu un gardien sorti : la sonde d'après relève aussi les deux lectures de l'anticipation (`match._opponent_instant`, `match._head_instant`), que celle d'avant ne compte pas.

## Contrat de la série (écrit avant l'envoi, 28/12/2026)

- **Matchs :** 300 par moteur, graines 7 200 à 7 499, GitHub ; ancien moteur `e4d0bf4948f0d48e` (révision `39d73f8a`), nouveau = loi et point C. Batterie, effet écran et gardes : 100 matchs par moteur, graines 0 à 99 (`l100a1_trois_releves.py`). Égalité : les 300 matchs d'avant doivent rendre les empreintes déjà obtenues avec `l56_sonde.py` (`L56a`) ; 4 matchs déjà joués ici avec le nouveau moteur (7 200 à 7 203).
- **Point C seul** : 4 matchs (7 200 à 7 203) identiques à l'ancien moteur, joués ici ; le dégagement de la tête sans tirage extrême est inchangé au bit près (`max(0, x) = x`), le tirage extrême est jugé par test.
- **Sonde :** `mesures/l56b_sonde.py` (reprend `l56_sonde.py`, déjà validée ; ajoute les deux lectures de l'anticipation et la suite de chaque ballon touché de la tête par le gardien). Contrôle en scène, 200 graines par cas, flux et ballon identiques avec et sans relevé (`L56b-sonde-controle.log`).
- **Sonde corrigée après contrôle (28/12/2026, avant l'envoi)** : duels et fautes du gardien gardés par match ; un gardien sorti tout près du premier toucheur compte quelle que soit la hauteur (le moteur tire son saut, l'ancien relevé ne le voyait pas toujours). Vérifié : 30 000 scènes au hasard, 7 093 états différents entre les deux moteurs, 0 non vu par le relevé (`l56b_sonde_hasard.py`).
- **B1** se lit sur le relevé du nouveau moteur : tant qu'aucun des cinq endroits n'a vu de gardien sorti, les deux matchs sont le même ; le premier écart ne peut donc naître que là où le relevé le compte. Contrôle croisé avec le relevé de l'ancien moteur.
- **B2** est jugé avant la série, par test, 400 graines par cas : gardien sorti et joueur de champ de mêmes notes, premiers au ballon (seuls puis disputés) puis seconds au duel, mêmes ballons et mêmes gestes ; dans la surface, ni tête ni duel.
- **B3 :** 12 lignes de la batterie et gardes des dettes, dans leur bande ; une alerte est rejouée sur les graines 100 à 199. Tirs, buts, face-à-face : témoins (règle 4). **Puissance** : environ 5 matchs sur 100 sont touchés ; B3 ne peut voir qu'un accident. Un résultat vert ne prouve pas l'absence d'effet : la loi se juge sur B1 et B2.
- **Rapportés sans verdict** (15 ballons touchés à la base, 10 au moins) : suites de ces ballons et duels où le gardien est engagé, avant et après.
- **Si négatif** (B1 ou B3 manqué) : arrêt, retour à Fred, aucune retouche. **Si ambigu** (alerte non confirmée au rejeu) : rapportée, ticket livrable.
- **Faute du gardien en l'air :** traité en joueur de champ hors de sa surface, il peut être le fautif d'un duel de la tête, avec la loi des autres joueurs ; aucune règle neuve. La faute dans sa surface reste une question posée à part au propriétaire (`21c7`).

## Résultats (28/12/2026)

Série jouée sur GitHub (branche `mesure/L56b`, `df96a41a`). Un lot de 4 matchs (moteur d'après, graines 40 à 43) a été relancé : sa machine s'était bloquée avant de jouer.

| N° | Résultat | Lecture |
|---|---|---|
| Égalité | 300 matchs d'avant : mêmes empreintes que la série du `L56a` ; banc et écran d'avant : mêmes valeurs que `L100c-banc-100.json` et `L100c-ecran-100.json`, qui servent donc d'« avant » (doublons non gardés) | tenu |
| B1 | 240 matchs non concernés, 0 empreinte différente ; contrôle croisé vide. 60 matchs concernés, dont 15 changent : ceux où le gardien touche le ballon de la tête | **tenu** |
| B2 | par test, 400 graines par cas, 0 écart (`tests/test_v2engine_degagement_de_la_tete.py`, `…geste_tete.py`, `…duel_aerien.py`, `…fautes_aeriennes.py`, `…timing_saut.py`) | **tenu** |
| B3 | batterie, 12 lignes vertes, 0 alerte (`L56b-batterie.log`) ; gardes dans la bande (`L56b-gardes.log`) ; écran dans la bande (`L56b-ecran.log`) | **tenu** |

- **Rapporté sans verdict** : 15 ballons touchés de la tête par un gardien sorti en 300 matchs. Avant : 15 amortis. Après : 10 passes, 2 dégagements, 3 ballons laissés descendre. Le relevé écrit le dernier (match 7429) « contrôle, sans geste de la tête » : relu pas à pas, il laisse descendre le ballon et le contrôle plus bas dans le même pas (`L56b-match-7429.log`).
- **Aucun duel ni aucune faute** d'un gardien sorti dans les 300 matchs, avant comme après : ce volet n'est vu qu'en scène.
- **Témoins** (règle 4), graines 0 à 99 : buts 5,91 → 5,94, tirs par équipe 17,43 → 17,45, face-à-face 14,62 → 14,56. B3 reste peu puissant : il exclut un accident, pas un petit effet.
- **Suite complète** (cloud, 20 min 19) : 5 355 passés, 1 échoué, celui de la série courante des gardes, attendu avant la série ; rejoué après mise à jour du registre : passé. Après la revue, un test ajouté et un complété (moteur inchangé) : fichiers touchés rejoués, 5 357 en tout.

## Décisions de Fred

Loi, périmètre et critères : DEC-317 et DEC-318, appliquées sous la délégation du propriétaire du 27/12/2026 (DEC-312).

## D-81, étape réelle (faite le 28/12/2026, avant le code)

- **Règle écrite avant la lecture** (Fred) : passes de la tête en jeu courant, 377 matchs StatsBomb ; réussite = premier toucher suivant par son équipe ; tranches 5-10, 10-15, 15-25 m, pondérées par les longueurs des disputées ; D = non disputées − disputées. Positive si D ≥ 20 points et borne basse > 10 ; négative si D ≤ 10 et borne haute < 20 ; sinon ambiguë, sans autre découpage.
- **Résultat : ambiguë.** 63,7 % contre 51,5 %, D = + 12,2 points [+ 10,8 ; + 13,6] (`mesures/L56-d81-reel.log`). Le duel gêne donc un peu, bien moins que les 40 points d'écart du moteur. Dette inchangée, porteur `L58` (porte 4), aucun correctif, aucun ticket.
- **À savoir :** le premier passage du script ne trouvait aucune tête disputée (partie du corps vide dans StatsBomb pour ces passes) ; le filtre a été corrigé après que les parts des non disputées s'étaient affichées. Règle et seuils n'ont pas bougé.

**D-78** : non traitée ici, porteur `L58`, rendez-vous porte 4.

## Estimation

Analyse 25 min, développement 20 min, tests 30 min, intégration et vérifications 30 min : **1 h 45**. Confiance : élevée. Machine à part : suite 25 min, série environ 35 min sur GitHub.

## Comments

### 28/12/2026 : passage 1

- **Expert** : `APPROVED_WITH_RESERVATIONS`. Réserve A1, RÉDACTION : deux chiffres sans relevé et référence à la DEC-318 inexacte. Corrigée : comptage gardé (`mesures/l56b_note_heading.py`, `L56b-note-heading.log`), moyenne des joueurs de champ 52,4 et non 61,3, DEC-318 complétée. Facultatif A3 fait (carte des attributs). Facultatif A2 (un commentaire et une ligne longue dans `v2engine/`) laissé au prochain ticket qui modifie ces fichiers, sur son conseil : l'empreinte du moteur changerait.
- **Contrôle qualité** : `REFUSÉ`, aucun bug montré. (1) L'assertion « dans sa surface » du joueur resté dessous passait même sans la règle : refaite, avec un témoin joueur de champ. (2) Aucun test d'un gardien dans sa surface entre le rayon de contact et 1 m : ajouté. Chacun des deux échoue quand la règle qu'il garde est retirée.
- **Clôture** : pas demandée à ce passage.
- **À regarder à la porte 3** (expert) : têtes d'un gardien sorti, graines 7207 à 67,2 min et 7315 à 94,1 min. Au `L58`, relire ces passes de la tête avec D-81.

### 28/12/2026 : passage 2

- **Expert** : `APPROVED`, aucune réserve ; A2 reste facultatif, laissé au prochain ticket qui touche ces fichiers.
- **Contrôle qualité** : `VALIDÉ`.
- **Clôture** : `VALIDÉ`. Local : fusion dans `main` possible sur GO du propriétaire, mais ses commits suivent ceux des lots systémiques de la phase 3 sur la branche de travail ; il fusionnera avec eux après la porte 3.
- **Estimation** : 1 h 45 prévues, environ 2 h passées (+ 14 %), hors contrat de la porte 3.
