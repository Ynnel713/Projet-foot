# L100a1: Face-à-face : engagement du gardien et plongeon dans les pieds

**Lot créé le 09/12/2026**, par découpage du `L100` selon le cahier des charges du propriétaire et sa revue du découpage (09/12/2026, recopiés dans le `L100`). Premier lot du face-à-face : le défaut le plus visible (le gardien « traversé » par un attaquant qui conduit tout droit). La faute et le penalty sont au `L100a2`.

**Ce qui existe déjà, lu dans le code (09/12/2026) :**

- Le gardien avance sur la bissectrice en face-à-face (`gardien.FACE_A_FACE`, `03e`, `L35`).
- Il n'est pas un adversaire du duel balle au pied : contournement et crochet l'excluent (`duel.take_on_defender`, `poste != "GK"`).
- Il reste candidat au tacle des joueurs de champ (`match._step_ball`) : Aggression pour la tentative, Tackling pour l'issue ; les gardiens n'ont pas de note Tackling dans les données. Chiffres : diagnostic du `L100`.

**What to build :**

1. **Le gardien entre dans le scoring des gestes du duel** comme un défenseur (contournement `L18a`, crochet `L19`) : à la place de Tackling, One on Ones (issue) et Anticipation (lecture du geste, contexte existant) ; portée du geste contre le gardien plus longue que contre un joueur de champ (il faut le passer avant qu'il plonge).
2. **Engagement du gardien** : distance d'engagement `d_commit` et probabilité d'engagement qui monte à mesure que l'attaquant approche. Rien n'est « à coup sûr ».
3. **Plongeon dans les pieds**, geste propre au gardien, avec ses issues (liste ci-dessous) ; un plongeon raté laisse le gardien au sol (durée au `L37b`).
4. **Le gardien n'intervient plus par le tacle des joueurs de champ** (ni Tackling ni Aggression).
5. **Hors surface** : même logique au pied, sans mains (plongeon au sol, pas de prise : « capté » devient « repoussé ») ; le reste du gardien hors surface est au `L102`.
6. **Machine à états** : `ballon libre → course gardien/attaquant (L101) → contrôle → face-à-face`. Le face-à-face ne s'évalue que si l'attaquant a le ballon.

**Attributs, par rôle (revue du propriétaire, point 3) :**

| Rôle | Attributs |
|---|---|
| distance d'engagement `d_commit` | Positioning, Rushing Out, Decisions, Composure |
| issue du plongeon (gardien) | One on Ones, Reflexes, Agility |
| issue du plongeon (attaquant) | Dribbling, Composure, Agility |
| volume du plongeon (allonge) | Aerial Reach, Agility |
| timing (tardif : faute, au `L100a2`) | Composure, Decisions |
| geste contre le gardien | Dribbling (attaquant) contre One on Ones, lecture par Anticipation (gardien) |

Agility joue déjà dans la rotation (`07f`) et Composure dans le tir : la règle anti double comptage (`docs/CARTE_ATTRIBUTS_V2.md`) est vérifiée avant le code et chaque dérogation est notée ici pour l'expert.

**Issues du face-à-face (8 catégories, mesurées au `L106`) :** capté ; repoussé (axe ou latéral) ; dévié en corner ; faute → penalty (au `L100a2`) ; raté → gardien au sol (`L37b`) ; but ; tir à côté (ou arrêté) ; passe ou feinte ratée.

**Constantes proposées (figées avant le code, délégation du propriétaire du 08/12/2026 ; à confirmer par le diagnostic du `L100` et ajustables une fois, avec justification, après la série avant/après) :**

- Note normalisée `r(x) = (x - 55) / 44`, bornée -1 à 1.
- `d_commit = 2,5 m + 0,8 m x r(Rushing Out) - 0,4 m x r(moyenne Decisions, Composure)` : le gardien qui ose sort plus tôt, le lucide plus tard et mieux ; Positioning réduit la dispersion de `d_commit` (écart type 0,6 m à 11, 0,4 m à 55, 0,2 m à 99), tirée une fois par face-à-face.
- Taux d'engagement : nul au-delà de `d_commit + 1,5 m`, puis monte linéairement jusqu'à 6 par seconde à `d_commit` et en deçà.
- Portée du plongeon : 2,0 m (au lieu de 1,5 m du tacle), + 0,2 m x r(moyenne Aerial Reach, Agility) : le gardien « prend un maximum de place ».
- Chance de gagner le plongeon : courbe de duel partagée, gardien (One on Ones 0,5 ; Reflexes 0,25 ; Agility 0,25) contre attaquant (Dribbling 0,5 ; Composure 0,25 ; Agility 0,25), centrée sur 0,60 à notes égales ; x 0,8 si l'attaquant est encore à plus de 2 m (parti trop tôt, l'attaquant l'évite), x 0,9 s'il est à moins de 0,8 m (trop tard).
- Plongeon gagné, dans la surface : capté 45 %, repoussé dans l'axe 20 %, repoussé latéralement 20 %, dévié en corner 15 %. Hors surface : capté devient repoussé.
- Plongeon raté : l'attaquant garde le ballon, le gardien est au sol 1,5 s (valeur provisoire jusqu'au `L37b`).
- Geste contre le gardien : possible jusqu'à `d_commit + 1,5 m` du gardien (au lieu de 2 m) ; mêmes formules que contre un défenseur, One on Ones à la place de Tackling.
- **Distribution cible des issues** (face-à-face où le gardien est engagé) : capté 15 à 25 % ; repoussé 10 à 20 % ; corner 3 à 8 % ; penalty 5 à 10 % (après le `L100a2`) ; but 30 à 50 % ; tir à côté 10 à 20 % ; passe ou feinte ratée 5 à 15 %. Refus : {80 % arrêt, 20 % but} ou {100 % but}.
- **Conversion cible**, tranchée par le propriétaire le 09/12/2026 : 45 à 50 % quand le gardien est avancé au contact ; 30 à 40 % quand il est sur sa ligne, angle fermé (ce second repère vient de la conversion des « grosses occasions » d'Opta, pas d'une mesure de face-à-face).

