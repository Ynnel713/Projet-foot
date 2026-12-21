"""Sonde du ticket v2-realisme/L52a : zone du centre en retrait quand le porteur adverse est au ras de la ligne, mesure seule.

Contrat : fiche `L52a`, DEC-218 (Fred, niveau 1), écrit avant la série. Gabarit : `l20a_sonde_marquage.py` (observateur
par pas, enveloppe de `DefensiveRoles.update` qui relit les rôles). Lecture seule, aucun tirage.

Situations S (pas de 0,1 s) : porteur adverse de champ, ballon tenu (hors réception), à `S_DEPTH_M` ou moins de la ligne
de but défendue. Strates selon l'écart latéral au centre du but : A0 (<= 9,16 m, position de frappe), A (9,16 à
20,16 m, à côté du petit rectangle : décisive), B (20,16 à 25,16 m, zones du 10f allumées : témoin). Épisode : suite de
pas S d'une même équipe au ballon, sans coupure de plus de `GAP_S`. I1 se lit au pas où le porteur lâche ou perd le
ballon (dernier pas S suivi d'un pas où il ne l'a plus) ; les épisodes finis autrement sont rapportés à part.

Zone Z (décisive) : profondeur 9 à 20 m, écart latéral <= 9,16 m. Z' (sensibilité) : 5,5 à 16,5 m.

Lancement (PC) :
  .venv\\Scripts\\python.exe .scratch\\v2-realisme\\mesures\\l52a_sonde_retrait.py 100 --debut 0 --processus 18 \\
      --json .scratch\\v2-realisme\\mesures\\L52a-base-100.json --empreintes .scratch\\v2-realisme\\mesures\\L188-l99-sonde-100.json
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
import random  # noqa: E402
import statistics  # noqa: E402
import time  # noqa: E402
from collections import Counter  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from types import SimpleNamespace  # noqa: E402

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.pitch_geometry import PENALTY_AREA_WIDTH_M  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import defense as defense_module  # noqa: E402
from v2engine import match  # noqa: E402
from v2engine.defense import MARQUAGE, ZONE_HOLD_MARGIN_M, ZONE_SURFACE, box_zone_spots, own_goal  # noqa: E402
from v2engine.geometry import Vec2  # noqa: E402

# --- seuils d'instrument (DEC-218 ; aucun n'est une constante produit) ---------------------------------------------
S_DEPTH_M = 6.0                          # porteur « au ras de la ligne »
SIX_HALF_M = 9.16                        # demi-largeur de la petite surface
BOX_HALF_M = PENALTY_AREA_WIDTH_M / 2.0  # 20,16 m
EDGE_M = 5.0                             # strate B
Z_DEPTH = (9.0, 20.0)                    # Z : point de penalty et arc
ZP_DEPTH = (5.5, 16.5)                   # Z' : zone d'arrivée publiée (sensibilité)
Z_HALF_WIDTH_M = SIX_HALF_M
PENALTY_SPOT_M = 11.0
LINE_M = 6.0                             # I2
FREE_M = 3.0                             # I1b, I3
LANE_M = 1.5                             # I1c
SHOT_S = 3.0                             # I3
PASS_S = 3.0                             # I3
GAP_S = 0.5                              # coupure d'épisode
I1_THRESHOLD = 0.30
I1_LOW = 0.20
DIFF_THRESHOLD = 0.10
HALF_WIDTH_MAX = 0.075
BOOT = 2000
BOOT_SEED = 20261221

# colonnes d'un pas S
T, STRATE, EP, HELD, HELD_P, BEST, ON_LINE, HOLDERS, ZONES, ATT, ATT_FREE, LANE, FREE, REL = range(14)


def depth_lateral(team_defending: str, p: Vec2) -> tuple[float, float]:
    """Profondeur à la ligne de but défendue par `team_defending` et écart latéral au centre du but."""
    goal = own_goal(team_defending)
    return abs(p.x - goal.x), abs(p.y - goal.y)


def stratum(depth: float, lateral: float) -> str | None:
    if depth > S_DEPTH_M:
        return None
    if lateral <= SIX_HALF_M:
        return "A0"
    if lateral <= BOX_HALF_M:
        return "A"
    if lateral <= BOX_HALF_M + EDGE_M:
        return "B"
    return None


def in_band(depth: float, lateral: float, band: tuple[float, float]) -> bool:
    return band[0] <= depth <= band[1] and lateral <= Z_HALF_WIDTH_M


def penalty_spot(team_defending: str) -> Vec2:
    goal = own_goal(team_defending)
    inward = 1.0 if goal.x < 50.0 else -1.0
    return Vec2(goal.x + inward * PENALTY_SPOT_M, goal.y)


def segment_distance(p: Vec2, a: Vec2, b: Vec2) -> float:
    ab = b - a
    n2 = ab.x * ab.x + ab.y * ab.y
    if n2 <= 1e-12:
        return p.distance_to(a)
    u = max(0.0, min(1.0, ((p.x - a.x) * ab.x + (p.y - a.y) * ab.y) / n2))
    return p.distance_to(Vec2(a.x + u * ab.x, a.y + u * ab.y))


def snapshot(holder, players, roles: dict[str, str]) -> dict:
    """Mesures d'un pas S (sans l'état des zones ni le compte des libres, lus dans l'enveloppe)."""
    defending = "away" if holder.team == "home" else "home"
    spot = penalty_spot(defending)
    defenders = [q for q in players if q.team == defending and q.poste != "GK"]
    held = held_p = False
    best, on_line, holders, lane = 99.0, 0, [], False
    for q in defenders:
        qd, ql = depth_lateral(defending, q.position)
        on_line += qd <= LINE_M
        best = min(best, q.position.distance_to(spot))
        if in_band(qd, ql, Z_DEPTH):
            held = True
            holders.append([q.poste, roles.get(q.name, "sans rôle")])
        held_p = held_p or in_band(qd, ql, ZP_DEPTH)
        lane = lane or segment_distance(q.position, holder.position, spot) <= LANE_M
    att = att_free = 0
    for q in players:
        if q.team != holder.team or q.poste == "GK" or q.name == holder.name:
            continue
        qd, ql = depth_lateral(defending, q.position)
        if in_band(qd, ql, Z_DEPTH):
            att += 1
            att_free += all(d.position.distance_to(q.position) > FREE_M for d in defenders)
    return {"held": held, "held_p": held_p, "best": round(best, 3), "on_line": on_line, "holders": holders,
            "att": att, "att_free": att_free, "lane": lane}


