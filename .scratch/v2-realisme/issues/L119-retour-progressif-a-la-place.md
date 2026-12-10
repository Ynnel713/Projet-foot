# L119: Retour progressif à la place, point tenu converti (P4, modèle d'abord)

**Origine :** `L112` (P4 : le cycle immobile, retour, immobile fait 74 % des arrêts), `L112b` (même cycle en possession), `L115` (P4 ; point tenu du `L98` tranché comme rustine : point fixe qui avance par sauts de 1 m).

**What to build :**
1. **Modèle, avant le code, posé avec celui du `L105`** : une seule loi de retour à la place pour les deux équipes, allure selon l'écart (au lieu de « immobile sous la tolérance, puis retour jusqu'à 1 m ») ; le décalage personnel à la place (point tenu du `L98`) suivi en continu, sans bande morte de `ARRIVAL_M` ni `HOLD_MEMORY_S` ; un seul calcul du moment du départ (urgence `L108b`, bascule `L105`) et la répartition de Work Rate entre allure et moment. Teamwork reste lu une fois (`L114`).
2. Correction selon le modèle validé.

**Ressemblance :** `L98c`, version 2 (le point tenu converti seul en glissement continu : changements de sens latéral + 5,8 %, au-delà de la borne) ; ici la conversion se fait avec la réécriture de la tolérance.

**Blocked by :** `L118`. **Bloque :** `L120`, `L105`.

**Status:** à faire

## Estimation

Modèle 1 h ; correction 3 h 30. Confiance : faible. Temps machine à part : sonde et banc avant/après, profil Teamwork et Work Rate, suite complète.

## Acceptance criteria

- **Classification** : systémique (modèle d'abord ; diagnostic déjà fait aux `L112` et `L112b`).
- **Critère d'arrêt** : charge par poste hors bande (critère déclaré), ou écart Teamwork 99 / 11 réduit de plus de moitié : arrêt, retour au modèle.
- [ ] Arrêts par minute (défense replacement 9,99 ; possession tenir 10,84) en baisse d'au moins 30 % ; coulissement sur 5 s 0,25 → au moins 0,30
- [ ] Point tenu (`Bloc._hold`, `HOLD_MEMORY_S`) retiré ; changements de sens latéral pas en hausse au-delà de 5 %
- [ ] Hors-jeu, ligne, compacité, buts et xG en transition dans le bruit ; écarts 99 / 11 de Teamwork et de Work Rate rapportés, sens conservé
- [ ] Tests de scène ; déterminisme ; suite complète

## Comments
