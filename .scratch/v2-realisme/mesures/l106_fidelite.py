"""Porte 3 (`L106`) : séries de fidélité découpées pour GitHub. La liste des matchs est celle des sondes `scripts.sonde_fidelite`
(plan de l'`ATT-02a`) et `scripts.sonde_gardien` ; un lot joue les rangs DEBUT à DEBUT + N - 1 de cette liste, un fichier par match.

  python l106_fidelite.py jouer SERIE DEBUT N DOSSIER [--processus 4]        python l106_fidelite.py reunir SERIE DOSSIER SORTIE
SERIE : defense (864 matchs), gardien (216 rejoués, puis Reflexes et One on Ones seuls, 108 chacun), ou une extension :
`defense+Marking,Work Rate` (attributs cités, graines neuves), `gardien+` (216 matchs rejoués neufs).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src")]
import scripts.processus  # noqa: E402,F401
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402

from scripts import sonde_fidelite as sf  # noqa: E402
from scripts import sonde_gardien as sg  # noqa: E402

PLAN = os.path.join(HERE, "..", "..", "methode", "mesures", "ATT-02a-plan.json")
START = {"defense": 12000, "defense+": 12200, "gardien": 12400, "gardien+": 12800}  # graines jamais jouées
ALONE = {sg.REFLEXES: 12650, sg.FACE: 12720}


def work(series: str) -> list[tuple]:
    kind, plus, names = series.partition("+")
    first = START[kind + plus]
    if kind == "defense":
        with open(PLAN, encoding="utf-8") as f:
            sizes = json.load(f)
        chosen = names.split(",") if plus else list(sf.MEASURES)
        assert set(chosen) <= set(sf.MEASURES), chosen
        sf.check_series(first, max(sizes[a]["graines"] for a in chosen))
        return [(i, a, side) for a in chosen for i in range(first, first + sizes[a]["graines"]) for side in ("home", "away")]
    sg.check_series(first, sg.GATE_MATCHES)
    jobs = [(i, "rejeu", None) for i in range(first, first + sg.GATE_MATCHES)]
    if not plus:
        for a, start in ALONE.items():
            sg.check_series(start, sg.CONTROL_SEEDS)
            jobs += [(i, a, side) for i in range(start, start + sg.CONTROL_SEEDS) for side in ("home", "away")]
    return jobs


def one(rank: int, job: tuple, series: str, folder: str) -> int:
    row = (sf if series.startswith("defense") else sg).play(*job)
    with open(os.path.join(folder, f"{rank:05d}.json"), "w", encoding="utf-8") as f:
        json.dump(row, f, ensure_ascii=False)
    return rank


def stamped() -> str:
    from scripts.porte import engine_fingerprint
    return engine_fingerprint()[:16]


if __name__ == "__main__":
    action, series = sys.argv[1], sys.argv[2]
    jobs = work(series)
    if action == "compter":
        print(len(jobs), jobs[0], jobs[-1])
    elif action == "jouer":
        first, number, folder = int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
        workers = int(sys.argv[sys.argv.index("--processus") + 1]) if "--processus" in sys.argv else os.cpu_count()
        os.makedirs(folder, exist_ok=True)
        print("moteur", stamped(), flush=True)
        with ProcessPoolExecutor(workers) as pool:
            for j in as_completed([pool.submit(one, k, jobs[k], series, folder) for k in range(first, min(first + number, len(jobs)))]):
                j.result()
    else:
        folder, out = sys.argv[3], sys.argv[4]
        rows = []
        for k, job in enumerate(jobs):
            with open(os.path.join(folder, f"{k:05d}.json"), encoding="utf-8") as f:
                rows.append(json.load(f))
            assert (rows[-1]["graine"], rows[-1]["haute"]) == (job[0], job[2]), f"rang {k} : {rows[-1]['graine']} au lieu de {job}"
        parts = {"": rows} if series != "gardien" else {"-rejeu": rows[:sg.GATE_MATCHES], "-seul": rows[sg.GATE_MATCHES:]}
        for name, part in parts.items():
            with open(f"{out}{name}.json", "w", encoding="utf-8") as f:
                json.dump({"moteur": stamped(), "matchs": part}, f, ensure_ascii=False)
        print(len(rows), "matchs réunis")
