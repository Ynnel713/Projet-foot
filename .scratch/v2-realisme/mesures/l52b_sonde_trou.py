"""Sonde du ticket v2-realisme/L52b : réception adverse dans l'axe devant la surface selon l'état du milieu défensif (MDC),
mesure seule.

Contrat : fiche `L52b`, DEC-222 (Fred, niveau 1), écrit avant la série. Gabarit : `l52a_sonde_retrait.py` (observateur
par pas, enveloppe de `DefensiveRoles.update`), plus une enveloppe de `DefensiveRoles._compensate` qui relit ses entrées
et ses sorties exactes. Lecture seule, aucun tirage : ni `_willing`, ni `placement_error`, ni `leaves_the_bloc`, ni flux
`PLACEMENT` / `PERCEPTION` (l'erreur de placement d'un titulaire se relit par `Bloc.error_at`, sans tirage).

S : réception (premier pas où un joueur de champ devient porteur, en temps de réception, après une passe de son équipe),
en jeu courant (passeur sans coup de pied arrêté ni remise en jeu en cours), point de réception dans Zaxe (16,5 à 30 m de
la ligne, écart latéral <= PITCH_WIDTH_M / 6) ; Zaxe' (écart latéral <= 20,16 m) en sensibilité.
Strates au premier pas de la passe en vol (porteur virtuel du moteur, `defense.py:625-631`) : S1 au moins un MDC sorti
(`line_exit`), S0 chaque MDC à 5 m ou moins de sa place, Sint sinon ; « sans MDC » à part.
I1 : réception de S1 sans défenseur de champ à 5 m ou moins du receveur.
Cause (pour chaque I1 de S1, au même pas) : clone sans tirage de `_compensate`, MDC surveillé, candidats MC puis DC si un
autre DC tient sa place ; C4 trou non détecté, C1 candidat libre à temps, C2 candidat pris ailleurs, C3 personne à temps.

Lancement (PC) :
  .venv\\Scripts\\python.exe .scratch\\v2-realisme\\mesures\\l52b_sonde_trou.py 100 --debut 0 --processus 18 \\
      --json .scratch\\v2-realisme\\mesures\\L52b-base-100.json --empreintes .scratch\\v2-realisme\\mesures\\L188-l99-sonde-100.json
  analyse seule : ... --analyse f.json [--empreintes ...] ; autotest : ... --autotest ;
  exemples à vérifier à la main : ... --exemples 100 --nombre 10 --processus 10
"""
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
from ligue1sim.pitch_geometry import PENALTY_AREA_WIDTH_M  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import defense as defense_module  # noqa: E402
from v2engine import match  # noqa: E402
from v2engine.anticipation import reaction_delay_s  # noqa: E402
from v2engine.defense import (CASCADE_LEVELS, COMPENSATION, HOLE_AWAY_M, HOLE_DANGER_M, HOLE_FILLED_M,  # noqa: E402
                              MARQUAGE, _HOLE_POSTES, _rank, arrival_time_s, follow_probability, line_exit, own_goal)
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2  # noqa: E402
from v2engine.movement import PlayerState  # noqa: E402
from v2engine.situation import DEFENSE_PLACEE  # noqa: E402

# --- seuils d'instrument (DEC-222 ; aucun n'est une constante produit) ---------------------------------------------
ZAXE_DEPTH = (16.5, 30.0)
ZAXE_HALF_M = PITCH_WIDTH_M / 6.0        # tiers central de la largeur
ZAXEP_HALF_M = PENALTY_AREA_WIDTH_M / 2.0  # 20,16 m (sensibilité)
FREE_M = 5.0                             # I1 (rayon « place tenue » du ticket 09)
FREE3_M = 3.0
AT_PLACE_M = 5.0                         # S0
SHOT_S = 3.0
I1_THRESHOLD = 0.30
I1_LOW = 0.20
DIFF_THRESHOLD = 0.10
C1_THRESHOLD = 0.50
HALF_WIDTH_MAX = 0.075
MIN_RECEPTIONS = 300
BOOT = 2000
BOOT_SEED = 20261221

CAUSES = ("C1", "C2", "C3", "C4")


def depth_lateral(team_defending: str, p: Vec2) -> tuple[float, float]:
    goal = own_goal(team_defending)
    return abs(p.x - goal.x), abs(p.y - goal.y)


def in_zone(depth: float, lateral: float, half: float) -> bool:
    return ZAXE_DEPTH[0] <= depth <= ZAXE_DEPTH[1] and lateral <= half


