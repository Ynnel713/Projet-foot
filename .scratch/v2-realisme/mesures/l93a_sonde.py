"""Sonde du ticket v2-realisme/L93a : interception maîtrisée (H1), défenseur pressé dans ses 35 m (H2), origine des
sorties (H3) ; mesure seule.

Contrat : fiche `L93a`, DEC-224 (Fred, niveau 1), écrit avant la série. Gabarit : `l52b_sonde_trou.py` (observateur par
pas, enveloppes de fonctions du moteur). Lecture seule, aucun tirage : enveloppes de `match._ball_contacts`,
`match.attempt_control`, `match.choose_action` et `match._ball_out`, qui appellent la fonction réelle à l'identique ; les
calculs ajoutés (`control_probability`, `pass_success_probability`, `foot_clearance_options`, `pressure`) sont purs (aucun
flux `PASSE` ni `PERCEPTION`).

H1 : S1 = premier contact au sol d'un joueur de champ adverse avec une passe en vol (dernier événement : passe ou remise
de l'autre équipe), passeur sans coup de pied arrêté ni remise en jeu. Sd : ballon >= 14 m/s ET (écart / portée >= 0,7
OU joueur >= 5,5 m/s OU angle > 45°) ; Sf : ballon < 8 m/s, angle <= 45°, écart / portée < 0,5, joueur < 5,5 m/s.
I1 = part contrôlée en Sd.
H2 : épisode = première décision S2 (au pied, joueur de champ, ni une touche ni tête ni coup de pied arrêté ni remise,
<= 35 m de sa ligne, pression > 0) d'une possession du porteur ; S2s : aucune passe au sol >= 0,7 ; I2a dégagement ;
I2b perte dans son tiers (adversaire porteur en 5 s à <= 35 m de la ligne de l'équipe) ; cause Cv / Cp / Ce.
H3 : dernier geste du ballon avant chaque touche, corner, sortie de but.

Lancement (PC) :
  .venv\\Scripts\\python.exe .scratch\\v2-realisme\\mesures\\l93a_sonde.py 100 --debut 0 --processus 18 \\
      --json .scratch\\v2-realisme\\mesures\\L93a-base-100.json --empreintes .scratch\\v2-realisme\\mesures\\L188-l99-sonde-100.json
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
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import match  # noqa: E402
from v2engine.bloc import BUILD_UP_ZONE_M  # noqa: E402
from v2engine.decision import foot_clearance_options  # noqa: E402
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2  # noqa: E402
from v2engine.movement import FACING_RUN_SPEED_MPS, PlayerState  # noqa: E402
from v2engine.possession import control_probability, pass_success_probability, pressure  # noqa: E402
from v2engine.trace import (ARRET, CONTRE, CONTROLE_RATE, DEGAGEMENT, PASSE, PERTE, REMISE, TACLE_CONTRE,  # noqa: E402
                            TACLE_GLISSE, TIR, TOUCHE_LONGUE)

# --- seuils d'instrument (DEC-224 ; aucun n'est une constante produit) ---------------------------------------------
FAST_MPS = 14.0
SLOW_MPS = 8.0
EDGE_RATIO = 0.7
EASY_RATIO = 0.5
FACE_DEG = 45.0
BACK_DEG = 90.0
RUN_MPS = FACING_RUN_SPEED_MPS          # 5,5 m/s (movement)
ZONE_M = BUILD_UP_ZONE_M                # 35 m (bloc), condition de `foot_clearance_options`
SAFE = 0.7
SAFE_SENS = (0.6, 0.8)
LOSS_S = 5.0
MISS_S = 5.0
SHOT_S = 10.0
TOUCHLINE_NEAR_M = 10.0
I1_POS, I1_POS_LOW, I1_NEG_HIGH = 0.75, 0.70, 0.60
I2A_HIGH = 0.15
I2B_POS, I2B_LOW = 0.30, 0.25
DIFF_THRESHOLD = 0.10
CV_THRESHOLD = 0.50
MIN_CASES = 300
HALF_I1_I2B = 0.05
HALF_I2A = 0.075
BOOT = 2000
BOOT_SEED = 20261222

PASS_KINDS = (PASSE, REMISE)


def speed_band(v: float) -> str:
    return "<8" if v < SLOW_MPS else ("8-14" if v < FAST_MPS else ">=14")


def angle_band(deg: float) -> str:
    return "face" if deg <= FACE_DEG else ("latéral" if deg <= BACK_DEG else "dos")


def group_of(speed: float, ratio: float, run: float, angle: float) -> str:
    """Sd (difficile), Sf (facile) ou autre (DEC-224)."""
    if speed >= FAST_MPS and (ratio >= EDGE_RATIO or run >= RUN_MPS or angle > FACE_DEG):
        return "Sd"
    if speed < SLOW_MPS and angle <= FACE_DEG and ratio < EASY_RATIO and run < RUN_MPS:
        return "Sf"
    return "autre"


def from_own_line(team: str, x: float) -> float:
    return x if team == "home" else PITCH_LENGTH_M - x


def cause_of(clear_value: float | None, chosen_value: float) -> str:
    """Cv : le dégagement vaut moins que l'action choisie ; Cp : autant ou plus, non choisi ; Ce : option absente."""
    if clear_value is None:
        return "Ce"
    return "Cv" if clear_value < chosen_value else "Cp"


