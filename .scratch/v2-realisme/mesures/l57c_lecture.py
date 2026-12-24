"""L57c : lecture du relevé de `l57c_sonde.py` selon le contrat du ticket (écrit avant la série).
  .venv\\Scripts\\python.exe .scratch\\v2-realisme\\mesures\\l57c_lecture.py F [BANC]   (BANC : buts par match comparés)
"""
import json
import math
import random
import sys
from collections import Counter

import l57_sonde as s
import l57_reel as reel

# familles de `l57b_drops.py`, recopiées : ce script lit ses arguments à l'import
FAMILLES = (("joueur lancé (5 m/s ou plus), plus vite que le ballon", lambda r: r["vj"] >= 5.0 and r["vj"] > r["v"]),
            ("ballon très plongeant (7 m/s ou plus vers le bas)", lambda r: r["vz"] <= -7.0), ("autres", lambda r: True))
ms = json.load(open(sys.argv[1], encoding="utf-8"))["matchs"]
if len(sys.argv) > 2:
    bench = json.load(open(sys.argv[2], encoding="utf-8"))["par match"]
    same = {"buts": lambda m: m["buts"] == bench["buts par match"][m["match"]],
            "duels aériens": lambda m: m["duels"] == bench["duels aériens par match"][m["match"]],
            "tirs, penaltys compris": lambda m: m["tirs"] == 2 * bench["tirs par équipe"][m["match"]] + bench["penaltys par match"][m["match"]]}
    print("mêmes matchs que le banc :", " ; ".join(f"{k} {sum(map(f, ms))} sur {len(ms)}" for k, f in same.items()))


def gap(which, f, a, b):
    """Écart de la part `f` entre les cas `a` et les cas `b`, intervalle par match."""
    rows = [([float(f(r)) for r in m[which] if a(r)], [float(f(r)) for r in m[which] if b(r)]) for m in ms]
    rng, vals = random.Random(20261223), []

    def diff(pick):
        x, y = [v for r in pick for v in r[0]], [v for r in pick for v in r[1]]
        return sum(x) / len(x) - sum(y) / len(y) if x and y else math.nan
    for _ in range(1000):
        vals.append(diff([rows[rng.randrange(len(rows))] for _ in rows]))
    vals = sorted(v for v in vals if not math.isnan(v))
    return f"{diff(rows):+.3f} [{vals[int(0.025 * len(vals))]:+.3f} ; {vals[int(0.975 * len(vals)) - 1]:+.3f}]" if vals else "—"


def live(r):
    return r["fin"]["q"] != "arrêt"


def judged(r):  # jeu courant, geste possible, second ballon vu
    return live(r) and r["geste"] != "aucun" and bool(r.get("joueurs"))


def won(r):
    return judged(r) and r["fin"]["nous"]


def lost(r):
    return judged(r) and not r["fin"]["nous"]


def camp(r, winners):  # candidats : ni gagnant du duel (jamais relevé), ni perdant du duel, ni toucheur
    return [p for p in r["joueurs"] if p["gagnant"] == winners and not p["perdant_duel"] and not p["touche"]]


def can(r, winners, i=1):
    return any(p["a"][i] for p in camp(r, winners))


def quantiles(rows):
    v = sorted(rows)
    return " / ".join(f"{v[int(q * (len(v) - 1))]:.1f}" for q in (0.1, 0.25, 0.5, 0.75, 0.9)) if v else "—"


second = [r for m in ms for r in m["second"]]
print(f"\n== Partie 1 : {len(second)} duels ({len(second) / len(ms):.2f} par match) ; arrêts {sum(not live(r) for r in second)} ; "
      f"sans geste possible {sum(r['geste'] == 'aucun' for r in second)} ; jugés {sum(map(judged, second))}")
valid = lambda r: lost(r) and not r["gardien"]  # noqa: E731
print("VALIDATION, vrais toucheurs de champ du camp perdant, délai nul (90 % ou plus) :",
      s.ci(ms, "second", lambda r: any(p["touche"] and p["nul"] for p in r["joueurs"]), valid))
