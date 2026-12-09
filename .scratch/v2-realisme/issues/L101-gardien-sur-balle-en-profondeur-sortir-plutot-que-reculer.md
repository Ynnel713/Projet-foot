# L101: Gardien sur balle en profondeur : sortir plutôt que reculer

**Lot créé le 09/12/2026** (visionnage d'un match par le propriétaire : incohérences jugées rédhibitoires ; propositions de tickets analysées et tranchées par Claude, confrontées au code réel). Constat à l'écran : sur une balle en profondeur trop longue pour l'attaquant, le gardien, plus avancé que lui et plus près du ballon, recule au lieu de sortir.

**Ce qui existe déjà, lu dans le code (09/12/2026), à confirmer par le diagnostic :**

- La sortie sur ballon libre existe (`gardien.SORTIE`, tickets `03d`, `L35`, `L35b`) : course comparée au point de contact, marge de sortie selon Rushing Out (0,80 s à 25, 0,15 s à 90), distance maximale de sortie, sortie engagée sans demi-tour, sorties inattendues selon Eccentricity.
- Causes possibles à départager : la passe en vol n'est pas encore un « ballon libre » pour le gardien (il attend qu'elle retombe), la distance maximale de sortie est trop courte pour un gardien déjà avancé, ou la marge de sortie le fait renoncer quand l'attaquant est encore loin derrière.

**What to build :**

1. **Diagnostic d'abord (mesure, jeu inchangé)** : balles en profondeur dans le dos de la défense où le gardien est le premier au ballon d'après les temps de course ; pour chacune, décision du gardien (sortir, rester, reculer), cause du refus, issue (ballon au gardien, à l'attaquant, en touche ou en sortie de but). Repère réel à rechercher (part des ballons en profondeur interceptés par le gardien).
2. **Correction selon la cause, proposée au propriétaire** : le gardien qui gagne la course au point de chute sort dès que la passe part (lecture selon Anticipation), sans reculer d'abord ; Rushing Out règle toujours jusqu'où il ose aller.
3. **Reculer reste possible** quand l'attaquant gagne la course : le gardien se replace alors pour le face-à-face (`L100`).

**Attributs :** Rushing Out (tendance), Anticipation (lire la passe), Acceleration et Pace (course), Decisions. Rayons existants. Rayons et règle anti double comptage : `docs/CARTE_ATTRIBUTS_V2.md`.

**Blocked by :** aucun lot ouvert.

**Lien :** `L35`, `L35b` (sorties, livrés), `L100` (face-à-face si l'attaquant gagne), `L51` (profondeur tenue par les centraux), `L67` (fautes du gardien sur ballon libre).

**Bloque :** `L80`.

**Status:** à faire

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 30 min |
| Diagnostic (mesure) | 40 min |
| Développement | 45 min |
| Tests | 30 min |
| Intégration et vérifications | 35 min |
| **Total** | **3 h 00** |

Confiance : moyenne. Temps machine à part : série diagnostic de 100 matchs, série avant/après de 100 matchs (environ 10 min chacune, PC), suite complète.

## Acceptance criteria

- [ ] Diagnostic rapporté (100 matchs, PC) : décisions du gardien sur les balles en profondeur qu'il gagnerait à la course, causes des refus ; repère réel sourcé ou « non trouvé »
- [ ] Cause et correction validées par le propriétaire avant le code
- [ ] Scène : passe longue dans le dos, gardien à 18 m de son but, attaquant 6 m derrière le point de chute : le gardien sort et prend le ballon ; attaquant devant : le gardien reste pour le face-à-face
- [ ] En match (100 matchs, PC) : plus de gardien qui recule quand il gagne la course (seuil posé après le diagnostic) ; buts et sorties de but dans le bruit ou écart expliqué
- [ ] Déterminisme à graine fixée (deux exécutions, PC) ; suite complète passée

## Comments

