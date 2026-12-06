# L35c: Gardien : justesse du placement selon Positioning, réglée avec la lecture du tireur

**Origine :** lot `L35` (06/12/2026), changement 3 (part « justesse selon Positioning » du `03n`) mesuré puis retiré du lot. **Priorité :** P2. **Catégorie :** placement et attribut.

**Constat mesuré (06/12/2026, PC, 100 matchs appariés) :** une erreur de placement tirée (0,5 m de moyenne à Positioning 60, de 0,95 m à 11 à 0,15 m à 99, direction au hasard, gardée 3 s) donne + 0,09 m d'écart à la bissectrice au tir, mais + 1,9 tir par équipe et par match (16,1 → 18,0) et + 2,5 sorties de but : le tireur lit la place exacte du gardien (`shooting.keeper_position_factor`, chance du tir), voit une meilleure occasion et frappe plus souvent, plus souvent à côté. Le moteur tire déjà trop. Effet secondaire aussi : gardien moins souvent posé au tir (− 3,8 points), corrigé en gardant l'erreur tant que le tireur arme.

**What to build :** reprendre l'erreur de placement du gardien selon Positioning (code du changement 3 du `L35`, à retrouver dans la session du 06/12/2026 ou à réécrire), avec un réglage qui ne gonfle pas le volume de tirs : par exemple une erreur surtout latérale, plus petite, ou une décision de tir qui lit la place du gardien avec la perception du tireur (erreur de lecture) plutôt qu'au centimètre près. Garder l'erreur tant que le tireur arme. Positioning : rôle à inscrire à la carte ; contexte du registre à décider avec le propriétaire (ADR 0002).

**Mesurer :** écart à la bissectrice par tranche de Positioning (indicateur déjà au banc), tirs par équipe, sorties de but, part cadrée, buts ; essai A/B gardiens forcés à 25 et à 80.

**Blocked by :** `L35`. **Status :** à faire

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 30 min |
| Développement | 45 min |
| Tests | 30 min |
| Intégration et vérifications | 35 min |
| **Total (travail effectif)** | **2 h 20** |

Confiance : faible (interaction avec la décision de tir). Temps machine hors total : deux à trois séries de 100 matchs (≈ 19 min chacune sur le PC), essai A/B, suite complète.

## Acceptance criteria

- [ ] Constantes proposées avant le code
- [ ] Scène A/B : Positioning 99 s'écarte moins que 11
- [ ] Série : tirs par équipe dans le bruit (pas de hausse significative), écart à la bissectrice ordonné par tranche dans l'essai A/B
- [ ] Rayon des attributs conforme à la carte ; déterminisme ; suite complète au compte attendu

## Comments
