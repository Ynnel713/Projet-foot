# L108c: Ligne d'attaque sans ballon : repli et replacement sans sprint

**Origine :** prérequis du `L08a`, après `L108a` et `L108b` (décision du propriétaire du 09/12/2026 : « Ouvrir le L108c », puis « GO L108c » sur les réglages ci-dessous).

**Constat (09/12/2026, PC, sonde de 12 matchs `mesures/L108c-sonde-attaquants.py`, code `main` + `L108a` + `L108b`) :** après `L108a` et `L108b`, les attaquants courent encore ≈ 2,5 fois le repère réel au-dessus de 14,4 km/h (5 480 à 6 120 m par match ; Bradley 2009, résumé : attaquants 2 341 m, milieux excentrés 3 138 m). Sans ballon :

| Poste | Ballon dans sa moitié | Ballon dans la moitié adverse |
|---|---|---|
| AD, AG | repli 37 à 40 % de la course > 14,4 km/h, replacement 23 à 27 %, marquage 15 %, presseur 14 à 15 % | repli 30 %, marquage 24 à 26 %, presseur 22 à 25 % |
| BU | replacement 26 %, repli 25 %, marquage 24 %, presseur 17 % | presseur 59 % (41 % du temps), marquage 21 % |
| MOC | marquage 28 %, repli 26 %, presseur 23 % | presseur 39 %, marquage 35 % |

La course de retour du `L108b` (0,55 à 0,70 de la vitesse max) reste au-dessus de 14,4 km/h ; la ligne d'attaque court aussi pour tenir une place, vers le rond central, qui ne couvre pas la profondeur.

**What to build :** ligne d'attaque = postes `AD`, `AG`, `BU`, `ATT` (`defense.FRONT_LINE_POSTES`).
- **Repli** : jamais au sprint. Ballon dans sa moitié : course de retour (`_RETURN_INTENSITY`, 0,55 à 0,70) ; ballon dans la moitié adverse : trot rapide (`_REPLACE_CALM_INTENSITY`, 0,37 à 0,53, sous 14,4 km/h pour un joueur moyen). Contexte « repli après la perte » (Work Rate, Teamwork) inchangé.
- **Replacement sans ballon** : trot rapide dans tous les cas (même courbe, Work Rate).
- **Inchangés** : marquage et couverture (le plancher de `follow_intensity` reste la course sans ballon), pressing (`L08c`), garde de l'attaque de la surface.

**Hors périmètre, écarts connus :**
- **MOC** gardé hors de la ligne d'attaque (milieu du bloc) ; ≈ 1,9 fois le repère des milieux centraux : remesuré après ce ticket.
- **Pressing de l'avant-centre** (59 % de sa course sans ballon dans la moitié adverse) : `L08c`.
- **Vitesse des appels avec ballon** (0,55, ≈ 17 km/h, `L108a`) : le reste de l'écart.
- Attendu après ce ticket : attaquants encore ≈ 1,8 à 2 fois le repère.

**Attributs :** aucun nouveau ; Work Rate et le contexte « repli après la perte » gardent leur rôle.

**Constantes produit :** `FRONT_LINE_POSTES` = {AD, AG, BU, ATT} ; courbes du `L108b` réutilisées (aucune valeur nouvelle).

**Blocked by :** `L108b`.

**Bloque :** `L109`, `L08a`.

**Status:** retiré (09/12/2026) : essai mesuré, code retiré sur décision du propriétaire (« Garder a+b, retirer c »)

## Estimation

2 h 30 de travail effectif (analyse 40 min, faite en partie ; développement 30 min ; tests 40 min ; sonde, mesures et documentation 40 min). Confiance : moyenne. Temps machine à part : sonde de 12 matchs, série de 100 matchs, suite complète.

## Acceptance criteria

Seuils posés avant le code (09/12/2026) :

- [ ] C1. Attaquants (AD, AG, BU) : course au-dessus de 14,4 km/h en baisse d'au moins 20 % par rapport au `L108b` (sonde de 12 matchs, mêmes graines)
- [ ] C2. Buts encaissés en contre-attaque et en transition défensive dans le bruit (série de 100 matchs)
- [ ] C3. Buts par match et tirs par équipe sans écart significatif au-delà de ± 10 %
- [ ] C4. Appels décidés par match à ± 15 % (sonde des appels)
- [ ] Déterminisme, suite complète, durée réelle relevée

## Comments

**09/12/2026, sonde de 12 matchs (PC, mêmes graines ; `mesures/L108b-sonde-charge.txt` puis `mesures/L108c-sonde-charge.txt`) :** course au-dessus de 14,4 km/h, AD 5 806 → 5 200 m (− 10 %), AG 5 964 → 5 447 m (− 9 %), BU 6 121 → 5 764 m (− 6 %) : **C1 manqué** (seuil − 20 %). Au-dessus de 19,8 km/h : AD 1 864 → 1 436 m, AG 2 000 → 1 548 m, BU 2 048 → 1 898 m. Énergie finale : ailiers 0,74 → 0,89-0,90, BU 0,63 → 0,72 (DC 1,00). Distance totale presque inchangée (14,3 à 14,6 km) : la ligne d'attaque bouge autant, plus lentement. Série de 100 matchs lancée pour C2 et C3.

**09/12/2026, série de 100 matchs (PC ; `mesures/L108c-apres-100.json`, comparaisons `mesures/L108bc-comparaison.log` contre L108a seul et `mesures/L108abc-comparaison.log` contre `main`) :** contre L108a, buts + 0,35, tirs + 0,47, buts en transition + 0,14 (dans le bruit), tirs de contre après récupération dans le camp adverse + 0,85 (significatif). Contre `main`, les trois tickets cumulés : buts + 0,78 (5,8 → 6,58, + 13 %, significatif), tirs + 1,14 (significatif), buts en transition + 0,58 (significatif) : garde-fou de ± 10 % dépassé.

**Décision du propriétaire (09/12/2026) : « Garder a+b, retirer c ».** Gain faible (C1 manqué : − 6 à − 10 %) et contre-attaques adverses favorisées. Code et test retirés, sondes et mesures gardées. Écart connu : les attaquants parcourent 14,3 à 14,6 km par match (repère réel 10 à 12 km) et courent ≈ 2,3 fois le repère au-dessus de 14,4 km/h ; cause = ils bougent sans arrêt (décision de se déplacer), à reprendre avec `L45` à `L47`, pas par l'allure.
