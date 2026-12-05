# L07b: Ailier intérieur en défense à trois, et pourquoi ce rôle frappe si bien

**Origine :** réserve bloquante A1 de l'expert sur le lot `v2-realisme/L07` (05/12/2026, passage 1, correctif A1(a)) : le rôle par défaut « ailier intérieur » des ailiers d'une défense à trois a été retiré du `13h` et reporté ici. Réserve A3 (hauteur du piston avec ballon) jointe pour mémoire.

**Status:** à faire

## Constat (mesuré au `L07`, PC, 05/12/2026)

Avec pistons et ailiers intérieurs par défaut en défense à trois (Auxerre, Nice, Lens, Rennes), les équipes touchées marquent + 0,95 ± 0,57 but par match (56 matchs rejoués) sans encaisser plus ; pistons seuls : + 0,21 ± 0,62, dans le bruit. Série de 100 matchs : buts + 0,52 ± 0,36, tirs + 0,24 ± 0,51 (bruit), **xG neutre + 0,10 ± 0,23 (bruit)**, **xG après frappe + 0,50 ± 0,39 (significatif)**, conversion + 1,4 pt. Le lieu des tirs ne s'améliore pas : c'est l'exécution de la frappe. Hypothèse de l'expert, non vérifiée : l'ailier intérieur, mieux doté en finition et sur son bon pied, prend les tirs du demi-espace à la place de profils moins bons ; principe légitime, ampleur non crédible. Fichiers : `.scratch/v2-realisme/mesures/L07-13h-*`.

## What to build

1. **Mesure d'abord** (sans effet sur le jeu) : tirs, xG neutre et xG après frappe par rôle et par poste du tireur, au banc ou dans un script de relevé ; comparaison avec et sans ailier intérieur par défaut en défense à trois.
2. Selon la mesure : corriger l'avantage du rôle s'il s'agit d'un artefact (choix du tireur, bonus de frappe), puis rétablir « ailier intérieur » par défaut pour les ailiers d'une défense à trois (`roles.BACK_THREE_DEFAULT_ROLE`), le couloir étant au piston.
3. Réserve A3 de l'expert (pour mémoire, peut rejoindre la calibration) : avec ballon, le piston ne monte que de 0,8 à 1,6 m de plus que le latéral (écart de décalage 7 m, `bloc.ROLE_PLACE_WITH_BALL`), la hauteur étant bornée par la ligne du bloc ; mesurer sa hauteur dans le dernier tiers.

## Estimation

2 h 30 (analyse 30 min, mesure 1 h, correctif 30 min, vérifications 30 min). Confiance : faible (mécanisme inconnu). Temps machine hors total : deux séries de 100 matchs (environ 19 min chacune).

## Acceptance criteria

- [ ] Critères chiffrés posés au lancement, avant le code
- [ ] Tirs et xG après frappe ventilés par rôle du tireur, avant et après
- [ ] Avec ailiers intérieurs par défaut en défense à trois : buts par match et buts des équipes touchées dans le bruit de la série, ou écart expliqué par la mesure par rôle et accepté par le propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

**Blocked by :** `L07`.

## Comments