class Probe:
    def __init__(self, dump: bool = False) -> None:
        self.roles: dict[str, str] = {}
        self.zones_active: dict[str, bool] = {}   # équipe en défense -> zones du 10f actives (après update)
        self.free: dict[str, int] = {}           # équipe en défense -> défenseurs libres au calcul des zones
        self.check = {"pas contrôlés": 0, "zone hors recalcul": 0, "zone en A hors marge": 0}
        self.ticks: list[list] = []
        self.ends: list[list] = []  # [strate, épisode, libéré] calculé à l'analyse ; ici : rien
        self.episode = 0
        self.last_s: tuple[float, str, str] | None = None  # (instant, équipe, porteur) du dernier pas S
        self.last_strate = ""
        self.prev_s_idx: int | None = None  # pas S enregistré à l'appel précédent de l'observateur
        self.prev_s_holder: str | None = None
        self.prev_holder = None
        self.receptions: list[list] = []
        self.dump = dump
        self.snaps: list[dict] = []

    def update(self, real):
        probe = self

        def wrapped(self, players, ball, bloc, now_s, situations=None, memory=None):
            held_before = dict(self.zones_held)
            real(self, players, ball, bloc, now_s, situations, memory)
            if ball.holder is None:
                return
            holder = next((p for p in players if p.name == ball.holder), None)
            if holder is None:
                return
            probe.roles = {n: a.role for n, a in self.assignments.items()}
            team = "away" if holder.team == "home" else "home"
            goal = own_goal(team)
            names = {p.name for p in players if p.team == team and p.poste != "GK"}
            zone_roles = {a.mate for n, a in self.assignments.items() if n in names and a.role == ZONE_SURFACE}
            probe.zones_active[team] = bool(self.zones_held.get(team))
            pressing = self.trigger_until.get(team, 0.0) > now_s
            probe.free[team] = sum(1 for n in names if n not in self.assignments
                                   or self.assignments[n].role == ZONE_SURFACE
                                   or (pressing and self.assignments[n].role == MARQUAGE and n in self.followed))
            # contrôle à 0 écart (DEC-218) : chaque rôle de zone correspond au recalcul de `box_zone_spots`
            spots = {z for z, _ in box_zone_spots(holder.position, goal, held_before.get(team, frozenset()))}
            probe.check["pas contrôlés"] += 1
            probe.check["zone hors recalcul"] += bool(zone_roles - spots)
            d, lat = depth_lateral(team, holder.position)
            if zone_roles and d <= S_DEPTH_M and lat <= BOX_HALF_M - ZONE_HOLD_MARGIN_M:
                probe.check["zone en A hors marge"] += 1
        return wrapped

    def observer(self, now_s, players, ball, scoring_team) -> None:
        name = ball.holder
        holder = next((p for p in players if p.name == name), None) if name is not None else None
        # le porteur du pas S précédent n'a plus le ballon : il l'a lâché ou perdu
        if self.prev_s_idx is not None and name != self.prev_s_holder:
            self.ticks[self.prev_s_idx][REL] = True
        self.prev_s_idx, self.prev_s_holder = None, None
        # réception après un pas S d'un coéquipier (I3)
        if holder is not None and name != self.prev_holder and ball.receiving and self.last_s is not None:
            t0, team0, giver = self.last_s
            if holder.team == team0 and name != giver and now_s - t0 <= PASS_S and holder.poste != "GK":
                defending = "away" if holder.team == "home" else "home"
                d, lat = depth_lateral(defending, holder.position)
                near = min((q.position.distance_to(holder.position) for q in players
                            if q.team == defending and q.poste != "GK"), default=99.0)
                self.receptions.append([round(now_s, 3), holder.team, name, self.last_strate,
                                        in_band(d, lat, Z_DEPTH), round(near, 3)])
        self.prev_holder = name
        if holder is None or holder.poste == "GK" or ball.receiving:
            return
        defending = "away" if holder.team == "home" else "home"
        d, lat = depth_lateral(defending, holder.position)
        s = stratum(d, lat)
        if s is None:
            return
        if self.last_s is None or now_s - self.last_s[0] > GAP_S or self.last_s[1] != holder.team:
            self.episode += 1
        self.last_s = (now_s, holder.team, name)
        self.last_strate = s
        m = snapshot(holder, players, self.roles)
        self.ticks.append([round(now_s, 3), s, self.episode, m["held"], m["held_p"], m["best"], m["on_line"],
                           m["holders"], self.zones_active.get(defending, False), m["att"], m["att_free"], m["lane"],
                           self.free.get(defending, -1), False])
        self.prev_s_idx, self.prev_s_holder = len(self.ticks) - 1, name
        if self.dump:
            self.snaps.append({"pas": len(self.ticks) - 1, "porteur": [name, holder.team, round(holder.position.x, 2),
                                                                      round(holder.position.y, 2)],
                               "joueurs": [[q.name, q.team, q.poste, round(q.position.x, 2), round(q.position.y, 2),
                                            self.roles.get(q.name, "")] for q in players]})


