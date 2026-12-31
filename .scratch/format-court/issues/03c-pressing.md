# 03c: Pressing : on dispute le ballon, moins longtemps et au bon moment

**Status:** implémenté (31/12/2026) — en attente de /valider-ticket-simulafoot

**Origine :** propriétaire, 31/12/2026 (DEC-375, DEC-376) : « Les chantiers prioritairez selon moi sont le pressing et le jeu latéral qui est quasi inexistant pour le moment » ; « Garder, pressing juste après ».

**Ce que voit le spectateur :** le défenseur qui arrive sur le porteur tente vraiment de lui prendre le ballon ; l'équipe sort presser quand une passe vers l'avant arrive à un joueur gêné, ou quand il reçoit en reculant vers son but, plus sur une passe en retrait sans danger ; elle presse 3 s, puis se replace.

**Classification :** systémique. **Critère d'arrêt :** tacles sous 7 par match ; grappes au-dessus de 21 % ; buts hors de 2,3 à 3,3 ; milieux ou buteurs reconnus moins de 85 % sur un match ; attribut à l'envers.

**Dettes portées :** D-157 (à clore), D-37 (temps en pressing d'équipe), D-77 ; D-143 mesurée avant et après. Restent ouvertes, non traitées ici : D-22 (départs au même pas), D-36, D-82.

## Test de légitimité

(a) Types : `defense.TRIGGER_S` (durée fixe, constante de réglage déjà nommée en D-19a), `duel._ATTEMPT_BASELINE` et `_ATTEMPT_AMPLITUDE` (paramètres de loi, recalés). Aucune constante nouvelle. (b) Aucune séquence écrite. Le taux de tentative est recalé sur un volume par minute de jeu (35 tacles en 90 min, cible du `11s` et du propriétaire) : c'est sa définition depuis le `v2-socle/06`, rien n'est ajouté après coup. (c) Attributs : Aggression règle toujours les tentatives, même écart entre notes extrêmes ; Tackling l'issue ; Teamwork qui suit le pressing. (d) Suppression : au taux d'avant, 3 tacles par match ; à 5 s, l'équipe presse presque la moitié du temps.

## Ce que disent les vrais matchs (20 matchs SkillCorner, `mesures/03c-reel.log`)

- Un adversaire sort sur le receveur : passe vers l'avant 88 %, de côté 70 %, en retrait 59 %. Engagement de 1,5 à 2 s.
- Adversaire à moins de 1,5 m du porteur : 2,8 % du temps, contre 14 % au moteur. 80 % de ce contact venait du pressing d'équipe, actif 47 % du temps (4 matchs, `mesures/contact_moteur.py` ; compté pour l'équipe qui défend).

## Essais (48 matchs chacun, `mesures/03c-essais.log`)

- Faire sortir le défenseur plus souvent : tacles presque inchangés, grappes un peu plus fortes : écarté.
- Tentatives x 2, 3, 5 : tacles 5,4, 8,9, 14,5 (3,0 au départ), grappes et buts inchangés. Le taux du `11s` était calé sur des défenseurs collés au porteur ; le `03a` les a écartés.
- Pressing d'équipe de 3 s au lieu de 5 : grappes 19,9 → 16,9 % ; de 2 s : 14,9 %, mais buts à 2,1 : 3 s retenu.
- Lancé sur la passe vers l'avant au lieu du retrait : grappes 16,0 %, buts 2,54, avec 3 s.
- Tentatives x 4 : tacles 10,1, fautes 7,1 : x 3,5 retenu.

## Contenu

