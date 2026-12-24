r"""Relecture à la main des cas du rapport défensif (ticket v2-realisme/L54b1, DEC-185) : un second observateur garde les
positions brutes du même match, et dix cas par indicateur nouveau (1, 3, 4, 10b), régulièrement espacés, sont affichés avec
un calcul indépendant de la sonde. Usage : .venv\Scripts\python.exe .scratch/v2-realisme/mesures/l54b1_validation_sonde.py 1"""

import math
import sys

sys.path.insert(0, ".")
import scripts.processus  # noqa: E402,F401
from scripts import rapport_defensif as rd  # noqa: E402
from scripts.v2_chain import goal_origin, goals  # noqa: E402

match_number = int(sys.argv[1])
frames, probes, traces = {}, [], []
real_call, real_init = rd.EngineProbe.__call__, rd.EngineProbe.__init__


def init(self):
    real_init(self)
    probes.append(self)


def call(self, now_s, players, ball, scoring):
    real_call(self, now_s, players, ball, scoring)
    frames[round(now_s, 1)] = {
        "ballon": (ball.position.x, ball.position.y), "porteur": ball.holder,
        "joueurs": {p.name: (p.team, p.poste, p.position.x, p.position.y) for p in players},
        "places": {p.name: (q.x, q.y) for p in players if p.poste in rd.BACKS and self.bloc is not None
                   for q in [self.bloc.reference(p, ball.position, rd.DEFENSE_PLACEE, now_s)]}}


rd.EngineProbe.__init__, rd.EngineProbe.__call__ = init, call
out = rd.play(match_number, keep_cases=True)
trace = probes[0].trace
print(out["affiche"], out["empreinte"])


