# Séries du L106 : plan écrit avant tout envoi (28/12/2026)

Contrat : `docs/agents/portes.md`, « Contrat de la porte 3 ». Machine : cloud (GitHub) des deux côtés. Candidat `b9b6e26ebc81bcb6`, code figé.

| Envoi | Série | Moteur | Graines | Relevés | Sert à |
|---|---|---|---|---|---|
| 1 | p1-0 | `236986c` | 0-99 | banc, d82 | B ; D-82 |
| 1 | p1-100 | `236986c` | 100-199 | banc | B, rejeu |
| 1 | l188-100 | `fb274824` | 100-199 | banc | B ligne 9, rejeu ; garde des ballons libres |
| 1 | avant | `d26dc1aa` | 0-99 | banc, écran, trace, ligne, alignement | A ; écran |
| 1 | l164d-0 | `7a8a327b` | 0-99 | banc, d82 | D-82 |
| 2 | cand-100 | candidat | 100-199 | banc | B, rejeu ; gardes |
| 2 | cand-0 | candidat | 0-99 | trace, ligne, alignement, l101 | A ; G2 (`l106_g2.py`) |
| 2 | lect-0 | candidat | 0-99 | grappes, passes (K1), côté faible, suivi | G ; K1 |
| 2 | face | candidat | 7500-7799 | face | G1, G3, D-113, D-116, lectures |
| 3 | defense | candidat | 12000-12107 | `sonde_fidelite`, 864 matchs | E |
| 4 | gardien | candidat | 12400-12615 rejeu ; 12650-12703 et 12720-12773 seuls | `sonde_gardien`, 432 matchs | E |
| local | marqueur | candidat | 0-35 | `sonde_marqueur`, 36 matchs (taille du `L195`) | D-87 |
| dernier | D-82 du candidat | candidat | 0-99 | d82, banc | B ligne 4, après la décision sur la référence |

Déjà au dossier (cloud) : candidat, banc et écran 0-99 (`L56b-banc-100.json`, `L56b-ecran-100.json`) ; `fb274824`, banc 0-99 (`L188-cloud-100.json`).

**Issues prévues.** A : table `porte 3` (Holm, bande 5 %) ; alerte ou rouge : rejeu de la ligne sur 100 à 199, puis rouge confirmé = arrêt. B : `porte derive --sans-ligne-4` tant que la référence de la ligne 4 n'est pas tranchée. C : G1 et G2 manqués = même nombre de matchs sur graines neuves, puis propriétaire ; G3 selon son texte. E : règle imprimée par les deux sondes (« porte 3, règle E ») ; `EXTENSION À JOUER` = une seule, `defense+<attributs>` (12200 et suivantes) ou `gardien+` (12800-13015).
**Ambigu.** « Trop peu de matchs » après l'extension : propriétaire, jamais une deuxième extension.
**Puissance.** A : plus petit écart vu 4,5 % ou moins (contrat). G1 : 67,3 % ± 3,9 points à 300 matchs, seuil à 50. E : `ATT-02a-plan.json`, `ATT-02b-plan.json` (écart détectable). D-82 : `L106-d82-puissance.md`.
**Contrôles faits.** `L106-outils-controle.log`, `L106-face-cas.log`, `L106-d82-cas-moteur.log`, `L106-d82-cas-reel.log`, `L106-d82-volumes.log`.
**Déjà vu avant la série** : la batterie du `L56b` sur 0-99, dont la ligne 4 avec l'ancienne définition (contrat, « Déjà vu »).

**Envoi 5, après lecture de A, B, C, E (28/12/2026)** : un seul rouge, A ligne 2 (+ 8,9 %, bande 5 %) ; rejeu de cette ligne seule, `trace`, graines 100 à 199, `d26dc1aa` et candidat ; confirmé si l'écart sort encore de la bande et que son intervalle à 95 % exclut 0 (règle de la porte 2). Même envoi : D-82 du candidat (`d82`, `banc`, 0 à 99), après la décision sur la référence (DEC-324).

## Attribution de la ligne 2 (écrite le 28/12/2026 après le rouge confirmé, avant la série ; mesure seule, précédent : `L54a-attribution.log`)

