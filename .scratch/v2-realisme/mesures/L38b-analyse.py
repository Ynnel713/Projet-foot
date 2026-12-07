r"""Analyse de la sonde du lot L38b (hors moteur). Perdue : définition de l'indicateur (18g, 18h), lue par la sonde.

`ajuster SONDE [c...]` : pour chaque part de rattrapage c (zone du receveur 1 m + c m par seconde de trajet), remesure
(méthode du 18j et du 47) la table de coupe près du passeur et sur le trajet (passes au sol dans la zone : part des cas où
l'adversaire de la tranche est le premier au contact), la coupe imprévue et la part non perdue d'une passe hors zone,
puis l'erreur quadratique de la prévision ; détaille le c retenu (le meilleur), écrit `L38b-parametres.json`.
`controler SONDE [PARAMS]` : calibration sur 7 tranches de chance (prévision hors ligne avec PARAMS, et chance du code
relevée par la sonde), intervalle de confiance à 95 % (Wilson) de la part non perdue ; détail par famille de passe.

Utilisation : `.venv\Scripts\python.exe .scratch\v2-realisme\mesures\L38b-analyse.py ajuster sonde.json`."""
import json
import math
import sys
from collections import defaultdict

NEAR_PASSER_M = 3.0
NEAR = [0.5, 1.0, 1.5, 2.0, 6.0]
PATH = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]
REC = [1.0, 2.0]  # tranche « près du receveur » essayée : adversaire au-delà du receveur (avancée >= longueur)
CUR = {"c": 0.8, "near": dict(zip(NEAR, (0.72, 0.23, 0.07, 0.03, 0.005))),
       "path": dict(zip(PATH, (0.43, 0.25, 0.12, 0.07, 0.03, 0.02))), "rec": {1.0: 0.0, 2.0: 0.0}, "unf": 0.01,
       "miss": {"10": 0.85, "inf": 0.69}, "miss_key": "longueur"}
BINS7 = (0.0, 0.5, 0.7, 0.8, 0.85, 0.9, 0.95)
LONG_PASS_M = 25.0


def load(path):
    return [r for r in json.load(open(path, encoding="utf-8")) if r["lost"] is not None]


def band(o, d):
    if 0.0 < o["along"] < d:
        limits, name = (NEAR, "near") if o["along"] <= NEAR_PASSER_M else (PATH, "path")
        lim = next((x for x in limits if o["gap"] < x), None)
        return None if lim is None else (name, lim)
    if o["along"] >= d:
        lim = next((x for x in REC if o["rec"] < x), None)
        return None if lim is None else ("rec", lim)
    return None


def zone(r, c):
    return 1.0 + c * r["t"]


def inside(r, c):
    w = zone(r, c)
    return abs(r["lat"]) < w and abs(r["lon"]) < w


def accuracy(r, c):
    w = zone(r, c) / max(1e-6, r["d"])
    return math.erf(w / (math.sqrt(2.0) * r["sd"])) * math.erf(w / (math.sqrt(2.0) * r["sl"]))


MISS_KEYS = {
    # part non perdue d'une passe hors zone, selon la longueur (code actuel)
    "longueur": (lambda r, c: r["d"], ((10.0, "10"), (math.inf, "inf"))),
    # selon l'écart type en travers attendu, en m (sd x d) rapporté à la zone : taille typique du raté
    "écart attendu": (lambda r, c: r["sd"] * r["d"] / zone(r, c), ((0.5, "0.5"), (1.0, "1"), (math.inf, "inf"))),
}


def miss_band(r, c, key):
    f, bands = MISS_KEYS[key]
    v = f(r, c)
    return next(name for lim, name in bands if v < lim)


def keep(r, P):
    """Produit des (1 - coupe) ; avec `shadow` < 1, le k-ième adversaire (par coupe décroissante) pèse shadow**k."""
    cuts = sorted((P[b[0]].get(b[1], 0.0) for b in (band(o, r["d"]) for o in r["opp"]) if b), reverse=True)
    shadow = P.get("shadow", 1.0)
    return math.prod((1.0 - x) ** (shadow ** k) for k, x in enumerate(cuts))


def predict(r, P):
    c = P["c"]
    acc = accuracy(r, c)
    miss = P["miss"][miss_band(r, c, P["miss_key"])]
    if r["lofted"]:
        return acc + (1.0 - acc) * miss
    return keep(r, P) * (acc * (1.0 - P["unf"]) + (1.0 - acc) * miss)