1. `duel._ATTEMPT_BASELINE` 0,047 → 0,165, `_ATTEMPT_AMPLITUDE` 0,033 → 0,115.
2. `defense._watch_triggers` : receveur gêné, et passe de plus de 3 m vers l'avant ou réception en reculant vers son but. L'essai retirait aussi la réception en reculant ; elle est gardée (dos au jeu, le moment où l'on sort), la série finale en juge.
3. `defense.TRIGGER_S` 5 → 3 s, contre-pressing compris.

## Série finale `f32` : attendus et puissance, écrits avant lecture (31/12/2026)

- **Match d'ensemble**, 200 matchs : buts attendus 2,5 à ± 0,23, refus hors de 2,3 à 3,3 au point ; tacles attendus 9 à ± 0,6 (visé 9,3) ; fautes attendues 6,3 à ± 0,5 (visé 5,9).
- **Grappes**, 96 matchs : attendu 17 % à ± 1,2 (21,2 au `03a`, 7,5 au réel).
- **Reconnaissance**, 36 matchs par joueur : erreur type 5,4 points sur un écart ; refus si milieux ou buteurs sous 85 %.
- **Montée des partenaires** (D-143), 36 matchs avant et 36 après, mêmes graines : lecture, sans vote.

## Résultat (moteur livré ; `mesures/FC3c-serie.log`, `f32-grappes.log`, `f32-identite.log`, `03c-buts.log`, `03c-montee.log`)

| | Avant (`03a`) | Livré | Repère |
|---|---|---|---|
| Tacles tentés par match (200) | 3,4 | 9,7 | 9,3 (35 en 90 min) |
| Fautes par match (200) | 3,4 | 6,5 | 5,9 (22 en 90 min) |
| Cinq joueurs ou plus à 8 m du ballon (96) | 21,2 % | 16,9 % | 7,5 % au réel |
| Adversaire le plus proche (96) | 4,4 m | 4,7 m | 7,4 m au réel |
| Passe avec un adversaire à moins de 3 m (96) | 45 % | 38 % | 39 % au réel |
| Adversaire à moins de 1,5 m du porteur (96 à 192) | 14 % | 12 % | 2,8 % au réel |
| Temps en pressing d'équipe (4 mêmes matchs, `03c-contact.log`) | 47 % | 32 % | inconnu |
| Buts par match (392) | 2,42 | 2,24 | 2,3 à 3,3 |

**Reconnu sur un match** (36 matchs par joueur) : milieux 92 %, buteurs 94 %, ailiers 76 % (95, 94 et 81 % au `03a` ; écarts non établis).

**Contre les attendus écrits** : tacles 9,7 (attendu 9 ± 0,6) ; fautes 6,5 (6,3) ; grappes 16,9 % (17 %) ; **buts 2,28 sur les 200 matchs prévus, sous la borne de 2,3 : critère d'arrêt atteint.** 192 autres matchs joués ensuite pour vérifier, avec une variante (ajout décidé après lecture) : 2,20 contre 2,48 avant. En tout 2,24 contre 2,42, écart − 0,18 ± 0,21, non établi mais probable. Soumis au propriétaire, qui garde (ci-dessous). La réception en reculant n'y est pour rien d'établi (2,26 sans elle).

**Ce qui se dégrade** : buts (D-158) ; ailiers un peu moins reconnus, non établi, à relire au `03b`. **Courses rapides** : défenseurs centraux 133,9 → 119,5 m, milieux défensifs 225,2 → 201,4 (dettes d'excès, donc dans le bon sens).

**Montée des partenaires** (D-143) : excès à 2 s 1,55 → 1,38 m, non établi ; dette gardée.

**Limites** : une seule source réelle ; le réel des tacles et fautes est un ordre de grandeur (Premier League, `11s`, `30`) ramené à la minute ; le porteur reste serré bien plus qu'au réel.

**Anciens tickets** : non traités ici, renvoyés au `03f` : `L149` (durée des attributions défensives) et `L11` (jouer avant le presseur, tempo du porteur : c'est l'attaque, un lot à lui seul) ; D-22, D-36, D-82 : ouvertes.

## Contrôles

- Tests du comportement : passe vers l'avant, réception en reculant, receveur gêné ou non, durée de 3 s, taux de tentative et Aggression. Onze erreurs plantées dans le code, onze vues (copies de travail, hors dépôt).
- Tests recalés, aucun retiré : scènes de pressing (la passe donnée vers l'avant au lieu du retrait) ; `test_v2engine_situation` : 4 min au lieu de 2, aucune perte de balle dans les deux premières minutes de cette graine ; scène « ligne de passe » du contrôle « 99 contre 11 » : graine 34 au lieu de 17, où le joueur marque désormais.
- Contrôle « 99 contre 11 » de la suite : deux paires nouvelles, Marking avec Pace et avec Acceleration sur la place du marqueur (un cas, passe adverse en vol : l'arrivée du défenseur déplace le point de réception de 0,7 m, sa place de 0,2 m). Déclarées après accord du propriétaire.
- Contrôle complet (32 graines) : au dernier lot de l'étape 3 (DEC-374).

## Réponses du propriétaire (31/12/2026)

- Buts sous le seuil : « Garder le pressing (Recommandé) » : dette, à rattraper au jeu sur les côtés puis à l'étape des duels, frappes et arrêts.
- Marquage et vitesse : « Oui, on garde les deux (Recommandé) ».
- Courses rapides : « Oui, nouveaux repères (Recommandé) ».

## Estimation

Prévu 2 à 4 h. Réel : environ 4 h avec les attentes de séries.

## Relecture (31/12/2026)

- **Passage 1.** Expert : APPROVED_WITH_RESERVATIONS (empreinte 48bc3f6c). Contrôle qualité : REFUSÉ, le test du taux de tentative laissait passer une amplitude restée à 0,033. Corrigé : notes 11 et 99 contrôlées en valeur ; borne exacte de 3 m testée.
- A2, A3, A4, A5 (rédaction) : corrigées (commentaire du taux, temps en pressing remesuré, cible de D-157, ligne 823 vérifiée sur le cas). A6, A7 : facultatives, non suivies.