_H3 = {PASSE: "passe", REMISE: "passe", DEGAGEMENT: "dégagement", TACLE_CONTRE: "tacle", TACLE_GLISSE: "tacle",
       CONTRE: "contre", TIR: "tir", ARRET: "gardien", TOUCHE_LONGUE: "conduite", PERTE: "perte (contact)"}


def h3_category(kind: str | None, detail: str | None, miss_kind: str | None) -> str:
    if kind == CONTROLE_RATE:
        return f"contrôle raté, {miss_kind or 'autre'}"
    if kind == DEGAGEMENT:
        return f"dégagement, {detail or '?'}"
    return _H3.get(kind, f"autre : {kind}")


class Probe:
    def __init__(self, dump: bool = False) -> None:
        self.dump = dump
        self.ball = None
        self.now = 0.0
        self.prev_air = False
        self.cur_holder = None
        self.spell_start = 0.0
        self.last_held = None            # (nom, équipe, coup de pied arrêté ou remise, t)
        self.ctx = None                  # contexte du pas, posé par `_ball_contacts`
        self.inter = []                  # H1 : interceptions (et contacts du gardien)
        self.aimed = []                  # réceptions visées (vitesse, contrôlé, chance)
        self.pending_miss = []           # [index, t, équipe de l'intercepteur]
        self.last_miss = {}              # nom -> (t, "interception" | "réception visée" | "autre")
        self.episodes = []               # H2
        self.open_ep = {}                # clé de possession -> index d'épisode
        self.decisions = []              # H2 par décision (sensibilité)
        self.clearances = []             # dégagements au pied lancés en épisode : [index, t, issue]
        self.outs = []                   # H3
        self.check = Counter()

    # --- enveloppes -------------------------------------------------------------------------------------------
    def contacts(self, real):
        probe = self

        def wrapped(start, end, dt, players, ball):
            hits = real(start, end, dt, players, ball)
            last = ball.log.last_event() if ball.log is not None else None
            probe.ctx = {"hits": {p.name: (gap, match._reach_radius(p, ball)) for _, gap, p in hits},
                         "kind": last.kind if last else None, "team": last.team if last else None,
                         "passer": last.player if last else None,
                         "receiver": ball.receiver, "readers": set(ball.readers), "air": probe.prev_air}
            return hits
        return wrapped

    def control(self, real):
        probe = self

        def wrapped(player, ball_velocity=Vec2(0.0, 0.0), opponents=()):
            chance = control_probability(player, ball_velocity, opponents)
            ok = real(player, ball_velocity, opponents)
            ctx = probe.ctx
            speed = ball_velocity.length()
            kind = "autre"
            if ctx is not None and player.name in ctx["hits"] and not ctx["air"]:
                if ctx["receiver"] == player.name:
                    kind = "réception visée"
                    probe.aimed.append([round(speed, 3), ok, round(chance, 4), player.poste])
                elif ctx["kind"] in PASS_KINDS and ctx["team"] is not None and ctx["team"] != player.team:
                    lh = probe.last_held
                    cpa = lh is not None and lh[0] == ctx["passer"] and lh[2]
                    gap, radius = ctx["hits"][player.name]
                    angle = match._ball_facing_deg(player.facing, ball_velocity)
                    run = player.velocity.length()
                    ratio = gap / radius if radius > 1e-9 else 0.0
                    row = {"t": round(probe.now, 3), "équipe": player.team, "joueur": player.name,
                           "poste": player.poste, "v": round(speed, 3), "ratio": round(ratio, 4),
                           "course": round(run, 3), "angle": round(angle, 2),
                           "lecteur": player.name in ctx["readers"], "contrôlé": ok, "chance": round(chance, 4),
                           "cpa": cpa, "groupe": group_of(speed, ratio, run, angle), "suite": None}
                    if probe.dump:
                        row["brut"] = {"ballon_v": [round(ball_velocity.x, 3), round(ball_velocity.y, 3)],
                                       "cap": [round(player.facing.x, 4), round(player.facing.y, 4)],
                                       "vitesse_joueur": [round(player.velocity.x, 3), round(player.velocity.y, 3)],
                                       "écart": round(gap, 4), "portée": round(radius, 4)}
                    probe.inter.append(row)
                    kind = "interception"
                    if not ok and not cpa:
                        probe.pending_miss.append([len(probe.inter) - 1, probe.now, player.team])
            if not ok:
                probe.last_miss[player.name] = (probe.now, kind)
            probe.ctx = None
            return ok
        return wrapped

    def decide(self, real):
        probe = self

        def wrapped(holder, players, goal, keeper, mode=None, planned=None, felt=None, set_piece=False,
                    seen_opponents=None, one_touch=False, build_up=False, pressed=False, header=False, **kw):
            action = real(holder, players, goal, keeper, mode, planned, felt, set_piece, seen_opponents, one_touch,
                          build_up, pressed, header, **kw)
            if header or one_touch or set_piece or holder.poste == "GK":
                return action
            ball = probe.ball
            if ball is not None and (ball.restart is not None or ball.box_restart_taker == holder.name
                                     or ball.set_piece is not None):
                return action
            if from_own_line(holder.team, holder.position.x) >= ZONE_M:
                return action
            rivals = [p for p in players if p.team != holder.team]
            if pressure(holder, rivals) == 0.0:
                return action
            mates = [p for p in players if p.team == holder.team and p.name != holder.name]
            best = max((pass_success_probability(holder, m, rivals) for m in mates), default=0.0)
            clear = foot_clearance_options(holder, players, mode)
            clear_value = clear[0].value if clear else None
            probe.decisions.append([round(best, 4), action.kind])
            key = (holder.name, probe.spell_start if probe.cur_holder == holder.name else probe.now)
            idx = probe.open_ep.get(key)
            if idx is None:
                lateral = min(holder.position.y, PITCH_WIDTH_M - holder.position.y)
                ep = {"t": round(probe.now, 3), "équipe": holder.team, "joueur": holder.name, "poste": holder.poste,
                      "sûre": round(best, 4), "choix": action.kind, "valeur_choix": round(action.value, 5),
                      "valeur_dégagement": None if clear_value is None else round(clear_value, 5),
                      "cause": cause_of(clear_value, action.value), "dégagé": False, "perte": False,
                      "perte_loin": False, "latéral": round(lateral, 2),
                      "ligne": round(from_own_line(holder.team, holder.position.x), 2), "résolu": False}
                if probe.dump:
                    ep["joueurs"] = [[q.name, q.team, q.poste, round(q.position.x, 2), round(q.position.y, 2)]
                                     for q in players]
                probe.episodes.append(ep)
                idx = len(probe.episodes) - 1
                probe.open_ep[key] = idx
            if action.kind == "clearance":
                probe.episodes[idx]["dégagé"] = True
                probe.clearances.append([idx, probe.now, None])
            return action
        return wrapped

    def ball_out(self, real):
        probe = self

        def wrapped(ball, line, point, players, now_s, fouls):
            last = ball.log.last_event() if ball.log is not None else None
            kind, detail = (last.kind, last.detail) if last else (None, None)
            miss = probe.last_miss.get(last.player) if last is not None and kind == CONTROLE_RATE else None
            real(ball, line, point, players, now_s, fouls)
            out = ball.restart.kind if ball.restart is not None else "autre"
            probe.outs.append([out, h3_category(kind, detail, miss[1] if miss else None)])
            for m in probe.pending_miss:
                if m[1] is not None and now_s - m[1] <= MISS_S:
                    probe.inter[m[0]]["suite"] = out
                    m[1] = None
            for c in probe.clearances:
                if c[2] is None:
                    c[2] = out
            return None
        return wrapped

    # --- observateur ------------------------------------------------------------------------------------------
    def observer(self, now_s, players, ball, scoring_team) -> None:
        self.ball, self.now = ball, now_s
        name = ball.holder
        holder = next((p for p in players if p.name == name), None) if name is not None else None
        if name != self.cur_holder:
            if holder is not None:
                for m in self.pending_miss:
                    if m[1] is not None and now_s - m[1] <= MISS_S:
                        self.inter[m[0]]["suite"] = "coéquipier" if holder.team == m[2] else "adversaire"
                        m[1] = None
                for c in self.clearances:
                    if c[2] is None:
                        c[2] = "coéquipier" if holder.team == self.episodes[c[0]]["équipe"] else "adversaire"
                for ep in self.episodes:
                    if ep["résolu"] or holder.team == ep["équipe"]:
                        continue
                    if now_s - ep["t"] <= LOSS_S:
                        ep["perte"] = from_own_line(ep["équipe"], holder.position.x) <= ZONE_M
                        ep["perte_loin"] = not ep["perte"]
                    ep["résolu"] = True
            self.cur_holder, self.spell_start = name, now_s
        for m in self.pending_miss:
            if m[1] is not None and now_s - m[1] > MISS_S:
                self.inter[m[0]]["suite"] = "libre"
                m[1] = None
        for ep in self.episodes:
            if not ep["résolu"] and now_s - ep["t"] > LOSS_S:
                ep["résolu"] = True
        if holder is not None:
            cpa = (ball.set_piece is not None) or ball.box_restart_taker == name or ball.restart is not None
            self.last_held = (name, holder.team, cpa, now_s)
        self.prev_air = ball.z > 0.0 or ball.vz != 0.0


