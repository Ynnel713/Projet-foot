"""L201 : sorties par la ligne de but de gauche (x = 0) jugées à l'autre bout du terrain par un arrondi du point de sortie.
Lancé depuis le dossier du moteur : python l201_arrondi.py DEBUT N. Le jeu est inchangé (relais qui compte)."""
import os
import random
import sys

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src")]
import scripts.processus  # noqa: E402,F401
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from v2engine import match  # noqa: E402


def one(i: int) -> tuple[int, int]:
    real, count = match.award, [0, 0]

    def relay(line, point, *args, **kwargs):
        if line == "but":
            count[0] += 1
            count[1] += 0.0 < point.x < 1e-6
        return real(line, point, *args, **kwargs)
    match.award = relay
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    random.seed(20260923 + i)
    try:
        match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=90.0)
    finally:
        match.award = real
    return count[0], count[1]


if __name__ == "__main__":
    start, n = int(sys.argv[1]), int(sys.argv[2])
    with ProcessPoolExecutor(18) as pool:
        got = list(pool.map(one, range(start, start + n)))
    out, wrong = sum(a for a, _ in got), sum(b for _, b in got)
    print(f"{os.getcwd()} : {n} matchs, {out} sorties de but ou corners, {wrong} au mauvais camp ({wrong / n:.2f} par match)")
