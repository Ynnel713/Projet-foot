"""L193 : lecture des passes au sol touchées par l'adversaire (contrat de la fiche, écrit avant la série).

  python l193_analyse.py <moteur.json> [--bruit 0.5]   (réel : L193-reel.json, StatsBomb : l93b_statsbomb)"""
import json
import math
import os
import random
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

CLASSES = ("a devant le passeur", "b trajet < 1 m", "c trajet 1-2 m", "d trajet 2-4 m", "e dos du receveur", "f1 à 4-8 m", "f2 aucun à 8 m")
NEAR_M, NEAR_GAP_M, BEHIND_M, BOOT = 3.0, 1.5, 2.0, 2000


def classe(d, opp):
    """Classe exclusive de la passe, par priorité (a) à (f2)."""
    found = 6
    for along, gap in opp:
        gap = abs(gap)
        if 0.0 < along <= min(NEAR_M, d) and gap <= NEAR_GAP_M:
            return 0
        if 0.0 < along < d:
            k = 1 if gap < 1.0 else 2 if gap < 2.0 else 3 if gap < 4.0 else 5 if gap < 8.0 else 6
        else:
            k = 4 if along >= d and math.hypot(along - d, gap) < BEHIND_M else 6
        found = min(found, k)
    return found


def bruite(d, opp, sigma, rng):
    """Positions relevées avec un bruit gaussien d'écart-type `sigma` par axe (passeur, receveur, adversaires)."""
    g = lambda: rng.gauss(0.0, sigma)  # noqa: E731
    sx, sy, ex, ey = g(), g(), d + g(), g()
    n = math.hypot(ex - sx, ey - sy) or 1e-9
    ux, uy = (ex - sx) / n, (ey - sy) / n
    out = []
    for along, gap in opp:  # repère : écart = x·uy − y·ux, donc y = −écart
        x, y = along + g() - sx, -gap + g() - sy
        out.append((x * ux + y * uy, x * uy - y * ux))
    return n, out


def table(matches):
    """[(match) -> [[n, touchées] par classe]]"""
    out = [[[0, 0] for _ in CLASSES] for _ in matches]
    for row, m in zip(out, matches):
        for k, t in m:
            row[k][0] += 1
            row[k][1] += t
    return out


def somme(tab):
    return [[sum(m[c][0] for m in tab), sum(m[c][1] for m in tab)] for c in range(len(tab[0]))]


def kitagawa(e, r):
    """Écart total, effet des parts par classe, effet des taux par classe : la somme redonne l'écart."""
    ne, nr = sum(n for n, _ in e), sum(n for n, _ in r)
    parts, taux = [], []
    for (a, ta), (b, tb) in zip(e, r):
        wa, wb = a / ne, b / nr
        ra, rb = ta / a if a else (tb / b if b else 0.0), tb / b if b else (ta / a if a else 0.0)
        parts.append((wa - wb) * (ra + rb) / 2)
        taux.append((ra - rb) * (wa + wb) / 2)
    return sum(t for _, t in e) / ne - sum(t for _, t in r) / nr, parts, taux


def causes(e, r):
    total, parts, taux = kitagawa(e, r)
    return {"écart": total, "C1 lecture et portée": sum(taux[1:]), "C2 choix de passe": sum(parts),
            "C3 adversaire devant le passeur": taux[0]}


def boot(te, tr, stat, n=BOOT, seed=20261223):
    rng, vals = random.Random(seed), []
    for _ in range(n):
        vals.append(stat(somme(rng.choices(te, k=len(te))), somme(rng.choices(tr, k=len(tr)))))
    return {k: (sorted(v[k] for v in vals)[int(0.025 * n)], sorted(v[k] for v in vals)[int(0.975 * n) - 1])
            for k in vals[0]}


def taux_ic(pairs, n=BOOT, seed=20261223):
    """Taux et intervalle à 95 % ; `pairs` : (touchées, passes) par match."""
    rng, v = random.Random(seed), []
    for _ in range(n):
        pk = rng.choices(pairs, k=len(pairs))
        v.append(sum(a for a, _ in pk) / sum(b for _, b in pk))
    v.sort()
    return sum(a for a, _ in pairs) / sum(b for _, b in pairs), v[int(0.025 * n)], v[int(0.975 * n) - 1]


# --- sources : chaque passe devient (longueur, adversaires, touchée) ------------------------------------------------

def moteur(path):
    with open(path, encoding="utf-8") as f:
        res = json.load(f)
    return res, [[(p["d"], p["opp"], p["issue"] == "adversaire") for p in r["passes"] if not p["mains"]] for r in res]


def touche_reelle(p, seuil):
    """(gardée dans l'échantillon strict, touchée strict, gardée dans le large, touchée large) ; règles de la fiche."""
    sol = p["zmax"] is not None and p["zmax"] < seuil
    ratee, s = p["résultat"] == "unsuccessful", p["suite"]
    strict = bool(ratee and s and s[0] == "adverse" and s[1] in ("pass_interception", "recovery") and not s[2])
    contre = bool(ratee and ((s and s[0] == "même" and s[1] == "keep_possession")
                             or p["arrêt"] in ("throw_in_for", "corner_for")))
    monte = strict and not sol and s[3] < 1.0
    return sol, strict, sol or monte, strict or contre


