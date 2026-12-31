# Distance au réel

Créé le 31/12/2026 (DEC-365, `v2-realisme/L208`). Sert à juger chaque changement du jeu : rapproche-t-il du vrai football, dans l'ensemble ? But du propriétaire : « quelque chose qui se rapproche de la réalité. Pas la réalité pure » (31/12/2026).

> **Depuis le 31/12/2026, les matchs durent 24 minutes à l'écran** (DEC-366) : les lignes comptées par match (passes, tirs, tacles, hors-jeu, face-à-face) ne se comparent plus au réel ; les parts, durées et distances restent valables. Buts et tirs ont leur propre cible (`docs/FEUILLE_DE_ROUTE.md`). Attaquant vraiment seul devant le gardien : 2,29 [2,06 ; 2,53] fois par match court (série `fc1`) ; par minute de jeu, près de trois fois le réel, comme avant (D-150).

**Écart** d'un indicateur : |ln(nous / réel)|. 0 : égal au réel ; 0,18 : 20 % de trop ; 0,69 : le double ou la moitié. **Écart moyen** : moyenne simple des lignes votantes. Calcul : `.scratch/v2-realisme/mesures/l208_distance.py`.

**Règles d'usage**
1. La liste se fixe **avant** une série ; une ligne s'ajoute ou se retire par une DEC datée, jamais après lecture.
2. Un sujet ne vote qu'une fois : les lignes « autre lecture » sont rapportées, sans vote, pour ne pas compter trois fois le même progrès.
3. Un indicateur dans sa marge est « assez proche » : on n'ouvre plus de ticket pour lui, et un changement qui l'y laisse n'est pas une dégradation.
4. Nos valeurs portent leur moteur ; une valeur non mesurée est écrite « à mesurer », jamais estimée.

**Marges proposées, à valider par le propriétaire** : 20 % de part et d'autre (écart 0,20) pour toutes les lignes, 30 % (écart 0,30) pour les comportements rares ou difficiles à lire (marqués R).

| Indicateur | Réel | Source du réel | `L205` | Moteur actuel (`L208`) | Écart | Vote |
|---|---|---|---|---|---|---|
| Receveur serré à 1 s (adversaire à 2 m ou moins) | 15,6 % | SkillCorner, 20 matchs | 65,9 % | 42,9 % | 1,44 → 1,01 | oui |
| Espace à 1 s, défenseur parti de 4-7 m | 3,33 m | SkillCorner | 1,38 | 2,25 | 0,88 → 0,39 | autre lecture |
| Espace à 2 s, même départ | 2,60 m | SkillCorner | 1,09 | 1,09 | 0,87 → 0,87 | oui |
| Distance du défenseur à la réception | 6,41 m | SkillCorner | 4,35 | 4,68 | 0,39 → 0,32 | autre lecture |
| Durée d'une possession après une passe | 1,62 s | SkillCorner | 1,99 | 1,64 | 0,21 → 0,01 | oui |
| Face-à-face, par match (R) | 12,6 [10,5 ; 14,8] | SkillCorner, définition du moteur, `L208-face-reel.log` | 15,1 | 16,0 | 0,18 → 0,24 | oui |
| Attaquant vraiment seul devant le gardien (R) | 2,4 [1,7 ; 3,1] | idem | 6,8 | 6,7 | 1,06 → 1,05 | oui |
| Personne entre le porteur et le but, à 12-25 m (R) | 5 % | SkillCorner | 8,9 % | 11,5 % | 0,57 → 0,83 | oui |
| Passes par match, deux équipes | ≈ 950 | `SANITY_BAND.md` (900 à 1 000) | 1 305 | 1 520 | 0,32 → 0,47 | oui |
| Tirs par équipe | ≈ 12,5 | `SANITY_BAND.md` | 18,2 | 16,8 | 0,38 → 0,29 | oui |
| Buts par match | ≈ 2,7 | `SANITY_BAND.md` | 6,8 | 5,9 | 0,93 → 0,79 | oui |
| Hors-jeu par match | ≈ 3,5 | `SANITY_BAND.md` (3 à 4) | 4,3 | 5,3 | 0,21 → 0,42 | oui |
| Tacles par match | ≈ 40 | `SANITY_BAND.md` (35 à 45) | 47,8 | 30,0 | 0,18 → 0,29 | oui |
| **Écart moyen des 11 lignes votantes** | | | | | **0,577 → 0,571** | |

À ajouter, valeurs du moteur actuel à mesurer : partenaires qui montent après une passe (réel 1,21 m en 2 s), coéquipier le plus proche du porteur (11,2 m), largeur avec ballon (50,4 m), avance du porteur avant sa passe (1,05 m), centres, corners, fautes, passes réussies. Aucune ligne ne règle le moteur : buts, tirs et passes restent des témoins jusqu'à `L80` ; les parts de passes vers les ailes n'y entrent jamais.

Limites : championnat d'Australie 2024/25 (SkillCorner) et ordres de grandeur de la Ligue 1 (`SANITY_BAND.md`) ; places parfois estimées par le fournisseur ; la ligne « personne entre le porteur et le but » du `L205` vient de 100 autres matchs (graines 12900 à 12999).
