r"""Copie corrigée pour le ticket v2-realisme/L133 (avis de Fred, niveau 1, 12/12/2026) : depuis le `L133`, la place lit
la part et l'écartement qui glissent (`build_up_share`, `build_up_spread`), plus la phase (`build_up`). L'instantané et
la remise du terme « construction » portent sur les trois états présents (un état absent, ancien moteur, est sauté) ;
le test du seuil de l'axe vaut pour « phase ou part » ; lectures ajoutées : (a) sauts qui disparaissent (moins de 1 m)
quand la construction reprend son état du pas précédent, (b) somme des parts « construction ». `L132-etape0.py` reste
inchangé (relevé du `L132a`).

Étape 0 du ticket v2-realisme/L132 (mesure seule, sans code moteur) : rattacher chaque saut de place en possession
(rôle « tenir sa place ») à un terme de `Bloc.reference`, et mesurer la référence des demi-tours du joueur.

Dérive la sonde du `L131` (elle-même dérivée des sondes du `L129` et de la porte, sans les modifier).

Saut : la place visée bouge de 1 m ou plus en un pas de 0,1 s (10 m/s et plus). Pour chaque saut, la place est
recalculée en remettant **un seul** terme à sa valeur du pas précédent, le reste à sa valeur du pas courant
(lecture de `Bloc.reference`, état du bloc rétabli aussitôt) :
- ballon : position du ballon lue par la place (décalage du bloc, `BLOCK_SHIFT`) ;
- ligne perçue : hauteur de la dernière ligne avec ballon, lue avec retard (`_line_for`, 09j, L114) ;
- construction : placement de construction (`build_up`, 25b : phase allumée ou éteinte, écartement selon le pressing) ;
- situation perçue : possession installée, dernier tiers ou transition offensive (largeur tenue `_held_width`, 09b).
Part d'un terme = distance entre la place courante et la place recalculée sans son changement. Terme dominant : la
plus grande part, s'il porte au moins la moitié du saut ; sinon « combiné ». Un saut « ballon » pendant la construction
est reclassé « construction, seuil de l'axe » s'il disparaît (moins de 1 m) quand on recalcule sans construction :
le ballon a fait franchir à sa place le seuil de 1 m de l'axe (`_build_up_place`), ou changer de côté.

Demi-tours (référence du critère « pas d'à-coups de direction ») : fenêtres de 0,5 s (5 pas) dans le rôle ; déplacement
d'au moins 0,25 m ; demi-tour si deux fenêtres valides successives ont un produit scalaire négatif (plus de 90°).
Même définition pour le joueur et pour sa place (`L131`).

  relevé  : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L132-etape0.py 100 --processus 19 --json f.json
  lecture : ... L132-etape0.py --analyse f.json
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import statistics
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

_spec = importlib.util.spec_from_file_location("l131", Path(__file__).with_name("L131-glissade.py"))
l131 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(l131)
trace = l131.trace

from v2engine import bloc as bloc_module  # noqa: E402

JUMP_M = 1.0
TERMS = ("ballon", "ligne perçue", "construction", "situation perçue")
LABELS = TERMS[:3] + ("construction, seuil de l'axe",) + TERMS[3:]
WINDOW_STEPS = 5
TURN_MIN_M = 0.25


_BUILD = ("build_up", "build_up_share", "build_up_spread")


def _build_get(bloc) -> dict:
    """Copie des états de construction présents dans `bloc` (un état absent, ancien moteur, est sauté)."""
    return {n: dict(getattr(bloc, n)) for n in _BUILD if getattr(bloc, n, None) is not None}


def _build_set(bloc, state: dict) -> None:
    for n, values in state.items():
        d = getattr(bloc, n)
        d.clear()
        d.update(values)


def _build_view(state: dict, team: str):
    """(phase, part, écartement effectif) de `team` dans un instantané ; None pour un état absent."""
    return tuple(state[n].get(team) if n in state else None for n in _BUILD)


class Probe(l131.Probe):
    def __init__(self) -> None:
        super().__init__()
        self.e_snap: dict = {}  # nom -> état lu au dernier appel avec ballon
        self.e_pending: dict = {}  # nom -> saut calculé à l'appel (rattaché au rôle par l'observateur)
        self.e_jumps: list = []  # (terme dominant, taille, parts..., état du ballon, ballon déplacé (m))
        self.e_pw: dict = {}  # fenêtres du joueur : nom -> [position de début, pas, dernier déplacement]
        self.e_player_turns = 0
        self.e_player_windows = 0
        self.e_role_s = 0.0

    def replacement(self, real):
        probe = self

        def wrapped(bloc, player, ball, situation, now_s):
            res = real(bloc, player, ball, situation, now_s)
            if situation not in trace.WITH_BALL or player.poste == "GK":
                probe.e_snap.pop(player.name, None)
                return res
            state = {"t": now_s, "ball": ball, "sit": situation, "res": res,
                     "line": bloc._line_for(player, now_s, True), "build": _build_get(bloc)}
            prev = probe.e_snap.get(player.name)
            probe.e_snap[player.name] = state
            probe.e_pending.pop(player.name, None)
            if prev is None or now_s - prev["t"] > 0.15 + 1e-9:
                return res
            size = res.distance_to(prev["res"])
            if size < JUMP_M:
                return res
            parts = {}
            parts["ballon"] = res.distance_to(bloc.reference(player, prev["ball"], situation, now_s))
            parts["situation perçue"] = res.distance_to(bloc.reference(player, ball, prev["sit"], now_s))
            saved = _build_get(bloc)
            try:
                _build_set(bloc, prev["build"])
                without = bloc.reference(player, ball, situation, now_s)
            finally:
                _build_set(bloc, saved)
            parts["construction"] = res.distance_to(without)
            # lecture (a) : le saut disparaît-il quand la construction reprend son état du pas précédent ?
            parts["construction nécessaire"] = 1.0 if without.distance_to(prev["res"]) < JUMP_M else 0.0
            real_line = bloc_module.Bloc._line_for

            def old_line(b, p, n, with_ball=False):
                return prev["line"] if with_ball and p is player else real_line(b, p, n, with_ball)
            bloc_module.Bloc._line_for = old_line
            try:
                parts["ligne perçue"] = res.distance_to(bloc.reference(player, ball, situation, now_s))
            finally:
                bloc_module.Bloc._line_for = real_line
            top = max(TERMS, key=lambda k: parts[k])  # « construction nécessaire » n'est pas un terme
            dominant = top if parts[top] >= 0.5 * size else "combiné"
            if dominant == "ballon" and (player.team in bloc.build_up
                                         or player.team in getattr(bloc, "build_up_share", {})):
                # le ballon déplace sa place à travers le seuil de l'axe du placement de construction (`_build_up_place`,
                # 1 m de l'axe, côté) : même déplacement du ballon, sans construction, le saut disparaît-il ?
                saved = _build_get(bloc)
                try:
                    _build_set(bloc, {n: {} for n in saved})
                    plain = bloc.reference(player, ball, situation, now_s).distance_to(
                        bloc.reference(player, prev["ball"], situation, now_s))
                finally:
                    _build_set(bloc, saved)
                if plain < JUMP_M:
                    dominant = "construction, seuil de l'axe"
            probe.e_pending[player.name] = (res, dominant, round(size, 2), {k: round(v, 2) for k, v in parts.items()},
                                            round(ball.distance_to(prev["ball"]), 2), prev["sit"], situation,
                                            _build_view(prev["build"], player.team),
                                            _build_view(state["build"], player.team))
            return res
        return wrapped

    def __call__(self, now_s, players, ball, scoring_team) -> None:
        state = self._state(ball)
        super().__call__(now_s, players, ball, scoring_team)
        seen = set()
        for p in players:
            if p.poste == "GK":
                continue
            it = self.intentions.get(p.name)
            if it is None or it.situation not in trace.WITH_BALL or p.name == ball.holder or it.role != l131.ROLE:
                continue
            seen.add(p.name)
            self.e_role_s += 0.1
            jump = self.e_pending.pop(p.name, None)
            if jump is not None and jump[0] == it.target:
                _, dominant, size, parts, ball_moved, sit0, sit1, b0, b1 = jump
                self.e_jumps.append((dominant, size, parts, state, ball_moved, sit0, sit1, b0, b1))
            w = self.e_pw.get(p.name)
            if w is None:
                self.e_pw[p.name] = [p.position, 0, None]
                continue
            w[1] += 1
            if w[1] >= WINDOW_STEPS:
                disp = p.position - w[0]
                if disp.length() >= TURN_MIN_M:
                    if w[2] is not None:
                        self.e_player_windows += 1
                        if disp.x * w[2].x + disp.y * w[2].y < 0.0:
                            self.e_player_turns += 1
                    self.e_pw[p.name] = [p.position, 0, disp]
                else:
                    self.e_pw[p.name] = [p.position, 0, w[2]]
        for name in list(self.e_pw):
            if name not in seen:
                self.e_pw.pop(name)

    def result(self) -> dict:
        out = super().result()
        out.update({"e sauts": self.e_jumps, "e demi-tours joueur": self.e_player_turns,
                    "e fenêtres joueur": self.e_player_windows, "e temps de rôle": self.e_role_s})
        out.pop("g trace", None)
        return out


def play(i: int) -> dict:
    real_probe, real_repl = trace.Probe, bloc_module.Bloc.replacement
    holder = {}

    def make():
        probe = Probe()
        probe.match_index = i
        holder["p"] = probe
        bloc_module.Bloc.replacement = probe.replacement(real_repl)
        return probe
    trace.Probe = make
    try:
        out = trace.play(i)
    finally:
        trace.Probe, bloc_module.Bloc.replacement = real_probe, real_repl
    keep = ("match", "affiche", "empreinte", "3b arrêts", "3b temps", "g temps", "g changements de sens",
            "g fenêtres comparées")
    return {k: v for k, v in out.items() if k in keep or k.startswith("e ")}


def _q(values, q):
    values = sorted(values)
    return values[min(len(values) - 1, int(q * len(values)))] if values else float("nan")


def analyse(path: str) -> None:
    ms = json.load(open(path, encoding="utf-8"))["matchs"]
    minutes = sum(m["e temps de rôle"] for m in ms) / 60.0
    jumps = [j for m in ms for j in m["e sauts"]]
    print(f"{len(ms)} matchs ; {minutes / len(ms):.1f} min de joueur par match dans le rôle (possession) ;"
          f" {len(jumps) / len(ms):.1f} sauts de place (1 m ou plus en 0,1 s) par match, {len(jumps) / minutes:.2f} par minute de rôle")
    print("\nTerme dominant : sauts (part) ; taille médiane / 90e centile (m) ; état du ballon le plus fréquent")
    for term in LABELS + ("combiné",):
        sel = [j for j in jumps if j[0] == term]
        if not sel:
            print(f"- {term} : 0")
            continue
        states = Counter(j[3] for j in sel).most_common(3)
        sizes = [j[1] for j in sel]
        print(f"- {term} : {len(sel)} ({len(sel) / len(jumps):.0%}) ; {_q(sizes, 0.5):.2f} / {_q(sizes, 0.9):.2f} ;"
              f" {', '.join(f'{s} {n / len(sel):.0%}' for s, n in states)}")
    print("\nDétail par terme")
    sel = [j for j in jumps if j[0] == "ballon"]
    if sel:
        moved = [j[4] for j in sel]
        print(f"- ballon : déplacement du ballon sur le pas, médiane {_q(moved, 0.5):.2f} m, 90e centile {_q(moved, 0.9):.2f} m ;"
              f" ballon déplacé de 3 m ou plus (remise en jeu, ballon replacé) : {sum(1 for x in moved if x >= 3.0) / len(sel):.0%}")
    sel = [j for j in jumps if j[0] == "situation perçue"]
    if sel:
        print("- situation perçue : passages " + ", ".join(f"{a} -> {b} {n}" for (a, b), n in Counter((j[5], j[6]) for j in sel).most_common(5)))
    sel = [j for j in jumps if j[0] == "construction"]
    if sel:
        def kind(j):
            b0, b1 = ([*j[7]] if isinstance(j[7], list) else [j[7], None, None]), \
                ([*j[8]] if isinstance(j[8], list) else [j[8], None, None])
            if b0[1] is not None or b1[1] is not None:  # moteur du L133 : part et écartement effectif
                s0, s1 = b0[1] or 0.0, b1[1] or 0.0
                return "part en hausse" if s1 > s0 else "part en baisse" if s1 < s0 else "écartement changé"
            return "allumée" if b0[0] is None and b1[0] is not None else "éteinte" if b0[0] is not None \
                and b1[0] is None else "écartement changé" if b0[0] is not None else "?"
        print("- construction : " + ", ".join(f"{k} {n}" for k, n in Counter(kind(j) for j in sel).most_common()))
    needed = [j for j in jumps if j[2].get("construction nécessaire")]
    print(f"\nLecture (a), sauts qui disparaissent sans le changement de construction : {len(needed) / len(ms):.1f} par"
          f" match ({len(needed)} ; terme dominant : "
          + ", ".join(f"{t} {n}" for t, n in Counter(j[0] for j in needed).most_common()) + ")")
    print(f"Lecture (b), somme des parts « construction » : {sum(j[2].get('construction', 0.0) for j in jumps) / len(ms):.1f}"
          " m par match")
    masked = sum(1 for j in jumps if j[0] == "construction" and j[2].get("ligne perçue", 0.0) >= JUMP_M)
    mixed = sum(1 for j in jumps if j[0] == "ligne perçue" and j[2].get("construction nécessaire"))
    print(f"Ligne perçue : sauts « construction » dont la part « ligne perçue » fait 1 m ou plus (masqués, cause ii) {masked} ;"
          f" sauts « ligne perçue » dont la construction est nécessaire (mixtes, cause i) {mixed}")
    shares = []
    for m in ms:
        mm = m["e temps de rôle"] / 60.0
        if mm:
            shares.append(len(m["e sauts"]) / mm)
    print(f"\nSauts par minute de rôle, match par match : min {min(shares):.2f}, médiane {statistics.median(shares):.2f}, max {max(shares):.2f}")
    print("\nDemi-tours (plus de 90° entre deux fenêtres de 0,5 s ; déplacement de 0,25 m ou plus), par minute de rôle :")
    pt = sum(m["e demi-tours joueur"] for m in ms)
    pw = sum(m["e fenêtres joueur"] for m in ms)
    gt = sum(sum(m["g changements de sens"].values()) for m in ms)
    gw = sum(sum(m["g fenêtres comparées"].values()) for m in ms)
    gm = sum(sum(m["g temps"].values()) for m in ms) / 60.0
    per = [m["e demi-tours joueur"] / (m["e temps de rôle"] / 60.0) for m in ms if m["e temps de rôle"]]
    mean = statistics.fmean(per)
    half = 1.96 * statistics.stdev(per) / math.sqrt(len(per)) if len(per) > 1 else float("nan")
    print(f"- joueur : {pt / minutes:.2f} par minute (moyenne des matchs {mean:.2f} ± {half:.2f}, IC95) ; {pt / pw if pw else 0:.0%} des fenêtres comparées")
    print(f"- sa place : {gt / gm:.2f} par minute ; {gt / gw if gw else 0:.0%} des fenêtres comparées")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("matchs", type=int, nargs="?", default=1)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--json")
    parser.add_argument("--analyse")
    args = parser.parse_args()
    if args.analyse:
        analyse(args.analyse)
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
        print(r["match"], r["affiche"], r["empreinte"], "3b", r["3b arrêts"], "sauts", len(r["e sauts"]))
    print(f"durée {(time.perf_counter() - started) / 60.0:.1f} min")


if __name__ == "__main__":
    main()
