r"""Sonde du `L184b` (étape 2a, mesure seule) : les lancements du pressing d'équipe sur passe en retrait et sur
réception en reculant atteignent-ils le receveur ? Extension de la sonde du `L184` (`l184_sonde_cycle_pressing`, sous-classe :
ses lectures et sa validité restent identiques). Lecture seule, aucun tirage ajouté (`arrival_time_s`, `reaction_delay_s`,
`possession.pressure` sont des fonctions pures).

Définitions (ticket `L184b`, section 2a, écrites avant la série) :
- lancement mesuré = lancement classé « passe en retrait » ou « réception en reculant » par la sonde du `L184`, relances
  comprises ; receveur = porteur lu par `_watch_triggers` à cet instant ;
- A. temps de garde observé = de l'instant du lancement jusqu'au premier pas où le receveur n'est plus le porteur (ballon
  parti de ses pieds, dépossédé) ou où le ballon est mort ; arrivée = min, sur les joueurs de champ de l'équipe qui presse,
  de `arrival_time_s(p, position du receveur)` + `reaction_delay_s(p)` ; marge = arrivée - garde ; atteignable si
  marge <= 0 ; sensibilité sans délai de réaction ;
- temps actif ouvert par un lancement = pas de T_act (définition du `L184` : fenêtre ouverte face à un porteur ou une passe
  adverse) pendant lesquels ce lancement est le dernier de l'équipe (c'est lui qui tient la fenêtre ouverte) ;
- part non atteignable = temps actif des lancements mesurés non atteignables / temps actif des lancements mesurés à garde
  définie ; intervalle à 95 % par grappes (match) ;
- B. receveur dos au jeu = produit scalaire de `facing` et de la direction vers son propre but > 0 ;
- C. information : passes en retrait de 3 m ou plus observées et part qui déclenche ; tiers du terrain (vu de l'équipe
  qui presse) ; récupération par l'équipe qui presse pendant que le lancement tient la fenêtre ouverte ; pression
  (`possession.pressure`) ; temps de décision restant du receveur au lancement (`ball.next_decision_s`).

Usage (PC) :
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l184b_sonde_atteinte.py 100 --processus 18 --json f.json \
      --empreintes .scratch\v2-realisme\mesures\L183b-couche-100.json
  analyse seule : ... --analyse f.json [--empreintes ...] ; autotest (D5 du L184 et marge) : ... --autotest"""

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

import l08b_sonde_equipes as l08b  # noqa: E402
import l184_sonde_cycle_pressing as base  # noqa: E402
from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import defense as defense_module  # noqa: E402
from v2engine import match  # noqa: E402
from v2engine.anticipation import reaction_delay_s  # noqa: E402
from v2engine.defense import BACKWARD_PASS_M, arrival_time_s, own_goal  # noqa: E402
from v2engine.geometry import PITCH_LENGTH_M, Vec2  # noqa: E402
from v2engine.movement import PlayerState  # noqa: E402
from v2engine.possession import pressure  # noqa: E402

MEASURED = ("passe en retrait", "réception en reculant")
THIRD_LABELS = ("haut", "médian", "bas")  # vu de l'équipe qui presse : haut = près du but du receveur
EPS = base.EPS


def reach_times(defenders, point: Vec2) -> tuple[float, float]:
    """(arrivée avec délai de réaction, arrivée sans) du plus rapide des `defenders` vers `point`."""
    return (min(arrival_time_s(p, point) + reaction_delay_s(p) for p in defenders),
            min(arrival_time_s(p, point) for p in defenders))


def margin_s(defenders, point: Vec2, keep_s: float, with_reaction: bool = True) -> float:
    """Marge A : arrivée du plus rapide (délai de réaction compris ou non) moins le temps de garde ; <= 0 : atteignable."""
    arr, arr0 = reach_times(defenders, point)
    return (arr if with_reaction else arr0) - keep_s


class Record:
    __slots__ = ("cls", "t0", "receiver", "arr", "arr0", "keep", "tact", "recovered", "back", "third", "press",
                 "decision")

    def __init__(self, cls: str, t0: float) -> None:
        self.cls, self.t0 = cls, t0
        self.receiver = None
        self.arr = self.arr0 = self.keep = self.back = self.third = self.press = self.decision = None
        self.tact, self.recovered = 0, False

    def row(self) -> list:
        return [self.cls, self.arr, self.arr0, self.keep, self.tact, self.recovered, self.back, self.third,
                self.press, self.decision]


