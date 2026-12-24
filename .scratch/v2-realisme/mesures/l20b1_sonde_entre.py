r"""Sonde de la mesure corrigée du `L20b1` (DEC-182, contrat DEC-183 écrit le 20/12/2026 avant ce code) : le presseur
se place-t-il entre le porteur et le but quand la conduite menace plus que la passe ? Sous-classe de la sonde du `L20b`
(`l20b_sonde_cadrage.Probe`), lecture seule ; fonctionne sur la base (`cc01e79d`) comme sur le candidat.

Situations S : porteur dans un couloir latéral, presseur à 3 m ou moins, danger(point de conduite) > danger(receveur le
plus proche du but défendu, premier de `_lane`), ou aucun receveur.
Classement de la cible (C1, DEC-183 ; regroupement DEC-184) : « fermé » si sa projection sur le segment porteur ->
point de conduite tombe dans ]0 ; longueur] à au plus `TACKLE_RADIUS_M` du segment ; sinon « chemin libre », composantes
« derrière » (projection <= 0) et « côté ».
S1 : part « chemin libre » (descriptif, hors de la règle). S2 : porteur vers le but à 0,5 m/s ou plus, brut et
standardisé sur (lancé au pas précédent) x (distance au but < 30, 30-50, > 50 m). Défaut confirmé si les deux écarts
appariés S2 (candidat - base) ont leur intervalle entièrement sous 0 ; sinon retrait (DEC-182, DEC-184). Centres et
passes de côté : issue de la possession, descriptif (DEC-184).
Seuils de lecture, jamais des constantes du moteur.

Usage (PC) :
  série : .venv\Scripts\python.exe <chemin>\l20b1_sonde_entre.py 100 --processus 18 --json f.json --empreintes ref.json
  comparaison : ... l20b1_sonde_entre.py --comparer base.json candidat.json"""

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
import l20b_sonde_cadrage as lb  # noqa: E402
from v2engine import defense as defense_module  # noqa: E402
from v2engine.danger import danger  # noqa: E402
from v2engine.decision import DRIBBLE_REACH_M  # noqa: E402
from v2engine.defense import OPTION_RANGE_M, PRESSEUR, own_goal  # noqa: E402
from v2engine.geometry import Vec2, clamp_to_pitch  # noqa: E402
from v2engine.match import TACKLE_RADIUS_M  # noqa: E402
from v2engine.movement import PlayerState  # noqa: E402

PROGRESS_MPS = 0.5                 # S2 : porteur vers le but à 0,5 m/s ou plus ; strate « lancé » au même seuil
BANDS = (30.0, 50.0)               # strates de distance au but : < 30, 30-50, > 50 m
MIN_STEPS = 2000                   # pas S par moteur
MIN_STRATUM = 100                  # pas S par strate et par moteur
SIGN_TOL = 1e-6                    # information : classement par signe d'angle


def carry_point(holder: Vec2, goal: Vec2) -> Vec2:
    """Réplique de `defense.carry_point` (candidat) : conduite de `DRIBBLE_REACH_M` vers le centre du but, bornée."""
    to_goal = goal - holder
    if to_goal.length() < 1e-9:
        return clamp_to_pitch(holder)
    return clamp_to_pitch(clamp_to_pitch(holder + to_goal.normalized() * min(DRIBBLE_REACH_M, to_goal.length())))


def nearest_goal_receiver(holder: PlayerState, players: list[PlayerState], goal: Vec2) -> PlayerState | None:
    """Premier de `_lane` : partenaire de champ à `OPTION_RANGE_M` ou moins, le plus proche du but défendu (sans tirage)."""
    options = sorted((p for p in players if p.team == holder.team and p.name != holder.name and p.poste != "GK"
                      and p.position.distance_to(holder.position) <= OPTION_RANGE_M),
                     key=lambda p: p.position.distance_to(goal))
    return options[0] if options else None


