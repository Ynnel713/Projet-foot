# 25d: Décrochage : les joueurs derrière ou à hauteur du ballon se proposent aussi

**Chantier :** `v2-realisme` (demande du propriétaire du 14/11/2026 : jeu sans ballon et placement dynamique comme cœur du jeu ; audit de la roadmap du même jour). **Priorité :** P1. **Catégorie :** décision.

**Constat vérifié (14/11/2026) :** `cerveau._call_rank` exclut tout joueur qui n'est pas devant le ballon, et les rôles défensifs (défenseur central, sentinelle, récupérateur, regista) ne sont dans aucune liste d'appelants. Un milieu défensif ne décroche donc jamais pour aider un porteur en difficulté ; le seul décrochage possible est le tiers arrière de la grille d'Off the Ball, pour des joueurs déjà devant le ballon.

**What to build:** un décrochage, qui étend la sélection « vers le porteur » du 25c (même mécanisme, pas un second rôle concurrent) : ouvert aux milieux (tous rôles) et aux attaquants pivots, et aux défenseurs en phase de construction (25b), quand le porteur a moins de solutions que le seuil validé ou qu'il est pressé. Plafond séparé de celui des appels vers l'avant (un ou deux décrochages à la fois, valeur validée), pour ne pas vider la profondeur. Le joueur qui décroche entraîne ou non son marqueur : c'est le marqueur (`defense.py`) qui décide, rien n'est scripté.

**Ajout du 24/11/2026 (demande du propriétaire du 24/11/2026, éléments sur les duels et le jeu de corps, point 1 « préparation avant la réception »).** Le pivot qui décroche choisit son intervalle (entre les lignes, dans le dos d'un milieu, ou au contact d'un défenseur central pour le fixer) et adapte sa course pour que la ligne de passe ne soit pas coupée (lignes qui se ferment, `33`). La réception elle-même et ses issues sont aux `10l` et `04s`.

**Attributs :** contexte proposé « décrocher » (décision) : Off the Ball 0,5 ; Teamwork 0,3 (accepter de quitter sa place) ; Decisions 0,2 (moment) (proposé au lot `v2-attributs-contextes/L14`, 07/12/2026 ; poids à valider à l'ouverture du ticket, règle anti double comptage de `docs/CARTE_ATTRIBUTS_V2.md`). Ligne précédente : « Off the Ball (moment, rayon existant), Teamwork (accepter de quitter sa place ; rayon existant de tolérance). Pas de nouvel effet attendu. ».

**Blocked by:** 25a, 25b, 25c. → lots : `L45`

**Bloque :** 25f, 25h. → lots : `L49`

**Ticket 24 en cours :** toute courbe d'attribut de ce ticket passe par `success_probability` / `duel_probability`, dont la forme change au 24 ; les constantes de niveau sont proposées après la livraison du 24.

**Status:** fusionné dans `L46` (04/12/2026, `.scratch/v2-realisme/issues/L46-decrochage-et-dezonage.md`, décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)) ; statut précédent : à faire (constantes à proposer avant le code)

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 20 min |
| Développement | 40 min |
| Tests unitaires et comportementaux | 30 min |
| Intégration et vérifications | 15 min |
| **Total (travail effectif)** | **1 h 45** |

Confiance : moyenne. Hypothèses : extension de la sélection du 25c dans `_runs_or_holds` ; pas de changement du 02g pour les appels vers l'avant.
Temps machine, non compté : suite complète ; mesure 50 matchs.

## Tests

- **Comportementaux :** central porteur pressé sans solution : la sentinelle décroche ; Off the Ball 99 contre 11 : délai et part de décrochages utiles (passe reçue).
- **Statistiques (50 matchs) :** décrochages par match et par poste, passes reçues après décrochage, appels vers l'avant (pas de baisse au-delà de la marge validée).

## Acceptance criteria

- [ ] Constantes produit et chiffres réels (sourcés ou « non trouvé ») validés par le propriétaire avant le code
- [ ] Décrochage déclenché seulement quand le porteur manque de solutions ou est pressé (test)
- [ ] Appels vers l'avant par match dans la marge validée par rapport à avant
- [ ] Rayon des attributs conforme à `docs/CARTE_ATTRIBUTS_V2.md`, sans double comptage ; test de rayon à jour
- [ ] Durée réelle relevée, comparée à l'estimation et expliquée si l'écart dépasse 30 % (rapport de clôture et `docs/agents/suivi-estimations.md`)
- [ ] Déterminisme à graine fixée : mêmes empreintes sur deux exécutions
- [ ] Suite V2 verte ; V1 inchangée ; compte de la suite complète comparé à l'attendu de `CLAUDE.md`