**Blocked by :** `L37b` (temps au sol : spec et constantes verrouillées avant ce lot), `L101` (décision du propriétaire du 09/12/2026). Ordre : `L37b` → `L101` → `L100a1` → `L100a2` → `L100b` → `L100c` → `L106` → `L100d`. La durée au sol provisoire ci-dessus est remplacée par celle du `L37b`.

**Lien :** `L100a2` (faute, penalty), `L102` (hors surface), `L93` (déviation, ballon touché d'abord), `L74` (Bravery), `L106` (validation), `L100b`, `L100c`, `L100d`.

**Bloque :** `L100a2`, `L100b`, `L80`, `L84`.

**Dette portée :** D-83, occasions trop faciles (`docs/DETTES.md`, `CAL-BLANC`) : 17,0 % des tirs marquent, contre environ 11 % au réel ; cause déduite, non mesurée. Rendez-vous : porte 3 (`L106`).

**Status:** à faire

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 25 min |
| Développement | 1 h 30 |
| Tests | 40 min |
| Intégration et vérifications | 40 min |
| **Total** | **3 h 15** |

Confiance : moyenne (point délicat : plongeon et gestes contre le gardien sans casser les sorties du `L35`). Temps machine à part : série avant/après de 100 matchs (environ 10 min chacune, PC), suite complète.

## Acceptance criteria

- [ ] Constantes ci-dessus confirmées par le diagnostic du `L100`, dérogations à la règle anti double comptage notées
- [ ] Scène : porteur seul qui conduit droit sur le gardien : issues variées sur 1 000 tirages, aucune issue certaine ; avec un geste, réussite selon Dribbling contre One on Ones
- [ ] Le gardien n'utilise plus Tackling ni Aggression pour intervenir sur le porteur (test)
- [ ] En match (100 matchs, PC, avant/après) : les 8 métriques du `L106` ; distribution des issues dans la cible, ni {80 % arrêt, 20 % but} ni {100 % but} ; plus de gardien dépassé de près sans geste ; buts dans le bruit ou écart expliqué
- [ ] Le gardien qui hésite au face-à-face (un pas puis retour, environ 4 par match) et le gardien en mouvement au tir font partie des issues mesurées ; si la cause est le défenseur qui entre et sort de la zone de gêne, elle se corrige dans ce lot (constat du `L155`, fusionné le 17/12/2026, DEC-085)
- [ ] D-83 rapportée avant/après, en témoin et jamais en cible (règle d'or) : buts par tir, nombre de tirs, part des tirs de près (16 m), face-à-face par match ; dette relue et son statut écrit dans `docs/DETTES.md`
- [ ] Déterminisme à graine fixée (deux exécutions, PC) ; suite complète passée

## Comments

