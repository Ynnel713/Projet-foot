# L118: Engagement des rôles au changement de porteur (S1, diagnostic d'abord)

**Origine :** `L112b` (P1 bis : 55 % des changements de rôle au début ou à la fin d'une passe), `L115` (S1, corrigé par l'expert) : les titulaires de `DefensiveRoles` sont rangés par (rôle, porteur) (`defense.py:475`, `:592`) ; au nouveau porteur, aucun ne correspond et tous les rôles sont réattribués ; la mémoire survit au ballon libre (`:611-617`).

**What to build :**
1. **Diagnostic, moteur inchangé** (sonde `L112b`, 100 matchs, PC) : au changement de porteur, part des changements de rôle qui sont du jeu (nouveau presseur, nouveau marquage justifié) et part des va-et-vient (retour au rôle quitté dans le délai de réaction du joueur) ; même lecture à la perte (lien `L105`).
2. **Correction seulement si le va-et-vient fait au moins 25 %** des changements de rôle au changement de porteur : un engagement qui survit au changement de porteur, dérivé d'un temps existant, sans constante nouvelle ; modèle proposé au propriétaire avant le code. Sinon : ticket clos en diagnostic.

**Blocked by :** `L117`. **Bloque :** `L119`.

**Status:** à faire

## Estimation

Diagnostic 2 h 30 ; correction 3 h 30 si elle a lieu (découpage si plus de 300 lignes de code moteur). Confiance : faible. Temps machine à part : sonde de 100 matchs (environ 20 min), puis sonde et banc avant/après.

## Acceptance criteria

- **Classification** : systémique (diagnostic d'abord).
- **Critère d'arrêt** : diagnostic, va-et-vient sous 25 % : pas de correction. Correction : charge par poste hors bande (bloquant), récupérations en 5 s ou couverture dégradées, constante nouvelle nécessaire : arrêt.
- [ ] Diagnostic chiffré (jeu contre va-et-vient, à la passe et à la perte), 100 matchs, PC
- [ ] Si correction : changements de rôle 15,7 → au plus 12 par minute, allers-retours en 2 s − 30 % ; charge, pressing, couverture, ballons libres, buts et xG en transition dans le bruit
- [ ] Tests ; déterminisme ; suite complète

## Comments
