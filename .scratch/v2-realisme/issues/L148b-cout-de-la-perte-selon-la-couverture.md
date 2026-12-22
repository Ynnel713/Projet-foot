# L148b: Le coût de la perte selon qui couvre derrière le ballon (correctif)

**Status:** à faire (22/12/2026) ; phase 2 (défense), suite du `L148a`, par la dérogation du `L148` (DEC-233, règle 3 du `L136`) ; systémique : fusion après la porte 2 (`L54`).

**Parent :** `L148` ; diagnostic `L148a` (verdict ambigu tranché par le propriétaire le 22/12/2026, DEC-239 : « Ouvre le L148b comme le recommande Fred »).

**Ce que verra le spectateur :** un central pressé près de sa surface, ou un gardien hors de sa surface que personne ne couvre derrière, choisit plus souvent la passe sûre ou le dégagement que la conduite ou le dribble. Plus haut sur le terrain, rien ne doit changer.

**Cause mesurée (`L148a`, PC, 200 matchs ; lecture corrigée après la réserve A1 de l'expert, acceptée par le propriétaire le 22/12/2026 : « J'accepte ») :** le prix d'une perte (`danger.loss_cost`, grille xT figée) ignore qui reste derrière le ballon. Établi : tiers défensif, gardien dans sa surface, grille calée sur le coût réalisé (but encaissé dans les 15 s) ; gardien sorti, aucun défenseur derrière, coût réel 0,129 contre 0,050 prévu (n 93, environ un cas par match). **Non établi** : le coût plus faible loin de son but (facteurs 0,34 au milieu, 0,09 en attaque), en partie artefact d'horizon (15 s contre la suite de l'action entière pour la grille). La baisse de 47 % (DC) et 73 à 76 % (GK) sous c2 multiplicatif vient surtout des passes rendues bon marché loin de son but, pas du levier de ce ticket : c2 témoin (sans les défenseurs derrière) baisse davantage (72,8 % chez les DC). L'ampleur attendue du levier n'est donc pas connue.

**Première étape, avant tout code (réserve A1) :** sur la base du ticket, avec `scripts/diagnostic_prudence_porteur.py`, mesurer deux variantes : « c2 déf seul » (facteur appliqué dans le tiers défensif seulement, 1 ailleurs) et « c2 gardien sorti seul » ; la baisse d'I1 déf des DC et du gardien, avec son intervalle, est rapportée au contrat. **Si la baisse des DC sous « c2 déf seul » est sous 20 %, le ticket revient au propriétaire avant tout développement.** Option comparée : I4 sur un horizon d'action complète (jusqu'à la perte suivante ou au ballon mort).

**What to build :** le coût de la perte tiré de l'état du jeu (position du gardien, défenseurs derrière le ballon), dans la même couche que `loss_cost` (une seule couche par comportement, `docs/REGISTRE_COUCHES_V2.md`), appliqué partout sur le terrain : ni recalage global de la grille, ni règle de zone ou de poste (`CLAUDE.md`, « Aucune rustine »). Proposition soumise à Fred puis au propriétaire avant le code ; toute constante au propriétaire, test de légitimité au contrat (`docs/AUTHORED_RULES.md`, section 2). Base mesurée d'abord (`scripts/diagnostic_prudence_porteur.py`).

**Hors du périmètre :** la perte en conduite surestimée près de son but (dette D-69) ; elle compense en partie ce défaut (c12 : baisse des DC 5 à 6 %) : rapporter c12 à chaque mesure.

**Témoins :** passes reculant de 10 m ou plus (27,5 % des passes ; ordre de grandeur réel non sourcé 15 à 25 %) ; retraits sous gêne vers sa propre surface (définition à fixer avec une ou deux scènes du propriétaire, la définition du `L95` n'en trouve que 0,2 %) ; buts encaissés dans les 15 s après une perte du gardien ou d'un central ; buts, tirs et face-à-face (règle 4 du `L136`) ; batterie de non-dégradation (`docs/agents/portes.md`).

## Acceptance criteria (à chiffrer au contrat, avant le code)

- Classification : systémique ; critère d'arrêt (DEC-239) : baisse d'I1 déf des DC sous 20 %, ou I1 off hors de ± 10 % : arrêt, retour au propriétaire, sans seconde version.
- Puissance (réserve A2 du `L148a`, acceptée le 22/12/2026 : « J'accepte ») : chaque critère déclare au contrat sa puissance (intervalle attendu à 100 matchs) ; le gradient des DC se lit sur déf / méd (environ 254 décisions de DC par match en tiers médian), pas sur déf / off (4,8).
- [ ] Variantes « c2 déf seul » et « c2 gardien sorti seul » mesurées sur la base (100 matchs, PC) avant le code ; sous 20 % de baisse chez les DC : retour au propriétaire (réserve A1 du `L148a`)
- [ ] Base mesurée (100 matchs, PC) avant le code
- [ ] Modèle et constantes validés par le propriétaire avant le code (avis de Fred joint)
- [ ] En match (100 matchs, PC) : I1 déf des DC et du gardien en baisse (seuils posés au contrat) ; I1 off à ± 10 % ; c12 rapporté
- [ ] Scène : central pressé près de sa surface, gardien sorti, aucun défenseur derrière, passe sûre disponible : il ne conduit plus vers l'adversaire (fréquence chiffrée)
- [ ] Scène : central à Dribbling, Composure et Flair élevés, espace libre devant lui, couverture derrière : il peut encore conduire
- [ ] Critères repris du `L97` : part de conduite des centraux sous celle des milieux ; buts encaissés dans les 15 s après une perte d'un central en conduite ou sur un geste vers 3 à 7 sur 100 matchs (relevé du `L94`)
- [ ] Batterie de non-dégradation sans alerte non expliquée ; déterminisme à graine fixée (deux exécutions, PC) ; suite complète passée

## Estimation

Mesure des variantes de la réserve A1 30 min (plus environ 1 h de temps machine) ; analyse et proposition (Fred, propriétaire) 1 h ; développement 1 h 30 ; tests 45 min ; intégration et vérifications 45 min ; total 4 h 30, confiance faible (forme du coût à établir). Temps machine à part : base et après sur 100 matchs (environ 18 min chacune sans rejeu, 60 min avec), suite complète.

## Comments
- 22/12/2026, Claude : créé à la clôture du `L148a` (DEC-239).
