r"""Diagnostic du ticket v2-realisme/L51a (Q1 et Q3, contrat DEC-060), dérivé de `L135-termes-de-la-place.py` sans
changer sa méthode : population « C » = défenseurs centraux (DC) en replacement sans ballon, séparée de « D » (autres
postes en replacement sans ballon ; Q1 lit D + C) ; taille des sauts de la cible à 0,1 s par tranche (Q3).

Origine : diagnostic du ticket v2-realisme/L135 (mesure seule, moteur inchangé) : changements de sens et arrêts de la place
d'un joueur, attribués terme par terme, à deux échelles (0,1 s et 0,5 s).

Méthode et règle de lecture : ticket `.scratch/v2-realisme/issues/L135-changements-de-sens-de-la-place.md`
(déclarées avant le relevé).

La sonde enveloppe `Bloc.replacement` (lecture seule : `_line_for` et `error_at` ne tirent rien) et relève, à chaque
appel, les entrées de la place et son résultat. Entre deux appels successifs du même joueur, un bloc témoin recalcule la
place en ne changeant qu'une entrée à la fois, dans l'ordre des termes puis dans l'ordre inverse ; la part d'un terme
est la moyenne des deux chemins. L'écart entre la cible de l'intention et la place est le terme « cerveau ».

  relevé  : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L135-termes-de-la-place.py 10 --processus 10 --json f.json
  lecture : ... L135-termes-de-la-place.py --analyse f.json [--reference L130-main-trace-100.json]
"""

from __future__ import annotations

import argparse
import json
import math
import os
import random
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.getcwd())

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import bloc as bloc_module  # noqa: E402
from v2engine import match  # noqa: E402
from v2engine.bloc import Bloc, _WITHOUT_BALL, _progress  # noqa: E402
from v2engine.cerveau import REPLACEMENT, TENIR  # noqa: E402
from v2engine.geometry import Vec2  # noqa: E402
from v2engine.situation import DEFENSE_PLACEE  # noqa: E402

TERMS = ("ballon", "ligne (hauteur)", "retard de ligne", "largeur tenue", "construction", "situation", "erreur de Positioning",
         "ligne de passe", "couverture et pointe")
ALL_TERMS = TERMS + ("cerveau",)
# termes légitimes par population (ticket, méthode amendée après l'essai) : avec ballon, la hauteur de ligne est
# `with_ball_line(ballon)`, fonction du seul ballon ; sans ballon, elle lit aussi pression, attaquants et Pace
LEGIT = {"P": ("ballon", "ligne (hauteur)"), "D": ("ballon",), "C": ("ballon",)}
POPS = ("P", "D", "C")  # possession « tenir sa place » hors porteur ; sans ballon, rôle replacement
STATES = ("conduite", "changement de porteur", "en vol", "libre", "arrêté")
MAX_GAP_S = 0.15
WINDOW_STEPS = 5  # 0,5 s
STEP_MOVE_M, STEP_STILL_M, STEP_JUMP_M = 0.05, 0.005, 0.6  # échelle 0,1 s
WIN_MOVE_M, WIN_STILL_M = 0.25, 0.05  # échelle 0,5 s
ZERO = Vec2(0.0, 0.0)
JUMP_BINS = ((1.0, "0,6-1 m"), (2.0, "1-2 m"), (4.0, "2-4 m"), (float("inf"), "4 m et plus"))  # L51a, Q3
SERIES = ("place", "place sans retard de ligne", "ballon")  # séries témoins (amendement après l'essai)


class Turns:
    """Changements de sens et arrêts d'une série de déplacements, aux deux échelles, mêmes règles que la place."""

    def __init__(self) -> None:
        self.last = None
        self.n = 0
        self.acc = ZERO
        self.before = None

    def add(self, move: Vec2, out: Counter, key) -> None:
        length = move.length()
        if self.last is not None and self.last.length() >= STEP_MOVE_M:
            out[key + ("0,1 s", "comparaisons")] += 1
            if length >= STEP_MOVE_M and _dot(move, self.last) < 0.0:
                out[key + ("0,1 s", "changement de sens")] += 1
            elif length < STEP_STILL_M:
                out[key + ("0,1 s", "arrêt")] += 1
        self.last = move
        self.n += 1
        self.acc = self.acc + move
        if self.n >= WINDOW_STEPS:
            cur = self.acc
            if self.before is not None:
                out[key + ("0,5 s", "comparaisons")] += 1
                if cur.length() >= WIN_MOVE_M and _dot(cur, self.before) < 0.0:
                    out[key + ("0,5 s", "changement de sens")] += 1
                elif cur.length() < WIN_STILL_M:
                    out[key + ("0,5 s", "arrêt")] += 1
            if cur.length() >= WIN_MOVE_M:
                self.before = cur
            self.n, self.acc = 0, ZERO


