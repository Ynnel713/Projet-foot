r"""Porte 0 (ticket v2-realisme/L141), dette n° 13 : contrôle « à l'écran » des 5 virages lents tirés au `L134`
(`mesures/L134-tirage.log`), option (A) de Fred (niveau 3, 15/12/2026, appliquée sous la délégation du propriétaire du
15/12/2026). Mesure seule, aucun code moteur.

Méthode, déclarée avant l'exécution :
- Moteur du tirage : `main` `779bd50` (relevé « avant » du `L134`, empreintes identiques au `L135`), dans une copie de
  travail ; matchs rejoués avec la graine du banc (`AUDIT_SEED + i`) et les clubs du banc, enregistrement tous les 5 pas
  comme l'API (`api/routers/v2.py`, `_RECORD_EVERY` = 5 : une image toutes les 0,5 s). Empreinte (`fingerprint`)
  comparée à celle du relevé `L134-causes-avant-10.json` : un match non reproduit arrête le contrôle (pas de tirage de
  remplacement).
- Position affichée : celle de l'écran (`ui/src/components/match/trace.js`, `interpolatedTick` ; `ui/src/utils/v2Spline.js`,
  `playersBetween` et `catmullRom`) : courbe de Catmull-Rom centripète (alpha 0,5) entre les deux images qui encadrent
  l'instant, avec leurs voisins ; ligne droite quand l'état « ballon mort » change entre deux images ou à la mi-temps.
  Échantillonnée toutes les 0,056 s (méthode du `L131`) de t − 3 s à t + 3 s, t = instant du tirage.
- Vitesse affichée : déplacement sur 0,25 s.
- Changement de sens : à l'instant s, angle de plus de 90° entre le déplacement sur [s − 0,5 ; s] et sur [s ; s + 0,5],
  chacun d'au moins 0,25 m (0,5 m/s : fenêtres lentes ignorées, comme la sonde M1) ; instants consécutifs fusionnés en
  un seul changement (instant médian).
- À-coup (critère de Fred) : (i) aller-retour : deux changements de sens en 2 s ou moins ; ou (ii) demi-tour sans
  freinage : un changement de sens où la vitesse affichée reste à 1 m/s ou plus sur [s − 0,5 ; s + 0,5].
- Verdict de la dette : 3 cas sur 5 ou plus avec un à-coup : diagnostic en fin de phase 0 ; sinon porte D.
- Limite : mesure de l'affichage, pas un regard humain.

Usage (dans la copie de travail de `779bd50`) :
  C:\simulafoot\.venv\Scripts\python.exe C:\simulafoot\.scratch\v2-realisme\mesures\L141-ecran-virages.py
"""
from __future__ import annotations

import json
import math
import os
import random
import sys

sys.path.insert(0, os.getcwd())

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import match  # noqa: E402

M = "C:/simulafoot/.scratch/v2-realisme/mesures/"
CASES = (  # L134-tirage.log : (match, instant « m:ss.s », joueur)
    (2, "12:36.5", "Thomas Jørgensen"),
    (5, "20:16.0", "Mads Bidstrup"),
    (5, "63:26.5", "Moussa Niakhaté"),
    (6, "0:28.5", "Achraf Hakimi"),
    (7, "84:52.0", "Michaël Cuisance"),
)
RECORD_EVERY = 5
STEP_S, HALF_WINDOW_S, SPEED_S, TURN_S = 0.056, 3.0, 0.25, 0.5
MIN_MOVE_M, NO_BRAKE_MS, TWO_TURNS_S = 0.25, 1.0, 2.0
EPS = 1e-6


def catmull_rom(p0, p1, p2, p3, f):
    p0 = p0 or p1
    p3 = p3 or p2
    if math.dist(p1, p2) < EPS:
        return p1
    knot = lambda p, q: max(EPS, math.dist(p, q) ** 0.5)  # noqa: E731
    t0 = 0.0
    t1 = t0 + knot(p0, p1)
    t2 = t1 + knot(p1, p2)
    t3 = t2 + knot(p2, p3)
    t = t1 + (t2 - t1) * f

    def lerp(a, b, ta, tb):
        w = 0.0 if tb - ta < EPS else (t - ta) / (tb - ta)
        return (a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w)

    a1, a2, a3 = lerp(p0, p1, t0, t1), lerp(p1, p2, t1, t2), lerp(p2, p3, t2, t3)
    return lerp(lerp(a1, a2, t0, t2), lerp(a2, a3, t1, t3), t1, t2)


