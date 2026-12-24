r"""Calibration à blanc (methode/CAL-BLANC, DEC-261) : essais dans des copies jetables du moteur, hors du dépôt.

Chaque variante est une copie de `v2engine/` et `scripts/` où une valeur continue existante est remplacée (texte exact,
vérifié) ; un processus neuf par match, qui ne voit que sa copie. Match joué et relevé par `measure_v2.run`, comme
`bench_series` (graine AUDIT_SEED + indice). Une ligne JSON par match.

Usage : python cal_blanc.py preparer DOSSIER ; python cal_blanc.py jouer DOSSIER SORTIE.jsonl v1,v2 DEBUT N [attribut]"""
import json, os, pathlib, shutil, sys, time
from concurrent.futures import ProcessPoolExecutor, as_completed

DEPOT = pathlib.Path(r"C:\simulafoot")
LEVIERS = {
    "base": [],
    "conduite": [("decision.py", "_KEEP_BALL = (0.83, 0.12)", "_KEEP_BALL = (0.70, 0.12)")],
    "lecture": [("anticipation.py", "_READ_PASS = (0.40, 0.40, 0.10, 0.80)", "_READ_PASS = (0.60, 0.40, 0.10, 0.90)")],
    "marquage": [("defense.py", "_MARKING_M = (2.5, 1.5, 1.0, 4.0)", "_MARKING_M = (1.5, 1.0, 0.5, 2.5)")],
    "ligne": [("bloc.py", "LINE_HEIGHT_M = 35.0", "LINE_HEIGHT_M = 28.0")],
    "appels": [("off_ball.py", "_DEPTH_RUN = (0.35, 0.25, 0.10, 0.60)", "_DEPTH_RUN = (0.15, 0.15, 0.05, 0.30)")],
    "contre": [("shooting.py", "BLOCK_CHANCE = 0.6", "BLOCK_CHANCE = 0.9")],
    "dispersion": [("shooting.py", "SHOT_ERROR_SIGMA_RAD = 0.18", "SHOT_ERROR_SIGMA_RAD = 0.25")],
    "gene": [("shooting.py", "SHOT_ERROR_PRESSURE_GAIN = 1.0", "SHOT_ERROR_PRESSURE_GAIN = 2.0")],
    "gardien": [("shooting.py", "KEEPER_REACTION_S = 0.30", "KEEPER_REACTION_S = 0.22")],
}
LEVIERS["A"] = LEVIERS["gene"] + LEVIERS["dispersion"] + LEVIERS["contre"]  # seule combinaison possible (règle du ticket)


def preparer(dossier):
    for nom, modifs in LEVIERS.items():
        d = dossier / nom
        if d.exists():
            continue
        cours = dossier / f"{nom}.en-cours"  # renommé à la fin : une préparation interrompue ne passe pas pour une copie prête
        shutil.rmtree(cours, ignore_errors=True)
        for sous in ("v2engine", "scripts"):
            shutil.copytree(DEPOT / sous, cours / sous, ignore=shutil.ignore_patterns("__pycache__"))
        for fichier, avant, apres in modifs:
            f = cours / "v2engine" / fichier
            t = f.read_bytes().decode("utf-8")
            assert t.count("\n" + avant) == 1, (nom, avant, t.count("\n" + avant))
            f.write_bytes(t.replace("\n" + avant, "\n" + apres).encode("utf-8"))
        cours.rename(d)
        print(nom, "prêt")


def un_match(dossier, nom, i, attribut):
    d = str(pathlib.Path(dossier) / nom)
    sys.path.insert(0, d)
    os.chdir(DEPOT)
    import scripts.processus  # noqa: F401
    import v2engine.shooting as s
    assert s.__file__.lower().startswith(d.lower()), s.__file__
    from scripts.measure_v2 import report, run
    t = time.perf_counter()
    c = run(1, attribut, start=i, levels=(85, 60)) if attribut else run(1, start=i)
    r = {k: v for k, v in report(c).items() if isinstance(v, (int, float))}
    return {"variante": nom, "match": i, "attribut": attribut, "tally": c.profile_tallies[0] if attribut else None,
            "r": r, "s": round(time.perf_counter() - t, 1)}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    dossier = pathlib.Path(sys.argv[2])
    if sys.argv[1] == "preparer":
        return preparer(dossier)
    sortie, noms, debut, n = sys.argv[3], sys.argv[4].split(","), int(sys.argv[5]), int(sys.argv[6])
    attributs = sys.argv[7].split(",") if len(sys.argv) > 7 else [None]
    taches = [(str(dossier), v, i, a) for i in range(debut, debut + n) for a in attributs for v in noms]
    t0 = time.perf_counter()
    with open(sortie, "a", encoding="utf-8") as out, ProcessPoolExecutor(18, max_tasks_per_child=1) as pool:
        for k, f in enumerate(as_completed([pool.submit(un_match, *t) for t in taches]), 1):
            out.write(json.dumps(f.result(), ensure_ascii=False) + "\n"); out.flush()
            if k % 18 == 0 or k == len(taches):
                print(f"{k}/{len(taches)} en {(time.perf_counter() - t0) / 60:.1f} min", flush=True)


if __name__ == "__main__":
    main()
