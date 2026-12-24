r"""Sonde du `L186` (base, mesure seule ; contrat DEC-188) : receveur en difficulté au lancement du pressing d'équipe sur
passe en retrait et réception en reculant, et prédiction mécanique du filtre. Extension de la sonde du `L185`
(`l185_sonde_ballon_couvert`, sous-classe : ses lectures, sa validité et ses chiffres restent identiques). Lecture seule,
aucun tirage ajouté : `reception_type`, `blind_reception`, `arrival_time_s`, `reaction_delay_s` sont des fonctions pures ;
les enveloppes de `match.reception_type` et `match.blind_reception` rendent la valeur du moteur telle quelle.

Définitions (ticket `L186`, « Contrat exécutable », DEC-188, écrites avant la série) :
- receveur en difficulté = (a) OU (b), lu au pas du lancement (le premier `defense.update` après la réception) :
  - (a) dos au jeu = `timed_kind` du moteur au contact (`match.py:1694-1699`) : `DOS_AU_JEU` si contrôle à l'aveugle,
    sinon `reception_type` ; capturé par les enveloppes au contact, rattaché au porteur par équipe et position (aucun
    joueur ne bouge entre la réception et le déclencheur) ; `kind` seul en sensibilité ; sans capture : « sans réception » ;
  - (b) atteint = min, sur les joueurs de champ de l'équipe qui défend, de `arrival_time_s` jusqu'au point à
    `TACKLE_RADIUS_M` du receveur sur la droite qui les joint + `reaction_delay_s` (0 si déjà à portée)
    <= max(0, `ball.next_decision_s` - instant) ; sensibilité « + 0,1 s » (un pas) ;
- catégories : (a) seule, (b) seule, les deux, aucune ; une touche (`ball.one_touch` au nom du porteur) ; déjà à portée ;
  porteur gardien ; sans réception ;
- P = T_act / « D face à un porteur » (`L184`, D3) ; 1b = joueurs-secondes de suivi = somme, sur les pas de T_act, des
  joueurs de champ de l'équipe qui défend avec `follows` vrai, en secondes ; contrefactuels : mêmes sommes sur les pas où
  la fenêtre reconstruite avec les seuls lancements gardés (autres déclencheurs, ou retrait / recul en difficulté) est
  ouverte (approximation déclarée : tirages `follows` du moteur réel) ;
- critère 2 : récupération pendant que le lancement tient la fenêtre (`L184b`, `recovered`) ;
- récupérations totales : pas où le porteur passe à l'équipe d alors que le dernier porteur connu était adverse, sans
  ballon mort entre les deux (remises en jeu exclues) ; par équipe et par match ;
- contrôle d'instrument : correspondance de la capture avec `trace.receptions` (même joueur, instant de contact = un pas
  avant le lancement) >= 99 % hors « sans réception » ; cas imprimés pour vérification à la main (`--cas`).

Usage (PC) :
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l186_sonde_difficulte.py 100 --processus 18 --json f.json \
      --empreintes .scratch\v2-realisme\mesures\L185-couvert-100.json
  analyse seule : ... --analyse f.json [--empreintes ...] [--cas 12] ; autotest : ... --autotest"""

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
import l184_sonde_cycle_pressing as l184  # noqa: E402
import l184b_sonde_atteinte as l184b  # noqa: E402
import l185_sonde_ballon_couvert as l185  # noqa: E402
from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import defense as defense_module  # noqa: E402
from v2engine import match  # noqa: E402
from v2engine.anticipation import reaction_delay_s  # noqa: E402
from v2engine.defense import TRIGGER_S, arrival_time_s  # noqa: E402
from v2engine.geometry import Vec2  # noqa: E402
from v2engine.match import TACKLE_RADIUS_M  # noqa: E402
from v2engine.reception import DOS_AU_JEU  # noqa: E402

MEASURED = l184b.MEASURED
TICK_S = l184.TICK_S
EPS = l184.EPS
STEP_PLUS_S = 0.1  # sensibilité « + un pas » (information)
# ligne D186 : [récepteur, t0, dos (None : sans réception), dos kind seul, atteint, atteint + 0,1 s, déjà à portée,
#               une touche, gardien, temps restant, meilleure arrivée, kind, blind, x, y, cap x, cap y, gardé]
D_NONE = None


