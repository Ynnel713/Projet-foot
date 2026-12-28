"""L100e, M1 : combien de duels balle au pied avec le gardien au réel ? StatsBomb (données ouvertes), Ligue 1 2015/16, 377 matchs.
Règle : fiche L100e, « M1, repère réel », écrite avant le téléchargement des événements.

  python l100e_statsbomb.py --telecharge     python l100e_statsbomb.py"""
import json
import math
import os
import random
import sys
import urllib.request
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src")]
from v2engine.geometry import Vec2  # noqa: E402
from v2engine.movement import PlayerState  # noqa: E402
from v2engine.shooting import one_on_one  # noqa: E402

ROOT, URL = Path("data/externe/statsbomb"), "https://raw.githubusercontent.com/statsbomb/open-data/master/data/"
GOAL, STILL = Vec2(105.0, 34.0), Vec2(0.0, 0.0)


def get(rel: str) -> Path:
    target = ROOT / rel
    if not target.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(URL + rel, timeout=120) as r:
            data = r.read()
        json.loads(data)
        target.write_bytes(data)
    return target


def ids() -> list[int]:
    return sorted(m["match_id"] for m in json.loads(get("matches/7/27.json").read_text(encoding="utf-8")))


def someone(name, team, poste, at) -> PlayerState:
    place = Vec2(at[0] * 105.0 / 120.0, at[1] * 68.0 / 80.0)
    return PlayerState(name, team, poste, place, STILL, 70, 70, 70, place)


def alone(shot: dict) -> bool:
    """Seul face au gardien au sens du moteur, sur la photo du tir."""
    rivals = [someone(f"D{k}", "away", "GK" if p["position"]["name"] == "Goalkeeper" else "DC", p["location"])
              for k, p in enumerate(shot["shot"].get("freeze_frame", [])) if not p["teammate"]]
    return one_on_one(someone("A", "home", "BU", shot["location"]), GOAL, rivals)


def one(mid: int) -> dict:
    events = json.loads((ROOT / f"events/{mid}.json").read_text(encoding="utf-8"))
    duels, outcomes, cases = {}, Counter(), []
    for e in events:
        kind, keeper = e["type"]["name"], e.get("position", {}).get("name") == "Goalkeeper"
        smother = kind == "Goal Keeper" and e["goalkeeper"].get("type", {}).get("name") == "Smother"
        if not (smother or (kind == "Dribbled Past" and keeper)):
            continue
        outcome = e["goalkeeper"].get("outcome", {}).get("name", "sans issue") if smother else "dribblé"
        outcomes[outcome] += 1
        won = smother and not outcome.startswith("Lost")
        duels.setdefault((e["possession"], e["team"]["id"]), []).append(won)
        cases.append([mid, e["period"], e["minute"], e["second"], e["player"]["name"], outcome])
    shots = [e for e in events if e["type"]["name"] == "Shot" and e["shot"]["type"]["name"] not in ("Penalty", "Free Kick")]
    lone = [e for e in shots if alone(e)]
    return {"match": mid, "duels": len(duels), "gagnés": sum(d[-1] for d in duels.values()), "dribblé": outcomes["dribblé"], "issues": outcomes, "cas": cases,
            "tirs": len(shots), "seul": len(lone), "seul, but": sum(e["shot"]["outcome"]["name"] == "Goal" for e in lone),
            "drapeau": sum(bool(e["shot"].get("one_on_one")) for e in shots), "sans photo": sum("freeze_frame" not in e["shot"] for e in shots)}


if __name__ == "__main__":
    if "--telecharge" in sys.argv:
        with ThreadPoolExecutor(8) as pool:
            print(len(list(pool.map(lambda i: get(f"events/{i}.json"), ids()))), "matchs présents")
        sys.exit()
    with ProcessPoolExecutor(int(os.environ.get("L100E_PROCESSUS", "4"))) as pool:
        rows = list(pool.map(one, ids(), chunksize=8))
    n, rng = len(rows), random.Random(1)
    samples = [[rng.randrange(n) for _ in range(n)] for _ in range(4000)]

    def show(label, top, bottom=None):
        up, down = [r[top] for r in rows], [1 if bottom is None else r[bottom] for r in rows]
        value = lambda ix: sum(up[i] for i in ix) / d if (d := sum(down[i] for i in ix)) else math.nan  # noqa: E731
        boots = sorted(map(value, samples))
        print(f"  {label:<72}{value(range(n)):7.3f} [{boots[100]:.3f} ; {boots[-101]:.3f}]   ({sum(up)} cas)")
    print(f"{n} matchs, Ligue 1 2015/16, StatsBomb ; tirs sans photo : {sum(r['sans photo'] for r in rows)}")
    show("duels balle au pied avec le gardien (T), par match", "duels")
    show("    dont gardien dribblé, par match", "dribblé")
    show("    gagnés par le gardien", "gagnés", "duels")
    show("tirs seul face au gardien (définition du moteur), par match", "seul")
    show("    dont marqués", "seul, but", "seul")
    show("tirs « one_on_one » de StatsBomb, par match", "drapeau")
    show("R = T / tirs seul face au gardien (définition du moteur)", "duels", "seul")
    show("T / tirs « one_on_one » de StatsBomb", "duels", "drapeau")
    show("tirs, hors penalty et coup franc, par match", "tirs")
    print("issues :", dict(sum((r["issues"] for r in rows), Counter())))
    print("cas à relire :", *random.Random(2).sample([c for r in rows for c in r["cas"]], 12), sep="\n  ")