def classify(point: Vec2, holder: Vec2, carry: Vec2) -> str:
    """C1 et DEC-184 : « fermé » (entre le porteur et le but, à portée de contact du chemin) ; sinon « chemin libre »,
    composante « derrière » (projection <= 0) ou « côté »."""
    seg, q = carry - holder, point - holder
    n = seg.length()
    if n < 1e-9:
        return "côté"
    t = (q.x * seg.x + q.y * seg.y) / n
    if t <= 0.0:
        return "derrière"
    perp = abs(seg.x * q.y - seg.y * q.x) / n
    return "fermé" if t <= n + 1e-9 and perp <= TACKLE_RADIUS_M else "côté"


def free(c: str) -> bool:
    """« Chemin libre » (DEC-184) : côté ou derrière le porteur."""
    return c != "fermé"


ISSUES = ("centre", "passe de côté", "passe vers l'avant", "passe en retrait", "passe, direction inconnue", "tir",
          "perte", "autre")
# lâchers du ballon (vérification à la main : la touche longue et le contrôle raté rattrapé par le même porteur ne
# lâchent pas le ballon ; il le perd quand le journal note « perte » ou « tacle contré »)
RELEASES = ("passe", "tir", "perte", "tacle contré")


def pass_direction(frm: Vec2, to: Vec2, goal: Vec2) -> str:
    """Passe vers l'avant, de côté ou en retrait, par rapport à la direction du but défendu (cônes à 45°)."""
    u = goal - frm
    d = to - frm
    if u.length() < 1e-9 or d.length() < 1e-9:
        return "de côté"
    u = u.normalized()
    prog = d.x * u.x + d.y * u.y
    lat = abs(u.x * d.y - u.y * d.x)
    return "vers l'avant" if prog >= lat else ("en retrait" if prog <= -lat else "de côté")


def band_of(dist: float) -> int:
    return 0 if dist < BANDS[0] else (1 if dist <= BANDS[1] else 2)


