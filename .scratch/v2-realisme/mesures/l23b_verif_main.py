r"""Vérification à la main de la sonde du `L23b` (DEC-185, point 1) : rejoue le match 0 avec traces, tire des épisodes
par strate et par issue (graine 20261220), et imprime pour chacun la géométrie à t0, t_B, T_A, l'issue, le canal et les
événements du journal entre t0 et la résolution, pour relecture.
Usage : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l23b_verif_main.py"""
from __future__ import annotations

import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import l23b_sonde_premier_touche as s  # noqa: E402

clubs = s.load_clubs(s.CLUBS_PATH, "Ligue 1")
probe = s.Probe(geo=True)
real = (s.match._step_loose_ball, s.match.attempt_control)
s.match._step_loose_ball, s.match.attempt_control = probe.step_loose(real[0]), probe.attempt(real[1])
try:
    random.seed(s.AUDIT_SEED + 0)
    trace = s.match.simulate_match(clubs[0], clubs[1], duration_minutes=90.0, observer=probe.observe,
                                   on_start=lambda t: setattr(probe, "trace", t))
finally:
    s.match._step_loose_ball, s.match.attempt_control = real
geo = {t["ligne"]: t["geo"] for t in probe.traces}
rows = [(i, r) for i, r in enumerate(probe.rows) if not r[1]]
rng = random.Random(20261220)
groups = {}
for i, r in rows:
    disputed = r[3] <= r[5]
    already = r[3] <= 0.0 + 1e-9 or (r[3] is not None and geo.get(i) and False)
    key = ("D" if disputed else "N", r[15])
    groups.setdefault(key, []).append((i, r))
picked = []
for key in sorted(groups):
    g = groups[key]
    picked += rng.sample(g, min(2 if key[1] == "A" else 3, len(g)))
events = trace.events
for i, r in picked:
    t0 = r[0]
    print(f"\n--- ligne {i} : t0 {t0:.1f} s, A {r[20]}, B {r[19]}, {'disputé' if r[3] <= r[5] else 'non disputé'} ; "
          f"t_B {r[3]:.2f} s (contact {r[4]:.2f}), T_A {r[5]:.2f} s ; contrôle {'réussi' if r[2] else 'raté'} ; "
          f"issue {r[15]} ({r[16]}) ; contré {r[17]} ; à 2 s {r[18]} ; Strength A {r[6]} B {r[7]}, élan B {r[10]}")
    pos = {n: (tm, x, y, vx, vy) for n, tm, x, y, vx, vy in geo.get(i, [])}
    for name in (r[20], r[19]):
        if name in pos:
            tm, x, y, vx, vy = pos[name]
            d = ((x - r[21]) ** 2 + (y - r[22]) ** 2) ** 0.5
            print(f"   {name} ({tm}) : à {d:.2f} m du ballon ({r[21]}, {r[22]}), vitesse ({vx}, {vy})")
        else:
            print(f"   {name} : à plus de 12 m du ballon")
    horizon = t0 + max(r[5], 0.0) + 1.0
    for e in events:
        m = getattr(e, "minute", None)
        if m is not None and t0 - 0.05 <= m * 60.0 <= horizon:
            print(f"   {m * 60.0:7.2f} s  {e.kind:<16} {e.team:<5} {e.player or ''} {getattr(e, 'detail', '') or ''}")
