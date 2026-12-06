# L37b: Gardien : temps au sol après un plongeon

**Créé le 06/12/2026** au lancement du lot `L37` (découpage du `03d`, prévu par son estimation : « découpage à faire au lancement (portée et vitesse / temps au sol) » ; décision prise par délégation du propriétaire du 03/12/2026). Origine : ajout du 24/11/2026 au `03d` (demande du propriétaire, éléments sur le gardien, point 3). **Chantier :** `v2-attributs-restants`. **Catégorie :** exécution (arrêt, second ballon).

**Constat (06/12/2026, code de `main` après le `L37`) :** le gardien qui vient de plonger est aussitôt disponible pour le second ballon : aucun temps au sol dans `match` ni `gardien`. Agility règle depuis le `L37` la vitesse de son plongeon (`shooting.keeper_profile`), pas encore le temps pour se relever.

**What to build:**
- Après un plongeon (`ShotEvent.keeper_reaction == "plongeon"`, ou contre-pied), le gardien reste au sol un court instant, puis se relève, d'autant plus vite que son Agility est haute (carte : « gardien qui plonge et se relève vite »). Pendant ce temps, il ne se déplace pas et ne peut pas jouer le ballon (second ballon, reprise).
- Effet attendu : le second ballon après un arrêt repoussé devient une vraie occasion ; le double arrêt reste possible pour un gardien explosif.
- Même loi pour l'évaluation d'un tir sur second ballon (le tireur voit le gardien au sol) et pour la résolution.

**Constantes à proposer avant le code** (ordres de grandeur, chiffres réels à rechercher) : temps au sol d'environ 0,8 s à Agility 65, pente par point d'Agility, bornes.

**Mesures :** série avant / après de 100 matchs ; indicateurs du `L37` : buts sur second ballon (10 s après un arrêt repoussé), arrêts relâchés ; scène : tir repoussé puis reprise immédiate, gardien à Agility 25 contre 85.

**Hors périmètre :** portée en hauteur (`v2-realisme/05f`), sorties sur centres (`03a`), taille du gardien (reportée au ticket de la hauteur du tir, `L34`).

**Attributs :** Agility (second rôle du gardien, même attribut que la vitesse du plongeon : deux effets distincts, à inscrire à la carte).

**Blocked by :** `L37` (livré).

**Bloque :** `L80` (tout ce qui change le jeu passe avant la calibration, règle du 22/11/2026).

**Status:** à faire (constantes à proposer avant le code)

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 20 min |
| Développement | 35 min |
| Tests | 25 min |
| Intégration et vérifications | 25 min |
| **Total (travail effectif)** | **1 h 45** |

Confiance : moyenne (état du gardien au sol à ajouter dans `match`, sans équivalent actuel). Temps machine hors total : série de 100 matchs avant et après (≈ 20 min chacune), suite complète (≈ 4 min).

## Acceptance criteria

- [ ] Constantes proposées au propriétaire avant le code
- [ ] Scène : gardien à terre après un plongeon, reprise immédiate : marquée contre Agility 25, arrêtée (double arrêt) contre Agility 85
- [ ] Série avant / après sur la même machine ; buts sur second ballon mesurés
- [ ] Suite complète passée, compte comparé à l'attendu

## Comments