def reel(seuil=1.0):
    with open(os.path.join(HERE, "L193-reel.json"), encoding="utf-8") as f:
        res = json.load(f)
    strict, large = [], []
    for r in res:
        a, b = [], []
        for p in r["passes"]:
            if p["tête"] or p["mains"]:
                continue
            g1, t1, g2, t2 = touche_reelle(p, seuil)
            if g1:
                a.append((p["d"], p["opp"], t1))
            if g2:
                b.append((p["d"], p["opp"], t2))
        strict.append(a)
        large.append(b)
    return strict, large


def statsbomb(mid):
    """Par variante, (touchées, passes) ; plus les premiers contacts adverses à moins de 3 m du passeur."""
    from l93b_statsbomb import ROOT, SKIP
    with open(ROOT / f"events/{mid}.json", encoding="utf-8") as f:
        ev = sorted(json.load(f), key=lambda e: e["index"])
    out = {k: [0, 0] for k in ("sol", "sol + mi-hauteur", "sol, réussies retirées", "sol, à moins de 3 m",
                              "sol + mi-hauteur, à moins de 3 m")}
    for i, e in enumerate(ev):
        if e["type"]["name"] != "Pass" or "type" in e["pass"] or e["pass"]["height"]["name"] == "High Pass" \
                or e["pass"].get("body_part", {}).get("name") in ("Head", "Keeper Arm"):
            continue
        sol = e["pass"]["height"]["name"] == "Ground Pass"
        nxt = next((x for x in ev[i + 1:i + 16] if x["type"]["name"] not in SKIP and x["period"] == e["period"]), None)
        t = near3 = False
        if nxt is not None and nxt["team"]["id"] != e["team"]["id"] \
                and nxt.get("position", {}).get("name") != "Goalkeeper":
            kind = nxt["type"]["name"]
            t = kind in ("Interception", "Block", "Ball Recovery", "Clearance") or (
                kind == "Pass" and nxt["pass"].get("type", {}).get("name") in ("Recovery", "Interception"))
            if t and "location" in nxt:
                dx = (120 - nxt["location"][0] - e["location"][0]) * 105 / 120
                dy = (80 - nxt["location"][1] - e["location"][1]) * 68 / 80
                near3 = math.hypot(dx, dy) < 3.0
        for k, on, hit in (("sol", sol, t), ("sol + mi-hauteur", True, t),
                           ("sol, réussies retirées", sol, t and "outcome" in e["pass"]),
                           ("sol, à moins de 3 m", sol, near3), ("sol + mi-hauteur, à moins de 3 m", True, near3)):
            if on:
                out[k][0] += hit
                out[k][1] += 1
    return out


def fusion(tab_r):
    """Classes à moins de 20 touches réelles fusionnées avec leur voisine (d'abord la suivante, sinon la précédente)."""
    groups = [[c] for c in range(len(CLASSES))]
    n = [t for _, t in somme(tab_r)]
    k = 0
    while k < len(groups):
        if sum(n[c] for c in groups[k]) < 20 and len(groups) > 1:
            j = k + 1 if k + 1 < len(groups) else k - 1
            lo, hi = min(j, k), max(j, k)
            groups[lo:hi + 1] = [groups[lo] + groups[hi]]
            k = 0
        else:
            k += 1
    return groups


def regroupe(tab, groups):
    return [[[sum(m[c][0] for c in g), sum(m[c][1] for c in g)] for g in groups] for m in tab]


