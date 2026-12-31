"""Essai du format court (demande du propriétaire du 31/12/2026) : deux périodes de 12 min réelles, chrono affiché sur 90. L'horloge s'arrête pendant les
attentes que l'écran saute déjà (au-delà de 3 s montrées par arrêt, 6 s après un but). Le match est coupé dès que l'horloge atteint 24 min (mi-temps non jouée).
Usage : python f24_essai.py LEVIER DEBUT N DOSSIER. Leviers : base ; fatigue (réserve d'énergie divisée par 3 : la fatigue de 90 min tient dans le format court)."""
import json, os, random, sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src")]
import scripts.processus  # noqa: E402,F401
from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.lineup import pick_best_formation  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.measure_v2 import AUDIT_SEED  # noqa: E402
from v2engine import match, movement  # noqa: E402
MONTRE_S, MONTRE_BUT_S, PLEIN_S, PAS_S = 3.0, 6.0, 24 * 60.0, 0.1

class Fin(Exception): pass

def poser(levier):
    if levier == "fatigue" and movement._RESERVE_POINTS[0][1] == 500.0:
        movement._RESERVE_POINTS = tuple((s, m / 3.0) for s, m in movement._RESERVE_POINTS)

def un(args):
    levier, k = args
    poser(levier)
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    home, away = clubs[(2 * k) % len(clubs)], clubs[(2 * k + 1) % len(clubs)]
    random.seed(AUDIT_SEED + k)
    vu, h = {}, {"horloge": 0.0, "vivant": 0.0, "mort": 0.0, "but": False, "fin": 0.0, "energie": {}}

    def observer(now_s, players, ball, scored):
        if ball.restart is None:
            h["mort"], h["but"] = 0.0, False
            h["vivant"] += PAS_S
        else:
            h["mort"] += PAS_S
        h["but"] = h["but"] or scored is not None
        if h["mort"] <= (MONTRE_BUT_S if h["but"] else MONTRE_S):
            h["horloge"] += PAS_S
        if h["horloge"] >= PLEIN_S:
            h["fin"] = now_s
            h["energie"] = {p.name: (p.poste, p.stamina, round(p.condition.energy, 3)) for p in players}
            raise Fin
    try:
        match.simulate_match(home, away, duration_minutes=90.0, tick_seconds=PAS_S, observer=observer, on_start=lambda t: vu.update(t=t), record_every=600)
    except Fin:
        pass
    t = vu["t"]
    return {"graine": k, "levier": levier, "clubs": [home.name, away.name], "moteur (min)": h["fin"] / 60, "vivant (min)": h["vivant"] / 60,
            "buts": dict(Counter(g.team for g in t.goals)), "tirs": dict(Counter(s.team for s in t.shots)), "issues": dict(Counter(s.outcome for s in t.shots)),
            "remises": dict(Counter(r.kind for r in t.restarts)), "fautes": len(t.fouls), "hors-jeu": len(t.offsides),
            "événements": dict(Counter(e.kind for e in t.events)), "décisions": dict(Counter(d.action for d in t.decisions)), "énergie": h["energie"]}

if __name__ == "__main__":
    levier, debut, n, dossier = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    with ProcessPoolExecutor(min(n, 4)) as ex:
        rs = list(ex.map(un, [(levier, k) for k in range(debut, debut + n)]))
    with open(os.path.join(dossier, f"f24-{levier}-{debut}.json"), "w", encoding="utf-8") as f:
        json.dump(rs, f, ensure_ascii=False)
