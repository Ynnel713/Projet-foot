# 03c: Pressing : on dispute le ballon, par vagues plus courtes

**Status:** livré (31/12/2026), validé expert + QC

**Origine :** propriétaire, 31/12/2026 (DEC-375, DEC-376) : « Les chantiers prioritairez selon moi sont le pressing et le jeu latéral qui est quasi inexistant pour le moment » ; « Garder, pressing juste après ».

**Ce que voit le spectateur :** le défenseur qui arrive sur le porteur tente vraiment de lui prendre le ballon ; l'équipe sort presser par vagues plus courtes, 3 s au lieu de 5, puis se replace.

**Classification :** systémique. **Critère d'arrêt :** tacles sous 7 par match ; grappes au-dessus de 21 % ; buts hors de 2,3 à 3,3 ; milieux ou buteurs reconnus moins de 85 % sur un match ; attribut à l'envers.

**Dettes portées :** D-157 (à clore), D-37 (temps en pressing d'équipe), D-77 ; D-143 mesurée avant et après. Restent ouvertes, non traitées ici : D-22 (départs au même pas), D-36, D-82.

## Test de légitimité

(a) Types : `defense.TRIGGER_S` (durée fixe, constante de réglage déjà nommée en D-19a), `duel._ATTEMPT_BASELINE` et `_ATTEMPT_AMPLITUDE` (paramètres de loi, recalés). Aucune constante nouvelle. (b) Aucune séquence écrite. Le taux de tentative est recalé sur un volume par minute de jeu (35 tacles en 90 min, cible du `11s` et du propriétaire) : c'est sa définition depuis le `v2-socle/06`, rien n'est ajouté après coup. (c) Attributs : Aggression règle toujours les tentatives, même écart entre notes extrêmes ; Tackling l'issue ; Teamwork qui suit le pressing. (d) Suppression : au taux d'avant, 3 tacles par match ; à 5 s, l'équipe presse presque la moitié du temps.

## Ce que disent les vrais matchs (20 matchs SkillCorner, `mesures/03c-reel.log`)

- Un adversaire sort sur le receveur : passe vers l'avant 88 %, de côté 70 %, en retrait 59 %. Engagement de 1,5 à 2 s.
- Adversaire à moins de 1,5 m du porteur : 2,8 % du temps, contre 14 % au moteur. 80 % de ce contact venait du pressing d'équipe (`mesures/03c-contact.log` : 0,42 + 0,28 + 0,10), actif 47 % du temps (4 matchs, `mesures/contact_moteur.py` ; compté pour l'équipe qui défend).

## Essais (48 matchs chacun, `mesures/03c-essais.log`)

- Faire sortir le défenseur plus souvent : tacles presque inchangés, grappes un peu plus fortes : écarté.
- Tentatives x 2, 3, 5 : tacles 5,4, 8,9, 14,5 (3,0 au départ), grappes et buts inchangés. Le taux du `11s` était calé sur des défenseurs collés au porteur ; le `03a` les a écartés.
- Pressing d'équipe de 3 s au lieu de 5 : grappes 19,9 → 16,9 % ; de 2 s : 14,9 %, buts 2,1 (48 matchs, écart non établi) : 3 s retenu par prudence sur les buts, choix provisoire.
- Lancé sur la passe vers l'avant au lieu du retrait : 16,0 contre 16,9 % de grappes à 3 s. Codé, puis comparé seul sur 192 mêmes matchs (demande de l'expert) : grappes − 0,2 ± 0,4 point, tacles − 0,2 ± 0,5, tirs + 0,2 ± 0,6, buts 2,20 contre 2,36. Aucun gain prouvé : retiré.
- Tentatives x 4 : tacles 10,1, fautes 7,1 : x 3,5 retenu.

## Contenu

1. `duel._ATTEMPT_BASELINE` 0,047 → 0,165, `_ATTEMPT_AMPLITUDE` 0,033 → 0,115.
2. `defense.TRIGGER_S` 5 → 3 s, contre-pressing compris.

## Première série `f32` (variante avec pressing sur la passe vers l'avant) : attendus et puissance, écrits avant lecture (31/12/2026)

- **Match d'ensemble**, 200 matchs : buts attendus 2,5 à ± 0,23, refus hors de 2,3 à 3,3 au point ; tacles attendus 9 à ± 0,6 (visé 9,3) ; fautes attendues 6,3 à ± 0,5 (visé 5,9).
- **Grappes**, 96 matchs : attendu 17 % à ± 1,2 (21,2 au `03a`, 7,5 au réel).
- **Reconnaissance**, 36 matchs par joueur : erreur type 5,4 points sur un écart ; refus si milieux ou buteurs sous 85 %.
- **Montée des partenaires** (D-143), 36 matchs avant et 36 après, mêmes graines : lecture, sans vote.

La version livrée, sans cette variante, a été rejouée en entier (`f34`), mêmes graines, mêmes attendus.

## Résultat (moteur livré, série `f34` ; `mesures/FC3c-serie.log`, `f34-grappes.log`, `f34-identite.log`, `03c-buts.log`, `03c-montee.log`, `03c-contact.log`)