def play(i: int, dump: bool = False) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe(dump)
    real = (match._ball_contacts, match.attempt_control, match.choose_action, match._ball_out)
    match._ball_contacts = probe.contacts(real[0])
    match.attempt_control = probe.control(real[1])
    match.choose_action = probe.decide(real[2])
    match._ball_out = probe.ball_out(real[3])
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=90.0, observer=probe.observer)
    finally:
        match._ball_contacts, match.attempt_control, match.choose_action, match._ball_out = real
    shots = [[round(s.minute * 60.0, 3), s.team, s.outcome] for s in trace.shots]
    for ep in probe.episodes:
        ep["tir_adverse"] = any(s[1] != ep["équipe"] and 0.0 <= s[0] - ep["t"] <= SHOT_S for s in shots)
        ep["but_adverse"] = any(s[1] != ep["équipe"] and s[2] == "but" and 0.0 <= s[0] - ep["t"] <= SHOT_S
                                for s in shots)
        del ep["résolu"]
    losses = Counter(e.detail for e in trace.events if e.kind == PERTE)
    return {"match": i, "empreinte": fingerprint(trace), "interceptions": probe.inter, "visées": probe.aimed,
            "épisodes": probe.episodes, "décisions": probe.decisions,
            "dégagements": [c[2] for c in probe.clearances], "sorties": probe.outs,
            "pertes": dict(losses),
            "témoins": {"buts": trace.home_goals + trace.away_goals, "tirs": len(trace.shots)}}


