"""L93b : repère réel des interceptions (SkillCorner, 20 matchs, données ouvertes déjà sur le PC, lecture seule).

Unité : possession annotée `pass_interception` (l'interception d'une passe adverse, jeu courant), hors gardien, hors tête
(`is_header`), ballon à moins de 1 m du sol à l'approche. Vitesse du ballon : médiane des vitesses image à image sur les
0,5 s qui précèdent la prise (10 images/s). Vitesse du joueur : déplacement sur les 0,4 s qui précèdent. L'écart au
contact (jambe tendue) n'est pas lisible (bruit de position voisin du mètre) ; l'orientation du corps non plus.
Issues : « gardée » (pas une seule touche) ; « jouée propre » (gardée, ou une touche et passe réussie) ; « déviée »
(une touche, sans passe réussie : passe ratée, dégagement, perte). Biais déclaré : une déviation sans possession annotée
n'est pas dans la source, donc les parts propres réelles sont des bornes hautes."""
import json
import math
import random
import statistics
import sys
from pathlib import Path

import pandas as pd

ROOT = Path("data/externe/skillcorner")
OUT = Path(".scratch/v2-realisme/mesures/L93b-reel-20.json")
COLS = ["match_id", "event_type", "start_type", "end_type", "frame_start", "period", "player_id", "player_position",
        "one_touch", "is_header", "pass_outcome", "duration", "team_id"]


def extract():
    rows = []
    for folder in sorted(p for p in ROOT.iterdir() if p.is_dir()):
        ev = pd.read_csv(folder / f"{folder.name}_dynamic_events.csv", usecols=COLS, low_memory=False)
        ev = ev[(ev.event_type == "player_possession")].sort_values("frame_start").reset_index(drop=True)
        nxt = ev.team_id.shift(-1)
        ev["suivant_meme_equipe"] = nxt == ev.team_id
        ev = ev[ev.start_type.isin(["pass_interception", "pass_reception"])]
        want = {}
        for k, r in ev.iterrows():
            for f in range(int(r.frame_start) - 6, int(r.frame_start) + 1):
                want.setdefault(f, []).append(k)
        got = {k: {} for k in ev.index}
        with (folder / f"{folder.name}_tracking_extrapolated.jsonl").open(encoding="utf-8") as s:
            for line in s:
                raw = json.loads(line)
                f = int(raw["frame"])
                if f not in want:
                    continue
                b = raw["ball_data"] or {}
                pl = {int(p["player_id"]): (p["x"], p["y"], p["is_detected"]) for p in raw["player_data"]}
                for k in want[f]:
                    got[k][f - int(ev.at[k, "frame_start"])] = (b.get("x"), b.get("y"), b.get("z"), b.get("is_detected"),
                                                               pl.get(int(ev.at[k, "player_id"])))
        for k, r in ev.iterrows():
            g = got[k]
            sp = [math.dist(g[j][:2], g[j - 1][:2]) * 10 for j in range(-4, 1)
                  if j in g and j - 1 in g and g[j][0] is not None and g[j - 1][0] is not None]
            zs = [g[j][2] for j in range(-3, 1) if j in g and g[j][2] is not None]
            a, c = g.get(-4, (None,) * 5)[4], g.get(0, (None,) * 5)[4]
            rows.append({"match": folder.name, "type": r.start_type, "poste": r.player_position,
                         "v": statistics.median(sp) if len(sp) >= 3 else None, "z": max(zs) if zs else None,
                         "course": math.dist(a[:2], c[:2]) / 0.4 if a and c else None,
                         "touche1": bool(r.one_touch), "tete": bool(r.is_header), "fin": r.end_type,
                         "passe": r.pass_outcome if isinstance(r.pass_outcome, str) else None, "duree": r.duration,
                         "garde_equipe": bool(r.suivant_meme_equipe)})
        print(folder.name, len(rows), flush=True)
    OUT.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
    return rows


def ci(rows, hit):
    ms = sorted({r["match"] for r in rows})
    by = {m: (sum(hit(r) for r in rows if r["match"] == m), sum(r["match"] == m for r in rows)) for m in ms}
    rng, vals = random.Random(20261223), []
    for _ in range(2000):
        pick = [by[ms[rng.randrange(len(ms))]] for _ in ms]
        vals.append(sum(a for a, _ in pick) / max(1, sum(b for _, b in pick)))
    vals.sort()
    return f"{sum(map(hit, rows)) / max(1, len(rows)):.3f} [{vals[50]:.3f} ; {vals[1949]:.3f}]"


def propre(r):
    return (not r["touche1"]) or (r["fin"] == "pass" and r["passe"] == "successful")


def analyse(rows):
    for typ in ("pass_interception", "pass_reception"):
        t = [r for r in rows if r["type"] == typ and r["poste"] != "GK"]
        k = [r for r in t if not r["tete"] and r["v"] is not None and r["course"] is not None and (r["z"] or 0) < 1.0]
        print(f"\n{typ} : {len(t)} hors gardien ; au sol, lisibles : {len(k)} ({len(k) / 20:.1f} par match)")
        for name, lo, hi in (("<8", 0, 8), ("8-14", 8, 14), (">=14", 14, 45)):
            for rname, rk in (("tous", lambda r: True), ("course <3", lambda r: r["course"] < 3),
                              ("3-5,5", lambda r: 3 <= r["course"] < 5.5), (">=5,5", lambda r: r["course"] >= 5.5)):
                s = [r for r in k if lo <= r["v"] < hi and rk(r)]
                if s:
                    print(f"  ballon {name:5} {rname:10} n={len(s):5} propre {ci(s, propre)} gardée "
                          f"{ci(s, lambda r: not r['touche1'])} équipe garde {ci(s, lambda r: r['garde_equipe'])}")


if __name__ == "__main__":
    analyse(json.loads(OUT.read_text(encoding="utf-8")) if "--analyse" in sys.argv else extract())
