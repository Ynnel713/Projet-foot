"""Résultats selon l'écart de niveau, répartis sur GitHub (mêmes affiches et graines que `scripts/v2_resultats.py`).
  python resultats.py jouer DEBUT N DOSSIER      (match k : niveau k % 3, rang k // 3)
  python resultats.py lire DOSSIER"""
import glob, json, os, sys
from concurrent.futures import ProcessPoolExecutor
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src")]
import scripts.processus  # noqa: E402,F401
from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts import v2_resultats as vr  # noqa: E402
from v2engine.horloge import MATCH_MINUTES  # noqa: E402
NIVEAUX = ("egal", "moyen", "gros")

if __name__ == "__main__":
    if sys.argv[1] == "jouer":
        debut, n, dossier = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        clubs = load_clubs(CLUBS_PATH, "Ligue 1")
        paires = {lv: vr.affiches(clubs, lv) for lv in NIVEAUX}
        jobs = [(lv, r, paires[lv][(r // 2) % len(paires[lv])], MATCH_MINUTES) for lv, r in ((NIVEAUX[k % 3], k // 3) for k in range(debut, debut + n))]
        with ProcessPoolExecutor(4) as ex:
            rs = list(ex.map(vr._one_match, jobs))
        json.dump(rs, open(os.path.join(dossier, f"resultats-{debut:04d}.json"), "w", encoding="utf-8"), ensure_ascii=False)
    else:
        rs = [r for f in sorted(glob.glob(os.path.join(sys.argv[2], "**", "resultats-*.json"), recursive=True)) for r in json.load(open(f, encoding="utf-8"))]
        for lv in NIVEAUX:
            print(lv, json.dumps(vr.level_report([r for r in rs if r["niveau"] == lv]), ensure_ascii=False, indent=1, default=str)[:1800])
