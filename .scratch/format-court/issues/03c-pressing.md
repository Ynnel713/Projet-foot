# 03c: Pressing : on dispute le ballon, moins longtemps et au bon moment

**Status:** en cours (31/12/2026)

**Origine :** propriétaire, 31/12/2026 (DEC-375, DEC-376) : « Les chantiers prioritairez selon moi sont le pressing et le jeu latéral qui est quasi inexistant pour le moment » ; « Garder, pressing juste après ».

**Ce que voit le spectateur :** le défenseur qui arrive sur le porteur tente vraiment de lui prendre le ballon ; l'équipe sort presser quand une passe vers l'avant arrive à un joueur gêné, ou quand il reçoit en reculant vers son but, plus sur une passe en retrait sans danger ; elle presse 3 s, puis se replace.

**Classification :** systémique. **Critère d'arrêt :** tacles sous 7 par match ; grappes au-dessus de 21 % ; buts hors de 2,3 à 3,3 ; milieux ou buteurs reconnus moins de 85 % sur un match ; attribut à l'envers.

**Dettes portées :** D-157 (à clore), D-37 (temps en pressing d'équipe), D-77 ; D-143 mesurée avant et après. Restent ouvertes, non traitées ici : D-22 (départs au même pas), D-36, D-82.

## Test de légitimité

(a) Types : `defense.TRIGGER_S` (durée fixe, constante de réglage déjà nommée en D-19a), `duel._ATTEMPT_BASELINE` et `_ATTEMPT_AMPLITUDE` (paramètres de loi, recalés). Aucune constante nouvelle. (b) Aucune séquence écrite. Le taux de tentative est recalé sur un volume par minute de jeu (35 tacles en 90 min, cible du `11s` et du propriétaire) : c'est sa définition depuis le `v2-socle/06`, rien n'est ajouté après coup. (c) Attributs : Aggression règle toujours les tentatives, même écart entre notes extrêmes ; Tackling l'issue ; Teamwork qui suit le pressing. (d) Suppression : au taux d'avant, 3 tacles par match ; à 5 s, l'équipe presse presque la moitié du temps.

## Ce que disent les vrais matchs (20 matchs SkillCorner, `mesures/03c-reel.log`)

- Un adversaire sort sur le receveur : passe vers l'avant 88 %, de côté 70 %, en retrait 59 %. Engagement de 1,5 à 2 s.
- Adversaire à moins de 1,5 m du porteur : 2,8 % du temps, contre 14 % au moteur. 80 % de ce contact venait du pressing d'équipe, actif 47 % du temps (4 matchs).

## Essais (48 matchs chacun, `mesures/03c-essais.log`)

- Faire sortir le défenseur plus souvent : tacles presque inchangés, grappes un peu plus fortes : écarté.
- Tentatives x 2, 3, 5 : tacles 5,4, 8,9, 14,5 (3,0 au départ), grappes et buts inchangés. Le taux du `11s` était calé sur des défenseurs collés au porteur ; le `03a` les a écartés.
- Pressing d'équipe de 3 s au lieu de 5 : grappes 19,9 → 16,9 % ; de 2 s : 14,9 %, mais buts à 2,1 : 3 s retenu.
- Lancé sur la passe vers l'avant au lieu du retrait : grappes 16,0 %, buts 2,54, avec 3 s.
- Tentatives x 4 : tacles 10,1, fautes 7,1 : x 3,5 retenu.

## Contenu

1. `duel._ATTEMPT_BASELINE` 0,047 → 0,165, `_ATTEMPT_AMPLITUDE` 0,033 → 0,115.
2. `defense._watch_triggers` : receveur gêné, et passe d'au moins 3 m vers l'avant ou réception en reculant vers son but. L'essai retirait aussi la réception en reculant ; elle est gardée (dos au jeu, le moment où l'on sort), la série finale en juge.
3. `defense.TRIGGER_S` 5 → 3 s, contre-pressing compris.

## Série finale `f32` : attendus et puissance, écrits avant lecture (31/12/2026)

- **Match d'ensemble**, 200 matchs : buts attendus 2,5 à ± 0,23, refus hors de 2,3 à 3,3 au point ; tacles attendus 9 à ± 0,6 (visé 9,3) ; fautes attendues 6,3 à ± 0,5 (visé 5,9).
- **Grappes**, 96 matchs : attendu 17 % à ± 1,2 (21,2 au `03a`, 7,5 au réel).
- **Reconnaissance**, 36 matchs par joueur : erreur type 5,4 points sur un écart ; refus si milieux ou buteurs sous 85 %.
- **Montée des partenaires** (D-143), 36 matchs avant et 36 après, mêmes graines : lecture, sans vote.
