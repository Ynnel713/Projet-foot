# L145: Ballon pris au contact : un seul calcul ? (diagnostic, Q1 du L139b)

**Status:** livré (15/12/2026), validé expert + QC

**Origine :** Q1 du `L139b` (audit des duels), décision du propriétaire du 14/12/2026 : « GO pour Q1 ». Deux calculs pour « le défenseur au contact prend le ballon » : la dépossession en conduite (`decision.dribble_lost`, `lost_carry_outcome`, tickets 04a et 04b) donne le ballon à l'adversaire le plus proche dans 1,5 m avec une probabilité égale à la gêne, sans attribut du défenseur (`decision.py:984-986`) ; le tacle (`duel`) le lui donne sur Tackling contre Strength. Série « après » du `L133` (PC, graines 0 à 99) : 24,25 dépossessions par match contre 8,37 tacles gagnés, soit environ 74 % des ballons pris au contact sans Tackling ni Strength. À l'écran : un défenseur médiocre collé au porteur récupère autant qu'un bon ; un porteur puissant ne protège pas mieux son ballon.

**Avis de Fred (niveau 3 pour l'inscription, 1 pour la mesure) :** la perte elle-même (erreur du porteur sous gêne, Dribbling) est légitime ; le doublon porte sur l'**attribution** du ballon au défenseur, plus le cumul de deux risques dans le même rayon (perte en conduite et taux de tacle). Rejette l'ajout immédiat de Tackling dans la dépossession (correctif sans diagnostic).

**What to build :** sonde hors moteur, sans tirage, empreintes vérifiées identiques sans sonde : (1) vérifier d'abord ce que compte le chiffre de 24,25 dépossessions (A1 de l'expert du `L139b`) ; (2) séparer la perte (porteur) de l'attribution (qui reçoit le ballon) ; (3) par canal (dépossession en conduite, tacle), part des ballons pris au contact selon le Tackling du défenseur le plus proche et la Strength du porteur, tranches extrêmes avec IC à 95 % ; (4) cumul des deux risques dans le rayon de 1,5 m. Conclusion : double modèle confirmé ou non ; si confirmé, proposition au propriétaire (un seul calcul du ballon pris au contact), avis de Fred d'abord.

**Interdit avant ce diagnostic :** ajout d'un attribut dans la dépossession, marge ou seuil sans attribut ni repère ; aucune cible de volume (règle d'or).

**Classification :** diagnostic (mesure seule) ; le correctif éventuel sera classé systémique (deux couches, conduite et duel). **Critère d'arrêt :** à poser au contrat, avant la série ; critère de lecture proposé par Fred : la part prise au contact varie-t-elle avec le Tackling du plus proche dans chaque canal (tranches extrêmes, IC disjoints).

**Blocked by :** `L139b`. **Bloque :** `L141`.

## Estimation

Contrat 20 min ; sonde 50 ; lecture et rapport 40 ; clôture allégée 40. **Total 2 h 30**, confiance moyenne. Temps machine, hors total : série de la sonde (environ 18 min), éventuel rejeu sur les graines 100 à 199.

## Comments
- 14/12/2026, création (session du `L139b`) sur décision du propriétaire : « GO pour Q1 ».

## Lancement (15/12/2026)

Sous la délégation du propriétaire du 14/12/2026 (« Enchaine les tickets assainissement de manière automatique sans me consulter. Je valide automatiquement tous les avis d'expert donc continue sans me solliciter jusqu'à ce que je te dises stop »). Branche `claude/v2-realisme-L145`, depuis `main` `9353cc5`. Estimation inchangée : 2 h 30, confiance moyenne.

**Ce que fait le ticket, sans code moteur :** compter, quand un défenseur est collé au porteur (moins de 1,5 m), qui prend le ballon et par quel calcul : la dépossession après une perte en conduite (le ballon va au plus proche, sans attribut) ou le tacle (Tackling contre Strength) ; et voir si un bon tacleur collé au porteur prend plus de ballons qu'un mauvais.

**Lecture du code.**
- Perte en conduite : `decision.dribble_lost` (Dribbling du porteur et gêne, la gêne ne lisant que la distance du plus proche, `possession.pressure`) ; perte au contournement ou au crochet raté : `duel.take_on_probability`, `hook_probability` (Dribbling contre **Tackling** du défenseur visé) ; perte pendant la rotation : `dribble_lost`.
- Attribution du ballon perdu : `decision.lost_carry_outcome` (decision.py:977-986) : à l'adversaire le plus proche dans 1,5 m avec une probabilité égale à la gêne, **sans attribut** ; sinon touche trop longue (hors conduite) ou ballon gardé (conduite).
- Tacle : `match.py:1038-1058`, tentative (Aggression, approche) puis `duel.resolve_tackle` (**Tackling** contre **Strength**, approche).
- Le chiffre de 24,25 « dépossessions » par match (banc du `L133`) est le compteur `conduite : pertes par dépossession` (`v2_indicators.on_lost_carry`) : toutes les attributions de `lost_carry_outcome` à un adversaire, quel que soit le geste perdu (conduite, contournement, crochet, rotation).

