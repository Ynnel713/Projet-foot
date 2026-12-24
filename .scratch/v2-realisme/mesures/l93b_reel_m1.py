"""L93b, mesure M1 (repère réel corrigé, demandé par Fred, 23/12/2026) : part des interceptions au sol prises proprement.

Remplace les trois sondes `l93b_reel_*` du même jour (essais, gardés pour mémoire). Source : SkillCorner, 20 matchs d'A-League
(championnat australien, niveau sous la Ligue 1 : écart déclaré), lecture seule. Corrections :
- joueur le plus proche du ballon à la cassure STRICTEMENT adverse (hors gardien), à 1,5 m ou moins ;
- fenêtre entièrement après la frappe (3 images avant le contact, toutes postérieures à la frappe) ;
- une seule vitesse du ballon : déplacement sur les 0,3 s avant le contact ; 5 m/s ou plus ; ballon sous 1 m ;
- gestes joués en une touche (passe, dégagement, tir, faute subie) hors du dénominateur ; borne basse à part ;
- témoin de bruit : mêmes cassures près d'un COÉQUIPIER du passeur qui n'est pas le receveur (déviations rares), taux
  par passe passée à 1,5 m ou moins, retiré du compte des déviations.
Cassure : direction qui tourne de plus de 20° ou vitesse sous 0,6 fois celle d'avant (fenêtres de 0,3 s)."""
import json
import math
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

ROOT = Path("data/externe/skillcorner")
OUT = Path(".scratch/v2-realisme/mesures/L93b-reel-m1-20.json")
BANDS = ((5, 45), (5, 8), (8, 14), (14, 45))


def speed(a, b):
    return math.dist(a[:2], b[:2]) / 0.3


def one(name):
    folder = ROOT / name
    ev = pd.read_csv(folder / f"{name}_dynamic_events.csv", low_memory=False,
                     usecols=["event_type", "start_type", "end_type", "frame_start", "frame_end", "period", "player_id",
                              "team_id", "is_header", "one_touch", "pass_outcome", "player_position"])
    ev = ev[ev.event_type == "player_possession"].sort_values("frame_start").reset_index(drop=True)
    meta = json.loads((folder / f"{name}_match.json").read_text(encoding="utf-8"))
    team = {int(p["id"]): int(p["team_id"]) for p in meta["players"]}
    gk = {int(p["id"]) for p in meta["players"] if (p.get("player_role") or {}).get("acronym") == "GK"}
    wins = [(a, b) for a, b in zip(ev.itertuples(), ev.iloc[1:].itertuples())
            if a.end_type == "pass" and a.period == b.period and 4 <= b.frame_start - a.frame_end <= 60]
    need = {f for a, b in wins for f in range(int(a.frame_end), int(b.frame_start) + 4)}
    fr = {}
    with (folder / f"{name}_tracking_extrapolated.jsonl").open(encoding="utf-8") as s:
        for line in s:
            f = int(line[line.index(":") + 1:line.index(",")])
            if f in need:
                raw = json.loads(line)
                b = raw["ball_data"] or {}
                if b.get("x") is not None:
                    fr[f] = ((b["x"], b["y"], b.get("z") or 0.0),
                             {int(p["player_id"]): (p["x"], p["y"]) for p in raw["player_data"]})
    rows, proches = [], {"adversaire": [], "coéquipier": []}
    for a, b in wins:
        lo, hi, tm = int(a.frame_end), int(b.frame_start), int(a.team_id)
        seen = {"adversaire": None, "coéquipier": None}
        for f in range(lo + 4, hi - 3):
            if any(k not in fr for k in (f - 3, f, f + 3)):
                continue
            p0, p1, p2 = fr[f - 3][0], fr[f][0], fr[f + 3][0]
            v = speed(p0, p1)
            if v < 5.0 or p1[2] >= 1.0:
                continue
            gap, pid = min((math.dist(p1[:2], q), i) for i, q in fr[f][1].items())
            if gap > 1.5 or pid in gk or pid == int(a.player_id) or pid == int(b.player_id):
                continue  # le possesseur suivant : sa touche est annotée, ou il est le receveur
            zone = "coéquipier" if team[pid] == tm else "adversaire"
            u, w = (p1[0] - p0[0], p1[1] - p0[1]), (p2[0] - p1[0], p2[1] - p1[1])
            turn = abs(math.degrees(math.atan2(u[0] * w[1] - u[1] * w[0], u[0] * w[0] + u[1] * w[1])))
            cut = turn > 20 or speed(p1, p2) < 0.6 * v
            if seen[zone] is None or (cut and not seen[zone]["cassure"]):
                seen[zone] = {"match": name, "image": f, "v": round(v, 2), "cassure": cut, "tour": round(turn, 1),
                              "v_apres": round(speed(p1, p2), 2), "ecart": round(gap, 2), "suite": b.start_type,
                              "equipe_adverse_recupere": int(b.team_id) != tm, "frappe": lo, "prise": hi,
                              "traj": [[round(c, 2) for c in fr[k][0]] for k in range(lo, hi + 1) if k in fr],
                              "joueur": [round(c, 2) for c in fr[f][1][pid]]}
        for z, r in seen.items():
            if r:
                proches[z].append(r)
        if b.start_type == "pass_interception" and int(b.player_id) not in gk and not b.is_header:
            if hi - 3 > lo and hi in fr and hi - 3 in fr and fr[hi][0][2] < 1.0:
                v = speed(fr[hi - 3][0], fr[hi][0])
                if v >= 5.0:
                    kind = "gardée" if not b.one_touch else (
                        "perdue" if b.end_type in ("possession_loss", "unknown") else
                        "jouée réussie" if b.end_type == "pass" and b.pass_outcome == "successful" else "jouée autre")
                    rows.append({"match": name, "v": round(v, 2), "issue": kind})
    return {"match": name, "annotées": rows, "proches": proches}