def strate(mdcs: list, place_of, goal: Vec2) -> tuple[str, list]:
    """Strate de l'équipe qui défend : S1 (au moins un MDC sorti, `line_exit`), S0 (chaque MDC à 5 m ou moins de sa
    place), Sint, ou « sans MDC ». Retourne aussi [(nom, place, éloignement, sorti)] par MDC, dans l'ordre des joueurs."""
    if not mdcs:
        return "sans MDC", []
    info = []
    for m in mdcs:
        place = place_of(m)
        info.append((m.name, place, m.position.distance_to(place), line_exit(m.position, place, goal)))
    if any(x[3] for x in info):
        return "S1", info
    if all(x[2] <= AT_PLACE_M for x in info):
        return "S0", info
    return "Sint", info


def threats_of(players, holder, marked: set, ball, now_s: float) -> list:
    """Menaces telles que `_compensate` les voit (`defense.py:893-897`)."""
    out = [p for p in players if p.team == holder.team and p.poste != "GK" and p.name not in marked
           and ball.offside_out_until.get(p.name, 0.0) <= now_s]
    return [holder if p.name == holder.name else p for p in out]


def clone_compensate(players, holder, team: str, goal: Vec2, free_in: list, place_of, previous: dict, levels: dict,
                     threats: list, willing: dict, error_at, now_s: float) -> tuple[dict, int]:
    """Copie de `_compensate` (postes et rangs du moteur), sans tirage : l'accord Teamwork se lit dans `willing` (les
    tirages réels, relus juste après l'appel du moteur). Retourne ({titulaire absent: compensateur}, tirages absents)."""
    mates = [p for p in players if p.team == team and p.poste != "GK"]
    free = list(free_in)
    free_names = {p.name for p in free}
    ball_depth = abs(holder.position.x - goal.x)
    chosen_by, missing = {}, 0
    for owner in (p for p in mates if p.poste in _HOLE_POSTES):
        level = levels.get(owner.name, 0) + 1
        key = (COMPENSATION, owner.name)
        incumbent_name = previous.get(key) if previous.get(key) in free_names else None
        place = place_of(owner)
        depth = abs(place.x - goal.x)
        away = owner.position.distance_to(place)
        if level > CASCADE_LEVELS or away <= (HOLE_FILLED_M if incumbent_name else HOLE_AWAY_M) \
                or depth > PITCH_LENGTH_M / 2.0 or depth >= ball_depth \
                or any(m is not owner and m.name != incumbent_name
                       and m.position.distance_to(place) < HOLE_FILLED_M for m in mates):
            continue
        attacker = min(threats, key=lambda p: p.position.distance_to(place), default=None)
        if attacker is None or attacker.position.distance_to(place) > HOLE_DANGER_M:
            continue
        deadline = arrival_time_s(attacker, place)
        chosen = None
        for p in free:
            if p.name != incumbent_name:
                continue
            err = error_at(p, now_s)
            aimed = place + err if err is not None else place
            if min(p.position.distance_to(place), p.position.distance_to(aimed)) <= HOLE_FILLED_M \
                    or arrival_time_s(p, place) <= deadline:
                chosen = p
            break
        if chosen is None:
            ranked = sorted((p for p in free if p is not owner and _rank(p, owner) is not None),
                            key=lambda p: (_rank(p, owner), p.position.distance_to(place)))
            for p in ranked:
                if arrival_time_s(p, place) + reaction_delay_s(p) <= deadline:
                    k = (owner.name, p.name)
                    if k not in willing:
                        missing += 1
                        continue
                    if willing[k]:
                        chosen = p
                        break
        if chosen is None:
            continue
        chosen_by[owner.name] = chosen.name
        free.remove(chosen)
    return chosen_by, missing


