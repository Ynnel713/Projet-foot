# 22c2: Correction du coût de dessin de l'écran de match

**Découpé du ticket 22c le 29/11/2026** (accord du propriétaire : « Vas y »). Reprend du `22c-cout-de-dessin-de-l-ecran-de-match.md` le point 3 (correction).

**What to build:** coder les simplifications retenues par le propriétaire sur la proposition du `22c1` ; à rendu identique, sans changement visible ; tout changement visible seulement sur décision du propriétaire, captures avant / après.

**Blocked by:** `22c1-mesure-du-cout-de-dessin.md` (proposition et décisions du propriétaire).

**Décision du propriétaire (29/11/2026, sur la proposition du 22c1)** : « 1+2 » : (1) relief des joueurs sans masque, même rendu ; (2) fond statique (gazon, lignes, bancs) dans un SVG séparé sous le terrain animé, même rendu. Repli (suppression du relief) seulement sur nouvelle décision.

**Conditions héritées du 22c1** : cible de 90 % mesurée directement (pas de report des gains du 22c1), 3 passages alternés avec `443e8c9`, ordre des états permuté d'un passage à l'autre.

**Bloque :** aucun.

**Estimation** : à établir après les décisions du propriétaire sur le `22c1`.

**Status:** à faire (bloqué par le 22c1)

## Acceptance criteria

- [ ] Fluidité finale ≥ 90 % de celle de `443e8c9` sur le même banc et la même machine (critère du 22b), ou écart accepté par le propriétaire sur proposition chiffrée
- [ ] Affichage inchangé, ou changements décidés par le propriétaire (captures avant / après)
- [ ] `npm run build` OK, `npm run lint` sans nouvelle erreur, `npm test` vert ; suite complète au compte attendu ; V1 inchangée

## Comments