def reach(defenders, holder, remaining: float) -> tuple[bool, bool, bool, float]:
    """(b) de DEC-188 : (atteint, atteint + un pas, déjà à portée, meilleure arrivée réaction comprise)."""
    best, already = math.inf, False
    for d in defenders:
        dist = d.position.distance_to(holder.position)
        if dist <= TACKLE_RADIUS_M:
            best, already = 0.0, True
            continue
        point = holder.position + (d.position - holder.position).normalized() * TACKLE_RADIUS_M
        best = min(best, arrival_time_s(d, point) + reaction_delay_s(d))
    return best <= remaining, best <= remaining + STEP_PLUS_S, already, best


def timed_kind(kind: str, blind: bool) -> str:
    """Type qui règle la durée du contrôle (`match.py:1699`)."""
    return DOS_AU_JEU if blind else kind


class Probe(l185.Probe):
    def __init__(self) -> None:
        self.contact: dict[tuple[str, float, float], tuple[str, bool]] = {}  # (équipe, x, y) -> (kind, blind)
        self.pending_kind = None
        self.d186: dict[int, list] = {}
        self.cf_end = {"home": -1e9, "away": -1e9}
        self.last_team = None
        self.ccc = {"home": {"T_act cf": 0, "suivi": 0, "suivi cf": 0, "récupérations": 0, "D face": 0, "T_act": 0},
                    "away": {"T_act cf": 0, "suivi": 0, "suivi cf": 0, "récupérations": 0, "D face": 0, "T_act": 0}}
        super().__init__()

    def _reset(self) -> None:
        super()._reset()
        if hasattr(self, "cf_end"):
            self.cf_end = {"home": -1e9, "away": -1e9}
            self.last_team = None
            self.contact = {}

    # --- capture au contact (enveloppes neutres) ---
    def wrap_kind(self, real):
        probe = self

        def wrapped(facing, position, team):
            kind = real(facing, position, team)
            probe.pending_kind = (team, position.x, position.y, kind)
            return kind
        return wrapped

    def wrap_blind(self, real):
        probe = self

        def wrapped(facing, ball_velocity, running):
            blind = real(facing, ball_velocity, running)
            if probe.pending_kind is not None:
                team, x, y, kind = probe.pending_kind
                probe.contact[(team, x, y)] = (kind, bool(blind))
                probe.pending_kind = None
            return blind
        return wrapped

    # --- lancements ---
    def launch(self, team, now_s, cls, both, passer, active) -> None:
        holder, ball, players = self.ctx if self.ctx else (None, None, [])
        super().launch(team, now_s, cls, both, passer, active)
        rec = self.cur[team]
        keep = True
        if cls in MEASURED and holder is not None and ball is not None and ball.next_decision_s is not None:
            defenders = [p for p in players if p.team == team and p.poste != "GK"]
            remaining = max(0.0, ball.next_decision_s - now_s)
            timed, timed_plus, already, best = reach(defenders, holder, remaining)
            got = self.contact.get((holder.team, holder.position.x, holder.position.y))
            kind, blind = got if got is not None else (None, None)
            dos = None if got is None else timed_kind(kind, blind) == DOS_AU_JEU
            dos_kind = None if got is None else kind == DOS_AU_JEU
            one = ball.one_touch is not None and ball.one_touch[0] == holder.name
            keep = bool(dos) or timed
            kept = getattr(ball, "received", "absent")  # moteur corrigé (L186) : champ gardé au contact
            if kept != "absent":
                self.cc["champ gardé lu"] += 1
                if got is not None:
                    self.cc["champ gardé concordant"] += kept == (holder.name, timed_kind(kind, blind))
                self.cc["lancement hors difficulté (moteur corrigé)"] += not keep
            self.d186[id(rec)] = [holder.name, round(now_s, 3), dos, dos_kind, timed, timed_plus, already, one,
                                  holder.poste == "GK", round(remaining, 3), None if math.isinf(best) else round(best, 3),
                                  kind, blind, round(holder.position.x, 2), round(holder.position.y, 2),
                                  round(holder.facing.x, 3), round(holder.facing.y, 3), keep]
        elif cls in MEASURED:
            self.d186[id(rec)] = [None] * 17 + [True]  # non mesuré : gardé (le moteur corrigé n'a rien à lire)
        if keep:
            self.cf_end[team] = now_s + TRIGGER_S

    # --- pas ---
    def step(self, roles, players, ball, now_s, situations) -> None:
        super().step(roles, players, ball, now_s, situations)
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        receiver = None
        if holder is None and ball.receiver:
            receiver = next((p for p in players if p.name == ball.receiver), None)
            if receiver is not None and ball.last_pass_team != receiver.team:
                receiver = None
        dead = ball.restart is not None
        # récupérations totales
        if dead:
            self.last_team = None
        elif holder is not None:
            if self.last_team is not None and self.last_team != holder.team:
                self.ccc[holder.team]["récupérations"] += 1
            self.last_team = holder.team
        for d in ("home", "away"):
            if dead:
                continue
            facing = (holder is not None and holder.team != d) or (receiver is not None and receiver.team != d)
            if not facing:
                continue
            c = self.ccc[d]
            c["D face"] += 1
            followers = sum(1 for p in players if p.team == d and p.poste != "GK" and roles.follows.get(p.name))
            if roles.trigger_until.get(d, -1e9) > now_s:
                c["T_act"] += 1
                c["suivi"] += followers
            if self.cf_end[d] > now_s + EPS:
                c["T_act cf"] += 1
                c["suivi cf"] += followers


