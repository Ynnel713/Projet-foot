r"""Sonde du ticket L108c : ce que font les attaquants (AD, AG, BU, MOC) sans ballon. Par poste, selon que le ballon est
dans leur moitié ou dans la moitié adverse, et que leur équipe a le ballon ou non : temps par rôle, course au-dessus de
14,4 km/h par rôle, profondeur moyenne (m depuis son but). Trace complète. Lancer depuis la racine de la copie à mesurer :
`C:\simulafoot\.venv\Scripts\python.exe C:\simulafoot\.scratch\v2-realisme\mesures\L108c-sonde-attaquants.py`."""
import random
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, ".")
HIR_MPS = 14.4 / 3.6
ATTACKERS = ("AD", "AG", "BU", "MOC")


def one(i):
    from v2engine import match
    from scripts.mesure_passes_contrees import AUDIT_SEED, CLUBS_PATH, load_clubs

    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    random.seed(AUDIT_SEED + i)
    trace = match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=90.0,
                                 record_every=1)
    names = {p.name: p.team for p in trace.ticks[0].players}
    c = Counter()
    previous = None
    for tick in trace.ticks:
        if previous is not None and tick.ball.holder is not None:
            dt = (tick.minute - previous.minute) * 60.0
            if 0.0 < dt < 0.5:
                before = {p.name: p for p in previous.players}
                holder_team = names.get(tick.ball.holder)
                for p in tick.players:
                    if p.poste not in ATTACKERS:
                        continue
                    q = before.get(p.name)
                    if q is None:
                        continue
                    depth = p.position.x if p.team == "home" else 105.0 - p.position.x
                    ball_depth = tick.ball.position.x if p.team == "home" else 105.0 - tick.ball.position.x
                    half = "ballon dans sa moitié" if ball_depth < 52.5 else "ballon dans la moitié adverse"
                    phase = "avec ballon" if holder_team == p.team else "sans ballon"
                    role = q.intention.role if q.intention is not None else "aucun"
                    key = (p.poste, phase, half)
                    c[key + ("temps",)] += dt
                    c[key + ("profondeur",)] += depth * dt
                    c[key + ("temps", role)] += dt
                    d = p.position.distance_to(q.position)
                    if d / dt > HIR_MPS:
                        c[key + ("hi", role)] += d
                        c[key + ("hi",)] += d
        previous = tick
    return c


if __name__ == "__main__":
    total = Counter()
    with ProcessPoolExecutor(12) as pool:
        for c in pool.map(one, range(12)):
            total.update(c)
    for poste in ATTACKERS:
        players = 2 * 12 if poste in ("AD", "AG", "BU") else 12  # ordre de grandeur, pour lire « par joueur »
        print(f"== {poste}")
        for phase in ("sans ballon", "avec ballon"):
            for half in ("ballon dans sa moitié", "ballon dans la moitié adverse"):
                key = (poste, phase, half)
                t = total[key + ("temps",)]
                if not t:
                    continue
                hi = total[key + ("hi",)]
                print(f"  {phase}, {half} : {t / 60.0:.0f} min au total, profondeur moyenne "
                      f"{total[key + ('profondeur',)] / t:.1f} m, course > 14,4 km/h {hi:.0f} m au total")
                roles = sorted(((v, k[4]) for k, v in total.items() if k[:3] == key and len(k) == 5 and k[3] == "hi"),
                               reverse=True)[:5]
                times = {k[4]: v for k, v in total.items() if k[:3] == key and len(k) == 5 and k[3] == "temps"}
                print("    " + ", ".join(f"{r} {v / max(hi, 1):.0%} de la course ({times.get(r, 0.0) / t:.0%} du temps)"
                                         for v, r in roles))
