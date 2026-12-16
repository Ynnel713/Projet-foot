# L51a: Défense centrale : d'où viennent les allers-retours, le yo-yo de la ligne et les sauts de place (diagnostic)

**Status:** livré (16/12/2026), validé expert + QC ; phase 1, premier ticket du lot `L51` (il le bloque : règle 2 du `L136`, en tête parce qu'il bloque le ticket en cours) ; diagnostic, aucun code moteur.

**Origine :** lot `L51` (anciens `10b3` et `10c2`) ; dettes n° 3 et n° 21 de `docs/agents/portes.md` (DEC-059, `L141`) ; point à surveiller n° 2 de l'expert du `L141` (retournements de la dernière ligne + 40 % depuis la porte A, sans ticket ni seuil). Méthode (`CLAUDE.md`) : défaut systémique, diagnostic sans code moteur avant tout correctif ; les propositions d'origine des `10b3` (lisser la place) et `10c2` (hystérésis, `DEPTH_DROP_M` rechiffré) seraient des rustines et ne sont pas reprises.

**Ce que verra le spectateur :** rien ne change à l'écran ; le diagnostic dit où naissent quatre défauts visibles : défenseurs qui font demi-tour en se replaçant, dernière ligne qui monte et redescend, place des centraux qui saute à chaque passe adverse, couvreur de la profondeur qui disparaît quand la passe en profondeur part.

**Classification :** diagnostic (mesure seule, aucun fichier de `v2engine/`). **Critère d'arrêt :** voir le contrat.

**Blocked by :** `L141` (porte 0 verte). **Bloque :** les correctifs du `L51` (`L51b`, `L51c`, `L51d`, créés selon le diagnostic).

## Estimation

Contrat 30 min ; sondes (Q1, Q3, Q4, écriture et essais) 1 h 10 ; lecture et rapport 40 min ; clôture allégée 40 min. **Total 3 h**, confiance moyenne. Temps machine à part : environ 1 h (Q1 deux fois 40 matchs, Q2 20 matchs, Q4 20 matchs).

## Contrat (16/12/2026, déclaré avant la série ; avis de Fred, niveau 3, DEC-060, appliqué sous la délégation du propriétaire du 15/12/2026)

PC, `--processus 12`, graines appariées ; copies de travail dans `C:\simulafoot-series\`.

- **Q1, dette n° 21** : `mesures/L135-termes-de-la-place.py 40 --processus 12 --json` sur `b0d3924` puis sur `df572f6` (graines 0 à 39) ; changements de sens de la place en rôle replacement sans ballon, comparés terme par terme. Lecture : un terme est une **cause** s'il porte au moins 25 % de l'écart et que son IC à 95 % (bootstrap par match) exclut 0. Si la sonde ne tourne pas sur une révision, seule son enveloppe est adaptée, dans `.scratch/`.
- **Q2, retournements de la dernière ligne + 40 %** : seuls deux changements du moteur séparent `eeded09` (porte A) de `b0d3924` (`git log --first-parent eeded09..b0d3924 -- v2engine/` : `a8f0f34` = `L128`, puis `07a30c4` = `L133` ; `1713e8b` a le moteur de `eeded09`, `07a30c4` celui de `b0d3924`) ; bissection : `scripts.sonde_hauteur_ligne 20 --processus 12` sur `a8f0f34` (graines 0 à 19), contre les graines 0 à 19 de `L121b-cand-ligne-100.json` (`eeded09`) et de `L141-ref-ligne-100.json` (`b0d3924`), même sonde. Lecture : commit retenu si son saut est d'au moins 1,0 par joueur et par minute. **Contrôle obligatoire** sur ce commit : part des retournements ajoutés sans changement de sens de la place ; au-delà de 50 %, effet de seuil de la sonde (comptage au-dessus de 1 m/s, retour à pleine allure du `L128`), pas un défaut : la ligne de garde est alors reformulée, sur décision du propriétaire.
- **Q3, `10b3`** : Q1 filtrée sur les DC, à 0,1 s, sur `df572f6` : histogramme des sauts de place, part des sauts de plus de 2 m, cause (pression perdue ou retrouvée, plafond, retard de ligne).
- **Q4, `10c2`** : sonde `mesures/L51a-couverture.py` (lecture de `MatchTrace.depth_covers`), 20 matchs, `df572f6` : changements de couvreur par match, durée médiane d'un épisode, part des épisodes finis par la perte du porteur adverse (passe), part des passes adverses de plus de 20 m vers l'avant pendant lesquelles le couvreur disparaît. Seuil : **≥ 50 %** confirme la cause « couverture liée au porteur ». `DEPTH_DROP_M` (3 m, sans origine relevée) : noté, rechiffré seulement sur proposition au propriétaire.

**Lignes de garde (reprises à la porte 1, `L142`)** : retournements de la dernière ligne 8,88 par joueur et par minute au plus, bande + 5 %, contre `df572f6` (`L141-cand-ligne-100.json`) ; ligne 2 de la porte A + 5 % au plus contre `df572f6` (significatif après Holm : retour au propriétaire) ; buts, tirs, face-à-face en témoins, bande ± 5 %, jamais une cible.

**Critère d'arrêt** : causes retenues expliquant ensemble moins de 50 % de l'écart de Q1 ou de Q2 : aucun correctif créé, retour au propriétaire ; une cause qui ne se corrige qu'avec une marge ou une durée sans attribut : idem.

**Découpage du lot (créés seulement si leur cause porte au moins 20 % du total mesuré)** : `L51b` référence pendant la passe (pression et couverture lisent la dernière possession adverse et le receveur visé, une seule couche, durée tirée du vol, sans hystérésis ; vérifier d'abord que le moteur expose le receveur visé, sinon niveau 3) ; `L51c` plafond de l'attaquant le plus avancé (changement de référence perçu avec le délai de réaction existant) ; `L51d` si Q2 désigne un commit fautif. Correctifs systémiques sur leur cause, une série `bench_series` avant/après de 100 matchs chacun (`--criteres` déclarés avant), fusion après la porte 1.

## Résultats (16/12/2026, PC, mesure seule)

Moteur inchangé : aucun fichier de `v2engine/` touché ; sondes dans `.scratch/v2-realisme/mesures/` (`L51a-termes.py`, dérivée de `L135-termes-de-la-place.py` avec la population DC séparée et la taille des sauts ; `L51a-couverture.py` ; `L51a-retournements-place.py` ; lectures `L51a-bissection.py`, `L51a-q1-lecture.py`). Neutralité : empreintes du match 0 identiques à celles du banc sur chaque révision (`L51a-couverture-20.log` match 0 = 7 buts du banc `df572f6` ; `L51a-retournements-*` : 2 685 retournements au match 0 sur `eeded09`, comme `L121b-cand-ligne-100.json`) ; reconstruction exacte de la place par termes (0 écart de plus de 1e-6 m).

| Question | Mesure | Lecture déclarée | Résultat |
| --- | --- | --- | --- |
| Q2, retournements + 40 % | `L51a-bissection.log`, graines 0 à 19 | commit retenu si saut ≥ 1,0 | `eeded09` → `a8f0f34` (`L128`) : 6,264 → 8,775, **+ 2,511 [+ 2,257 ; + 2,764]**, retenu ; `a8f0f34` → `b0d3924` (`L133`) : + 0,022 [− 0,083 ; + 0,126], non retenu |
| Q2, contrôle de l'effet de seuil | `L51a-retournements-controle.log` | plus de 50 % des retournements ajoutés sans changement de sens de la place → effet de seuil | **13,7 %** sans changement de sens de la place (11,8 % avant, 12,4 % après) : **défaut de comportement**, pas un effet de seuil ; le `L128` (retour à pleine allure) fait franchir 1 m/s à une place qui oscille déjà |
| Q1, dette n° 21 | `L51a-q1-lecture.log`, 40 matchs appariés, `b0d3924` → `df572f6` | cause : ≥ 25 % de l'écart, IC hors 0 ; arrêt si les causes < 50 % (échelle non précisée au contrat) | changements de sens de la place (replacement sans ballon) : à 0,5 s, 16,47 → 16,59 par minute de rôle (+ 0,7 %, écart [− 0,145 ; + 0,378]), **aucune cause (0 %) : arrêt** ; à 0,1 s, 23,86 → 24,22 (+ 1,5 %, [− 0,119 ; + 0,841]), **causes : hauteur de ligne 45 % [+ 0,017 ; + 0,306] et ballon 26 % [+ 0,003 ; + 0,180], 71 % : pas d'arrêt**. **Q1 est ambiguë entre les deux échelles** (contrat appliqué tel que déclaré, après refus du QC). Remarque hors contrat, qui ne tranche rien : aux deux échelles, l'écart total de changements de sens de la place a un IC qui contient 0 |
| Q3, `10b3` | `L51a-q1-lecture.log` (DC, `df572f6`) et `L141-cand-ligne-100.log` | histogramme, part > 2 m, cause | sauts de la place d'un DC (≥ 0,6 m en 0,1 s) : 53,4 par minute de rôle ; **plus de 2 m : 13,7 par minute (25,6 %)** ; terme des sauts de plus de 2 m : **retard de ligne 57 %**, hauteur de ligne 27 %, cerveau 7 %. Le retard de ligne transmet chaque saut de la hauteur de ligne avec le délai de Teamwork (`_line_for`) ; il ne le duplique pas (réserve A1 de l'expert) : un joueur avec retard voit un seul saut, retardé, attribué au retard. Les deux termes sont un seul phénomène, les sauts de la hauteur de ligne, qui portent ensemble environ 84 % des sauts de plus de 2 m Sauts francs de la ligne (équipe, > 2 m) : **passe (pression perdue ou retrouvée) 63 %** (9,28 sur 14,69 par minute), plafond 37 % (s'applique ou cesse 3,51 ; même attaquant 1,29 ; autre attaquant 0,61) |
| Q4, `10c2` | `L51a-couverture-20.log`, 20 matchs, `df572f6` | ≥ 50 % confirme « couverture liée au porteur » | 297 épisodes de couverture par match, **médiane 0,5 s** (quartiles 0,2 et 0,9 s) ; 23,4 % [22,6 ; 24,3] finis par la perte du porteur adverse ; **passes adverses de plus de 20 m vers l'avant avec un couvreur au départ : 27 (1,4 par match), couvreur disparu pendant le vol : 100 %** (27 sur 27 ; borne basse exacte de Clopper-Pearson à 97,5 % : 87 %, l'IC bootstrap [100 ; 100] étant dégénéré) : cause **confirmée**, d'ailleurs structurelle dans le code (pas de porteur, pas de couvreur). 77 % des épisodes finissent hors passe (porteur pressé ou libéré, autre couvreur désigné) : instabilité propre, non attribuée plus finement |

**Lecture d'ensemble** :
- la dernière ligne fait du yo-yo parce que sa place oscille (Q2) ; la place oscille surtout parce que la hauteur de ligne saute à chaque passe adverse (pression et couverture n'existent qu'avec un porteur : Q3, Q4), que le retard de ligne transmet avec le délai de Teamwork ; le plafond de l'attaquant le plus avancé porte le reste (37 % des sauts francs) ;
- le `L128` n'est pas fautif : il a rendu visible, en retour à pleine allure, une oscillation antérieure. Aucun `L51d` ;
- la dette n° 21 (+ 5 % d'allers-retours en 2 s depuis la phase 0) : Q1 ambiguë. À 0,1 s, la part attribuable à la place vient de la hauteur de ligne et du ballon, déjà visés par le `L51b` (sauts de la hauteur de ligne à la passe) ; à 0,5 s, rien dans la place. Aucun correctif propre à la dette n° 21 n'est créé ; elle se relit à la livraison du `L51b` (ligne 2 de la porte A, contre `df572f6`), et la question revient au propriétaire si elle ne baisse pas.

**Découpage (seuil : cause ≥ 20 % du total mesuré)** :
- `L51b` créé : référence de la ligne pendant la passe (pression et couverture de la profondeur lues sur la dernière possession adverse et le receveur visé, `BallState.receiver`, déjà exposé) ; causes : 63 % des sauts francs de la ligne, 100 % des disparitions du couvreur pendant une passe en profondeur ;
- `L51c` créé : plafond de l'attaquant le plus avancé (37 % des sauts francs) ;
- `L51d` non créé (Q2 : commit `L128` retenu mais non fautif).
Les deux correctifs sont systémiques, en phase 1, avant la porte `L142`, chacun avec sa série avant/après ; ils ne sont pas ouverts (demande du propriétaire du 16/12/2026 : « Arrête toi après ce ticket »).

**Question au propriétaire (Q1 ambiguë)** : à l'écran, la dette n° 21, ce sont des défenseurs qui, en se replaçant, font demi-tour un peu plus souvent (+ 5 %) qu'avant la phase 0. Le diagnostic ne tranche pas : à l'échelle fine (0,1 s), une part vient des sauts de la hauteur de ligne, que le `L51b` corrige ; à l'échelle de 0,5 s, la place n'y est pour rien et la cause serait dans la façon dont le joueur suit sa place. Avis de Claude : mesurer la ligne 2 à la livraison du `L51b` ; si elle ne revient pas dans la bande, ouvrir un diagnostic de la couche d'exécution (mouvement et perception) en fin de phase 1. Si l'avis est faux, la ligne de garde de la porte 1 montre encore la dette, sans dégât à l'écran au-delà de + 5 %.

## Durée réelle

Contrat et Fred 30 min ; sondes (écriture, essais, contrôle de l'effet de seuil) 55 min ; lecture et rapport 35 min ; clôture allégée (expert, deux passages du QC, correction de la lecture de Q1 et de la réserve A1) 45 min. **Total 2 h 45 pour 3 h estimées (− 8 %).** Temps machine à part : Q2 2 × 4 min + contrôle 2 × 4 min, Q4 4 min, Q1 2 × 10 min.

## Décisions de Fred
- DEC-060 (niveau 3, appliquée sous la délégation du propriétaire du 15/12/2026) : contrat du diagnostic et découpage du lot.

## Comments
- 16/12/2026, Claude : ticket créé à l'ouverture du lot `L51` (premier de la phase 1). Le propriétaire a demandé le 16/12/2026 : « Arrête toi après ce ticket » : la délégation du 15/12/2026 s'arrête à la clôture du `L51a` ; les correctifs `L51b` à `L51d` éventuels sont créés mais pas ouverts.
- 16/12/2026, clôture (passage 1) : QC REFUSÉ (lecture de Q1 sur la seule échelle 0,5 s et filtre de significativité non déclaré) ; corrigé : Q1 déclarée ambiguë, contrat appliqué tel quel ; QC VALIDÉ au second passage.
- 16/12/2026, expert : APPROVED_WITH_RESERVATIONS. A1 (réserve) : « un saut de ligne en donne deux » est faux, le retard de ligne transmet le saut sans le dupliquer ; acceptée et appliquée sous la délégation du propriétaire du 15/12/2026 (« Je valide automatiquement toutes les recommandations de Fred et des experts »), qui couvre ce ticket : sa demande du 16/12/2026 « Arrête toi après ce ticket » l'arrête après le `L51a`, pas avant (l'expert supposait la délégation déjà close : prémisse démentie). A2 (facultatif, dette n° 21 « pas principalement dans la place ») : déjà couvert par la correction de Q1 du QC. A3 (facultatif, borne exacte de Q4) : appliqué. Décision de clôture : VALIDÉ.
