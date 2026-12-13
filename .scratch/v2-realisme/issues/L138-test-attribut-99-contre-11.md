# L138: Test automatique « attribut 99 contre 11 » contre la carte des attributs (outillage, aucun code moteur)

**Status:** à faire (13/12/2026) ; phase 0, ordre 2 (`L136`).

**Origine :** `L136` (garde-fou anti double comptage automatique), décision du propriétaire du 13/12/2026. Leçon `L126` : le double comptage Teamwork / Work Rate n'a été vu qu'à la porte A, par une mesure ponctuelle.

**Classification :** systémique (méthode) ; outillage seul. **Critère d'arrêt :** modification de `v2engine/` nécessaire : arrêt.

**What to build :**
1. Pour chaque attribut V2, des scènes fixes déterministes (graine fixée) où seul cet attribut passe de 11 à 99 ; relevé des effets (allure, cible, délai, réussite, choix) par fonction publique.
2. Table des effets déclarés tirée de `docs/CARTE_ATTRIBUTS_V2.md` (colonne d'état : où l'attribut est branché).
3. Test : échoue si un attribut change un effet non déclaré dans la carte, ou si deux attributs déclarés pour des effets distincts changent le même effet dans la même scène (R1).
4. Rapport de première exécution : écarts trouvés, chacun proposé au propriétaire (déclarer, corriger dans un ticket de la phase 0, ou accepter avec décision citée).

**Blocked by :** — **Bloque :** porte 0 (`L141`).

## Estimation

Analyse 1 h ; scènes et test 2 h ; lecture des écarts 45 min ; clôture 1 h. **Total 4 h 45**, confiance faible. Découpage à examiner au lancement (attributs physiques et mentaux d'abord, techniques ensuite).

## Comments