def classify(owner, place_of, players, team: str, holder, goal: Vec2, threats: list, free_after: set,
             roles: dict, levels: dict) -> dict:
    """Contrefactuel (DEC-222) : la place du MDC `owner` comme trou, candidats MC (rang 0) puis DC si un autre DC est à
    5 m ou moins de sa place (rang 1), clauses du moteur ; aucun tirage (acceptation attendue 1 - prod(1 - p))."""
    mates = [p for p in players if p.team == team and p.poste != "GK"]
    place = place_of(owner)
    depth = abs(place.x - goal.x)
    out = {"place": [round(place.x, 2), round(place.y, 2)], "menace": None}
    if levels.get(owner.name, 0) + 1 > CASCADE_LEVELS:
        return dict(out, cause="C4", clause="cascade")
    if owner.position.distance_to(place) <= HOLE_AWAY_M:
        return dict(out, cause="C4", clause="MDC à 10 m ou moins de sa place")
    if depth > PITCH_LENGTH_M / 2.0:
        return dict(out, cause="C4", clause="place au-delà de la moitié")
    if depth >= abs(holder.position.x - goal.x):
        return dict(out, cause="C4", clause="place pas plus près du but que le ballon")
    if any(m is not owner and m.position.distance_to(place) < HOLE_FILLED_M for m in mates):
        return dict(out, cause="C4", clause="place déjà tenue")
    attacker = min(threats, key=lambda p: p.position.distance_to(place), default=None)
    if attacker is None or attacker.position.distance_to(place) > HOLE_DANGER_M:
        return dict(out, cause="C4", clause="menace à plus de 20 m")
    out["menace"] = attacker.name
    deadline = arrival_time_s(attacker, place)
    dcs = [p for p in mates if p.poste == "DC"]
    cands = []
    for p in mates:
        if p is owner:
            continue
        if p.poste == "MC":
            cands.append(p)
        elif p.poste == "DC" and any(q is not p and q.position.distance_to(place_of(q)) <= HOLE_FILLED_M for q in dcs):
            cands.append(p)
    intime = [p for p in cands if arrival_time_s(p, place) + reaction_delay_s(p) <= deadline]
    free_in = [p for p in intime if p.name in free_after]
    if free_in:
        acc = 1.0 - math.prod(1.0 - follow_probability(p) for p in free_in)
        return dict(out, cause="C1", clause="", acceptation=round(acc, 4), candidats=[p.poste for p in free_in])
    if intime:
        return dict(out, cause="C2", clause="", roles=[[p.poste, roles.get(p.name, "?")] for p in intime])
    return dict(out, cause="C3", clause="", candidats=len(cands))


def reception_metrics(receiver, players, defending: str, info: list) -> dict:
    """Mesures au pas de la réception (positions d'après le pas, comme à l'écran)."""
    defenders = [q for q in players if q.team == defending and q.poste != "GK"]
    near = min(defenders, key=lambda q: q.position.distance_to(receiver.position), default=None)
    dist = near.position.distance_to(receiver.position) if near else 99.0
    zempty = not any(in_zone(*depth_lateral(defending, q.position), ZAXE_HALF_M) for q in defenders)
    sorti = next((x for x in info if x[3]), None)
    place_empty = None
    if sorti is not None:
        place_empty = not any(q.position.distance_to(sorti[1]) <= FREE_M for q in defenders)
    return {"near": round(dist, 3), "near_poste": near.poste if near else "", "i1": dist > FREE_M,
            "i1_3": dist > FREE3_M, "zaxe_vide": zempty, "place_vide": place_empty}


