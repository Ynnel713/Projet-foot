"""Porte 3 (`L106`) : plusieurs sondes existantes relevées sur le MÊME match, en une seule passe (même principe que
`l100a1_trois_releves.py`). Chaque sonde est appelée telle quelle, par sa fonction `play` ; seul l'appel à `match.simulate_match`
est mis en commun : chaque sonde pose ses enveloppes, le dernier maillon joue le match, les observateurs sont appelés l'un après
l'autre. Un fichier par match et par sonde. À lancer depuis le dossier du moteur mesuré : ses propres `scripts/` d'abord (le banc
d'aujourd'hui ne lit plus les moteurs d'avant le `L101`), ceux du dépôt des outils pour une sonde qu'il n'a pas.

  python l106_releves.py jouer DEBUT N DOSSIER --sondes banc,trace [--processus 4]
  python l106_releves.py reunir DEBUT N DOSSIER PREFIXE --sondes ...    (PREFIXE-<sonde>.json)
      `trace` : seules les clés lues par la porte ; `passes` : lectures seulement (K1 et `L99`), pas les passes une à une
  python l106_releves.py controler GRAINE [DOSSIER] --sondes ...                  (en commun contre chaque sonde seule, et contre un match nu)
"""
import hashlib
import importlib
import json
import os
import pathlib
import pickle
import random
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src"), HERE, TOOLS]
import scripts.processus  # noqa: E402,F401
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402

from v2engine import match  # noqa: E402

if os.environ.get("L106_MINUTES"):  # essai technique de quelques minutes de jeu, jamais une mesure
    _full = match.simulate_match
    match.simulate_match = lambda *a, **k: _full(*a, **{**k, "duration_minutes": float(os.environ["L106_MINUTES"])})

try:
    from v2engine.horloge import MATCH_MINUTES as MINUTES  # match court (format-court/01)
except ImportError:
    MINUTES = 90.0  # moteurs d'avant

SONDES = {"ecran": "scripts.tableau_ecran", "l101": "l101_sonde", "trace": "scripts.sonde_trace_sans_ballon",
          "ligne": "scripts.sonde_hauteur_ligne", "alignement": "scripts.sonde_alignement_ligne", "marqueur": "scripts.sonde_marqueur",
          "grappes": "l23c_sonde_melees", "passes": "l99_sonde_passes_bloc", "cote": "scripts.sonde_cote_faible",
          "suivi": "scripts.sonde_suivi_ligne", "d82": "l106_pressings", "face": "scripts.diagnostic_face_a_face", "banc": "scripts.bench_series",
          "point": "l203_point", "point204": "l204_point", "libres205": "l205_libres",
          "course190": "l190c_sonde", "serre": "scripts.sonde_controle_serre", "pression": "scripts.sonde_pression_porteur",
          "origine": "l207_origine", "zone": "l207_zone", "cible": "l207_cible"}


def tool(name: str):
    module = importlib.import_module(SONDES[name])
    if name == "banc":
        return lambda i: module._one_match((i, None, MINUTES, module.TICK_S, True, False, (), (module.HIGH, module.LOW)))
    return module.play


def together(i: int, names: list[str]) -> dict:
    # Le banc rejoue le bloc une seconde fois sur une copie (`measure_v2`, bloc sans perception) : branché après `trace` ou
    # `ligne`, il leur fait compter ce second calcul (série du `L204` : lignes 4 et 17 de la porte 3 faussées)
    assert "banc" not in names[1:], "le banc se branche en premier"
    out, box, real, watchers, starters = {}, {}, match.simulate_match, [], []
    plays = {name: tool(name) for name in names}  # importées avant toute enveloppe : une sonde peut garder une fonction du moteur

    def level(k):
        def simulate(home, away, *, duration_minutes=MINUTES, tick_seconds=match.TICK_SECONDS, observer=None, on_start=None):
            assert duration_minutes == MINUTES and tick_seconds == match.TICK_SECONDS
            watchers.append(observer)
            starters.append(on_start)
            if k + 1 < len(names):
                return run(k + 1)
            watch, begin = [w for w in watchers if w is not None], [s for s in starters if s is not None]

            def observe(*args) -> None:
                for w in watch:
                    w(*args)

            def start(trace) -> None:
                for b in begin:
                    b(trace)
            random.seed(SEED + i)  # une sonde qui aurait tiré au sort en se posant ne décale rien
            box["trace"] = real(home, away, duration_minutes=duration_minutes, tick_seconds=tick_seconds, observer=observe, on_start=start)
            return box["trace"]
        return simulate

    def run(k):
        match.simulate_match = level(k)
        out[names[k]] = plays[names[k]](i)
        return box["trace"]
    try:
        run(0)
    finally:
        match.simulate_match = real
    trace = box["trace"]
    return {"empreinte": mark(trace), "sondes": out}