# --- lecture -------------------------------------------------------------------------------------------------------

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


def pm_of(results, field, keep, hit):
    return [(sum(1 for x in r[field] if keep(x) and hit(x)), sum(1 for x in r[field] if keep(x))) for r in results]


def fmt(ci):
    return f"{ci[0]:.3f} [{ci[1]:.3f} ; {ci[2]:.3f}] (demi-largeur {(ci[2] - ci[1]) / 2:.3f})"


def h1_issue(ci) -> str:
    if ci[0] >= I1_POS and ci[1] > I1_POS_LOW:
        return "positive"
    if ci[2] < I1_NEG_HIGH:
        return "négative"
    return "ambiguë"


def h2_issue(i2a, i2b, diff, cv_share, cp_share) -> str:
    if i2a[1] >= I2A_HIGH or i2b[2] < I2B_POS:
        return "négative"
    a_ok = i2a[2] < I2A_HIGH
    b_ok = i2b[0] >= I2B_POS and i2b[1] > I2B_LOW
    if a_ok and b_ok:
        if diff[0] >= DIFF_THRESHOLD and diff[1] > 0.0 and cv_share >= CV_THRESHOLD:
            return "positive"
        if cp_share > cv_share:
            return "défaut, cause ailleurs (Cp dominante)"
        return "défaut, condition S2s - S2t ou Cv non remplie"
    return "ambiguë"


