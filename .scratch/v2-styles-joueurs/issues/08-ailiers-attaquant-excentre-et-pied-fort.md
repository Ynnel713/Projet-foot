# 08: Ailiers : ailier classique, ailier inversé selon le pied fort, meneur excentré

**Chantier :** `v2-styles-joueurs`. **Priorité :** P1. **Catégorie :** comportement.

**Status:** ouvert (05/12/2026, chantier validé par le propriétaire)

**Catalogue redéfini par le propriétaire le 05/12/2026** (19 styles, qui est le joueur et non une consigne d'équipe, `spec.md`) : ce ticket est mis à jour en conséquence.

**En clair :** l'ailier classique reste large, déborde et centre. L'ailier inversé rentre vers l'axe sur son pied fort : un gaucher à droite repique pour frapper ; du côté de son pied fort, ce style lui est fermé (calcul du ticket 01). Le meneur excentré part du côté pour créer le jeu à l'intérieur.

**What to build :**
1. Ailier classique : conduites vers la ligne de but et centres (rôle « ailier de couloir » du moteur), vérifiés à plus grande échelle.
2. Pied fort : déjà pris dans le calcul du style (ticket 01). Ici, seulement le choix du côté de la conduite de l'ailier inversé quand le pied est connu (39 % des joueurs) ; inconnu, comportement actuel. À coordonner avec `v2-attributs-restants/L83` (pied fort et mauvais pied) : ce ticket ne règle **pas** la précision du mauvais pied.
3. Relire la réserve A3 du `L07` (pourquoi l'ailier intérieur frappe si bien) avant de multiplier ce style.

## Acceptance criteria
- [ ] Série avant/après 100 matchs : centres, tirs des ailiers, buts au second poteau, buts par match dans le bruit ou écart expliqué
- [ ] Ailier inversé : conduites vers l'axe et tirs par match plus nombreux, centres moins nombreux que l'ailier classique (banc apparié)
- [ ] Déterminisme, suite complète

## Estimation
Analyse 30 min, développement 1 h 15, tests 30 min, vérifications 30 min. **Total 2 h 45.** Confiance moyenne. Temps machine : deux séries de 100 matchs.

**Blocked by :** 02 ; `v2-realisme/L07b` (ailier intérieur, réserve A3).

## Comments