class Probe:
    def __init__(self, dump: bool = False) -> None:
        self.comp: dict | None = None        # entrées et sorties de `_compensate` au tick en cours
        self.check = Counter()
        self.strates: dict[str, str] = {}    # équipe en défense -> strate du tick
        self.opened: dict[str, bool] = {}    # équipe en défense -> un MDC sorti au tick précédent
        self.open_class: dict[str, dict | None] = {}
        self.prev_virtual: str | None = None
        self.pass_snap: dict | None = None
        self.last_held: tuple | None = None  # (nom, équipe, cpa, instant) du dernier pas avec un porteur
        self.prev_holder = None
        self.inside: set[str] = set()
        self.rows: list[dict] = []
        self.entries: list[list] = []
        self.no_snap = Counter()
        self.dump = dump

    def compensate(self, real):
        probe = self

        def wrapped(self, players, ball, holder, team, goal, free, bloc, previous, levels, now_s):
            free_in = list(free)
            marked = {a.mate for a in self.assignments.values() if a.role == MARQUAGE}
            roles = {n: a.role for n, a in self.assignments.items()}
            real(self, players, ball, holder, team, goal, free, bloc, previous, levels, now_s)
            probe.comp = {"players": players, "ball": ball, "holder": holder, "team": team, "goal": goal,
                          "free_in": free_in, "free_after": {p.name for p in free}, "bloc": bloc,
                          "previous": dict(previous), "levels": dict(levels), "now_s": now_s, "marked": marked,
                          "roles": roles, "willing": dict(self.willing),
                          "real": {k[1]: v for k, v in self.holders.items() if k[0] == COMPENSATION}}
        return wrapped

    def update(self, real):
        probe = self

        def wrapped(self, players, ball, bloc, now_s, situations=None, memory=None):
            probe.comp = None
            real(self, players, ball, bloc, now_s, situations, memory)
            holder = self.pressed_holder
            virtual = holder if (holder is not None and ball.holder is None) else None
            first = virtual is not None and virtual.name != probe.prev_virtual
            probe.prev_virtual = virtual.name if virtual is not None else None
            c = probe.comp
            if holder is None or c is None or bloc is None:
                return
            team, goal = c["team"], c["goal"]

            def place_of(p):
                return bloc.reference(p, holder.position, DEFENSE_PLACEE, now_s)
            # contrôle à 0 écart (DEC-222) : le clone (postes du moteur) retrouve les compensateurs réels
            threats = threats_of(players, holder, c["marked"], ball, now_s)
            chosen, missing = clone_compensate(players, holder, team, goal, c["free_in"], place_of, c["previous"],
                                               c["levels"], threats, c["willing"], bloc.error_at, now_s)
            probe.check["appels contrôlés"] += 1
            probe.check["compensations réelles"] += len(c["real"])
            probe.check["écarts du clone"] += chosen != c["real"]
            probe.check["tirages absents"] += missing
            # places : la référence portée par les rôles du moteur égale le recalcul
            for n, a in self.assignments.items():
                if a.reference is None:
                    continue
                p = next(q for q in players if q.name == n)
                probe.check["places contrôlées"] += 1
                probe.check["places hors recalcul"] += place_of(p).distance_to(a.reference) > 1e-9
            mdcs = [p for p in players if p.team == team and p.poste == "MDC"]
            s, info = strate(mdcs, place_of, goal)
            probe.strates[team] = s
            roles_now = {n: a.role for n, a in self.assignments.items()}
            taken = dict(c["roles"], **{v: COMPENSATION for v in c["real"].values()})
            taken.update({n: "lecteur" for n in ball.readers})

            def cause():
                owner = next(m for m in mdcs if m.name == next(x for x in info if x[3])[0])
                return classify(owner, place_of, players, team, holder, goal, threats, c["free_after"], taken,
                                c["levels"])
            # sensibilité : classement au pas où le trou s'ouvre
            if s == "S1" and not probe.opened.get(team):
                probe.open_class[team] = cause()
            elif s != "S1":
                probe.open_class[team] = None
            probe.opened[team] = s == "S1"
            if first:
                snap = {"receveur": holder.name, "t": now_s, "strate": s, "n_mdc": len(mdcs),
                        "info": [[x[0], round(x[1].x, 2), round(x[1].y, 2), round(x[2], 2), x[3]] for x in info],
                        "places": [x[1] for x in info], "ouverture": probe.open_class.get(team)}
                if s == "S1":
                    name = next(x for x in info if x[3])[0]
                    role = roles_now.get(name) or ("lecteur" if name in ball.readers else
                                                   ("sans rôle, sorti du bloc" if self.leaving.get(name, (False, 0.0))[0]
                                                    else "sans rôle"))
                    snap.update(role=role, deux_sortis=sum(1 for x in info if x[3]) > 1, cause=cause())
                probe.pass_snap = snap
        return wrapped

    def observer(self, now_s, players, ball, scoring_team) -> None:
        name = ball.holder
        holder = next((p for p in players if p.name == name), None) if name is not None else None
        # réception (S) : nouveau porteur de champ, en temps de réception, après une passe de son équipe
        if holder is not None and name != self.prev_holder and ball.receiving and holder.poste != "GK" \
                and ball.last_pass_team == holder.team:
            defending = "away" if holder.team == "home" else "home"
            d, lat = depth_lateral(defending, holder.position)
            if in_zone(d, lat, ZAXEP_HALF_M):
                lh = self.last_held
                snap = self.pass_snap
                if lh is None or lh[1] != holder.team or lh[0] == name:
                    self.no_snap["passeur non retrouvé"] += 1
                elif lh[2]:
                    self.no_snap["coup de pied arrêté ou remise"] += 1
                elif snap is None or snap["receveur"] != name or snap["t"] < lh[3]:
                    self.no_snap["sans instantané de passe"] += 1
                else:
                    info = [(x[0], snap["places"][k], x[3], x[4]) for k, x in enumerate(snap["info"])]
                    m = reception_metrics(holder, players, defending, info)
                    row = {"t": round(now_s, 3), "équipe": holder.team, "receveur": name, "poste": holder.poste,
                           "zaxe": lat <= ZAXE_HALF_M, "strate": snap["strate"], "n_mdc": snap["n_mdc"],
                           "info": snap["info"], "role": snap.get("role"), "deux_sortis": snap.get("deux_sortis"),
                           "cause": snap.get("cause"), "ouverture": snap.get("ouverture"),
                           "pos": [round(holder.position.x, 2), round(holder.position.y, 2)], **m}
                    if self.dump:
                        row["joueurs"] = [[q.name, q.team, q.poste, round(q.position.x, 2), round(q.position.y, 2)]
                                          for q in players]
                    self.rows.append(row)
        self.prev_holder = name
        if holder is not None:
            cpa = (ball.set_piece is not None) or ball.box_restart_taker == name or ball.restart is not None
            self.last_held = (name, holder.team, cpa, now_s)
        # entrées sans ballon dans Zaxe (rapportées)
        attacking = holder.team if holder is not None else ball.last_pass_team
        inside = set()
        if attacking is not None:
            defending = "away" if attacking == "home" else "home"
            s = self.strates.get(defending)
            defenders = [q for q in players if q.team == defending and q.poste != "GK"]
            for q in players:
                if q.team != attacking or q.poste == "GK" or q.name == name:
                    continue
                if in_zone(*depth_lateral(defending, q.position), ZAXE_HALF_M):
                    inside.add(q.name)
                    if q.name not in self.inside and s in ("S1", "S0"):
                        free = all(dq.position.distance_to(q.position) > FREE_M for dq in defenders)
                        self.entries.append([s, free])
        self.inside = inside