def play(i: int, dump: bool = False) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe(dump)
    cls = defense_module.DefensiveRoles
    real = cls.update
    cls.update = probe.update(real)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=90.0, observer=probe.observer)
    finally:
        cls.update = real
    shots = [[round(s.minute * 60.0, 3), s.team, s.player, s.outcome, s.xg, s.origin] for s in trace.shots]
    rows = []
    for r in probe.receptions:  # tir du receveur dans les SHOT_S secondes
        shot = next((s for s in shots if s[2] == r[2] and 0.0 <= s[0] - r[0] <= SHOT_S), None)
        rows.append(r + [shot is not None, shot is not None and shot[3] == "but", shot[4] if shot else None])
    out = {"match": i, "empreinte": fingerprint(trace), "pas": probe.ticks, "réceptions": rows,
           "contrôle": probe.check, "témoins": {"buts": trace.home_goals + trace.away_goals, "tirs": len(trace.shots)}}
    if dump:
        out["instantanés"] = probe.snaps
    return out


# --- lecture -------------------------------------------------------------------------------------------------------

def episode_ends(ticks: list[list]) -> dict[int, list]:
    """Dernier pas S de chaque épisode."""
    last: dict[int, list] = {}
    for t in ticks:
        last[t[EP]] = t
    return last


