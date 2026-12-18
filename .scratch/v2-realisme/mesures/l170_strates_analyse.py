"""Analyse de la sonde de décomposition du `L170` (DEC-126) : applique la règle écrite dans le ticket avant la série.

    .venv\\Scripts\\python.exe .scratch\\v2-realisme\\mesures\\l170_strates_analyse.py BASE.json APRES.json
"""

from __future__ import annotations

import json
import math
import statistics
import sys
from collections import Counter

WORSE = {"compacité": 1.0, "couverture": -1.0}  # compacité en hausse, couverture en baisse : moins bonne structure
JUGEE = 0.01  # part minimale des échantillons dans chaque série
BANDE, PRES = 0.05, 0.02


def t975(df: int) -> float:
    z = 1.959964
    return z + (z ** 3 + z) / (4 * df) + (5 * z ** 5 + 16 * z ** 3 + 3 * z) / (96 * df ** 2)


def pooled(results: list[dict], metric: str) -> dict[str, list[float]]:
    out: dict[str, list[float]] = {}
    for r in results:
        for k, (s, n) in r["strates"][metric].items():
            cell = out.setdefault(k, [0.0, 0])
            cell[0] += s
            cell[1] += n
    return out


def analyse(base: list[dict], apres: list[dict]) -> dict:
    base = sorted(base, key=lambda r: r["match"])
    apres = sorted(apres, key=lambda r: r["match"])
    assert [r["match"] for r in base] == [r["match"] for r in apres]
    report: dict = {}
    for metric, worse in WORSE.items():
        pb, pa = pooled(base, metric), pooled(apres, metric)
        nb, na = sum(c[1] for c in pb.values()), sum(c[1] for c in pa.values())
        mb_all = sum(c[0] for c in pb.values()) / nb
        ma_all = sum(c[0] for c in pa.values()) / na
        delta = ma_all - mb_all
        comp = within = unpaired = 0.0
        strata = []
        for k in sorted(set(pb) | set(pa)):
            wb = pb[k][1] / nb if k in pb else 0.0
            wa = pa[k][1] / na if k in pa else 0.0
            mb = pb[k][0] / pb[k][1] if k in pb and pb[k][1] else None
            ma = pa[k][0] / pa[k][1] if k in pa and pa[k][1] else None
            if mb is None or ma is None:
                unpaired += wa * (ma or 0.0) - wb * (mb or 0.0)
                continue
            comp += (wa - wb) * mb
            within += wa * (ma - mb)
            diffs = []
            for rb, ra in zip(base, apres):
                cb, ca = rb["strates"][metric].get(k), ra["strates"][metric].get(k)
                if cb and ca and cb[1] and ca[1]:
                    diffs.append(ca[0] / ca[1] - cb[0] / cb[1])
            row = {"strate": k, "part avant": round(wb, 4), "part après": round(wa, 4),
                   "moyenne avant": round(mb, 4), "moyenne après": round(ma, 4),
                   "écart relatif (regroupé)": round((ma - mb) / mb, 4) if mb else None, "matchs appariés": len(diffs)}
            if len(diffs) >= 3 and mb:
                mean = statistics.fmean(diffs)
                half = t975(len(diffs) - 1) * statistics.stdev(diffs) / math.sqrt(len(diffs))
                row["écart relatif apparié"] = round(mean / mb, 4)
                row["IC relatif"] = [round((mean - half) / mb, 4), round((mean + half) / mb, 4)]
                bad = worse * mean / mb
                excludes_zero = (mean - half) > 0 or (mean + half) < 0
                row["jugée"] = wb >= JUGEE and wa >= JUGEE
                row["hors bande"] = row["jugée"] and bad > BANDE and excludes_zero
                row["au-delà de 2 % (IC sans 0)"] = row["jugée"] and bad > PRES and excludes_zero
            strata.append(row)
        explained = comp / delta if delta else None
        report[metric] = {"moyenne avant": round(mb_all, 4), "moyenne après": round(ma_all, 4),
                          "écart global": round(delta, 4), "écart relatif global": round(delta / mb_all, 4),
                          "effet de composition": round(comp, 4), "effet dans les strates": round(within, 4),
                          "strates non appariées": round(unpaired, 4),
                          "part expliquée par la composition": round(explained, 3) if explained is not None else None,
                          "strates": strata}
    # règle DEC-126
    negative = [(m, s["strate"]) for m in WORSE for s in report[m]["strates"]
                if s.get("hors bande") and s["strate"].startswith("sans pressing")]
    positive = all(report[m]["part expliquée par la composition"] is not None
                   and report[m]["part expliquée par la composition"] >= 0.80 for m in WORSE) and not any(
        s.get("au-delà de 2 % (IC sans 0)") for m in WORSE for s in report[m]["strates"])
    report["verdict"] = "négatif (B)" if negative else ("positif (A)" if positive else "ambigu")
    report["strates sans pressing hors bande"] = negative
    report["M2"] = {"avant (mesure non applicable : durée fixe)": sum(r["M2 pressing encore ouvert"] for r in base),
                    "après : pas de jeu arrêté au début de la mise à jour": sum(
                        r["M2 pas de jeu arrêté au début de la mise à jour"] for r in apres),
                    "après : pressing encore ouvert": sum(r["M2 pressing encore ouvert"] for r in apres)}
    m3 = Counter()
    for r in apres:
        m3.update({int(k): v for k, v in r["M3 courses perdues par tranche de 0,25 s"].items()})
    lost = sum(m3.values())
    races = sum(r["M3 courses jouées"] for r in apres)
    cumul, rows = 0, {}
    for k in sorted(m3):
        cumul += m3[k]
        label = f"{k * 0.25:.2f}-{(k + 1) * 0.25:.2f} s" if k < 40 else "10 s et plus"
        rows[label] = f"{m3[k]} ({m3[k] / lost:.1%}, cumul {cumul / lost:.1%})"
    report["M3"] = {"courses jouées": races, "courses perdues": lost,
                    "part perdue": round(lost / races, 4) if races else None, "par tranche": rows}
    return report


