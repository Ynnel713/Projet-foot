# L07b: Ailier intérieur en défense à trois, et pourquoi ce rôle frappe si bien

**Origine :** réserve bloquante A1 de l'expert sur le lot `v2-realisme/L07` (05/12/2026, passage 1, correctif A1(a)) : le rôle par défaut « ailier intérieur » des ailiers d'une défense à trois a été retiré du `13h` et reporté ici. Réserve A3 (hauteur du piston avec ballon) jointe pour mémoire.

**Status:** livré (08/12/2026), validé expert + QC

## Constat (mesuré au `L07`, PC, 05/12/2026)

Avec pistons et ailiers intérieurs par défaut en défense à trois (Auxerre, Nice, Lens, Rennes), les équipes touchées marquent + 0,95 ± 0,57 but par match (56 matchs rejoués) sans encaisser plus ; pistons seuls : + 0,21 ± 0,62, dans le bruit. Série de 100 matchs : buts + 0,52 ± 0,36, tirs + 0,24 ± 0,51 (bruit), **xG neutre + 0,10 ± 0,23 (bruit)**, **xG après frappe + 0,50 ± 0,39 (significatif)**, conversion + 1,4 pt. Le lieu des tirs ne s'améliore pas : c'est l'exécution de la frappe. Hypothèse de l'expert, non vérifiée : l'ailier intérieur, mieux doté en finition et sur son bon pied, prend les tirs du demi-espace à la place de profils moins bons ; principe légitime, ampleur non crédible. Fichiers : `.scratch/v2-realisme/mesures/L07-13h-*`.

## What to build

1. **Mesure d'abord** (sans effet sur le jeu) : tirs, xG neutre et xG après frappe par rôle et par poste du tireur, au banc ou dans un script de relevé ; comparaison avec et sans ailier intérieur par défaut en défense à trois.
2. Selon la mesure : corriger l'avantage du rôle s'il s'agit d'un artefact (choix du tireur, bonus de frappe), puis rétablir « ailier intérieur » par défaut pour les ailiers d'une défense à trois (`roles.BACK_THREE_DEFAULT_ROLE`), le couloir étant au piston.
3. Réserve A3 de l'expert (pour mémoire, peut rejoindre la calibration) : avec ballon, le piston ne monte que de 0,8 à 1,6 m de plus que le latéral (écart de décalage 7 m, `bloc.ROLE_PLACE_WITH_BALL`), la hauteur étant bornée par la ligne du bloc ; mesurer sa hauteur dans le dernier tiers.

## Estimation

2 h 30 (analyse 30 min, mesure 1 h, correctif 30 min, vérifications 30 min). Confiance : faible (mécanisme inconnu). Temps machine hors total : deux séries de 100 matchs (environ 19 min chacune).

## Acceptance criteria

