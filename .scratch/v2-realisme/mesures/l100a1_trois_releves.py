"""Banc (`scripts.bench_series`), effet à l'écran (`scripts.tableau_ecran`) et sonde du `L101` relevés sur le MÊME match, en une seule
passe : les trois outils jouent la même affiche à la même graine, sans tirage. Chaque outil est appelé tel quel ; seul l'appel à
`match.simulate_match` est mis en commun (les observateurs sont appelés l'un après l'autre). Un fichier par match : reprise des
matchs manquants, aucune mémoire accumulée. À lancer depuis le dossier du moteur mesuré.

  python l100a1_trois_releves.py jouer DEBUT N DOSSIER [--processus 4] [--banc-seul]
  python l100a1_trois_releves.py reunir DEBUT N DOSSIER PREFIXE        (PREFIXE-banc.json, -ecran.json, -l101.json)
  python l100a1_trois_releves.py controler GRAINE [--banc-seul]        (en commun contre chaque outil seul)
"""
import hashlib
import json
import os
import pickle
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src"), HERE]
import scripts.processus  # noqa: E402,F401
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402

from scripts import bench_series as banc  # noqa: E402
from v2engine import match  # noqa: E402


def stamp(folder: str) -> str:
    """Révision et empreinte du moteur du dossier courant, écrites au premier lancement ; une autre empreinte est refusée."""
    code = b"".join(open(os.path.join("v2engine", f), "rb").read() for f in sorted(os.listdir("v2engine")) if f.endswith(".py"))
    here = subprocess.run(["git", "rev-parse", "--short=8", "HEAD"], capture_output=True, text=True).stdout.strip() + " " + hashlib.sha256(code).hexdigest()[:16]
    path = os.path.join(folder, "moteur.txt")
    if not os.path.exists(path):
        assert not any(f.endswith(".pkl") for f in os.listdir(folder)), "matchs sans moteur connu"
        with open(path, "w", encoding="utf-8") as f:
            f.write(here)
    with open(path, encoding="utf-8") as f:
        known = f.read()
    assert known.split()[-1] == here.split()[-1], f"moteur différent : {known} dans {folder}, {here} ici"
    assert os.path.dirname(os.path.dirname(os.path.abspath(match.__file__))) == os.getcwd(), "v2engine pris dans un autre dossier"
    return here


def job(i: int) -> tuple:
    return i, None, 90.0, banc.TICK_S, True, False, (), (banc.HIGH, banc.LOW)


def together(i: int, alone: bool = False) -> dict:
    """Appels emboîtés : chaque outil appelle « simulate_match », qui lance l'outil suivant ; le dernier joue le match."""
    out, real, watchers, starters = {}, match.simulate_match, [], []
    tools = [("banc", lambda: banc._one_match(job(i)))]
    if not alone:
        import l101_sonde
        from scripts import tableau_ecran
        tools = [("ecran", lambda: tableau_ecran.play(i)), ("l101", lambda: l101_sonde.play(i)), *tools]

    def level(k):
        def simulate(home, away, *, duration_minutes, tick_seconds=match.TICK_SECONDS, observer=None, on_start=None):
            assert duration_minutes == 90.0 and tick_seconds == match.TICK_SECONDS
            watchers.append(observer)
            starters.append(on_start)
            if k + 1 < len(tools):
                return run(k + 1)

            def observe(*args) -> None:
                for watch in watchers:
                    if watch is not None:
                        watch(*args)

            def start(trace) -> None:
                for begin in starters:
                    if begin is not None:
                        begin(trace)
            out["trace"] = real(home, away, duration_minutes=duration_minutes, tick_seconds=tick_seconds, observer=observe, on_start=start)
            return out["trace"]
        return simulate

    def run(k):
        match.simulate_match = level(k)
        out[tools[k][0]] = tools[k][1]()
        return out["trace"]
    try:
        run(0)
    finally:
        match.simulate_match = real
    del out["trace"]
    return out


def play(i: int, folder: str, alone: bool) -> int:
    path = os.path.join(folder, f"{i:04d}.pkl")
    with open(path + ".tmp", "wb") as f:
        pickle.dump(together(i, alone), f)
    os.replace(path + ".tmp", path)
    return i


def clean(row: dict) -> str:
    """Un relevé sans ses temps de calcul."""
    row = {k: v for k, v in row.items() if k not in ("secondes", "processeur")}
    if "indicateurs" in row:
        row["indicateurs"] = {k: v for k, v in row["indicateurs"].items() if "temps de calcul" not in k}
    return repr(sorted(row.items(), key=lambda e: e[0]))


if __name__ == "__main__":
    workers = os.cpu_count()
    if "--processus" in sys.argv:
        at = sys.argv.index("--processus")
        workers = int(sys.argv[at + 1])
        del sys.argv[at:at + 2]
    args, alone = [a for a in sys.argv[1:] if not a.startswith("--")], "--banc-seul" in sys.argv
    if args[0] == "controler":
        i = int(args[1])
        with ProcessPoolExecutor(4) as pool:
            jobs = {"ensemble": pool.submit(together, i, alone), "banc": pool.submit(banc._one_match, job(i))}
            if not alone:
                import l101_sonde
                from scripts import tableau_ecran
                jobs |= {"ecran": pool.submit(tableau_ecran.play, i), "l101": pool.submit(l101_sonde.play, i)}
            got = {k: v.result() for k, v in jobs.items()}
        for name in list(got)[1:]:
            print(f"graine {i}, {name} : {'identique' if clean(got['ensemble'][name]) == clean(got[name]) else 'DIFFÉRENT'}")
    elif args[0] == "jouer":
        start, number, folder = int(args[1]), int(args[2]), args[3]
        os.makedirs(folder, exist_ok=True)
        print("moteur", stamp(folder), flush=True)
        todo = [i for i in range(start, start + number) if not os.path.exists(os.path.join(folder, f"{i:04d}.pkl"))]
        with ProcessPoolExecutor(workers) as pool:
            done = [j.result() for j in as_completed([pool.submit(play, i, folder, alone) for i in todo])]
        print(f"{len(done)} matchs joués dans {folder}")
    else:
        start, number, folder, prefix = int(args[1]), int(args[2]), args[3], args[4]
        print("moteur", stamp(folder))

        def row(i: int) -> dict:
            with open(os.path.join(folder, f"{i:04d}.pkl"), "rb") as f:
                return pickle.load(f)
        banc._one_match = lambda work: row(work[0])["banc"]
        with open(prefix + "-banc.json", "w", encoding="utf-8") as f:
            json.dump(banc.run_series(number, 1, start=start), f, ensure_ascii=False, indent=1)
        if not alone:
            with open(prefix + "-ecran.json", "w", encoding="utf-8") as f:
                json.dump({"moteur": os.getcwd(), "matchs": [row(i)["ecran"] for i in range(start, start + number)]}, f, ensure_ascii=False)
            with open(prefix + "-l101.json", "w", encoding="utf-8") as f:
                json.dump([row(i)["l101"] for i in range(start, start + number)], f, ensure_ascii=False)
        print("réuni :", prefix)
