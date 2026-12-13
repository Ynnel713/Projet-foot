# L137: Une seule couche par comportement : registre et test automatique (outillage, aucun code moteur)

**Status:** à faire (13/12/2026) ; phase 0, ordre 1 (`L136`).

**Origine :** `L136` (garde-fou « une seule couche par comportement »), décision du propriétaire du 13/12/2026. Leçons `L98c` (« le défaut venait de l'empilement des couches ») et `L115` (rustines posées couche par couche).

**Classification :** systémique (méthode) ; outillage seul, aucun fichier de `v2engine/` modifié. **Critère d'arrêt :** si le test ne peut pas être écrit sans toucher `v2engine/`, arrêt et retour au propriétaire.

**What to build :**
1. **Registre** (`docs/REGISTRE_COUCHES_V2.md`) : pour chaque comportement du joueur (revenir à sa place, tenir sa place, presser, marquer, couvrir, compenser, se replier, appeler, soutenir, porter le ballon, passer, tirer, duel, gardien), la **seule** fonction qui le décide, son allure et sa cible ; ticket d'origine ; attributs lus. Point de départ : inventaires du `L112` et du `L112b`.
2. **Test automatique** (`tests/`) : relève, par lecture du code (analyse statique) ou par traçage d'une scène, les fonctions qui modifient la cible, l'allure ou la vitesse visée d'un joueur ; échoue si une fonction absente du registre en modifie une pour un comportement déjà inscrit.
3. Règle d'usage : tout ticket qui change un comportement met le registre à jour ; l'expert vérifie le registre (refus automatique, `.claude/agents/expert.md`).

**Blocked by :** — **Bloque :** porte 0 (`L141`).

## Estimation

Analyse 1 h ; registre 1 h ; test 1 h 30 ; intégration et clôture 1 h 20. **Total 4 h 50**, confiance faible (forme du test à choisir : statique ou par trace). Au-dessus de 4 h : découpage à examiner au lancement (registre, puis test).

## Comments
