# AM-02b — Un seul gardien titulaire (composition) — 1 h 20 (moyenne)

**Status:** livré (03/12/2026), validé expert + QC

Chantier : `.scratch/ecran-avant-match/spec.md`. Ouvert le 02/12/2026 par la réserve A1 d'AM-02, acceptée par le
propriétaire (« Oui, j'accepte A1 ») : à traiter avant AM-07.

> En-tête restauré le 03/12/2026 : le fichier avait été commité vide dans `8f59f44` (réécriture fautive du script de
> création) ; texte identique à celui rédigé à la création du ticket, le 02/12/2026, avant le code.

- **Objectif** : qu'aucune équipe n'aligne un gardien dans le champ.
- **En clair** : l'Espagne titularise David Raya, gardien, en latéral droit (n° 5), car son effectif n'a aucun latéral
  droit. Le dernier recours de `_assign_slots` (`src/ligue1sim/lineup.py`) complète une place vide avec le meilleur
  joueur restant, quel que soit son poste. En V2, l'Espagne encaisse alors environ deux fois plus de buts (Espagne –
  Angleterre, 3 graines, PC : 4-18, 5-13, 3-15 ; sans Raya : 2-9, 4-7, 4-8).
- **Tâches** :
  - Dernier recours (`backfill`) : exclure les gardiens d'une place qui n'est pas celle du gardien.
  - Vérifier l'effet sur le V1 (`lineup.py` sert aussi au moteur Poisson et à la force des équipes).
  - Docstrings de `nations.py` (« 23/23 ») et tableaux de `docs/ETAT_ACTUEL.md` et `PROJET_SIMULAFOOT.md` : les
    sélections comptent 18 joueurs (« COMPLET (18/18) »), réserve A4 facultative de l'expert.
- **Critères** : au plus un gardien titulaire sur les 91 sélections et les 214 clubs ; compositions des 214 clubs
  identiques à avant ; Espagne à 11 titulaires avec un seul gardien.
- **Tests** : pytest du dernier recours (effectif sans latéral droit, deux gardiens) et du compte de gardiens titulaires
  sur toutes les équipes ; série Espagne – Angleterre avant/après (quelques graines).
- **Estimation** : analyse 15 min, développement 20 min, tests 25 min, vérifications 20 min ; total 1 h 20 (moyenne).
  Temps machine : suite complète environ 2 min 30, quelques matchs de 90 min environ 2 min en parallèle (PC).
- **À surveiller ensuite** : buts par match des sélections sur une vraie série (6 à 12 sur 6 matchs d'AM-02, clubs
  environ 5,4).

## Livré (03/12/2026)

- `src/ligue1sim/lineup.py`, `_assign_slots`, dernier recours : un gardien ne pourvoit qu'une place de gardien ; pour
  une place de champ, le meilleur joueur de champ restant. Un gardien n'y reste candidat que s'il ne reste que des
  gardiens (11 joueurs alignés quand l'effectif le permet, comportement historique). Ordre des notes inchangé.
- Même règle dans le repli par quotas (`_select_by_group_quota`, dispositif absent de l'onglet) : si un gardien est
  déjà aligné, les joueurs de champ restants passent avant un second gardien (tri stable).
- « 23/23 » remplacé par 18/18 : docstrings de `nations.py`, `coaches.py`, `api/routers/leagues.py` ; tableaux de
  `docs/ETAT_ACTUEL.md` et `PROJET_SIMULAFOOT.md` (réserve A4 d'AM-02).
- Tests : `tests/test_lineup.py` (3 : gardien jamais dans le champ, gardien en champ seulement s'il ne reste personne,
  repli par quotas ; les deux premiers concernés échouent sur l'ancien code) ; `tests/test_api_v2_nations.py` (1 : un
  seul gardien titulaire dans les 214 clubs et les 91 sélections, Espagne comprise).

## Résultats (PC, 03/12/2026)

- **Compositions avant/après** (relevé de toutes les compositions : 945 équipes de `load_all_clubs` et des sélections
  complètes ou non, chaque dispositif de l'onglet + 4-4-2, 4-3-3, 5-3-2 par quotas, la composition retenue, et la
  composition retenue avec chaque titulaire indisponible tour à tour) : 5 927 compositions communes, 21 différentes,
  toutes en sélection (Espagne 12, Italie 4 avec un titulaire indisponible, Russie 5, incomplète donc hors jeu). **Aucune
  composition de club ne change**, avec ou sans indisponible : le V1 des clubs est intact. **Effet V1 voulu** : la composition V1 de l'Espagne (toujours) et de
  l'Italie (Locatelli, Barella, Orsolini ou Tonali indisponible) change, donc leurs résultats V1 en Coupe du Monde et
  en Compétition Perso ; la note défensive (`def_rating`) ne compte plus un gardien. Chaque écart remplace un
  second gardien (Raya, Carnesecchi, Haikin) par un joueur de champ (Dani Olmo pour l'Espagne).
- **Gardiens titulaires** sur les mêmes 6 552 compositions : avant, 21 à deux gardiens ; après, 0. 43 compositions
  restent sans gardien, inchangées : Zimbabwe et Jamaïque, sélections incomplètes sans gardien dans l'effectif, hors jeu.
- **Matchs de 90 min** (mêmes graines qu'AM-02) : France – Brésil 6-0 et Maroc – Japon 2-6, empreintes identiques à
  AM-02 (`38237ef520d9d663`, `50be17f2c33fd915`) ; Espagne – Angleterre 4-8 (3-15 avant), deux exécutions, empreinte
  `896501a2aabbb033` identique. Contre-épreuve sur 3 graines : 2-9, 4-7, 4-8 (avant : 4-18, 5-13, 3-15), égale à celle
  « sans Raya » d'AM-02.
- Suite complète : 3 894 passés, 5 ignorés (NLG), 0 échec, 2 min 22 en parallèle.
- Reste à surveiller : les matchs de sélections marquent toujours 6 à 12 buts sur ces 6 matchs (clubs : environ 5,4,
  `v2-realisme/44`) ; à mesurer sur une vraie série.
- Scripts de mesure hors dépôt (scratchpad de la session) : `am02b_compos.py`, `am02b_diff.py`, `am02b_gardiens.py`,
  `am02_matchs.py`, `am02_espagne.py`.

## Comments

- 03/12/2026, passage 1 : expert INCONCLUSIVE : fichier ticket vide (commité vide dans `8f59f44` par une réécriture
  fautive du script de création), donc sans critères ; aucune réserve technique sur le code. En-tête restauré, effet V1
  explicité ; code inchangé.
- 03/12/2026, passage 2 : expert APPROVED (A1 facultative : le test d'un seul gardien échouera si une future sélection
  complète n'a aucun gardien, signal voulu) ; QC VALIDÉ (relevé non reproduit, scripts hors dépôt) ; clôture VALIDÉ.
- Durée : travail effectif environ 1 h 15 pour 1 h 20 estimées (− 6 %) ; temps machine à part : relevés de
  compositions, 12 matchs de 90 min (environ 3 min 30 en parallèle), une suite (2 min 22).
- À surveiller (expert et QC) : buts par match des sélections, sur une vraie série (`bench_series`) avant AM-07 ou
  dans un ticket V2 dédié.
