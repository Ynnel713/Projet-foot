# 04: Gardiens : gardien libéro et gardien dominateur

**Chantier :** `v2-styles-joueurs`. **Priorité :** P2. **Catégorie :** comportement.

**Status:** abandonné (05/12/2026) : style unique « gardien » pour tous les gardiens, décision du propriétaire du 05/12/2026 (catalogue redéfini, `spec.md`). Ticket gardé pour mémoire ; le gardien libéro et le gardien dominateur ne sont pas des styles du catalogue.

**En clair :** le gardien libéro participe à la construction : quand ses défenseurs ont le ballon sous pression, il se décale pour offrir une solution en retrait, et il préfère relancer court au pied plutôt que dégager. Le gardien dominateur sort plus volontiers sur les centres.

**What to build :**
- Gardien libéro : en construction (`ROLE_PLACE_BUILD_UP`), place de soutien en retrait du porteur, dans l'angle ; préférence pour la relance courte au sol dans la valeur des options du gardien. **Ne touche pas sa hauteur ni ses sorties** (Rushing Out, branché au `v2-attributs-restants/03b3a`) : pas de double comptage.
- Gardien dominateur : décision de sortir sur un centre. Dépend des sorties aériennes (Aerial Reach, Command of Area, à créer au `v2-attributs-restants/03a`) : si ce ticket n'est pas livré, le style reste tracé sans effet et l'effet est reporté.

## Acceptance criteria
- [ ] Série avant/après 100 matchs : passes du gardien au sol / relances longues, pertes dans ses 30 m, buts encaissés après une perte en construction (seuils posés au lancement)
- [ ] Gardien libéro : part de relances courtes plus haute que le gardien par défaut, à Passing égal (banc apparié)
- [ ] Déterminisme, suite complète

## Estimation
Analyse 30 min, développement 1 h, tests 30 min, vérifications 30 min. **Total 2 h 30** (libéro seul ; dominateur estimé à part s'il devient faisable). Confiance moyenne. Temps machine : deux séries de 100 matchs.

**Blocked by :** 02 ; `v2-attributs-restants/03a` pour le gardien dominateur.

## Comments
