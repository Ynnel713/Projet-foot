"""Contrôle du relevé du face-à-face de la porte 3 (`scripts.diagnostic_face_a_face.play`), graine par graine :
1. mêmes tirs en face-à-face, même gardien arrêté, même distance et même profondeur que la sonde du `L100b` (dans sa version du `L100c`, qui lit le moteur courant) ;
2. mêmes traversées du gardien que la sonde du `L100a1` (D-113) ;
3. journal brut, tenu à part, pour relire des cas à la main.
  python l106_face_controle.py GRAINE MINUTES CAS [DOSSIER]"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src"), HERE]
import scripts.processus  # noqa: E402,F401
from v2engine import match  # noqa: E402

i, minutes, cases = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 0
real, raw = match.simulate_match, []


def short(*args, **kwargs):
    watch = kwargs.get("observer")

    def observe(now_s, players, ball, scoring_team):
        if watch is not None:
            watch(now_s, players, ball, scoring_team)
        if keep:
            raw.append((now_s, ball.holder, ball.position, (ball.velocity.x, ball.velocity.y), ball.z,
                        {p.name: (p.team, p.poste, p.position, p.velocity.length()) for p in players}, None if ball.restart is None else ball.restart.kind))
    return real(*args, **{**kwargs, "duration_minutes": minutes, "observer": observe})


match.simulate_match = short
import l100a1_ombre as ombre  # noqa: E402
import l100c_apres as l100c  # noqa: E402
from v2engine.gardien import FACE_STOPPED_MPS  # noqa: E402
from scripts import diagnostic_face_a_face as new  # noqa: E402

if len(sys.argv) > 4:
    sys.stdout = open(os.path.join(sys.argv[4], f"face-{i}.txt"), "w", encoding="utf-8")
keep = True
row, keep = new.play(i), False
box, Known = [], l100c.Probe
l100c.Probe = lambda: box.append(Known()) or box[0]
l100c.play(i)
old = [s for s in box[0].shots if s["face"]]
mine = sorted((s["joueur"], s["arrete"], round(s["but_m"], 1), round(s["profondeur_m"], 1)) for s in row["tirs"] if s["face"])
his = sorted((s["tireur"], s["vitesse"] < FACE_STOPPED_MPS, round(round(s["distance"], 2), 1), round(round(s["profondeur"], 2), 1)) for s in old)
print(f"graine {i}, tirs en face-à-face : {len(mine)} et {len(his)}, {'identiques' if mine == his else 'DIFFÉRENTS'}")
fallen = [sorted(s["joueur"] for s in row["tirs"] if s["face"] and s["au_sol"]), sorted(s["tireur"] for s in old if s["au sol"])]
print(f"graine {i}, gardien au sol au tir : {len(fallen[0])} et {len(fallen[1])}, {'identiques' if fallen[0] == fallen[1] else 'DIFFÉRENTS'}")
probe, clubs = ombre.Crossed(), new.load_clubs(new.CLUBS_PATH, "Ligue 1")
random.seed(new.AUDIT_SEED + i)
trace = match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], observer=probe.tick)
crossed = [sorted((p["porteur"], p["traverse_m"], p["sur_ligne"], p["plonge"], p["au_sol"]) for p in row["possessions"] if p["traverse_m"] is not None),
           sorted((p["porteur"], p["traverse_m"], p["traverse_sur_ligne"], p["plonge"], p["au_sol"]) for p in probe.end(trace.events) if p["traverse_m"] is not None)]
print(f"graine {i}, gardien traversé : {len(crossed[0])} et {len(crossed[1])}, {'identiques' if crossed[0] == crossed[1] else 'DIFFÉRENTS'}")
events = trace.events
everything = [("possession", p["fin_s"], p) for p in row["possessions"]] + [("tir", s["minute"] * 60.0, s) for s in row["tirs"]] + [("plongeon", d["s"], d) for d in row["plongeons"]]
for kind, at, case in random.Random(7).sample(everything, min(cases, len(everything))):
    print(f"\n{kind} à {at:.1f} s : {case}")
    who, keeper = case.get("porteur", case.get("joueur")), case.get("gardien")
    for now_s, holder, ball, speed, z, players, restart in raw:
        if at - 0.65 <= now_s <= at + 0.75 or (at < now_s < at + 7.0 and abs(now_s * 2 - round(now_s * 2)) < 1e-6):
            a, k = players.get(who), players.get(keeper)
            print(f"  {now_s:.1f} s ballon ({ball.x:.1f} ; {ball.y:.1f}) z {z:.1f} v ({speed[0]:.1f} ; {speed[1]:.1f}) à {holder} {restart or ''}"
                  + (f" ; {who} ({a[2].x:.1f} ; {a[2].y:.1f})" if a else "") + (f" ; gardien ({k[2].x:.1f} ; {k[2].y:.1f}) {k[3]:.2f} m/s" if k else "")
                  + (f" ; écart {math.dist((a[2].x, a[2].y), (k[2].x, k[2].y)):.2f} m" if a and k else ""))
    for e in events:
        if at - 5.0 <= e.minute * 60.0 <= at + 6.0:
            print(f"    {e.minute * 60.0:.1f} s {e.kind} {e.player} {e.detail} {e.other}")
