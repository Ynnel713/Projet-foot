r"""Sonde du `L20b` (étape 1, diagnostic, mesure seule ; contrat écrit le 20/12/2026 avant la série) : cadrage en un
contre un. Sous-classe de la sonde du `L20a3` (`l20a3_sonde_conduite.Probe`, elle-même sur celles du `L20a2` et de M1),
lecture seule. Définitions et règles : ticket `.scratch/v2-realisme/issues/L20b-cadrage-en-un-contre-un.md`.

H1 fermer l'intérieur : porteur dans un couloir latéral, presseur à portée ; part des pas où le presseur est plus près
de l'axe que le porteur.
H2 temporiser : porteur lancé vers le but du presseur, presseur entre lui et son but, sans soutien ; part des épisodes
où le presseur entre à portée de tacle.
H3 sortir fort : réceptions dos au jeu contre de face, adversaire le plus proche entre 2 et 8 m ; part où un adversaire
est à portée de tacle dans la seconde ; différence dos au jeu moins de face.
H4 coller : cas atteignables du `L20a3` (marqueur à sa distance, contact atteignable en modèle A, passe reçue) ; part
où l'ancien marqueur est presseur du point de réception pendant le vol.
Seuils de lecture (couloir, portées, vitesses, 1 s, 10 s, 50 %), jamais des constantes du moteur.

Usage (PC) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l20b_sonde_cadrage.py 100 --processus 18 \
    --json f.json --empreintes .scratch\v2-realisme\mesures\L20a3-sonde-100.json"""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
sys.path.insert(1, HERE)

import scripts.processus  # noqa: E402,F401  (en premier, L159)

import argparse  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import random  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

import l20a3_sonde_conduite as l3  # noqa: E402
import l20a_sonde_marquage as base  # noqa: E402
from v2engine import defense as defense_module  # noqa: E402
from v2engine.defense import PRESSEUR, own_goal, stop_distance_m  # noqa: E402
try:  # moteur d'avant le `L20b1` : ligne de tir sous 25 m
    from v2engine.defense import SHOT_LANE_RANGE_M  # noqa: E402
except ImportError:  # moteur du `L20b1` : conduite contre passe lue (DEC-181)
    SHOT_LANE_RANGE_M = None
from v2engine.geometry import Vec2, clamp_to_pitch  # noqa: E402
from v2engine.match import TACKLE_RADIUS_M  # noqa: E402
from v2engine.movement import PlayerState, reachable_speed_mps  # noqa: E402

CENTER_Y = 34.0
WIDE_M = 20.16       # couloir latéral : hors de la largeur de la surface (40,32 m), seuil de lecture
REACH_M = 3.0        # H1 : presseur « à portée » du porteur
ONE_V_ONE_M = 5.0    # H2 : presseur à moins de 5 m du porteur
RUN_MPS = 3.0        # H2 : porteur lancé, vitesse vers le but du presseur
SUPPORT_M = 10.0     # H2 : soutien = autre défenseur de champ à moins de 10 m du porteur
ENGAGE_S = 1.0       # H2 : entrée à portée de tacle dans la seconde qui suit l'ouverture
EXIT_S = 1.0         # H3 : fenêtre de la sortie
MIN_WINDOW_S = 0.3   # H3 : fenêtre écourtée (porteur qui joue) : lue si au moins 0,3 s
BANDS_M = ((2.0, 4.0), (4.0, 6.0), (6.0, 8.0))  # H3 : tranches de distance, poids égal
SHOT_S = 10.0        # information : tir de l'équipe du porteur dans les 10 s
STEP_GAP_S = 0.15    # continuité des pas (pas du moteur 0,1 s)
H1_THR = 0.05        # H1 : + 5 points (Fred, niveau 1)
H2_THR = -0.05       # H2 : - 5 points (Fred, niveau 1)


def toward(v: Vec2, frm: Vec2, to: Vec2) -> float:
    """Composante de `v` vers `to` depuis `frm` (m/s)."""
    d = to - frm
    n = d.length()
    return 0.0 if n < 1e-9 else (v.x * d.x + v.y * d.y) / n