**Question** : quel lot de la phase 3 a fait monter les allers-retours des défenseurs en replacement (2,521 → 2,730 par minute, + 8,3 % sur 200 graines) ?
**Hypothèse** : le `L164c2` (coût du freinage dans le temps d'arrivée commun), car les causes qui montent sont des attributions tirées du temps d'arrivée (suivi du pressing, compensation, presseur) ; le gardien (`L101` et suivants) ne devrait pas compter.
**Série** : graines 0 à 99, cloud, `trace` : `6d52f4a0` (`L164c2`), `7a8a327b` (`L164d`), `91ae86f3` (`L101`), `164def07` (`L201` et `L100a1` ensemble ; `55e01912`, `L201` seul, reste jouable) ; `d26dc1aa` et le candidat déjà joués, mêmes graines. Pas : écart apparié d'un moteur au suivant, en % de la référence `d26dc1aa`, intervalle à 95 % (± 1,7 point attendu).
**Règle** : un pas d'au moins la moitié de l'écart total des graines 0 à 99 (+ 8,9 %, donc + 4,4 %) et d'intervalle entier au-dessus de 0 désigne le lot ; sinon « réparti ».
**Suites** : lot désigné : la dette nomme ce lot et sa loi, le diagnostic part de là ; réparti : diagnostic par cause d'attribution, sans lot ; dans les deux cas, aucun correctif au `L106`, et le verdict de la porte ne change pas.
**Lecture par cause** (sans seuil) : allers-retours par cause, `d26dc1aa` contre candidat, 40 matchs rejoués (graines 0 à 39), empreintes comparées à celles déjà relevées. Neutralité sur les moteurs intermédiaires : `controler`, graine 1, avant lecture.
**Précisions du contrôle de sonde (28/12/2026, avant l'envoi)** :
- La lecture par cause porte sur **tous les rôles** du camp défense ; les retours vers le replacement (ligne 2) en font 54 % et environ la moitié de la hausse (+ 177 sur + 332 par match) : indice, pas une explication de la ligne 2. L'hypothèse, tirée des changements de rôle par cause, a la même limite.
- Deux pas regroupent plusieurs lots (`L201` et `L100a1` ; `L100b`, `L100c` et `L56b`). Désigné, un tel pas désigne le **groupe** : la dette nomme le groupe ; une seule série de plus peut le séparer.
- Un lot qui porte la moitié exacte de la hausse n'est désigné qu'une fois sur deux : « réparti » ne prouve pas l'absence d'un lot principal.
- Avant lecture : neutralité graine 1 sur les quatre moteurs, « 100 matchs appariés », empreintes des 40 matchs de la lecture par cause.

## Rejeu des face-à-face, relevé corrigé (écrit le 28/12/2026, avant l'envoi)

**Pourquoi.** Contrôle qualité, passage 1 : gestes et plongeons ratés étaient comptés depuis la prise du ballon, pas depuis le début du face-à-face ; réussite des gestes non publiée. Expert, réserve A1 : sorties inattendues du gardien (`gardien.whim`, Q8 du `L139b`) demandées à cette porte et non mesurées.
**Série.** `face2` : 300 matchs, graines 7500 à 7799, même moteur, même commande que `face`.
**Validation, sinon série refusée** : empreintes et tous les champs autres que `gestes_*`, `plongeon_rate` et `sorties` identiques au premier relevé, 300 sur 300 ; `gestes_gardien` à 0 partout ; aucune valeur corrigée au-dessus de l'ancienne ; valeurs inchangées quand le face-à-face commence avec la possession, ou sans face-à-face.
**Lecture, en information** : G1, G3, D-113 et D-116 relus à l'identique. Métrique 6 : gestes contre un défenseur une fois en face-à-face, et part réussie ; le dribble qui élimine le dernier défenseur, avant le face-à-face, n'y est pas. Sorties inattendues : occasions (gardiens d'Eccentricity au-dessus de 40 seulement) et réponses « il tente sa chance » par match, qui joue le ballon ensuite, tir de l'attaque dans les 5 s ; sous 10 cas, rapportées sans pourcentage. C'est la réponse du moteur, pas une course mesurée.
**Contrôle de sonde** : `SÉRIE POSSIBLE` (28/12/2026).
