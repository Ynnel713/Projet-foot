# L55b: État au contact de la tête (précision de la remise selon le duel, le déséquilibre et la difficulté du geste)

**Status:** à faire

**Origine :** découpage du `L55` au lancement (DEC-228, décision du propriétaire du 22/12/2026 : « 4. a) »), changement B du modèle de Fred (DEC-229). Phase 2 (défense), après `L55a`.

**Blocked by :** `L55a`. **Bloque :** `L55c`, `L56`, `L57`, `L58`, `L80`.

## What to build

Un facteur multiplie les écarts-types de la remise de la tête (direction et longueur, loi du `L55a`) selon l'état au contact : contact perdu (`off_balance`, ticket `12c`, Balance reste seul à le calculer), duel disputé (ticket `15b1`, appliqué au perdant de la position du corps, sans relire Strength), angle de déviation demandé et vitesse du ballon reçu (ballon dur et déviation forte : plus difficile ; tête décroisée plus dure à cadrer).

## Contrat (à compléter au lancement, avant le code)

- Facteurs (pente selon l'angle de déviation, pente selon la vitesse reçue, facteur du duel disputé) chiffrés au lancement après la mesure du `L55a`, proposés au propriétaire avant le code.
- Critère : écart angulaire plus grand disputé ou déséquilibré que seul (à 5 % près) ; mêmes gardes que le `L55a` (batterie de 12 indicateurs, gardes des dettes, bande DEC-155).
- Classification attendue : local.

## Estimation

1 h 30 de travail effectif (Fred, DEC-229), confiance faible ; à reprendre au lancement.

## Comments