def inside(presser: Vec2, holder: Vec2) -> bool:
    """Information (ancienne H1) : le presseur est-il plus près de l'axe que le porteur ?"""
    return abs(presser.y - CENTER_Y) < abs(holder.y - CENTER_Y)


def inner_angle(point: Vec2, holder: Vec2, goal: Vec2) -> float:
    """Angle signé (rad) de `point` vu du porteur, par rapport à la ligne porteur -> centre du but défendu ; positif
    du côté de l'axe du terrain (intérieur), négatif côté touche (Fred, niveau 1)."""
    u, q = goal - holder, point - holder
    if u.length() < 1e-9 or q.length() < 1e-9:
        return 0.0
    ang = math.atan2(u.x * q.y - u.y * q.x, u.x * q.x + u.y * q.y)
    axis = Vec2(0.0, CENTER_Y - holder.y)
    side = u.x * axis.y - u.y * axis.x
    return ang if side >= 0.0 else -ang


def direct_point(presser: PlayerState, holder: PlayerState) -> Vec2:
    """Approche directe : à la même distance d'arrêt, sans rotation (`defense.press_point`, ligne de l'approche)."""
    approach = presser.position - holder.position
    if approach.length() < 1e-9:
        return holder.position
    return clamp_to_pitch(holder.position + approach.normalized() * stop_distance_m(presser))


def h1_sign(target: Vec2, direct: Vec2, holder: Vec2, goal: Vec2) -> int:
    """+1 : cible plus à l'intérieur que l'approche directe ; -1 : plus à l'extérieur ; 0 : identique.
    Démenti (DEC-182) : mesure le sens de rotation depuis l'approche directe, pas la position finale de la cible ;
    ne pas réutiliser pour juger « fermer l'intérieur » (voir `l20b1_sonde_entre.classify`)."""
    d = inner_angle(target, holder, goal) - inner_angle(direct, holder, goal)
    return 0 if abs(d) < 1e-6 else (1 if d > 0 else -1)


def lane_origin(roles, presser: PlayerState, holder: PlayerState, goal: Vec2) -> str:
    """Étape 0 du `L20b1` : ce que ferme le presseur à ce pas, relu dans l'état de `DefensiveRoles` (même ordre que
    `update`) : « tir » (ligne de tir lue, porteur à `SHOT_LANE_RANGE_M` ou moins), « passe » (receveur lu), « aucune »."""
    key = (presser.name, holder.name)
    if SHOT_LANE_RANGE_M is None:  # `L20b1` : même comparaison que `DefensiveRoles.update`
        from v2engine.danger import danger
        from v2engine.defense import carry_point
        name = roles.lanes.get(key)
        receiver = next((p for p in roles_players(roles) if p.name == name), None) if name else None
        if receiver is None or danger(carry_point(holder, goal), holder.team) > danger(receiver.position, holder.team):
            return "tir"
        return "passe"
    if holder.position.distance_to(goal) <= SHOT_LANE_RANGE_M and roles.shot_lanes.get(key):
        return "tir"
    return "passe" if roles.lanes.get(key) else "aucune"


_PLAYERS: list = []


def roles_players(_roles) -> list:
    """Joueurs du pas courant (posés par `_watch`) : la sonde relit le receveur lu par son nom."""
    return _PLAYERS


def one_v_one(presser: PlayerState, holder: PlayerState, goal: Vec2, mates: list[PlayerState]) -> tuple[bool, bool]:
    """(porteur lancé face au presseur, sans soutien)."""
    launched = (toward(holder.velocity, holder.position, goal) >= RUN_MPS
                and base.behind(presser.position, holder.position, goal)
                and presser.position.distance_to(holder.position) <= ONE_V_ONE_M)
    alone = not any(m.name != presser.name and m.poste != "GK" and m.position.distance_to(holder.position) <= SUPPORT_M
                    for m in mates)
    return launched, alone


def closing_ratio(d0: float, d1: float, dt: float, vmax: float) -> float:
    """H3 : vitesse de rapprochement sur la fenêtre, divisée par la vitesse maximale atteignable (capacité retirée)."""
    return (d0 - d1) / dt / max(vmax, 1e-6)


