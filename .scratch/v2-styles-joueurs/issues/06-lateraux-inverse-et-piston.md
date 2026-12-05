# 06: Latéraux : latéral défensif, piston et latéral inversé

**Chantier :** `v2-styles-joueurs`. **Priorité :** P1. **Catégorie :** comportement.

**Status:** ouvert (05/12/2026, chantier validé par le propriétaire)

**Catalogue redéfini par le propriétaire le 05/12/2026** (19 styles, qui est le joueur et non une consigne d'équipe, `spec.md`) : ce ticket est mis à jour en conséquence.

**En clair :** le latéral inversé, bon passeur mais moins rapide, ne monte pas dans le couloir : en possession installée, il rentre dans l'axe à côté de la sentinelle et sert de relais. Le piston calculé, nombreux après la bascule, est vérifié en défense à quatre (un seul monte à la fois, l'autre couvre).

**Pied fort :** le latéral inversé joue du côté de son mauvais pied (pied connu du côté de son pied fort : style fermé ; pied inconnu : profil seul), déjà calculé au ticket 01.

**What to build :**
1. Latéral inversé : place avec ballon (`ROLE_PLACE_WITH_BALL`, `ROLE_PLACE_BUILD_UP`) dans le demi-espace, à hauteur de la sentinelle ; sans ballon, place du latéral (il défend son couloir). L'ailier devant lui garde la largeur (règle des couloirs du `09b`).
2. Latéral défensif : reste derrière le ballon (comportement existant du rôle), vérifié à plus grande échelle (36 % des latéraux).
3. Piston : relecture de la règle du `13h` avec les styles calculés (combien d'équipes ont deux pistons en défense à quatre, lequel est gardé) ; hauteur du piston avec ballon traitée au `v2-realisme/L07b` si ce lot n'est pas livré avant.

## Acceptance criteria
- [ ] Série avant/après 100 matchs : centres par match, passes reçues dans les demi-espaces, contre-attaques concédées côté du latéral
- [ ] Latéral inversé : temps passé dans l'axe en possession installée plus élevé que le latéral par défaut (seuil posé au lancement) ; couloir de son côté occupé (ailier) au moins autant qu'avant
- [ ] Déterminisme, suite complète

## Estimation
Analyse 30 min, développement 1 h 15, tests 30 min, vérifications 30 min. **Total 2 h 45.** Confiance moyenne. Temps machine : deux séries de 100 matchs.

**Blocked by :** 02 ; `v2-realisme/L07b` pour la hauteur du piston.

## Comments
