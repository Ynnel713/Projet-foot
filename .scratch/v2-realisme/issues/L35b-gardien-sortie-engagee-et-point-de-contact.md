# L35b: Gardien : sortie engagée et course vers le point de contact

**Origine :** lot `L35` (06/12/2026), sonde `.scratch/v2-realisme/mesures/L35-sonde-sorties.py` et changement 4 rejeté. **Priorité :** P1 (le gardien perd la plupart des sorties serrées). **Catégorie :** décision et mouvement.

**Constat mesuré (06/12/2026, PC, 38 matchs, code du `03m`) :** sur 135 sorties accordées par la course (toutes sur ballon en mouvement), celles où le gardien a moins de 1 s d'avance au point de contact (82) ne lui rendent le ballon que 5 fois (l'adversaire 45 fois, 10 buts encaissés dans les 15 s) ; avec 1 s ou plus (53), 25 fois. Exiger 0,5 s de plus au contact (changement 4 du `L35`) a fait chuter les sorties disputées gagnées de 14 % à 7 % : l'avance au contact se recalcule à chaque instant, et un gardien déjà sorti fait demi-tour dès qu'elle passe sous le seuil. Autre cause probable : en sortie, il court vers `loose_ball_target` (près du ballon), pas vers son point de contact.

**What to build :**
- **Sortie engagée** : une fois sorti, le gardien n'abandonne que si l'adversaire touchera clairement le ballon avant lui (seuil de renoncement distinct du seuil de sortie, hystérésis), pas à chaque fluctuation de l'avance.
- **Course vers le point de contact** (`gardien.contact`) plutôt que vers `loose_ball_target`, en sortie.
- Puis, seulement ensuite, essayer une marge au contact plus grande (série à part).

**Mesurer :** sorties disputées gagnées, ballon à 3 s à l'adversaire, tir adverse dans les 5 s, demi-tours en sortie (indicateur à créer), sorties par match.

**Blocked by :** `L35`. **Status :** à faire

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 20 min |
| Développement | 40 min |
| Tests | 30 min |
| Intégration et vérifications | 30 min |
| **Total (travail effectif)** | **2 h** |

Confiance : moyenne. Temps machine hors total : deux séries de 100 matchs (≈ 19 min chacune sur le PC), sonde (≈ 4 min), suite complète (≈ 3 min).

## Acceptance criteria

- [ ] Critères chiffrés posés avant le code
- [ ] Scène : sortie engagée qui ne fait pas demi-tour sur une fluctuation de l'avance
- [ ] Série : sorties disputées gagnées en hausse d'au moins 3 points, demi-tours en baisse
- [ ] Déterminisme ; suite complète au compte attendu

## Comments