print("  les mêmes, délai de réaction compris (sans seuil) :", s.ci(ms, "second", lambda r: any(p["touche"] and p["a"][1] for p in r["joueurs"]), valid))
print("second ballon au gagnant :", s.ci(ms, "second", lambda r: r["fin"]["nous"], judged), "(réel 0.450)")
for label, k in (("tous", won), ("remise", lambda r: won(r) and r["geste"] == "pass"), ("dégagement", lambda r: won(r) and r["geste"] == "clearance"),
                 ("tir", lambda r: won(r) and r["geste"] == "shot"), ("contrôle", lambda r: won(r) and r["geste"] == "contrôle")):
    print(f"JUGÉ, repris par le gagnant, {label} : camp perdant arrivable", s.ci(ms, "second", lambda r: can(r, False), k),
          "; G1 camp gagnant", s.ci(ms, "second", lambda r: can(r, True), k),
          "; G1 - perdant", s.ci(ms, "second", lambda r: float(can(r, True)) - can(r, False), k))
    print("    t1 - 0,1 s", s.ci(ms, "second", lambda r: can(r, False, 0), k), "; t1 + 0,1 s", s.ci(ms, "second", lambda r: can(r, False, 2), k),
          "; toute la trajectoire", s.ci(ms, "second", lambda r: any(p["traj"] for p in camp(r, False)), k),
          "; G2 toucheur avec délai", s.ci(ms, "second", lambda r: any(p["touche"] and p["a"][1] for p in r["joueurs"]), lambda r: k(r) and not r["gardien"]))
print("symétrie, repris par le perdant : camp gagnant arrivable", s.ci(ms, "second", lambda r: can(r, True), lost),
      "; camp perdant hors toucheur", s.ci(ms, "second", lambda r: can(r, False), lost))
near = lambda r, w: min((p["d0"] for p in r["joueurs"] if p["gagnant"] == w and not p["perdant_duel"]), default=99.0)  # noqa: E731
print("repris par le gagnant, plus proche de P à t0 (m), toucheur compris : gagnant", s.ci(ms, "second", lambda r: near(r, True), won),
      "; perdant", s.ci(ms, "second", lambda r: near(r, False), won))
print("  arrivables du camp perdant : ont chassé le ballon", s.ci(ms, "second", lambda r: any(p["chasse"] for p in camp(r, False) if p["a"][1]),
                                                                 lambda r: won(r) and can(r, False)))
for g in ("pass", "clearance", "shot", "contrôle"):
    k = lambda r, g=g: judged(r) and r["geste"] == g  # noqa: E731
    print(f"geste {g} : {sum(map(k, second)) / len(ms):.2f} par match ; au gagnant", s.ci(ms, "second", lambda r: r["fin"]["nous"], k),
          "; en 0,2 s ou moins", s.ci(ms, "second", lambda r: r["fin"]["dt"] <= 0.201, k))
k = lambda r: judged(r) and r["geste"] == "pass"  # noqa: E731
print("remise touchée d'abord par le joueur visé :", s.ci(ms, "second", lambda r: r["qui"] == r["cible"], k))
for label, k in (("au gagnant", won), ("au perdant", lost)):
    print(f"durée jusqu'au second ballon (s), P10/25/50/75/90, {label} : moteur", quantiles([r["fin"]["dt"] for r in second if k(r)]),
          "; en 0,2 s ou moins", s.ci(ms, "second", lambda r: r["fin"]["dt"] <= 0.201, k))
real = [reel.one(str(p)) for p in sorted(reel.ROOT.glob("*.json"))]
rows = [r for m in real for r in m["second"] if not r["arret"]]
for label, w in (("au gagnant", True), ("au perdant", False)):
    got = [r["dt"] for r in rows if r["nous"] == w]
    print(f"  réel ({len(real)} matchs), {label} :", quantiles(got), f"; en 0,2 s ou moins {sum(d <= 0.201 for d in got) / max(len(got), 1):.3f}")

