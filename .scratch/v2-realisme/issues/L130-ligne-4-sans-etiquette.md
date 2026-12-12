# L130: Ligne 4 de la porte A : la sonde ne lit plus l'étiquette « tenir sa place » (outillage, sans code moteur)

**Origine :** réserve A3 du `L128`, reformulée par le propriétaire le 12/12/2026 (`docs/agents/portes.md`, dette n° 12) ; constat du `L129` (point 1). Décision du propriétaire du 12/12/2026 : « Décision outillage ligne 4 : ticket séparé, pas dans L129 » ; « Court, à faire avant la porte D, en parallèle ou juste après L129 ».

**What to build :** outillage de mesure, **aucune modification de `v2engine/`**. La ligne 4 (cibles à 10 m/s ou plus, camp défense) compte les sauts de cible au-delà du déplacement légitime. `_legit` (`scripts/sonde_trace_sans_ballon.py:558`) prend le déplacement du joueur comme légitime quand l'action affichée est « tenir sa place », et celui de sa place sinon. L'action affichée vient de `holds_place`, qui lit la tolérance de Teamwork (2 à 9 m) : la métrique dépend donc de Teamwork, et ne mesure pas la même chose avant et après le `L128`. Corriger `_legit` pour qu'il se règle sur le rôle et la cible réelle (cible égale à la place, ou à la position du joueur), sans lire l'étiquette. Relire de même les autres filtres sur l'action dans les sondes (`sonde_figes`, `sonde_suivi_place`) et dire s'ils servent une porte.

**Blocked by :** — (peut se faire en parallèle du `L129`, sur un autre chantier de fichiers). **Bloque :** la porte D (`L124`), pour la ligne 4.

**Status:** à faire

## Estimation

À établir au lancement (ordre de grandeur : 1 h de travail + clôture allégée 40 min ; temps machine : ligne 4 rejouée avant et après le `L128` avec la sonde corrigée, environ 25 min). Confiance : faible.

## Acceptance criteria

- **Classification** : local (outillage de mesure) ; aucun fichier de `v2engine/` dans le diff.
- **Critère d'arrêt** : la ligne 4 ne lit plus ni `holds_place` ni la tolérance ; test unitaire qui le fixe (même relevé pour Teamwork 11 et 99 à comportement égal).
- [ ] Ligne 4 rejouée avec la sonde corrigée, avant (`d35176f`) et après le `L128`, PC, graines 0 à 99 ; écart rapporté, nouvelle référence de la porte D écrite dans `portes.md`

## Comments
