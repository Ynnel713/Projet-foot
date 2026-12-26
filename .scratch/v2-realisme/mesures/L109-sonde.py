r"""Sonde du ticket v2-realisme/L109 (12 matchs, graine d'audit, trace un tick sur un), lancée depuis la racine du code
mesuré : énergie finale par poste (moyenne, part sous 0,52, minimum), joueurs « plantés » (énergie sous 0,3 à un
instant), course au-dessus de 14,4 km/h et de 19,8 km/h en 0-15 et 75-90 par poste, et défenseurs qui marchent (sous
7,2 km/h) quand l'adversaire a le ballon alors que leur cible est à plus de 5 m (« marche quand il doit défendre »)."""
import random
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, ".")
ATT = ("AD", "AG", "BU")
DEF = ("DC", "LB", "RB", "MDC")


def one(i):
    from v2engine import match
    from scripts.mesure_passes_contrees import AUDIT_SEED, CLUBS_PATH, load_clubs

    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    random.seed(AUDIT_SEED + i)
    trace = match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=90.0,
                                 record_every=1)
    acc = defaultdict(float)
    low = defaultdict(float)
    roles = defaultdict(float)
    previous = None
    for tick in trace.ticks:
        if previous is not None:
            dt = (tick.minute - previous.minute) * 60.0
            if 0.0 < dt < 0.5:
                before = {p.name: p for p in previous.players}
                team = {p.name: p.team for p in tick.players}
                rival = team.get(previous.ball.holder)
                for p in tick.players:
                    q = before.get(p.name)
                    if q is None or p.poste == "GK":
                        continue
                    v = min(p.position.distance_to(q.position) / dt, 10.5)
                    d = v * dt
                    band = "0-15" if tick.minute < 15.0 else ("75-90" if 75.0 <= tick.minute < 90.0 else None)
                    if band and v > 4.0:
                        acc[(p.poste, "hi " + band)] += d
                    if band and v > 5.5:
                        acc[(p.poste, "hsr " + band)] += d
                    if p.energy < 0.3:
                        low[p.name] = 1.0
                    it = q.intention
                    if p.poste in DEF and it is not None and rival is not None and rival != p.team:
                        roles[it.role] += dt
                        if True:
                            acc[("DEF", "défense s")] += dt
                            if v < 2.0 and q.position.distance_to(it.target) > 5.0:
                                acc[("DEF", "marche loin de sa cible s")] += dt
        previous = tick
    end = [(p.poste, p.energy) for p in trace.ticks[-1].players if p.poste != "GK"]
    return dict(acc), end, len(low), dict(roles)


if __name__ == "__main__":
    acc, ends, planted, roles = defaultdict(float), [], 0, defaultdict(float)
    with ProcessPoolExecutor(12) as pool:
        for a, e, n, r in pool.map(one, range(12)):
            for k, v in a.items():
                acc[k] += v
            ends += e
            planted += n
            for k, v in r.items():
                roles[k] += v
    by = defaultdict(list)
    for poste, e in ends:
        by[poste].append(e)
    for poste in sorted(by):
        es = by[poste]
        hi = acc[(poste, "hi 75-90")] / max(1.0, acc[(poste, "hi 0-15")]) - 1.0
        hsr = acc[(poste, "hsr 75-90")] / max(1.0, acc[(poste, "hsr 0-15")]) - 1.0
        print(f"{poste} ({len(es)}) : énergie finale {sum(es) / len(es):.2f} (min {min(es):.2f}, sous 0,52 : "
              f"{sum(e <= 0.52 for e in es)}), course > 14,4 km/h 75-90 contre 0-15 {hi:+.0%}, > 19,8 km/h {hsr:+.0%}")
    att = [e for p, e in ends if p in ATT]
    print(f"attaquants (AD, AG, BU) : énergie finale {sum(att) / len(att):.2f}")
    print(f"joueurs passés sous 0,3 d'énergie à un instant : {planted} sur {len(ends)}")
    print(f"défenseurs (DC, latéraux, MDC) quand l'adversaire a le ballon : marche à plus de 5 m de sa cible "
          f"{acc[('DEF', 'marche loin de sa cible s')] / max(1.0, acc[('DEF', 'défense s')]):.1%} du temps")
    print("rôles des défenseurs quand l'adversaire a le ballon (s par match) : " + ", ".join(f"{k} {v / 12:.0f}" for k, v in sorted(roles.items(), key=lambda t: -t[1])[:8]))
