# L112b: Audit sans ballon, suite : cause du marquage, équipe en possession, doubles comptages, invariants (diagnostic)

**Origine :** `L112` (10/12/2026), réserve A2 de l'expert : l'inventaire du `L112` ne couvre que l'équipe qui défend ; il manque l'équipe en possession hors porteur, l'analyse des doubles comptages d'attributs (Teamwork lu par trois couches : sortie du bloc, retard de lecture de la ligne, tolérance de retour à la place), les constantes de l'allure et de la course, et une trace pas à pas complète (place de référence, erreur de Positioning, point tenu, évitement, vitesse de cible).

**What to build (diagnostic seul, moteur inchangé) :**

0. **Cause exacte du clignotement du marquage (réserve A1 du `L112`)** : pour chaque pas où un attaquant des 25 m reste sans marqueur, la raison : plus aucun joueur libre, tous les libres réservés à une couverture (`_reserve_coverer`), tous écartés par `_leaves_uncovered`, ou autre ; par poste et par situation, 100 matchs.

1. Inventaire des couches du déplacement sans ballon de l'équipe en possession (appels, soutien, tenir sa place, largeur, construction), sur le modèle de celui du `L112`, avec une colonne « constante ».
2. Doubles comptages : pour chaque attribut lu par plusieurs couches (Teamwork d'abord), rayon de chaque lecture et respect des règles R1 à R5 de `docs/CARTE_ATTRIBUTS_V2.md`.
3. Trace pas à pas complétée (`scripts/sonde_trace_sans_ballon.py`) : place de référence, erreur, point tenu, évitement, vitesse de cible ; causes attribuées sur l'état du pas précédent ; **invariants en m/s hors mouvement du ballon, par rôle** (réserve A3 du `L112`) ; lecture commentée de quelques séquences.
4. Rapport : couches classées, propositions au propriétaire, sans code.

**Blocked by :** aucun lot ouvert. **Bloque P1 (`L113`)** : décision du propriétaire du 10/12/2026, « Décision : accepte A1, A2, A3 comme réserves bloquantes. Clôture L112 en diagnostic seulement et commite la sonde L98c + rapport, sans correctif moteur. P1 est bloqué jusqu’à : (A1) mesure exacte de la cause du clignotement de marquage ; (A2) ouverture de L112b avec équipe en possession, double comptage Teamwork et trace complète ; (A3) invariants en m/s hors mouvement du ballon, par rôle. Ensuite P1→P4 séquentiels, une correction par ticket, mesure avant/après et effets secondaires (pressing, couverture, compacité, fatigue, transitions, attaquant). Si P1 dégrade couverture/pressing, stop et retour diagnostic. »

**Lien :** `L112`, `L98b`, `L45` à `L48` (appels sans ballon).

**Status:** à faire

## Estimation

| Poste | Durée |
|---|---|
| Cause du marquage (A1) | 45 min |
| Analyse et inventaire (équipe en possession) | 1 h |
| Doubles comptages | 45 min |
| Trace complétée et son test | 45 min |
| Lecture et rapport | 45 min |
| Intégration | 15 min |
| **Total** | **4 h 15** |

Confiance : faible. Temps machine à part : une série de 100 matchs (environ 20 min, PC), suite complète.

## Acceptance criteria

- [ ] Cause exacte du clignotement du marquage ventilée par raison (A1), 100 matchs, PC
- [ ] Inventaire de l'équipe en possession, avec ticket d'origine, attribut, constante et rôle
- [ ] Doubles comptages analysés (Teamwork au moins), au regard de `docs/CARTE_ATTRIBUTS_V2.md`
- [ ] Trace complétée, causes sur l'état du pas précédent ; invariants en m/s hors mouvement du ballon, par rôle (A3) ; moteur inchangé (empreinte), test
- [ ] Rapport et propositions au propriétaire, sans modification du moteur ; suite complète passée

## Comments