def main() -> None:
    base = json.load(open(sys.argv[1], encoding="utf-8"))
    apres = json.load(open(sys.argv[2], encoding="utf-8"))
    report = analyse(base, apres)
    for metric in WORSE:
        r = report[metric]
        print(f"== {metric} : {r['moyenne avant']} -> {r['moyenne après']} ({r['écart relatif global']:+.1%}) ; "
              f"composition {r['effet de composition']:+.4f}, dans les strates {r['effet dans les strates']:+.4f}, "
              f"non appariées {r['strates non appariées']:+.4f} ; part expliquée {r['part expliquée par la composition']}")
        for s in sorted(r["strates"], key=lambda s: -s["part après"]):
            flag = " HORS BANDE" if s.get("hors bande") else (" > 2 %" if s.get("au-delà de 2 % (IC sans 0)") else "")
            jug = "" if s.get("jugée") else " (non jugée)"
            print(f"  {s['strate']}: part {s['part avant']:.3f} -> {s['part après']:.3f} ; moyenne "
                  f"{s['moyenne avant']} -> {s['moyenne après']} ; apparié {s.get('écart relatif apparié')} "
                  f"IC {s.get('IC relatif')} (n = {s['matchs appariés']}){jug}{flag}")
    print("verdict (règle DEC-126) :", report["verdict"], report["strates sans pressing hors bande"])
    print("M2 :", report["M2"])
    print("M3 :", {k: v for k, v in report["M3"].items() if k != "par tranche"})
    for k, v in report["M3"]["par tranche"].items():
        print("   ", k, v)
    if len(sys.argv) > 3:
        json.dump(report, open(sys.argv[3], "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