- [x] Critères chiffrés posés au lancement, avant le code (08/12/2026 : ventilation par rôle sans effet sur le jeu ; essai A/B ; artefact si le gain d'exécution du rôle sort de la fourchette des rôles offensifs à note comparable ; buts dans le bruit ou écart expliqué et accepté ; hauteur du piston relevée ; suite complète)
- [x] Tirs et xG après frappe ventilés par rôle du tireur, avec et sans ailier intérieur (essai A/B)
- [x] Écart expliqué par la mesure par rôle et accepté par le propriétaire : + 0,60 ± 0,57 but par match, venu du volume de tirs du rôle (« Clore sans changement », 08/12/2026)
- [x] Suite complète passée, compte comparé à l'attendu
- [x] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

**Blocked by :** `L07`.

## Comments

### Mesure (08/12/2026, PC, branche `claude/v2-realisme-L07b`)

**Constat préalable.** Depuis `v2-styles-joueurs/02`, le rôle vient du style calculé : 14 clubs sur 18 alignent déjà au moins un ailier intérieur (style « ailier inversé »), dont Auxerre et Nice en défense à trois. Rétablir le rôle par défaut des ailiers en défense à trois ne toucherait qu'un joueur en Ligue 1 : l'ailier gauche de Rennes, de style « ailier classique ».

**Outils (sans effet sur le jeu).** `scripts/v2_indicators.py` : décomposition du tir (occasion, exécution, gardien) par rôle du tireur et par poste et rôle, tirs par rôle (contrés compris, penaltys exclus), note de tir moyenne par rôle. `scripts/bench_series.py` : neutralisation `L07b` (ailier intérieur joué en ailier de couloir), essai A/B.

**Série de référence (100 matchs, `mesures/L07b-actuel-100.json`).** Gain d'exécution par tir non contré : ailier intérieur + 0,013 (note de tir moyenne 62, 670 tirs), dans la fourchette des rôles offensifs (avant-centre + 0,019 à 69, buteur axial + 0,011 à 76, meneur + 0,025 à 70) ; ailier de couloir − 0,023 (note 53). xG neutre moyen par tir : 0,108 contre 0,111. Aucun avantage d'exécution propre au rôle.

**Essai A/B (`L07b-sans-ai-100.json`, comparaison `L07b-ab-comparaison.log` ; écart = avec ailier intérieur moins sans).** Buts + 0,60 ± 0,57 par match (tout juste significatif) ; tirs + 0,96 ± 0,78 par équipe (significatif) ; xG neutre + 0,13 ± 0,31, xG après frappe + 0,44 ± 0,51, buts moins xG + 0,42 ± 0,49, gain d'exécution par tir + 0,008 ± 0,015, conversion + 0,7 pt ± 1,3 (bruit). Les ailiers concernés tirent 6,7 fois par match au lieu de 4,3 (en couloir), les autres rôles à peine moins. Lecture : l'avantage vient du volume de tirs du rôle (« frappe ou combine »), pas d'un artefact de frappe ; la part au-delà de l'xG reste dans le bruit.

**Réserve A3 (hauteur du piston avec ballon, référence).** Profondeur moyenne avec ballon : piston 52,1 m (gauche) et 51,4 m (droite) contre latéral 46,1 et 48,0 m, latéral défensif 43,0 et 43,8 m : + 3,4 à + 6 m sur le latéral (0,8 à 1,6 m au `L07`). Dernier tiers non isolé.

**Tests.** Suite complète (PC, en parallèle, 3 min 52) : 4 273 passés, 5 ignorés (NLG). Code moteur inchangé : les empreintes des matchs sont celles de `main` (seuls les outils de mesure changent ; la série de référence tourne sans neutralisation).

**Décision du propriétaire (08/12/2026) : « Clore sans changement ».** Aucun correctif (pas d'artefact de frappe) ; le rôle par défaut « ailier intérieur » en défense à trois n'est pas rétabli : les styles donnent déjà le rôle (`BACK_THREE_DEFAULT_ROLE` inchangé), et il n'imposerait l'axe qu'à un ailier dont le style est « ailier classique ». L'écart de + 0,60 but par match du rôle, expliqué par son volume de tirs, est accepté.

**Durée réelle** : environ 1 h 45 (analyse 40 min, outils de mesure 25 min, lecture des séries 25 min, documentation et clôture 15 min) pour 3 h estimées au lancement (2 h 30 au ticket) : − 42 %. Cause : point 2 (correctif et rétablissement) sans objet, le rôle venant déjà des styles. Temps machine hors total : deux séries de 100 matchs (environ 10 min chacune), une suite complète (4 min).

### Passage 1 de l'expert et contrôle qualité (08/12/2026)

- Verdict expert : **APPROVED** (empreinte `c0b64e16…`). QC : **VALIDÉ** (journal, entrée `1c8e9bbc`). Clôture : **VALIDÉ**.
- A1 [FACULTATIF] : aucun test unitaire des clés par rôle de `on_shot_notes` ni de la neutralisation `L07b`.
- A2 [FACULTATIF] : hauteur du piston dans le dernier tiers toujours non isolée ; à rattacher à la calibration (`L80`).
- À surveiller (expert) : surplus de tirs du rôle « ailier intérieur » (6,7 contre 4,3 par match) à la calibration du volume de tirs par rôle.