def play(i: int, dump: bool = False) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe(dump)
    cls = defense_module.DefensiveRoles
    real_update, real_comp = cls.update, cls._compensate
    cls.update = probe.update(real_update)
    cls._compensate = probe.compensate(real_comp)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=90.0, observer=probe.observer)
    finally:
        cls.update, cls._compensate = real_update, real_comp
    shots = [[round(s.minute * 60.0, 3), s.team, s.player, s.outcome] for s in trace.shots]
    for r in probe.rows:
        shot = next((s for s in shots if s[2] == r["receveur"] and 0.0 <= s[0] - r["t"] <= SHOT_S), None)
        r["tir"], r["but"] = shot is not None, shot is not None and shot[3] == "but"
    return {"match": i, "empreinte": fingerprint(trace), "réceptions": probe.rows, "entrées": probe.entries,
            "exclues": dict(probe.no_snap), "contrôle": dict(probe.check),
            "témoins": {"buts": trace.home_goals + trace.away_goals, "tirs": len(trace.shots)}}


# --- lecture -------------------------------------------------------------------------------------------------------

def per_match(results, keep, hit):
    """(numérateur, dénominateur) par match."""
    return [(sum(1 for x in r["réceptions"] if keep(x) and hit(x)), sum(1 for x in r["réceptions"] if keep(x)))
            for r in results]


def ratio_ci(pm, seed=BOOT_SEED):
    num, den = sum(a for a, _ in pm), sum(b for _, b in pm)
    if not den:
        return 0.0, 0.0, 0.0
    rng = random.Random(seed)
    n, vals = len(pm), []
    for _ in range(BOOT):
        pick = [pm[rng.randrange(n)] for _ in range(n)]
        d = sum(b for _, b in pick)
        vals.append(sum(a for a, _ in pick) / d if d else 0.0)
    vals.sort()
    return num / den, vals[int(0.025 * BOOT)], vals[int(0.975 * BOOT) - 1]


def diff_ci(pa, pb):
    def r(p):
        d = sum(b for _, b in p)
        return sum(a for a, _ in p) / d if d else 0.0
    rng = random.Random(BOOT_SEED + 1)
    n, vals = len(pa), []
    for _ in range(BOOT):
        idx = [rng.randrange(n) for _ in range(n)]
        vals.append(r([pa[k] for k in idx]) - r([pb[k] for k in idx]))
    vals.sort()
    return r(pa) - r(pb), vals[int(0.025 * BOOT)], vals[int(0.975 * BOOT) - 1]