**Sonde** (`mesures/L145-sonde-contact.py`, enveloppes qui rendent le résultat tel quel, sans tirage, empreintes vérifiées identiques sans sonde) :
- exposition : à chaque pas où le porteur a un adversaire à moins de 1,5 m (`match.best_placed_tackler`, rayon du tacle debout), Tackling du plus proche et Strength du porteur ;
- dépossessions (`match.lost_carry_outcome`) : geste perdu, Tackling de celui qui prend le ballon, Strength et Dribbling du porteur ;
- tacles (`match.resolve_tackle`) : Tackling du tacleur, Strength du porteur, gagné, propre ou contré, faute, glissé.

**Critères déclarés avant la série (graines 0 à 99, PC) :**
- **K1 (vérification du chiffre)** : dépossessions comptées par la sonde = compteur du banc sur les mêmes graines (`L133-apres-100`, 24,25 par match, moteur identique à `main`) à 0,01 près ; répartition par geste perdu.
- **K2 (décisif, critère de Fred)** : dans chaque canal, taux de ballons pris par pas d'exposition, quintile supérieur contre quintile inférieur du Tackling du plus proche (quintiles de l'exposition), IC à 95 % par rééchantillonnage des matchs. **Double modèle confirmé** si les IC de la dépossession se recouvrent (le Tackling ne change rien) alors que ceux du tacle sont disjoints, et que la dépossession fait au moins 50 % des ballons pris au contact par un adversaire (dépossessions et tacles gagnés propres). Même lecture avec la Strength du porteur (quintiles), descriptive.
- **K3 (descriptif)** : cumul des deux risques : ballons pris par pas d'exposition, par canal et au total ; part des dépossessions après un geste qui lit déjà le Tackling (contournement, crochet).

**Critère d'arrêt :** si le double modèle est confirmé, le ticket propose un seul calcul du ballon pris au contact (avis de Fred d'abord), sans le coder ; sinon, il nomme ce que les chiffres soutiennent et propose la suite. Aucune constante, aucun code moteur.

**Classification :** diagnostic (mesure seule) ; clôture allégée.

## Mesure (15/12/2026, PC, graines 0 à 99, `main` `9353cc5`)

Sonde `mesures/L145-sonde-contact.py`, relevé `mesures/L145-contact-100.log` (25,4 min, 15 processus). Neutralité : empreintes identiques avec et sans sonde (match 0, 10 min).

| Mesure | Valeur |
|---|---|
| **K1** : dépossessions par match (banc du `L133` : 24,25) | **24,25** (identique) ; après conduite 14,71, crochet 4,07, rotation 2,78, contournement 2,69 |
| K1 : tacles gagnés par match (banc : 8,37) | 8,37 (identique), dont propres 4,24 ; tentés 43,1 ; fautes 20,1 |
| **K2** : dépossession pour 10 000 pas d'exposition, Tackling du plus proche ≤ 35 / ≥ 73 | 17,83 [16,46 ; 19,29] / 18,18 [16,56 ; 19,84] : rapport 1,02, **IC recouvrants** |
| K2 : tacle gagné propre, mêmes quintiles | 0,54 [0,28 ; 0,78] / 5,88 [5,01 ; 6,83] : rapport 11, **IC disjoints** (tous tacles gagnés : 3,4) |
| K2 : part des dépossessions parmi les ballons pris (dépossessions et tacles gagnés propres) | 2 425 / 2 849 (**85,1 %**) |
| **K2 : double modèle** | **confirmé** |
| Strength du porteur ≤ 50 / ≥ 75 (descriptif) | dépossession 15,96 / 18,72 (rapport 1,17, IC disjoints : le porteur fort est plus souvent dépossédé) ; tacle gagné propre 6,04 / 0,93 (rapport 0,15) |
| **K3** : ballons pris pour 10 000 pas d'exposition | dépossessions 18,27, tacles gagnés propres 3,19, total 21,46 (13 275 pas d'exposition par match) |
| K3 : dépossessions après un geste qui lit déjà le Tackling (contournement, crochet) | 676 / 2 425 |

Limite : le tacleur est le mieux placé par l'angle (`best_placed_tackler`), pas toujours le plus proche ; l'exposition est rangée par le plus proche.

