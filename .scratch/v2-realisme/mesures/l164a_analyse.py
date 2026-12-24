r"""Analyse du `L164a` (contrat DEC-207 et précisions écrites à la fiche avant la lecture).

Usage : python .scratch\v2-realisme\mesures\l164a_analyse.py .scratch\v2-realisme\mesures\L164a-sonde-100.json"""

from __future__ import annotations

import json
import random
import statistics as st
import sys

SAMPLE_EVERY = {"lecture": 1, "rencontre": 100, "aerien": 1, "defense": 500, "reception": 50}
AWAY_MPS = LATERAL_MPS = 1.0
BOOT = 2000


_DRAWS = {}


def boot(matches, fn):
    """Intervalle à 95 % de fn(liste de matchs), bootstrap par match, graine fixe (mêmes tirages pour toutes les
    grandeurs). `fn` reçoit des matchs réduits (`_slim`) : agrégats précalculés, pour la vitesse."""
    n = len(matches)
    if n not in _DRAWS:
        rng = random.Random(164)
        _DRAWS[n] = [[rng.randrange(n) for _ in range(n)] for _ in range(BOOT)]
    slim = [_slim(m) for m in matches]
    vals = sorted(fn([slim[j] for j in draw]) for draw in _DRAWS[n])
    return vals[int(0.025 * BOOT)], vals[int(0.975 * BOOT) - 1]


_SLIM = {}


def _slim(m):
    """Match réduit : mêmes clés, lecture remplacée par des comptes, ref gardé (H2)."""
    key = id(m)
    if key not in _SLIM:
        lect = m["lecture"]
        counts = {}
        for r in lect:
            for k in (2, 3, 4):
                for b in (None, r[0]):
                    c = counts.setdefault((k, b), [0, 0])
                    if r[1]:
                        c[0] += 1
                    if r[1] != r[k]:
                        c[1] += 1
        _SLIM[key] = {"lecture_c": counts, "rencontre": m["rencontre"], "ref": m["ref"]}
    return _SLIM[key]


def pct(x):
    return f"{100 * x:.2f} %"


def q(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(p * len(xs)))] if xs else float("nan")