class Probe(lb.Probe):
    def __init__(self) -> None:
        super().__init__()
        self.s_rows: list = []
        self.prev: dict[str, tuple[float, float]] = {}  # porteur -> (instant, vitesse vers le but défendu)
        self.poss: dict | None = None   # possession en cours (issue : centres et passes de côté, DEC-184)
        self.poss_rows: list = []
        self.geometry = False           # --cas : géométrie de chaque pas pour la vérification à la main

    def _end_poss(self) -> None:
        q = self.poss
        if q is not None and q["S"]:
            self.poss_rows.append([q["who"], round(q["tS"], 2), round(q["t_end"], 2), q["pos"].x, q["pos"].y,
                                   q["goal"].x, q["goal"].y, None if q["tgt"] is None else (q["tgt"].x, q["tgt"].y)])
        self.poss = None

    def _watch(self, roles, players, ball, now_s) -> None:
        super()._watch(roles, players, ball, now_s)
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        if holder is None:
            q = self.poss
            if q is not None and q["tgt"] is None and getattr(ball, "receiver", None):
                r = next((p for p in players if p.name == ball.receiver), None)
                if r is not None and r.team == q["team"] and r.name != q["who"]:
                    q["tgt"] = r.position
            return
        if self.poss is None or self.poss["who"] != holder.name:
            self._end_poss()
            if holder.poste != "GK":
                opp = "away" if holder.team == "home" else "home"
                self.poss = {"who": holder.name, "team": holder.team, "goal": own_goal(opp), "S": False, "tS": 0.0,
                             "t_end": now_s, "pos": holder.position, "tgt": None}
        if holder.poste == "GK":
            return
        self.poss["t_end"], self.poss["pos"] = now_s, holder.position
        pname = next((n for n, a in roles.assignments.items() if a.role == PRESSEUR and a.mate == holder.name), None)
        presser = next((p for p in players if p.name == pname), None) if pname else None
        goal = own_goal(presser.team) if presser is not None else own_goal("away" if holder.team == "home" else "home")
        v_goal = lb.toward(holder.velocity, holder.position, goal)
        last = self.prev.get(holder.name)
        launched = last is not None and now_s - last[0] <= lb.STEP_GAP_S and last[1] >= PROGRESS_MPS
        self.prev = {holder.name: (now_s, v_goal)}
        if presser is None or abs(holder.position.y - lb.CENTER_Y) < lb.WIDE_M \
                or presser.position.distance_to(holder.position) > lb.REACH_M:
            return
        carry = carry_point(holder.position, goal)
        d_carry = danger(carry, holder.team)
        best = nearest_goal_receiver(holder, players, goal)
        s_best = best is None or d_carry > danger(best.position, holder.team)
        read_name = roles.lanes.get((presser.name, holder.name))
        read = next((p for p in players if p.name == read_name), None) if read_name else None
        s_read = None if read is None else d_carry > danger(read.position, holder.team)
        target = roles.assignments[pname].target
        ang = lb.inner_angle(target, holder.position, goal)
        if s_best:
            self.poss["S"], self.poss["tS"] = True, now_s
        geo = None
        if self.geometry:
            geo = {"t": round(now_s, 2), "porteur": holder.name, "porteur xy": (holder.position.x, holder.position.y),
                   "v porteur": (holder.velocity.x, holder.velocity.y), "presseur xy": (presser.position.x, presser.position.y),
                   "cible": (target.x, target.y), "conduite": (carry.x, carry.y), "but": (goal.x, goal.y),
                   "danger conduite": d_carry, "receveur": None if best is None else best.name,
                   "receveur xy": None if best is None else (best.position.x, best.position.y),
                   "danger receveur": None if best is None else danger(best.position, holder.team)}
        self.s_rows.append([
            s_best,                                                        # 0 situation S
            classify(target, holder.position, carry),                      # 1 classement C1 de la cible
            "axe" if ang >= 0.0 else "touche",                             # 2 côté de la cible
            "fermé" if ang >= -SIGN_TOL else "ouvert",                     # 3 sensibilité : signe d'angle
            classify(presser.position, holder.position, carry),            # 4 position réelle (information)
            v_goal >= PROGRESS_MPS,                                        # 5 S2 : progresse vers le but
            launched,                                                      # 6 strate : lancé au pas précédent
            band_of(holder.position.distance_to(goal)),                    # 7 strate : distance au but
            -math.copysign(1.0, holder.position.y - lb.CENTER_Y) * holder.velocity.y > PROGRESS_MPS,  # 8 vers l'axe
            s_read,                                                        # 9 S avec le receveur lu
            None if read is None or best is None else read.name != best.name,  # 10 lu ≠ premier de _lane
        ] + ([geo] if geo is not None else []))


def outcome(row: list, events: list) -> str:
    """Issue d'une possession avec pas S : premier lâcher du ballon par le porteur (journal), DEC-184."""
    who, tS, t_end = row[0], row[1], row[2]
    for ev in events:
        t = ev.minute * 60.0
        if t < tS - 0.15:
            continue
        if t > t_end + 0.5:
            break
        if ev.player != who or ev.kind not in RELEASES:
            continue
        if ev.kind == "passe":
            if ev.detail == "centre":
                return "centre"
            if row[7] is None:
                return "passe, direction inconnue"
            return "passe " + pass_direction(Vec2(row[3], row[4]), Vec2(*row[7]), Vec2(row[5], row[6]))
        return "tir" if ev.kind == "tir" else "perte"
    return "autre"


