# CAL-01 — Checkpoint de calibration par porte

Créé le 17/12/2026 (DEC-090), lot `methode/CAL-01` (3 h), section « Outillage et méthode ». Revue de la feuille de route, partie 2.

**Rôle :** voir la dérive des volumes à chaque porte, pas seulement à la calibration (L80 à L82). La cible de calibration est actée : 5,7 → 2,7 buts par match (`docs/SANITY_BAND.md`). CAL-01 **ne refuse jamais une porte** : il produit un rapport attaché à la porte.

## 1. Entrée

- **Quand :** le jour de chaque porte, après la série de la porte : `L142` (porte 1), `L54` (porte 2), `L106` (porte 3), `L144` (porte 4). Jamais avant.
- **Série :** 20 matchs, **graines 1 à 20**, sur la révision de la porte, poste PC, machine seule (aucune autre série en parallèle), 10 processus, comme la série main du 17/12/2026 (la baseline staging a tourné à 18, voir section 3) :
  `.venv\Scripts\python.exe -m scripts.bench_series 20 --debut 1 --processus 10 --json .scratch/v2-realisme/mesures/cal-NN-porte-<id>.json`
- Durée : environ 5 à 7 min de machine, environ 30 min avec la lecture et le rapport.

## 2. Mesure

Les dix volumes de `docs/SANITY_BAND.md`, lus dans le JSON comme **moyenne sur les 20 matchs de la liste `par match`[clé]** (chaque match pèse autant), lecture de la baseline. Pour les parts (tirs cadrés, passes réussies), cette moyenne diffère de la valeur agrégée du haut du JSON (tirs cadrés de la baseline : 36,3 % en moyenne par match, 36,5 % agrégé) : on compare toujours moyenne par match contre moyenne par match.

| Volume | Clé du JSON | Unité |
|---|---|---|
| Buts par match | `buts par match` | buts |
| Tirs par équipe | `tirs par équipe` | tirs |
| Tirs cadrés | `tirs cadrés (part)` | % |
| Passes (2 équipes) | `passes par match` | passes |
| Passes réussies | `passes réussies (part)` | % |
| Centres par équipe | `centres par équipe` | centres |
| Corners par match | `corners par match` | corners |
| Fautes par match | `fautes par match` | fautes |
| Hors-jeu par match | `hors-jeu par match` | hors-jeu |
| Tacles par match | `tacles par match` | tacles |

## 3. Référence

**Baseline staging du 17/12/2026** (20 matchs, graines 1 à 20, PC, `claude/v2-realisme-staging` 928393f ; `.scratch/v2-realisme/mesures/staging-staging-20.json`), recopiée dans `docs/SANITY_BAND.md` :

| Buts | Tirs / équipe | Cadrés | Passes | Réussies | Centres / équipe | Corners | Fautes | Hors-jeu | Tacles |
|---|---|---|---|---|---|---|---|---|---|
| 5,1 | 17,4 | 36,3 % | 1 299 | 83,3 % | 4,4 | 4,0 | 24,0 | 5,2 | 44,6 |

Réserve de mesure : la baseline staging a tourné sur 18 processus, la série main du même jour sur 10. Les volumes ne dépendent pas du nombre de processus (une graine par match), mais la durée par match si (124 s contre 172 s) : CAL-01 tourne à 10 processus pour que la durée reste comparable.

## 4. Rapport

Fichier `.scratch/v2-realisme/mesures/cal-NN-porte-<id>.md` (gabarit : `.scratch/v2-realisme/mesures/cal-XX-porte-ID.md` ; Windows refuse `<` et `>` dans un nom de fichier). Un tableau à trois colonnes de mesure (baseline staging, mesure de la porte, écart en %), plus la bande et le verdict de chaque volume :

- `dans la bande` : dans la bande de `SANITY_BAND.md` ;
- `hors bande (témoin)` : hors bande, écart à la baseline inférieur ou égal à ± 15 % ; rappelé au CAL-01 suivant, aucune dette (libellé ajouté pour le cas « simple témoin » de la décision du propriétaire) ;
- `hors bande (nommé en dette)` : hors bande, écart à la baseline supérieur à ± 15 % vers la bande ou sans lot d'origine identifiable ; inscrit au tableau des dettes ;
- `hors bande (à diagnostiquer avant la prochaine porte)` : hors bande, écart à la baseline supérieur à ± 15 % **en s'éloignant de la bande**, avec un lot d'origine identifiable ; nommé en dette aussi.

Un volume dans la bande mais à plus de ± 15 % de la baseline est noté `dans la bande` avec l'écart en commentaire.

## 5. Seuil d'alerte

- Écart à la baseline **supérieur à ± 15 %** : le volume est nommé en dette au tableau des dettes (`docs/agents/portes.md`) avec son lot d'origine probable (exemple : « buts + 18 % → dette portée par L20 / L23 »).
- Volume hors bande mais écart **inférieur ou égal à ± 15 %** : simple témoin, rappelé au CAL-01 suivant.
- 20 matchs donnent une direction, pas une significativité : aucun test statistique n'est tiré de CAL-01 (voir `POOL-01` pour les effets à confirmer).
- **Bruit attendu** (réserve A2 de l'expert, acceptée par le propriétaire le 17/12/2026 : « Colonne « bruit attendu » (Recommandé) ») : sur 20 matchs, le hasard seul déplace déjà les buts d'environ 15 % d'une série à l'autre (erreur type de la différence ≈ 0,77 but). Le rapport porte, pour chaque volume, une colonne d'information « bruit attendu » : deux erreurs types de la différence des deux moyennes, calculées sur les listes `par match` des deux séries (√(s²_porte / 20 + s²_baseline / 20) × 2), en % de la baseline. Une dette dont l'écart reste dans ce bruit est marquée « dans le bruit ». Le seuil de ± 15 % est inchangé.

## 6. Ce que CAL-01 n'est pas

- Pas un critère de porte : la porte reste verte ou rouge sur ses propres critères de phase.
- Pas une cible : avant `L80`, aucun ticket ne vise un volume (règle d'or de `CLAUDE.md`).
- Pas un réglage : aucune constante n'est touchée à la suite d'un CAL-01 ; une alerte ouvre au plus un diagnostic.

## 7. Leviers par volume (annexe, DEC-109)

Ajoutée le 17/12/2026 sur décision du propriétaire (lot `methode/CAL-01-LEVIERS`, 2 h, qui la vérifie et la complète). Pour chaque volume hors bande, les comportements du moteur qui peuvent le faire bouger : les « leviers ». **Si un volume reste hors bande après `L80` à `L82`, ce n'est pas un raté de calibration : c'est le signal qu'un levier manque, et la suite est un ticket de comportement, pas un ticket de calibration.**

| Volume | Leviers candidats (lots) | Ce que fait le levier |
|---|---|---|
| Buts par match | `L39`, `L70`, `L148`, `L157` | centres (erreur continue, variété), fatigue (exécution et lucidité), prudence du porteur selon le coût de la perte, redécision après la rotation |
| Centres par équipe | `L39` | décision et exécution du centre |
| Corners par match | `L39`, `L60`, `L61` | centres contrés ou dégagés en corner ; placement et exécution du corner |

Les sept autres volumes (tirs, tirs cadrés, passes, passes réussies, fautes, hors-jeu, tacles) n'ont pas encore de levier nommé : le lot `CAL-01-LEVIERS` les complète avant le premier CAL-01. Un levier lit son volume en **témoin**, jamais comme cible avant `L80` (règle d'or de `CLAUDE.md`).