def fit(R, c, miss_key, with_rec):
    n, hit = defaultdict(int), defaultdict(int)
    ground = [r for r in R if not r["lofted"]]
    for r in ground:
        if not inside(r, c):
            continue
        for o in r["opp"]:
            b = band(o, r["d"])
            if b:
                n[b] += 1
                hit[b] += r["first"] == o["n"]
    P = {"c": c, "miss_key": miss_key,
         "near": {x: hit[("near", x)] / max(1, n[("near", x)]) for x in NEAR},
         "path": {x: hit[("path", x)] / max(1, n[("path", x)]) for x in PATH},
         "rec": {x: (hit[("rec", x)] / max(1, n[("rec", x)]) if with_rec else 0.0) for x in REC}, "n": dict(n)}
    acc = [r for r in ground if inside(r, c)]
    P["unf"] = 1.0 - sum(not r["lost"] for r in acc) / sum(keep(r, P) for r in acc)
    P["miss"] = {}
    for _, name in MISS_KEYS[miss_key][1]:
        S = [r for r in ground if not inside(r, c) and miss_band(r, c, miss_key) == name]
        P["miss"][name] = min(1.0, sum(not r["lost"] for r in S) / max(1e-9, sum(keep(r, P) for r in S)))
    return P


def brier(R, P):  # passes au sol : la retombée disputée d'un ballon en l'air n'entre pas dans la chance (LONG_BALL_WON)
    G = [r for r in R if not r["lofted"]]
    return sum((predict(r, P) - (not r["lost"])) ** 2 for r in G) / len(G)


def wilson(k, n, z=1.96):
    if n == 0:
        return 0.0, 1.0
    p = k / n
    den = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return mid - half, mid + half


def calibration(R, pred, label):
    print(f"  {label}")
    out = 0
    for lo, hi in zip(BINS7, BINS7[1:] + (1.01,)):
        S = [r for r in R if lo <= pred(r) < hi]
        if not S:
            continue
        p = sum(map(pred, S)) / len(S)
        k = sum(not r["lost"] for r in S)
        a, b = wilson(k, len(S))
        ok = a <= p <= b
        out += not ok
        print(f"    [{lo:.2f} ; {min(hi, 1):.2f}[  n {len(S):6d}  évaluée {p:.3f}  non perdue {k / len(S):.3f} "
              f"[{a:.3f} ; {b:.3f}]  écart {100 * (p - k / len(S)):+.1f}  {'ok' if ok else 'HORS'}")
    p = sum(map(pred, R)) / len(R)
    o = sum(not r["lost"] for r in R) / len(R)
    print(f"    toutes  n {len(R)}  évaluée {p:.3f}  non perdue {o:.3f}  écart {100 * (p - o):+.2f} ; tranches hors IC : {out}")
    return out


FAMILIES = (("au sol", lambda r: not r["lofted"]), ("en l'air (gardien, centres)", lambda r: r["lofted"]),
            ("longs ballons du gardien", lambda r: r["lofted"] and r["gk"] and not r["cross"]),
            ("centres", lambda r: r["cross"]),
            (f"longues au sol (> {LONG_PASS_M:g} m)", lambda r: not r["lofted"] and r["d"] > LONG_PASS_M),
            ("toutes longues (> 25 m)", lambda r: r["d"] > LONG_PASS_M),
            ("de première", lambda r: r["one_touch"]), ("talonnades", lambda r: r["backheel"]),
            ("receveur marqué (< 2 m)", lambda r: any(o["rec"] < 2.0 for o in r["opp"])),
            ("courtes (< 10 m)", lambda r: r["d"] < 10.0), ("10 à 25 m", lambda r: 10.0 <= r["d"] <= LONG_PASS_M))


def families(R, preds):
    for name, sel in FAMILIES:
        S = [r for r in R if sel(r)]
        if not S:
            continue
        o = sum(not r["lost"] for r in S) / len(S)
        line = "  ".join(f"{label} {sum(map(f, S)) / len(S):.3f}" for label, f in preds)
        print(f"    {name:<32} n {len(S):6d}  non perdue {o:.3f}  reçue {sum(r['received'] for r in S) / len(S):.3f}  {line}")


