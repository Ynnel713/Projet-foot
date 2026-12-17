# 10: Attaquants (2) : faux neuf et renard des surfaces

**Chantier :** `v2-styles-joueurs`. **Priorité :** P2. **Catégorie :** comportement.

**Status:** ouvert (05/12/2026, chantier validé par le propriétaire) ; **reporté après la calibration** — décision du propriétaire du 17/12/2026 (DEC-082)

**Catalogue redéfini par le propriétaire le 05/12/2026** (19 styles, qui est le joueur et non une consigne d'équipe, `spec.md`) : ce ticket est mis à jour en conséquence.

**En clair :** le faux neuf, attaquant passeur et technique, seul en pointe, décroche entre les lignes pour toucher le ballon et lancer les ailiers ; dans une équipe à deux attaquants, il joue en second attaquant derrière l'autre. Le renard des surfaces, finisseur qui sent le jeu, reste dans la surface sur la ligne du dernier défenseur et attend le ballon au lieu de décrocher. (L'attaquant pressant est retiré : le pressing est une consigne d'équipe, pas un profil, décision du propriétaire du 05/12/2026.)

**What to build :**
1. Faux neuf : seul attaquant de la composition → place avec ballon entre les lignes adverses en possession installée, libéré de la règle de l'attaquant de pointe (`09f`) quand son équipe a le ballon ; deux attaquants → comportement du second attaquant. Premier exemple d'**expression selon le dispositif** (principe 6 de `spec.md`).
2. Renard des surfaces : place avec ballon dans la surface (rôle « buteur axial » du moteur), attaque du premier poteau et des ballons repoussés (`attaque_surface`). La finition reste à Finishing et Composure (R1).

## Acceptance criteria
- [ ] Deux séries avant/après de 100 matchs, une par style ; buts dans le bruit ou écart expliqué
- [ ] Faux neuf : ballons touchés entre les lignes par match plus nombreux que les autres styles d'attaquant ; appels des ailiers dans l'espace libéré
- [ ] Renard des surfaces : part de ses touches de balle dans la surface plus élevée que les autres styles d'attaquant ; décrochages moins nombreux
- [ ] Déterminisme, suite complète

## Estimation
Analyse 45 min, développement 1 h 30, tests 45 min, vérifications 30 min. **Total 3 h 30.** Confiance moyenne. Temps machine : trois séries de 100 matchs.

**Blocked by :** 02 ; 09 (même place de l'attaquant de pointe, à ne pas modifier en même temps).

## Comments
