# L149: Engagement des attributions défensives sans événement du ballon (diagnostic)

**Status:** à faire (14/12/2026) ; phase 2 (défense), ajouté à la fin, avant le `L54` (règle 2) ; diagnostic, aucun code moteur ; **reporté après la calibration** — décision du propriétaire du 17/12/2026 (DEC-082) ; **repli de D-49** (grappes, `L23c`, DEC-202, décision du propriétaire du 21/12/2026 : « porte 2, puis L149 en repli après calibration ») : si, à la porte 2, la sonde du `L23c` montre le pressing attribué en baisse et un total de défenseurs à moins de 10 m encore au-dessus du réel, ce reste est porté ici, **part marquage seule** (choix a du propriétaire du 21/12/2026, réserve A1 de l'expert : « Je choisis a : à la porte 2, la sonde sépare presseur et couverture, la question sur l’engagement du presseur vous revient à part, et L149 ne garde que la part marquage. ») ; l'engagement du presseur n'est pas porté ici ; porte 2 rejouée (24/12/2026, DEC-265) : le lot garde la seule part marquage de D-49

**Mise à jour du 24/12/2026 (`L54b2b`, DEC-274) :** le volet « mémoire du marquage » passe au lot « aller au bout de sa course » (D-84 (b)), premier rang de la phase 4, créé à la reprise.

**Origine :** `L140b` (retrait de la rustine R9, `pass_anchor`), décision du propriétaire du 14/12/2026 : « GO, retire R9 et crée le diagnostic », sur l'avis de Fred (niveau 3). Sans R9, le suiveur du pressing d'équipe lâche puis reprend son receveur quand le point de réception glisse pendant la passe : changements de rôle dus au suivi 1,67 → 2,00 par joueur et par minute, allers-retours en 2 s 0,57 → 0,75 (niveau d'avant le `L113`), ballons libres disputés + 6,7 % (100 matchs, PC). Le marquage clignote aussi (rôle quitté 28,35 → 29,89 par minute, allers-retours 6,29 → 7,01). Piste laissée ouverte par le `L118a` : le va-et-vient des attributions sans événement du ballon.

**Cause supposée (à établir) :** la décision de suivre ou de marquer n'a ni engagement ni mémoire : elle est reprise à chaque tick sur un seuil de distance (`FOLLOW_M` = 15 m, fin de `DefensiveRoles.update`, `v2engine/defense.py`). Un défenseur réel qui a pris un adversaire le garde jusqu'à une vraie raison de le lâcher.

**What to build :** sonde hors moteur, sans code moteur :
1. durée réelle d'un engagement de suivi et de marquage (pas à pas), part des engagements de moins de 2 s ;
2. ce qui rompt chaque engagement : receveur sorti franchement, centre du rayon déplacé (passe, nouveau porteur), autre menace plus urgente, fin du pressing, rôle repris par un autre ;
3. suivi du pressing et marquage traités ensemble (une seule couche pour un comportement, registre `docs/REGISTRE_COUCHES_V2.md`) ;
4. attributs candidats pour la rupture (Concentration, Anticipation, Teamwork), à vérifier dans `docs/CARTE_ATTRIBUTS_V2.md` (règle R1, anti double comptage) et temps de réaction existants (`reaction_delay_s`) ; proposition de correction à la cause, soumise au propriétaire (avis de Fred d'abord), toute constante nouvelle proposée avant le code.

**Interdit :** marge, exception ou constante posée sur le symptôme (règle « Aucune rustine »).

**Classification :** diagnostic (mesure seule) ; le correctif éventuel sera classé à son contrat (systémique attendu). **Critère d'arrêt :** à poser au contrat, avant la série.

**Blocked by :** porte 1 (`L142`). **Bloque :** `L54`.

## Estimation

Contrat 20 min ; sonde 1 h ; lecture et rapport 40 min ; clôture allégée 40 min. **Total 2 h 40**, confiance faible (dépend de ce que la sonde de trace relève déjà). Temps machine, hors total : sonde de trace, 100 matchs (environ 30 min, PC).

## Comments
- 14/12/2026, création (session du `L140b`) sur décision du propriétaire : « GO, retire R9 et crée le diagnostic ».