def per_match(results, s: str, col: int = HELD):
    """(Z vide au lâcher, épisodes lâchés, autres fins) par match pour la strate `s`."""
    out = []
    for r in results:
        ends = [t for t in episode_ends(r["pas"]).values() if t[STRATE] == s]
        rel = [t for t in ends if t[REL]]
        out.append((sum(1 for t in rel if not t[col]), len(rel), len(ends) - len(rel)))
    return out


def ratio_ci(pm) -> tuple[float, float, float]:
    num, den = sum(a for a, _, _ in pm), sum(b for _, b, _ in pm)
    if not den:
        return 0.0, 0.0, 0.0
    rng = random.Random(BOOT_SEED)
    n, vals = len(pm), []
    for _ in range(BOOT):
        pick = [pm[rng.randrange(n)] for _ in range(n)]
        d = sum(b for _, b, _ in pick)
        vals.append(sum(a for a, _, _ in pick) / d if d else 0.0)
    vals.sort()
    return num / den, vals[int(0.025 * BOOT)], vals[int(0.975 * BOOT) - 1]


def diff_ci(pa, pb) -> tuple[float, float, float]:
    def r(p):
        d = sum(b for _, b, _ in p)
        return sum(a for a, _, _ in p) / d if d else 0.0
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
    chk = Counter()
    for r in results:
        chk.update(r["contrôle"])
    print("contrôle de recalcul des zones : " + ", ".join(f"{k} {v}" for k, v in chk.items()))
    for s in ("A", "A0", "B"):
        pm = per_match(results, s)
        rel = sum(b for _, b, _ in pm)
        other = sum(c for _, _, c in pm)
        ticks = [t for r in results for t in r["pas"] if t[STRATE] == s]
        ends = [t for r in results for t in episode_ends(r["pas"]).values() if t[STRATE] == s and t[REL]]
        print(f"\nstrate {s} : {rel} épisodes finis par un lâcher ({rel / n:.2f} par match), {other} autres fins, "
              f"{len(ticks)} pas")
        if not ticks:
            continue
        v, lo, hi = ratio_ci(pm)
        print(f"  I1 Z vide au lâcher : {v:.3f} [{lo:.3f} ; {hi:.3f}] (demi-largeur {(hi - lo) / 2:.3f})")
        v2, lo2, hi2 = ratio_ci(per_match(results, s, HELD_P))
        print(f"  Z' vide au lâcher (sensibilité) : {v2:.3f} [{lo2:.3f} ; {hi2:.3f}]")
        print(f"  Z vide, part de tous les pas S : {sum(1 for t in ticks if not t[HELD]) / len(ticks):.3f}")
        print(f"  zones du 10f actives, part des pas : {sum(1 for t in ticks if t[ZONES]) / len(ticks):.3f}")
        if ends:
            fr = [t[FREE] for t in ends if t[FREE] >= 0]
            if fr:
                print(f"  I4 défenseurs libres au lâcher : médiane {statistics.median(fr):.1f}, moyenne "
                      f"{statistics.mean(fr):.2f}, part à 0 : {sum(1 for x in fr if x == 0) / len(fr):.3f}")
            print(f"  I1b attaquant dans Z au lâcher : {sum(1 for t in ends if t[ATT]) / len(ends):.3f} ; libre à "
                  f"{FREE_M:.0f} m : {sum(1 for t in ends if t[ATT_FREE]) / len(ends):.3f} ; dont Z vide : "
                  f"{sum(1 for t in ends if t[ATT] and not t[HELD]) / len(ends):.3f}")
            print(f"  I1c ligne porteur -> point de penalty coupée au lâcher : "
                  f"{sum(1 for t in ends if t[LANE]) / len(ends):.3f}")
            near = [t[BEST] for t in ends]
            print(f"  défenseur le plus proche du point de penalty au lâcher (m) : médiane {statistics.median(near):.2f}")
        print(f"  I2 défenseurs à {LINE_M:.0f} m ou moins de la ligne : moyenne {statistics.mean(t[ON_LINE] for t in ticks):.2f}")
        hold = Counter(tuple(h) for t in ends for h in t[HOLDERS])
        print("  tenants de Z au lâcher (poste/rôle) : " + ", ".join(f"{k[0]}/{k[1]} {c}" for k, c in hold.most_common(8)))
        recs = [x for r in results for x in r["réceptions"] if x[3] == s]
        inz = [x for x in recs if x[4]]
        print(f"  I3 réceptions après un pas S : {len(recs)} ; dans Z : {len(inz)} ({len(inz) / n:.2f} par match)")
        if inz:
            print(f"     dans Z sans défenseur à {FREE_M:.0f} m : {sum(1 for x in inz if x[5] > FREE_M) / len(inz):.3f} ; "
                  f"tir en {SHOT_S:.0f} s : {sum(1 for x in inz if x[6]) / len(inz):.3f} ; "
                  f"buts : {sum(1 for x in inz if x[7])}")
    # issue (DEC-218)
    pa, pb = per_match(results, "A"), per_match(results, "B")
    v, lo, hi = ratio_ci(pa)
    dv, dlo, dhi = diff_ci(pa, pb)
    ends_a = [t for r in results for t in episode_ends(r["pas"]).values() if t[STRATE] == "A" and t[REL] and t[FREE] >= 0]
    i4 = statistics.median(t[FREE] for t in ends_a) if ends_a else 0.0
    print(f"\nA - B (Z vide au lâcher) : {dv:+.3f} [{dlo:+.3f} ; {dhi:+.3f}] ; I4 médian en A : {i4:.1f}")
    rel_a = sum(b for _, b, _ in pa)
    if (hi - lo) / 2 > HALF_WIDTH_MAX or rel_a < n:
        verdict = "puissance insuffisante (graines 100 à 199)"
    elif hi < I1_THRESHOLD:
        verdict = "négative"
    elif v >= I1_THRESHOLD and lo > I1_LOW:
        if dv >= DIFF_THRESHOLD and dlo > 0.0 and i4 >= 1.0:
            verdict = "positive, cause = extinction des zones"
        elif (dlo <= DIFF_THRESHOLD <= dhi) and i4 >= 1.0:
            verdict = "ambiguë (A - B à moins d'un IC du seuil)"
        else:
            verdict = "défaut, cause ailleurs"
    else:
        verdict = "ambiguë (I1 à moins d'un IC d'un seuil)"
    print(f"issue (règle du contrat, lue par la session) : {verdict}")
    g = sum(r["témoins"]["buts"] for r in results) / n
    t = sum(r["témoins"]["tirs"] for r in results) / n
    print(f"témoins : buts {g:.2f}, tirs {t:.2f} par match")