def main(path):
    data = json.load(open(path, encoding="utf-8"))["matchs"]
    print(f"matchs : {len(data)}")

    # --- contrôle de V0 : tout lecteur réel est éligible sous V0 --------------------------------------------------------
    bad = sum(1 for m in data for r in m["lecture"] if r[5] and not r[1])
    print(f"contrôle V0 : lecteurs réels non éligibles sous V0 = {bad} (attendu 0)")

    # --- H1 : lecture de passe ------------------------------------------------------------------------------------------
    def flips(ms, k, band=None):
        elig = fl = 0
        for m in ms:
            c = (_slim(m) if "lecture" in m else m)["lecture_c"].get((k, band), (0, 0))
            elig += c[0]
            fl += c[1]
        return fl / elig if elig else 0.0

    print("\nH1, lecture de passe (adversaires du couloir) :")
    lane = sum(len(m["lecture"]) for m in data)
    elig = sum(1 for m in data for r in m["lecture"] if r[1])
    readers = sum(1 for m in data for r in m["lecture"] if r[5])
    print(f"  dans le couloir {lane}, éligibles V0 {elig}, lecteurs réels {readers}")
    for k, name in ((2, "VJ joueur réel"), (3, "VB ballon freiné"), (4, "VJB les deux")):
        out = sum(1 for m in data for r in m["lecture"] if r[1] and not r[k])
        inn = sum(1 for m in data for r in m["lecture"] if not r[1] and r[k])
        lost = sum(1 for m in data for r in m["lecture"] if r[5] and not r[k])
        lo, hi = boot(data, lambda ms, k=k: flips(ms, k))
        print(f"  {name:17s}: bascules {pct(flips(data, k))} [{pct(lo)} ; {pct(hi)}] des éligibles V0 "
              f"(refusés {out}, admis {inn}) ; lecteurs réels qui ne le seraient plus {pct(lost / readers if readers else 0)}")
    for b in ("<5", "5-15", ">15"):
        print(f"    VJ, distance au point {b:4s} m : {pct(flips(data, 2, b))}")
    h1_lect = flips(data, 2)
    h1_lect_ci = boot(data, lambda ms: flips(ms, 2))

    # --- H1 : point de rencontre ----------------------------------------------------------------------------------------
    def moved(ms, band=None):
        n = sum(v[0] for m in ms for b, v in m["rencontre"].items() if band is None or b == band)
        k = sum(v[1] for m in ms for b, v in m["rencontre"].items() if band is None or b == band)
        return k / n if n else 0.0

    n_calls = sum(v[0] for m in data for v in m["rencontre"].values())
    gap = sum(v[2] for m in data for v in m["rencontre"].values()) / n_calls
    lo, hi = boot(data, moved)
    print(f"\nH1, point de rencontre : {n_calls} appels ; déplacés de plus de 1 m {pct(moved(data))} [{pct(lo)} ; {pct(hi)}] ;"
          f" écart moyen {gap:.2f} m")
    for b in ("<5", "5-15", ">15"):
        print(f"    distance au ballon {b:4s} m : {pct(moved(data, b))}")
    h1_pt, h1_pt_ci = moved(data), (lo, hi)

    # --- aérien (rapporté) ----------------------------------------------------------------------------------------------
    rows = [r for m in data for r in m["aerien"]]
    if rows:
        fl = sum(1 for r in rows if r[0] != r[1])
        print(f"\naérien : {len(rows)} appels ; on_time basculé {pct(fl / len(rows))} (à temps -> plus à temps "
              f"{sum(1 for r in rows if r[0] and not r[1])}, l'inverse {sum(1 for r in rows if not r[0] and r[1])}) ;"
              f" point déplacé de plus de 1 m {pct(sum(1 for r in rows if r[2] > 1.0) / len(rows))}")

    # --- erreurs contre la référence ------------------------------------------------------------------------------------
    print("\nErreur contre la référence `step` (s) : estimation actuelle − réf. | time_to_reach_s − réf.")
    refs = [r for m in data for r in m["ref"] if r[4] is not None]
    nores = sum(1 for m in data for r in m["ref"] if r[4] is None)
    print(f"  échantillon {len(refs)} (sans référence dans l'horizon : {nores})")
    for kind in SAMPLE_EVERY:
        for b in ("<5", "5-15", ">15", None):
            sel = [r for r in refs if r[0] == kind and (b is None or r[1] == b)]
            if not sel:
                continue
            cur = [r[2] - r[4] for r in sel]
            tts = [r[3] - r[4] for r in sel]
            print(f"  {kind:9s} {b or 'tous':5s} n={len(sel):6d} | actuel méd {q(cur, .5):+.3f} [p10 {q(cur, .1):+.3f} ; "
                  f"p90 {q(cur, .9):+.3f}] | tts méd {q(tts, .5):+.3f} [p10 {q(tts, .1):+.3f} ; p90 {q(tts, .9):+.3f}]")

    # --- H2 -------------------------------------------------------------------------------------------------------------
    import numpy as np
    _H2 = {}

    def _h2_arrays(m, kinds):
        key = (id(m), kinds)
        if key not in _H2:
            rows = [r for r in m["ref"] if r[0] in kinds and r[4] is not None]
            w = np.array([SAMPLE_EVERY[r[0]] for r in rows], dtype=float)
            sub = np.array([r[5] > AWAY_MPS or r[6] > LATERAL_MPS for r in rows], dtype=bool)
            err = np.array([r[4] - r[3] for r in rows], dtype=float)  # référence − tts : > 0 si tts est optimiste
            _H2[key] = (w, sub, err)
        return _H2[key]

    def h2(ms, kinds=tuple(SAMPLE_EVERY)):
        parts = [_h2_arrays(m, kinds) for m in ms]
        w = np.concatenate([p[0] for p in parts])
        sub = np.concatenate([p[1] for p in parts])
        err = np.concatenate([p[2] for p in parts])
        if w.sum() == 0:
            return 0.0, float("nan")
        share = float(w[sub].sum() / w.sum())
        e, ws = err[sub], w[sub]
        if e.size == 0:
            return share, float("nan")
        order = np.argsort(e, kind="stable")
        cum = np.cumsum(ws[order])
        med = float(e[order][np.searchsorted(cum, cum[-1] / 2.0)])
        return share, med

    share, med = h2(data)
    s_lo, s_hi = boot(data, lambda ms: h2(ms)[0])
    m_lo, m_hi = boot(data, lambda ms: h2(ms)[1])
    print(f"\nH2 (pondéré par le pas d'échantillonnage) : sous-ensemble A3 {pct(share)} [{pct(s_lo)} ; {pct(s_hi)}] des appels ;"
          f" erreur médiane de time_to_reach_s (réf. − tts) {med:+.3f} s [{m_lo:+.3f} ; {m_hi:+.3f}]")
    for kind in SAMPLE_EVERY:
        s, md = h2(data, (kind,))
        print(f"    {kind:9s} : sous-ensemble {pct(s)}, erreur médiane {md:+.3f} s")

    # --- occasion (instrument, rapporté) --------------------------------------------------------------------------------
    n = sum(m["occasion"]["n"] for m in data)
    if n:
        a = sum(m["occasion"]["somme_actuelle"] for m in data) / n
        b = sum(m["occasion"]["somme_reelle"] for m in data) / n
        e = sum(m["occasion"]["ecart_005"] for m in data) / n
        print(f"\noccasion (instrument) : {n} appels ; chance moyenne {a:.4f} -> {b:.4f} ; écart > 0,05 : {pct(e)}")

    # --- verdicts selon le contrat --------------------------------------------------------------------------------------
    def side(v, ci, thr):
        if ci[0] <= thr <= ci[1]:
            return "ambigu"
        return "au-dessus" if v >= thr else "en dessous"

    print("\nVerdicts (contrat DEC-207) :")
    a1, a2 = side(h1_lect, h1_lect_ci, 0.02), side(h1_pt, h1_pt_ci, 0.05)
    print(f"  H1 lecteurs basculés {pct(h1_lect)} contre 2 % : {a1} ; points déplacés {pct(h1_pt)} contre 5 % : {a2}")
    if "au-dessus" in (a1, a2):
        print("  -> H1 POSITIVE")
    elif "ambigu" in (a1, a2):
        print("  -> H1 AMBIGUË")
    else:
        print("  -> H1 NÉGATIVE")
    b1, b2 = side(share, (s_lo, s_hi), 0.05), side(med, (m_lo, m_hi), 0.2)
    print(f"  H2 sous-ensemble {pct(share)} contre 5 % : {b1} ; erreur médiane {med:+.3f} s contre 0,2 s : {b2}")
    if b1 == "au-dessus" and b2 == "au-dessus":
        print("  -> H2 POSITIVE")
    elif "en dessous" in (b1, b2):
        print("  -> H2 NÉGATIVE")
    else:
        print("  -> H2 AMBIGUË")


if __name__ == "__main__":
    main(sys.argv[1])
