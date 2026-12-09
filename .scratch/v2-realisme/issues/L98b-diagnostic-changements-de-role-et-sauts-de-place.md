# L98b: Diagnostic : changements de rôle et sauts de place

**Origine :** `L98` (09/12/2026, 100 matchs, PC). Le choix A du `L98` a réglé les joueurs figés (344,6 → 41,1 par match), mais pas la distance à la place (défense placée 6,6 m, transition défensive 8,3 m ; 12 à 14 % du temps à plus de 15 m), ni le coulissement (le centre de l'équipe suit 0,19 du déplacement du ballon en largeur, sa place 0,39), ni les joueurs derrière le ballon après la perte (5,54 à + 2 s). Mesures de 10 matchs (scripts hors dépôt) : sur 5 s, les joueurs en `replacement` suivent 0,22 du déplacement du ballon quand leur place en suit 0,40 ; un joueur change de rôle **13,4 fois par minute** et de situation perçue **5,2 fois par minute** ; un quart de ces changements de situation fait **sauter sa place de plus de 9 m** (formes avec et sans ballon de `Bloc.reference`).

**Décision du propriétaire (09/12/2026) :** « Ouvre L98b en diagnostic seul, sans modification : rôle churn 13/min, situations 5/min, 1/4 des sauts >9 m, formes avec/sans ballon. Mesure par rôle et situation, avant/après, 100 matchs, avec buts/xG/tirs en transition, coulissement, distance, derrière ballon, charge/fatigue, effets attaquants/pressing. Pas de cooldown fixe ; continuité/hystérésis émergente via Decisions/Anticipation/Teamwork seulement après diagnostic. »

**What to build (diagnostic seul, moteur inchangé) :**

1. **Changements de rôle** : fréquence par joueur et par minute, par rôle quitté et rôle pris, par poste et par situation ; durée de tenue de chaque rôle ; allers-retours (rôle repris dans les 2 s) ; ce que le joueur faisait (en route vers sa place ou non) et la distance à sa place au moment du changement.
2. **Changements de situation perçue** : fréquence par joueur, paires de situations, saut de la place (`Bloc.reference`) à chaque changement, par poste ; part due au passage entre forme avec ballon et forme sans ballon ; décalage entre joueurs d'une même équipe (chacun perçoit à son délai).
3. **Effets sur le jeu**, par rôle et par situation : distance à sa place, coulissement (joueur et place, sur 2 et 5 s), joueurs derrière le ballon après la perte (+ 0 à + 5 s), buts, xG et tirs en transition, charge et fatigue (distance, sprints, accélérations, énergie en fin de match), effets sur les attaquants (appels, places en possession) et sur le pressing (presseurs, déclenchements).
4. **Avant / après** : 100 matchs sur l'état d'avant le choix A (`5e83a68`) et 100 matchs sur l'état du `L98`, mêmes graines, PC (lecture de Claude de « avant/après » : avant et après le choix A ; à corriger par le propriétaire si besoin).
5. **Rapport** : causes classées par poids, avec chiffres ; pistes de correction proposées au propriétaire, sans code. **Pas de délai fixe entre deux changements** ; une continuité ou une hystérésis, si elle est proposée, doit émerger des attributs (Decisions, Anticipation, Teamwork) et ne se décide qu'après ce diagnostic.

**Attributs concernés (lecture seulement) :** Decisions, Anticipation, Teamwork, Positioning, Work Rate. Rôle de chaque attribut et règle anti double comptage : `docs/CARTE_ATTRIBUTS_V2.md`.

**Blocked by :** aucun lot ouvert.

**Lien :** `L98` (choix A, joueurs figés), `L105` (bascule homogène à la perte), `L107` (validation géométrique), `L54` (validation de la défense), `L70` (fatigue), `L110` et `L111` (buts après une perte).

**Status:** à faire

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 30 min |
| Sonde (changements de rôle, de situation, effets) | 1 h 15 |
| Tests de la sonde | 30 min |
| Lecture des mesures et rapport | 1 h |
| Intégration et vérifications | 30 min |
| **Total** | **3 h 45** |

Confiance : moyenne (sonde du `L98` réutilisable ; la lecture des effets par rôle peut demander plusieurs passes). Temps machine à part : deux séries de sonde de 100 matchs (environ 16 min chacune, PC), deux bancs de 100 matchs s'ils manquent (environ 10 min chacun), suite complète.

## Acceptance criteria

- [ ] Sonde avec moteur inchangé (empreinte identique avec et sans sonde) et test
- [ ] Changements de rôle et de situation chiffrés par rôle, poste et situation (100 matchs par état, PC), sauts de place compris
- [ ] Distance à la place, coulissement et joueurs derrière le ballon après la perte repris avec la sonde `scripts/sonde_bloc.py` (réserve A1 de l'expert au `L98`, acceptée par le propriétaire)
- [ ] Effets chiffrés : buts, xG et tirs en transition, coulissement, distance à la place, joueurs derrière le ballon, charge et fatigue, attaquants, pressing ; avant / après le choix A
- [ ] Causes classées et pistes proposées au propriétaire, sans modification du moteur
- [ ] Suite complète passée

## Comments
