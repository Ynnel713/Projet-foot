# L110: Diagnostic des buts en transition

**Origine :** critère T1 du `L109` non tenu (décision du propriétaire du 09/12/2026 : « Clôturer, ticket transitions »). Après `L108a`, `L108b` et `L109`, la part des buts marqués 15 s ou moins après une récupération reste à 35,8 % (2,26 sur 6,31 par match, série `L109-apres-100`), contre environ 30 % sur `main` (1,75 sur 5,80). Repère du propriétaire : sous 30 %. Une fatigue plus juste fait baisser les buts mais pas la part des contres : leur cause n'est probablement pas la fraîcheur des attaquants.

**What to build :** une sonde, sans changement du moteur, qui décompose les buts en transition : lieu de la récupération et du tir, durée et nombre de passes du contre, nombre de défenseurs derrière le ballon à la récupération et au tir, qui manquait (poste, rôle du cerveau, distance à sa place, allure de repli), vitesse des porteurs et des receveurs ; comparée sur les mêmes graines entre `main` et l'état actuel. Conclusion attendue : la part due au bloc qui se reforme mal (`L98`), à la bascule disparate à la perte (`L105`), au repli (`L108b`) ou à autre chose, et les tickets à corriger ou à créer.

**Blocked by :** `L109`.

**Status:** livré (09/12/2026), validé expert + QC

## Estimation

2 h 30 de travail effectif (analyse 30 min, sonde 1 h, lecture des cas et synthèse 45 min, documentation 15 min). Confiance : moyenne. Temps machine à part : deux sondes de 12 à 30 matchs.

## Acceptance criteria

- [x] Décomposition chiffrée des buts en transition (au moins 30 matchs par état), `main` contre état actuel
- [x] Cause principale identifiée avec chiffres, tickets correcteurs désignés ou créés
- [x] Aucun changement du moteur

## Comments

**09/12/2026, diagnostic (sonde `scripts/sonde_transitions.py`, moteur inchangé, 100 matchs par état, mêmes graines, PC) :** `main` avant le `L108a` (`3d61f7a`, worktree) contre l'état actuel (`ebb79b9` : `L108a`, `L108b`, `L109`, `L08a`). Relevés : `mesures/L110-main-100.json`, `mesures/L110-actuel-100.json`, comparaison `mesures/L110-comparaison.log`. Définition du banc reprise telle quelle (but 15 s ou moins après le dernier changement d'équipe du porteur, remises en jeu comprises).

- **Tête.** Buts 5,80 → 6,15 (+ 0,35 ± 0,80) ; buts en transition 1,75 → 2,15 par match (+ 0,40 ± 0,42, à la limite) ; part 30,2 → 35,0 %. Récupérations 242,9 → 243,2 par match (inchangées) ; suivies d'un tir en 15 s 4,8 → 5,1 % ; conversion de ces tirs 15,0 → 17,4 % (les deux dans le bruit). Derrière le ballon à + 5 s d'une récupération dans le jeu 5,98 → 5,87 (− 0,11 ± 0,08, significatif, faible).
- **L'indicateur mélange trois familles, à parts presque égales**, selon le lieu de la récupération (distance au but adverse) :
  - **second ballon, récupéré à moins de 20 m** : 0,61 → **0,86** but par match (+ 0,25 ± 0,25) ; 0 passe (93 %), tir en 2 s (médiane), moins d'un défenseur derrière le ballon. La moitié suit un **ballon perdu par le gardien**, surtout une passe interceptée (33 → 44 buts sur 100 matchs), le reste des contrôles ratés et des dégagements repris devant son but (contrôles 6 → 14 buts).
  - **récupération haute, 20-40 m** : 0,60 → 0,67 (+ 0,07 ± 0,22) ; 0 passe dans deux cas sur trois, tir en conduite (« dribble ») en 4 s.
  - **contre, récupéré à 40 m ou plus** : 0,54 → 0,62 (+ 0,08 ± 0,20) ; 2 passes, 11 s, ballon avancé à 3,7 → 4,0 m/s. C'est la seule famille qui ressemble à une contre-attaque : 9 à 10 % des buts.