def pick(rows, n=10):
    return rows if len(rows) <= n else [rows[(2 * k + 1) * len(rows) // (2 * n)] for k in range(n)]


def away(name, t, t_place=None):
    """Distance du joueur à sa place, et retrait vers son but (positif : plus près de son but que sa place)."""
    f, g = frames[round(t, 1)], frames[round(t_place if t_place is not None else t, 1)]
    team, _, x, y = f["joueurs"][name]
    px, py = g["places"][name]
    goal = 0.0 if team == "home" else 105.0
    return math.hypot(x - px, y - py), math.hypot(px - goal, py - 34) - math.hypot(x - goal, y - 34)


def nearest(name, t, same, point=None):
    f = frames[round(t, 1)]
    team, _, x, y = f["joueurs"][name]
    x, y = point or (x, y)
    return min((math.hypot(x - a, y - b), n) for n, (e, poste, a, b) in f["joueurs"].items()
               if n != name and (e == team) == same and poste != "GK")


print("\n1. TROU")
for _, zone, t, gap, sides in pick(out["cas"]["trou"]):
    f = frames[t]
    team = "away" if f["joueurs"][f["porteur"]][0] == "home" else "home"
    ys = sorted((p[3] - 34, p[1]) for p in f["joueurs"].values() if p[0] == team and p[1] in rd.BACKS)
    mine = max(b[0] - a[0] for a, b in zip(ys, ys[1:]))
    depth = f["ballon"][0] if team == "home" else 105 - f["ballon"][0]
    print(f"{t:7.1f} s, ballon à {depth:.0f} m ({zone}), écart sonde {gap}, recalculé {mine:.1f} :",
          " ".join(f"{poste}{y:+.0f}" for y, poste in ys), "CONFORME" if abs(mine - gap) < 0.1 and mine > 18 else "NON")

print("\n3. CHAÎNE")
for _, pair, first, name, t in pick([c for c in out["cas"]["sorties"] if c[0] == "chaîne"]):
    n, s = first[0]
    d2, back2 = away(name, t)
    d1, back1 = away(n, t)
    empty = nearest(n, t, True, frames[t]["places"][n])
    ok = 0 < t - s <= 3 and d2 > 10 and d1 > 10 and empty[0] > 5
    print(f"{t:7.1f} s, {pair} : {n} ({frames[t]['joueurs'][n][1]}) sorti {t - s:.1f} s avant, à {d1:.1f} m de sa place (retrait "
          f"{back1:+.0f}), coéquipier le plus proche de sa place à {empty[0]:.1f} m ; {name} ({frames[t]['joueurs'][name][1]}) à "
          f"{d2:.1f} m (retrait {back2:+.0f}) ; 1 s plus tard {away(name, t + 1)[0]:.1f} m", "CONFORME" if ok else "NON")

print("\n4. ATTIRÉ")
for _, kind, t, name, poste, d, near in pick([c for c in out["cas"]["sorties"] if c[0] == "attiré"]):
    path = [round(away(name, t - k)[0], 1) for k in (3.0, 2.0, 1.0, 0.0) if round(t - k, 1) in frames]
    rival = [round(nearest(name, t - k, False)[0], 1) for k in (1.0, 0.5, 0.0)]
    ok = path[-1] > 10 and path[-2] > 10 and min(rival) > 5
    print(f"{t:7.1f} s, {name} ({poste}, {kind}), distance à sa place 3, 2, 1, 0 s avant : {path} ; retrait "
          f"{away(name, t)[1]:+.0f} ; adversaire le plus proche sur la dernière seconde {rival}", "CONFORME" if ok else "NON")

print("\n10b. PERTES")
for t, depth, team, shot in pick(out["cas"]["pertes"]):
    around = [f"{e.minute * 60 - t:+.1f} {e.kind} {e.team or ''} {e.player or ''}" for e in trace.events
              if -4 <= e.minute * 60 - t <= 10.0]
    # journal : une passe ou une perte de l'équipe avant, un geste de l'adversaire après, aucune remise entre les deux
    log = [e for e in trace.events if t - 8 <= e.minute * 60 <= t + 0.15]
    held = max((k for k, e in enumerate(log) if e.team == team and e.kind in ("passe", "perte", "touche longue", "conduite",
               "contrôle raté", "duel d'épaule", "contournement")), default=None)
    ok = held is not None and not any(e.kind in ("remise", "tir") for e in log[held:])
    shots = any(t <= s.minute * 60 <= t + 10 and s.team != team for s in trace.shots)
    ok = ok and shots == shot
    # coup franc de hors-jeu (aucune remise au journal) : une seule passe de l'équipe depuis, c'est la remise elle-même
    whistle = max((k for k, e in enumerate(log) if e.kind == "hors-jeu" and e.team != team), default=None)
    ok = ok and (whistle is None or sum(e.kind == "passe" and e.team == team for e in log[whistle:]) > 1)
    print(f"{t:7.1f} s, {team} perd à {depth:.0f} m, tir en 10 s {shot} :", " | ".join(around[:9]), "CONFORME" if ok else "À LIRE")

print("\n11. ORIGINE DES BUTS (famille de la sonde ; origine de v2_chain, autre règle ; journal des 20 s d'avant)")
for (g, k, family), e in zip(rd.engine_goals(trace, probes[0].touches), goals(trace.events), strict=True):
    t = g.minute * 60
    o = goal_origin(trace.events, e)
    print(f"{t:7.1f} s, {g.team} : {family} ; v2_chain : {o.family} ({o.detail}, {o.delay_s and round(o.delay_s, 1)} s) :",
          " | ".join(f"{f.minute * 60 - t:+.1f} {f.kind} {f.team or ''} {f.detail or ''}" for f in trace.events
                     if -20 <= f.minute * 60 - t <= 0)[-900:])

print("\n10b. EXHAUSTIVITÉ : événements « perte » du journal, ballon à 35 m ou moins, absents de la sonde")
known = [t for t, *_ in out["cas"]["pertes"]]
total = 0
for e in trace.events:
    if e.kind != "perte" or round(e.minute * 60, 1) not in frames:
        continue
    t = e.minute * 60
    x = frames[round(t, 1)]["ballon"][0]
    if (x if e.team == "home" else 105 - x) > 35:
        continue
    total += 1
    if not any(abs(t - k) <= 0.15 for k in known):
        after = [f"{f.minute * 60 - t:+.1f} {f.kind} {f.team or ''} {f.player or ''} {f.detail or ''}" for f in trace.events
                 if -1.5 <= f.minute * 60 - t <= 2.0]
        print(f"{t:7.1f} s, {e.team} ({e.detail}), porteur {frames[round(t, 1)]['porteur']} :", " | ".join(after[:8]))
print(total, "pertes au journal,", len(known), "à la sonde")
