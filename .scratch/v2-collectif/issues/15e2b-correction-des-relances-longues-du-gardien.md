# 15e2b: Correction des relances longues du gardien

**Découpé le 03/12/2026** du `15e2` (décision du propriétaire : « Je valide »). **Chantier :** `v2-collectif`. **Priorité :** P1. **Catégorie :** décision.

**Constat :** voir `15e2a` (relevé) et `15e1` (indicateur, essai retiré). Relevé du `15e2a` (100 matchs, PC) : 48 % des relances longues du gardien en jeu sont contrées au pied par un adversaire au contact, avant de prendre de la hauteur (0,42 but par match sur 0,44 après une relance longue du gardien perdue) ; 42 des 68 relances ballon en main sont contrées, contre la Loi 12 ; centraux : 32 % contrées. Mécanisme probable : `match._contacts` donne le ballon à tout adversaire sous `CONTROL_RADIUS_M` en début de pas, quelle que soit la direction de la frappe. Pistes proposées : relance à la main protégée (pas de contre, pressing pas au contact d'un gardien ballon en main) ; contre au pied seulement devant le frappeur, dans l'axe de la frappe ; vérifier si le même mécanisme gonfle les passes au sol interceptées du `v2-realisme/44`.

**What to build :** correction ciblée sur la cause principale mesurée au `15e2a`, constantes proposées au propriétaire avant le code. Reprend les critères laissés par le `15e1` (réserves A1 et A2 acceptées) : part des sorties de but jouées long au-delà de 25 m entre 35 et 55 % (repère Premier League environ 47 à 50 %), indicateur des longs ballons gardés avec sa définition livrée, buts par match avec intervalle.

**Attributs :** à préciser au lancement.

**Blocked by :** `15e2a`. **Bloque :** rien.

**Status:** à faire (périmètre, constantes et estimation à préciser après le `15e2a`)

## Acceptance criteria

- [ ] Correction et constantes validées par le propriétaire avant le code
- [ ] Relances longues du gardien gardées en hausse ; buts encaissés après une relance longue du gardien en baisse, avec intervalle
- [ ] Part longue des sorties de but entre 35 et 55 %
- [ ] Déterminisme ; suite complète au compte attendu ; V1 inchangée

## Comments
