# 04s: Dos au but : remise, retournement, conservation ou jeu vers un côté

**Chantier :** `v2-realisme` (demande du propriétaire du 24/11/2026, éléments sur les duels et le jeu de corps, point 1 « les quatre issues d'un ballon reçu dos au but » et point 5 « le retournement systématique »). **Priorité :** P1. **Catégorie :** décision et exécution.

**Constat vérifié (24/11/2026) :** un porteur reçu dos au jeu met plus de temps à jouer (`07d`, x 1,35) ; une passe hors de son cône libre exige d'abord une rotation (`07e`, `decision` : délai de rotation) ; la remise sans contrôle existe (`v2-collectif/31a`). Aucun **retournement** n'est un geste à part : le porteur pivote par la rotation bornée du corps (`07a`, `07f`) quel que soit l'adversaire collé dans son dos, et rien ne compare explicitement remise, retournement, conservation et jeu vers un côté. Avec le `10l` (marqueur collé), le receveur ne pourra plus s'ouvrir avant la réception : sans ce ticket, il n'aurait pas de geste pour se retourner face à un défenseur au contact.

**Recentré le 29/11/2026 (fusion, décision du propriétaire du 29/11/2026, `fusion-sur-main/01b`)** : ce ticket ne porte plus que le **choix** entre remise, retournement, conservation et jeu vers un côté ; le **risque du retournement au contact** (Strength, côté du défenseur, engagement) est au `04o` (audit du 26/11/2026), que ce ticket appelle sans le refaire. Le texte ci-dessous reste la référence pour le choix ; ce qu'il dit du geste et du risque du retournement relève du `04o`.

**What to build:**
- **Retournement** (pivot sur appui, ballon protégé) : geste du porteur dos au jeu avec un adversaire au contact ; réussite selon l'espace de chaque côté, l'angle du défenseur (il pousse dans l'axe ou il est décalé, il anticipe ou il est lancé : état du `04r`) et l'équilibre du porteur (contact perdu récent, `12c`) ; raté, ballon perdu ou contré (`11u`). Sans adversaire au contact, la rotation simple reste comme aujourd'hui.
- **Choix** : remise ou déviation (`v2-collectif/31a`), retournement, conservation (`04i`, en attendant un soutien ou un appel, tempo `34`), jeu vers un côté (passe hors cône après rotation, `07e`, renversement `v2-collectif/15d`), dans la monnaie commune (`decision.py`, `04n`) et sur ce que le porteur perçoit (scans `08c` : soutien court, appel lancé, d'où vient la pression). Le retournement collé à un défenseur solide vaut peu : la remise doit l'emporter le plus souvent, sans interdit.

**Attributs (ADR 0002, poids à proposer) :** *[retournement au contact : renvoyé au `04o` le 29/11/2026, sans contexte nouveau (Strength par le contact `11b`, Agility par la rotation) ; la suite de cette phrase, jusqu'à « Choix », est remplacée par l'« Ajout (fusion) » du `04o`]* ancien texte : contexte « pivoter au contact » (Strength pour tenir le contact pendant le pivot, Agility par la rotation existante sans bonus, Technique pour le geste) ; défenseur : Strength (contact) et lecture du geste du `04r` (contexte unique). Choix : Decisions (erreur de perception existante), Flair (goût du risque, `v2-attributs-contextes/05`). À vérifier dans la carte : Strength déjà lue au `04i` (tenir le ballon) ; le pivot est un contexte distinct, poids à justifier (R1).

**Blocked by:** `04i` (protection), `10l` (marqueur collé), `04r` (état du défenseur), `11u` (retournement raté : ballon contré) ; `07d`, `07e`, `v2-collectif/31a` (livrés) ; `04o` (risque du retournement au contact, ajouté le 29/11/2026, fusion). → lots : `L21`, `L20`, `L18`, `L22`
**Bloque :** `04n` (le retournement entre dans le choix du geste), `04q`, `v2-collectif/22a`. → lots : `L76`, `L26`, `L80`

**Status:** fusionné dans `L24` (04/12/2026, `.scratch/v2-realisme/issues/L24-se-retourner-au-contact-et-jeu-dos-au-but.md`, décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)) ; statut précédent : à faire (constantes à proposer avant le code)

## Ajout (fusion du 29/11/2026)

Voir l'encadré « Recentré » en tête du ticket ; les facteurs du retournement (espace de chaque côté, état du défenseur du `04r`, équilibre du porteur) et la scène Strength 99 contre 11 sont repris dans l'« Ajout (fusion) » du `04o` ; la ligne Attributs et la scène correspondantes sont annotées ci-dessus. L'estimation révisée ci-dessous remplace le tableau d'origine (2 h 10).

**Estimation révisée (29/11/2026, fusion)** : 2 h 10 − 30 min (geste et risque du retournement passés au `04o`) = 1 h 40.

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 25 min |
| Développement | 50 min |
| Tests unitaires et comportementaux | 35 min |
| Intégration et vérifications | 20 min |
| **Total (travail effectif)** | **2 h 10** |

Confiance : faible. Hypothèses : le retournement réutilise le déséquilibre du `04r` et le contact du `04i` ; le choix réutilise `choose_action`. Au-dessus de 2 h : découpage à examiner au lancement (geste du retournement / choix entre les quatre issues). Temps machine, non compté : série de 50 matchs (environ 40 min), suite complète (environ 20 min).

## Tests

- **Scènes :** avant-centre dos au jeu, défenseur collé dans l'axe, milieu libre face au jeu : remise plus fréquente que retournement ; même scène, défenseur décalé ou lancé, espace sur le côté : retournement plus fréquent ; *[scène renvoyée au `04o`]* défenseur Strength 99 contre 11 : retournements réussis moins souvent ; aucun soutien et aucun appel : conservation plus fréquente.
- **Statistiques (50 matchs) :** issues des réceptions dos au jeu (remise, retournement tenté et réussi, conservation, jeu vers un côté, perte), par poste ; part des retournements tentés collé à un défenseur.

## Acceptance criteria

- [ ] Constantes produit et chiffres réels (sourcés ou « non trouvé ») validés par le propriétaire avant le code
- [ ] Retournement tracé et affiché ; choix tracé au journal des décisions (issues envisagées, raison)
- [ ] Scènes ci-dessus ; retournement jamais à 0 % ni 100 % ; collé à un défenseur solide, la remise est l'issue la plus fréquente
- [ ] Rayon des attributs conforme à `docs/CARTE_ATTRIBUTS_V2.md`, sans double comptage ; test de rayon à jour
- [ ] Durée réelle relevée, comparée à l'estimation et expliquée si l'écart dépasse 30 % (rapport de clôture et `docs/agents/suivi-estimations.md`)
- [ ] Déterminisme à graine fixée : mêmes empreintes sur deux exécutions
- [ ] Suite V2 verte ; V1 inchangée ; compte de la suite complète comparé à l'attendu de `CLAUDE.md`

## Comments
