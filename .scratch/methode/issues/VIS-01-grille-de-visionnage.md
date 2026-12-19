# VIS-01: Grille de visionnage et cadence

**Status:** livré (18/12/2026), validé expert + QC ; section « Outillage et méthode » ; créé par la revue de la feuille de route, partie 2 (DEC-093).

**Document :** `docs/GRILLE_VISIONNAGE.md`.

**What to build :** Grille en neuf items, échelle vert / jaune / rouge, au plus deux tickets par visionnage ; cadence d'un match complet par vingt lots livrés (créneaux VIS-02 à VIS-07). Le temps de visionnage du propriétaire est hors budget.

**Classification :** mesure seule (aucun code moteur, aucun code d'interface). **Critère d'arrêt :** sans objet (aucune série) ; arrêt et question au propriétaire si le rejeu reproductible demande du code.

**Blocked by :** aucun.

## Estimation

**5 h** (décision du propriétaire du 17/12/2026). Confiance : moyenne. Temps machine à part.

**Annoncée au lancement (18/12/2026) : 2 h 30 dans ce lot** (mode opératoire et contrôle du rejeu 45 min, repères par item 45 min, suivi des créneaux et fiches VIS-02 à VIS-07 30 min, clôture 30 min) ; le reste du budget (synthèse de chaque créneau) se consomme au moment de chaque visionnage. Confiance : moyenne. Machine : 2 min (contrôle du rejeu).

## Acceptance criteria

- [x] Grille relue par le propriétaire — acceptée le 18/12/2026, avec la précision sur les dettes couvrantes (DEC-120)
- [x] Synthèse et suivi des créneaux VIS-02 à VIS-07 — tableau de suivi dans `docs/GRILLE_VISIONNAGE.md`, match fixé dans chaque fiche ; synthèse remplie à chaque créneau

## Comments

- 17/12/2026, Claude : créé à la revue de la feuille de route, partie 2 (DEC-093).
- 18/12/2026, Claude : lancé (« Lance VIS-01 ») ; le rejeu reproductible existe sans code (`scripts/record_v2_trace.py` et `/v2?fixture=`), contrôlé sur l'indice 1 (Angers 1-0 Troyes, même score que le banc) ; `docs/GRILLE_VISIONNAGE.md` complété : mode opératoire (indice 700 + n, graine, adresse), repères mesurés et dettes par item, règle proposée « un rouge déjà couvert par une dette ouverte ne crée pas de ticket », tableau de suivi des créneaux ; fiches VIS-02 à VIS-07 complétées. Grille soumise au propriétaire. Au passage, demande du propriétaire : trois libellés d'ATT-01b alignés sur la Lecture corrigée du tableau 3 (`docs/ATTRIBUTS_VISIBLES.md`, `docs/NEXT_ACTIONS.md`, D-28).
- 18/12/2026, propriétaire : « Acceptée, avec une précision : la dette qui couvre un rouge doit être ouverte avec un lot porteur avant L80 (ou un ticket déjà prévu). Une dette « renvoyée post-cal » ou « acceptée » ne couvre pas […] Note le numéro de dette dans la ligne rouge du tableau ; si elle est post-cal, elle compte dans les 2 tickets. » ; règle écrite dans la grille (DEC-120), colonne « Dette » ajoutée au compte rendu et aux fiches VIS-02 à VIS-07.
- 18/12/2026, clôture, passage 1 : QC VALIDÉ (réserve de forme : ligne « … » du modèle à cinq colonnes) ; expert APPROVED_WITH_RESERVATIONS, réserve A1 (dette portée par le créneau ou sa porte : ne doit pas couvrir ; D-25 à D-28, D-10, D-12, D-24), facultatifs A2 (indices déjà joués par d'anciennes séries), A3 (fixtures `vis-07a`, `vis-07b`), A4 (place de la mention « Vu au VIS-0n »). Réserve A1 acceptée par le propriétaire le 18/12/2026 : « Accepter A1 ». Corrigés : A1 (règle de la grille et DEC-120), A2, A3, A4, ligne « … ».
- 18/12/2026, clôture, passage 2 : expert APPROVED (facultatif : la puce « Sortie obligatoire » abrège la règle, renvoi à DEC-120 suffisant) ; QC VALIDÉ ; clôture VALIDÉ. Temps réel : environ 2 h 15 pour 2 h 30 annoncées dans ce lot (5 h au budget, reste pour la synthèse des créneaux).