class Probe(base.Probe):
    def __init__(self) -> None:
        self.recs: dict[str, list[Record]] = {"home": [], "away": []}
        self.cur: dict[str, Record | None] = {"home": None, "away": None}
        self.watch: list[Record] = []
        self.ctx = None  # (holder, ball, players) lus dans `_watch_triggers` au lancement
        self.last_seen = None  # (nom, équipe, progression) du porteur au pas précédent (C1)
        self.last_launch = {"home": (None, None), "away": (None, None)}  # (instant, classe)
        self.cc = Counter()
        super().__init__()

    def _reset(self) -> None:
        super()._reset()
        if hasattr(self, "watch"):
            for r in self.watch:
                self.cc["garde non définie (mi-temps)"] += 1
            self.watch = []
            self.cur = {"home": None, "away": None}
            self.last_seen = None

    def inner(self, real):
        """Appelée par l'enveloppe du `L184` à la place de `start_team_press` : lit le contexte du déclencheur."""
        probe = self

        def wrapped(roles, team, players, now_s, excluded=frozenset()):
            frame = sys._getframe(2)  # 1 : enveloppe du L184 ; 2 : appelant du moteur
            loc = frame.f_locals if frame.f_code.co_name == "_watch_triggers" else {}
            probe.ctx = (loc.get("holder"), loc.get("ball"), players)
            real(roles, team, players, now_s, excluded)
        return wrapped

    def launch(self, team, now_s, cls, both, passer, active) -> None:
        super().launch(team, now_s, cls, both, passer, active)
        rec = Record(cls, now_s)
        self.cur[team] = rec
        self.last_launch[team] = (now_s, cls)
        holder, ball, players = self.ctx if self.ctx else (None, None, [])
        self.ctx = None
        if cls not in MEASURED:
            return
        self.recs[team].append(rec)
        if holder is None:
            self.cc["lancement mesuré sans receveur lu"] += 1
            return
        defenders = [p for p in players if p.team == team and p.poste != "GK"]
        rec.receiver = holder.name
        rec.arr, rec.arr0 = reach_times(defenders, holder.position)
        own = own_goal(holder.team)
        to_own = own - holder.position
        rec.back = holder.facing.x * to_own.x + holder.facing.y * to_own.y > 0.0
        progress = abs(holder.position.x - own.x)  # distance du receveur à son but
        rec.third = 0 if progress < PITCH_LENGTH_M / 3.0 else (1 if progress < 2.0 * PITCH_LENGTH_M / 3.0 else 2)
        rec.press = pressure(holder, [p for p in players if p.team == team])
        if ball is not None:
            rec.decision = ball.next_decision_s - now_s
        self.watch.append(rec)

    def step(self, roles, players, ball, now_s, situations) -> None:
        super().step(roles, players, ball, now_s, situations)
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        receiver = None
        if holder is None and ball.receiver:
            receiver = next((p for p in players if p.name == ball.receiver), None)
            if receiver is not None and ball.last_pass_team != receiver.team:
                receiver = None
        dead = ball.restart is not None
        # A. temps de garde des receveurs suivis
        keep = []
        for r in self.watch:
            if dead or ball.holder != r.receiver:
                r.keep = round(now_s - r.t0, 6)
            else:
                keep.append(r)
        self.watch = keep
        for d in ("home", "away"):
            rec = self.cur[d]
            if rec is None or roles.trigger_until.get(d, -1e9) <= now_s:
                continue
            if dead:
                continue
            if (holder is not None and holder.team != d) or (receiver is not None and receiver.team != d):
                rec.tact += 1
            elif holder is not None and holder.team == d:
                rec.recovered = True
        # C1. passes en retrait de 3 m ou plus observées (changement de porteur dans une équipe)
        if holder is not None and not dead:
            own = own_goal(holder.team)
            progress = abs(holder.position.x - own.x)
            prev = self.last_seen
            if prev is not None and prev[1] == holder.team and prev[0] != holder.name \
                    and progress < prev[2] - BACKWARD_PASS_M:
                d = base._other(holder.team)
                self.cc[f"{d} retraits observés"] += 1
                t, c = self.last_launch[d]
                self.cc[f"{d} retraits qui déclenchent"] += t is not None and abs(t - now_s) < EPS
            self.last_seen = (holder.name, holder.team, progress)

    def close(self) -> None:
        super().close()
        for r in self.watch:
            self.cc["garde non définie (fin de match)"] += 1
        self.watch = []


