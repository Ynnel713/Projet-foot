# CAL-NN — porte <id> (<lot de la porte>)

Gabarit du checkpoint de calibration (`docs/CAL_01_PROTOCOLE.md`, DEC-090). Copier ce fichier en `cal-NN-porte-<id>.md` (par exemple `cal-01-porte-L142.md`) ; ne pas remplir ce gabarit.

- **Date :** JJ/MM/AAAA
- **Révision mesurée :** <commit> (branche <branche>)
- **Série :** 20 matchs, graines 1 à 20, PC, 10 processus, machine seule ; JSON `.scratch/v2-realisme/mesures/cal-NN-porte-<id>.json`
- **Durée par match :** <s> (repères du 17/12/2026 : 124 s main à 10 processus, 172 s staging à 18 processus)

| Volume | Bande (`SANITY_BAND.md`) | Baseline staging 17/12 | Mesure porte | Écart vs baseline | Bruit attendu (2 erreurs types, %) | Verdict |
|---|---|---|---|---|---|---|
| Buts par match | 2,3 – 3,2 | 5,1 | | | | |
| Tirs par équipe | 11 – 14 | 17,4 | | | | |
| Tirs cadrés | 30 – 38 % | 36,3 % | | | | |
| Passes (2 équipes) | 850 – 1 050 | 1 299 | | | | |
| Passes réussies | 78 – 87 % | 83,3 % | | | | |
| Centres par équipe | 10 – 16 | 4,4 | | | | |
| Corners par match | 8 – 11 | 4,0 | | | | |
| Fautes par match | 20 – 28 | 24,0 | | | | |
| Hors-jeu par match | 3 – 5 | 5,2 | | | | |
| Tacles par match | 35 – 48 | 44,6 | | | | |

Verdicts (`docs/CAL_01_PROTOCOLE.md`, section 4) : `dans la bande` / `hors bande (témoin)` / `hors bande (nommé en dette)` / `hors bande (à diagnostiquer avant la prochaine porte)`. Seuil d'alerte : écart supérieur à ± 15 % à la baseline ; une dette dont l'écart reste dans le bruit attendu est marquée « dans le bruit » (réserve A2, `docs/CAL_01_PROTOCOLE.md`, section 5). Valeurs lues comme moyenne de la liste `par match` du JSON (protocole, section 2).

## Dettes nommées

- <volume> : <écart> → dette portée par <lot(s) d'origine> (ligne n° <n> du tableau des dettes)

## Témoins rappelés au prochain CAL-01

- <volume hors bande, écart ≤ 15 %>

## Rattachement

Rapport attaché à la porte <id> ; il ne change pas son verdict.
