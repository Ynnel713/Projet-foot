r"""Lot L38b (hors moteur) : ajustement des tables de la chance évaluée par maximum de vraisemblance, sur la forme du code
(produit des (1 - coupe) des adversaires par tranche x [précise x (1 - coupe imprévue) + imprécise x part non perdue]),
passes au sol de la sonde. La méthode du 18j (part des cas où l'adversaire de la tranche touche le premier) suppose les
adversaires indépendants ; la sonde montre une prévision trop basse avec 3 adversaires ou plus et trop haute avec un
seul : la vraisemblance règle les tranches sur l'issue de la passe elle-même. Tranches de la sonde (`L38b-analyse.py`).

Utilisation : `.venv\Scripts\python.exe .scratch\v2-realisme\mesures\L38b-mv.py sonde.json [c] [sortie.json]`."""
import json
import math
import sys

import numpy as np

sys.argv += [] if len(sys.argv) > 2 else ["0.8"]
SRC = open(".scratch/v2-realisme/mesures/L38b-analyse.py", encoding="utf-8").read().split("if __name__")[0]
exec(SRC)

c = float(sys.argv[2]) if len(sys.argv) > 2 else 0.8
SHADOW = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0  # poids du k-ième adversaire (par coupe décroissante) : SHADOW**k
ORDER = {("near", x): v for x, v in zip(NEAR, (0.755, 0.231, 0.073, 0.026, 0.0035))}  # rang : coupe du premier ajustement
ORDER.update({("path", x): v for x, v in zip(PATH, (0.404, 0.273, 0.148, 0.082, 0.055, 0.035))})
ORDER.update({("rec", x): v for x, v in zip(REC, (0.044, 0.029))})
R = [r for r in load(sys.argv[1]) if not r["lofted"]]
KEYS = [("near", x) for x in NEAR] + [("path", x) for x in PATH] + [("rec", x) for x in REC]
index = {k: i for i, k in enumerate(KEYS)}
N = np.zeros((len(R), len(KEYS)))
A = np.zeros(len(R))
LONG = np.zeros(len(R))
Y = np.zeros(len(R))
for j, r in enumerate(R):
    found = sorted((b for b in (band(o, r["d"]) for o in r["opp"]) if b), key=lambda b: -ORDER[b])
    for rank, b in enumerate(found):
        N[j, index[b]] += SHADOW ** rank
    A[j] = accuracy(r, c)
    LONG[j] = r["d"] >= 10.0
    Y[j] = not r["lost"]


def unpack(theta):
    s = 1.0 / (1.0 + np.exp(-theta))
    return s[:len(KEYS)], s[len(KEYS)], s[len(KEYS) + 1], s[len(KEYS) + 2]


def model(theta):
    cut, unf, m_short, m_long = unpack(theta)
    K = np.exp(N @ np.log1p(-cut))
    M = np.where(LONG > 0, m_long, m_short)
    B = A * (1.0 - unf) + (1.0 - A) * M
    return K, B, M, cut, unf, m_short, m_long


def loss_grad(theta):
    K, B, M, cut, unf, m_short, m_long = model(theta)
    p = np.clip(K * B, 1e-9, 1 - 1e-9)
    loss = -np.mean(Y * np.log(p) + (1 - Y) * np.log(1 - p))
    dp = (-(Y / p) + (1 - Y) / (1 - p)) / len(Y)
    g = np.zeros_like(theta)
    # d p / d cut_b = p * N_b * (-1 / (1 - cut_b)) ; d cut / d theta = cut (1 - cut)
    g[:len(KEYS)] = (dp * p) @ N * (-1.0 / (1.0 - cut)) * cut * (1 - cut)
    g[len(KEYS)] = np.sum(dp * K * (-A)) * unf * (1 - unf)
    g[len(KEYS) + 1] = np.sum(dp * K * (1 - A) * (LONG == 0)) * m_short * (1 - m_short)
    g[len(KEYS) + 2] = np.sum(dp * K * (1 - A) * (LONG > 0)) * m_long * (1 - m_long)
    return loss, g


start = [0.72, 0.23, 0.07, 0.03, 0.005, 0.43, 0.25, 0.12, 0.07, 0.03, 0.02, 0.02, 0.01, 0.01, 0.85, 0.69]
theta = np.log(np.array(start) / (1 - np.array(start)))
m, v = np.zeros_like(theta), np.zeros_like(theta)
for step in range(1, 6001):  # Adam
    loss, g = loss_grad(theta)
    m = 0.9 * m + 0.1 * g
    v = 0.999 * v + 0.001 * g * g
    theta -= 0.02 * (m / (1 - 0.9 ** step)) / (np.sqrt(v / (1 - 0.999 ** step)) + 1e-12)
    if step % 2000 == 0:
        print(f"pas {step} : log-perte {loss:.6f}")
cut, unf, m_short, m_long = unpack(theta)
P = {"c": c, "shadow": SHADOW, "miss_key": "longueur", "near": {x: float(cut[index[("near", x)]]) for x in NEAR},
     "path": {x: float(cut[index[("path", x)]]) for x in PATH}, "rec": {x: float(cut[index[("rec", x)]]) for x in REC},
     "unf": float(unf), "miss": {"10": float(m_short), "inf": float(m_long)}}
print("près du passeur", {k: round(v, 4) for k, v in P["near"].items()})
print("sur le trajet  ", {k: round(v, 4) for k, v in P["path"].items()})
print("près du receveur", {k: round(v, 4) for k, v in P["rec"].items()})
print(f"coupe imprévue {unf:.4f} ; hors zone non perdue < 10 m {m_short:.4f}, au-delà {m_long:.4f}")
calibration(R, lambda r: predict(r, P), "maximum de vraisemblance, passes au sol (ajustement)")
counts = (N * (np.array([P[k[0]][k[1]] for k in KEYS]) > 0.01)).sum(axis=1)
pred = np.array([predict(r, P) for r in R])
for k in range(5):
    sel = np.minimum(counts, 4) == k
    print(f"  {k}{'+' if k == 4 else ''} adversaire(s) coupant à plus de 1 % : n {sel.sum():6d}  évaluée {pred[sel].mean():.4f}  "
          f"non perdue {Y[sel].mean():.4f}")
if len(sys.argv) > 3:
    with open(sys.argv[3], "w", encoding="utf-8") as f:
        json.dump({k: ({str(a): b for a, b in v.items()} if isinstance(v, dict) else v) for k, v in P.items()}, f, indent=1)