- **Cause principale : les pertes de balle devant son propre but, pas la fraîcheur des attaquants.** Le gardien perd 5,3 → 5,9 ballons par match ; 26 → 28 % sont suivis d'un tir en 15 s et **8,8 → 9,3 % d'un but** (0,47 → 0,55 but par match, un quart des buts en transition). Ses **passes interceptées** : 3,3 → 3,8 par match, **10,5 → 11,7 % finissent en but**, en 2 s environ. Puis les défenseurs centraux : 32,9 → 34,1 pertes par match, 1,03 → 1,26 % en but (0,34 → 0,43 but par match). Récupérations à 40 m ou moins du but adverse : 1,21 → 1,53 but par match, contre un repère Opta de 0,3 (0,6 au plus large, ticket `57e`) : l'excès est là. La hausse depuis `main` (+ 0,40) vient pour + 0,32 des récupérations à moins de 40 m (gardien + 0,08, centraux + 0,09).
- **Contres (≥ 40 m).** À la récupération, 5,3 défenseurs de champ derrière le ballon ; à + 5 s, 2,7 → 2,3 ; au tir, 1,4 → 0,9. Défenseurs devant le ballon au tir : rôle `replacement` (65 → 60 %) plutôt que `repli` (12 → 15 %) ; action à + 1 s « se replacer » (28 → 24 %) ou « repasser derrière le ballon » (13 → 18 %) ; allure décidée à + 1 s 0,73 → 0,69, vitesse moyenne 3,7 → 3,8 m/s, énergie 0,87. Les défenseurs sont dépassés parce que la plupart rejoignent leur place de formation au lieu de repasser derrière le ballon : c'est le terrain du `L105` (bascule à la perte) et du `L98` (bloc), pas de la fatigue. L'effet du `L108b` sur les contres est dans le bruit.
- **Lecture du critère T1 du `L109`.** « 15 s après une récupération » compte surtout des ballons perdus devant son but. Viser la part sous 30 % en jouant sur le repli ne marcherait pas : il faut d'abord corriger les relances interceptées.

**Tickets désignés ou créés :**
1. **`L111` (créé)** : relances du gardien interceptées devant son but. Cause principale : 0,44 but par match sur ses seules passes interceptées. Priorité 1.
2. `L97` (existant) : pertes des défenseurs centraux devant leur but (0,43 but par match) ; chiffres versés au ticket.
3. `L105` puis `L98` (existants) : bascule à la perte des défenseurs dépassés dans les contres ; chiffres versés aux tickets.
4. Proposition au propriétaire : au banc, compter les buts en transition par famille (second ballon, récupération haute, contre), à faire avec le `L111`.

**Critères :** décomposition chiffrée, 100 matchs par état ✅ ; cause principale chiffrée, tickets désignés ou créés ✅ ; aucun changement du moteur ✅ (sonde : enveloppe de `match.think` qui rend l'intention inchangée, empreinte identique avec et sans sonde, test `tests/test_sonde_transitions.py`). Déterminisme : 8 matchs, empreintes identiques sur deux exécutions (PC). Réserve : la famille « second ballon » compte, comme le banc, les remises en jeu et les ballons repris après une parade ; le mode « None » des buts veut dire « ballon libre, sans perte au journal ».

**09/12/2026, clôture (`/valider-ticket-simulafoot`, passage 1) :** expert `APPROVED` ; QC `VALIDÉ` ; clôture `VALIDÉ`. Remarques facultatives de l'expert, non bloquantes : A1 croisement « poste du perdant × mode de la perte » à faire produire par le script (repris au `L111`), A2 espacement, A3 repère Opta limité aux récupérations dans le jeu (déjà signalé), A4 imports de fonctions privées d'un autre script (usage existant). **Durée :** estimée 2 h 30, réelle environ 2 h 35 (analyse 30 min, sonde et tests 1 h, lecture et synthèse 40 min, documentation et clôture 25 min ; écart + 3 %). Temps machine : deux sondes de 100 matchs (15,5 et 17,8 min, au lieu de 30 matchs prévus), suite complète 4 min 22.
