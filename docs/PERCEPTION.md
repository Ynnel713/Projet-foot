# Perception du joueur — spécification (PER-01)

Créé le 17/12/2026 (DEC-091), lot `methode/PER-01` (4 h), section « Outillage et méthode ». **Statut : spécification à compléter par le lot** (audit en lecture seule, aucun code moteur). Les correctifs déclenchés par l'audit viennent en partie 3 de la revue de la feuille de route, chacun dans sa phase.

**Pourquoi :** la perception est citée dans les tickets sans être spécifiée. Au `L53c`, « les défenseurs qui traînent derrière la ligne ne sont pas dus à cette montée mais à celle d'avant la passe » ; au `L51c`, « la ligne ne voit que par ses yeux ; partager la vue de toute la ligne la rendrait omnisciente ». Sans une définition écrite de ce que voit chaque joueur, toute correction de ligne, de bloc ou de pressing risque d'être une rustine (`CLAUDE.md`, « Aucune rustine »).

**Règle visée :** un comportement ne lit que ce que son joueur perçoit, avec le délai et la précision de ses attributs ; une grandeur d'équipe n'est lue que si elle est communiquée (et la communication est un attribut : Communication du gardien, Leadership, Teamwork), jamais par omniscience.

## 1. Ce que chaque joueur perçoit

| Objet | Grandeurs | État au 17/12/2026 (à vérifier par l'audit) |
|---|---|---|
| Ballon | position ; vitesse ; trajectoire et point de chute s'il est en vol | à lire dans le code : point de réception connu d'avance ou estimé ? |
| Coéquipiers | position, vitesse | perception « à un seul regard » relevée au `L51c` (vue rafraîchie 1,05 fois par minute) |
| Adversaires | position, vitesse, orientation | position perçue de l'attaquant surveillé au `L53b` |
| Places | place de bloc, place propre, ligne de hors-jeu | à classer : grandeur calculée pour le joueur (variable d'équipe) ou perçue ? |
| Match | score, temps, consignes | connus de tous (acceptable : affichés et communiqués) |

## 2. Avec quel délai

Temps de réaction selon Anticipation (et Decisions pour le choix) ; reprendre la formule en place pour la perte du ballon (`L105`, médiane 0,7 s, premier pas dans une fenêtre de 0,9 s) et pour le délogement du titulaire (`L117`). **À écrire par le lot :** la formule exacte, son fichier et sa ligne, et la liste des comportements qui ne la lisent pas (réaction instantanée).

## 3. Avec quelle précision

Erreur selon Vision, Positioning, Teamwork ; reprendre l'erreur de placement en place (`L116` : erreur de Positioning qui glisse d'un tirage au suivant ; écart moyen à sa place 5,8 m). **À écrire par le lot :** formule, fichier et ligne ; grandeurs perçues sans erreur.

## 4. Avec quel champ

Champ de vision : cône frontal, regard par-dessus l'épaule (scans, Vision : `scan.scan_rate_per_s`), angle mort dans le dos (28,3 % au `L51c`).

**Question ouverte (à trancher par le propriétaire après l'audit) :** le défenseur de la dernière ligne voit-il la ligne de hors-jeu comme une variable d'équipe, ou doit-il tourner la tête pour la lire ? Position du lot attendue avec les deux lectures et le code lu.

## 5. Audit (sonde en lecture seule)

Pour chaque comportement de défense collective — bloc, hauteur de ligne, pressing (presseur, suiveurs, contre-pressing), couverture de la profondeur, marquage, retour à sa place, repli — lister les variables lues et classer chacune :

- `perçu direct` : le joueur la voit à l'instant, dans son champ ;
- `perçu avec délai` : vue après son temps de réaction ou à son dernier regard ;
- `variable d'équipe non perçue` : calculée pour l'équipe et donnée au joueur sans canal de communication ;
- `omniscient` : grandeur que le joueur ne peut pas voir (point de réception futur exact, position d'un joueur dans son dos non scanné, intention adverse).

Exemples à trancher en premier : `L51b` (la dernière ligne pendant une passe : lit-elle le point de réception ou le ballon ?) ; `L53b` (le trois-quarts lit-il la position de l'attaquant ou sa trajectoire ?) ; `L135` (le joueur qui tient sa place lit-il la vitesse de sa place ?).

Sortie : `.scratch/v2-realisme/mesures/per-01-audit.md`, un tableau par comportement à quatre colonnes (variable lue, fichier et ligne, classe, exemple concret). La sonde est un script de `scripts/` en lecture seule (inspection du code ou trace d'un match court), jamais un changement de `v2engine/`.

## 6. Ce que PER-01 ne fait pas

- Aucun correctif : chaque `omniscient` ou `variable d'équipe non perçue` devient au plus une proposition de ticket, rangée dans sa phase (partie 3).
- Aucune nouvelle couche (registre `docs/REGISTRE_COUCHES_V2.md` inchangé par ce lot).