class Probe(l3.Probe):
    def __init__(self) -> None:
        super().__init__()
        self.h1: list = []          # [signe cible - approche directe, intérieur (ancien), vitesse vers l'axe, épisode]
        self.h1_ep = (None, -1.0, 0)
        self.ep: dict | None = None  # épisode H2 en cours
        self.h2: list = []          # [début, sans soutien, à portée dans 1 s, à portée, dépassé, équipe, part de recul]
        self.rec: dict | None = None
        self.h3: list = []          # [instant, porteur, distance initiale, à portée dans 1 s, rapprochement / vmax]
        self.cur_holder = None

    def update(self, real):
        inner = super().update(real)
        probe = self

        def wrapped(self, players, ball, bloc, now_s, situations=None, memory=None):
            inner(self, players, ball, bloc, now_s, situations, memory)
            probe._watch(self, players, ball, now_s)
        return wrapped

    def _flight(self, roles, ball) -> None:
        """H4 : pendant le vol, l'ancien marqueur est-il presseur du point de réception à ce pas ?"""
        f = self.cur
        if f is None or f.get("marqueur") is None or self.had_holder or ball.receiver != f["receveur"]:
            return
        a = roles.assignments.get(f["marqueur"])
        now = a is not None and a.role == PRESSEUR and a.mate == f["receveur"]
        f["l20b dernier"] = now
        f["l20b n"] = f.get("l20b n", 0) + 1
        f["l20b k"] = f.get("l20b k", 0) + int(now)

    def _watch(self, roles, players, ball, now_s) -> None:
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        if holder is None:
            self._flight(roles, ball)
        if holder is None or holder.poste == "GK":
            self._close_ep()
            self._close_rec()
            self.cur_holder = None
            return
        by_name = {p.name: p for p in players}
        _PLAYERS[:] = players
        opp = [p for p in players if p.team != holder.team and p.poste != "GK"]
        if holder.name != self.cur_holder:  # nouveau porteur : fenêtre H3
            self._close_rec()
            nearest = min(opp, key=lambda p: p.position.distance_to(holder.position), default=None)
            if nearest is not None:
                d0 = nearest.position.distance_to(holder.position)
                self.rec = {"t": now_s, "who": holder.name, "opp": nearest.name, "d0": d0, "hit": d0 <= TACKLE_RADIUS_M,
                            "vmax": reachable_speed_mps(nearest), "d1": d0, "t1": now_s}
            self.cur_holder = holder.name
        elif self.rec is not None:
            if now_s - self.rec["t"] <= EXIT_S + 1e-6:
                near = min((p.position.distance_to(holder.position) for p in opp), default=math.inf)
                self.rec["hit"] = self.rec["hit"] or near <= TACKLE_RADIUS_M
                o = by_name.get(self.rec["opp"])
                if o is not None:
                    self.rec["d1"], self.rec["t1"] = o.position.distance_to(holder.position), now_s
            else:
                self._close_rec()
        pname = next((n for n, a in roles.assignments.items() if a.role == PRESSEUR and a.mate == holder.name), None)
        presser = by_name.get(pname) if pname else None
        if presser is None:
            self._close_ep()
            return
        goal = own_goal(presser.team)
        d = presser.position.distance_to(holder.position)
        if abs(holder.position.y - CENTER_Y) >= WIDE_M and d <= REACH_M:
            key, last, epid = self.h1_ep
            if key != (presser.name, holder.name) or now_s - last > STEP_GAP_S:
                epid += 1
            self.h1_ep = ((presser.name, holder.name), now_s, epid)
            target = roles.assignments[pname].target
            self.h1.append([h1_sign(target, direct_point(presser, holder), holder.position, goal),
                            inside(presser.position, holder.position),
                            round(-math.copysign(1.0, holder.position.y - CENTER_Y) * holder.velocity.y, 3), epid,
                            lane_origin(roles, presser, holder, goal)])
        launched, alone = one_v_one(presser, holder, goal, [p for p in players if p.team == presser.team])
        key = (presser.name, holder.name)
        if self.ep is not None and self.ep["key"] != key:
            self._close_ep()
        if self.ep is None and launched:
            self.ep = {"key": key, "t": now_s, "alone": alone, "hit1": False, "hit": False, "past": False,
                       "team": holder.team, "n": 0, "back": 0}
        if self.ep is not None:
            hit = d <= TACKLE_RADIUS_M
            self.ep["hit"] = self.ep["hit"] or hit
            if now_s - self.ep["t"] <= ENGAGE_S + 1e-6:
                self.ep["hit1"] = self.ep["hit1"] or hit
            self.ep["past"] = self.ep["past"] or not base.behind(presser.position, holder.position, goal)
            self.ep["n"] += 1
            vh = toward(holder.velocity, holder.position, goal)
            vp = toward(presser.velocity, presser.position, goal)
            if TACKLE_RADIUS_M <= d <= 3.0 and vh > 0.0 and vp >= 0.5 * vh:
                self.ep["back"] += 1

    def _close_ep(self) -> None:
        if self.ep is not None:
            e = self.ep
            self.h2.append([round(e["t"], 2), e["alone"], e["hit1"], e["hit"], e["past"], e["team"],
                            round(e["back"] / max(1, e["n"]), 3)])
            self.ep = None

    def _close_rec(self) -> None:
        if self.rec is not None:
            r = self.rec
            dt = r["t1"] - r["t"]
            ratio = closing_ratio(r["d0"], r["d1"], dt, r["vmax"]) if dt >= MIN_WINDOW_S - 1e-6 else None
            self.h3.append([round(r["t"], 2), r["who"], round(r["d0"], 3), r["hit"],
                            None if ratio is None else round(ratio, 4)])
        self.rec = None

    def observer(self, now_s, players, ball, scoring_team) -> None:
        f = self.cur
        holder = ball.holder
        new = holder is not None and holder != self.prev_holder and f is not None and f.get("l20a3") is not None \
            and f.get("l20a3 reçu") is None
        super().observer(now_s, players, ball, scoring_team)
        if new:
            row = self.l3rows[f["l20a3"]]
            if len(row) == 15:  # [15 dernier pas, 16 au moins un pas, 17 majorité des pas]
                n, k = f.get("l20b n", 0), f.get("l20b k", 0)
                row += [bool(f.get("l20b dernier", False)), k > 0, n > 0 and 2 * k > n]


