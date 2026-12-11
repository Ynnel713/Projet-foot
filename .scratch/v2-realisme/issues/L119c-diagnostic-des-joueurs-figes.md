# L119c: Diagnostic des joueurs figés après le `L119` (thème A, avant le `L105`)

**Origine :** smoke test `L119b` (11/12/2026) : joueurs figés par match 46,3 (moteur `L116`) -> 75,7 (moteur `L119`), + 63 %, p = 8e-28, seul rouge des 9 métriques ; attribution par une série intermédiaire (moteur `3c6913c`, après `L117`) : 43,3 -> 75,7, cause `L119` (retour progressif à la place, `return_share` = min(1, écart / tolérance de Teamwork)). Décision du propriétaire du 11/12/2026 : « GO pour le diagnostic des figés, puis clôture du L119b ».

**What to build :** un diagnostic, **moteur inchangé** (aucun fichier de `v2engine/` dans le diff). Sonde (extension de `scripts/sonde_bloc.py` ou sonde dédiée) qui relève, pour chaque épisode figé (moins de 1 m/s pendant 3 s alors que la distance à sa place grandit de plus de 5 m, définition de la sonde du bloc), au début, au milieu et à la fin de l'épisode : écart réel du joueur à sa place (place de la sonde) ; cible visée par le moteur et distance cible-place ; part d'allure demandée par la loi du `L119` (`return_share`) et allure de retour (`replacement_intensity`) ; vitesse visée contre vitesse réelle ; rôle et action du cerveau ; situation (possession, défense, transition). But : dire quel mécanisme produit les figés (loi proportionnelle au démarrage, cible distincte de la place, rôle qui ne demande pas de retour, accélération, autre), par poste et par rôle, et si ce mécanisme explique aussi le retard des joueurs derrière leur place (coulissement 0,25 contre 0,39 pour la place, sujet laissé ouvert au `L119b`).

Moteur actuel (`L119`), graines 0 à 99, PC ; comparaison au moteur `3c6913c` (avant `L119`) sur les mêmes graines pour les épisodes figés communs aux deux moteurs.

**Blocked by :** `L119b` (rouge). **Bloque :** `L105` (règle d'arrêt du `L119b` : le `L105` ne démarre pas tant que le rouge n'est pas expliqué et tranché par le propriétaire). Un correctif éventuel du `L119` est un changement **systémique** (cause : loi de retour) : ticket à part, décidé par le propriétaire après ce diagnostic, et qui attend la porte A (`L121`).

**Status:** à faire

## Estimation

**1 h 20 de travail** (sonde et test 45 min, lecture et rapport 35 min) + **1 clôture allégée 40 min** (mesure seule) = **2 h**. Temps machine à part : deux séries de sonde de 100 matchs, environ 15 min chacune. Confiance : moyenne (le mécanisme peut demander une seconde lecture).

## Acceptance criteria

- **Classification** : systémique (le symptôme vient d'une loi de déplacement et touche figés et coulissement) ; ticket de diagnostic, aucun code moteur.
- **Critère d'arrêt** : les épisodes figés du moteur `L119` sont attribués à un ou plusieurs mécanismes nommés, couvrant au moins 80 % des épisodes, ou le reste est déclaré inexpliqué ; aucune correction dans ce ticket.
- [ ] Sonde et test de la sonde ; `v2engine/` hors diff
- [ ] 100 matchs, graines 0 à 99, PC, moteurs `L119` et `3c6913c` ; tableau par mécanisme, poste et rôle
- [ ] Lien avec le coulissement (retard joueur / place) établi ou écarté, chiffres à l'appui
- [ ] Verdict au propriétaire avec les options de correction (sans les coder)

## Comments