def parts(res, lo, hi):
    ok = lambda v: lo <= v < hi  # noqa: E731
    ann = [x for r in res for x in r["annotées"] if ok(x["v"])]
    n = {k: sum(x["issue"] == k for x in ann) for k in ("gardée", "perdue", "jouée réussie", "jouée autre")}
    opp = [x for r in res for x in r["proches"]["adversaire"] if ok(x["v"])]
    mate = [x for r in res for x in r["proches"]["coéquipier"] if ok(x["v"])]
    noise = sum(x["cassure"] for x in mate) / max(1, len(mate))
    cut = sum(x["cassure"] for x in opp)
    dev = max(0.0, (cut - noise * len(opp)) / (1.0 - noise)) if noise < 1 else 0.0
    base = n["gardée"] + n["perdue"]
    return {"n": n, "près adv": len(opp), "cassures": cut, "près coéq": len(mate), "bruit": noise, "dév": dev,
            "T": n["gardée"] / max(1e-9, base + dev), "T sans retrait du bruit": n["gardée"] / max(1e-9, base + cut),
            "T sans déviations": n["gardée"] / max(1, base),
            "borne basse": (n["gardée"] + n["jouée réussie"]) / max(1e-9, sum(n.values()) + cut)}


def analyse(res):
    for lo, hi in BANDS:
        p = parts(res, lo, hi)
        rng, boot = random.Random(20261223), {}
        for _ in range(1000 if (lo, hi) == BANDS[0] else 500):
            q = parts([res[rng.randrange(len(res))] for _ in res], lo, hi)
            for k in ("T", "T sans retrait du bruit", "borne basse"):
                boot.setdefault(k, []).append(q[k])
        print(f"\nballon {lo}-{hi} m/s : {p['n']} ; passes près d'un adversaire {p['près adv']}, cassures {p['cassures']} ; "
              f"témoin coéquipier {p['près coéq']}, taux {p['bruit']:.3f} ; déviations nettes {p['dév']:.1f}")
        for k, v in boot.items():
            v.sort()
            print(f"  {k:24} {p[k]:.3f} [{v[int(.025 * len(v))]:.3f} ; {v[int(.975 * len(v)) - 1]:.3f}]")
        print(f"  T sans déviations        {p['T sans déviations']:.3f}")


def planche(res, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    cuts = [x for r in res for x in r["proches"]["adversaire"] if x["cassure"]]
    sel = random.Random(1).sample(cuts, min(30, len(cuts)))
    fig, axes = plt.subplots(5, 6, figsize=(20, 16))
    for ax, x in zip(axes.flat, sel):
        t = x["traj"]
        ax.plot([p[0] for p in t], [p[1] for p in t], ".-", ms=4)
        ax.plot(*t[0][:2], "g^")
        ax.plot(*x["joueur"], "rx", ms=10)
        k = x["image"] - x["frappe"]
        if k < len(t):
            ax.plot(*t[k][:2], "ko", mfc="none")
        ax.set_aspect("equal", "datalim")
        ax.set_title(f"{x['match']} {x['image']} v{x['v']:.0f}>{x['v_apres']:.0f} {x['tour']:.0f}° {x['ecart']}m\n{x['suite']}", fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=60)


if __name__ == "__main__":
    if "--analyse" not in sys.argv:
        with ProcessPoolExecutor(2) as pool:
            r = list(pool.map(one, sorted(p.name for p in ROOT.iterdir() if p.is_dir())))
        OUT.write_text(json.dumps(r, ensure_ascii=False), encoding="utf-8")
    r = json.loads(OUT.read_text(encoding="utf-8"))
    analyse(r)
    try:
        planche(r, ".scratch/v2-realisme/mesures/L93b-reel-m1-planche.png")
    except ImportError as e:
        print("planche non tracée :", e)