def play(i: int) -> dict:
    clubs = base.load_clubs(base.CLUBS_PATH, "Ligue 1")
    probe = Probe()
    cls = defense_module.DefensiveRoles
    real = cls.update
    cls.update = probe.update(real)
    try:
        random.seed(base.AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = base.match.simulate_match(home, away, duration_minutes=90.0, observer=probe.observer)
    finally:
        cls.update = real
    probe._close_ep()
    probe._close_rec()
    # H3 : appariement réception tracée <-> fenêtre (même joueur, même instant à TOL_S près)
    by_player: dict[str, list] = {}
    for r in probe.h3:
        by_player.setdefault(r[1], []).append(r)
    h3, missing = [], 0
    for ev in trace.receptions:
        if not ev.intended or ev.poste == "GK":
            continue
        t = ev.minute * 60.0
        cand = [r for r in by_player.get(ev.player, []) if abs(r[0] - t) <= base.TOL_S]
        if not cand:
            missing += 1
            continue
        r = min(cand, key=lambda r: abs(r[0] - t))
        h3.append([ev.kind, ev.poste, r[2], r[3], r[4]])
    # information : tir de l'équipe du porteur dans les 10 s après le début d'un épisode H2
    shots = [(s.minute * 60.0, s.team) for s in trace.shots]
    # [début, sans soutien, à portée dans 1 s, à portée, dépassé, part de recul, tir dans les 10 s]
    h2 = [r[:5] + [r[6], any(team == r[5] and 0.0 <= st - r[0] <= SHOT_S for st, team in shots)] for r in probe.h2]
    l3rows = [r for r in probe.l3rows]
    return {"match": i, "empreinte": base.fingerprint(trace), "h1": probe.h1, "h2": h2, "h3": h3,
            "h3 non appariées": missing, "rows": l3rows}


def autotest() -> None:
    print("autotest :")

    def p(name, team, x, y, vx=0.0, vy=0.0, pace=60):
        return PlayerState(name=name, team=team, poste="DC", position=Vec2(x, y), velocity=Vec2(vx, vy), pace=pace,
                           acceleration=60, stamina=60, home_target=Vec2(x, y), attributes=None)
    goal = Vec2(0.0, 34.0)
    holder = p("A", "away", 40.0, 60.0, vx=-5.0)
    hp = holder.position
    checks = [
        ("ancienne H1, intérieur : presseur plus près de l'axe", inside(Vec2(38.0, 58.0), hp), True),
        ("ancienne H1, extérieur : presseur côté touche", inside(Vec2(38.0, 62.0), hp), False),
        ("H1, cible tournée vers l'axe depuis l'approche directe : +1",
         h1_sign(Vec2(38.6, 58.8), Vec2(38.5, 60.0), hp, goal), 1),
        ("H1, cible tournée vers la touche : -1", h1_sign(Vec2(38.6, 61.2), Vec2(38.5, 60.0), hp, goal), -1),
        ("H1, sans rotation : 0", h1_sign(Vec2(38.5, 60.0), Vec2(38.5, 60.0), hp, goal), 0),
        ("H2, lancé, seul : porteur à 5 m/s vers le but, presseur devant à 3 m",
         one_v_one(p("D", "home", 37.0, 60.0), holder, goal, [p("D", "home", 37.0, 60.0)]), (True, True)),
        ("H2, lancé, soutenu : un partenaire à 6 m", one_v_one(p("D", "home", 37.0, 60.0), holder, goal,
                                                              [p("D", "home", 37.0, 60.0), p("E", "home", 35.0, 56.0)]),
         (True, False)),
        ("H2, non lancé : porteur arrêté", one_v_one(p("D", "home", 37.0, 60.0), p("A", "away", 40.0, 60.0), goal,
                                                      [p("D", "home", 37.0, 60.0)])[0], False),
        ("presseur dépassé : porteur plus près du but", base.behind(Vec2(42.0, 60.0), Vec2(40.0, 60.0), goal), False),
        ("H3, même rapprochement (3 m en 1 s) : le défenseur lent sort plus fort que le rapide",
         closing_ratio(5.0, 2.0, 1.0, reachable_speed_mps(p("L", "home", 0, 0, pace=30)))
         > closing_ratio(5.0, 2.0, 1.0, reachable_speed_mps(p("R", "home", 0, 0, pace=90))), True),
    ]
    for label, got, want in checks:
        print(f"   {label} -> {'OK' if got == want else 'ÉCHEC'} ({got})")
        if got != want:
            raise SystemExit("autotest en échec")


def _share(results, key, sel, cond):
    return base._cluster([(sum(1 for r in m[key] if sel(r) and cond(r)), sum(1 for r in m[key] if sel(r)))
                          for m in results])


def _mean(results, key, sel, val):
    """Moyenne de `val` sur les lignes `sel`, intervalle à 95 % par grappes de match (même estimateur que les parts)."""
    return base._cluster([(sum(val(r) for r in m[key] if sel(r)), sum(1 for r in m[key] if sel(r))) for m in results])


def _hw(t):
    return (t[2] - t[1]) / 2.0


def _issue(t, thr: float, above_is_positive: bool):
    """Règle à trois issues contre `thr` ; `above_is_positive` : intervalle entièrement au-dessus = positive."""
    p, lo, hi = t
    if math.isnan(p):
        return "ambiguë"
    if lo > thr:
        return "positive" if above_is_positive else "négative"
    if hi < thr:
        return "négative" if above_is_positive else "positive"
    return "ambiguë"


def _diff(a, b):
    if math.isnan(a[0]) or math.isnan(b[0]):
        return math.nan, math.nan, math.nan
    h = math.sqrt(_hw(a) ** 2 + _hw(b) ** 2)
    return a[0] - b[0], a[0] - b[0] - h, a[0] - b[0] + h


def _pts(t):
    return "—" if math.isnan(t[0]) else f"{100 * t[0]:+.1f} [{100 * t[1]:+.1f} ; {100 * t[2]:+.1f}] points"


def analyse(results, prints=None) -> None:
    main = [m for m in results if m["match"] < 100]
    n = len(main)
    print(f"matchs : {len(results)} (H1 à H3 : graines 0 à 99, {n} ; H4 : toutes)")
    print("== 0. validité de l'instrument")
    if prints:
        with open(prints, encoding="utf-8") as fh:
            ref = {m["match"]: m["empreinte"] for m in json.load(fh)}
        print(f"   empreintes identiques à la référence ({os.path.basename(prints)}), graines 0 à 99 : "
              f"{sum(1 for m in main if ref.get(m['match']) == m['empreinte'])} / {n}")
    nh3 = sum(len(m["h3"]) for m in main)
    miss = sum(m["h3 non appariées"] for m in main)
    print(f"   réceptions visées appariées : {100 * nh3 / max(1, nh3 + miss):.1f} % ({nh3})")
    all_ = lambda r: True  # noqa: E731

    print(f"\n== H1 (critère déclaré) : porteur dans un couloir latéral, presseur à {REACH_M:.0f} m ou moins ; "
          f"cible plus à l'intérieur que l'approche directe, moins plus à l'extérieur")
    nh1 = sum(len(m["h1"]) for m in main)
    h1 = _mean(main, "h1", all_, lambda r: r[0])
    print(f"   pas : {nh1 / max(1, n):.1f} par match ; contraste : {_pts(h1)}   <- critère (contre + 5 points)")
    i1 = "ambiguë (puissance)" if nh1 < 2000 else _issue(h1, H1_THR, above_is_positive=False)
    print(f"   ISSUE H1 : {i1}  (positive = fermer l'intérieur absent)")
    print(f"   information : intérieur {base._fmt(_share(main, 'h1', all_, lambda r: r[0] > 0))} ; extérieur "
          f"{base._fmt(_share(main, 'h1', all_, lambda r: r[0] < 0))} ; presseur plus près de l'axe (ancienne H1) "
          f"{base._fmt(_share(main, 'h1', all_, lambda r: r[1]))}")
    eps = {}
    for m in main:
        for r in m["h1"]:
            eps.setdefault((m["match"], r[3]), []).append(r[0])
    if eps:
        means = [sum(v) / len(v) for v in eps.values()]
        print(f"   information, par épisode ({len(eps)}) : plutôt intérieur {100 * sum(1 for x in means if x > 0) / len(means):.1f} %"
              f" ; plutôt extérieur {100 * sum(1 for x in means if x < 0) / len(means):.1f} %")
    if any(len(r) > 4 for m in main for r in m["h1"]):
        print("   étape 0 du L20b1 (origine de la ligne fermée) :")
        for org in ("passe", "tir", "aucune"):
            sel = lambda r, org=org: len(r) > 4 and r[4] == org  # noqa: E731
            k = sum(1 for m in main for r in m["h1"] if sel(r))
            print(f"      {org:7s} : {100 * k / max(1, nh1):5.1f} % des pas ; contraste {_pts(_mean(main, 'h1', sel, lambda r: r[0]))}"
                  f" ; part des pas en extérieur {base._fmt(_share(main, 'h1', sel, lambda r: r[0] < 0))}")
    # critère 2 du L20b1 : porteur vers l'axe, cible intérieure moins extérieure (grappes par match)
    diffs = []
    for m in main:
        rin = [r for r in m["h1"] if r[0] == 1]
        rout = [r for r in m["h1"] if r[0] == -1]
        if rin and rout:
            diffs.append(sum(r[2] > 0.5 for r in rin) / len(rin) - sum(r[2] > 0.5 for r in rout) / len(rout))
    if len(diffs) > 1:
        mu = sum(diffs) / len(diffs)
        se = math.sqrt(sum((x - mu) ** 2 for x in diffs) / (len(diffs) - 1) / len(diffs))
        print(f"   critère 2 du L20b1 : porteur vers l'axe, cible intérieure moins extérieure : {100 * mu:+.1f} "
              f"[{100 * (mu - 1.96 * se):+.1f} ; {100 * (mu + 1.96 * se):+.1f}] points (matchs : {len(diffs)})")
    ch = n_ep = 0
    per = []
    for m in main:
        eps = {}
        for r in m["h1"]:
            eps.setdefault(r[3], []).append(r[0])
        c = sum(sum(1 for a_, b_ in zip(nz, nz[1:]) if a_ != b_) for nz in ([x for x in v if x] for v in eps.values()))
        per.append((c, len(eps)))
    K, N = sum(c for c, _ in per), sum(n for _, n in per)
    if N:
        rr = K / N
        nb = N / len(per)
        se = math.sqrt(sum((c - rr * n) ** 2 for c, n in per) / (len(per) * (len(per) - 1))) / nb
        print(f"   critère 3 du L20b1 : changements du côté fermé par épisode : {rr:.3f} ± {1.96 * se:.3f} "
              f"(épisodes {N} ; base 0,706 ± 0,013)")
    for lab, c in (("cible intérieure", 1), ("cible extérieure", -1)):
        sub = [r[2] for m in main for r in m["h1"] if r[0] == c]
        if sub:
            print(f"   information, {lab} : porteur vers l'axe (> 0,5 m/s) {100 * sum(1 for v in sub if v > 0.5) / len(sub):.1f} %"
                  f" ; vers la touche {100 * sum(1 for v in sub if v < -0.5) / len(sub):.1f} %")

    print("\n== H2 (critère déclaré) : porteur lancé, presseur devant à 5 m ou moins ; à portée de tacle dans la seconde, "
          "sans soutien moins avec soutien")
    alone, sup = (lambda r: r[1]), (lambda r: not r[1])
    na = sum(1 for m in main for r in m["h2"] if r[1])
    nsup = sum(1 for m in main for r in m["h2"] if not r[1])
    a2, s2 = _share(main, "h2", alone, lambda r: r[2]), _share(main, "h2", sup, lambda r: r[2])
    d2 = _diff(a2, s2)
    print(f"   épisodes : sans soutien {na / max(1, n):.1f}, avec soutien {nsup / max(1, n):.1f} par match ; à portée dans "
          f"1 s : sans {base._fmt(a2)}, avec {base._fmt(s2)}")
    print(f"   contraste : {_pts(d2)}   <- critère (contre - 5 points)")
    i2 = "ambiguë (puissance)" if min(na, nsup) < 1000 else _issue(d2, H2_THR, above_is_positive=True)
    print(f"   ISSUE H2 : {i2}  (positive = temporiser absent ; négative = il temporise déjà sans soutien)")
    for lab, sel in (("sans soutien", alone), ("avec soutien", sup)):
        print(f"   information, {lab} : à portée pendant l'épisode {base._fmt(_share(main, 'h2', sel, lambda r: r[3]))} ;"
              f" dépassé {base._fmt(_share(main, 'h2', sel, lambda r: r[4]))} ; part du temps à reculer en gardant "
              f"1,5 à 3 m {base._fmt(_mean(main, 'h2', sel, lambda r: r[5]))} ; tir dans les 10 s "
              f"{base._fmt(_share(main, 'h2', sel, lambda r: r[6]))}")

    print("\n== H3 (critère déclaré) : réception visée ; rapprochement de l'adversaire le plus proche / sa vitesse max, "
          "dos au jeu moins de face, tranches 2-4, 4-6, 6-8 m à poids égal")
    diffs, nd = [], 0
    for lo_, hi_ in BANDS_M:
        band = lambda r, lo_=lo_, hi_=hi_: lo_ <= r[2] < hi_ and r[4] is not None  # noqa: E731
        dos = _mean(main, "h3", lambda r, band=band: band(r) and r[0] == "dos au jeu", lambda r: r[4])
        face = _mean(main, "h3", lambda r, band=band: band(r) and r[0] == "de face", lambda r: r[4])
        k = sum(1 for m in main for r in m["h3"] if band(r) and r[0] == "dos au jeu")
        nd += k
        diffs.append(_diff(dos, face))
        print(f"   {lo_:.0f}-{hi_:.0f} m : dos au jeu {dos[0]:.3f} ({k}) ; de face {face[0]:.3f} ; différence "
              f"{diffs[-1][0]:+.3f}")
    if all(not math.isnan(x[0]) for x in diffs):
        mean = sum(x[0] for x in diffs) / len(diffs)
        hw = math.sqrt(sum(_hw(x) ** 2 for x in diffs)) / len(diffs)
        d3 = (mean, mean - hw, mean + hw)
    else:
        d3 = (math.nan, math.nan, math.nan)
    print(f"   différence moyenne (part de la vitesse max) : {d3[0]:+.3f} [{d3[1]:+.3f} ; {d3[2]:+.3f}]   <- critère (contre 0)")
    i3 = "ambiguë (puissance)" if nd < 500 else _issue(d3, 0.0, above_is_positive=False)
    print(f"   ISSUE H3 : {i3}  (positive = sortir fort absent)")
    for lo_, hi_ in BANDS_M:
        band = lambda r, lo_=lo_, hi_=hi_: lo_ <= r[2] < hi_  # noqa: E731
        print(f"   information, {lo_:.0f}-{hi_:.0f} m, à portée dans la seconde : dos au jeu "
              f"{base._fmt(_share(main, 'h3', lambda r, band=band: band(r) and r[0] == 'dos au jeu', lambda r: r[3]))} ; "
              f"de face {base._fmt(_share(main, 'h3', lambda r, band=band: band(r) and r[0] == 'de face', lambda r: r[3]))}")

    print("\n== H4 (critère déclaré, graines 0 à 199) : cas atteignables du L20a3 avec passe reçue ; ancien marqueur "
          "presseur au dernier pas avant la réception")
    sel4 = lambda r: l3.held(r) and r[4] and l3.received(r) and len(r) > 17  # noqa: E731
    n4 = sum(1 for m in results for r in m["rows"] if sel4(r))
    h4 = _share(results, "rows", sel4, lambda r: r[15])
    print(f"   cas : {n4} ; ancien marqueur presseur au dernier pas : {base._fmt(h4)}   <- critère (contre 50 %)")
    i4 = "ambiguë (puissance)" if n4 < 100 else _issue(h4, 0.5, above_is_positive=True)
    print(f"   ISSUE H4 : {i4}  (positive = l'ancien marqueur presse déjà ; négative = un autre presseur)")
    print(f"   information : au moins un pas {base._fmt(_share(results, 'rows', sel4, lambda r: r[16]))} ; majorité des pas "
          f"{base._fmt(_share(results, 'rows', sel4, lambda r: r[17]))}")
    for lab, c in (("ancien marqueur presseur", True), ("autre presseur", False)):
        print(f"   information, {lab} : au contact à la réception "
              f"{base._fmt(_share(results, 'rows', lambda r, c=c: sel4(r) and r[15] == c, lambda r: r[9]))}")


def main(argv) -> None:
    pa = argparse.ArgumentParser()
    pa.add_argument("matchs", type=int, nargs="?", default=2)
    pa.add_argument("--debut", type=int, default=0)
    pa.add_argument("--processus", type=int, default=1)
    pa.add_argument("--json")
    pa.add_argument("--analyse", nargs="+")
    pa.add_argument("--empreintes")
    a = pa.parse_args(argv)
    if a.analyse:
        res = []
        for f in a.analyse:
            with open(f, encoding="utf-8") as fh:
                res += json.load(fh)
        analyse(res, a.empreintes)
        return
    autotest()
    l3.autotest()
    t0 = time.perf_counter()
    idx = list(range(a.debut, a.debut + a.matchs))
    w = max(1, min(a.processus, a.matchs))
    if w == 1:
        res = [play(i) for i in idx]
    else:
        with ProcessPoolExecutor(w) as pool:
            res = list(pool.map(play, idx))
    if a.json:
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump(res, fh, ensure_ascii=False)
    analyse(res, a.empreintes)
    print(f"durée : {(time.perf_counter() - t0) / 60.0:.1f} min")


if __name__ == "__main__":
    main(sys.argv[1:])
