# 04i: Duel : protection du ballon dos au défenseur

**Chantier :** `v2-realisme` (audit de réalisme du 05/11/2026, `spec.md`). **Priorité :** P1 (un attaquant puissant garde le ballon dos au but). **Catégorie :** exécution.

**Constat vérifié :** Strength n'intervient que dans la résistance au tacle (`duel.tackle_success_probability`) ; aucun geste de protection.

**What to build:** Porteur au contact et dos au défenseur (type de réception du 07c ou orientation) : il peut protéger le ballon (rester entre le défenseur et le ballon) ; le défenseur ne peut tacler qu'en contournant ou en faisant faute. Strength règle la tenue du contact.

**Ajout du 24/11/2026 (demande du propriétaire du 24/11/2026, éléments sur la technique, point 1 « prise de balle sous pression, dos au jeu » et point 2 « dribble de conservation »).** Deux cas s'ajoutent à la protection en conduite : (1) **dès la réception** : un receveur pressé dans le dos met le corps entre le presseur et le ballon au premier contact (Strength pour tenir le contact) ; la direction de sa touche relève du seul `36` (pas de second choix de direction ici) ; (2) **conservation de côté** : sous pression sans solution, le porteur garde le ballon dans un petit périmètre (distance du ballon au pied courte, `04e`), en attendant un soutien (`25c`) ou le bon moment (tempo, `34`). Les bras et la hanche restent légaux tant que le contact irrégulier (`21c5`) ne les sanctionne pas.

**Ajout du 24/11/2026 (demande du propriétaire du 24/11/2026, éléments sur les duels et le jeu de corps, point 2 « protection de balle »).** La protection garde le ballon du côté opposé à l'adversaire, à une distance du pied ni collée ni trop longue (`04e`), et le porteur pivote par petits pas pour garder l'adversaire derrière lui plutôt que de rester figé (déplacement court, cible qui tourne autour du ballon). Ancrage à l'impact : Strength tient le contact ; Balance joue après un contact perdu (`12c`), sans double comptage. Limite : avec un deuxième adversaire ou une protection qui dure sans solution, le risque croît (`04p`) ; le retournement au contact et le choix entre remise, retournement, conservation et jeu vers un côté sont au `04s`.

**Attributs :** contexte proposé « tenir le contact » (exécution) : Strength 0,6 ; Balance 0,4 (rester sur ses appuis) ; le choix de protéger plutôt que tenter un geste lit le contexte « goût du risque » (Flair, `L14`), sans effet nouveau (proposé au lot `v2-attributs-contextes/L14`, 07/12/2026 ; poids à valider à l'ouverture du ticket, règle anti double comptage de `docs/CARTE_ATTRIBUTS_V2.md`). Ligne précédente : « Strength (tenue du contact) ».

**Lien avec l'existant :** découpe (validée le 05/11/2026) de `v2-attributs-restants/07a` : protection.

**Blocked by:** 04a (Conduite : même risque de perte à l'évaluation et à la résolution); 04e (distance du ballon au pied, volet conservation, ajouté le 24/11/2026); 07c (Réception de face, de profil ou dos au jeu); 11b (Collision asymétrique : Strength) ; volet « dès la réception » du complément du 26/11/2026 : 10l (marqueur collé). → lots : `L17`, `L20`

**Bloque :** 21c (ajouté le 10/11/2026, audit de la roadmap) ; 04o, 04p, 04q (ajoutés le 26/11/2026, audit duels et dos au but) ; `04s` (ajouté le 24/11/2026, éléments sur les duels ; les trois autres tickets de cette liste du 24/11 ont été fusionnés le 29/11/2026 dans des tickets déjà cités ici, voir `fusion-sur-main/01b`). → lots : `L24`, `L26`

**Status:** fusionné dans `L21` (04/12/2026, `.scratch/v2-realisme/issues/L21-protection-du-ballon-et-pression-cumulee.md`, décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)) ; statut précédent : à faire (constantes à proposer avant le code)

**Point de vigilance :** Strength gagne le contact, Balance joue après (`v2-attributs-restants/07b`, règle R1) : ne pas faire jouer Balance ici.

**Complément de l'audit duels / protection / dos au but (26/11/2026, à valider par le propriétaire) :**
- **Dès la réception** : un receveur dos au jeu, défenseur au contact dans son dos (marqueur collé du `10l`), commence à protéger pendant le contrôle. Strength tient le contact pendant la réception ; contact perdu, le contrôle se dégrade (dispersion du `26a`, ballon échappé du `11n`), sans nouvelle courbe.
- **Micro-ajustements** : pendant la protection, le porteur pivote pour garder son dos face au défenseur qui tente de le contourner (rotation du `07a`, vitesse d'Agility du `07f`, rien de nouveau). Le ballon reste du côté opposé au défenseur. Le défenseur qui fait le tour plus vite que le porteur ne pivote retrouve un angle de tacle (de côté, `11d`).
- **Temporiser** : protéger devient aussi une option du porteur, « garder en attendant » : sa valeur compte le soutien attendu (coéquipier qui arrive, `25c` et `25d`) contre le risque qui monte avec la durée et avec un deuxième adversaire (`04p`). Le choix passe par le `04n` (même monnaie que les autres gestes).
- **Profils attendus en scène** : Strength haute et dos au jeu, ballon gardé nettement plus longtemps ; Strength basse, il lâche plus vite (remise ou perte), sans que la protection soit jamais garantie (garde du `19c`).
- **Périmètre élargi** : l'estimation de 2 h ne couvre plus ces quatre points ; à réestimer et à examiner pour découpage avant le code (par exemple protection au contact, puis réception et temporisation).

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 25 min |
| Développement | 45 min |
| Tests unitaires et comportementaux | 30 min |
| Intégration et vérifications | 20 min |
| **Total (travail effectif)** | **2 h** |

Confiance : moyenne. Hypothèses : orientation disponible (07a).
Temps machine, non compté : suite complète (environ 40 min) ; mesure 50 matchs.

## Tests

- **Unitaires (scène contrôlée) :** porteur de dos au contact : protection tentée ; de face : jamais
- **Comportementaux (profils comparés) :** Strength 99 contre 11 : protection tenue plus longtemps

## Acceptance criteria

- [ ] Constantes produit et chiffres réels (sourcés ou « non trouvé ») validés par le propriétaire avant le code
- [ ] Geste tracé et affiché
- [ ] Effet de Strength mesuré en scène A/B
- [ ] Rayon des attributs conforme à `docs/CARTE_ATTRIBUTS_V2.md`, sans double comptage ; test de rayon à jour
- [ ] Durée réelle relevée, comparée à l'estimation et expliquée si l'écart dépasse 30 % (rapport de clôture et `docs/agents/suivi-estimations.md`)
- [ ] Déterminisme à graine fixée : mêmes empreintes sur deux exécutions
- [ ] Suite V2 verte ; V1 inchangée ; compte de la suite complète comparé à l'attendu de `CLAUDE.md`
