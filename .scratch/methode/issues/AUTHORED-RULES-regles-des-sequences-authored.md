# AUTHORED-RULES: Règles des séquences authored

**Status:** livré (17/12/2026), validé expert + QC ; section « Outillage et méthode », rangé juste après CON-01 ; créé par la revue de la feuille de route, partie 3 (DEC-100).

**Document :** `docs/AUTHORED_RULES.md`.

**What to build :** Trois catégories (loi générale, constante physique, séquence authored), test de légitimité en cinq points, grille des quatre cas nommés, règle de commit. Document créé à la revue (partie 3) ; le lot le relit et le complète au fil des cas.

**Classification :** mesure seule (aucun code moteur). **Critère d'arrêt :** document relu et accepté par le propriétaire.

**Blocked by :** `CON-01` (classification du 30 m/s et vérifications de continuité des quatre cas nommés ; ajouté le 17/12/2026 à la demande du propriétaire).

## Estimation

**2 h** (décision du propriétaire du 17/12/2026). Confiance : moyenne.

## Acceptance criteria

- [x] Document relu par le propriétaire
- [x] Les quatre cas nommés renvoyés aux vérifications de `CON-01` (DEC-103 à DEC-106)
- [x] Règle de commit reprise dans `docs/agents/validation-tickets.md` si le propriétaire le demande

## Comments

- 17/12/2026, Claude : créé à la revue de la feuille de route, partie 3 (DEC-100).
- 17/12/2026, Claude : lot lancé (« lance authored-rules ») ; estimation 2 h, confiance moyenne. Fait : grille des quatre cas nommés renvoyée aux vérifications de `CON-01` (30 m/s constante physique provisoire, D-18 vers `L32`, DEC-112 ; 90° et 5 m continus, clos ; 1 m en position forcée, D-16) ; règle « seuil trouvé → ticket » corrigée selon le juste-à-temps (dette d'abord, DEC-108). Question de conception (deux vocabulaires : cinq types du registre, trois catégories du document) soumise à Fred : niveau 3, option A ; décision du propriétaire du 17/12/2026 : « A : forme continue (Recommandé) » (DEC-113) : type `constante authored` du registre renommé `paramètre de loi`, table de correspondance en section 1 ; `FOLLOW_M`, `TRIGGER_S`, `HESITATION_S`, `OFFSIDE_OUT_S`, `REST_DEFENDERS` reclassés `constante de réglage, validée`. Règle de commit : « Oui, partout (Recommandé) » : reprise dans `docs/agents/validation-tickets.md`, `.claude/agents/expert.md`, `.claude/agents/controle-qualite.md`. Critère d'arrêt (document relu et accepté par le propriétaire) : à la lecture du rapport de fin de lot.
- 17/12/2026, propriétaire : document relu et accepté (« Accepté, lance la clôture ») ; critère d'arrêt atteint.
- 17/12/2026, clôture, passage 1 : expert **APPROVED_WITH_RESERVATIONS** (A1 : `TRIGGER_S`, `HESITATION_S`, `OFFSIDE_OUT_S`, `REST_DEFENDERS` reclassés `constante de réglage` sans dette nommée ; A2 et A3 facultatifs : type de `OFFSIDE_TOLERANCE_M` écrit `inconnu`, seuil tout ou rien traité comme rustine dans `expert.md`) ; QC **VALIDÉ**. Réserve corrigée au lieu d'être acceptée : dette D-19 ouverte dans `docs/DETTES.md` (lot porteur `PER-01`), renvois au registre et à `docs/AUTHORED_RULES.md` ; A2 et A3 appliqués.
- 17/12/2026, clôture, passage 2 : expert **APPROVED** (aucune anomalie) ; QC **VALIDÉ** ; décision de clôture **VALIDÉ**. Points à surveiller : au premier ticket moteur qui introduit une constante, contrat avec la section 2 et commit citant la DEC ; avant `PER-01`, rassembler D-16, D-17 et D-19.
- 17/12/2026, durée : estimée 2 h, réelle environ 1 h 45 (− 12 %), clôture en deux passages comprise. Aucune suite de tests ni série (aucun code).
- 17/12/2026, commit refusé par le verrou : contrôle d'intégrité MODIFIE sur `.claude/agents/expert.md` et `.claude/agents/controle-qualite.md` ; empreintes mises à jour (`integrite.ps1 -Action MettreAJour`) avec l'accord du propriétaire : « Oui, mets à jour les empreintes » ; `.claude/qc/empreintes.json` ajouté aux fichiers revus (précédent du `L136`). Passage 3 : expert **APPROVED**, QC **VALIDÉ**, décision de clôture **VALIDÉ**.
