r"""`L164d` : le pas de recherche de 0,1 s de `movement.time_to_meet_s` fait-il manquer un premier instant ? Contre un balayage à
0,005 s, sur des joueurs et des cibles tirés au hasard (graine fixe). Hors match.
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l164d_pas.py [CAS]"""
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")))
sys.path.insert(1, os.path.join(sys.path[0], "src"))

from v2engine.geometry import Vec2, clamp_to_pitch  # noqa: E402
from v2engine.movement import PlayerState, can_be_at, time_to_meet_s  # noqa: E402

FINE_S = 0.005


def part(job: tuple[int, int]) -> list[float]:
    seed, n = job
    rng, gaps = random.Random(20260923 + seed), []
    for _ in range(n):
        notes = {k: rng.randint(11, 99) for k in ("Pace", "Acceleration", "Agility", "Stamina")}
        x, y = rng.uniform(2, 103), rng.uniform(2, 66)
        player = PlayerState(name="A", team="home", poste="DC", position=Vec2(x, y), velocity=Vec2(rng.uniform(-6, 6), rng.uniform(-6, 6)),
                             pace=notes["Pace"], acceleration=notes["Acceleration"], stamina=60, home_target=Vec2(x, y), attributes=notes)
        reach = rng.choice((1.0, 3.0, 12.0))
        place = clamp_to_pitch(Vec2(x + rng.uniform(-reach, reach), y + rng.uniform(-reach, reach)))
        run = Vec2(rng.uniform(-6, 6), rng.uniform(-6, 6))
        found, t = time_to_meet_s(player, place, run), 0.0
        while t < found - FINE_S and not can_be_at(player, clamp_to_pitch(place + run * t), t):
            t += FINE_S
        gaps.append(found - t if t < found - FINE_S else 0.0)
    return gaps


def main() -> None:
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 100000
    with ProcessPoolExecutor(10) as pool:
        gaps = [g for part_gaps in pool.map(part, [(k, n // 10) for k in range(10)]) for g in part_gaps]
    missed = [g for g in gaps if g > 0.0]
    print(f"{n} cas : premier instant manqué par le pas de 0,1 s {len(missed)} fois ({100 * len(missed) / n:.3f} %), retard "
          f"au plus {max(missed, default=0.0):.3f} s, plus de 0,1 s : {sum(g > 0.1 for g in missed)}")


if __name__ == "__main__":
    main()