def autotest() -> None:
    goal = own_goal("home")
    assert abs(goal.x) < 1e-9
    d, lat = depth_lateral("home", Vec2(3.0, goal.y + 15.0))
    assert abs(d - 3.0) < 1e-9 and abs(lat - 15.0) < 1e-9
    assert stratum(3.0, 15.0) == "A" and stratum(3.0, 5.0) == "A0" and stratum(3.0, 22.0) == "B"
    assert stratum(3.0, 30.0) is None and stratum(7.0, 15.0) is None
    assert in_band(11.0, 0.0, Z_DEPTH) and in_band(19.0, 9.0, Z_DEPTH) and not in_band(8.0, 0.0, Z_DEPTH)
    assert in_band(6.0, 0.0, ZP_DEPTH) and not in_band(6.0, 0.0, Z_DEPTH)
    spot_away = penalty_spot("away")
    assert abs(depth_lateral("away", spot_away)[0] - 11.0) < 1e-9
    # scène (DEC-218) : porteur adverse (away) à 3 m de la ligne de home, écart latéral 15 m
    def pl(name, team, poste, x, y):
        return SimpleNamespace(name=name, team=team, poste=poste, position=Vec2(x, y))
    holder = pl("att", "away", "AiD", 3.0, goal.y + 15.0)
    base = [holder, pl("gk", "home", "GK", 1.0, goal.y), pl("dc1", "home", "DC", 2.0, goal.y + 2.0),
            pl("dc2", "home", "DC", 2.0, goal.y - 2.0), pl("bu", "away", "BU", 10.0, goal.y + 1.0)]
    m = snapshot(holder, base, {})
    assert not m["held"] and m["on_line"] == 2 and m["att"] == 1 and m["att_free"] == 1, m
    m = snapshot(holder, base + [pl("mdc", "home", "MDC", 11.0, goal.y)], {"mdc": ZONE_SURFACE})
    assert m["held"] and m["holders"] == [["MDC", ZONE_SURFACE]] and m["att_free"] == 0 and m["best"] < 1e-9, m
    assert m["lane"]  # le MDC au point de penalty est sur la ligne porteur -> point
    m = snapshot(holder, base + [pl("mc", "home", "MC", 7.0, goal.y + 7.5)], {})
    assert m["lane"] and not m["held"], m  # sur la ligne de passe, hors de Z
    assert abs(segment_distance(Vec2(0.0, 1.0), Vec2(-1.0, 0.0), Vec2(1.0, 0.0)) - 1.0) < 1e-9
    print("  OK")


