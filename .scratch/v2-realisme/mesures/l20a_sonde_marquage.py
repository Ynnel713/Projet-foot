r"""Sonde du `L20a` (étape 1, base, mesure seule) : le receveur d'une passe s'ouvre-t-il vers le but malgré un adversaire
au contact dans son dos, et où est son marqueur attitré à la réception ? Lecture seule, aucun tirage ajouté.

Définitions (ticket `L20a`, étape 1, écrites avant la série) :
- population : réceptions des passes visées (`ReceptionEvent.intended`), receveur joueur de champ ;
- adversaire au contact dans le dos : adversaire de champ à `TACKLE_RADIUS_M` ou moins du receveur, du côté du but que le
  receveur attaque ((adversaire - receveur) . (but attaqué - receveur) > 0), positions lues au pas de la réception ;
- marqueur attitré : défenseur dont l'affectation `MARQUAGE` vise le receveur au dernier `DefensiveRoles.update` avec un
  porteur avant la réception (départ de la passe : pendant le vol, aucune affectation) ; sa distance au receveur et son côté à la réception ;
- type de réception : `ReceptionEvent.kind` (lu au contact, avant toute orientation).
H-a : parmi les réceptions avec contact dans le dos, part dos au jeu ; règle contre 50 %, intervalle par grappes.

Usage (PC) :
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l20a_sonde_marquage.py 100 --processus 18 --json f.json \
      --empreintes .scratch\v2-realisme\mesures\L185-couvert-100.json
  analyse seule : ... --analyse f.json [--empreintes ...] ; autotest : ... --autotest"""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
sys.path.insert(1, os.path.abspath(os.path.join(HERE, "..", "..", "..", "src")))
sys.path.insert(2, HERE)

import scripts.processus  # noqa: E402,F401  (en premier : un seul fil de calcul numérique, L159)

import argparse  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import random  # noqa: E402
import statistics  # noqa: E402
import time  # noqa: E402
from collections import Counter  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import defense as defense_module  # noqa: E402
from v2engine import match  # noqa: E402
from v2engine.defense import MARQUAGE  # noqa: E402
from v2engine.geometry import Vec2  # noqa: E402
from v2engine.match import TACKLE_RADIUS_M  # noqa: E402
from v2engine.reception import attacking_goal  # noqa: E402

FORWARDS = ("BU", "ATT")
TOL_S = 0.15  # appariement au pas du moteur (0,1 s) : tolérance de lecture, pas une loi


def behind(opponent: Vec2, receiver: Vec2, goal: Vec2) -> bool:
    """`opponent` est-il du côté du but que le receveur attaque (dans son dos quand il fait face au passeur) ?"""
    a, b = opponent - receiver, goal - receiver
    return a.x * b.x + a.y * b.y > 0.0


def contact_behind(receiver, opponents) -> tuple[bool, float]:
    """(un adversaire au contact dans le dos, distance du plus proche adversaire)."""
    goal = attacking_goal(receiver.team)
    near = math.inf
    hit = False
    for o in opponents:
        d = o.position.distance_to(receiver.position)
        near = min(near, d)
        if d <= TACKLE_RADIUS_M and behind(o.position, receiver.position, goal):
            hit = True
    return hit, near


class Probe:
    def __init__(self) -> None:
        self.markers: dict[str, str] = {}  # receveur -> marqueur attitré (dernier update)
        self.prev_holder = None
        self.rows: list[list] = []  # [instant, receveur, contact, plus proche, marqueur (dist, côté but) ou None]

    def update(self, real):
        probe = self

        def wrapped(self, players, ball, bloc, now_s, situations=None, memory=None):
            real(self, players, ball, bloc, now_s, situations, memory)
            if ball.holder is not None:  # marqueurs lus avec un porteur : au départ de la passe (pendant le vol, aucun)
                probe.markers = {a.mate: n for n, a in self.assignments.items() if a.role == MARQUAGE}
        return wrapped

    def observer(self, now_s, players, ball, scoring_team) -> None:
        holder = ball.holder
        if holder is not None and holder != self.prev_holder and ball.receiving:
            rec = next((p for p in players if p.name == holder), None)
            if rec is not None and rec.poste != "GK":
                opponents = [p for p in players if p.team != rec.team and p.poste != "GK"]
                hit, near = contact_behind(rec, opponents)
                mk = self.markers.get(rec.name)
                marker = None
                if mk is not None:
                    m = next((p for p in players if p.name == mk), None)
                    if m is not None:
                        marker = [round(m.position.distance_to(rec.position), 3),
                                  behind(m.position, rec.position, attacking_goal(rec.team))]
                self.rows.append([round(now_s, 3), rec.name, hit, round(near, 3), marker])
        self.prev_holder = holder