def analyse(results: list[dict], prints: str | None = None) -> None:
    n = len(results)
    print(f"matchs : {n}")
    if prints:
        with open(prints, encoding="utf-8") as f:
            d = json.load(f)
        ref = {m["match"]: m["empreinte"] for m in (d["matchs"] if isinstance(d, dict) else d)}
        same = sum(1 for r in results if ref.get(r["match"]) == r["empreinte"])
        print(f"empreintes identiques à {os.path.basename(prints)} : {same}/{n}")

    # H1
    print("\n=== H1 : interceptions au sol ===")
    field = [lambda x: x["poste"] != "GK" and not x["cpa"]][0]
    allx = [x for r in results for x in r["interceptions"]]
    kept = [x for x in allx if field(x)]
    print(f"contacts adverses au sol sur passe : {len(allx)} ; gardien {sum(1 for x in allx if x['poste'] == 'GK')} ; "
          f"passeur sur coup de pied arrêté ou remise {sum(1 for x in allx if x['cpa'])}")
    print(f"interceptions retenues (joueurs de champ, jeu courant) : {len(kept)} ({len(kept) / n:.2f} par match), "
          f"contrôlées {sum(x['contrôlé'] for x in kept) / max(1, len(kept)):.3f}")
    for g in ("Sd", "Sf", "autre"):
        sel = [x for x in kept if x["groupe"] == g]
        ci = ratio_ci(pm_of(results, "interceptions", lambda x, g=g: field(x) and x["groupe"] == g,
                            lambda x: x["contrôlé"]))
        pred = statistics.fmean(x["chance"] for x in sel) if sel else 0.0
        print(f"  {g} : {len(sel)} cas ({len(sel) / n:.2f} par match) ; contrôlée {fmt(ci)} ; "
              f"chance prévue moyenne {pred:.3f}")
    i1 = ratio_ci(pm_of(results, "interceptions", lambda x: field(x) and x["groupe"] == "Sd", lambda x: x["contrôlé"]))
    d = diff_ci(pm_of(results, "interceptions", lambda x: field(x) and x["groupe"] == "Sd", lambda x: x["contrôlé"]),
                pm_of(results, "interceptions", lambda x: field(x) and x["groupe"] == "Sf", lambda x: x["contrôlé"]))
    print(f"Sd - Sf (contrôlée) : {d[0]:+.3f} [{d[1]:+.3f} ; {d[2]:+.3f}]")
    print("contrôle de l'instrument, par case (observé contre chance prévue moyenne) :")
    grid = Counter()
    for x in kept:
        effort = "au bout" if x["ratio"] >= EDGE_RATIO else "-"
        lance = "lancé" if x["course"] >= RUN_MPS else "-"
        grid[(speed_band(x["v"]), angle_band(x["angle"]), effort, lance)] += 1
    for key, cnt in sorted(grid.items(), key=lambda kv: -kv[1]):
        sel = [x for x in kept if (speed_band(x["v"]), angle_band(x["angle"]),
                                   "au bout" if x["ratio"] >= EDGE_RATIO else "-",
                                   "lancé" if x["course"] >= RUN_MPS else "-") == key]
        obs = sum(x["contrôlé"] for x in sel) / cnt
        pred = statistics.fmean(x["chance"] for x in sel)
        se = math.sqrt(max(pred * (1 - pred), 1e-9) / cnt)
        flag = "" if abs(obs - pred) <= 1.96 * se + 1e-9 else "  <- hors IC"
        print(f"  {key} : {cnt} ; observé {obs:.3f} ; prévu {pred:.3f}{flag}")
    mid = [x for x in kept if speed_band(x["v"]) == "8-14"]
    eff = [x for x in mid if x["ratio"] >= EDGE_RATIO or x["course"] >= RUN_MPS or x["angle"] > FACE_DEG]
    easy = [x for x in mid if not (x["ratio"] >= EDGE_RATIO or x["course"] >= RUN_MPS or x["angle"] > FACE_DEG)]
    if eff and easy:
        print(f"8 à 14 m/s : effort {sum(x['contrôlé'] for x in eff) / len(eff):.3f} ({len(eff)}) contre sans effort "
              f"{sum(x['contrôlé'] for x in easy) / len(easy):.3f} ({len(easy)}) (vérification, attendu proche)")
    lect = Counter((x["lecteur"], x["contrôlé"]) for x in kept)
    print(f"lecteurs : {lect[(True, True)] + lect[(True, False)]}, contrôlée "
          f"{lect[(True, True)] / max(1, lect[(True, True)] + lect[(True, False)]):.3f} ; non lecteurs contrôlée "
          f"{lect[(False, True)] / max(1, lect[(False, True)] + lect[(False, False)]):.3f}")
    aimed = [a for r in results for a in r["visées"]]
    for band in ("<8", "8-14", ">=14"):
        sel_a = [a for a in aimed if speed_band(a[0]) == band]
        sel_i = [x for x in kept if speed_band(x["v"]) == band]
        if sel_a and sel_i:
            print(f"  ballon {band} m/s : réceptions visées contrôlées {sum(a[1] for a in sel_a) / len(sel_a):.3f} "
                  f"({len(sel_a)}) ; interceptions {sum(x['contrôlé'] for x in sel_i) / len(sel_i):.3f} ({len(sel_i)})")
    miss = Counter(x["suite"] or "sans suite" for x in kept if not x["contrôlé"])
    print(f"après un raté (premier événement en {MISS_S:.0f} s) : {dict(miss.most_common())}")
    missd = Counter(x["suite"] or "sans suite" for x in kept if not x["contrôlé"] and x["groupe"] == "Sd")
    print(f"  en Sd : {dict(missd.most_common())}")
    pertes = Counter()
    for r in results:
        pertes.update(r["pertes"])
    total = sum(pertes.values())
    print(f"pertes du journal : {total / n:.1f} par match ; passe interceptée {pertes.get('passe interceptée', 0) / n:.1f} "
          f"({pertes.get('passe interceptée', 0) / max(1, total):.3f})")
    gk = [x for x in allx if x["poste"] == "GK"]
    if gk:
        print(f"gardien (à part) : {len(gk)} contacts, contrôlés {sum(x['contrôlé'] for x in gk) / len(gk):.3f}")
    print(f"I1 (Sd) : {fmt(i1)} ; issue (règle du contrat, lue par la session) : {h1_issue(i1)}")
    print(f"puissance : Sd {sum(1 for x in kept if x['groupe'] == 'Sd')}, Sf {sum(1 for x in kept if x['groupe'] == 'Sf')} "
          f"(au moins {MIN_CASES}) ; demi-largeur I1 {(i1[2] - i1[1]) / 2:.3f} (au plus {HALF_I1_I2B})")

    # H2
    print("\n=== H2 : défenseur pressé dans ses 35 m ===")
    eps = [e for r in results for e in r["épisodes"]]

    def strat(e, s=SAFE):
        return "S2s" if e["sûre"] < s else "S2t"
    for s_name in ("S2s", "S2t"):
        sel = [e for e in eps if strat(e) == s_name]
        print(f"{s_name} : {len(sel)} épisodes ({len(sel) / n:.2f} par match) ; choix {dict(Counter(e['choix'] for e in sel).most_common())}")
    i2a = ratio_ci(pm_of(results, "épisodes", lambda e: strat(e) == "S2s", lambda e: e["dégagé"]))
    i2b = ratio_ci(pm_of(results, "épisodes", lambda e: strat(e) == "S2s" and not e["dégagé"], lambda e: e["perte"]))
    i2b_t = ratio_ci(pm_of(results, "épisodes", lambda e: strat(e) == "S2t" and not e["dégagé"], lambda e: e["perte"]))
    dd = diff_ci(pm_of(results, "épisodes", lambda e: strat(e) == "S2s" and not e["dégagé"], lambda e: e["perte"]),
                 pm_of(results, "épisodes", lambda e: strat(e) == "S2t" and not e["dégagé"], lambda e: e["perte"]))
    i2a_t = ratio_ci(pm_of(results, "épisodes", lambda e: strat(e) == "S2t", lambda e: e["dégagé"]))
    print(f"I2a (S2s, dégagement) : {fmt(i2a)} ; S2t : {i2a_t[0]:.3f}")
    print(f"I2b (S2s sans dégagement, perte dans son tiers en {LOSS_S:.0f} s) : {fmt(i2b)} ; S2t : {fmt(i2b_t)}")
    print(f"S2s - S2t (perte) : {dd[0]:+.3f} [{dd[1]:+.3f} ; {dd[2]:+.3f}]")
    nodeg = [e for e in eps if strat(e) == "S2s" and not e["dégagé"]]
    causes = Counter(e["cause"] for e in nodeg)
    m = max(1, len(nodeg))
    print(f"cause (S2s sans dégagement, {len(nodeg)}) : Cv {causes['Cv']} ({causes['Cv'] / m:.3f}), "
          f"Cp {causes['Cp']} ({causes['Cp'] / m:.3f}), Ce {causes['Ce']}")
    lost = [e for e in nodeg if e["perte"]]
    if lost:
        print(f"  parmi les pertes : Cv {sum(e['cause'] == 'Cv' for e in lost) / len(lost):.3f}")
    if nodeg:
        gaps = sorted(e["valeur_choix"] - (e["valeur_dégagement"] or 0.0) for e in nodeg if e["cause"] == "Cv")
        if gaps:
            print(f"  écart de valeur choix - dégagement (Cv) : médiane {gaps[len(gaps) // 2]:.4f}, "
                  f"quartiles {gaps[len(gaps) // 4]:.4f} ; {gaps[3 * len(gaps) // 4]:.4f}")
    for s in SAFE_SENS:
        a = ratio_ci(pm_of(results, "épisodes", lambda e, s=s: strat(e, s) == "S2s", lambda e: e["dégagé"]))
        b = ratio_ci(pm_of(results, "épisodes", lambda e, s=s: strat(e, s) == "S2s" and not e["dégagé"],
                           lambda e: e["perte"]))
        print(f"sensibilité seuil {s} : S2s {sum(1 for e in eps if strat(e, s) == 'S2s')} ; I2a {a[0]:.3f} ; I2b {b[0]:.3f}")
    decs = [d_ for r in results for d_ in r["décisions"]]
    ds = [d_ for d_ in decs if d_[0] < SAFE]
    print(f"par décision (sensibilité) : {len(decs)} décisions S2 ; S2s {len(ds)}, dégagement "
          f"{sum(1 for d_ in ds if d_[1] == 'clearance') / max(1, len(ds)):.3f}")
    s2s = [e for e in eps if strat(e) == "S2s"]
    print(f"S2s : tir adverse en {SHOT_S:.0f} s {sum(e['tir_adverse'] for e in s2s) / max(1, len(s2s)):.3f} ; buts "
          f"{sum(e['but_adverse'] for e in s2s)} ; à moins de {TOUCHLINE_NEAR_M:.0f} m d'une touche "
          f"{sum(e['latéral'] < TOUCHLINE_NEAR_M for e in s2s) / max(1, len(s2s)):.3f} ; postes "
          f"{dict(Counter(e['poste'] for e in s2s).most_common(6))}")
    degs = Counter(x or "sans suite" for r in results for x in r["dégagements"])
    print(f"dégagements au pied en épisode, suite : {dict(degs.most_common())}")
    cvs = causes["Cv"] / m
    cps = causes["Cp"] / m
    print(f"issue H2 (règle du contrat, lue par la session) : {h2_issue(i2a, i2b, dd, cvs, cps)}")
    print(f"puissance : S2s {len(s2s)}, S2t {sum(1 for e in eps if strat(e) == 'S2t')} (au moins {MIN_CASES}) ; "
          f"demi-largeurs I2a {(i2a[2] - i2a[1]) / 2:.3f} (au plus {HALF_I2A}), I2b {(i2b[2] - i2b[1]) / 2:.3f} "
          f"(au plus {HALF_I1_I2B})")

    # H3
    print("\n=== H3 : origine des sorties (lecture seule) ===")
    outs = [o for r in results for o in r["sorties"]]
    for kind in ("touche", "corner", "sortie de but"):
        sel = Counter(o[1] for o in outs if o[0] == kind)
        tot = sum(sel.values())
        print(f"{kind} : {tot / n:.2f} par match")
        for cat, c in sel.most_common():
            print(f"    {cat} : {c / n:.2f} ({c / max(1, tot):.3f})")
    t = [r["témoins"] for r in results]
    print(f"\ntémoins : buts {statistics.fmean(x['buts'] for x in t):.2f}, tirs {statistics.fmean(x['tirs'] for x in t):.2f} par match")