def analyse(results: list[dict], prints: str | None = None) -> None:
    results = sorted(results, key=lambda r: r["match"])
    n = len(results)
    print(f"matchs : {n}")
    if prints:
        with open(prints, encoding="utf-8") as f:
            d = json.load(f)
        ref = {m["match"]: m["empreinte"] for m in (d["matchs"] if isinstance(d, dict) else d)}
        print(f"empreintes identiques à {os.path.basename(prints)} : "
              f"{sum(1 for r in results if ref.get(r['match']) == r['empreinte'])}/{n}")
    chk, exc = Counter(), Counter()
    for r in results:
        chk.update(r["contrôle"])
        exc.update(r["exclues"])
    print("contrôle de recalcul : " + ", ".join(f"{k} {v}" for k, v in chk.items()))
    print("réceptions dans Zaxe' exclues : " + (", ".join(f"{k} {v}" for k, v in exc.items()) or "aucune"))
    rows = [x for r in results for x in r["réceptions"]]
    z = [x for x in rows if x["zaxe"]]
    print(f"\nréceptions retenues dans Zaxe : {len(z)} ({len(z) / n:.2f} par match) ; dans Zaxe' : {len(rows)}")
    for s in ("S1", "S0", "Sint", "sans MDC"):
        sub = [x for x in z if x["strate"] == s]
        if not sub:
            print(f"\nstrate {s} : 0")
            continue
        v, lo, hi = ratio_ci(per_match(results, lambda x, s=s: x["zaxe"] and x["strate"] == s, lambda x: x["i1"]))
        vp, lop, hip = ratio_ci(per_match(results, lambda x, s=s: x["strate"] == s, lambda x: x["i1"]))
        print(f"\nstrate {s} : {len(sub)} réceptions ({len(sub) / n:.2f} par match)")
        print(f"  I1 libre à {FREE_M:.0f} m : {v:.3f} [{lo:.3f} ; {hi:.3f}] (demi-largeur {(hi - lo) / 2:.3f})")
        print(f"  I1 à {FREE3_M:.0f} m : {sum(1 for x in sub if x['i1_3']) / len(sub):.3f} ; I1 dans Zaxe' : "
              f"{vp:.3f} [{lop:.3f} ; {hip:.3f}]")
        print(f"  Zaxe vide : {sum(1 for x in sub if x['zaxe_vide']) / len(sub):.3f}")
        pv = [x["place_vide"] for x in sub if x["place_vide"] is not None]
        if pv:
            print(f"  place du MDC sorti vide : {sum(pv) / len(pv):.3f}")
        print(f"  défenseur le plus proche (m) : médiane {statistics.median(x['near'] for x in sub):.2f} ; postes : "
              + ", ".join(f"{k} {c}" for k, c in Counter(x["near_poste"] for x in sub).most_common(6)))
        print(f"  nombre de MDC : " + ", ".join(f"{k} {c}" for k, c in sorted(Counter(x["n_mdc"] for x in sub).items())))
        tirs = sum(1 for x in sub if x["tir"])
        print(f"  tir du receveur en {SHOT_S:.0f} s : {tirs / len(sub):.3f} ; buts : {sum(1 for x in sub if x['but'])}")
        if s == "S1":
            print("  rôle du MDC sorti : " + ", ".join(f"{k} {c}" for k, c in Counter(x["role"] for x in sub).most_common()))
            print(f"  deux MDC sortis : {sum(1 for x in sub if x['deux_sortis'])}")
            i1 = [x for x in sub if x["i1"]]
            print(f"  cause des {len(i1)} réceptions I1 (au départ de la passe) :")
            cc = Counter(x["cause"]["cause"] for x in i1)
            for k in CAUSES:
                print(f"    {k} : {cc[k]} ({cc[k] / len(i1):.3f})" if i1 else f"    {k} : 0")
            print("    C4, clauses : " + ", ".join(f"{k} {c}" for k, c in Counter(
                x["cause"]["clause"] for x in i1 if x["cause"]["cause"] == "C4").most_common()))
            acc = [x["cause"]["acceptation"] for x in i1 if x["cause"]["cause"] == "C1"]
            if acc:
                print(f"    C1, acceptation attendue moyenne : {statistics.mean(acc):.3f} ; candidats : " + ", ".join(
                    f"{k} {c}" for k, c in Counter(p for x in i1 if x["cause"]["cause"] == "C1"
                                                   for p in x["cause"]["candidats"]).most_common()))
            c2 = Counter(tuple(rr) for x in i1 if x["cause"]["cause"] == "C2" for rr in x["cause"]["roles"])
            if c2:
                print("    C2, candidats et rôles : " + ", ".join(f"{k[0]}/{k[1]} {c}" for k, c in c2.most_common(8)))
            menace = sum(1 for x in i1 if x["cause"].get("menace") == x["receveur"])
            print(f"    menace retenue = receveur : {menace}")
            oc = Counter((x["ouverture"] or {}).get("cause", "absent") for x in i1)
            print("    sensibilité, classement au pas où le trou s'ouvre : "
                  + ", ".join(f"{k} {oc[k]}" for k in CAUSES + ("absent",)))
    ent = [e for r in results for e in r["entrées"]]
    for s in ("S1", "S0"):
        es = [e for e in ent if e[0] == s]
        if es:
            print(f"entrées sans ballon dans Zaxe en {s} : {len(es)} ({len(es) / n:.2f} par match), libres à "
                  f"{FREE_M:.0f} m : {sum(1 for e in es if e[1]) / len(es):.3f}")
    # issue (DEC-222)
    p1 = per_match(results, lambda x: x["zaxe"] and x["strate"] == "S1", lambda x: x["i1"])
    p0 = per_match(results, lambda x: x["zaxe"] and x["strate"] == "S0", lambda x: x["i1"])
    v, lo, hi = ratio_ci(p1)
    dv, dlo, dhi = diff_ci(p1, p0)
    i1 = [x for x in z if x["strate"] == "S1" and x["i1"]]
    c1 = sum(1 for x in i1 if x["cause"]["cause"] == "C1") / len(i1) if i1 else 0.0
    n1, n0 = sum(b for _, b in p1), sum(b for _, b in p0)
    print(f"\nS1 - S0 (I1) : {dv:+.3f} [{dlo:+.3f} ; {dhi:+.3f}] ; C1 : {c1:.3f} ; réceptions S1 {n1}, S0 {n0}")
    if (hi - lo) / 2 > HALF_WIDTH_MAX or n1 < MIN_RECEPTIONS or n0 < MIN_RECEPTIONS:
        verdict = "puissance insuffisante (graines 100 à 199)"
        if n1 < n:
            verdict += " ; moins d'une réception S1 par match"
    elif hi < I1_THRESHOLD:
        verdict = "négative"
    elif v >= I1_THRESHOLD and lo > I1_LOW:
        diff_ok = dv >= DIFF_THRESHOLD and dlo > 0.0
        if diff_ok and c1 >= C1_THRESHOLD:
            verdict = "positive (cause visée)"
        elif dlo <= DIFF_THRESHOLD <= dhi:
            verdict = "ambiguë (S1 - S0 à moins d'un IC du seuil)"
        else:
            verdict = "défaut, cause ailleurs"
    else:
        verdict = "ambiguë (I1 à moins d'un IC d'un seuil)"
    print(f"issue (règle du contrat, lue par la session) : {verdict}")
    g = sum(r["témoins"]["buts"] for r in results) / n
    t = sum(r["témoins"]["tirs"] for r in results) / n
    print(f"témoins : buts {g:.2f}, tirs {t:.2f} par match")


