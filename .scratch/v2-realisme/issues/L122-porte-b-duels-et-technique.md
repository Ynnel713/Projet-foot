# L122: Porte B : duels et technique

**Origine :** roadmap « portes » (décision du propriétaire du 10/12/2026, point 1) ; méthode du `L115` (`CLAUDE.md`, section « Méthode », puce « Portes » : aucun lot du thème suivant ne démarre sans porte verte).

**What to build :** jouer la porte B avec l'outillage du `L121` (script du tableau de porte, `docs/agents/portes.md`), sans outil nouveau : tronc commun (10 métriques du `L121`) + métriques du thème B, au plus 5, écrites dans `docs/agents/portes.md` **avant la série** : duels gagnés par type (au sol, aérien, ballon disputé) et leur lien aux attributs, retournements réussis dos au but, contrôles ratés selon First Touch, ballons perdus sous pression cumulée, passes lobées et passes d'anticipation reçues. 100 matchs, graines 0 à 99, PC, sur la base réelle de `main` ; une alerte est rejouée sur les graines 100 à 199, puis le propriétaire tranche.

**Blocked by :** `L121` (outillage, porte A verte) ; lots du thème B : `L20`, `L21`, `L23`, `L24`, `L27`, `L28`, `L30`, `L40c`, `L40d`, et leurs lots de validation `L26` (duels) et `L77` (technique), ajoutés le 10/12/2026 (décision du propriétaire, avis de l'expert : la porte ne mesure pas les duels avant leur propre validation). **Bloque :** `L124` (porte D). `L49` et `L50` n'attendent pas cette porte (décision du propriétaire du 10/12/2026).

**Status:** remplacé (13/12/2026) par les portes de phase 2 (`L54`) et 4 (`L144`) : ordre unique des phases, ticket `L136` (la porte B mêlait défense et attaque). Ne pas jouer.

## Estimation

**1 h 10** = travail **30 min** (liste du thème B dans `portes.md` 10 min, lecture du tableau 15, rapport 5 ; l'outillage existe) + **1 clôture allégée 40 min** (ticket de mesure seule, décision du propriétaire du 10/12/2026 ; 1 h 50 avec une clôture complète). Règle : travail + **80 min par clôture** (intégration × 1,5 du registre, environ 30 min, plus la clôture expert + QC, environ 50 min). La clôture fait 57 % du coût (73 % avec une clôture complète). Rejeu éventuel : + 30 min de travail. Temps machine à part : 100 matchs, banc et sonde (environ 30 min), 30 min de plus en cas de rejeu. Confiance : moyenne (dépend de l'outillage du `L121`).

## Acceptance criteria

- **Classification** : local (mesure, aucun code moteur).
- **Critère d'arrêt** : une métrique du thème B impossible à produire sans toucher au moteur : retour au propriétaire.
- [ ] Métriques du thème B écrites dans `docs/agents/portes.md` avant la série
- [ ] Porte jouée (100 matchs, PC, base réelle de `main`), tableau rendu, verdict au propriétaire

## Comments