def play(i: int, geometry: bool = False) -> dict:
    clubs = base.load_clubs(base.CLUBS_PATH, "Ligue 1")
    probe = Probe()
    probe.geometry = geometry
    cls = defense_module.DefensiveRoles
    real = cls.update
    cls.update = probe.update(real)
    try:
        random.seed(base.AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = base.match.simulate_match(home, away, duration_minutes=90.0, observer=probe.observer)
    finally:
        cls.update = real
    probe._end_poss()
    events = sorted(trace.events, key=lambda e: e.minute)
    issues = [outcome(r, events) for r in probe.poss_rows]
    out = {"match": i, "empreinte": base.fingerprint(trace), "s": probe.s_rows, "issues": issues}
    if geometry:
        out["possessions"] = [r + [o] for r, o in zip(probe.poss_rows, issues)]
    return out


# ---------------------------------------------------------------- statistiques

def _paired(diffs: list[float]) -> tuple[float, float, float]:
    g = len(diffs)
    if g < 2:
        return math.nan, math.nan, math.nan
    mu = sum(diffs) / g
    se = math.sqrt(sum((x - mu) ** 2 for x in diffs) / (g - 1) / g)
    return mu, mu - 1.96 * se, mu + 1.96 * se


def strata_counts(rows: list, merge: dict[int, int]) -> dict[tuple, list[int]]:
    """Strate (lancé, bande fusionnée) -> [pas S, pas S où le porteur progresse]."""
    out: dict[tuple, list[int]] = {}
    for r in rows:
        if not r[0]:
            continue
        c = out.setdefault((r[6], merge.get(r[7], r[7])), [0, 0])
        c[0] += 1
        c[1] += int(r[5])
    return out


def standardized(base_m: list[dict], cand_m: list[dict]) -> tuple[tuple[float, float, float], dict]:
    """Écart apparié standardisé (candidat - base) : poids = parts des strates dans les pas S des deux moteurs réunis ;
    une strate absente d'un match pour un moteur est retirée de ce match pour les deux, poids renormalisés."""
    tot: dict[tuple, int] = {}
    for m in base_m + cand_m:
        for s, (n, _) in m.items():
            tot[s] = tot.get(s, 0) + n
    T = sum(tot.values())
    w = {s: n / T for s, n in tot.items()} if T else {}
    diffs = []
    for b, c in zip(base_m, cand_m):
        common = [s for s in w if b.get(s, [0])[0] > 0 and c.get(s, [0])[0] > 0]
        W = sum(w[s] for s in common)
        if W <= 0:
            continue
        rb = sum(w[s] * b[s][1] / b[s][0] for s in common) / W
        rc = sum(w[s] * c[s][1] / c[s][0] for s in common) / W
        diffs.append(rc - rb)
    return _paired(diffs), w


def raw_diff(base_res: list, cand_res: list, sel, cond) -> tuple[float, float, float]:
    diffs = []
    for b, c in zip(base_res, cand_res):
        nb = [r for r in b["s"] if sel(r)]
        nc = [r for r in c["s"] if sel(r)]
        if nb and nc:
            diffs.append(sum(1 for r in nc if cond(r)) / len(nc) - sum(1 for r in nb if cond(r)) / len(nb))
    return _paired(diffs)


def _pts(t) -> str:
    return "—" if math.isnan(t[0]) else f"{100 * t[0]:+.2f} [{100 * t[1]:+.2f} ; {100 * t[2]:+.2f}] points"


def _under0(t) -> bool:
    return not math.isnan(t[0]) and t[2] < 0.0


def describe(res: list, label: str) -> None:
    S = lambda r: r[0]  # noqa: E731
    n = len(res)
    ns = sum(1 for m in res for r in m["s"] if S(r))
    print(f"\n== {label} : {n} matchs ; pas du couloir {sum(len(m['s']) for m in res) / max(1, n):.1f} par match ; "
          f"pas S {ns / max(1, n):.1f} par match ({ns})")
    sh = lambda cond, sel=S: base._cluster([(sum(1 for r in m["s"] if sel(r) and cond(r)),  # noqa: E731
                                             sum(1 for r in m["s"] if sel(r))) for m in res])
    print(f"   cible chemin libre : {base._fmt(sh(lambda r: free(r[1])))} ; position réelle chemin libre : "
          f"{base._fmt(sh(lambda r: free(r[4])))}")
    for c in ("fermé", "côté", "derrière"):
        print(f"   cible {c:8s} : {base._fmt(sh(lambda r, c=c: r[1] == c))} ; position réelle {c} : "
              f"{base._fmt(sh(lambda r, c=c: r[4] == c))}")
    print(f"   chemin libre côté axe {base._fmt(sh(lambda r: free(r[1]) and r[2] == 'axe'))} ; côté touche "
          f"{base._fmt(sh(lambda r: free(r[1]) and r[2] == 'touche'))}")
    print(f"   sensibilité (signe d'angle) : côté touche {base._fmt(sh(lambda r: r[3] == 'ouvert'))}")
    print(f"   cible fermée, position chemin libre : {base._fmt(sh(lambda r: r[1] == 'fermé' and free(r[4])))}")
    print(f"   porteur progresse vers le but : {base._fmt(sh(lambda r: r[5]))} ; vers l'axe {base._fmt(sh(lambda r: r[8]))}")
    print(f"   strates (part des pas S) : " + " ; ".join(
        f"{'lancé' if la else 'non lancé'} {('<30', '30-50', '>50')[b]} m {100 * sh(lambda r, la=la, b=b: r[6] == la and r[7] == b)[0]:.1f} %"
        for la in (True, False) for b in (0, 1, 2)))
    npos = sum(len(m["issues"]) for m in res)
    print(f"   possessions avec pas S : {npos / max(1, n):.1f} par match ({npos}) ; issue : " + " ; ".join(
        f"{o} {base._fmt(base._cluster([(m['issues'].count(o), len(m['issues'])) for m in res]))}" for o in ISSUES))
    rd = [r for m in res for r in m["s"] if r[9] is not None]
    if rd:
        print(f"   information : S avec le receveur lu {100 * sum(1 for r in rd if r[9]) / len(rd):.1f} % des pas du "
              f"couloir avec receveur lu ; receveur lu ≠ premier de _lane (pas S) "
              f"{base._fmt(sh(lambda r: bool(r[10])))}")


def compare(base_res: list, cand_res: list, ref_base: str | None, ref_cand: str | None) -> None:
    base_res = sorted(base_res, key=lambda m: m["match"])
    cand_res = sorted(cand_res, key=lambda m: m["match"])
    assert [m["match"] for m in base_res] == [m["match"] for m in cand_res], "graines non appariées"
    print("== 0. validité de l'instrument")
    ok = True
    for lab, res, ref in (("base", base_res, ref_base), ("candidat", cand_res, ref_cand)):
        if ref:
            with open(ref, encoding="utf-8") as fh:
                rp = {m["match"]: m["empreinte"] for m in json.load(fh)}
            k = sum(1 for m in res if rp.get(m["match"]) == m["empreinte"])
            print(f"   {lab} : empreintes identiques à {os.path.basename(ref)} : {k} / {len(res)}")
            ok &= k == len(res)
    S = lambda r: r[0]  # noqa: E731
    nb = sum(1 for m in base_res for r in m["s"] if S(r))
    nc = sum(1 for m in cand_res for r in m["s"] if S(r))
    print(f"   pas S : base {nb}, candidat {nc} (minimum {MIN_STEPS})")
    ok &= min(nb, nc) >= MIN_STEPS
    # strates : fusion des bandes de distance (> 50 et < 30 avec 30-50) si une strate a moins de 100 pas S
    merge: dict[int, int] = {}
    for _ in range(3):
        bad = []
        for res in (base_res, cand_res):
            tot: dict[tuple, int] = {}
            for m in res:
                for s, (n, _) in strata_counts(m["s"], merge).items():
                    tot[s] = tot.get(s, 0) + n
            for la in (True, False):
                for b in sorted({merge.get(x, x) for x in (0, 1, 2)}):
                    if tot.get((la, b), 0) < MIN_STRATUM:
                        bad.append(b)
        if not bad:
            break
        for b in set(bad):
            if b == 1:
                merge = {0: 1, 1: 1, 2: 1}
            else:
                merge[b] = 1
    else:
        print("   strates : effectif insuffisant même après fusion -> pas de lecture, retour au propriétaire")
        ok = False
    print(f"   fusion des bandes de distance : {merge or 'aucune'}")
    describe(base_res, "base (cc01e79d)")
    describe(cand_res, "candidat (L20b1)")
    s1 = raw_diff(base_res, cand_res, S, lambda r: free(r[1]))
    s2 = raw_diff(base_res, cand_res, S, lambda r: r[5])
    s2s, w = standardized([strata_counts(m["s"], merge) for m in base_res],
                          [strata_counts(m["s"], merge) for m in cand_res])
    sens = raw_diff(base_res, cand_res, S, lambda r: r[3] == "ouvert")
    print("\n== écarts appariés par graine (candidat - base), intervalle à 95 %")
    print(f"   S1, cible « chemin libre » (descriptif, hors de la règle) : {_pts(s1)}")
    print(f"   S2 brut, porteur vers le but : {_pts(s2)}")
    print(f"   S2 standardisé (poids {', '.join(f'{k}: {v:.3f}' for k, v in sorted(w.items()))}) : {_pts(s2s)}")
    print(f"   sensibilité, part « côté touche » par signe d'angle : {_pts(sens)}")
    for o in ("centre", "passe de côté"):
        diffs = [c["issues"].count(o) / len(c["issues"]) - b["issues"].count(o) / len(b["issues"])
                 for b, c in zip(base_res, cand_res) if b["issues"] and c["issues"]]
        print(f"   issue de la possession « {o} » (descriptif, hors de la règle) : {_pts(_paired(diffs))}")
    per = nb / len(base_res)
    nob = sum(1 for m in base_res for r in m["s"] if S(r) and free(r[1]))
    print(f"   ampleur : base « chemin libre » {nob / len(base_res):.1f} pas S par match ({100 * nob / max(1, nb):.1f} % "
          f"des pas S) ; écart S2 brut ≈ {s2[0] * per:+.1f} pas par match (sur {per:.1f} pas S de la base)")
    print("   seule la réaction du porteur (S2 brut et standardisé) tranche ; S1, centres et passes de côté sont "
          "descriptifs ; aucun seuil d'ampleur (DEC-182, DEC-184)")
    if not ok:
        print("\nISSUE : instrument invalide -> pas de lecture, retour au propriétaire")
        return
    issue = "défaut confirmé (clôture sans nouvelle version)" if _under0(s2) and _under0(s2s) \
        else "défaut non confirmé (retrait du correctif)"
    print(f"\nISSUE (DEC-182, DEC-184) : {issue}")


# ---------------------------------------------------------------- autotests

def autotest() -> None:
    print("autotest L20b1 :")

    def p(name, team, x, y, vx=0.0, vy=0.0, poste="DC"):
        return PlayerState(name=name, team=team, poste=poste, position=Vec2(x, y), velocity=Vec2(vx, vy), pace=60,
                           acceleration=60, stamina=60, home_target=Vec2(x, y), attributes=None)
    goal = Vec2(0.0, 34.0)
    hp = Vec2(40.0, 60.0)                         # porteur côté y = 68 (touche au-dessus), but à gauche
    carry = carry_point(hp, goal)
    u = (goal - hp).normalized()
    nrm = Vec2(-u.y, u.x)                         # normale ; côté touche = y croissant
    touch = nrm if nrm.y > 0 else Vec2(-nrm.x, -nrm.y)
    on_line = hp + u * 1.2
    checks = [
        ("cible venue de l'axe qui rejoint la ligne porteur -> but : fermé", classify(on_line, hp, carry), "fermé"),
        ("cible sur la ligne décalée de 5 cm côté touche : fermé",
         classify(on_line + touch * 0.05, hp, carry), "fermé"),
        ("même cible, signe d'angle : ouvert (sensibilité)",
         "fermé" if lb.inner_angle(on_line + touch * 0.05, hp, goal) >= -SIGN_TOL else "ouvert", "ouvert"),
        ("cible côté touche restée côté touche, à plus de 1,5 m du segment : côté (chemin libre)",
         classify(hp + u * 0.5 + touch * 1.6, hp, carry), "côté"),
        ("cible à 85° de la ligne, à plus de 1,5 m du segment : côté (chemin libre)",
         classify(hp + (u * math.cos(math.radians(85)) + touch * math.sin(math.radians(85))) * 1.6, hp, carry),
         "côté"),
        ("cible derrière le porteur : derrière (chemin libre)", classify(hp - u * 1.0, hp, carry), "derrière"),
        ("chemin libre = côté ou derrière", (free("côté"), free("derrière"), free("fermé")), (True, True, False)),
        ("passe vers le but à 20° : vers l'avant", pass_direction(hp, hp + (u * math.cos(math.radians(20))
                                                                           + touch * math.sin(math.radians(20))) * 15, goal),
         "vers l'avant"),
        ("passe à 70° : de côté", pass_direction(hp, hp + (u * math.cos(math.radians(70))
                                                          + touch * math.sin(math.radians(70))) * 15, goal), "de côté"),
        ("passe à 150° : en retrait", pass_direction(hp, hp + (u * math.cos(math.radians(150))
                                                              + touch * math.sin(math.radians(150))) * 15, goal),
         "en retrait"),
        ("strate : porteur à 25 m -> bande 0, à 40 m -> 1, à 60 m -> 2",
         (band_of(25.0), band_of(40.0), band_of(60.0)), (0, 1, 2)),
    ]
    try:
        from v2engine.defense import carry_point as real_carry
        checks.append(("réplique du point de conduite égale à defense.carry_point",
                       carry.distance_to(real_carry(p("A", "away", 40.0, 60.0), goal)) < 1e-9, True))
    except ImportError:
        print("   (base : defense.carry_point absent, réplique vérifiée sur le candidat)")
    holder = p("A", "away", 40.0, 60.0)
    mates = [holder, p("B", "away", 30.0, 50.0), p("C", "away", 20.0, 40.0), p("D", "away", 10.0, 34.0, poste="GK"),
             p("E", "away", 75.0, 40.0)]
    roles = defense_module.DefensiveRoles()
    from v2engine.flux import DEFENSE
    DEFENSE.random = lambda: 0.0  # bon lecteur, sans consommer le flux
    try:
        lane = roles._lane(p("X", "home", 38.0, 58.0), holder, mates, goal)
    finally:
        del DEFENSE.random
    checks.append(("receveur = premier de _lane", nearest_goal_receiver(holder, mates, goal).name,
                   lane.name if lane else None))
    # standardisation : même taux par strate, compositions différentes -> écart standardisé nul, brut non nul
    b = [{(True, 0): [80, 60], (False, 2): [20, 2]}, {(True, 0): [80, 60], (False, 2): [20, 2]}]
    c = [{(True, 0): [20, 15], (False, 2): [80, 8]}, {(True, 0): [20, 15], (False, 2): [80, 8]}]
    st, _ = standardized(b, c)
    rb, rc = 62 / 100, 23 / 100
    checks.append(("standardisation : écart standardisé nul, brut non nul", (abs(st[0]) < 1e-12, abs(rc - rb) > 0.1),
                   (True, True)))
    for label, got, want in checks:
        print(f"   {label} -> {'OK' if got == want else 'ÉCHEC'} ({got})")
        if got != want:
            raise SystemExit("autotest en échec")
    reachability()


def reachability() -> None:
    """DEC-184 : chaque classe atteignable par `defense.press_point` réel, pour Aggression 1, 50 et 99."""
    print("atteignabilité (defense.press_point réel, porteur (40, 60), but (0, 34)) :")
    goal = Vec2(0.0, 34.0)
    hp = Vec2(40.0, 60.0)
    u = (goal - hp).normalized()
    nrm = Vec2(-u.y, u.x)
    touch = nrm if nrm.y > 0 else Vec2(-nrm.x, -nrm.y)
    carry = carry_point(hp, goal)

    def pl(name, team, at, agg=None):
        return PlayerState(name=name, team=team, poste="DC", position=at, velocity=Vec2(0.0, 0.0), pace=60,
                           acceleration=60, stamina=60, home_target=at,
                           attributes={"Aggression": agg} if agg is not None else None)
    holder = pl("A", "away", hp)
    for agg in (1, 50, 99):
        found = {}
        for k in range(36):               # approches tout autour du porteur, à 3 m
            ang = math.radians(10 * k)
            d = Vec2(math.cos(ang), math.sin(ang))
            presser = pl("P", "home", hp + d * 3.0, agg)
            spots = {"conduite (but)": defense_module.press_point(presser, holder, None, aim=goal)}
            for j in range(12):           # receveurs tout autour, à 12 m
                a2 = math.radians(30 * j)
                rec = pl(f"R{j}", "away", hp + Vec2(math.cos(a2), math.sin(a2)) * 12.0)
                spots[f"passe {30 * j}°"] = defense_module.press_point(presser, holder, rec)
            for why, spot in spots.items():
                found.setdefault(classify(spot, hp, carry), f"approche {10 * k}°, {why}")
        dist = defense_module.stop_distance_m(pl("P", "home", hp, agg))
        print(f"   Aggression {agg:2d} (distance d'arrêt {dist:.2f} m) : " + " ; ".join(
            f"{c} {'atteint (' + found[c] + ')' if c in found else 'inatteignable'}" for c in ("fermé", "côté", "derrière")))
        if "fermé" not in found or not ({"côté", "derrière"} & set(found)):
            raise SystemExit("atteignabilité en échec : une classe de la règle ou de S1 est inatteignable")


def cases(path: str, k_steps: int = 9, k_poss: int = 8) -> None:
    """Vérification à la main (DEC-184) : pas S et possessions tirés par une graine fixe, géométrie imprimée."""
    with open(path, encoding="utf-8") as fh:
        res = json.load(fh)
    rng = random.Random(20261220)
    rows = [r for m in res for r in m["s"] if r[0] and len(r) > 11]
    picks = []
    for c in ("fermé", "côté", "derrière"):
        sub = [r for r in rows if r[1] == c]
        picks += rng.sample(sub, min(len(sub), max(1, k_steps // 3)))
    for r in picks:
        print(json.dumps({"classe": r[1], "progresse": r[5], "lancé": r[6], "bande": r[7], **r[11]}, ensure_ascii=False))
    poss = [p for m in res for p in m.get("possessions", [])]
    for p in rng.sample(poss, min(len(poss), k_poss)):
        print(json.dumps({"porteur": p[0], "dernier pas S": p[1], "fin": p[2], "porteur xy": (p[3], p[4]),
                          "but": (p[5], p[6]), "receveur visé xy": p[7], "issue": p[8]}, ensure_ascii=False))


def main(argv) -> None:
    pa = argparse.ArgumentParser()
    pa.add_argument("matchs", type=int, nargs="?", default=2)
    pa.add_argument("--debut", type=int, default=0)
    pa.add_argument("--processus", type=int, default=1)
    pa.add_argument("--json")
    pa.add_argument("--empreintes")
    pa.add_argument("--comparer", nargs=2)
    pa.add_argument("--empreintes-base")
    pa.add_argument("--empreintes-candidat")
    pa.add_argument("--autotest", action="store_true")
    pa.add_argument("--geometrie", action="store_true")
    pa.add_argument("--cas")
    a = pa.parse_args(argv)
    if a.cas:
        cases(a.cas)
        return
    if a.comparer:
        with open(a.comparer[0], encoding="utf-8") as fh:
            rb = json.load(fh)
        with open(a.comparer[1], encoding="utf-8") as fh:
            rc = json.load(fh)
        compare(rb, rc, a.empreintes_base, a.empreintes_candidat)
        return
    autotest()
    lb.autotest()
    l3.autotest()
    if a.autotest:
        return
    t0 = time.perf_counter()
    idx = list(range(a.debut, a.debut + a.matchs))
    w = max(1, min(a.processus, a.matchs))
    if w == 1:
        res = [play(i, a.geometrie) for i in idx]
    else:
        with ProcessPoolExecutor(w) as pool:
            res = list(pool.map(play, idx, [a.geometrie] * len(idx)))
    if a.json:
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump(res, fh, ensure_ascii=False)
    if a.empreintes:
        with open(a.empreintes, encoding="utf-8") as fh:
            ref = {m["match"]: m["empreinte"] for m in json.load(fh)}
        print(f"empreintes identiques à {os.path.basename(a.empreintes)} : "
              f"{sum(1 for m in res if ref.get(m['match']) == m['empreinte'])} / {len(res)}")
    describe(res, "série")
    print(f"durée : {(time.perf_counter() - t0) / 60.0:.1f} min")


if __name__ == "__main__":
    main(sys.argv[1:])