SEED = 20260923  # `AUDIT_SEED` du banc et de toutes les sondes


def mark(trace) -> str:
    from scripts.mesure_valeur_conduites import fingerprint
    return fingerprint(trace)


def bare(i: int) -> str:
    """Le match sans aucune sonde."""
    from ligue1sim.clubs import load_clubs
    from ligue1sim.season import CLUBS_PATH
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    random.seed(SEED + i)
    return mark(match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=90.0,
                                     tick_seconds=match.TICK_SECONDS))


def engine_print() -> str:
    """Même calcul que `scripts.porte.engine_fingerprint`, que les moteurs d'avant le `L173` n'ont pas."""
    h, paths = hashlib.sha256(), sorted(pathlib.Path("v2engine").rglob("*.py"))
    for path in paths:
        h.update(path.relative_to("v2engine").as_posix().encode() + b"\0" + path.read_bytes().replace(b"\r\n", b"\n") + b"\0")
    return h.hexdigest()


def stamp(folder: str) -> str:
    """Révision et empreinte du moteur du dossier courant ; une autre empreinte dans le même dossier est refusée."""
    here = subprocess.run(["git", "rev-parse", "--short=8", "HEAD"], capture_output=True, text=True).stdout.strip() + " " + engine_print()[:16]
    path = os.path.join(folder, "moteur.txt")
    if not os.path.exists(path):
        with open(path, "w", encoding="utf-8") as f:
            f.write(here)
    with open(path, encoding="utf-8") as f:
        known = f.read()
    assert known.split()[-1] == here.split()[-1], f"moteur différent : {known} dans {folder}, {here} ici"
    assert os.path.dirname(os.path.dirname(os.path.abspath(match.__file__))) == os.getcwd(), "v2engine pris dans un autre dossier"
    return here


def play(i: int, folder: str, names: list[str]) -> int:
    got = together(i, names)
    path = os.path.join(folder, f"{i:05d}.pkl")
    with open(path + ".tmp", "wb") as f:
        pickle.dump(got, f)
    os.replace(path + ".tmp", path)
    return i


def ordered(value):
    """Mêmes valeurs, clés rangées, douze chiffres : l'ordre des équipes varie d'un processus à l'autre (ensembles de Python), donc
    l'ordre des clés et la 16e décimale des sommes, sans autre effet."""
    if isinstance(value, float):
        return float(f"{value:.12g}")
    if isinstance(value, dict):
        return sorted(((repr(k), ordered(v)) for k, v in value.items()), key=lambda e: e[0])
    return [ordered(v) for v in value] if isinstance(value, (list, tuple)) else value


def clean(row: dict) -> str:
    """Un relevé sans ses temps de calcul."""
    row = {k: v for k, v in row.items() if k not in ("secondes", "processeur")}
    if "indicateurs" in row:
        row["indicateurs"] = {k: v for k, v in row["indicateurs"].items() if "temps de calcul" not in k}
    return hashlib.sha256(repr(ordered(row)).encode()).hexdigest()


def alone(i: int, name: str) -> str:
    return clean(tool(name)(i))


TRACE = ("match", "empreinte", "rôles par cause", "allers-retours par cause", "paires par cause", "inv allers-retours", "inv temps", "inv arrêts", "inv discontinuités", "secondes")