| | Avant (`03a`) | Livré | Repère |
|---|---|---|---|
| Tacles tentés par match (200) | 3,4 | 9,5 | 9,3 (35 en 90 min) |
| Fautes par match (200) | 3,4 | 6,5 | 5,9 (22 en 90 min) |
| Cinq joueurs ou plus à 8 m du ballon (96) | 21,2 % | 17,3 % | 7,5 % au réel |
| Adversaire le plus proche (96) | 4,4 m | 4,7 m | 7,4 m au réel |
| Passe avec un adversaire à moins de 3 m (96) | 45 % | 39 % | 39 % au réel |
| Adversaire à moins de 1,5 m du porteur (192) | 14 % | 12 % | 2,8 % au réel |
| Temps en pressing d'équipe (4 mêmes matchs) | 47 % | 32 % | inconnu |
| Buts par match (392) | 2,42 | 2,31 | 2,3 à 3,3 |

**Reconnu sur un match** (36 matchs par joueur) : milieux 91 %, buteurs 94 %, ailiers 79 % (95, 94 et 81 % au `03a` ; écarts non établis).

**Contre les attendus écrits** : tacles 9,5 (attendu 9 ± 0,6) ; fautes 6,5 (6,3) ; grappes 17,3 % (17 %) ; **buts 2,27 sur les 200 matchs prévus, sous la borne de 2,3 : critère d'arrêt atteint** (2,28 pour la première version). 192 autres matchs, ajoutés après lecture : 2,36 contre 2,48 avant. En tout 2,31 contre 2,42, écart − 0,10 ± 0,20, non établi. Soumis au propriétaire sur la première version, plus basse (2,24) : gardé.

**Ce qui se dégrade** : buts (D-158) ; centres par équipe 4,59 → 4,23 (100 matchs) ; tirs par équipe 6,28 → 5,80 (100 matchs, à la limite) ; ailiers et milieux un peu moins reconnus, non établi. **Courses rapides** : défenseurs centraux 133,9 → 122,7 m, milieux défensifs 225,2 → 207,8 m (dettes d'excès, donc dans le bon sens).

**Montée des partenaires** (D-143) : excès à 2 s 1,55 → 1,42 m, non établi ; dette gardée.

**Limites** : une seule source réelle ; tacles et fautes réels sont des ordres de grandeur (Premier League, `11s`, `30`) ramenés à la minute ; le porteur reste serré bien plus qu'au réel. Plus de la moitié des tacles debout sont des fautes, comme avant (étape 4).

**Anciens tickets** : non traités ici, renvoyés au `03f` : `L149` (durée des attributions défensives) et `L11` (jouer avant le presseur, tempo du porteur : c'est l'attaque, un lot à lui seul) ; D-22, D-36, D-82 : ouvertes.

## Contrôles

- Tests du comportement : durée de 3 s, taux de tentative en valeur aux notes 11, 62 et 99. Cinq erreurs plantées dans le code, cinq vues.
- Contrôle « 99 contre 11 » de la suite : passé. Une paire nouvelle, Marking avec Pace ou Acceleration (place du marqueur), n'apparaissait qu'avec la variante retirée : non déclarée (contrôle rejoué sans elle sur la version livrée : passé).
- Contrôle complet (32 graines) : au dernier lot de l'étape 3 (DEC-374).

## Réponses du propriétaire (31/12/2026)

- Buts sous le seuil : « Garder le pressing (Recommandé) » : dette, à rattraper au jeu sur les côtés puis à l'étape des duels, frappes et arrêts.
- Marquage et vitesse : « Oui, on garde les deux (Recommandé) ».
- Courses rapides : « Oui, nouveaux repères (Recommandé) », posée sur une baisse de 11 % ; elle est de 8 % dans la version livrée.

## Relecture (31/12/2026)

- **Passage 1**, sur la première version (empreinte 48bc3f6c). Expert : APPROVED_WITH_RESERVATIONS. Contrôle qualité : REFUSÉ, le test du taux de tentative laissait passer une amplitude restée à 0,033 : corrigé, notes 11 et 99 contrôlées en valeur.
- A1 (fond, effet propre du déclencheur non établi) : l'essai demandé a été joué, le déclencheur est retiré ; reste le choix de 3 s, écrit comme non prouvé dans la DEC-379. A2 à A4 (rédaction) : corrigées. A5 : sans objet, la paire n'existe plus. A6, A7 : facultatives, sans objet ou non suivies.
- **Passage 2** (empreinte d7493dce). Contrôle qualité : VALIDÉ. Expert : APPROVED_WITH_RESERVATIONS, deux réserves de rédaction (étiquette de `FC3c-serie.log`, relevé des 80 %), corrigées ; passage 3 : APPROVED ; A3 (facultative) suivie : taux de tacle inscrit au registre.

## Estimation

Prévu 2 à 4 h. Réel : environ 7 h avec les attentes de séries, dont 2 h pour la variante retirée.
