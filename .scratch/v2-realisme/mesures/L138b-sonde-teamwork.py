r"""Sonde M1 du ticket v2-realisme/L138b (avis de Fred, niveau 1, 14/12/2026 ; mesure seule, moteur inchangé).

Profil Teamwork 99 contre 11 (`measure_v2.run(..., profile="Teamwork")`, même sélection que le témoin « vitesse de repli
à 1,5 s », `Collector._retreat_speeds`) : pour chaque joueur devant le ballon à la perte, 1,5 s après, action de son
intention courante (famille), vitesse vers son but et sprint décidé (« se replier » urgent), par niveau.

  relevé  : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L138b-sonde-teamwork.py 100 --processus 19 --json f.json
  lecture : ... L138b-sonde-teamwork.py --analyse avant.json apres.json
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.getcwd())

from scripts import measure_v2, v2_indicators  # noqa: E402
from scripts.v2_indicators import forward  # noqa: E402
from v2engine import match  # noqa: E402

FAMILIES = {"se replier": "repli", "repasser derrière le ballon": "repli", "presser": "ballon",
            "aller au ballon": "ballon", "se replacer": "place", "tenir sa place": "place"}


def family(action: str | None) -> str:
    return FAMILIES.get(action or "", "autres")


def play(i: int) -> dict:
    intentions: dict[str, object] = {}
    rows: dict[str, list[float]] = defaultdict(lambda: [0, 0.0, 0])  # "niveau|famille|action" -> [n, somme v, urgents]
    real_think, real_speeds = match.think, v2_indicators.Collector._retreat_speeds

    def think(player, *args, **kwargs):
        intention = real_think(player, *args, **kwargs)
        intentions[player.name] = intention
        return intention

    def speeds(collector, r, own):
        for p in own:
            if p.name in r["choice"]:
                level = collector.levels.get(p.name)
                intention = intentions.get(p.name)
                action = getattr(intention, "action", None)
                row = rows[f"{level}|{family(action)}|{action}"]
                row[0] += 1
                row[1] += -forward(r["team"]) * p.velocity.x
                row[2] += action == "se replier" and "sprinte" in getattr(intention, "reason", "")
        return real_speeds(collector, r, own)

    match.think, v2_indicators.Collector._retreat_speeds = think, speeds
    try:
        measure_v2.run(1, "Teamwork", start=i)
    finally:
        match.think, v2_indicators.Collector._retreat_speeds = real_think, real_speeds
    return {"match": i, "lignes": dict(rows)}


def analyse(before: str, after: str) -> None:
    def load(path):
        agg: dict[tuple[str, str], list[float]] = defaultdict(lambda: [0, 0.0, 0])
        for m in json.load(open(path, encoding="utf-8"))["matchs"]:
            for key, (n, v, u) in m["lignes"].items():
                level, fam, _ = key.split("|", 2)
                a = agg[(level, fam)]
                a[0] += n; a[1] += v; a[2] += u
        return agg

    A, B = load(before), load(after)
    fams = ("repli", "ballon", "place", "autres")
    stats = {}
    for name, agg in (("avant", A), ("après", B)):
        for level in ("haut", "bas"):
            total = sum(agg[(level, f)][0] for f in fams)
            mean = sum(agg[(level, f)][1] for f in fams) / total
            stats[(name, level)] = (total, mean, {f: (agg[(level, f)][0] / total,
                                                        agg[(level, f)][1] / agg[(level, f)][0] if agg[(level, f)][0] else 0.0)
                                                  for f in fams})
            urg = agg[(level, "repli")][2] / agg[(level, "repli")][0] if agg[(level, "repli")][0] else 0.0
            print(f"{name} {level} : n = {total}, vitesse moyenne {mean:.3f} m/s, sprints décidés parmi repli {urg:.1%}")
            for f in fams:
                share, v = stats[(name, level)][2][f]
                print(f"   {f:7s} part {share:6.1%}  vitesse {v:.3f}")
    gap = {name: stats[(name, "haut")][1] - stats[(name, "bas")][1] for name in ("avant", "après")}
    shift = gap["après"] - gap["avant"]
    print(f"\nécart haut - bas : avant {gap['avant']:+.3f}, après {gap['après']:+.3f}, déplacement {shift:+.3f}")
    # décomposition du déplacement par famille : contribution de f à l'écart = part_h v_h - part_b v_b
    contrib = {}
    for f in fams:
        c = {name: stats[(name, "haut")][2][f][0] * stats[(name, "haut")][2][f][1]
             - stats[(name, "bas")][2][f][0] * stats[(name, "bas")][2][f][1] for name in ("avant", "après")}
        contrib[f] = c["après"] - c["avant"]
        dshare = max(abs(stats[("après", lv)][2][f][0] - stats[("avant", lv)][2][f][0]) for lv in ("haut", "bas"))
        print(f"   {f:7s} : contribution au déplacement {contrib[f]:+.3f} ({contrib[f] / shift:.0%}) ; "
              f"part, plus grand changement par niveau {dshare * 100:.1f} points ; écart après "
              f"{c['après']:+.3f}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("matches", nargs="?", type=int, default=100)
    ap.add_argument("--processus", type=int, default=1)
    ap.add_argument("--json")
    ap.add_argument("--analyse", nargs=2)
    args = ap.parse_args()
    if args.analyse:
        return analyse(*args.analyse)
    with ProcessPoolExecutor(max_workers=args.processus) as pool:
        ms = list(pool.map(play, range(args.matches)))
    json.dump({"matchs": ms}, open(args.json, "w", encoding="utf-8"), ensure_ascii=False)
    print(f"{len(ms)} matchs écrits dans {args.json}")


if __name__ == "__main__":
    main()
