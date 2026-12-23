"""L93b : effort au contact, même mesure pour les interceptions annotées et les déviations non annotées (SkillCorner).

Contact : image de prise (annotée, `pass_interception` hors tête et hors gardien) ou de cassure (déviation, sonde
`l93b_reel_deviations.py`). Relevés 0,3 s avant : vitesse du ballon, écart latéral du joueur à la ligne du ballon (l'effort
à fournir pour l'atteindre), course du joueur, angle entre sa course et la provenance du ballon (joueur à 2 m/s ou plus).
Bruit de position voisin de 0,5 à 1 m : gradients atténués, jamais une valeur exacte."""
import json
import math
import random
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

ROOT = Path("data/externe/skillcorner")
DEV = Path(".scratch/v2-realisme/mesures/L93b-reel-deviations-20.json")
OUT = Path(".scratch/v2-realisme/mesures/L93b-reel-effort-20.json")


def one(arg):
    name, devs = arg
    folder = ROOT / name
    ev = pd.read_csv(folder / f"{name}_dynamic_events.csv", low_memory=False,
                     usecols=["event_type", "start_type", "end_type", "frame_start", "player_id", "team_id", "is_header",
                              "one_touch", "pass_outcome", "player_position"])
    ev = ev[(ev.event_type == "player_possession") & (ev.start_type == "pass_interception")
            & (ev.player_position != "GK") & (~ev.is_header.astype(bool))]
    meta = json.loads((folder / f"{name}_match.json").read_text(encoding="utf-8"))
    team = {int(p["id"]): int(p["team_id"]) for p in meta["players"]}
    gk = {int(p["id"]) for p in meta["players"] if (p.get("player_role") or {}).get("acronym") == "GK"}
    jobs = [(int(e.frame_start), int(e.player_id), "gardée" if not e.one_touch else
             ("jouée" if e.end_type == "pass" and e.pass_outcome == "successful" else "déviée")) for e in ev.itertuples()]
    jobs += [(f, None, "déviée (non annotée)") for f in devs]
    need = {f + k for f, _, _ in jobs for k in range(-6, 1)}
    fr = {}
    with (folder / f"{name}_tracking_extrapolated.jsonl").open(encoding="utf-8") as s:
        for line in s:
            f = int(line[line.index(":") + 1:line.index(",")])
            if f in need:
                raw = json.loads(line)
                b = raw["ball_data"] or {}
                fr[f] = ((b.get("x"), b.get("y"), b.get("z") or 0.0),
                         {int(p["player_id"]): (p["x"], p["y"]) for p in raw["player_data"]},
                         (raw.get("possession") or {}).get("player_id"))
    out = []
    for f, pid, kind in jobs:
        if any(k not in fr or fr[k][0][0] is None for k in (f - 6, f - 3, f - 1, f)):
            continue
        b6, b3, b0 = fr[f - 6][0], fr[f - 3][0], fr[f][0]
        if b0[2] >= 1.0:
            continue
        u = ((b3[0] - b6[0]) / 0.3, (b3[1] - b6[1]) / 0.3)
        v = math.hypot(*u)
        if v < 5.0:
            continue
        if pid is None:
            cand = [(math.dist(b0[:2], q), i) for i, q in fr[f][1].items() if i not in gk]
            pid = min(cand)[1]
        if pid not in fr[f][1] or pid not in fr[f - 3][1] or pid not in fr[f - 6][1]:
            continue
        q3, q6, q0 = fr[f - 3][1][pid], fr[f - 6][1][pid], fr[f][1][pid]
        lat = abs((q3[0] - b3[0]) * u[1] - (q3[1] - b3[1]) * u[0]) / v
        w = ((q0[0] - q6[0]) / 0.6, (q0[1] - q6[1]) / 0.6)
        run = math.hypot(*w)
        ang = math.degrees(math.acos(max(-1, min(1, -(w[0] * u[0] + w[1] * u[1]) / (run * v))))) if run >= 2 else None
        out.append({"match": name, "issue": kind, "v": v, "lateral": lat, "course": run, "angle": ang})
    return out


def analyse(rows):
    ok = lambda r: not r["issue"].startswith("déviée")  # noqa: E731
    print(len(rows), Counter(r["issue"] for r in rows))
    for key, bands in (("v", (5, 8, 11, 14, 45)), ("lateral", (0, .5, 1, 1.5, 2.5, 9)), ("course", (0, 2, 4, 5.5, 12)),
                       ("angle", (0, 45, 90, 181))):
        for lo, hi in zip(bands, bands[1:]):
            s = [r for r in rows if r[key] is not None and lo <= r[key] < hi]
            ms = sorted({r["match"] for r in rows})
            by = {m: [ok(r) for r in s if r["match"] == m] for m in ms}
            rng, vals = random.Random(20261223), []
            for _ in range(2000):
                pk = [by[ms[rng.randrange(len(ms))]] for _ in ms]
                vals.append(sum(map(sum, pk)) / max(1, sum(map(len, pk))))
            vals.sort()
            if s:
                print(f"  {key:8} {lo:>4}-{hi:<4} n={len(s):4} propre {sum(map(ok, s)) / len(s):.3f} [{vals[50]:.3f} ; {vals[1949]:.3f}]")


if __name__ == "__main__":
    if "--analyse" not in sys.argv:
        jobs = []
        for m in json.loads(DEV.read_text(encoding="utf-8")):
            first = {}
            for x in m["images"]:
                if x[5] == "adversaire" and (x[3] > 20 or x[4] < .6 * x[2]) and x[6] != "pass_interception":
                    first.setdefault(x[0], x[1])
            jobs.append((m["match"], list(first.values())))
        with ProcessPoolExecutor(2) as pool:
            rows = [x for r in pool.map(one, jobs) for x in r]
        OUT.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
    analyse(json.loads(OUT.read_text(encoding="utf-8")))
