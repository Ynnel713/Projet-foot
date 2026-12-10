# L118a: Engagement des rôles au changement de porteur : diagnostic (S1, moteur inchangé)

**Origine :** `L112b` (P1 bis : 55 % des changements de rôle au début ou à la fin d'une passe), `L115` (S1, corrigé par l'expert) : les titulaires de `DefensiveRoles` sont rangés par (rôle, porteur) (`defense.py:475`, `:592`) ; au nouveau porteur, aucun ne correspond et tous les rôles sont réattribués ; la mémoire survit au ballon libre (`:611-617`).

**Découpage (roadmap « portes », décision du propriétaire du 10/12/2026)** : l'ancien `L118` est coupé en deux. Ce ticket (`L118a`) est le **diagnostic seul, sans modification du moteur** ; la correction (`L118b`) n'est **créée que si ce diagnostic la déclenche**, avec un contrat complet (classification, critère d'arrêt, modèle soumis au propriétaire, critères déclarés).

**What to build :** diagnostic, moteur inchangé (sonde `L112b`, 100 matchs, graines 0 à 99, PC). **Rapport chiffré** :
1. **Quelle sous-cause domine** les 55 % de changements de rôle liés au ballon (`L112b` ; après le `L116` : « ballon : tenu » 29,1 %, « ballon : passe » 24,4 %) : **début de passe**, **fin de passe** (réception) ou **changement de porteur** (perte, récupération, ballon libre repris), chacune en part et par minute ;
2. dans chacune, part du **jeu** (nouveau presseur, nouveau marquage justifié par la nouvelle situation) et part du **va-et-vient** (retour au rôle quitté dans le délai de réaction du joueur) ; même lecture à la perte (lien `L105`) ;
3. **à quel coût réaliste** on peut réduire la sous-cause dominante : mécanisme à toucher (lectures du code citées), lignes de code moteur estimées, risque sur la charge et le pressing, estimation de `L118b`.

**Déclenchement de `L118b`** : le va-et-vient fait **au moins 25 %** des changements de rôle de la sous-cause dominante. Sinon : `L118b` n'est pas créé, ce ticket clôt S1.

**Blocked by :** `L117`. **Bloque :** `L119` ; `L118b`, s'il est créé.

**Place de `L118b` (décision du propriétaire du 10/12/2026)** : **après la porte A** (`L121`), aux deux conditions remplies par la chaîne : `L118a` livré avant, et la porte A mesure les changements de rôle (tronc commun du `L121`). Si l'une des deux tombe, `L118b` reste avant la porte A. Après elle, il se mesure contre la porte A à sa propre clôture.

**Recalage après le `L116` (point 0 de la roadmap, 10/12/2026)** : le `L116` n'absorbe **rien** des changements de rôle (15 614 → 15 554 par match, − 0,4 % ; causes « ballon : tenu » 4,47 → 4,45 et « ballon : passe » 3,76 → 3,72 par minute, sonde 100 matchs, PC). Hypothèse inchangée ; base de mesure = `.scratch/v2-realisme/mesures/L116-apres-sonde-analyse.log` (15,29 changements de rôle par joueur et par minute).

**Status:** à faire

## Estimation

**Roadmap « portes » (10/12/2026)** : `L118a` seul = **2 h 45** (travail 2 h 05 : sonde 30 min, lecture de code et découpage des trois sous-causes 45, rapport chiffré et coût de `L118b` 50 ; + **clôture allégée 40 min**, ticket de mesure seule, décision du propriétaire du 10/12/2026 ; 3 h 25 avec une clôture complète). `L118b`, s'il est déclenché : **4 h 55** (détail ci-dessous), ticket à créer.

**Réestimation avant la chaîne (10/12/2026, décision du propriétaire)**, pour mémoire : **8 h 20**, en deux tickets à la création de la correction (`L118a`, `L118b`), chacun avec sa clôture : diagnostic **3 h 25** = travail 2 h 05 (sonde 30 min, lecture de code 45, rapport 50) + clôture 80 ; correction **4 h 55** = travail 3 h 35 (modèle 30 min, développement 60, tests 35, mesures et lecture 50, seconde version probable comme au `L113` 40) + clôture 80. Sans correction : 3 h 25. Correction au-delà de 4 h, examinée pour découpage : non, un seul mécanisme (engagement des rôles au changement de porteur), seconde version comprise ; à revoir si elle dépasse 300 lignes de code moteur. Règle : travail + **80 min par clôture** (intégration × 1,5 du registre, environ 30 min, plus la clôture expert + QC, environ 50 min ; réel des `L113` et `L114` : 100 et 65 min). Contrat compris : classification et critère d'arrêt relus, modèle soumis au propriétaire, critères déclarés au comparateur (`--criteres`) avant la série.

Estimation initiale : diagnostic 2 h 30 ; correction 3 h 30 si elle a lieu (découpage si plus de 300 lignes de code moteur). Confiance : faible. Temps machine à part : sonde de 100 matchs (environ 20 min), puis sonde et banc avant/après.

## Acceptance criteria

- **Classification** : systémique (diagnostic, aucun code moteur).
- **Critère d'arrêt** : le diagnostic ne peut pas séparer début de passe, fin de passe et changement de porteur sans instrumenter le moteur : retour au propriétaire (pas d'instrumentation moteur dans ce ticket ; la sonde peut être étendue).
- [ ] Sous-cause dominante chiffrée (début de passe, fin de passe, changement de porteur ; part et par minute), 100 matchs, graines 0 à 99, PC
- [ ] Jeu contre va-et-vient dans chaque sous-cause, à la passe et à la perte
- [ ] Coût réaliste de la réduction (mécanisme, lignes de code moteur, risques) ; décision `L118b` oui/non au propriétaire, avec son contrat si oui
- [ ] Moteur inchangé (`v2engine/` hors diff)

**Pour `L118b`, s'il est créé** (repris de l'ancien `L118`) : engagement qui survit au changement de porteur, dérivé d'un temps existant, sans constante nouvelle, modèle soumis au propriétaire avant le code ; critères : changements de rôle 15,3 → au plus 12 par minute, allers-retours en 2 s − 30 % ; charge, pressing, couverture, ballons libres, buts et xG en transition dans le bruit ; critère d'arrêt : charge par poste hors bande, récupérations en 5 s ou couverture dégradées, constante nouvelle nécessaire.

## Comments
