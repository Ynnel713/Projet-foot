"""Ligne défensive réelle selon la distance du défenseur le plus proche du porteur (ticket v2-realisme/L207) : 20 vrais matchs (SkillCorner), aucun match joué.
Toutes les 0,5 s d'une possession. Hauteur : médiane des quatre joueurs de champ les plus proches de leur but ; mouvement : ce qu'elle fait dans la seconde
suivante. Effets à distance de ballon égale (tranches de 5 m) et à match égal, contre un porteur libre (9 m ou plus) ; matchs entiers rééchantillonnés.
Association, pas cause."""
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from scripts import sonde_espace_receveur as se
from scripts import suivi_reel as sr

BORNES = (0.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 7.0, 9.0, 99.0)


def ligne(men, team):
    own = sorted(m.x if team == "home" else 105.0 - m.x for m in men.values() if m.team == team and not m.keeper)
    return statistics.median(own[:4])


def releve(match_id):
    frames = {f.number: {p.id: se.Man(p.team, p.x, p.y, p.role == "GK", p.detected) for p in f.players} for f in sr.read_skillcorner(match_id)}
    rows = []
    for a in se.possessions(match_id):
        who = a["player_id"]
        if se.after_stoppage(a):
            continue
        for n in range(int(a["frame_start"]), int(a["frame_end"]) + 1, 5):
            men, later = frames.get(n, {}), frames.get(n + 10, {})
            if who not in men or men[who].keeper or not later:
                continue
            me = men[who]
            foes, foe = se.rivals(men, me.team), "away" if me.team == "home" else "home"
            if len(foes) < 8 or len(se.rivals(later, me.team)) < 8:
                continue
            ball = me.x if foe == "home" else 105.0 - me.x
            rows.append((ball, min(se.gap(me, f) for f in foes.values()), ligne(men, foe), ligne(later, foe) - ligne(men, foe)))
    return np.array(rows, float)


def effets(games, column):
    """Coefficients des tranches de distance (référence : la dernière), avec tranches de ballon et match."""
    blocks, y = [], []
    for g, rows in enumerate(games):
        keep = rows[(rows[:, 0] >= 25) & (rows[:, 0] < 75)]
        x = np.zeros((len(keep), 8 + 10 + len(games)))
        near = np.digitize(keep[:, 1], BORNES[1:-1])
        x[np.arange(len(keep))[near < 8], near[near < 8]] = 1.0
        x[np.arange(len(keep)), 8 + ((keep[:, 0] - 25) // 5).astype(int)] = 1.0
        x[:, 18 + g] = 1.0
        blocks.append(x), y.append(keep[:, column])
    x, y = np.vstack(blocks), np.concatenate(y)
    return np.linalg.lstsq(x.T @ x + 1e-9 * np.eye(x.shape[1]), x.T @ y, rcond=None)[0][:8]


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool:
        games = list(pool.map(releve, sr.skillcorner_ids()))
    every = np.vstack(games)
    print(f"{len(games)} matchs, {len(every)} instants, ballon à 25-75 m du but défendu")
    rng, picks = np.random.default_rng(207), []
    for column, title in ((2, "hauteur de la ligne (m), contre un porteur libre"), (3, "mouvement de la ligne dans la seconde (m, + : elle monte)")):
        point = effets(games, column)
        draws = np.array([effets([games[k] for k in rng.integers(0, len(games), len(games))], column) for _ in range(300)])
        low, high = np.percentile(draws, (2.5, 97.5), axis=0)
        print(title)
        for k in range(8):
            n = int(((every[:, 1] >= BORNES[k]) & (every[:, 1] < BORNES[k + 1])).sum())
            print(f"  défenseur à {BORNES[k]:.1f}-{BORNES[k + 1]:.1f} m : {point[k]:+.2f} [{low[k]:+.2f} ; {high[k]:+.2f}]   ({n} instants)")