# --- autotest ------------------------------------------------------------------------------------------------------

def _p(name, team, poste, x, y, vx=0.0, vy=0.0):
    return PlayerState(name=name, team=team, poste=poste, position=Vec2(x, y), velocity=Vec2(vx, vy), pace=60,
                       acceleration=60, stamina=60, home_target=Vec2(x, y), attributes=None)


def autotest() -> None:
    assert group_of(16.0, 0.8, 1.0, 10.0) == "Sd"       # au bout
    assert group_of(16.0, 0.2, 6.0, 10.0) == "Sd"       # lancé
    assert group_of(16.0, 0.2, 1.0, 60.0) == "Sd"       # latéral
    assert group_of(16.0, 0.2, 1.0, 120.0) == "Sd"      # dans le dos
    assert group_of(16.0, 0.2, 1.0, 10.0) == "autre"    # rapide mais sans effort
    assert group_of(6.0, 0.3, 2.0, 30.0) == "Sf"
    assert group_of(6.0, 0.6, 2.0, 30.0) == "autre"     # écart / portée entre 0,5 et 0,7
    assert group_of(6.0, 0.3, 6.0, 30.0) == "autre"     # lancé
    assert speed_band(7.99) == "<8" and speed_band(8.0) == "8-14" and speed_band(14.0) == ">=14"
    assert angle_band(45.0) == "face" and angle_band(90.0) == "latéral" and angle_band(90.1) == "dos"
    assert cause_of(None, 0.1) == "Ce" and cause_of(0.05, 0.1) == "Cv" and cause_of(0.1, 0.1) == "Cp"
    assert from_own_line("home", 20.0) == 20.0 and from_own_line("away", 100.0) == PITCH_LENGTH_M - 100.0
    assert h3_category(CONTROLE_RATE, None, "interception") == "contrôle raté, interception"
    assert h3_category(PASSE, "passe en profondeur", None) == "passe"
    assert h1_issue((0.80, 0.72, 0.88)) == "positive" and h1_issue((0.50, 0.45, 0.55)) == "négative"
    assert h1_issue((0.70, 0.62, 0.78)) == "ambiguë"
    assert h2_issue((0.05, 0.03, 0.08), (0.40, 0.33, 0.47), (0.15, 0.05, 0.25), 0.6, 0.4) == "positive"
    assert h2_issue((0.20, 0.16, 0.24), (0.40, 0.33, 0.47), (0.15, 0.05, 0.25), 0.6, 0.4) == "négative"
    assert h2_issue((0.05, 0.03, 0.08), (0.20, 0.15, 0.25), (0.15, 0.05, 0.25), 0.6, 0.4) == "négative"
    assert h2_issue((0.05, 0.03, 0.08), (0.40, 0.33, 0.47), (0.15, 0.05, 0.25), 0.3, 0.7).startswith("défaut")
    # scène H2 : défenseur dans ses 35 m, pressé, coéquipier lointain et coupé -> pas de passe sûre ; dégagement présent
    dc = _p("dc", "home", "DC", 15.0, 34.0)
    att = _p("a1", "away", "BU", 16.5, 34.5)
    cut = [_p(f"c{k}", "away", "MC", 22.0 + 3 * k, 30.0 + 2 * k) for k in range(4)]
    mate = _p("mc", "home", "MC", 40.0, 30.0)
    players = [dc, att, mate, *cut]
    rivals = [p for p in players if p.team == "away"]
    assert pressure(dc, rivals) > 0.0
    safe = pass_success_probability(dc, mate, rivals)
    assert foot_clearance_options(dc, players, None), "dégagement absent dans la scène"
    assert not foot_clearance_options(_p("dc2", "home", "DC", 40.0, 34.0), players, None)  # hors des 35 m
    print(f"  scène H2 : pression {pressure(dc, rivals):.2f}, meilleure passe {safe:.3f}, dégagement présent")
    # scène H1 : chance de contrôle prévue plus basse pour un ballon dur (même loi que le moteur)
    p_slow = control_probability(dc, Vec2(6.0, 0.0), [])
    p_fast = control_probability(dc, Vec2(20.0, 0.0), [])
    assert p_fast < p_slow
    print(f"  scène H1 : chance de contrôle 6 m/s {p_slow:.3f}, 20 m/s {p_fast:.3f}")
    print("  OK")