def _join_trace(rows: list[list], trace) -> None:
    """Contrôle d'instrument : `ReceptionEvent` du porteur au contact (un pas avant le lancement)."""
    by_player: dict[str, list] = {}
    for ev in trace.receptions:
        by_player.setdefault(ev.player, []).append(ev)
    for r in rows:
        if r[0] is None:
            r.append(None)
            continue
        t0 = r[1]
        evs = [e for e in by_player.get(r[0], []) if t0 - 0.25 <= e.minute * 60.0 <= t0 + 1e-6]
        if not evs:
            r.append(None)
            continue
        e = max(evs, key=lambda e: e.minute)
        r.append([e.kind, bool(e.blind)])


def play(i: int) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe, teams = Probe(), l08b.Probe()
    cls = defense_module.DefensiveRoles
    real = (cls.update, cls.start_team_press, match.reception_type, match.blind_reception)
    cls.update = probe.update(real[0])
    cls.start_team_press = probe.start_team_press(probe.inner(real[1]))
    match.reception_type, match.blind_reception = probe.wrap_kind(real[2]), probe.wrap_blind(real[3])
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=90.0, observer=teams.observer)
    finally:
        cls.update, cls.start_team_press = real[0], real[1]
        match.reception_type, match.blind_reception = real[2], real[3]
    probe.close()
    teams.close(trace)
    out = {"match": i, "empreinte": fingerprint(trace),
           "équipes": {side: dict(probe.c[side]) for side in ("home", "away")},
           "épisodes": probe.episodes,
           "ppda": {k: teams.c["home"][k] + teams.c["away"][k] for k in ("passes adverses zone",
                                                                        "actions défensives zone")},
           "témoins": {"buts": trace.home_goals + trace.away_goals, "tirs": len(trace.shots)},
           "lancements mesurés": {side: [r.row() for r in probe.recs[side]] for side in ("home", "away")},
           "compteurs 2a": dict(probe.cc),
           "h2": {side: [r.row() + probe.extra.get(id(r), l185.NONE_STATE + [None]) for r in probe.recs[side]]
                  for side in ("home", "away")},
           "h1": probe.h1, "h1 passes en vol": probe.flight,
           "l186": probe.ccc}
    # d186 : ligne L184b (10) + ligne D186 (18) + correspondance trace (1)
    rows = {}
    for side in ("home", "away"):
        rows[side] = []
        for r in probe.recs[side]:
            line = probe.d186.get(id(r), [None] * 17 + [True])
            ext = list(line)
            _join_trace([ext], trace)
            rows[side].append(r.row() + ext)
    out["d186"] = rows
    return out


# --- lecture -------------------------------------------------------------------------------------------------------
O = 10  # décalage de la ligne D186 dans `d186`
(I_NAME, I_T0, I_DOS, I_DOSK, I_TIMED, I_TIMEDP, I_ALREADY, I_ONE, I_GK, I_REM, I_BEST, I_KIND, I_BLIND, I_X, I_Y,
 I_FX, I_FY, I_KEEP, I_TRACE) = range(O, O + 19)


def _rows(m, classes=MEASURED):
    return [r for s in ("home", "away") for r in m["d186"][s] if r[0] in classes]


def _measured(r) -> bool:
    return r[I_NAME] is not None


def _sd(values):
    return statistics.pstdev(values) if len(values) > 1 else math.nan


def _team_values(results, key, den=None, scale=1.0):
    out = []
    for m in results:
        for s in ("home", "away"):
            c = m["l186"][s]
            out.append(scale * c[key] / c[den] if den else scale * c[key])
    return out


