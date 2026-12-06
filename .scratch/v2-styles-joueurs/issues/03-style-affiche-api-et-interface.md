# 03: Style affiché dans l'API et l'interface

**Chantier :** `v2-styles-joueurs`. **Priorité :** P1. **Catégorie :** interface (ne change pas le jeu).

**Status:** livré (06/12/2026), validé expert + QC

**En clair :** sur la fiche d'un joueur, on voit son style calculé et pourquoi (« Pivot : taille, Strength, Heading »), ainsi que son deuxième style. Le propriétaire peut ainsi vérifier d'un coup d'œil que le calcul est juste.

**What to build :**
- API (`api/serializers.py`, `api/schemas.py`) : champs `style`, `style_secondaire`, `style_raisons` (trois attributs), à côté de `categorie` gardée pour la comparaison tant que le propriétaire le souhaite.
- UI (`ui/src/components/team/PlayerProfile.jsx`) : étiquette du style, infobulle avec les raisons ; même étiquette dans la composition avant match.
- Pas de logique de calcul dans l'UI ni dans l'API : elles lisent `style_joueur.style_of` par son API publique (ticket 19).

## Acceptance criteria
- [x] Le style affiché est celui que joue le moteur (même fonction, même poste)
- [x] `npm run build` OK, `npm run lint` sans nouvelle erreur
- [ ] Contrôle à l'écran par le propriétaire sur trois joueurs connus

## Estimation
Analyse 20 min, développement 1 h, tests 20 min, vérifications 20 min. **Total 2 h.** Confiance élevée.

**Blocked by :** 01 (02 pour l'affichage du style joué).

## Résultats (06/12/2026, PC)

**Réalisation (aucun fichier protégé, moteur inchangé) :**
- API : `player_out` (`api/serializers.py`, `api/schemas.py`) expose `style`, `style_secondaire`, `style_raisons` (au plus trois attributs, noms FM, « Taille » pour la taille), calculés par `v2engine.style_joueur.player_style(joueur, joueur.poste)`, la fonction et le poste que lit `match._build_players` ; `categorie` reste exposée. La feuille de match V2 (`GET /api/v2/lineup`, `api/routers/v2.py`) donne `style` et `style_raisons` à chaque titulaire et remplaçant, même calcul. Aucune logique de calcul dans l'API ni dans l'UI.
- UI : `utils/playerStyle.js` (nouveau, mise en forme seulement : majuscule, attributs traduits, infobulle). Fiche joueur (`PlayerProfile.jsx`, bloc « Style de jeu ») : style en gras (infobulle « Style : raisons »), ligne « Pourquoi : … » (le mot « Points forts » est déjà pris par l'en-tête de la fiche), « 2e style », puis l'ancienne catégorie en petit pour la comparaison. Composition du match V2 (`LineupPanel.jsx`) : style et raisons au survol du nom et pour les lecteurs d'écran ; le gabarit des cartes (constantes validées le 19/11/2026) n'est pas touché : une étiquette visible demanderait de la place en largeur, à décider par le propriétaire.

**Tests :** 3 cas Python (style exposé = style joué par le moteur, poste inconnu sans style, feuille de match du PSG titulaire par titulaire), 3 cas `node --test` (`playerStyle.test.js`). Suite Python : **4 126 passés, 5 ignorés** (PC, en parallèle, 2 min 42 ; 4 123 avant). `npm test` 129 passés ; `npm run build` OK ; `npm run lint` 0 erreur, 5 avertissements (inchangés).

**Contrôle de concordance (PC) :** 40 clubs, chaque titulaire de la feuille de match : style de l'API identique à `player_style(p, p.poste)` ; sérialisation de 40 effectifs et feuilles de match en 0,84 s.

**À l'écran (API et UI locales, 1 400 × 900) :** fiche de Vitinha : « Regista », « Pourquoi : Vision, Passes, Technique », « 2e style : Box to box », « Catégorie : regista ». Match V2 AEK Athènes – Al-Ahli : infobulles « Harold Moukoudi · Stoppeur : Force, Agressivité, Détente », « Thomas Strakosha · Gardien », etc. ; aucune erreur dans la console.

**À vérifier à l'écran par le propriétaire :** trois joueurs connus (critère 3). Styles du PSG relevés : Hakimi et Nuno Mendes piston, Marquinhos défenseur de zone, Vitinha regista, João Neves box to box, Fabián Ruiz meneur de jeu, Dembélé attaquant de profondeur, Kvaratskhelia ailier inversé, Doué meneur excentré.

**Durée :** estimée 2 h ; réelle environ 1 h 50 (analyse 20 min, développement 45 min, tests 20 min, vérifications 25 min), − 8 %. Temps machine hors total : une suite complète (2 min 42).

## Comments

- 06/12/2026, passage 1 : expert APPROVED (A1 facultatif, non appliqué : la composition montre le style, profil du joueur, et non le rôle joué, que la formation peut remplacer, par exemple un seul piston en défense à quatre ; exposer le rôle serait un ticket ultérieur), QC VALIDÉ (remarque : style des remplaçants à leur entrée en jeu non vérifié côté moteur). Clôture VALIDÉ. Critère 3 (contrôle à l'écran par le propriétaire sur trois joueurs connus) reste à faire.
