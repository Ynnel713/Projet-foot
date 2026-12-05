# 03: Style affiché dans l'API et l'interface

**Chantier :** `v2-styles-joueurs`. **Priorité :** P1. **Catégorie :** interface (ne change pas le jeu).

**Status:** ouvert (05/12/2026, chantier validé par le propriétaire)

**En clair :** sur la fiche d'un joueur, on voit son style calculé et pourquoi (« Pivot : taille, Strength, Heading »), ainsi que son deuxième style. Le propriétaire peut ainsi vérifier d'un coup d'œil que le calcul est juste.

**What to build :**
- API (`api/serializers.py`, `api/schemas.py`) : champs `style`, `style_secondaire`, `style_raisons` (trois attributs), à côté de `categorie` gardée pour la comparaison tant que le propriétaire le souhaite.
- UI (`ui/src/components/team/PlayerProfile.jsx`) : étiquette du style, infobulle avec les raisons ; même étiquette dans la composition avant match.
- Pas de logique de calcul dans l'UI ni dans l'API : elles lisent `style_joueur.style_of` par son API publique (ticket 19).

## Acceptance criteria
- [ ] Le style affiché est celui que joue le moteur (même fonction, même poste)
- [ ] `npm run build` OK, `npm run lint` sans nouvelle erreur
- [ ] Contrôle à l'écran par le propriétaire sur trois joueurs connus

## Estimation
Analyse 20 min, développement 1 h, tests 20 min, vérifications 20 min. **Total 2 h.** Confiance élevée.

**Blocked by :** 01 (02 pour l'affichage du style joué).

## Comments
