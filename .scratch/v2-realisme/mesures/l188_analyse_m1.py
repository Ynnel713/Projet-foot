r"""Analyse de M1 (`L188`, DEC-213) : validité (DEC-185) et écarts appariés par graine, base contre après.

Usage : python l188_analyse_m1.py base.json apres.json ref_base.json ref_apres.json"""

from __future__ import annotations

import json
import statistics as st
import sys


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def fingerprint_gaps(probe, ref):
    per = ref["par match"]
    bad = 0
    for r in probe["matchs"]:
        i, ind = r["match"], r["indicateurs"]
        if any(k in per and per[k][i] is not None and abs(per[k][i] - v) > 1e-9 for k, v in ind.items()):
            bad += 1
    return bad


def paired(name, a, b):
    d = [y - x for x, y in zip(a, b)]
    m, se = st.mean(d), st.stdev(d) / len(d) ** 0.5
    print(f"{st.mean(a):10.2f} -> {st.mean(b):10.2f}  écart {m:+9.2f} [{m - 1.96 * se:+.2f} ; {m + 1.96 * se:+.2f}]  {name}")
    return m


def main() -> None:
    base, after, ref_base, ref_after = (load(p) for p in sys.argv[1:5])
    print(f"empreintes : base {len(base['matchs']) - fingerprint_gaps(base, ref_base)}/{len(base['matchs'])} identiques ; "
          f"après {len(after['matchs']) - fingerprint_gaps(after, ref_after)}/{len(after['matchs'])} identiques")
    for label, s in (("base", base), ("après", after)):
        gaps = sum(r["compte"].get("numérateur (sonde)", 0) != r["compte"].get("numérateur (collecteur)", 0)
                   for r in s["matchs"])
        print(f"numérateur sonde = collecteur, {label} : écarts dans {gaps} matchs")
    B = sorted(base["matchs"], key=lambda r: r["match"])
    A = sorted(after["matchs"], key=lambda r: r["match"])
    assert [r["match"] for r in B] == [r["match"] for r in A]

    def col(rs, key, field="compte"):
        return [r[field].get(key, 0.0) for r in rs]

    print("\n-- prises de BALLON_LIBRE et numérateur, par match --")
    keys = sorted({k for r in B + A for k in r["compte"]})
    totals = {}
    for k in keys:
        totals[k] = paired(k, col(B, k), col(A, k))
    drop = -totals.get("numérateur (collecteur)", 0.0)
    print(f"\nbaisse du numérateur : {drop:.2f} par match")
    for c in "LACRO":
        k = f"numérateur, canal {c}"
        part = -totals.get(k, 0.0) / drop if drop else float("nan")
        print(f"  canal {c} : part de la baisse {part:+.3f}")
    print("\n-- MDC au-dessus de 19,8 km/h, m par match, par rôle --")
    for k in sorted({k for r in B + A for k in r["metres_mdc"]}):
        paired(k, col(B, k, "metres_mdc"), col(A, k, "metres_mdc"))
    print("\n-- double comptage d'Anticipation : gains par éligible, par tiers --")
    for label, rs in (("base", B), ("après", A)):
        tot = sum(sum(v for k, v in r["compte"].items() if k.startswith("gains par un éligible, canal ")
                      and k.count(",") == 1) for r in rs)
        for c in "LACRO":
            g = sum(r["compte"].get(f"gains par un éligible, canal {c}", 0) for r in rs)
            print(f"{label} : canal {c}, part des gains par les éligibles {g / tot:.3f}" if tot else "")
        for tier in ("[0 ; 55[", "[55 ; 70[", "[70 ; +["):
            n = sum(r["compte"].get(f"éligibles, Anticipation {tier}", 0) for r in rs)
            g = sum(r["compte"].get(f"gains par un éligible, canal A, Anticipation {tier}", 0) for r in rs)
            gl = sum(r["compte"].get(f"gains par un éligible, canal L, Anticipation {tier}", 0) for r in rs)
            if n:
                print(f"{label} : Anticipation {tier} : éligibles {n}, gains canal A par éligible {g / n:.4f}, "
                      f"canal L {gl / n:.4f}")


if __name__ == "__main__":
    main()