lone = [r for m in ms for r in m["lone"]]
mate = lambda r: r["notre"] and not r["receveur"]  # noqa: E731
print(f"\n== Partie 2 : {len(lone)} têtes d'un joueur seul sans descente possible ; de son équipe, non visé : {sum(map(mate, lone))} ;",
      "gestes", dict(Counter(r["geste"] for r in lone if mate(r))), "; arrêts", sum(mate(r) and not live(r) for r in lone),
      "dont tirs", sum(mate(r) and not live(r) and r["geste"] == "shot" for r in lone))
mine = lambda r: r["fin"]["nous"]  # noqa: E731
print("JUGÉ, son équipe ensuite, tirs exclus :", s.ci(ms, "lone", mine, lambda r: mate(r) and live(r) and r["geste"] != "shot"),
      "(base 0.952 [0.916 ; 0.981], seuils 0.68 et 0.916)")
for label, k in (("remise", lambda r: mate(r) and r["geste"] == "pass"), ("dégagement", lambda r: mate(r) and r["geste"] == "clearance"),
                 ("receveur visé", lambda r: r["receveur"]), ("ballon adverse", lambda r: not r["notre"])):
    print(f"  {label} :", s.ci(ms, "lone", mine, lambda r: k(r) and live(r) and r["geste"] != "shot"))

drops = [r for m in ms for r in m["drops"]]
gone = lambda r: r["fin"]["q"] == "eux"  # noqa: E731
chosen = lambda r: not r.get("aucun")  # noqa: E731
seen = lambda r: chosen(r) and r.get("s_eux") is not None and r["s_eux"] < r["s_poitrine"]  # noqa: E731
print(f"\n== Partie 3 : {len(drops)} laissés descendre, dont sans geste possible {sum(not chosen(r) for r in drops)} ; "
      f"perdus à l'adversaire {sum(gone(r) and chosen(r) for r in drops)} (par choix)")
print("JUGÉ, perdus : prévisibles", s.ci(ms, "drops", seen, lambda r: gone(r) and chosen(r)), "; non perdus : prévisibles",
      s.ci(ms, "drops", seen, lambda r: not gone(r) and chosen(r)), "; écart",
      gap("drops", seen, lambda r: gone(r) and chosen(r), lambda r: not gone(r) and chosen(r)))
print("part perdue : prévisible", s.ci(ms, "drops", gone, lambda r: seen(r) and chosen(r)), "; non prévisible",
      s.ci(ms, "drops", gone, lambda r: not seen(r) and chosen(r)), "; après une tête jouée seul (sans descente possible)",
      s.ci(ms, "lone", lambda r: r["fin"]["q"] == "eux", lambda r: live(r) and r["geste"] != "shot"))


def why(r):  # descriptif ; « hors de portée » au rayon ordinaire, le receveur visé en a un plus grand (`match._reach_radius`)
    if not chosen(r):
        return "aucun geste possible"
    if seen(r):
        return "prévisible"
    step = max(0, math.ceil(r["s_poitrine"] / 0.1 - 1e-9) - 1)
    if step < len(r["pas"]) and r["pas"][step][0] > s.match.CONTROL_RADIUS_M:
        return "hors de portée à la poitrine"
    return "autre"


print("classement des perdus :", dict(Counter(why(r) for r in drops if gone(r))))
rest = drops
for name, f in FAMILLES:
    got, rest = [r for r in rest if f(r)], [r for r in rest if not f(r)]
    print(f"  {name} : {len(got)} ; perdus {sum(map(gone, got))} ({sum(map(gone, got)) / max(len(got), 1):.1%})", dict(Counter(why(r) for r in got if gone(r))))
for label, k in (("receveur visé", lambda r: r["receveur"]), ("de son équipe, non visé", mate), ("ballon adverse", lambda r: not r["notre"])):
    print(f"  {label} : repris par lui", s.ci(ms, "drops", lambda r: r["fin"]["q"] == "lui", k), "; perdu", s.ci(ms, "drops", gone, k))
per = sum(mate(r) and live(r) and r["geste"] != "shot" for r in lone) / len(ms)
print(f"  têtes jugées en partie 2 : {per:.2f} par match")
print(f"\nbuts {sum(m['buts'] for m in ms) / len(ms):.2f} ; tirs {sum(m['tirs'] for m in ms) / len(ms):.2f}")
