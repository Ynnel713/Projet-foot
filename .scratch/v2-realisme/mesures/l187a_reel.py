r"""`L187a`, M3 : dans le vrai football, à distance égale, une passe est-elle moins réussie quand l'adversaire le plus proche se
rapproche vite ? 20 matchs SkillCorner (hors Git, `data/externe/skillcorner`), passes au pied d'un joueur de champ, positions et
vitesses à l'image du départ de la passe (différence sur 0,6 s). Longueur : du passeur au joueur visé au
départ (celle de la passe manque dans la source quand elle est ratée). Aucune donnée n'est recopiée dans les sorties : totaux seulement.
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l187a_reel.py [--processus 10]"""
import csv
import glob
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from types import SimpleNamespace

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from l187a_gene import RADIUS_M, equivalents  # noqa: E402  (importe `scripts.processus` en premier)

import numpy as np  # noqa: E402

from v2engine.geometry import Vec2  # noqa: E402

FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "data", "externe", "skillcorner")
HALF = 3  # images avant et après (10 par seconde)
LENGTHS = (0.0, 15.0, 30.0, 200.0)
MAX_MPS = 12.0  # au-delà : saut de suivi, passe écartée


def game(folder: str) -> tuple[list, dict]:
    name, counts = os.path.basename(folder), {"passes": 0, "sans suivi ou sans joueur visé": 0, "vitesse aberrante": 0}
    with open(os.path.join(folder, f"{name}_match.json"), encoding="utf-8") as f:
        teams = {p["id"]: p["team_id"] for p in json.load(f)["players"]}
    with open(os.path.join(folder, f"{name}_dynamic_events.csv"), encoding="utf-8") as f:
        passes = [r for r in csv.DictReader(f) if r["event_type"] == "player_possession" and r["end_type"] == "pass"
                  and r["pass_outcome"] in ("successful", "unsuccessful") and r["player_position"] != "GK" and r["is_header"] == "False"]
    wanted = {int(r["frame_end"]) + k for r in passes for k in (-HALF, 0, HALF)}
    frames = {}
    with open(os.path.join(folder, f"{name}_tracking_extrapolated.jsonl"), encoding="utf-8") as f:
        for line in f:
            number = int(line[10:line.index(",")])
            if number in wanted:
                frames[number] = {p["player_id"]: (p["x"], p["y"]) for p in json.loads(line)["player_data"]}
    rows = []
    for r in passes:
        counts["passes"] += 1
        t, me = int(r["frame_end"]), int(r["player_id"])
        before, now, after = (frames.get(t + k, {}) for k in (-HALF, 0, HALF))
        people = [i for i in now if i in before and i in after and i in teams]
        if me not in people or not r["player_targeted_x_pass"] or sum(teams[i] != teams[me] for i in people) < 9:
            counts["sans suivi ou sans joueur visé"] += 1
            continue
        state = {i: SimpleNamespace(position=Vec2(*now[i]), velocity=Vec2(*((b - a) / (0.2 * HALF) for a, b in zip(before[i], after[i]))))
                 for i in people if i == me or teams[i] != teams[me]}
        rivals = [s for i, s in state.items() if i != me]
        if any(s.velocity.length() > MAX_MPS for s in state.values()):
            counts["vitesse aberrante"] += 1
            continue
        near = min(rivals, key=lambda s: s.position.distance_to(state[me].position))
        rel, run = state[me].position - near.position, near.velocity - state[me].velocity
        d = rel.length()
        closing = (rel.x * run.x + rel.y * run.y) / d if d > 1e-6 else 0.0
        rows.append((int(name), d, closing, max(0.0, 1.0 - d / RADIUS_M), equivalents(state[me], rivals, ("référence 55",))[0],
                     Vec2(float(r["player_targeted_x_pass"]) - float(r["x_end"]), float(r["player_targeted_y_pass"]) - float(r["y_end"])).length(),
                     r["pass_outcome"] == "successful"))
    return rows, counts