class Witness(Bloc):
    """Bloc témoin : mêmes formes que le bloc du match, entrées dynamiques imposées."""

    def _line_for(self, player, now_s, with_ball=False):
        if self.fx_line is None:
            return None
        return self.fx_line + (self.fx_lag or 0.0)

    def placement_error(self, player, now_s):
        return self.fx_err if self.fx_err is not None else ZERO

    def _held_width(self, player, y, ball_progress=0.0):
        return Bloc._held_width(self, player, y, self.fx_prog)


def _key(value):
    if isinstance(value, Vec2):
        return ("v", value.x, value.y)
    if isinstance(value, tuple):
        return tuple(_key(v) for v in value)
    return value


def _dot(a: Vec2, b: Vec2) -> float:
    return a.x * b.x + a.y * b.y


class Probe:
    def __init__(self) -> None:
        self.bloc = None
        self.witness = None
        self.intentions: dict = {}
        self.snaps: dict = {}  # joueur -> (instant, entrées, résultat, joueur, bloc)
        self.prev: dict = {}  # joueur -> (instant, population, entrées, résultat, cible, bloc)
        self.win: dict = {}  # joueur -> [pas, contributions cumulées, total cumulé, fenêtre précédente (contrib, total)]
        self.last_step: dict = {}  # joueur -> (contributions, total) du pas précédent
        self.turns: dict = {}  # joueur -> {série: Turns}
        self.nolag: dict = {}  # joueur -> place recalculée sans retard de ligne (dernier calcul)
        self.series: Counter = Counter()  # (pop, série, échelle, sorte)
        self.place_turn_t: dict = {}  # joueur -> instant du dernier changement de sens de sa place (0,5 s), pour M1
        self.holder = None
        self.time: Counter = Counter()  # (pop, état) -> s
        self.events: Counter = Counter()  # (pop, échelle, sorte, état, terme responsable)
        self.losses: Counter = Counter()  # (pop, échelle, sorte, terme) -> somme des pertes positives (m)
        self.jumps: Counter = Counter()  # (pop, état, terme de plus grande contribution)
        self.jump_sizes: Counter = Counter()  # (pop, tranche de taille, terme de plus grande contribution) (L51a)
        self.path: Counter = Counter()  # (pop, terme) -> somme des |contribution| par pas (m)
        self.distance: Counter = Counter()  # pop -> déplacement de la cible (m)
        self.windows: Counter = Counter()  # (pop, échelle) -> comparaisons possibles
        self.steps = 0
        self.recon_max = 0.0
        self.recon_n = 0
        self.recon_bad = 0
        self.sum_max = 0.0

    # --- enveloppes -------------------------------------------------------------------------------------------------
    def wrap_update(self, real):
        probe = self

        def wrapped(bloc, *args, **kwargs):
            if probe.bloc is not bloc:
                probe.bloc = bloc
                probe.witness = Witness.__new__(Witness)
            return real(bloc, *args, **kwargs)
        return wrapped

    def wrap_think(self, real):
        probe = self

        def wrapped(player, *args, **kwargs):
            intention = real(player, *args, **kwargs)
            probe.intentions[player.name] = intention
            return intention
        return wrapped

    def wrap_replacement(self, real):
        probe = self

        def wrapped(bloc, player, ball, situation, now_s):
            out = real(bloc, player, ball, situation, now_s)
            team = player.team
            with_ball = situation not in _WITHOUT_BALL
            err = bloc.error_at(player, now_s) if not with_ball and player.poste != "GK" else None
            seen_line = bloc._line_for(player, now_s, with_ball)
            line = (bloc.lines_ball if with_ball else bloc.lines).get(team)
            lag = None if line is None or seen_line is None else seen_line - line
            inputs = {
                "ballon": Vec2(ball.x, ball.y),
                "ligne (hauteur)": line if seen_line is not None else None,
                "retard de ligne": lag,
                "largeur tenue": _progress(team, ball.x),
                "construction": (bloc.build_up_share.get(team, 0.0), bloc.build_up_spread.get(team)),
                "situation": situation,
                "erreur de Positioning": err,
                "ligne de passe": bloc.lanes.get(player.name) if situation == DEFENSE_PLACEE else None,
                "couverture et pointe": (bloc.depth_cover.get(team), bloc.outlets.get(team)),
            }
            probe.snaps[player.name] = (now_s, inputs, out, player, bloc)
            return out
        return wrapped

    # --- bloc témoin ------------------------------------------------------------------------------------------------
    def _eval(self, bloc, player, fx: dict, now_s: float) -> Vec2:
        w = self.witness
        w.__dict__.update(bloc.__dict__)
        team = player.team
        share, spread = fx["construction"]
        w.build_up_share = {team: share} if share > 0.0 else {}
        w.build_up_spread = {team: spread} if spread is not None else {}
        lane = fx["ligne de passe"]
        w.lanes = {player.name: lane} if lane is not None else {}
        cover, outlet = fx["couverture et pointe"]
        w.depth_cover = {team: cover} if cover is not None else {}
        w.outlets = {team: outlet} if outlet is not None else {}
        w.fx_line = fx["ligne (hauteur)"]
        w.fx_lag = fx["retard de ligne"]
        w.fx_err = fx["erreur de Positioning"]
        w.fx_prog = fx["largeur tenue"]
        return Witness.replacement(w, player, fx["ballon"], fx["situation"], now_s)

    def _decompose(self, bloc, player, old: dict, new: dict, now_s: float, out_old: Vec2, out_new: Vec2) -> dict:
        changed = [k for k in TERMS if _key(old[k]) != _key(new[k])]
        contrib = {k: ZERO for k in TERMS}
        cur = dict(old)
        prev = self._eval(bloc, player, cur, now_s)
        self._check(prev, out_old)
        forward = {}
        for k in changed:
            cur[k] = new[k]
            v = self._eval(bloc, player, cur, now_s)
            forward[k] = v - prev
            prev = v
        self._check(prev, out_new)
        cur = dict(new)
        prev = out_new if not changed else prev
        backward = {}
        for k in reversed(changed):
            cur[k] = old[k]
            v = self._eval(bloc, player, cur, now_s)
            backward[k] = prev - v
            prev = v
        for k in changed:
            f, b = forward[k], backward[k]
            contrib[k] = Vec2((f.x + b.x) / 2.0, (f.y + b.y) / 2.0)
        return contrib

    def _check(self, got: Vec2, want: Vec2) -> None:
        d = got.distance_to(want)
        self.recon_n += 1
        self.recon_max = max(self.recon_max, d)
        if d > 1e-6:
            self.recon_bad += 1

    # --- état du ballon ---------------------------------------------------------------------------------------------
    def _state(self, ball) -> str:
        if ball.restart is not None:
            return "arrêté"
        if ball.holder is not None:
            return "conduite" if ball.holder == self.holder else "changement de porteur"
        return "en vol" if ball.receiver is not None else "libre"

    # --- événements -------------------------------------------------------------------------------------------------
    def _event(self, pop, scale, kind, state, prev_c: dict, prev_total: Vec2, cur_c: dict) -> None:
        n = prev_total.length()
        u = Vec2(prev_total.x / n, prev_total.y / n)
        loss = {k: _dot(prev_c[k], u) - _dot(cur_c[k], u) for k in ALL_TERMS}
        responsible = max(ALL_TERMS, key=lambda k: loss[k])
        self.events[(pop, scale, kind, state, responsible)] += 1
        for k, v in loss.items():
            if v > 0.0:
                self.losses[(pop, scale, kind, k)] += v

    def __call__(self, now_s, players, ball, scoring_team) -> None:
        state = self._state(ball)
        seen = set()
        for p in players:
            if p.poste == "GK":
                continue
            it = self.intentions.get(p.name)
            if it is None or it.situation is None:
                continue
            if it.role == TENIR and it.situation not in _WITHOUT_BALL and p.name != ball.holder:
                pop = "P"
            elif it.role == REPLACEMENT and it.situation in _WITHOUT_BALL:
                pop = "C" if p.poste == "DC" else "D"
            else:
                continue
            snap = self.snaps.get(p.name)
            if snap is None:
                continue
            seen.add(p.name)
            snap_t, inputs, out, player_ref, bloc = snap
            record = (now_s, pop, inputs, out, it.target, bloc, player_ref)
            prev = self.prev.get(p.name)
            self.prev[p.name] = record
            if inputs is not (prev[2] if prev is not None else None) or p.name not in self.nolag:
                flat = dict(inputs)
                if flat["retard de ligne"] is not None:
                    flat["retard de ligne"] = 0.0
                nolag = self._eval(bloc, player_ref, flat, now_s)
            else:
                nolag = self.nolag[p.name]
            nolag_before = self.nolag.get(p.name)
            self.nolag[p.name] = nolag
            if prev is None or prev[1] != pop or now_s - prev[0] > MAX_GAP_S or prev[5] is not bloc:
                self.win.pop(p.name, None)
                self.last_step.pop(p.name, None)
                self.turns[p.name] = {k: Turns() for k in SERIES}
                continue
            dt = now_s - prev[0]
            self.time[(pop, state)] += dt
            self.steps += 1
            total = it.target - prev[4]
            if inputs is prev[2]:  # intention gardée, place non recalculée
                contrib = {k: ZERO for k in TERMS}
            else:
                contrib = self._decompose(bloc, player_ref, prev[2], inputs, now_s, prev[3], out)
            place_move = out - prev[3]
            tr = self.turns.setdefault(p.name, {k: Turns() for k in SERIES})
            turns_before = self.series[(pop, "place", "0,5 s", "changement de sens")]
            tr["place"].add(total, self.series, (pop, "place"))
            if self.series[(pop, "place", "0,5 s", "changement de sens")] > turns_before:
                self.place_turn_t[p.name] = now_s
            tr["place sans retard de ligne"].add(nolag - nolag_before if nolag_before is not None else ZERO, self.series,
                                                 (pop, "place sans retard de ligne"))
            tr["ballon"].add(inputs["ballon"] - prev[2]["ballon"], self.series, (pop, "ballon"))
            contrib["cerveau"] = total - place_move
            s = Vec2(sum(c.x for c in contrib.values()), sum(c.y for c in contrib.values()))
            self.sum_max = max(self.sum_max, s.distance_to(total))
            self.distance[pop] += total.length()
            for k, c in contrib.items():
                self.path[(pop, k)] += c.length()
            # échelle 0,1 s
            length = total.length()
            if length >= STEP_JUMP_M:
                top = max(ALL_TERMS, key=lambda k: contrib[k].length())
                self.jumps[(pop, state, top)] += 1
                size = next(lab for lim, lab in JUMP_BINS if length < lim)
                self.jump_sizes[(pop, size, top)] += 1
            last = self.last_step.get(p.name)
            if last is not None and last[1].length() >= STEP_MOVE_M:
                self.windows[(pop, "0,1 s")] += 1
                if length >= STEP_MOVE_M and _dot(total, last[1]) < 0.0:
                    self._event(pop, "0,1 s", "changement de sens", state, last[0], last[1], contrib)
                elif length < STEP_STILL_M:
                    self._event(pop, "0,1 s", "arrêt", state, last[0], last[1], contrib)
            self.last_step[p.name] = (contrib, total)
            # échelle 0,5 s
            w = self.win.get(p.name)
            if w is None:
                w = self.win[p.name] = [0, {k: ZERO for k in ALL_TERMS}, ZERO, None]
            w[0] += 1
            w[1] = {k: w[1][k] + contrib[k] for k in ALL_TERMS}
            w[2] = w[2] + total
            if w[0] >= WINDOW_STEPS:
                cur_c, cur_t, before = w[1], w[2], w[3]
                if before is not None:
                    self.windows[(pop, "0,5 s")] += 1
                    if cur_t.length() >= WIN_MOVE_M and _dot(cur_t, before[1]) < 0.0:
                        self._event(pop, "0,5 s", "changement de sens", state, before[0], before[1], cur_c)
                    elif cur_t.length() < WIN_STILL_M:
                        self._event(pop, "0,5 s", "arrêt", state, before[0], before[1], cur_c)
                keep = (cur_c, cur_t) if cur_t.length() >= WIN_MOVE_M else before
                self.win[p.name] = [0, {k: ZERO for k in ALL_TERMS}, ZERO, keep]
        for name in list(self.prev):
            if name not in seen:
                self.prev.pop(name)
                self.win.pop(name, None)
                self.last_step.pop(name, None)
                self.turns.pop(name, None)
                self.nolag.pop(name, None)
        self.holder = ball.holder

    def result(self) -> dict:
        j = lambda c: {"|".join(map(str, k)): v for k, v in c.items()}  # noqa: E731
        return {"temps": j(self.time), "événements": j(self.events), "pertes": j(self.losses), "sauts": j(self.jumps), "tailles des sauts": j(self.jump_sizes),
                "chemin": j(self.path), "séries": j(self.series), "distance": dict(self.distance), "comparaisons": j(self.windows),
                "pas": self.steps, "reconstruction max (m)": self.recon_max, "reconstructions": self.recon_n,
                "reconstructions fausses": self.recon_bad, "somme max (m)": self.sum_max}


