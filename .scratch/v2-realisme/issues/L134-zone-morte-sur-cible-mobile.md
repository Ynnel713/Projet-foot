# L134: Zone morte d'arrivée sur une cible mobile (DEC-027, sorti du `L132`) : contrat à écrire

**Status:** à faire (13/12/2026) ; contrat à écrire et à soumettre au propriétaire avant tout code.

**Origine :** `L132` (13/12/2026), décision du propriétaire après l'arrêt de l'option (a) : « Ticket séparé (Recommandé) » (DEC-028). Choix A de DEC-027 (12/12/2026) : « A : suivre la cible (Recommandé) ». **Classification : systémique** (cause dans `movement.step`, code commun à tous les rôles qui passent une `target_velocity` : presseur, marquage, couverture, soutien) ; attend la porte A.

**What to build :** à moins de `ARRIVAL_DEADZONE_M` (0,1 m, `movement.py:45`) de sa cible, le joueur vise la vitesse de la cible (plafonnée comme hors de la zone) au lieu de zéro. Cible immobile : inchangé. Diff de départ : `mesures/L132-zone-morte.diff` (`movement.py`, test « arrivé sur une cible mobile », correction de la scène du porteur figé dans `test_v2engine_tacle_glisse.py`).

**Blocked by :** — **Bloque :** —

## À poser dans le contrat (avis de Fred, 13/12/2026)

- **Effet attendu** déclaré avant la série : baisse des arrêts à moins de 1 m de la cible des rôles de contact. Les chiffres du `L132` (presseur − 27 à − 29 %, marquage − 19 %, couverture − 23 %, `mesures/L132-comparaison-contact*.log`) viennent d'une série combinée avec l'option (a) : ils ne valent pas effet chiffré sans une série de la zone morte seule (réserve facultative A1 de l'expert à la clôture du `L132`).
- **Gardes** : duels, tacles et fautes (un presseur qui arrive lancé change l'impact) ; porte A, lignes 1 à 15 ; volume dans ± 5 % ; 3b inchangée (neutre par construction : vitesse visée nulle dans les rôles de retour).
- Origine de `ARRIVAL_DEADZONE_M = 0,1` (`v2-collectif/25`, `4d71418`) : dire si c'est un repère ou une tolérance numérique.
- Mesure : sonde `mesures/L132-contact.py`, `bench_series --comparer --criteres`, porte A, graines 0 à 99, PC ; alerte rejouée sur 100 à 199.

## Comments
