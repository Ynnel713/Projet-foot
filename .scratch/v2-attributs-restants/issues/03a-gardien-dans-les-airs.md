# 03a: Gardien dans les airs : sorties sur centres, capter ou boxer

**Découpé du ticket 03 le 04/11/2026** (audit de granularité). Détail : `03-gardien-complet.md`.

**What to build:** sorties sur centres (Command of Area décide, Aerial Reach + Taille règlent la portée, dans la tranche « mains » de `v2-hauteur-ballon/03`), capter ou boxer (Punching, tendance), effet sur le placement des défenseurs (Communication).

**Attributs :** Command of Area, Aerial Reach, Punching, Communication ; Taille.

**Blocked by:** 01, 02 (a, b), `v2-hauteur-ballon/03`.

**Bloque :** `v2-coach-et-gestion-de-match/04` ; `v2-collectif/22a`. → lots : `L78`, `L80`

**Status:** fusionné dans `L58` (04/12/2026, `.scratch/v2-attributs-restants/issues/L58-gardien-dans-les-airs-et-validation-du-jeu-aerien.md`, décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)) ; statut précédent : à faire (constantes à proposer avant le code)

**Périmètre complété le 27/12/2026** (DEC-307) : moment de la sortie, sorties manquées, déviation, lutte avec l'attaquant, rôle d'Anticipation ; détail et tableau dans la fiche du `L58`.

**Point de vigilance :** Punching est une **tendance**, pas une qualité (`docs/TRD_V2.md`) : elle change le style, jamais le niveau.

## Acceptance criteria

- [ ] Command of Area élevé : plus de sorties sur centres ; Aerial Reach + Taille : plus de sorties réussies
- [ ] Punching élevé : plus de ballons boxés, moins captés, à réussite égale
- [ ] Constantes produit et critères chiffrés validés par le propriétaire avant le code
- [ ] Déterminisme à graine fixée ; suite V2 verte ; V1 inchangée
- [ ] Communication (reprise du `v2-realisme/L51c`, clos sans correction le 16/12/2026, DEC-063) : la dernière ligne se cale sur la perception d'un seul défenseur (l'ancre) ; les bonds du plafond de l'attaquant le plus avancé (environ 3,2 par minute d'équipe sans ballon : changement d'attaquant 1,1, d'ancre 1,0, vue rafraîchie 1,05) relèvent d'un défaut de communication ; un gardien qui parle à sa ligne doit les réduire sans rendre la ligne omnisciente (angle mort dans le dos : 28,3 % des pas aujourd'hui ; `L51c-m2` : mise en commun sans voix, 2,3 %, écartée). Mesurer avec `.scratch/v2-realisme/mesures/L51c-diag.py` et `L51c-m2.py` (ils lisent `PerceptionMemory._seen`, champ interne : les relire avant de citer leurs chiffres).