**Lecture.** Collé au porteur, un mauvais tacleur prend autant de ballons qu'un bon (rapport 1,02), parce que 85 % des ballons pris au contact passent par l'attribution sans attribut de `lost_carry_outcome` ; le tacle, seul à lire Tackling et Strength, ne fait que 15 %. Le porteur puissant ne protège pas mieux son ballon : il est même un peu plus souvent dépossédé (effet de composition des porteurs, la dépossession ne lisant pas Strength). En conduite, la perte tirée n'a pas d'autre effet que cette attribution (`match.py:1315-1316` : sans adversaire qui l'emporte, il garde le ballon).

## Avis de Fred (niveau 3, 15/12/2026)

« Double modèle confirmé (K2). Proposition de Fred (niveau 3, au propriétaire) : un seul calcul du ballon pris au contact, le tacle (`duel.resolve_tackle` : Tackling, Strength, Aggression, Decisions, chacun une fois). La branche d'attribution de `decision.lost_carry_outcome` est supprimée.
- La perte sous gêne (Dribbling) reste. En conduite, elle devient une touche lâchée jouée sur le terrain (réutiliser `LOOSE_TOUCH_STRETCH` : à décider par le propriétaire). Pendant la rotation, touche trop longue.
- Contournement ou crochet raté : ballon au défenseur visé, maîtrisé ou contré sur le même tirage (modèle du `11u`).
- La réserve A1 du `04b` disparaît avec la branche.
- Strength (porteur fort plus dépossédé, 1,17) : pas un second défaut. La dépossession ne lit pas Strength, donc c'est un effet de composition, à diagnostiquer par tiers de Dribbling. Symptôme du même défaut.
- Suite : ticket correctif systémique en fin de phase 0, avant le `L141`, sous réserve de la décision du propriétaire. Critères C1 à C3 et témoins ci-dessus. »

Critères proposés pour le correctif (sonde du `L145` rejouée, graines 0 à 99, PC, déclarés avant la série) : C1 ballons pris au contact par pas d'exposition, quintile haut contre bas du Tackling du défenseur, rapport > 1 et IC disjoints ; C2 même mesure selon la Strength du porteur, rapport < 1 et IC disjoints ; C3 aucune attribution sans attribut ; témoins : buts, tirs, face-à-face et métriques de la porte `L141`, lus, jamais visés ; échec de C1 ou C2 : arrêt et retour au propriétaire.

**Question au propriétaire, en attente (Q-L145)** — Fred la classe au niveau 3 (choix du modèle du contact, constante existante réutilisée pour un usage nouveau, ticket qui bloque la porte 0) : la délégation du 14/12/2026 ne la couvre pas ; elle est posée au propriétaire au rapport de fin de série, sans arrêter l'enchaînement des autres tickets de la phase 0.
- Effet à l'écran aujourd'hui : quand un porteur perd le ballon avec un défenseur collé à lui, le ballon est donné au plus proche, quelle que soit sa qualité ; environ 24 ballons par match, contre 8 tacles gagnés.
- A (avis de Fred) : seul le tacle prend le ballon au contact (bon tacleur, porteur puissant) ; la maladresse du porteur devient une touche qui lui échappe, que le terrain attribue (réutiliser l'allongement de touche lâchée existant, 2,0, validé le 07/12/2026 pour la touche lâchée après un contact perdu).
- B : garder la dépossession en lui faisant lire Tackling et Strength (attributs comptés deux fois au contact, deux calculs).
- C : ne rien changer, dette acceptée.
- Si Fred se trompe avec A : moins de ballons récupérés au contact, des porteurs qui gardent le ballon plus longtemps, une défense qui peut sembler plus faible jusqu'aux réglages de la phase 2.

Numéro réservé pour le correctif : `L151` (« Ballon pris au contact : un seul calcul, le tacle ; la perte en conduite devient une touche lâchée jouée sur le terrain »), créé seulement après la réponse du propriétaire. DEC-045 (proposée).

**Classification :** diagnostic (mesure seule, aucun fichier de `v2engine/` modifié). **Critère d'arrêt** appliqué : double modèle confirmé, proposition d'un seul calcul faite (avis de Fred d'abord), rien de codé.

**Suite complète** (PC, 15 processus, 15/12/2026, aucun code moteur modifié) : **4 469 passés, 5 ignorés** (`mesures/L145-suite.txt`).

**Clôture allégée** (15/12/2026) : expert APPROVED (A1 facultatif : au contrat du `L151`, séparer les ballons gagnés par le tacle de ceux ramassés sur une touche lâchée et lire C1 sur le total et sur chaque canal ; A2 facultatif : neutralité de la sonde à étendre à quelques matchs complets si elle est réemployée) ; QC VALIDÉ ; décision de clôture VALIDÉ. La question Q-L145 reste au propriétaire avant toute création du `L151`.

**Durée** : estimée 2 h 30, réelle environ 2 h 10 (− 13 %). Temps machine à part : sonde 25 min, suite 6 min.

## Décision du propriétaire (15/12/2026)

Réponse du propriétaire du 15/12/2026 à la question Q-L145 : « Q-L145, ballon pris au contact […] Que faire ? » : « A : seul le tacle (Recommandé) ». Option A retenue : un seul calcul du ballon pris au contact, le tacle ; la perte en conduite devient une touche lâchée jouée sur le terrain (allongement `LOOSE_TOUCH_STRETCH` 2,0 réutilisé, accepté avec l'option) ; contournement ou crochet raté : ballon au défenseur visé (modèle du `11u`). DEC-045 validée. Correctif créé : [`L151`](L151-ballon-pris-au-contact-un-seul-calcul.md), phase 0, ajouté à la fin, avant le `L141` (règle 2).

- 15/12/2026, passage 2 de clôture (les octets de la sonde avaient été réécrits aux changements de branche, contenu identique, diff git identique) : expert APPROVED (A1 et A2 facultatifs, déjà reportés au `L151`) ; QC VALIDÉ ; clôture VALIDÉ.
