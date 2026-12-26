r"""Sonde du ticket L08a : pourquoi la ligne monte en fin de match. À chaque mise à jour du bloc, pour chaque équipe sans
ballon, part de sa vitesse de pointe que peuvent encore atteindre le défenseur le plus lent de la dernière ligne et
l'attaquant adverse le plus avancé (réserve d'énergie, réserve rapide), par tranche de 15 minutes. Utilisation :
`.venv\Scripts\python.exe .scratch\v2-realisme\mesures\L08a-sonde-ligne.py`."""
import random
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, ".")


def one(i):
    from v2engine import bloc as bloc_module, match
    from v2engine.movement import energy_factor, max_speed_mps, reachable_speed_mps
    from scripts.mesure_passes_contrees import AUDIT_SEED, CLUBS_PATH, load_clubs

    sums = defaultdict(float)
    original = bloc_module.Bloc.update

    def update(self, players, ball, now_s=0.0, *args, **kwargs):
        sl = min(5, int(now_s / 60.0 // 15))
        for team in ("home", "away"):
            own = [p for p in players if p.team == team and p.poste != "GK"]
            rivals = [p for p in players if p.team != team and p.poste != "GK"]
            if not own or not rivals:
                continue
            goal_x = min(p.home_target.x for p in own) if team == "home" else max(p.home_target.x for p in own)
            last = [p for p in own if abs(p.home_target.x - goal_x) <= 1.0]
            slow = min(last, key=reachable_speed_mps)
            deep = min(rivals, key=lambda p: abs(p.position.x - (0.0 if team == "home" else 105.0)))
            for tag, p in (("défenseur", slow), ("attaquant", deep)):
                sums[(sl, tag, "vitesse")] += reachable_speed_mps(p) / max_speed_mps(p.pace)
                sums[(sl, tag, "énergie")] += energy_factor(p.condition.energy)
                sums[(sl, tag, "réserve rapide")] += p.condition.sprint_energy
            sums[(sl, "n")] += 1
        return original(self, players, ball, now_s, *args, **kwargs)

    bloc_module.Bloc.update = update
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    random.seed(AUDIT_SEED + i)
    match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=90.0)
    return dict(sums)


if __name__ == "__main__":
    total = defaultdict(float)
    with ProcessPoolExecutor(12) as pool:
        for sums in pool.map(one, range(12)):
            for k, v in sums.items():
                total[k] += v
    for sl in range(6):
        n = total[(sl, "n")]
        if not n:
            continue
        cells = [f"{tag} {what} {total[(sl, tag, what)] / n:.3f}" for tag in ("défenseur", "attaquant")
                 for what in ("vitesse", "énergie", "réserve rapide")]
        print(f"{sl * 15}-{sl * 15 + 15} :", " | ".join(cells))
