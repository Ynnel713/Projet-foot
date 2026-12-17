# Registre des constantes (CON-01)

Créé le 17/12/2026 (DEC-095), lot `methode/CON-01` (1 h), section « Outillage et méthode ». **Statut : gabarit et liste minimale ; valeurs, emplacements et types à remplir par le lot (lecture du code, aucune modification).**

**Pourquoi :** une constante non nommée est une rustine qui s'ignore. Le registre des couches (`docs/REGISTRE_COUCHES_V2.md`, `L137`) dit qui agit sur un comportement, pas avec quel nombre. Le test d'ablation fait la légitimité : retirer la constante, que produit la loi générale ?

## Types

- `loi physique` : borne ou loi de la physique ou du corps (vitesse, gravité, énergie), avec une source ;
- `constante authored` : choix de jeu écrit et validé par le propriétaire (constante produit) ;
- `seuil de perception` : limite de ce qu'un joueur voit ou distingue ;
- `constante de réglage` : nombre posé pour obtenir un résultat, sans repère réel (rustine candidate) ;
- `inconnu` : origine non retrouvée.

## Registre

| Constante | Valeur | Où elle s'applique (fichier, ligne) | Type | Justification ou référence | Test d'ablation (retirer → que produit la loi générale ?) |
|---|---|---|---|---|---|
| Plafond de vitesse de frappe (`possession.MAX_PASS_MPS`) | 30 m/s | `possession.py:59` ; repris par `match.SHOT_SPEED_MPS` (`match.py:92`, tirs) et par le plafond de frappe du gardien (`possession.kick_speed_cap_mps`, `possession.py:238`) ; la borne du renversement de DEC-070 (`L96`) est retirée | à trancher (voir plus bas) | | |
| Cône du trois-quarts (`L53b`) | 90° (et ± 100°) | `posture.defender_facing` | | | |
| Distance à l'axe du côté faible (`L96`) | 1 m | à lire | | | |
| Piège du hors-jeu | 5 m | à lire | | | |
| Fatigue, genou (`L109`) | 0,9 | à lire | | | |
| Relance à la main | 0,5 s | à lire | | | |
| Rayon du suivi du pressing (`L112b`) | 15 m | `defense.FOLLOW_M` | | | |
| Place de retour (`L119`) | 1 m | à lire | | | |
| Délai de réaction (`L121a`) | 0,5 s | à lire | | | |
| Délai de réaction du délogé (`L117`) | 0,3 s | à lire (retiré au `L117` ?) | | | |

Le lot complète la liste par une recherche des nombres littéraux nommés en majuscules dans `v2engine/` et classe au moins les constantes des comportements défensifs.

## Question à trancher par le propriétaire : 30 m/s

La constante vivante est `possession.MAX_PASS_MPS`, qui plafonne passes, tirs et frappes du gardien (la borne de DEC-070 citée par la décision est retirée depuis le `L96`). Deux lectures possibles, à écrire par le lot avec le code lu, sur cet usage général :

1. **Clamp** sur la vitesse de passe : le nombre plafonne une sortie du calcul pour empêcher un effet visible (rustine au sens de `CLAUDE.md`).
2. **Borne physique** : la vitesse maximale d'une frappe de passe découle de l'énergie que la jambe transmet au ballon (repère réel sourcé), loi générale qui s'applique à toutes les frappes.

Le lot présente les deux lectures, l'avis de Fred et ce qui se verrait à l'écran dans chaque cas, puis la question part au propriétaire. Il ne tranche pas seul.
