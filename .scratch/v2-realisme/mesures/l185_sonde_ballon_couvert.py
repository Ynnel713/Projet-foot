r"""Sonde du `L185` (étape 1, mesure seule) : le ballon est-il couvert quand la dernière ligne est collée à son plafond
pendant le pressing d'équipe (H1, D-36), et le pressing part-il sur des réceptions découvertes (H2, D-37 volet temps) ?
Extension de la sonde du `L184b` (`l184b_sonde_atteinte`, sous-classe : ses lectures et sa validité restent identiques),
qui embarque la sonde M1 du `L183b` (`l183b_sonde_ampleur`, échantillon par seconde, définition du plafond reprise telle
quelle). Lecture seule, aucun tirage ajouté (`arrival_time_s`, `reaction_delay_s`, `facing_to_goal_deg`,
`bloc.reference` sont des fonctions pures).

Définitions (ticket `L185`, étape 1, écrites avant la série ; Fred niveau 1, DEC-171) :
- ballon **couvert** = temps ET orientation :
  - temps : min, sur les joueurs de champ de l'équipe qui défend, de l'arrivée au point situé à `TACKLE_RADIUS_M` du
    porteur sur la droite qui les joint (`arrival_time_s` + `reaction_delay_s` ; 0 si déjà à portée de tacle)
    <= temps de décision restant du porteur, max(0, `ball.next_decision_s` - instant) ;
  - orientation : `facing_to_goal_deg(facing, position, équipe du porteur)` > 90° ;
- sensibilités (jamais lues pour la règle) : (a) porteur pressé du bloc (`free` = 0 : défenseur le plus proche à
  `PRESSED_M` ou moins) ; (b) temps OU orientation ; (c) temps sans délai de réaction ;
- H1 : secondes du sous-ensemble du `L183` (moitié adverse, presseur non couvert ; domaine M1 : pressing actif, porteur
  adverse, aucun `COUVERTURE`) au plafond (« montée sans plafond > marge », `L183b`) ; part couverte, grappes par match ;
- H2 : temps actif (pas de T_act où le lancement est le dernier de l'équipe, comme au `L184b`) des lancements « passe en
  retrait » et « réception en reculant », relances comprises ; part ouverte sur une réception découverte, état lu au pas
  du lancement ;
- espace dans le dos (information, garde de l'étape 2) : profondeur, le long de l'axe du terrain, entre le joueur de
  champ le plus bas de l'équipe qui défend et son gardien, sur les secondes de H1.

Usage (PC) :
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l185_sonde_ballon_couvert.py 100 --processus 18 --json f.json \
      --empreintes .scratch\v2-realisme\mesures\L184b-atteinte-100.json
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
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from types import SimpleNamespace  # noqa: E402

import l08b_sonde_equipes as l08b  # noqa: E402
import l183b_sonde_ampleur as m1  # noqa: E402
import l184_sonde_cycle_pressing as l184  # noqa: E402
import l184b_sonde_atteinte as base  # noqa: E402
from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import bloc as bloc_module  # noqa: E402
from v2engine import defense as defense_module  # noqa: E402
from v2engine import match  # noqa: E402
from v2engine.anticipation import reaction_delay_s  # noqa: E402
from v2engine.bloc import PRESSED_M  # noqa: E402
from v2engine.defense import COUVERTURE, arrival_time_s, own_goal  # noqa: E402
from v2engine.geometry import PITCH_LENGTH_M, Vec2  # noqa: E402
from v2engine.match import TACKLE_RADIUS_M  # noqa: E402
from v2engine.reception import facing_to_goal_deg  # noqa: E402

MEASURED = base.MEASURED
# état : [couvert, (b) ou, (c) sans réaction, (a) pressé du bloc, en réception, temps restant, orientation (°)]
NONE_STATE = [None] * 7


def cover_state(defenders, holder, ball, now_s) -> list:
    """État couvert / découvert du porteur `holder` face à `defenders` (définitions du module)."""
    if ball is None or ball.next_decision_s is None or not defenders:
        return list(NONE_STATE)
    remaining = max(0.0, ball.next_decision_s - now_s)
    best = best0 = math.inf
    gap = math.inf
    for d in defenders:
        dist = d.position.distance_to(holder.position)
        gap = min(gap, dist)
        if dist <= TACKLE_RADIUS_M:
            best = best0 = 0.0
            continue
        point = holder.position + (d.position - holder.position).normalized() * TACKLE_RADIUS_M
        t0 = arrival_time_s(d, point)
        best0 = min(best0, t0)
        best = min(best, t0 + reaction_delay_s(d))
    angle = facing_to_goal_deg(holder.facing, holder.position, holder.team)
    orient = angle > 90.0
    timed, timed0 = best <= remaining, best0 <= remaining
    return [timed and orient, timed or orient, timed0 and orient, gap <= PRESSED_M, bool(ball.receiving),
            round(remaining, 3), round(angle, 1)]


class Probe(base.Probe):
    def __init__(self) -> None:
        self.extra: dict[int, list] = {}
        self.m1 = m1.Probe()  # sonde M1 du L183b, échantillon par seconde
        self.h1: list[list] = []
        self.bloc = None
        self.second = -1
        self.flight = 0  # secondes du domaine M1 avec passe adverse en vol (exclues de H1, rapportées à part)
        super().__init__()

    def update(self, real):
        probe = self

        def keep(self_, players, ball, bloc, now_s, situations=None, memory=None):
            probe.bloc = bloc
            return real(self_, players, ball, bloc, now_s, situations, memory)
        return super().update(keep)

    def launch(self, team, now_s, cls, both, passer, active) -> None:
        holder, ball, players = self.ctx if self.ctx else (None, None, [])
        super().launch(team, now_s, cls, both, passer, active)
        rec = self.cur[team]
        if cls in MEASURED and holder is not None:
            defenders = [p for p in players if p.team == team and p.poste != "GK"]
            self.extra[id(rec)] = cover_state(defenders, holder, ball, now_s) + [bool(active)]

    def step(self, roles, players, ball, now_s, situations) -> None:
        super().step(roles, players, ball, now_s, situations)
        second = int(math.floor(now_s + 1e-9))
        if second == self.second:
            return
        self.second = second
        self.m1.bloc = self.bloc
        before = len(self.m1.rows)
        self.m1.sample(roles, players, ball, now_s, situations)
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        if len(self.m1.rows) > before:
            row = self.m1.rows[-1]
            team = "away" if holder.team == "home" else "home"
            own = [p for p in players if p.team == team and p.poste != "GK"]
            state = cover_state(own, holder, ball, now_s)
            prog = bloc_module._progress
            keeper = next((p for p in players if p.team == team and p.poste == "GK"), None)
            lowest = min(prog(team, p.position.x) for p in own)
            space = None if keeper is None else round(lowest - prog(team, keeper.position.x), 3)
            ceiling = row[11] is None or row[11] > row[10] + 1e-6
            self.h1.append([row[0], row[1], row[2], ceiling, row[10], row[11]] + state + [space])
        elif holder is None and ball.receiver and ball.last_pass_team is not None and self.bloc is not None:
            receiver = next((p for p in players if p.name == ball.receiver), None)
            if receiver is not None and receiver.team == ball.last_pass_team:
                team = "away" if receiver.team == "home" else "home"
                coverer = any(a.role == COUVERTURE for n, a in roles.assignments.items()
                              if any(p.name == n and p.team == team for p in players))
                goal = own_goal(team)
                half_own = receiver.position.distance_to(Vec2(goal.x, receiver.position.y)) <= PITCH_LENGTH_M / 2.0
                if roles.trigger_until.get(team, 0.0) > now_s and not coverer and not half_own:
                    self.flight += 1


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
            "compteurs 2a": dict(probe.cc),
            "h2": {side: [r.row() + probe.extra.get(id(r), NONE_STATE + [None]) for r in probe.recs[side]]
                   for side in ("home", "away")},
            "h1": probe.h1, "h1 passes en vol": probe.flight}


# --- lecture -------------------------------------------------------------------------------------------------------
# h2 : ligne du L184b (classe, arr, arr0, garde, tact, récupéré, dos, tiers, pression, décision) + état (7) + relance
# h1 : [moitié, situation, sous-ensemble L183, au plafond, marge, montée sans plafond] + état (7) + espace dans le dos
H2_OFF, H1_OFF = 10, 6


def _issue(t) -> str:
    return "positive" if t[1] > 0.5 else ("négative" if t[2] < 0.5 else "ambiguë")


def _h2(m, classes=MEASURED):
    return [r for s in ("home", "away") for r in m["h2"][s] if r[0] in classes]


def analyse(results: list[dict], prints: str | None = None) -> None:
    base.analyse(results, prints)
    teams = 2 * len(results)
    cl, fmt = l184._cluster, l184._fmt
    print("\n\n######## L185, étape 1 : ballon couvert ########")
    # --- validité ---
    h2 = [r for m in results for r in _h2(m)]
    h2d = [r for r in h2 if r[H2_OFF] is not None]
    h1 = [r for m in results for r in m["h1"] if r[2] and r[3]]
    h1d = [r for r in h1 if r[H1_OFF] is not None]
    print("== 0. validité (suite)")
    print(f"   H1 : {len(h1)} secondes au plafond (sous-ensemble du L183) ; état défini {100 * len(h1d) / max(1, len(h1)):.3f} % "
          f"(seuil ≥ 99 %) ; passes adverses en vol exclues (domaine, moitié adverse) : "
          f"{sum(m['h1 passes en vol'] for m in results) / len(results):.1f} secondes par match")
    print(f"   H2 : {len(h2) / teams:.1f} lancements mesurés par équipe et par match ; état défini "
          f"{100 * len(h2d) / max(1, len(h2)):.3f} % (seuil ≥ 99 %)")
    allm1 = [r for m in results for r in m["h1"] if r[2]]
    print(f"   plafond limitant reproduit (sous-ensemble du L183, L183b : 79,6 %) : "
          f"{fmt(cl([(sum(1 for r in m['h1'] if r[2] and r[3]), sum(1 for r in m['h1'] if r[2])) for m in results]))} "
          f"({len(allm1)} secondes)")

    # --- H1 ---
    print("\n== H1 « ballon couvert » (D-36) : au plafond, part des secondes où le ballon est couvert")
    labels = (("couvert (temps ET orientation)", 0), ("(b) temps OU orientation", 1), ("(c) sans délai de réaction", 2),
              ("(a) porteur pressé du bloc", 3))
    res1 = {}
    for lab, k in labels:
        t = cl([(sum(1 for r in m["h1"] if r[2] and r[3] and r[H1_OFF] is not None and r[H1_OFF + k]),
                 sum(1 for r in m["h1"] if r[2] and r[3] and r[H1_OFF] is not None)) for m in results])
        res1[k] = t
        print(f"   {lab:32s} : {fmt(t)}" + ("" if k else "   <- critère déclaré"))
    issue1 = _issue(res1[0])
    print(f"   ISSUE H1 (règle écrite avant la série) : {issue1}")
    rec = [r for r in h1d if r[H1_OFF + 4]]
    print(f"   information : en réception {100 * len(rec) / max(1, len(h1d)):.1f} % des secondes (couvert "
          f"{100 * sum(1 for r in rec if r[H1_OFF]) / max(1, len(rec)):.1f} %), en conduite "
          f"{100 * (len(h1d) - len(rec)) / max(1, len(h1d)):.1f} % (couvert "
          f"{100 * sum(1 for r in h1d if not r[H1_OFF + 4] and r[H1_OFF]) / max(1, len(h1d) - len(rec)):.1f} %)")
    for lab, pred in (("couvert", True), ("découvert", False)):
        sel = [r for r in h1d if bool(r[H1_OFF]) is pred]
        if not sel:
            continue
        need = [r[5] - r[4] for r in sel if r[5] is not None]
        sp = [r[-1] for r in sel if r[-1] is not None]
        print(f"   {lab:9s} : montée requise au-dessus du plafond (m) {m1._q(need)} ; espace dans le dos (m) {m1._q(sp)} ;"
              f" temps restant (s) {m1._q(r[H1_OFF + 5] for r in sel)} ; orientation (°) {m1._q(r[H1_OFF + 6] for r in sel)}")
    for sit in ("défense placée", "transition défensive"):
        t = cl([(sum(1 for r in m["h1"] if r[2] and r[3] and r[1] == sit and r[H1_OFF]),
                 sum(1 for r in m["h1"] if r[2] and r[3] and r[1] == sit and r[H1_OFF] is not None)) for m in results])
        print(f"   strate {sit:20s} : couvert {fmt(t)}")
    dom = cl([(sum(1 for r in m["h1"] if r[3] and r[H1_OFF]), sum(1 for r in m["h1"] if r[3] and r[H1_OFF] is not None))
              for m in results])
    print(f"   domaine entier de la loi au plafond (information) : couvert {fmt(dom)}")

    # --- H2 ---
    print("\n== H2 « receveur en difficulté » (D-37) : part du temps actif ouverte sur une réception découverte")
    res2 = {}
    for lab, k in labels:
        t = cl([(sum(r[4] for r in _h2(m) if r[H2_OFF] is not None and not r[H2_OFF + k]),
                 sum(r[4] for r in _h2(m) if r[H2_OFF] is not None)) for m in results])
        res2[k] = t
        print(f"   découvert, {lab:32s} : {fmt(t)}" + ("" if k else "   <- critère déclaré"))
    issue2 = _issue(res2[0])
    print(f"   ISSUE H2 (règle écrite avant la série) : {issue2}")
    print(f"   en nombre de lancements (information) : découvert "
          f"{fmt(cl([(sum(1 for r in _h2(m) if r[H2_OFF] is not None and not r[H2_OFF]), sum(1 for r in _h2(m) if r[H2_OFF] is not None)) for m in results]))}")
    for c in MEASURED:
        t = cl([(sum(r[4] for r in _h2(m, (c,)) if r[H2_OFF] is not None and not r[H2_OFF]),
                 sum(r[4] for r in _h2(m, (c,)) if r[H2_OFF] is not None)) for m in results])
        print(f"   {c:22s} : découvert {fmt(t)}")
    for lab, flag in (("lancements initiaux", False), ("relances", True)):
        t = cl([(sum(r[4] for r in _h2(m) if r[H2_OFF] is not None and r[-1] is flag and not r[H2_OFF]),
                 sum(r[4] for r in _h2(m) if r[H2_OFF] is not None and r[-1] is flag)) for m in results])
        print(f"   {lab:22s} : découvert {fmt(t)}")
    for lab, pred in (("couvert", True), ("découvert", False)):
        sel = [r for r in h2d if bool(r[H2_OFF]) is pred]
        print(f"   récupération pendant la fenêtre, lancement {lab:9s} : "
              f"{100 * sum(1 for r in sel if r[5]) / max(1, len(sel)):5.1f} % ({len(sel) / teams:.1f} par équipe et par match) ;"
              f" temps restant (s) {m1._q(r[H2_OFF + 5] for r in sel)}")
    for k, lab in enumerate(base.THIRD_LABELS):
        sel = [r for r in h2d if r[7] == k]
        print(f"   tiers {lab:7s} : {100 * len(sel) / max(1, len(h2d)):5.1f} % des lancements ; découverts "
              f"{100 * sum(1 for r in sel if not r[H2_OFF]) / max(1, len(sel)):5.1f} %")

    # --- issues croisées ---
    print("\n== issues croisées (règle écrite avant la série)")
    if "ambiguë" in (issue1, issue2):
        verdict = "une issue ambiguë : série rejouée sur les graines 100 à 199, puis relecture des deux et décision du propriétaire"
    elif issue1 == "positive" and issue2 == "positive":
        verdict = "H1 et H2 positives : un seul correctif (étape 2), lecture partagée du ballon couvert (ligne et déclencheur)"
    elif issue1 == "positive":
        verdict = "H1 positive, H2 négative : correctif de la hauteur de ligne seulement ; D-37 (volet temps) jugée à la porte 2"
    elif issue2 == "positive":
        verdict = "H1 négative, H2 positive : correctif du déclencheur seulement ; D-36 remonte au propriétaire (niveau 3)"
    else:
        verdict = "les deux négatives : aucun ticket ; D-36 et D-37 (volet temps) restent des dettes, jugées à la porte 2"
    print(f"   H1 {issue1}, H2 {issue2} -> {verdict}")


# --- autotest -------------------------------------------------------------------------------------------------------

def _scene_player(name, team, x, y, facing):
    p = base._player(name, team, x, y)
    p.facing = facing
    return p


def autotest() -> None:
    base.autotest()
    ball = SimpleNamespace(next_decision_s=2.0, receiving=True)
    # porteur « home » attaque vers x croissant (but adverse à x = 105) ; dos au jeu = cap vers x décroissant
    back = _scene_player("h", "home", 60.0, 34.0, Vec2(-1.0, 0.0))
    s1 = cover_state([base._player("d", "away", 62.5, 34.0)], back, ball, 0.0)
    face = _scene_player("h", "home", 60.0, 34.0, Vec2(1.0, 0.0))
    s2 = cover_state([base._player("d", "away", 90.0, 34.0)], face, ball, 0.0)
    print(f"   dos au jeu, défenseur à 2,5 m, 2 s pour décider : couvert={s1[0]} (orientation {s1[6]}°) -> "
          f"{'OK' if s1[0] else 'ÉCHEC'}")
    print(f"   face au jeu, défenseur à 30 m, 2 s pour décider : couvert={s2[0]} (orientation {s2[6]}°) -> "
          f"{'OK' if not s2[0] else 'ÉCHEC'}")
    assert s1[0] and not s2[0]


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
    print("autotest (L184, L184b, ballon couvert) :")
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
