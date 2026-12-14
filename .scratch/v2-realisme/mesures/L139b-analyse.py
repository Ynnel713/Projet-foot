r"""Ticket L139b : lecture de `L139b-sonde-100.json` contre les critères déclarés avant la série (ticket, section
« Mesure »). Utilisation : `.venv\Scripts\python.exe .scratch\v2-realisme\mesures\L139b-analyse.py fichier.json`."""
import json
import sys
from collections import Counter


def ranks(values):
    order = sorted(range(len(values)), key=lambda k: values[k])
    out = [0.0] * len(values)
    k = 0
    while k < len(order):
        j = k
        while j + 1 < len(order) and values[order[j + 1]] == values[order[k]]:
            j += 1
        for m in range(k, j + 1):
            out[order[m]] = (k + j) / 2.0
        k = j + 1
    return out


def spearman(a, b):
    ra, rb = ranks(a), ranks(b)
    n = len(a)
    ma, mb = sum(ra) / n, sum(rb) / n
    cov = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    va = sum((x - ma) ** 2 for x in ra) ** 0.5
    vb = sum((y - mb) ** 2 for y in rb) ** 0.5
    return cov / (va * vb)


def by_third(rows, key):
    rows = sorted(rows, key=lambda r: r[key])
    n = len(rows)
    out = []
    for t in range(3):
        part = rows[t * n // 3:(t + 1) * n // 3]
        c = Counter(r["issue"] for r in part)
        out.append((part[0][key], part[-1][key], len(part), c["capté"] / len(part), c["repoussé"] / len(part),
                    c["claqué"] / len(part)))
    return out


def main(path):
    data = json.load(open(path, encoding="utf-8"))
    saves = [s for s in data["saves"] if s["psxg"] is not None]
    shots = data["shots"]
    print(f"arrêts relevés {len(data['saves'])} (avec xG après frappe : {len(saves)}) ; tirs relevés {len(shots)}")

    rho = spearman([s["chance"] for s in saves], [s["psxg"] for s in saves])
    print(f"\nK1 : Spearman(chance du 28a, xG après frappe) sur les arrêts = {rho:.3f} -> "
          f"{'tenu' if rho >= 0.5 else 'manqué'} (seuil 0,5)")
    for key, label in (("chance", "chance du 28a (lue par l'issue)"), ("psxg", "xG après frappe")):
        print(f"  issue par tiers de {label} :")
        for lo, hi, n, held, parried, tipped in by_third(saves, key):
            print(f"    [{lo:.3f} ; {hi:.3f}] n={n} capté {held:.1%} repoussé {parried:.1%} claqué {tipped:.1%}")
    m_ch = sum(s["chance"] for s in saves) / len(saves)
    m_ps = sum(s["psxg"] for s in saves) / len(saves)
    print(f"  moyennes : chance du 28a {m_ch:.3f} ; xG après frappe {m_ps:.3f}")

    rated = [s for s in shots if "ecc40" in s]
    s25, s40, s99 = (sum(s[f"ecc{n}"] for s in rated) for n in (25, 40, 99))
    ratios = [(s["ecc99"] - s["ecc25"]) / s["ecc40"] for s in rated if s["ecc40"] > 0.0]
    mean_ratio = sum(ratios) / len(ratios)
    pooled = (s99 - s25) / s40
    moved = sum(1 for s in rated if abs(s["ecc99"] - s["ecc25"]) > 1e-12)
    print(f"\nK2 : Eccentricity 99 contre 25, chance de but rapportée à la référence 40, {len(rated)} tirs "
          f"({moved} où elle change quelque chose)")
    print(f"  moyenne des écarts relatifs par tir = {mean_ratio:+.2%} ; écart relatif des sommes = {pooled:+.2%} -> "
          f"{'tenu' if abs(mean_ratio) <= 0.02 and abs(pooled) <= 0.02 else 'manqué'} (seuil 2 %)")
    print(f"  chance moyenne : 25 -> {s25 / len(rated):.4f} ; 40 -> {s40 / len(rated):.4f} ; 99 -> {s99 / len(rated):.4f}")
    if moved:
        sub = [s for s in rated if abs(s["ecc99"] - s["ecc25"]) > 1e-12]
        print(f"  sur les seuls tirs concernés : 25 -> {sum(s['ecc25'] for s in sub) / len(sub):.4f} ; "
              f"99 -> {sum(s['ecc99'] for s in sub) / len(sub):.4f}")

    judged = [s for s in shots if "face" in s]
    face = [s for s in judged if s["face"]]
    print(f"\nT1 : tirs jugés en face-à-face : {len(face)} sur {len(judged)} tirs jugés ({len(face) / len(judged):.1%})")
    face_rated = [s for s in face if "oo25" in s]
    if face_rated:
        o25 = sum(s["oo25"] for s in face_rated) / len(face_rated)
        o90 = sum(s["oo90"] for s in face_rated) / len(face_rated)
        print(f"  chance de but moyenne sur ces tirs : One on Ones 25 -> {o25:.4f} ; 90 -> {o90:.4f} "
              f"(écart relatif {(o90 - o25) / o25:+.1%})")
        dist = sorted(((s["x"] - (105.0 if s["x"] > 52.5 else 0.0)) ** 2 + (s["y"] - 34.0) ** 2) ** 0.5 for s in face)
        print(f"  distance au but de ces tirs : médiane {dist[len(dist) // 2]:.1f} m ; "
              f"quartiles {dist[len(dist) // 4]:.1f} / {dist[3 * len(dist) // 4]:.1f} m")


if __name__ == "__main__":
    main(sys.argv[1])
