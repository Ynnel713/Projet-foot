# 01b: Réconciliation de la feuille de route

**Découpé du 01 le 29/11/2026** (décision du propriétaire : « 01a puis 01b »).

**What to build:** comparer sujet par sujet les deux feuilles de route écrites en parallèle après le 22/11/2026 : sur la branche, les 6 lots « éléments du propriétaire répartis » (frappe et finition, gardien, intelligence de jeu, contrôle dribble et technique, défense, duels et jeu de corps ; 24/11) ; sur `main`, les 7 « audits de la roadmap V2 » (duels et dos au but, combinaisons, transitions, styles des coachs, remplacements, gestion de match, moments clés ; 26/11). Pour chaque sujet en double, proposer au propriétaire un ticket gardé et le contenu utile de l'autre reversé dans une section « Ajout » ; le ticket retiré est clos « fusionné dans … ». Paires déjà repérées au 01a : dos au but (branche `04s` ; main `04o`, `10l`), marqueur collé (branche `10p` ; main `10l`), plusieurs adversaires (branche `04t` ; main `04p`), validation des duels (branche `42` ; main `04q`), ballon disputé (branche `11v` ; main `11t`), issues du duel (branche `11w` ; main `11u`). Les dépendances (« Blocked by », « Bloque », liste du `v2-collectif/22a`) sont recalculées sur le résultat.

**Blocked by:** 01a.

**Bloque :** rien (02 à 04 peuvent avancer en parallèle : ils reportent du code livré).

**Estimation** (29/11/2026) : analyse 1 h, propositions au propriétaire 30 min, réécriture des tickets 45 min, intégration et clôture 15 min ; total 2 h 30 ; confiance faible (nombre de doublons de sujet inconnu sous des numéros différents). Pas de temps machine (documentaire).

**Status:** livré (29/11/2026), validé expert + QC

## Acceptance criteria

- [x] Table complète des sujets des deux feuilles de route, doublons marqués, décision du propriétaire par paire
- [x] Aucun ticket à faire en double sur un même sujet ; tickets retirés clos « fusionné dans … » avec renvoi
- [x] Dépendances réciproques et sans cycle ; liste du `v2-collectif/22a` à jour

## Comments

## Résultat (29/11/2026)

Créations après le 22/11 : branche, 6 lots (03d, 03n, 15c1b, 31 à 31f devenus 43 à 43f, 32, 33, 34, 35, 04r, 36, 37, 38, 39, 08g, 09k, 10o, 10p, 21c8, 40, 41, 04s, 04t, 11v, 11w, 42) ; `main`, 7 audits (duels : 04o, 04p, 04q, 10l, 11t, 11u ; styles : 13j, 13k, 13l ; transitions : 10m, 10m1, 10m2, 10n ; combinaisons : 31a, 31b ; remplacements : `v2-coach-et-gestion-de-match/05c`, `05d` ; gestion de match : 08, 09, 10 ; moments clés : `v2-mise-en-scene/01a` à `01g`, `07a`, `07b`). Recouvrements trouvés : les duels seulement ; ailleurs, sujets distincts.

| Sujet | `main` | Branche | Décision du propriétaire (29/11/2026) |
|---|---|---|---|
| Ballon disputé | 11t | 11v | « 11t et 11u élargis » : 11v fusionné dans 11t |
| Issues du duel | 11u | 11w | 11w fusionné dans 11u, élargi aux trois duels |
| Marqueur collé | 10l | 10p | « 10l + 04o + 04s recentré » : 10p fusionné dans 10l (volet receveur) |
| Dos au but | 04o | 04s | 04s gardé, recentré sur le choix ; risque du retournement au 04o |
| Plusieurs adversaires | 04p | 04t | « 04p et 04q enrichis » : 04t fusionné dans 04p (durée) |
| Validation des duels | 04q | 42 | 42 fusionné dans 04q |
| Ligne défensive | 10m1 | 09k | « Garder tout, renvois croisés » |
| Validations défensives | 10n | 40, 41 | gardés ; 41 et 10n partagent la définition de la contre-attaque |

