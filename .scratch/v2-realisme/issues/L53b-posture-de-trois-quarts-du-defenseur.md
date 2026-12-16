# L53b: Posture de trois-quarts du défenseur de la dernière ligne

**Status:** à faire ; phase 1, lot `L53` (ancien `08g`), créé par le diagnostic `L53a` (DEC-064, 16/12/2026).

**Origine :** `L53a`, Q1 : au départ d'une passe adverse en profondeur, l'attaquant direct qui est dans le dos d'un défenseur de la dernière ligne est hors de son champ de vision dans 55,4 % des cas [52,5 ; 58,0], et non perçu (position perçue fausse de plus de 2 m) dans 18,2 % des cas (40 matchs, PC, `134ad37`, `mesures/L53a-diag-40.log`). Avec le cône de ± 100°, un cap de trois-quarts met toujours ballon et attaquant dans le champ.

**Ce que verra le spectateur :** un défenseur de la dernière ligne qui marque ou tient sa zone se tient de trois-quarts, entre le ballon et l'attaquant qu'il surveille ; il voit partir l'appel dans son dos et se retourne plus vite. Aucun bonus de réaction : seule la vision existante change d'effet.

**Périmètre :** le choix du cap des non-porteurs (`match.py`, `look_at = ball.position`) : même couche, aucune couche nouvelle ; ligne « orientation sans ballon » à ajouter au registre `docs/REGISTRE_COUCHES_V2.md`. L'attribut qui déclenche ou règle la posture se diagnostique contre la carte des attributs (R1) avant le code ; aucun effet nouveau par attribut.

**Classification :** systémique (la posture change la perception, que lisent le plafond de la ligne et le marquage). **Critère d'arrêt :** à poser au lancement, avant le code (critères `--criteres` déclarés avant la série) ; garde : face-à-face et retournements de la dernière ligne suivis (ligne trop clairvoyante), buts, tirs, face-à-face en témoins.

**Blocked by :** `L53a`. **Bloque :** `L53c` (mesuré contre la série « après » du `L53b`).

## Estimation

À reprendre au lancement ; repère du lot : `08g` 1 h 45. Temps machine : série `bench_series` avant/après de 100 matchs (environ 10 min chacune).

## Acceptance criteria

- [ ] Critères chiffrés posés avant le code, avec la base d'entrée du `L53a` ((a) 55,4 %, (c) 18,2 %, attaquant dans le dos)
- [ ] Une série avant/après de 100 matchs, même machine
- [ ] Registre des couches mis à jour ; test « attribut 99 contre 11 » vert
- [ ] Suite complète passée, compte comparé à l'attendu

## Comments