def ajuster(path, cs):
    R = load(path)
    print(f"{len(R)} passes résolues ({sum(r['lofted'] for r in R)} en l'air) ; non perdues "
          f"{sum(not r['lost'] for r in R) / len(R):.4f} ; chance du code {sum(r['chance'] for r in R) / len(R):.4f}")
    calibration(R, lambda r: r["chance"], "chance du code (avant)")
    calibration(R, lambda r: predict(r, CUR), "prévision hors ligne, constantes actuelles (contrôle de la sonde)")
    print("\nPart non perdue des passes hors zone (c = 0,8), selon l'écart tiré au-delà de la zone et la longueur :")
    out = [r for r in R if not inside(r, 0.8) and not r["lofted"]]
    for lo, hi in ((0, 0.5), (0.5, 1), (1, 2), (2, 4), (4, 99)):
        cells = []
        for dlo, dhi in ((0, 10), (10, 25), (25, 200)):
            S = [r for r in out if lo <= max(abs(r["lat"]), abs(r["lon"])) - zone(r, 0.8) < hi and dlo <= r["d"] < dhi]
            cells.append(f"[{dlo};{dhi}[ m {sum(not r['lost'] for r in S) / max(1, len(S)):.3f} / "
                         f"{sum(keep(r, CUR) for r in S) / max(1, len(S)):.3f} (n={len(S)})")
        print(f"  au-delà [{lo};{hi}[ m : non perdue / sans coupe de table : " + " | ".join(cells))
    print("\nAjustement : c, clé de la part hors zone, tranche près du receveur -> erreur quadratique (Brier)")
    best = None
    for c in cs:
        for key in MISS_KEYS:
            for with_rec in (False, True):
                P = fit(R, c, key, with_rec)
                b = brier(R, P)
                print(f"  c {c:.1f}  {key:<14} receveur {'oui' if with_rec else 'non'}  Brier {b:.5f}")
                if best is None or b < best[0] - 1e-7:
                    best = (b, P)
    P = best[1]
    print(f"\nRetenu (Brier minimal) : c {P['c']}, clé {P['miss_key']}, receveur {any(P['rec'].values())}")
    print("  près du passeur :", {k: f"{v:.3f} (n {P['n'].get(('near', k), 0)})" for k, v in P["near"].items()})
    print("  sur le trajet   :", {k: f"{v:.3f} (n {P['n'].get(('path', k), 0)})" for k, v in P["path"].items()})
    print("  près du receveur :", {k: f"{v:.3f} (n {P['n'].get(('rec', k), 0)})" for k, v in P["rec"].items()})
    print(f"  coupe imprévue {P['unf']:.4f} ; hors zone non perdue {P['miss']}")
    calibration(R, lambda r: predict(r, P), "prévision ajustée (ajustement)")
    families(R, (("code", lambda r: r["chance"]), ("ajustée", lambda r: predict(r, P))))
    P.pop("n")
    with open(path.replace(".json", "") + "-parametres.json", "w", encoding="utf-8") as f:
        json.dump({k: ({str(a): b for a, b in v.items()} if isinstance(v, dict) else v) for k, v in P.items()}, f,
                  indent=1)


def _params(path):
    raw = json.load(open(path, encoding="utf-8"))
    P = {k: ({float(a): b for a, b in v.items()} if isinstance(v, dict) and k != "miss" else v) for k, v in raw.items()}
    return P


def controler(path, params):
    R = load(path)
    print(f"{len(R)} passes résolues ; non perdues {sum(not r['lost'] for r in R) / len(R):.4f}")
    preds = [("code", lambda r: r["chance"])]
    calibration(R, lambda r: r["chance"], "chance du code, toutes les passes")
    calibration([r for r in R if not r["lofted"]], lambda r: r["chance"], "chance du code, passes au sol")
    if params:
        P = _params(params)
        calibration(R, lambda r: predict(r, P), f"prévision hors ligne ({params})")
        preds.append(("hors ligne", lambda r: predict(r, P)))
    families(R, preds)


if __name__ == "__main__":
    if sys.argv[1] == "ajuster":
        ajuster(sys.argv[2], [float(x) for x in sys.argv[3:]] or [0.4, 0.6, 0.8, 1.0, 1.2])
    else:
        controler(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
