r"""Relevé du ticket L109 : vitesse de chaque joueur de champ à chaque pas (trace un tick sur un), avec poste, Stamina
et rôle du cerveau, sur 12 matchs (graine d'audit) ; sert à évaluer hors match des modèles d'énergie candidats.
Utilisation (depuis la racine du code mesuré) : `python <ce fichier> <sortie.pkl>`."""
import pickle
import random
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, ".")


def one(i):
    from v2engine import match
    from scripts.mesure_passes_contrees import AUDIT_SEED, CLUBS_PATH, load_clubs

    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
    from v2engine.condition import intrinsic_rating
    stamina = {p.name: intrinsic_rating(p, "Stamina") for c in (home, away) for p in match.pick_best_formation(c).players}
    random.seed(AUDIT_SEED + i)
    trace = match.simulate_match(home, away, duration_minutes=90.0, record_every=1)
    series, previous = {}, None
    for tick in trace.ticks:
        if previous is not None:
            dt = (tick.minute - previous.minute) * 60.0
            if 0.0 < dt < 0.5:
                before = {p.name: p for p in previous.players}
                for p in tick.players:
                    q = before.get(p.name)
                    if q is None or p.poste == "GK":
                        continue
                    s = series.setdefault(p.name, {"poste": p.poste, "stamina": stamina.get(p.name, 55), "v": [],
                                                   "role": [], "minute": [], "dt": []})
                    s["v"].append(p.position.distance_to(q.position) / dt)
                    s["role"].append(q.intention.role if q.intention is not None else "aucun")
                    s["minute"].append(tick.minute)
                    s["dt"].append(dt)
        previous = tick
    end = {p.name: p.energy for p in trace.ticks[-1].players}
    for name, s in series.items():
        s["energy_end"] = end.get(name)
    return series


if __name__ == "__main__":
    with ProcessPoolExecutor(12) as pool:
        data = list(pool.map(one, range(12)))
    with open(sys.argv[1], "wb") as f:
        pickle.dump(data, f)
    print("ok", sum(len(d) for d in data))
