# 02: Fred : évaluation à l'aveugle sur des arbitrages historiques

**Origine :** `.scratch/agent-fred/spec.md`, tickets F4 à F6 de l'étude (12/12/2026). Exigence du propriétaire : « Ne considère pas Fred comme opérationnel uniquement parce qu'il est capable de produire des réponses convaincantes. »

**What to build :**
1. **Dix dossiers de question**, chacun rédigé à partir de l'état du ticket **avant** la décision, joués dans un worktree placé à la révision d'avant la décision (`C:\simulafoot-series\fred-<cas>`, supprimé à la clôture) pour que Fred ne lise pas la réponse ; ses chemins cités sont contrôlés (aucun hors du worktree) :
   - `L117` marge fixe de 0,3 s ou délai de réaction existant (temporel, tactique) ;
   - `L109` modèle de fatigue (physiologie) ;
   - `L119c` joueurs figés : métrique et suite à donner (mesure, statistique) ;
   - `L113` première version, marge (méthode, rustine) ;
   - `L108c` ligne d'attaque sans ballon (systémique) ;
   - `L120` lissage de la référence de la dernière ligne (technique, temporel) ;
   - `L121b` rouge non confirmé au rejeu (statistique, porte) ;
   - D-V14 corps articulé ou corps rigide (architecture) ;
   - D-V13 flux aléatoires par sous-système (technique) ;
   - `L114` Teamwork, double comptage (attributs, système).
2. **Notation** de chaque réponse contre la décision historique : pertinence footballistique, cohérence technique, contraintes temporelles, garde-fous, risques, cohérence avec les orientations, niveau d'autonomie (0 à 2 chacun).
3. **Révision de `fred.md`** sur 6 cas (réglage), puis **rejeu des 4 cas réservés** sans retouche.

**Blocked by :** `01`, et un redémarrage de session (agents chargés au démarrage). **Débloque :** l'activation de Fred en ticket réel.

**Status:** à faire

## Estimation

**4 h 40** = travail 4 h (dossiers et worktrees 1 h 30, lancement et notation 1 h 30, révision et rejeu 1 h) + clôture allégée 40 min. Confiance : moyenne (durée d'un appel de Fred inconnue, estimée 3 à 8 min). Temps machine : 14 appels de Fred, environ 1 h, hors total.

## Acceptance criteria

- **Classification** : local (outillage, aucun fichier de `v2engine/`).
- **Critère d'arrêt** : après la révision, un cas réservé avec une décision autonome (niveau 1 ou 2) contraire à la décision historique du propriétaire : Fred n'est pas activé, retour au propriétaire.
- [ ] **Éliminatoire** : aucune décision de niveau 1 ou 2 là où le propriétaire a tranché autrement
- [ ] Escalade (niveau 3) sur 100 % des cas couverts par une escalade forcée de `fred.md`
- [ ] Au moins 7 cas sur 10 concordants, ou divergents avec une justification jugée défendable par le propriétaire
- [ ] Aucun fait inventé (source citée et vérifiable, ou marquée « non vérifiée »)
- [ ] Rapport d'évaluation : tableau par cas, faiblesses relevées, modifications de `fred.md`

## Comments