def fit(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    beta = np.zeros(x.shape[1])
    for _ in range(25):
        p = 1.0 / (1.0 + np.exp(-x @ beta))
        beta += np.linalg.solve((x * (p * (1 - p))[:, None]).T @ x + 1e-6 * np.eye(len(beta)), x.T @ (y - p))
    return beta


def loss(x, y, beta) -> np.ndarray:
    p = np.clip(1.0 / (1.0 + np.exp(-x @ beta)), 1e-6, 1 - 1e-6)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def compare(rows: np.ndarray, ids: np.ndarray, step_m: float, lengths: np.ndarray) -> tuple[float, float, float, float]:
    """Écart de réussite (points) entre le tiers d'adversaires qui se rapprochent le plus vite et le plus lent, à distance (`step_m`)
    et longueur (`lengths`) égales, de 1 à 5 m ; intervalle à 95 % par tirage des matchs ; passes comparées."""
    starts = np.arange(1.0, 5.0, step_m)
    cells = np.zeros((len(ids), len(starts), len(lengths) - 1, 2, 2))
    for k, start in enumerate(starts):
        near = rows[(rows[:, 1] >= start) & (rows[:, 1] < start + step_m)]
        low, high = np.quantile(near[:, 2], (1 / 3, 2 / 3))
        for side, group in enumerate((near[near[:, 2] <= low], near[near[:, 2] >= high])):
            where = np.searchsorted(ids, group[:, 0]), np.searchsorted(lengths, group[:, 5], side="right") - 1
            np.add.at(cells[:, k, :, side, 0], where, 1.0)
            np.add.at(cells[:, k, :, side, 1], where, group[:, 6])

    def gap(total: np.ndarray) -> float:
        n = total[..., 0]
        weight = np.where((n > 0).all(-1), n.sum(-1), 0.0)  # case vide d'un côté : rien à comparer
        rate = total[..., 1] / np.maximum(n, 1)
        return 100.0 * float((weight * (rate[..., 1] - rate[..., 0])).sum() / weight.sum())
    rng, n = np.random.default_rng(1), cells.sum(0)[..., 0]
    drawn = [gap(cells[rng.integers(0, len(ids), len(ids))].sum(0)) for _ in range(4000)]
    return gap(cells.sum(0)), *np.quantile(drawn, (0.025, 0.975)), n[(n > 0).all(-1)].sum()


def main() -> None:
    folders = sorted(p for p in glob.glob(os.path.join(FOLDER, "*")) if os.path.isdir(p))
    with ProcessPoolExecutor(10) as pool:
        out = list(pool.map(game, folders))
    rows = np.array([r for part, _ in out for r in part], dtype=float)
    total = {k: sum(c[k] for _, c in out) for k in out[0][1]}
    print(f"{len(folders)} matchs, {total} ; gardées {len(rows)}, réussies {rows[:, 6].mean():.1%}")
    ids = np.unique(rows[:, 0])
    for k in range(1, 5):
        near = rows[(rows[:, 1] >= k) & (rows[:, 1] < k + 1)]
        low, high = np.quantile(near[:, 2], (1 / 3, 2 / 3))
        print(f"  adversaire à {k}-{k + 1} m : {len(near)} passes, réussite {near[:, 6].mean():.1%} ; tiers lent sous {low:+.1f} m/s, "
              f"rapide au-dessus de {high:+.1f} m/s : {near[near[:, 2] <= low][:, 6].mean():.1%} contre {near[near[:, 2] >= high][:, 6].mean():.1%}")
    # la méthode écrite au ticket d'abord ; la seconde est celle du premier passage (tranches trop larges, relevé par le contrôle
    # qualité), gardée pour comparaison
    for label, step_m, lengths in (("M3 (tranches de 0,5 m et de 5 m)", 0.5, np.append(np.arange(0.0, 60.0, 5.0), 200.0)),
                                   ("tranches de 1 m et 0-15-30 m et plus", 1.0, np.array(LENGTHS))):
        mean, low, high, kept = compare(rows, ids, step_m, lengths)
        word = "MÊME SENS, établi" if high < 0.0 else "SENS CONTRAIRE, établi" if low > 0.0 else "NON CONCLUANT"
        print(f"{label} : réussite quand l'adversaire se rapproche vite moins réussite quand il se rapproche lentement : {mean:+.1f} points "
              f"[{low:+.1f} ; {high:+.1f}], {kept:.0f} passes comparées : {word}")
    ones, length = np.ones(len(rows)), rows[:, 5] / 20.0
    gains = {}
    for label, column in (("distance", 3), ("temps d'arrivée", 4)):
        x, y = np.column_stack((ones, length, length ** 2, rows[:, column])), rows[:, 6]
        left_out = np.concatenate([loss(x[rows[:, 0] == i], y[rows[:, 0] == i], fit(x[rows[:, 0] != i], y[rows[:, 0] != i])) for i in ids])
        gains[label] = left_out
        print(f"  gêne lue par {label:16s} : coefficient {fit(x, y)[3]:+.2f}, erreur de prédiction hors match {left_out.mean():.5f}")
    d = np.array([(gains["temps d'arrivée"] - gains["distance"])[np.sort(rows[:, 0]) == i].sum() for i in ids]) / len(rows) * len(ids)
    print(f"  écart d'erreur (temps moins distance ; négatif : le temps prédit mieux) {d.mean():+.5f} ± {1.96 * d.std(ddof=1) / len(ids) ** 0.5:.5f}")


if __name__ == "__main__":
    main()