def _play_dump(i: int) -> dict:
    return play(i, dump=True)


def exemples(start: int, count: int, workers: int) -> None:
    """Imprime 10 pas par catégorie (Z tenue, Z vide en A ; B) des matchs `start` à `start + count - 1`, avec les
    positions, pour la vérification à la main (graines hors de la série : DEC-185)."""
    with ProcessPoolExecutor(max(1, min(workers, count))) as pool:
        results = list(pool.map(_play_dump, range(start, start + count)))
    print("empreintes : " + ", ".join(f"{r['match']} {r['empreinte'][:12]}" for r in results))
    cats = {"A, Z tenue": lambda t: t[STRATE] == "A" and t[HELD], "A, Z vide": lambda t: t[STRATE] == "A" and not t[HELD],
            "B": lambda t: t[STRATE] == "B"}
    for cat, f in cats.items():
        picked = [(r, k) for r in results for k, t in enumerate(r["pas"]) if f(t)]
        print(f"\n== {cat} : {len(picked)} pas, 10 premiers")
        for r, k in picked[:10]:
            t, s = r["pas"][k], next(x for x in r["instantanés"] if x["pas"] == k)
            print(f"match {r['match']} t={t[T]} strate={t[STRATE]} ép={t[EP]} Z={t[HELD]} Z'={t[HELD_P]} pen={t[BEST]} "
                  f"ligne={t[ON_LINE]} zones={t[ZONES]} att={t[ATT]}/{t[ATT_FREE]} coupe={t[LANE]} libres={t[FREE]} "
                  f"lâcher={t[REL]}")
            print(f"   porteur {s['porteur']}")
            team = s["porteur"][1]
            for q in s["joueurs"]:
                if q[2] != "GK":
                    side = "ATT" if q[1] == team else "DEF"
                    print(f"     {side} {q[2]:<4} ({q[3]:6.2f}, {q[4]:5.2f}) {q[5]}")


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