def play(i: int) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    cls = defense_module.DefensiveRoles
    real = cls.update
    cls.update = probe.update(real)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=90.0, observer=probe.observer)
    finally:
        cls.update = real
    # appariement : réception tracée <-> pas observé (même joueur, même instant à TOL_S près)
    by_player: dict[str, list] = {}
    for r in probe.rows:
        by_player.setdefault(r[1], []).append(r)
    out, missing = [], 0
    for ev in trace.receptions:
        if not ev.intended or ev.poste == "GK":
            continue
        t = ev.minute * 60.0
        cand = [r for r in by_player.get(ev.player, []) if abs(r[0] - t) <= TOL_S]
        if not cand:
            missing += 1
            continue
        r = min(cand, key=lambda r: abs(r[0] - t))
        out.append([ev.poste, ev.kind, bool(ev.oriented), r[2], r[3], r[4]])
    return {"match": i, "empreinte": fingerprint(trace), "réceptions": out, "non appariées": missing,
            "témoins": {"buts": trace.home_goals + trace.away_goals, "tirs": len(trace.shots)}}


# --- lecture -------------------------------------------------------------------------------------------------------

def _cluster(pairs):
    K, N, g = sum(k for k, _ in pairs), sum(n for _, n in pairs), len(pairs)
    if not N or g < 2:
        return math.nan, math.nan, math.nan
    p, nbar = K / N, N / g
    var = sum((k - p * n) ** 2 for k, n in pairs) / (g * (g - 1) * nbar * nbar)
    h = 1.96 * math.sqrt(var)
    return p, p - h, p + h


def _fmt(t) -> str:
    p, lo, hi = t
    return "—" if math.isnan(p) else f"{100 * p:5.1f} % [{100 * lo:5.1f} ; {100 * hi:5.1f}]"


def _q(v) -> str:
    v = sorted(v)
    return " / ".join(f"{v[int(x * (len(v) - 1))]:.2f}" for x in (0.25, 0.5, 0.75)) if v else "—"


def analyse(results: list[dict], prints: str | None = None) -> None:
    n = len(results)
    print(f"matchs : {n}")
    print("== 0. validité de l'instrument")
    if prints:
        with open(prints, encoding="utf-8") as f:
            data = json.load(f)
        rows = data["matchs"] if isinstance(data, dict) else data
        ref = {m["match"]: m["empreinte"] for m in rows}
        same = sum(1 for m in results if ref.get(m["match"]) == m["empreinte"])
        print(f"   empreintes identiques à la référence ({os.path.basename(prints)}) : {same} / {n}")
    tot = sum(len(m["réceptions"]) for m in results)
    miss = sum(m["non appariées"] for m in results)
    print(f"   réceptions visées de joueurs de champ : {tot / n:.1f} par match ; appariées "
          f"{100 * tot / max(1, tot + miss):.3f} % (seuil ≥ 99 %)")
    contact = [r for m in results for r in m["réceptions"] if r[3]]
    print(f"   réceptions avec un adversaire au contact dans le dos : {len(contact)} (seuil de lecture ≥ 1 000)")

    print("\n== H-a (receveur) : parmi les réceptions avec contact dans le dos, part dos au jeu")
    ha = _cluster([(sum(1 for r in m["réceptions"] if r[3] and r[1] == "dos au jeu"),
                    sum(1 for r in m["réceptions"] if r[3])) for m in results])
    print(f"   dos au jeu : {_fmt(ha)}   <- critère déclaré")
    if len(contact) < 1000:
        issue = "ambiguë (moins de 1 000 réceptions avec contact)"
    else:
        issue = "positive" if ha[2] < 0.5 else ("négative" if ha[1] > 0.5 else "ambiguë")
    print(f"   ISSUE H-a (règle écrite avant la série) : {issue}")
    for k in ("de face", "de profil"):
        print(f"   {k:9s} : {_fmt(_cluster([(sum(1 for r in m['réceptions'] if r[3] and r[1] == k), sum(1 for r in m['réceptions'] if r[3])) for m in results]))}")
    print(f"   sans contact dans le dos, dos au jeu : "
          f"{_fmt(_cluster([(sum(1 for r in m['réceptions'] if not r[3] and r[1] == 'dos au jeu'), sum(1 for r in m['réceptions'] if not r[3])) for m in results]))}")

    print("\n== information")
    groups = (("avant-centre (BU, ATT)", lambda r: r[0] in FORWARDS), ("autres postes", lambda r: r[0] not in FORWARDS),
              ("tous", lambda r: True))
    for lab, pred in groups:
        c = _cluster([(sum(1 for r in m["réceptions"] if pred(r) and r[3]), sum(1 for r in m["réceptions"] if pred(r)))
                      for m in results])
        d = _cluster([(sum(1 for r in m["réceptions"] if pred(r) and r[1] == "dos au jeu"),
                       sum(1 for r in m["réceptions"] if pred(r))) for m in results])
        o = _cluster([(sum(1 for r in m["réceptions"] if pred(r) and r[3] and r[2]),
                       sum(1 for r in m["réceptions"] if pred(r) and r[3])) for m in results])
        k = sum(1 for m in results for r in m["réceptions"] if pred(r))
        print(f"   {lab:22s} : {k / n:6.1f} réceptions par match ; contact dans le dos {_fmt(c)} ; dos au jeu {_fmt(d)} ;"
              f" orientées malgré le contact {_fmt(o)}")
    per = Counter(r[0] for m in results for r in m["réceptions"])
    print("   par poste (réceptions par match ; contact ; dos au jeu) : " + " ; ".join(
        f"{p} {per[p] / n:.1f} ; {100 * sum(1 for m in results for r in m['réceptions'] if r[0] == p and r[3]) / per[p]:.1f} % ; "
        f"{100 * sum(1 for m in results for r in m['réceptions'] if r[0] == p and r[1] == 'dos au jeu') / per[p]:.1f} %"
        for p in sorted(per)))
    marked = [r for m in results for r in m["réceptions"] if r[5] is not None]
    allr = [r for m in results for r in m["réceptions"]]
    print(f"\n   passes vers un receveur marqué (MARQUAGE) : {100 * len(marked) / max(1, len(allr)):.1f} % des réceptions "
          f"({len(marked) / n:.1f} par match)")
    if marked:
        print(f"   distance du marqueur à la réception (m) : {_q([r[5][0] for r in marked])} ; au contact (≤ 1,5 m) "
              f"{100 * sum(1 for r in marked if r[5][0] <= TACKLE_RADIUS_M) / len(marked):.1f} % ; côté but "
              f"{100 * sum(1 for r in marked if r[5][1]) / len(marked):.1f} % ; au contact ET côté but "
              f"{100 * sum(1 for r in marked if r[5][0] <= TACKLE_RADIUS_M and r[5][1]) / len(marked):.1f} %")
        fw = [r for r in marked if r[0] in FORWARDS]
        if fw:
            print(f"   avant-centre marqué : distance {_q([r[5][0] for r in fw])} m ; au contact côté but "
                  f"{100 * sum(1 for r in fw if r[5][0] <= TACKLE_RADIUS_M and r[5][1]) / len(fw):.1f} % ; dos au jeu "
                  f"{100 * sum(1 for r in fw if r[1] == 'dos au jeu') / len(fw):.1f} %")
    print(f"   plus proche adversaire à la réception (m), tous : {_q([r[4] for r in allr if math.isfinite(r[4])])}")
    w = [m["témoins"] for m in results]
    print(f"   témoins (moteur inchangé) : buts {statistics.fmean(x['buts'] for x in w):.2f}, tirs "
          f"{statistics.fmean(x['tirs'] for x in w):.1f} par match")