def play(i: int) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe, teams = Probe(), l08b.Probe()
    cls = defense_module.DefensiveRoles
    real = (cls.update, cls.start_team_press)
    cls.update = probe.update(real[0])
    cls.start_team_press = probe.start_team_press(probe.inner(real[1]))
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=90.0, observer=teams.observer)
    finally:
        cls.update, cls.start_team_press = real
    probe.close()
    teams.close(trace)
    return {"match": i, "empreinte": fingerprint(trace),
            "équipes": {side: dict(probe.c[side]) for side in ("home", "away")},
            "épisodes": probe.episodes,
            "ppda": {k: teams.c["home"][k] + teams.c["away"][k] for k in ("passes adverses zone",
                                                                         "actions défensives zone")},
            "témoins": {"buts": trace.home_goals + trace.away_goals, "tirs": len(trace.shots)},
            "lancements mesurés": {side: [r.row() for r in probe.recs[side]] for side in ("home", "away")},
            "compteurs 2a": dict(probe.cc)}


# --- lecture -------------------------------------------------------------------------------------------------------

def _rows(m, classes=MEASURED):
    return [r for s in ("home", "away") for r in m["lancements mesurés"][s] if r[0] in classes]


def _share(results, num, den):
    """Part par grappes : num(r) et den(r) poids par ligne, sommés par match."""
    pairs = [(sum(num(r) for r in _rows(m)), sum(den(r) for r in _rows(m))) for m in results]
    return base._cluster(pairs)