def shown(trace, k, seconds):
    """Position affichée du joueur n° k à `seconds` (temps de la trace), comme `interpolatedTick`."""
    ticks, half = trace.ticks, getattr(trace, "second_half_start_minute", None)
    cut = lambda a, b: a.ball.dead != b.ball.dead or (half is not None and a.minute < half <= b.minute)  # noqa: E731
    last = len(ticks) - 1
    exact = min(last, max(0.0, seconds / trace.tick_seconds))
    i = min(last, int(exact))
    a, b = ticks[i], ticks[min(last, i + 1)]
    f = 0.0 if half is not None and a.minute < half <= b.minute else exact - i
    pa, pb = a.players[k].position, b.players[k].position
    if b is a or cut(a, b):
        return (pa.x + (pb.x - pa.x) * f, pa.y + (pb.y - pa.y) * f)
    prev = ticks[i - 1] if i > 0 and not cut(ticks[i - 1], a) else None
    nxt = ticks[i + 2] if i + 2 <= last and not cut(b, ticks[i + 2]) else None
    xy = lambda t: (t.players[k].position.x, t.players[k].position.y) if t else None  # noqa: E731
    return catmull_rom(xy(prev), xy(a), xy(b), xy(nxt), f)


def angle(u, v):
    nu, nv = math.hypot(*u), math.hypot(*v)
    c = (u[0] * v[0] + u[1] * v[1]) / (nu * nv)
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


def read_case(trace, name, t):
    k = next(n for n, p in enumerate(trace.ticks[0].players) if p.name == name)
    pos = lambda s: shown(trace, k, s)  # noqa: E731
    n = int(round(2 * HALF_WINDOW_S / STEP_S))
    times = [t - HALF_WINDOW_S + j * STEP_S for j in range(n + 1)]
    speed = {s: math.dist(pos(s), pos(s - SPEED_S)) / SPEED_S for s in times}
    flags = []
    for s in times:
        p0, p1, p2 = pos(s - TURN_S), pos(s), pos(s + TURN_S)
        u, v = (p1[0] - p0[0], p1[1] - p0[1]), (p2[0] - p1[0], p2[1] - p1[1])
        flags.append(math.hypot(*u) >= MIN_MOVE_M and math.hypot(*v) >= MIN_MOVE_M and angle(u, v) > 90.0)
    turns, run = [], []
    for s, on in zip(times, flags):
        if on:
            run.append(s)
        elif run:
            turns.append(run[len(run) // 2])
            run = []
    if run:
        turns.append(run[len(run) // 2])
    no_brake = []
    for s in turns:
        low = min(math.dist(pos(x), pos(x - SPEED_S)) / SPEED_S
                  for x in [s - TURN_S + j * STEP_S for j in range(int(2 * TURN_S / STEP_S) + 1)])
        no_brake.append((s, low))
    back_and_forth = any(b - a <= TWO_TURNS_S for a, b in zip(turns, turns[1:]))
    without_brake = any(low >= NO_BRAKE_MS for _, low in no_brake)
    path = [(round(s - t, 2), round(pos(s)[0], 2), round(pos(s)[1], 2), round(speed[s], 2)) for s in times]
    return {"changements de sens (s, relatif à t)": [round(s - t, 2) for s in turns],
            "vitesse minimale autour de chaque changement (m/s)": [round(low, 2) for _, low in no_brake],
            "(i) aller-retour": back_and_forth, "(ii) demi-tour sans freinage": without_brake,
            "à-coup": back_and_forth or without_brake, "chemin affiché (s, x, y, v)": path}


def main() -> None:
    ref = {m["match"]: m["empreinte"] for m in json.load(open(M + "L134-causes-avant-10.json", encoding="utf-8"))["matchs"]}
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    traces, out = {}, []
    for i in sorted({c[0] for c in CASES}):
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        tr = match.simulate_match(home, away, duration_minutes=90.0, record_every=RECORD_EVERY)
        same = fingerprint(tr) == ref.get(i)
        print(f"match {i} : {home.name} {tr.home_goals}-{tr.away_goals} {away.name} ; empreinte identique au L134 « avant » : {same}")
        if not same:
            sys.exit("match non reproduit : contrôle arrêté (pas de tirage de remplacement)")
        traces[i] = tr
    hits = 0
    for i, mmss, name in CASES:
        mm, ss = mmss.split(":")
        t = int(mm) * 60 + float(ss)
        r = read_case(traces[i], name, t)
        hits += r["à-coup"]
        out.append({"match": i, "instant": mmss, "joueur": name, **r})
        print(f"\nmatch {i}, {mmss}, {name} : changements de sens à {r['changements de sens (s, relatif à t)']} s ; "
              f"vitesse minimale autour : {r['vitesse minimale autour de chaque changement (m/s)']} m/s ; "
              f"(i) aller-retour {r['(i) aller-retour']} ; (ii) sans freinage {r['(ii) demi-tour sans freinage']} ; "
              f"à-coup : {'OUI' if r['à-coup'] else 'non'}")
    print(f"\nà-coups : {hits} cas sur 5 ; verdict : {'diagnostic en fin de phase 0' if hits >= 3 else 'dette n° 13 à la porte D'}")
    with open(M + "L141-ecran-virages.json", "w", encoding="utf-8") as h:
        json.dump(out, h, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
