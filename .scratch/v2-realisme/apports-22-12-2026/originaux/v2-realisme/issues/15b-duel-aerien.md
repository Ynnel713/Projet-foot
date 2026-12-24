# 15b: Duel aérien : taille, Jumping Reach, Strength au contact

**Chantier :** `v2-realisme` (audit de réalisme du 05/11/2026, `spec.md`). **Priorité :** P1 (P2 jusqu'au 22/12/2026 ; le duel aérien dépend de la hauteur atteinte et du contact). **Catégorie :** exécution.

**Constat vérifié :** Jumping Reach, Heading et la taille ne sont lus nulle part dans `v2engine/`.

**What to build:** Entre les joueurs sélectionnés (15a), le duel est gagné selon la hauteur atteinte (taille plus Jumping Reach), le placement au contact (Strength) et l'élan ; jamais 0 ni 100 %.

**Attributs :** Jumping Reach, taille, Strength (contact) ; Bravery au 17b

**Lien avec l'existant :** découpe (validée le 05/11/2026) de `v2-attributs-restants/01` : duel.

**Blocked by:** 15a (Qui attaque la trajectoire aérienne); 11b (Collision asymétrique : Strength).

**Bloque :** 15c, 15f, `v2-collectif/15`.

**Status:** à faire (constantes à proposer avant le code)

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 20 min |
| Développement | 50 min |
| Tests unitaires et comportementaux | 30 min |
| Intégration et vérifications | 20 min |
| **Total (travail effectif)** | **2 h** |

Confiance : moyenne. Hypothèses : avantage de taille à sourcer (point de vigilance du ticket 01).
Temps machine, non compté : suite complète (environ 40 min).

## Tests

- **Comportementaux (profils comparés) :** 1,95 m contre 1,70 m, autres notes égales : le grand gagne plus souvent ; Jumping Reach 99 réduit l'écart

## Acceptance criteria

- [ ] Constantes produit et chiffres réels (sourcés ou « non trouvé ») validés par le propriétaire avant le code
- [ ] Effets mesurés en scène A/B
- [ ] Chance de gagner le duel exposée par une seule fonction, utilisable aussi par la décision du porteur (ajout du 22/12/2026, pour `v2-collectif/15`)
- [ ] Joueur sans taille : taille moyenne du poste
- [ ] Rayon des attributs conforme à `docs/CARTE_ATTRIBUTS_V2.md`, sans double comptage ; test de rayon à jour
- [ ] Durée réelle relevée, comparée à l'estimation et expliquée si l'écart dépasse 30 % (rapport de clôture et `docs/agents/suivi-estimations.md`)
- [ ] Déterminisme à graine fixée : mêmes empreintes sur deux exécutions
- [ ] Suite V2 verte ; V1 inchangée ; compte de la suite complète comparé à l'attendu de `CLAUDE.md`

## Comments

- 22/12/2026 : c'est ici que le profil du grand attaquant entre dans le jeu long (`.scratch/v2-collectif/diagnostic-jeu-long-22-12-2026.md`). Repère, estimation d'un modèle StatsBomb : ballon conservé environ 45 % avec un joueur dominant de la tête, 25 % avec un attaquant du 75e centile. Passage de P2 à P1 validé par le propriétaire (« Oui, je valide tout », 22/12/2026).