def cas(args):
    """Un cas du verdict : partage, intervalles des points et des parts."""
    nom, path, variante, seuil, sigma, bande, echelle = args
    _, eng = moteur(path)
    r = reel(seuil)[variante]
    keep = lambda d: bande is None or bande[0] <= d < bande[1]  # noqa: E731
    rng = random.Random(20261223)
    te = []
    for m in eng:
        row = []
        for d, opp, t in m:
            if keep(d):
                row.append((classe(*(bruite(d, opp, sigma, rng) if sigma else (d, opp))), t))
        te.append(row)
    te = table(te)
    tr = table([[(classe(d, opp), t) for d, opp, t in m if keep(d)] for m in r])
    groups = fusion(tr)
    te, tr = regroupe(te, groups), regroupe(tr, groups)
    if echelle:  # taux réels multipliés par un même facteur : T réel = T StatsBomb
        s = somme(tr)
        f = echelle * sum(n for n, _ in s) / sum(t for _, t in s)
        tr = [[[n, t * f] for n, t in m] for m in tr]

    def stat(e, q):
        c = causes(e, q)
        return {**c, **{f"part {k}": v / c["écart"] if abs(c["écart"]) > 1e-9 else 0.0
                        for k, v in c.items() if k != "écart"}}
    e, q = somme(te), somme(tr)
    point, ic = stat(e, q), boot(te, tr, stat, 1000)
    lines = [f"\n=== {nom} : moteur {sum(t for _, t in e) / sum(n for n, _ in e):.4f} sur {sum(n for n, _ in e)}, réel "
             f"{sum(t for _, t in q) / sum(n for n, _ in q):.4f} sur {sum(n for n, _ in q)} ==="]
    _, parts, taux = kitagawa(e, q)
    for g, a, b, p, t in zip(groups, e, q, parts, taux):
        lines.append(f"  {' + '.join(CLASSES[c] for c in g):34} part {a[0] / sum(n for n, _ in e):.3f} / "
                     f"{b[0] / sum(n for n, _ in q):.3f}  taux {a[1] / max(1, a[0]):.3f} / {b[1] / max(1, b[0]):.3f}"
                     f"  effet part {100 * p:+.2f} pt, taux {100 * t:+.2f} pt")
    lines.append(f"  écart {100 * point['écart']:+.2f} pt [{100 * ic['écart'][0]:+.2f} ; {100 * ic['écart'][1]:+.2f}] ; "
                 f"somme exacte : {abs(sum(parts) + sum(taux) - point['écart']) < 1e-9}")
    for k in ("C1 lecture et portée", "C2 choix de passe", "C3 adversaire devant le passeur"):
        s = ic["part " + k]
        lines.append(f"  {k:32} {100 * point[k]:+.2f} pt [{100 * ic[k][0]:+.2f} ; {100 * ic[k][1]:+.2f}] ; part de l'excès "
                     f"{point['part ' + k]:+.2f} [{s[0]:+.2f} ; {s[1]:+.2f}]")
    return "\n".join(lines)


def main(path):
    from concurrent.futures import ProcessPoolExecutor
    from l93b_statsbomb import ids
    res, eng = moteur(path)
    pm = [(sum(t for *_, t in m), len(m)) for m in eng]
    issues = Counter(p["issue"] for r in res for p in r["passes"] if not p["mains"])
    n = sum(issues.values())
    print(f"moteur : {len(res)} matchs, {n / len(res):.1f} passes par match ; premier contact "
          + ", ".join(f"{k} {v / n:.4f}" for k, v in issues.most_common()))
    te = taux_ic(pm)
    print(f"T moteur {te[0]:.4f} [{te[1]:.4f} ; {te[2]:.4f}]")
    m3 = taux_ic([(sum(p["issue"] == "adversaire" and p["contact_m"] < 3.0 for p in r["passes"] if not p["mains"]), b)
                  for r, (_, b) in zip(res, pm)])
    with ProcessPoolExecutor(8) as pool:
        sb = list(pool.map(statsbomb, ids()))
        ref = None
        for k in sb[0]:
            pr = [tuple(m[k]) for m in sb]
            t = taux_ic(pr)
            ref = ref or t[0]
            base = pm
            if k.endswith("à moins de 3 m"):
                print(f"contre-épreuve ({k}), contact à moins de 3 m du passeur : moteur {m3[0]:.4f} [{m3[1]:.4f} ; {m3[2]:.4f}], "
                      f"StatsBomb {t[0]:.4f} [{t[1]:.4f} ; {t[2]:.4f}]")
                continue
            rng, v = random.Random(7), []
            for _ in range(BOOT):
                a, b = rng.choices(base, k=len(base)), rng.choices(pr, k=len(pr))
                v.append(sum(x for x, _ in a) / sum(y for _, y in a) - sum(x for x, _ in b) / sum(y for _, y in b))
            v.sort()
            print(f"StatsBomb, {k} : {t[0]:.4f} [{t[1]:.4f} ; {t[2]:.4f}] ; E_SB {100 * (te[0] - t[0]):+.2f} pt "
                  f"[{100 * v[50]:+.2f} ; {100 * v[1949]:+.2f}] (seuil {5 * ref:+.2f} pt)")
        for s in (1.0, 2.0):
            for nom, r in zip(("strict", "large"), reel(s)):
                t = taux_ic([(sum(x for *_, x in m), len(m)) for m in r])
                print(f"SkillCorner, sol sous {s:.0f} m, {nom} : {t[0]:.4f} [{t[1]:.4f} ; {t[2]:.4f}]")
        jobs = [("1. strict", path, 0, 1.0, 0, None, None), ("2. large", path, 1, 1.0, 0, None, None),
                ("3. strict à l'échelle de StatsBomb", path, 0, 1.0, 0, None, ref),
                ("4a. strict, bruit 0,5 m", path, 0, 1.0, 0.5, None, None),
                ("4b. strict, bruit 1 m", path, 0, 1.0, 1.0, None, None),
                ("sensibilité : sol sous 2 m, strict", path, 0, 2.0, 0, None, None),
                ("longueur < 10 m, strict", path, 0, 1.0, 0, (0, 10), None),
                ("longueur 10-25 m, strict", path, 0, 1.0, 0, (10, 25), None),
                ("longueur > 25 m, strict", path, 0, 1.0, 0, (25, 999), None)]
        for text in pool.map(cas, jobs):
            print(text)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1])
