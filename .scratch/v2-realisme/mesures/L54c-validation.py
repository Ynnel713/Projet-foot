"""Validation de `scripts/sonde_profils.py` (L54c) : cas relus sur la trace du match, recomptages indépendants, base connue."""
import sys
from collections import Counter

from scripts import diagnostic_entonnoir as de, sonde_profils as sp
from v2engine import match

seed, arm, side = int(sys.argv[1]), *((None, None) if sys.argv[2] == "vraies" else (sys.argv[2], "home"))
kept, real = {}, match.simulate_match


def simulate(*a, **k):
    kept["t"] = real(*a, **k)
    return kept["t"]


match.simulate_match = simulate
out = sp.play(seed, arm, side, keep_cases=True)
trace = kept["t"]
print(f"graine {seed}, {sys.argv[2]}, {out['affiche']}, score {out['score']}")
print("issues :", dict(Counter(c[1] for c in out["cas"])))
if arm is None:
    base = de.play(seed)
    backs = {p.name for p in trace.ticks[0].players if p.poste in sp.GROUP}
    lines = sum(r["joueur"] in backs and bool(r.get("casse une ligne")) and bool(r.get("reçue")) for r in base["décisions"])
    print("empreinte égale à diagnostic_entonnoir :", base["empreinte"] == out["empreinte"],
          "; lignes cassées et reçues, base", lines, "sonde", sum(c.get("lignes", 0) for c in out["cellules"].values()))
times = [t.minute * 60.0 for t in trace.ticks]
shown = Counter()
agree = Counter()
for case in out["cas"]:
    t, what, name, other = case[:4]
    if what not in ("couloir", "ligne", "avant", "pressé perdu", "pressé gardé"):
        continue
    k = min(range(len(times)), key=lambda j: abs(times[j] - t))
    where = {p.name: p for p in trace.ticks[k].players}
    a, b = where[name], where.get(other)
    if what == "couloir":
        seen = a.position.distance_to(b.position)
        agree["couloir, écart à 1,5 m près"] += abs(seen - case[4]) <= 1.5
        agree["couloir"] += 1
        note = f"trace : {seen:.1f} m, receveur en ({b.position.x:.0f}, {b.position.y:.0f}), {a.poste}"
    elif what in ("ligne", "avant"):
        sign = 1.0 if a.team == "home" else -1.0
        ahead = sum(0 < sign * (p.position.x - a.position.x) < sign * (b.position.x - a.position.x)
                    for p in where.values() if p.team != a.team and p.poste != "GK")
        note = f"trace : receveur {sign * (b.position.x - a.position.x):.1f} m devant, {ahead} adversaires entre les deux"
    else:
        near = min(p.position.distance_to(a.position) for p in where.values() if p.team != a.team and p.poste != "GK")
        later = [p for p in trace.ball_track if t < p.minute * 60.0 <= t + 5.0 and p.holder]
        lost = any(where[p.holder].team != a.team for p in later if p.holder in where)
        agree["pertes, même issue"] += lost == (what == "pressé perdu")
        agree["pertes"] += 1
        note = f"trace : adversaire à {near:.1f} m, ballon adverse dans les 5 s : {lost}"
    if shown[what] < 4:
        shown[what] += 1
        print(case, "|", note)
print("accords :", dict(agree))