# --- exemples à vérifier à la main -----------------------------------------------------------------------------------

def _play_dump(i: int) -> dict:
    return play(i, dump=True)


def exemples(start: int, count: int, workers: int, per_cat: int = 10) -> None:
    indices = list(range(start, start + count))
    with ProcessPoolExecutor(max(1, min(workers, count))) as pool:
        results = list(pool.map(_play_dump, indices))
    cats_i = Counter()
    print("=== atteignabilité (sans seuil tiré) ===")
    inter = [(r["match"], x) for r in results for x in r["interceptions"] if x["poste"] != "GK" and not x["cpa"]]
    print(f"interceptions : {dict(Counter(x['groupe'] for _, x in inter))}")
    eps = [(r["match"], e) for r in results for e in r["épisodes"]]
    print(f"épisodes : S2s {sum(1 for _, e in eps if e['sûre'] < SAFE)}, S2t {sum(1 for _, e in eps if e['sûre'] >= SAFE)} ; "
          f"causes S2s sans dégagement {dict(Counter(e['cause'] for _, e in eps if e['sûre'] < SAFE and not e['dégagé']))}")
    print(f"sorties : {dict(Counter(o[1] for r in results for o in r['sorties']).most_common(8))}")
    print("\n=== exemples H1 (brut pour recalcul) ===")
    for m, x in inter:
        key = (x["groupe"], x["contrôlé"])
        if cats_i[key] >= per_cat:
            continue
        cats_i[key] += 1
        print(json.dumps({"cat": f"{x['groupe']} contrôlé={x['contrôlé']}", "match": m, **x}, ensure_ascii=False))
    print("\n=== exemples H2 (positions pour recalcul) ===")
    cats_e = Counter()
    for m, e in eps:
        key = ("S2s" if e["sûre"] < SAFE else "S2t", e["dégagé"], e["perte"])
        if cats_e[key] >= per_cat:
            continue
        cats_e[key] += 1
        print(json.dumps({"cat": f"{key[0]} dégagé={key[1]} perte={key[2]}", "match": m, **e}, ensure_ascii=False))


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
    print("autotest (règles et scènes) :")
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
