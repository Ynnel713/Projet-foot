"""Validation de `scripts/sonde_fidelite.py` (ATT-02a) : cas relus sur la trace du match, recomptages, base connue."""
import sys
from collections import Counter, defaultdict

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts import sonde_fidelite as sf, sonde_profils as sp
from v2engine import match
from v2engine.defense import own_goal
from v2engine.trace import PASSE

seed, attribute = int(sys.argv[1]), None if sys.argv[2] == "vraies" else sys.argv[2]
kept, real = {}, match.simulate_match


def simulate(*a, **k):
    kept["t"] = real(*a, **k)
    return kept["t"]


match.simulate_match = simulate
pair = (2 * seed % 18, (2 * seed + 1) % 18)  # affiche des sondes précédentes, pour retrouver leurs chiffres
probes = []
real_sides, sides = sf.FidelityProbe._sides, Counter()


def counted(self, roles, players):
    real_sides(self, roles, players)
    marks = {n for n, a in roles.assignments.items() if a.role == sf.MARQUAGE}
    sides["marqueurs"] += len(marks)
    sides["côté but"] += len(self.goal_side)
    sides["suiveurs du pressing"] += sum(bool(roles.follows.get(n)) and roles.followed.get(n) == roles.assignments[n].mate for n in marks - set(self.goal_side))


sf.FidelityProbe._sides = counted
real_finish = sf.FidelityProbe.finish
sf.FidelityProbe.finish = lambda self: (probes.append(self), real_finish(self))[1]
out = sf.play(seed, attribute, None if attribute is None else "home", keep_cases=True, pair=pair)
trace, probe = kept["t"], probes[0]
clubs = load_clubs(CLUBS_PATH, "Ligue 1")
print(f"graine {seed}, {sys.argv[2]}, {out['affiche']}, score {out['score']}")
print("cas :", dict(Counter(c[1] for c in out["cas"])))
print("marqueurs, joueur x pas :", dict(sides))
if attribute is None:
    base = sp.play(seed, None, None)
    same = [(t, g, k) for t in ("home", "away") for g in (sp.DC, sp.LAT) for k, v in base["cellules"].get(f"{t}|{g}", {}).items()
            if k != "axe libre" and k != "joueurs" and v != dict(probe.cells[(t, g)]).get(k, 0)] if "cellules" in base else "?"
    print("empreinte égale à sonde_profils :", base["empreinte"] == out["empreinte"], "; compteurs différents :", same,
          "; clés", list(base["cellules"])[:2])
times = [t.minute * 60.0 for t in trace.ticks]
frames = [{p.name: p for p in t.players} for t in trace.ticks]
shown, agree, gaps = Counter(), Counter(), defaultdict(list)
for case in out["cas"]:
    t, what, name, other = case[:4]
    if what not in ("marquage", "presseur", "départ", "tacle gagné", "tacle raté", "éliminé", "faute"):
        continue
    k = min(range(len(times)), key=lambda j: abs(times[j] - t))
    a, b = frames[k][name], frames[k].get(other)
    goal = own_goal(a.team)
    if what == "marquage":
        seen = a.position.distance_to(b.position)
        agree["marquage"] += 1
        agree["marquage, écart à 1,5 m près"] += abs(seen - case[4]) <= 1.5
        agree["marquage, attaquant à 27 m du but au plus"] += b.position.distance_to(goal) <= 27.0
        note = f"trace : {seen:.1f} m, attaquant à {b.position.distance_to(goal):.0f} m du but, défenseur à {a.position.distance_to(goal):.0f}"
    elif what == "presseur":
        j = min(k + 1, len(times) - 1)
        speed = a.position.distance_to(frames[j][name].position) / max(times[j] - times[k], 1e-9) if j > k else 0.0
        nearest = min((p for p in frames[k].values() if p.team == a.team and p.poste != "GK"), key=lambda p: p.position.distance_to(b.position))
        agree["presseur"] += 1
        agree["presseur, vitesse à 2,5 m/s près"] += abs(speed - case[4]) <= 2.5
        agree["presseur, le plus proche du porteur"] += nearest.name == name
        note = f"trace : {speed:.1f} m/s, à {a.position.distance_to(b.position):.1f} m du porteur"
    elif what == "départ":
        j = min(range(len(times)), key=lambda i: abs(times[i] - t - 1.0))
        d0, d1 = (frames[i][name].position.distance_to(frames[i][other].position) for i in (k, j))
        agree["départ"] += 1
        agree["départ, plus près une seconde après"] += d1 < d0 + 0.2
        note = f"trace : à {d0:.1f} m du porteur, puis {d1:.1f} m une seconde après"
    else:
        note = f"trace : à {a.position.distance_to(b.position):.1f} m du porteur"
    if shown[what] < 4:
        shown[what] += 1
        print(case, "|", note)
print("accords :", dict(agree))
ground = sum(e.kind == PASSE for e in trace.events)
print(f"passes au journal {ground}, au sol relevées {len(probe.readers)}, avec au moins un lecteur {sum(bool(v) for v in probe.readers.values())}, "
      f"lecteurs par passe au sol {sum(map(len, probe.readers.values())) / max(1, len(probe.readers)):.2f}")
print("rangs relevés tous des passes :", all(trace.events[r].kind == PASSE for r in probe.readers))
print("fautes au journal du match", len(trace.fouls), "; sonde", sum(out["équipes"][t]["équipe"].get("fautes sifflées ou avantage", 0) for t in ("home", "away")))
for key, (num, den, factor, label) in sf.METRICS.items():
    row = [out["équipes"][t]["équipe"] for t in ("home", "away")]
    print(f"  {label} : " + " / ".join(f"{factor * c.get(num, 0) / c[den]:.3f} (n {c.get(num, 0):.0f}, d {c[den]:.0f})" if c.get(den) else "—" for c in row))
