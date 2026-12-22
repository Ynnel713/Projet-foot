# L55c: Timing du saut et hauteur de contact de la tête

**Status:** à faire

**Origine :** découpage du `L55` au lancement (DEC-228), demande du propriétaire du 22/12/2026 : « la hauteur du ballon et de la détente, un ballon légèrement trop haut ne pourra pas être repris avec force. Le timing du saut joue énormément chez les bons joueurs de tête » ; modèle de Fred (DEC-229, niveau 3, validé par le propriétaire le 22/12/2026 : « Tout valider »). Phase 2 (défense), ajouté à la fin de la phase, avant la porte 2 (`L54`), règle 2.

**Blocked by :** `L55b`. **Bloque :** porte 2 (`L54`), `L56`, `L57`, `L58`, `L80`.

## What to build (DEC-229)

- **Timing du saut :** écart Δt ~ N(0, σ_t), tiré une seule fois par joueur et par ballon aérien (flux DUEL, jamais à chaque pas) ; plafond effectif = plafond − ½·g·Δt² (la tête n'est pas au sommet de la parabole du saut). σ_t de 0,15 s (Heading 11) à 0,03 s (Heading 99), linéaire (non trouvé). Le même plafond effectif sert à l'atteinte du ballon, au duel aérien (`duel_aerien.effective_height_m`, sans bonus en plus) et à la marge de force.
- **Hauteur de contact :** marge m = plafond effectif − z du contact ; vitesse de la tête u multipliée par un facteur 1 si m ≥ M_cou, linéaire jusqu'à F0 à m = 0 (tête tendue) ; M_cou = 0,20 m, F0 = 0,3 (non trouvés).
- **Contact au front :** seul, le joueur prend le ballon au plafond moins M_cou (il le laisse descendre) ; disputé, il doit être premier (bout du saut, plus faible).
- **Attribut :** Heading seul porte le timing (exécution apprise) ; Jumping Reach reste la hauteur maximale (R5) ; Heading entre dans le duel aérien (carte des attributs modifiée, décision du propriétaire du 22/12/2026 : « Tout valider »).

## Contrat (repris au lancement, avant le code)

- **Classification :** systémique (la hauteur atteinte touche l'atteinte, le duel aérien et la défense des centres) ; fusion après la porte 2.
- Critères (DEC-229) : perte de hauteur moyenne 0,11 ± 0,03 m à Heading 11, sous 0,01 m à 99 ; duel entre deux joueurs identiques sauf Heading (99 contre 11) : 60 à 66 % pour le 99 ; contact tendu (marge sous 0,05 m) à 45 % ou moins de la vitesse d'un contact au front ; Δt identique à tous les pas d'un même vol (test unitaire).
- **Critère d'arrêt :** batterie de 12 indicateurs ou gardes hors de la bande DEC-155, duels aériens par match hors de la bande, gradient de Heading absent ou au-delà du plafond 99 contre 11 : arrêt, retour au propriétaire.

## Estimation

2 h 30 de travail effectif (Fred, DEC-229), confiance faible ; à reprendre au lancement.

## Comments