def play(i: int) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    real_think, real_update, real_repl = match.think, bloc_module.Bloc.update, bloc_module.Bloc.replacement
    match.think = probe.wrap_think(real_think)
    bloc_module.Bloc.update = probe.wrap_update(real_update)
    bloc_module.Bloc.replacement = probe.wrap_replacement(real_repl)
    probe.real_replacement = real_repl
    Witness.replacement = real_repl  # le témoin appelle la vraie loi, sans l'enveloppe
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=90.0, observer=probe)
    finally:
        match.think, bloc_module.Bloc.update, bloc_module.Bloc.replacement = real_think, real_update, real_repl
    return {"match": i, "affiche": f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}",
            "empreinte": fingerprint(trace), **probe.result()}


def _merge(ms, field):
    c = Counter()
    for m in ms:
        for k, v in m[field].items():
            c[tuple(k.split("|"))] += v
    return c


def analyse(path: str, reference: str | None) -> None:
    ms = json.load(open(path, encoding="utf-8"))["matchs"]
    print(f"{len(ms)} matchs")
    if reference:
        ref = json.load(open(reference, encoding="utf-8"))["matchs"]
        prints = {m["match"]: m["empreinte"] for m in ref}
        same = sum(prints.get(m["match"]) == m["empreinte"] for m in ms)
        print(f"empreintes identiques à la référence : {same}/{len(ms)}")
    print(f"reconstruction : écart max {max(m['reconstruction max (m)'] for m in ms):.2e} m ;"
          f" fausses (> 1e-6 m) {sum(m['reconstructions fausses'] for m in ms)} sur {sum(m['reconstructions'] for m in ms)} ;"
          f" somme des termes - déplacement, max {max(m['somme max (m)'] for m in ms):.2e} m")
    tm, ev, ls, jp, ph, cp = (_merge(ms, f) for f in ("temps", "événements", "pertes", "sauts", "chemin", "comparaisons"))
    dist = Counter()
    for m in ms:
        dist.update(m["distance"])
    labels = {"P": "(P) possession, « tenir sa place », hors porteur", "D": "(D) sans ballon, rôle replacement, hors DC",
              "C": "(C) sans ballon, rôle replacement, DC (L51a)"}
    for pop in POPS:
        t = sum(v for (p, _), v in tm.items() if p == pop)
        if not t:
            continue
        minutes = t / 60.0
        print(f"\n=== {labels[pop]} : {minutes / len(ms):.0f} min de joueur par match ;"
              f" déplacement de la cible {dist[pop] / t:.2f} m/s en moyenne")
        print("  part du chemin de la cible par terme (somme des |contributions| par pas) : " + " ; ".join(
            f"{k} {ph[(pop, k)] / sum(ph[(pop, x)] for x in ALL_TERMS):.0%}" for k in ALL_TERMS if ph[(pop, k)] > 0))
        for scale in ("0,1 s", "0,5 s"):
            comps = cp[(pop, scale)]
            print(f"  -- échelle {scale} ({comps / minutes:.0f} comparaisons par minute de rôle)")
            for kind in ("changement de sens", "arrêt"):
                n = sum(v for (p, s, k, _, _), v in ev.items() if (p, s, k) == (pop, scale, kind))
                if not n:
                    print(f"    {kind} : aucun")
                    continue
                by = Counter()
                for (p, s, k, st, r), v in ev.items():
                    if (p, s, k) == (pop, scale, kind):
                        by[r] += v
                tot_loss = sum(ls[(pop, scale, kind, x)] for x in ALL_TERMS)
                print(f"    {kind} : {n / minutes:.2f} par minute de rôle ({n / comps:.1%} des comparaisons)")
                print("      terme responsable : " + " ; ".join(f"{r} {v / n:.0%}" for r, v in by.most_common()))
                print("      part des pertes d'avancée : " + " ; ".join(
                    f"{x} {ls[(pop, scale, kind, x)] / tot_loss:.0%}" for x in ALL_TERMS if ls[(pop, scale, kind, x)] / tot_loss >= 0.005))
                for st in STATES:
                    ns = sum(v for (p, s, k, s2, _), v in ev.items() if (p, s, k, s2) == (pop, scale, kind, st))
                    if ns:
                        legit = sum(ev[(pop, scale, kind, st, x)] for x in LEGIT[pop])
                        print(f"      {st} : {ns / (tm[(pop, st)] / 60.0):.2f} par minute de ce temps ; légitimes {legit / ns:.0%}")
            both = sum(v for (p, s, k, _, _), v in ev.items() if (p, s) == (pop, scale))
            legit = sum(v for (p, s, k, _, r), v in ev.items() if (p, s) == (pop, scale) and r in LEGIT[pop])
            line = sum(v for (p, s, k, _, r), v in ev.items() if (p, s) == (pop, scale) and r == "retard de ligne")
            if both:
                share = legit / both
                verdict = "essentiel légitime" if share >= 2 / 3 else "défaut dominant" if share <= 1 / 3 else "mixte"
                print(f"    lecture ({scale}, changements de sens et arrêts) : légitimes ({" + ".join(LEGIT[pop])}) {share:.0%}, retard de ligne {line / both:.0%}"
                      f" -> {verdict}{'  [RÈGLE DU TICKET]' if pop == 'P' and scale == '0,5 s' else ''}")
        sr = _merge(ms, "séries")
        print("  séries témoins, mêmes règles (par minute de rôle) :")
        for name in SERIES:
            print(f"    {name} : " + " ; ".join(
                f"{sc} sens {sr[(pop, name, sc, 'changement de sens')] / minutes:.2f}, arrêts {sr[(pop, name, sc, 'arrêt')] / minutes:.2f}"
                for sc in ("0,1 s", "0,5 s")))
        nj = sum(v for (p, _, _), v in jp.items() if p == pop)
        if nj:
            by = Counter()
            for (p, st, r), v in jp.items():
                if p == pop:
                    by[r] += v
            print(f"  sauts (0,6 m ou plus en un pas) : {nj / minutes:.2f} par minute de rôle ; terme principal : "
                  + " ; ".join(f"{r} {v / nj:.0%}" for r, v in by.most_common()))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("matchs", type=int, nargs="?", default=1)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--json")
    parser.add_argument("--analyse")
    parser.add_argument("--reference")
    args = parser.parse_args()
    if args.analyse:
        analyse(args.analyse, args.reference)
        return
    started = time.perf_counter()
    indices = range(args.debut, args.debut + args.matchs)
    if args.processus == 1:
        results = [play(i) for i in indices]
    else:
        with ProcessPoolExecutor(args.processus) as pool:
            results = list(pool.map(play, indices))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump({"matchs": results}, f, ensure_ascii=False)
    for r in results:
        print(r["match"], r["affiche"], r["empreinte"])
    print(f"durée {(time.perf_counter() - started) / 60.0:.1f} min")


if __name__ == "__main__":
    main()
