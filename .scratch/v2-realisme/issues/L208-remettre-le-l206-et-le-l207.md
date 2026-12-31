# L208: Remettre le L206 et le L207, et juger sur la distance au réel

**Status:** regroupé dans `format-court/01` (31/12/2026) : validation commune ; phase 4, hors ordre, sur décision du propriétaire

**Origine :** propriétaire, 31/12/2026 : « Valider le l206 et l207 est vraiment problématique ? Je cherche quelque chose qui se rapproche de la réalité. Pas la réalité pure », puis « Oui, remets le L206 et le L207 et change la méthode » (DEC-364, DEC-365). Dérogation à l'ordre des phases (règle 3) : ces mots.

**Ce que voit le spectateur :** le joueur servi joue plus vite et a plus souvent un peu d'espace pendant une seconde ; le premier défenseur garde deux à trois mètres et se place entre le porteur et son but.

**Classification :** systémique (défense, rythme de toutes les possessions). **Critère d'arrêt :** le moteur remis n'est pas celui qui a été mesuré (empreinte différente de `76f2834e0e753821`), ou une paire d'attributs non déclarée apparaît : arrêt et retour au propriétaire. Aucun fichier dans `main`.

## Contenu

1. **Moteur** : `L207-correctif-retire.patch` réappliqué sans retouche (règles des `L206` et `L207`, tests, carte, registres). Contrats, essais et séries : fiches `L206` et `L207`. Aucune constante, aucun attribut nouveau. Paires déclarées : DEC-357, DEC-358.
2. **Série** : celle du `L207` (graines 0 à 199, GitHub), même empreinte ; rien à rejouer. Série courante des gardes : celle du match court (`format-court/01`).
3. **Méthode** (DEC-365) : `docs/DISTANCE_AU_REEL.md`, règles de `CLAUDE.md`.
4. **Réel des face-à-face**, jamais mesuré jusqu'ici (`l208_face_reel.py`, `L208-face-reel.log`, définition du moteur, 20 vrais matchs) : 12,6 par match [10,5 ; 14,8], dont 2,4 vraiment seuls [1,7 ; 3,1].

## Bilan (`L208-distance.log`, 200 matchs contre 200)

| | `L205` | Remis | Réel | |
|---|---|---|---|---|
| Receveur serré à 1 s | 66 % | 43 % | 16 % | plus près |
| Possession après une passe | 1,99 s | 1,64 s | 1,62 s | plus près |
| Tirs par équipe ; buts par match | 18,2 ; 6,8 | 16,8 ; 5,9 | environ 12,5 ; 2,7 | plus près |
| Espace à 2 s (défenseur parti de 4-7 m) | 1,09 m | 1,09 m | 2,60 m | égal |
| Attaquant vraiment seul, par match | 6,8 | 6,7 | 2,4 | égal |
| Face-à-face, par match | 15,1 | 16,0 | 12,6 | un peu plus loin |
| Passes par match | 1 305 | 1 520 | environ 950 | **plus loin** |
| Hors-jeu par match | 4,3 | 5,3 | 3 à 4 | **plus loin** |
| Tacles par match | 48 | 30 | 35 à 45 | plus loin |
| Personne entre le porteur et le but, 12-25 m | 8,9 % | 11,5 % | 5 % | **plus loin** |

**Écart moyen au réel : 0,577 → 0,571** (11 sujets ; 0,586 → 0,538 avec les trois lectures de l'espace du receveur). Un léger mieux, pas un grand progrès d'ensemble : le gain sur l'espace et le rythme est presque compensé par les passes, les hors-jeu et l'espace devant le but. **Limite** : liste et calcul écrits **après** la décision et les séries ; ils décrivent, ils ne prouvent pas ; la règle de la DEC-365 (liste fixée avant) vaut pour les tickets suivants. La remise repose sur la décision du propriétaire.

**Défauts gardés, en dette** : D-148 (attaquant laissé seul + 1,25 ; + 1,64 point, à traiter en premier), D-145, D-146, D-150.

## Contrôles

- Empreinte du moteur égale à celle de la série du `L207`.
- Contrôle « 99 contre 11 » complet (32 graines), jamais joué avec la règle côté but : voir Comments.
- Suite complète : voir Comments.

## Points à vérifier à l'écran

- Le premier défenseur contourne-t-il le porteur sans le traverser quand il revient côté but ?
- Un attaquant laissé seul près du but.

## Estimation

1 h 15 : remise et mesures 25 min, méthode, documents et clôture 50. Confiance moyenne. Machine à part : suite 40 min, contrôle des attributs 1 h 05.

**Durée réelle** : environ 1 h 20 (+ 7 %), approchée.

## Décisions de Fred

Aucune nouvelle. Son avis de fond au `L207` : « sans cette condition, je proposerais de garder avec dette ».

## Acceptance criteria

- [x] Moteur remis identique à celui mesuré
- [x] Réel des face-à-face mesuré, bilan complet écrit, lignes qui s'éloignent comprises
- [x] Méthode inscrite (DEC-365, `CLAUDE.md`, `docs/DISTANCE_AU_REEL.md`), marges dites « à valider »
- [x] Tests, « 99 contre 11 », suite complète, tableau : avec `format-court/01`

## Comments

- 31/12/2026, Claude : créé après la décision du propriétaire.
- 31/12/2026 : validation avec `format-court/01`. Contrôle « 99 contre 11 » complet : 1 échec, trois paires de la marge du premier défenseur non déclarées sur la place visée ; déclarées (DEC-367, confirmées par le propriétaire), rejeu 2 passés. Suite courante : 4 990 passés, 5 ignorés.