def read_passes(data: dict, prefix: str) -> None:
    """Risque de passe (K1), par les lecteurs de la porte 2 ; 1 Mo de passes par match : seules les lectures reviennent."""
    raw, flat = f"{prefix}-passes.tmp", f"{prefix}-passes-plat.tmp"
    with open(raw, "w", encoding="utf-8") as f:
        json.dump(data, f)
    with open(flat, "w", encoding="utf-8") as f:
        json.dump([r for m in data["matchs"] for r in m["rows"]], f)
    for out, args in (("k1", ["L38b-analyse.py", "controler", flat]), ("l99-valider", ["l99_analyse.py", "valider", raw]),
                      ("l99-pivots", ["l99_analyse.py", "pivots", raw])):
        done = subprocess.run([sys.executable, os.path.join(HERE, args[0]), *args[1:]], capture_output=True, text=True, encoding="utf-8")
        with open(f"{prefix}-{out}.log", "w", encoding="utf-8") as f:
            f.write(done.stdout + (f"ARRÊT, code {done.returncode}\n{done.stderr[-2000:]}" if done.returncode else ""))
    os.remove(raw)
    os.remove(flat)


def gather(rows, names: list[str], start: int, number: int, prefix: str) -> None:
    for name in names:
        if name == "banc":
            from scripts import bench_series as banc
            banc._one_match = lambda work: rows(work[0])["sondes"]["banc"]
            data = banc.run_series(number, 1, start=start)
        else:
            data = {"moteur": MOTEUR, "matchs": [rows(i)["sondes"][name] for i in range(start, start + number)]}
        if name == "trace":  # le reste du relevé (événements) pèse 2 Mo par match et ne sert pas aux lignes de la porte
            data["matchs"] = [{k: m[k] for k in TRACE} for m in data["matchs"]]
        if name == "passes":
            read_passes(data, prefix)
            continue
        with open(f"{prefix}-{name}.json", "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
        print(name, os.path.getsize(f"{prefix}-{name}.json"), "octets")
    with open(f"{prefix}-empreintes.json", "w", encoding="utf-8") as f:
        json.dump({"moteur": MOTEUR, "empreintes": {i: rows(i)["empreinte"] for i in range(start, start + number)}}, f)


MOTEUR = ""

if __name__ == "__main__":
    def option(flag: str, default: str) -> str:
        if flag not in sys.argv:
            return default
        at = sys.argv.index(flag)
        value = sys.argv[at + 1]
        del sys.argv[at:at + 2]
        return value
    workers, names = int(option("--processus", str(os.cpu_count()))), option("--sondes", "banc").split(",")
    args = sys.argv[1:]
    assert set(names) <= set(SONDES) and len(set(names)) == len(names), names
    if args[0] == "controler":
        i = int(args[1])
        with ProcessPoolExecutor(workers, max_tasks_per_child=1) as pool:
            jobs = {name: pool.submit(alone, i, name) for name in names}
            all_, nude = pool.submit(together, i, names), pool.submit(bare, i)
            got, lines = all_.result(), [f"moteur {engine_print()[:16]}"]
            lines.append(f"graine {i}, match : {'identique' if got['empreinte'] == nude.result() else 'DIFFÉRENT'} au match sans sonde ({got['empreinte'][:12]})")
            for name in names:
                size = len(pickle.dumps(got["sondes"][name]))
                same = clean(got["sondes"][name]) == jobs[name].result()
                lines.append(f"graine {i}, {name} : {'identique' if same else 'DIFFÉRENT'} à la sonde seule, {size} octets")
        print("\n".join(lines))
        if len(args) > 2:
            with open(os.path.join(args[2], f"controle-{i}.txt"), "w", encoding="utf-8") as f:
                f.write("\n".join(lines) + "\n")
    elif args[0] == "jouer":
        start, number, folder = int(args[1]), int(args[2]), args[3]
        os.makedirs(folder, exist_ok=True)
        print("moteur", stamp(folder), flush=True)
        todo = [i for i in range(start, start + number) if not os.path.exists(os.path.join(folder, f"{i:05d}.pkl"))]
        with ProcessPoolExecutor(workers) as pool:
            done = [j.result() for j in as_completed([pool.submit(play, i, folder, names) for i in todo])]
        print(f"{len(done)} matchs joués dans {folder}")
    else:
        start, number, folder, prefix = int(args[1]), int(args[2]), args[3], args[4]
        MOTEUR = stamp(folder)

        def rows(i: int) -> dict:
            with open(os.path.join(folder, f"{i:05d}.pkl"), "rb") as f:
                return pickle.load(f)
        gather(rows, names, start, number, prefix)
        print("réuni :", prefix, MOTEUR)