def autotest() -> None:
    from v2engine.movement import PlayerState

    def pl(name, team, x, y):
        return PlayerState(name=name, team=team, poste="DC", position=Vec2(x, y), velocity=Vec2(0.0, 0.0), pace=55.0,
                           acceleration=55.0, stamina=55.0, home_target=Vec2(x, y), attributes={})
    rec = pl("r", "home", 70.0, 34.0)  # « home » attaque vers x = 105
    a = contact_behind(rec, [pl("d", "away", 71.0, 34.0)])[0]  # côté but, à 1 m : dans le dos
    b = contact_behind(rec, [pl("d", "away", 69.0, 34.0)])[0]  # côté passeur, à 1 m : devant lui
    print(f"   adversaire à 1 m côté but : contact dans le dos={a} -> {'OK' if a else 'ÉCHEC'}")
    print(f"   adversaire à 1 m côté passeur : contact dans le dos={b} -> {'OK' if not b else 'ÉCHEC'}")
    assert a and not b


def main(argv: list[str]) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=2)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--json")
    parser.add_argument("--analyse")
    parser.add_argument("--empreintes")
    parser.add_argument("--autotest", action="store_true")
    args = parser.parse_args(argv)
    print("autotest (contact dans le dos) :")
    autotest()
    if args.autotest:
        return
    if args.analyse:
        with open(args.analyse, encoding="utf-8") as f:
            analyse(json.load(f), args.empreintes)
        return
    started = time.perf_counter()
    indices = list(range(args.debut, args.debut + args.matchs))
    workers = max(1, min(args.processus, args.matchs))
    if workers == 1:
        results = [play(i) for i in indices]
    else:
        with ProcessPoolExecutor(workers) as pool:
            results = list(pool.map(play, indices))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False)
    analyse(results, args.empreintes)
    print(f"durée : {(time.perf_counter() - started) / 60.0:.1f} min")


if __name__ == "__main__":
    main(sys.argv[1:])