def analyse(results: list[dict], prints: str | None = None) -> None:
    base.analyse(results, prints)
    n = len(results)
    teams = 2 * n
    cc = Counter()
    for m in results:
        cc.update(m["compteurs 2a"])
    rows = [r for m in results for r in _rows(m)]
    print("\n\n######## L184b, étape 2a ########")
    print("== 0. validité (suite)")
    defined = [r for r in rows if r[3] is not None and r[1] is not None]
    print(f"   lancements mesurés : {len(rows) / teams:.1f} par équipe et par match ; garde observée définie "
          f"{100 * len(defined) / len(rows):.3f} % (seuil ≥ 99 %) ; non définis : " +
          ", ".join(f"{k} {v}" for k, v in sorted(cc.items()) if "non définie" in k or "sans receveur" in k))
    tact_measured = sum(r[4] for m in results for s in ("home", "away") for r in m["lancements mesurés"][s])
    tact_all = sum(m["équipes"][s].get("T_act", 0) for m in results for s in ("home", "away"))
    print(f"   temps actif tenu par ces lancements (dernier lancement) : {100 * tact_measured / tact_all:.1f} % de T_act "
          f"(information ; le L184 attribuait le temps initial à la classe du premier lancement et les relances à celle "
          f"de la relance)")

    def ok(r):
        return r[3] is not None and r[1] is not None

    def unreach(r, idx=1):
        return ok(r) and r[idx] - r[3] > 0.0

    print("\n== A. atteinte (hypothèse : part non atteignable ≥ 50 % du temps actif ; intervalle par grappes)")
    main = _share(results, lambda r: r[4] * unreach(r), lambda r: r[4] * ok(r))
    print(f"   part non atteignable, temps actif (avec délai de réaction) : {base._fmt(main)}")
    sens = _share(results, lambda r: r[4] * unreach(r, 2), lambda r: r[4] * ok(r))
    print(f"   sensibilité sans délai de réaction                         : {base._fmt(sens)}")
    print(f"   en nombre de lancements (information)                      : "
          f"{base._fmt(_share(results, lambda r: unreach(r), lambda r: ok(r)))}")
    for cl in MEASURED:
        sub = [(sum(r[4] * unreach(r) for r in _rows(m, (cl,))), sum(r[4] * ok(r) for r in _rows(m, (cl,))))
               for m in results]
        sub0 = [(sum(r[4] * unreach(r, 2) for r in _rows(m, (cl,))), sum(r[4] * ok(r) for r in _rows(m, (cl,))))
                for m in results]
        print(f"   {cl:22s} temps actif non atteignable {base._fmt(base._cluster(sub))} ; sans réaction "
              f"{base._fmt(base._cluster(sub0))}")
    lo, hi = main[1], main[2]
    issue = "positif" if lo >= 0.5 else ("négatif" if hi < 0.5 else "ambigu")
    print(f"   ISSUE (règle écrite avant la série) : {issue}")
    keeps = [r[3] for r in defined]
    arrs = [r[1] for r in defined]
    margins = [r[1] - r[3] for r in defined]
    q = statistics.quantiles(margins, n=10)
    print(f"   garde observée : médiane {statistics.median(keeps):.2f} s, moyenne {statistics.fmean(keeps):.2f} s ; "
          f"arrivée du plus rapide (réaction comprise) : médiane {statistics.median(arrs):.2f} s ; marge : médiane "
          f"{statistics.median(margins):.2f} s, 1er décile {q[0]:.2f} s, 9e décile {q[8]:.2f} s")

    print("\n== B. orientation (réception en reculant : part des receveurs qui ne sont pas dos au jeu)")
    for cl in MEASURED:
        b = [(sum(1 for r in _rows(m, (cl,)) if r[6] is False), sum(1 for r in _rows(m, (cl,)) if r[6] is not None))
             for m in results]
        bt = [(sum(r[4] for r in _rows(m, (cl,)) if r[6] is False), sum(r[4] for r in _rows(m, (cl,)) if r[6] is not None))
              for m in results]
        print(f"   {cl:22s} pas dos au jeu : lancements {base._fmt(base._cluster(b))} ; temps actif "
              f"{base._fmt(base._cluster(bt))}")

    print("\n== C. information")
    obs = sum(cc[f"{s} retraits observés"] for s in ("home", "away"))
    trig = sum(cc[f"{s} retraits qui déclenchent"] for s in ("home", "away"))
    print(f"   passes en retrait de 3 m ou plus de l'adversaire : {obs / teams:.1f} par équipe et par match ; part qui "
          f"déclenche {100 * trig / max(1, obs):.1f} % (par construction : même détection que le moteur)")
    for k, lab in enumerate(THIRD_LABELS):
        sel = [r for r in defined if r[7] == k]
        tt = sum(r[4] for r in sel)
        print(f"   tiers {lab:7s} (vu de l'équipe qui presse) : {100 * len(sel) / len(defined):5.1f} % des lancements, "
              f"{100 * tt / max(1, sum(r[4] for r in defined)):5.1f} % du temps actif ; non atteignables "
              f"{100 * sum(1 for r in sel if r[1] - r[3] > 0) / max(1, len(sel)):5.1f} %")
    for lab, pred in (("atteignables", lambda r: r[1] - r[3] <= 0), ("non atteignables", lambda r: r[1] - r[3] > 0)):
        sel = [r for r in defined if pred(r)]
        print(f"   récupération pendant la fenêtre, lancements {lab:16s} : "
              f"{100 * sum(1 for r in sel if r[5]) / max(1, len(sel)):5.1f} % ({len(sel) / teams:.1f} par équipe et par match)")
    pr = [r[8] for r in defined if r[8] is not None]
    print(f"   pression au lancement (rayon 5 m) : moyenne {statistics.fmean(pr):.3f} ; part sous pression > 0 "
          f"{100 * sum(1 for p in pr if p > 0) / len(pr):.1f} %")
    dec = [r[9] for r in defined if r[9] is not None]
    print(f"   temps de décision restant au lancement (ball.next_decision_s - instant) : médiane "
          f"{statistics.median(dec):.2f} s, moyenne {statistics.fmean(dec):.2f} s ; corrélation garde / décision "
          f"{statistics.correlation([r[3] for r in defined if r[9] is not None], dec):.2f}")
    print("   temps de décision calculé à l'avance : oui, à la réception (v2engine/match.py:1720, "
          "possession.reception_delay_s, v2engine/possession.py:494 ; orientation, type de réception, pression)")


def _player(name, team, x, y, poste="DC") -> PlayerState:
    attrs = {"Pace": 55, "Acceleration": 55, "Anticipation": 55, "Agility": 55, "Stamina": 55}
    return PlayerState(name=name, team=team, poste=poste, position=Vec2(x, y), velocity=Vec2(0.0, 0.0), pace=55.0,
                       acceleration=55.0, stamina=55.0, home_target=Vec2(x, y), attributes=attrs)


def autotest() -> None:
    base.autotest()
    receiver = Vec2(20.0, 34.0)
    keep = 2.0  # temps de garde de la scène (de l'ordre d'un temps de réception)
    alone = margin_s([_player("a", "away", 50.0, 34.0)], receiver, keep)
    near = margin_s([_player("b", "away", 23.0, 34.0)], receiver, keep)
    print(f"   marge, receveur seul à 30 m : {alone:+.2f} s -> {'OK' if alone > 0 else 'ÉCHEC'} (non atteignable)")
    print(f"   marge, attaquant à 3 m      : {near:+.2f} s -> {'OK' if near <= 0 else 'ÉCHEC'} (atteignable)")
    assert alone > 0 and near <= 0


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
    print("autotest (D5 du L184, marge A) :")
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
