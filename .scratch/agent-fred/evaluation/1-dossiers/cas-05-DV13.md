Dépôt à consulter : C:\simulafoot-series\fred-dv13 (révision d5a361f, 05/11/2026)

Ticket : v2-realisme/01a (.scratch/v2-realisme/issues/01a-flux-aleatoires-fondation.md)

Question : l'audit de réalisme constate que 45 tirages du moteur V2 passent par le module `random` global, dans 13 fichiers de `v2engine/` ; un tirage ajouté dans un sous-système (par exemple la perception) décale tous les tirages suivants, si bien qu'un écart entre deux profils d'attribut ou deux versions n'est pas attribuable (`docs/INDICATEURS_V2.md`, « Attribution des écarts »). Faut-il changer l'organisation du hasard du moteur, comment, et qui doit en décider ?

Contraintes : D-V06 (déterminisme assoupli pour la V2, module `random`, pas de garantie bit à bit) ; jamais `hash()` ni horloge ; mesures reproductibles par graine (`random.seed`).