# --- autotest ------------------------------------------------------------------------------------------------------

def _p(name, team, poste, x, y):
    return PlayerState(name=name, team=team, poste=poste, position=Vec2(x, y), velocity=Vec2(0.0, 0.0), pace=60,
                       acceleration=60, stamina=60, home_target=Vec2(x, y), attributes=None)


def autotest() -> None:
    goal = own_goal("home")
    assert abs(goal.x) < 1e-9
    cy = goal.y
    assert in_zone(*depth_lateral("home", Vec2(20.0, cy + 11.0)), ZAXE_HALF_M)
    assert not in_zone(*depth_lateral("home", Vec2(20.0, cy + 12.0)), ZAXE_HALF_M)
    assert in_zone(*depth_lateral("home", Vec2(20.0, cy + 12.0)), ZAXEP_HALF_M)
    assert not in_zone(*depth_lateral("home", Vec2(16.0, cy)), ZAXE_HALF_M)
    assert not in_zone(*depth_lateral("home", Vec2(31.0, cy)), ZAXE_HALF_M)
    # scène (DEC-222) : domicile défend x = 0 ; place du MDC (18 ; centre), receveur adverse à 30 m, 6 m à côté de l'axe (13,4 m de la place)
    place = Vec2(18.0, cy)
    rec = _p("rec", "away", "MOC", 30.0, cy + 6.0)
    dc1, dc2 = _p("dc1", "home", "DC", 8.0, cy - 8.0), _p("dc2", "home", "DC", 8.0, cy + 8.0)
    places = {"mdc": place, "dc1": Vec2(8.0, cy - 8.0), "dc2": Vec2(8.0, cy + 8.0), "mc": Vec2(30.0, cy - 8.0)}

    def place_of(p):
        return places.get(p.name, p.position)
    mdc_out = _p("mdc", "home", "MDC", 40.0, cy)       # sorti de 22 m vers l'avant
    s, info = strate([mdc_out], place_of, goal)
    assert s == "S1" and info[0][3], info
    assert strate([_p("mdc", "home", "MDC", 21.0, cy)], place_of, goal)[0] == "S0"
    assert strate([_p("mdc", "home", "MDC", 26.0, cy)], place_of, goal)[0] == "Sint"   # 8 m
    assert strate([_p("mdc", "home", "MDC", 5.0, cy)], place_of, goal)[0] == "Sint"    # plus bas que sa place
    assert strate([], place_of, goal)[0] == "sans MDC"
    # I1 : aucun défenseur à 5 m du receveur
    base = [mdc_out, dc1, dc2, rec]
    m = reception_metrics(rec, base, "home", [("mdc", place, 16.0, True)])
    assert m["i1"] and m["place_vide"] and m["near_poste"] == "MDC", m
    m = reception_metrics(rec, base + [_p("x", "home", "MC", 31.0, cy + 2.0)], "home", [("mdc", place, 16.0, True)])
    assert not m["i1"], m
    # C1 : un MC libre à 6 m de la place (à moins de 5 m, la place serait déjà tenue)
    mc = _p("mc", "home", "MC", 18.0, cy + 6.0)
    players = base + [mc]
    th = [rec]
    r = classify(mdc_out, place_of, players, "home", rec, goal, th, {"mc", "dc1", "dc2"}, {}, {})
    assert r["cause"] == "C1" and 0.0 < r["acceptation"] < 1.0, r
    # C2 : le même MC marque ailleurs
    r = classify(mdc_out, place_of, players, "home", rec, goal, th, {"dc1", "dc2"}, {"mc": MARQUAGE}, {})
    assert r["cause"] == "C2" and r["roles"] == [["MC", MARQUAGE]], r
    # C3 : MC à 25 m, les centraux trop loin
    players3 = base + [_p("mc", "home", "MC", 43.0, cy + 3.0)]
    r = classify(mdc_out, place_of, players3, "home", rec, goal, th, {"mc", "dc1", "dc2"}, {}, {})
    assert r["cause"] == "C3", r
    # C4 : receveur à plus de 20 m de la place
    far = _p("rec", "away", "MOC", 29.0, cy + 20.0)
    r = classify(mdc_out, place_of, base[:3] + [far, mc], "home", far, goal, [far], {"mc"}, {}, {})
    assert r["cause"] == "C4" and r["clause"] == "menace à plus de 20 m", r
    # C4 : place pas plus près du but que le ballon
    low = _p("rec", "away", "MOC", 17.0, cy)
    r = classify(mdc_out, place_of, base[:3] + [low, mc], "home", low, goal, [low], {"mc"}, {}, {})
    assert r["cause"] == "C4" and r["clause"] == "place pas plus près du but que le ballon", r
    # DC candidat seulement si l'autre DC tient sa place
    dc_near = _p("dc1", "home", "DC", 12.0, cy - 4.0)
    pl = [mdc_out, dc_near, dc2, rec]
    r = classify(mdc_out, place_of, pl, "home", rec, goal, th, {"dc1", "dc2"}, {}, {})
    assert r["cause"] == "C1" and r["candidats"] == ["DC"], r
    pl = [mdc_out, dc_near, _p("dc2", "home", "DC", 20.0, cy + 25.0), rec]
    r = classify(mdc_out, place_of, pl, "home", rec, goal, th, {"dc1", "dc2"}, {}, {})
    assert r["cause"] == "C3", r
    print("  OK")