Vérifications : aucun renvoi actif vers un ticket clos (seules les mentions d'origine « repris du … ») ; aucun cycle de dépendances parmi les tickets touchés ; réciprocité « Blocked by » / « Bloque » : au passage 1 de l'expert (REJECTED), quatre liens à sens unique trouvés (04q → 22a absent du 22a ; 04i attend 10l sans retour ; 04o bloque 04n sans retour ; 04q attend 11n sans retour), corrigés, puis relevé croisé par script (`.scratch/fusion-sur-main/reciprocite.py`) sur les 20 tickets touchés et le 22a : aucun écart nouveau ; 53 écarts déjà présents sur la base 2e09773 (52 entre le 22a et des tickets qu'il attend sans qu'ils le citent, plus 04n, 11t, 11u, 25d envers des tickets non touchés), hors périmètre, à ranger dans un ticket séparé ; renvois croisés 09k ↔ 10m1 et 41 ↔ 10n sortis des champs « Bloque » (ligne « Renvoi croisé » à part, sans dépendance) ; le cycle possible 04i ↔ 10l (le `10p` de la branche attendait le `04i`) évité : sens de `main` gardé, le `04i` cité dans le 10l comme renvoi. 04q ajouté au 22a (décision du propriétaire du 29/11/2026, « 04q avant la calibration ») ; facteurs du retournement (espace de chaque côté, état du défenseur du 04r, équilibre du porteur) reversés du 04s dans le 04o, contexte « pivoter au contact » abandonné (pas de second effet de Strength). Estimations révisées : 10l 2 h 25, 04p 2 h 15, 11u 2 h 20, 04q 2 h 10 (découpage à examiner au lancement), 04s 1 h 40.

**29/11/2026, clôture, passage 1.** Expert : REJECTED (empreinte `8c8cf423…`). A1 [bloquant] critère « dépendances réciproques ; liste du 22a à jour » non tenu : quatre liens à sens unique (04q → 22a absent du 22a ; 04i attend 10l sans retour ; 04o bloque 04n sans retour ; 04q attend 11n sans retour), et vérification annoncée inexacte. A2 [réserve] recentrage du 04s incomplet : facteurs du retournement et contexte « pivoter au contact » restés au 04s, absents du 04o. A3 [facultatif] estimation d'origine du 04s laissée sans mention. Corrections : liens rétablis ; 04q au 22a après décision du propriétaire (« 04q avant la calibration ») ; « Ajout (fusion) » au 04o, annotations au 04s ; relevé croisé par script ; phrase de vérification corrigée.

**29/11/2026, clôture, passage 2.** Expert : APPROVED (empreinte `4156b640…`). QC : VALIDÉ (réserve : script de réciprocité heuristique, recoupé à la main). Clôture : VALIDÉ.
- Facultatifs : A1 `docs/PLAN_V2.md` (paragraphe de réconciliation) n'ajoute pas `04q` à la liste des tickets ajoutés au 22a (le 22a, lui, est juste) ; A2 estimation du `04o` (2 h 10) non revue alors qu'il reçoit les facteurs du retournement et la dépendance `04r` : à réestimer au lancement.
- À faire hors de ce ticket : ranger les 53 écarts de réciprocité antérieurs à la base (52 autour du 22a) ; examiner le découpage au lancement des 10l, 04p, 11u, 04q, 04o ; poser la frontière Bravery / Aggression avant les constantes du 11t.
- Durée : estimée 2 h 30 ; réelle environ 1 h 55 avec le passage 2 (analyse 30, propositions 10, réécriture 50, intégration et clôture 25), − 23 %. La ligne du registre (85 min) a été écrite avant le rejet du passage 1 et fait partie des fichiers revus : à corriger à 115 min au prochain ticket du chantier.