def power(values_a, values_b=None) -> tuple[float, float]:
    """(SE de l'écart apparié prudent, effet minimal détectable = 2,8·SE) par équipe-match, corrélation supposée nulle."""
    sd = _sd(values_a)
    n = len(values_a)
    se = math.sqrt(2.0) * sd / math.sqrt(n) if n else math.nan
    return se, 2.8 * se


def analyse(results: list[dict], prints: str | None = None, cases: int = 0) -> None:
    l185.analyse(results, prints)
    teams = 2 * len(results)
    cl, fmt = l184._cluster, l184._fmt
    print("\n\n######## L186, base : receveur en difficulté (DEC-188) ########")
    rows = [r for m in results for r in _rows(m)]
    meas = [r for r in rows if _measured(r)]
    with_rec = [r for r in meas if r[I_DOS] is not None]
    print("== 0. validité de l'instrument")
    print(f"   lancements retrait / recul : {len(rows) / teams:.1f} par équipe et par match (L185 : 363,8) ; "
          f"mesurés {100 * len(meas) / max(1, len(rows)):.2f} %")
    print(f"   capture au contact trouvée : {100 * len(with_rec) / max(1, len(meas)):.2f} % des mesurés "
          f"(le reste : « sans réception »)")
    agree = [r for r in with_rec if r[I_TRACE] is not None]
    same = sum(1 for r in agree if r[I_TRACE][0] == r[I_KIND] and r[I_TRACE][1] == bool(r[I_BLIND]))
    print(f"   correspondance trace (ReceptionEvent) : trouvée {100 * len(agree) / max(1, len(with_rec)):.2f} % ; "
          f"type et aveugle identiques {100 * same / max(1, len(agree)):.2f} % (seuil ≥ 99 %)")
    pc = [(m["l186"][s]["T_act"], m["l186"][s]["D face"]) for m in results for s in ("home", "away")]
    cc = {}
    for m in results:
        for k, v in m["compteurs 2a"].items():
            cc[k] = cc.get(k, 0) + v
    if cc.get("champ gardé lu"):
        print(f"   moteur corrigé : champ gardé lu {cc['champ gardé lu']} fois ; concordant avec la capture "
              f"{100 * cc.get('champ gardé concordant', 0) / max(1, len(with_rec)):.2f} % (seuil 100 %) ; "
              f"lancements hors difficulté {cc.get('lancement hors difficulté (moteur corrigé)', 0)} (attendu 0)")
    print(f"   P (T_act / D face, recompté) :{fmt(cl(pc))} ; sonde du L184 : "
          f"{fmt(cl([(m['équipes'][s].get('T_act', 0), m['équipes'][s].get('D face à un porteur', 0)) for m in results for s in ('home', 'away')]))}"
          f" (L184 : 75,6 %)")

    print("\n== 1. catégories (part des lancements mesurés, grappes par match)")
    def share(pred, sel=meas):
        return fmt(cl([(sum(1 for r in _rows(m) if _measured(r) and pred(r)),
                        sum(1 for r in _rows(m) if _measured(r))) for m in results]))
    cats = (("(a) dos seul", lambda r: bool(r[I_DOS]) and not r[I_TIMED]),
            ("(b) atteint seul", lambda r: not r[I_DOS] and r[I_TIMED]),
            ("les deux", lambda r: bool(r[I_DOS]) and r[I_TIMED]),
            ("aucune (pas en difficulté)", lambda r: not r[I_DOS] and not r[I_TIMED]),
            ("en difficulté (a OU b)", lambda r: bool(r[I_DOS]) or r[I_TIMED]),
            ("une touche", lambda r: r[I_ONE]),
            ("déjà à portée", lambda r: r[I_ALREADY]),
            ("porteur gardien", lambda r: r[I_GK]),
            ("sans réception", lambda r: r[I_DOS] is None),
            ("(a) avec kind seul (sensibilité)", lambda r: bool(r[I_DOSK])),
            ("en difficulté + 0,1 s (sensibilité)", lambda r: bool(r[I_DOS]) or r[I_TIMEDP]))
    counts = {}
    for lab, pred in cats:
        counts[lab] = sum(1 for r in meas if pred(r))
        print(f"   {lab:36s} : {share(pred)} ({counts[lab] / teams:.1f} par équipe et par match)")
    for c in MEASURED:
        t = cl([(sum(1 for r in _rows(m, (c,)) if _measured(r) and (bool(r[I_DOS]) or r[I_TIMED])),
                 sum(1 for r in _rows(m, (c,)) if _measured(r))) for m in results])
        print(f"   {c:22s} : en difficulté {fmt(t)}")
    one =[r for r in meas if r[I_ONE]]
    print(f"   une touche en difficulté : {100 * sum(1 for r in one if r[I_DOS] or r[I_TIMED]) / max(1, len(one)):.1f} %")

    print("\n== 2. critère 1 : P et joueurs-secondes de suivi (base) et prédiction mécanique du filtre")
    p_real = _team_values(results, "T_act", "D face", 100.0)
    p_cf = _team_values(results, "T_act cf", "D face", 100.0)
    f_real = _team_values(results, "suivi", None, TICK_S)
    f_cf = _team_values(results, "suivi cf", None, TICK_S)
    for lab, real_v, cf_v, unit in (("1a P (points de %)", p_real, p_cf, "pt"), ("1b suivi (joueurs-s par équipe-match)", f_real, f_cf, "j-s")):
        se, mde = power(real_v)
        drop = statistics.mean(cf_v) - statistics.mean(real_v)
        ratio = abs(drop) / mde if mde else math.nan
        print(f"   {lab:38s} : base {statistics.mean(real_v):8.2f} (écart-type {_sd(real_v):.2f}) ; prédit "
              f"{statistics.mean(cf_v):8.2f} ; baisse prédite {drop:+.2f} {unit} ; SE apparié prudent {se:.3f} ; "
              f"effet minimal détectable {mde:.3f} ; baisse / EMD = {ratio:.1f}")
        print(f"      règle d'ambiguïté : baisse significative inférieure à {abs(drop) / 2:.2f} {unit} (moitié de la prédite)")

    print("\n== 3. critère 2 : récupération pendant la fenêtre, par lancement (base)")
    rec_all = cl([(sum(1 for r in _rows(m) if r[5]), len(_rows(m))) for m in results])
    rec_keep = cl([(sum(1 for r in _rows(m) if r[5] and r[I_KEEP]), sum(1 for r in _rows(m) if r[I_KEEP])) for m in results])
    rec_drop = cl([(sum(1 for r in _rows(m) if r[5] and not r[I_KEEP]), sum(1 for r in _rows(m) if not r[I_KEEP]))
                   for m in results])
    print(f"   tous les lancements retrait / recul : {fmt(rec_all)}")
    print(f"   lancements gardés par le filtre     : {fmt(rec_keep)}")
    print(f"   lancements refusés par le filtre    : {fmt(rec_drop)}")
    per_match = [sum(1 for r in _rows(m) if r[5]) / max(1, len(_rows(m))) for m in results]
    se2 = math.sqrt(2.0) * _sd(per_match) / math.sqrt(len(per_match))
    print(f"   puissance (par match) : SE apparié prudent {100 * se2:.2f} points ; effet minimal détectable "
          f"{100 * 2.8 * se2:.2f} points ; bande DEC-155 = max(± 5 % relatifs = ± {5 * rec_all[0]:.2f} points, ± 1,96·SE apparié)")

    print("\n== 4. garde : récupérations totales par équipe et par match (base)")
    rt = _team_values(results, "récupérations")
    se3, mde3 = power(rt)
    print(f"   moyenne {statistics.mean(rt):.1f} (écart-type {_sd(rt):.1f}) ; SE apparié prudent {se3:.2f} ; "
          f"effet minimal détectable {mde3:.2f} ; ± 5 % = ± {0.05 * statistics.mean(rt):.2f}")
    refused = sum(1 for r in meas if not r[I_KEEP] and r[5]) / teams
    print(f"   récupérations pendant la fenêtre des lancements refusés : {refused:.1f} par équipe et par match (en jeu)")

    print("\n== 5. testabilité (règle de DEC-188, écrite avant la série)")
    part = counts["en difficulté (a OU b)"] / max(1, len(meas))
    a_only, b_only = counts["(a) dos seul"], counts["(b) atteint seul"]
    se, mde = power(p_real)
    ratio = abs(statistics.mean(p_cf) - statistics.mean(p_real)) / mde if mde else math.nan
    if not (0.05 <= part <= 0.95) or a_only == 0 or b_only == 0 or ratio < 2.0:
        issue = "négative (intestable) : arrêt, question au propriétaire, aucun code"
    elif part < 0.10 or part > 0.90 or ratio < 4.0:
        issue = "ambiguë : retour au propriétaire avec les chiffres avant le code"
    else:
        issue = "positive (testable) : code, puis série unique"
    print(f"   part en difficulté {100 * part:.1f} % ; (a) seule {a_only} ; (b) seule {b_only} ; baisse prédite de P / EMD "
          f"{ratio:.1f} -> ISSUE : {issue}")

    if cases:
        print(f"\n== 6. cas à vérifier à la main ({cases})")
        rnd = random.Random(20261220)
        groups = (("dos au jeu", lambda r: r[I_DOS] and not r[I_TIMED], 3), ("atteint", lambda r: r[I_TIMED] and not r[I_DOS] and not r[I_ALREADY], 3),
                  ("ni l'un ni l'autre", lambda r: r[I_DOS] is False and not r[I_TIMED], 3), ("une touche", lambda r: r[I_ONE], 1),
                  ("déjà à portée", lambda r: r[I_ALREADY], 1), ("sans réception", lambda r: r[I_DOS] is None, 1))
        idx = [(m["match"], s, r) for m in results for s in ("home", "away") for r in m["d186"][s]
               if r[0] in MEASURED and _measured(r)]
        for lab, pred, k in groups:
            sel = [x for x in idx if pred(x[2])]
            for mi, s, r in rnd.sample(sel, min(k, len(sel))):
                print(f"   [{lab}] match {mi}, défend {s}, t {r[I_T0]:.1f} s, receveur {r[I_NAME]} ({r[I_X]}, {r[I_Y]}) "
                      f"cap ({r[I_FX]}, {r[I_FY]}) ; kind {r[I_KIND]}, aveugle {r[I_BLIND]} ; trace {r[I_TRACE]} ; "
                      f"temps restant {r[I_REM]} s ; meilleure arrivée {r[I_BEST]} s ; une touche {r[I_ONE]} ; classe {r[0]}")


