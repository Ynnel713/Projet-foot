# L135: Changements de sens et arrêts de la place : légitimes ou défaut, terme par terme (diagnostic, mesure seule)

**Status:** à faire (13/12/2026), reporté par le propriétaire (« Plus tard », DEC-028).

**Origine :** `L132` (13/12/2026) : faire suivre au joueur la vitesse de sa place lui transmet ses arrêts (3b + 9 %, `L132`, résultats). La place change de sens environ 12 fois par minute (`L131`, rejoué sur le moteur du `L133`). **Classification : systémique** ; mesure seule, aucun fichier de `v2engine/` (clôture allégée).

**What to build :** une sonde, sans modification du moteur, qui répond dans cet ordre (avis de Fred, 13/12/2026) :
- (a) quelle part des changements de sens et des arrêts de la place est légitime (glissement avec le ballon à chaque passe) et quelle part est un défaut, terme par terme : ligne perçue (`_line_for` et la ligne elle-même), reste de construction, `_held_width`, changement de `shapes_ball`, glissement de l'erreur de Positioning ;
- (b) vitesse de la place lue à deux échelles, 0,1 s et 0,5 s (changements de sens par minute, sauts par pas), pour séparer le contenu rapide du lent.
- Si l'essentiel est légitime, le correctif relève de la loi de suivi (tolérance pilotée par un attribut existant, sans constante nouvelle), pas de la référence : choix soumis au propriétaire.

**Blocked by :** — **Bloque :** tout nouveau correctif du suivi de la place (arrêts 3b, demi-tours).

## Comments
