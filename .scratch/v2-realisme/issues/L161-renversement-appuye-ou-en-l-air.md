# L161: Renversement appuyé ou en l'air

**Status:** à faire (17/12/2026) ; phase 4 (attaque, collectif), ajouté à la fin de la phase, avant la porte 4 (`L144`) (règle 2) ; créé par la décision du propriétaire du 17/12/2026 au `L96` (« Plafond 30 m/s (Recommandé) », complément de DEC-070).

**Origine :** au `L96`, le latéral du côté faible se place pour rejoindre l'ailier opposé pendant un renversement frappé fort (vol au plafond `possession.MAX_PASS_MPS`, environ 2,6 s sur 50 m). Le moteur, lui, joue ses changements de côté au sol, dosés pour arriver à 6 m/s (`possession.pass_travel_s` : 3,9 s sur 50 m) ; il ne joue en l'air que la relance longue de construction (`decision.py`, environ l. 668-682). Repère : renversement réel d'environ 2 à 2,5 s sur 50 m (ordre de grandeur, Fred) ; frappe de l'intérieur du pied d'un professionnel 23,5 m/s en moyenne (chapitre de biomécanique du tir, Taylor & Francis, lu le 17/12/2026 par la recherche) ; plafond de 30 m/s confirmé par le propriétaire le 17/12/2026.

**Ce que verra le spectateur :** un renversement d'une aile à l'autre part appuyé (au sol, fort) ou en l'air, et arrive en 2 à 2,5 s environ, au lieu de rouler lentement pendant près de 4 s.

**What to build :** diagnostic d'abord (vitesse de départ, durée et hauteur des changements de côté de plus de 40 m ; part en l'air) ; puis choix du dosage et de la hauteur d'un renversement (Passing, Vision, Technique selon la carte des attributs), règle et constantes proposées au propriétaire avant le code. Lire avec le `L96` (sa série « après » donne la base défensive) et le `L43` (renversement, livré en partie).

**Classification :** à poser au lancement. **Critère d'arrêt :** à poser au lancement, avant le code.

**Blocked by :** porte 3 (`L106`) (ordre des phases). **Bloque :** porte 4 (`L144`).

## Estimation

Analyse 40 min ; diagnostic 40 min ; développement 1 h 30 ; tests 40 min ; intégration et vérifications 50 min. **Total ≈ 4 h 20** (au-delà du seuil de 4 h : découpage à examiner au lancement, par exemple diagnostic seul), confiance faible. Temps machine à part : deux séries de 100 matchs (environ 12 min chacune, PC), suite complète (environ 6 min).

## Acceptance criteria

- [ ] Diagnostic rapporté (100 matchs, PC), repère réel sourcé ou « non trouvé »
- [ ] Règle et constantes validées par le propriétaire avant le code
- [ ] Série avant/après (100 matchs appariés, PC) ; témoins (buts, tirs) ; déterminisme ; suite complète passée

## Comments

- 17/12/2026, Claude : créé au `L96` (complément de DEC-070, décision du propriétaire « Plafond 30 m/s (Recommandé) »).
- 17/12/2026, Claude : la borne du `L96` qui lisait ce vol est retirée (contrat manqué) ; le constat reste : le moteur joue ses changements de côté au sol en 3,9 s sur 50 m, contre 2 à 2,5 s au vrai football ; le ticket garde son objet.