# --- autotest -------------------------------------------------------------------------------------------------------

def autotest() -> None:
    l185.autotest()
    face = l185._scene_player("h", "home", 60.0, 34.0, Vec2(1.0, 0.0))
    scenes = (
        ("dos au jeu, défenseur à 30 m", True, [l184b._player("d", "away", 90.0, 34.0)], 0.8, True),
        ("face au jeu, défenseur à 2,5 m, 2 s restantes", False, [l184b._player("d", "away", 62.5, 34.0)], 2.0, True),
        ("face au jeu, défenseur à 30 m", False, [l184b._player("d", "away", 90.0, 34.0)], 2.0, False),
        ("une touche, défenseur à 1 m", False, [l184b._player("d", "away", 61.0, 34.0)], 0.0, True),
        ("une touche, défenseur à 3 m", False, [l184b._player("d", "away", 63.0, 34.0)], 0.0, False))
    ok = True
    for lab, dos, defenders, remaining, expected in scenes:
        timed = reach(defenders, face, remaining)[0]
        got = dos or timed
        ok &= got is expected
        print(f"   {lab} : en difficulté={got} -> {'OK' if got is expected else 'ÉCHEC'}")
    assert ok
    assert timed_kind("de face", True) == DOS_AU_JEU and timed_kind("de face", False) == "de face"
    probe = SimpleNamespace(pending_kind=None, contact={})
    k = Probe.wrap_kind(probe, lambda f, p, t: "dos au jeu")
    b = Probe.wrap_blind(probe, lambda f, v, r: False)
    k(Vec2(-1.0, 0.0), Vec2(60.0, 34.0), "home")
    b(Vec2(-1.0, 0.0), Vec2(1.0, 0.0), False)
    assert probe.contact == {("home", 60.0, 34.0): ("dos au jeu", False)}
    print("   capture au contact : OK")


def main(argv: list[str]) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=2)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--json")
    parser.add_argument("--analyse")
    parser.add_argument("--empreintes")
    parser.add_argument("--cas", type=int, default=12)
    parser.add_argument("--autotest", action="store_true")
    args = parser.parse_args(argv)
    print("autotest (L184, L184b, L185, L186) :")
    autotest()
    if args.autotest:
        return
    if args.analyse:
        with open(args.analyse, encoding="utf-8") as f:
            analyse(json.load(f), args.empreintes, args.cas)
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
    analyse(results, args.empreintes, args.cas)
    print(f"durée : {(time.perf_counter() - started) / 60.0:.1f} min")


if __name__ == "__main__":
    main(sys.argv[1:])