def _play_dump(i: int) -> dict:
    return play(i, dump=True)


def exemples(start: int, count: int, workers: int, per_cat: int = 10) -> None:
    """Imprime 10 réceptions par catégorie (graines hors série, DEC-185) avec les positions."""
    with ProcessPoolExecutor(max(1, min(workers, count))) as pool:
        results = list(pool.map(_play_dump, range(start, start + count)))
    print("empreintes : " + ", ".join(f"{r['match']} {r['empreinte'][:12]}" for r in results))
    z = [(r["match"], x) for r in results for x in r["réceptions"] if x["zaxe"]]
    cats = {"S1, I1 vrai": lambda x: x["strate"] == "S1" and x["i1"],
            "S1, I1 faux": lambda x: x["strate"] == "S1" and not x["i1"],
            "S0": lambda x: x["strate"] == "S0", "Sint": lambda x: x["strate"] == "Sint"}
    for c in CAUSES:
        cats[f"S1, I1, {c}"] = lambda x, c=c: x["strate"] == "S1" and x["i1"] and x["cause"]["cause"] == c
    for cat, f in cats.items():
        picked = [(mi, x) for mi, x in z if f(x)]
        print(f"\n== {cat} : {len(picked)} réceptions, {per_cat} premières")
        for mi, x in picked[:per_cat]:
            print(f"match {mi} t={x['t']} receveur {x['receveur']} ({x['poste']}, {x['équipe']}) {x['pos']} "
                  f"proche={x['near']} ({x['near_poste']}) I1={x['i1']} Zaxe vide={x['zaxe_vide']} "
                  f"place vide={x['place_vide']} MDC={x['info']} rôle={x['role']}")
            if x["cause"]:
                print(f"   cause {x['cause']}")
            for q in x["joueurs"]:
                if q[2] != "GK":
                    side = "ATT" if q[1] == x["équipe"] else "DEF"
                    print(f"     {side} {q[2]:<4} ({q[3]:6.2f}, {q[4]:5.2f}) {q[0]}")


def main(argv: list[str]) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=2)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--json")
    parser.add_argument("--analyse")
    parser.add_argument("--empreintes")
    parser.add_argument("--autotest", action="store_true")
    parser.add_argument("--exemples", type=int)
    parser.add_argument("--nombre", type=int, default=1)
    args = parser.parse_args(argv)
    print("autotest (géométrie et scène) :")
    autotest()
    if args.autotest:
        return
    if args.exemples is not None:
        exemples(args.exemples, args.nombre, args.processus)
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
