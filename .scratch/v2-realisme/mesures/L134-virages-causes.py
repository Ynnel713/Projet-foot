r"""Mesure du ticket v2-realisme/L134 (témoin des virages lents, DEC-032) : virages des joueurs de champ selon les trois
définitions de la sonde M1 du `L135`, et marquage de leurs causes possibles (mesure seule, moteur inchangé).

Dérive `L135-virages-joueur.py` (même enveloppe, mêmes virages, même contrôle des empreintes) ; ajoute deux enveloppes
en lecture seule (`match.avoid_teammates`, `match.step`) qui relèvent la cible, sa vitesse, l'évitement et la zone morte.
Méthode déclarée avant la série dans le ticket `.scratch/v2-realisme/issues/L134-zone-morte-sur-cible-mobile.md`.

Drapeaux, non exclusifs, lus sur la fenêtre de 0,5 s où le virage est relevé (instant t = fin de la fenêtre) :
  près de sa cible : à 1 m ou moins de la cible de son intention, à un pas au moins de la fenêtre
  cible qui bouge  : vitesse de cible non nulle à un pas au moins, ou cible déplacée de 0,25 m ou plus sur la fenêtre
  zone morte       : à 0,1 m ou moins de la cible passée au mouvement (`ARRIVAL_DEADZONE_M`), à un pas au moins
  évitement        : l'évitement des coéquipiers infléchit la cible ou réduit l'intensité, à un pas au moins
  rôle changé      : changement de rôle entre t - 1 s et t (0,5 s avant le début de la fenêtre)
  place retournée  : sa place a changé de sens entre t - 2,5 s et t (2 s avant le début de la fenêtre ; « tenir sa
                     place » en possession et replacement sans ballon seulement, comme au `L135`)
Repère « au hasard » : part des fenêtres de 0,5 s de tous les joueurs de champ qui portent le drapeau.

  relevé  : <dossier>\.venv\Scripts\python.exe C:\simulafoot\.scratch\v2-realisme\mesures\L134-virages-causes.py 10 --processus 10 --json f.json
  lecture : ... L134-virages-causes.py --analyse f.json [--reference L135-virages-10.json]
  avant/après : ... L134-virages-causes.py --comparer avant.json apres.json
  tirage des 5 cas à regarder : ... L134-virages-causes.py --tirage avant.json
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import os
import random
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, os.getcwd())

_spec = importlib.util.spec_from_file_location("l135m1", Path(__file__).with_name("L135-virages-joueur.py"))
m1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m1)
base = m1.base
match = base.match

DEADZONE_M = 0.1  # `movement.ARRIVAL_DEADZONE_M`, relu à l'exécution ci-dessous
try:
    from v2engine.movement import ARRIVAL_DEADZONE_M as DEADZONE_M  # noqa: E402,F811
except ImportError:
    pass

NEAR_M = 1.0
TARGET_MOVE_M = 0.25
ROLE_S, PLACE_S = 1.0, 2.5
FLAGS = ("près de sa cible", "cible qui bouge", "zone morte", "évitement", "rôle changé", "place retournée")
DEFS = (("déclarée", None), ("consécutives 0,5 m/s", "consécutives, 0,5 m/s"), ("consécutives 1 m/s", "consécutives, 1 m/s"))
SAMPLE_SEED, SAMPLE_N = 134, 5


class Turns(m1.PlayerTurns):
    def __init__(self) -> None:
        super().__init__()
        self.called = False
        self.done = False
        self.turn = False

    def add(self, move):
        self.called = True
        will_close = self.n + 1 >= base.WINDOW_STEPS
        step_turn, window_turn = super().add(move)
        self.done = will_close
        self.turn = window_turn
        return step_turn, window_turn


m1.PlayerTurns = Turns


class Probe(m1.Probe):
    def __init__(self, match_index: int) -> None:
        super().__init__(match_index)
        self.c_avoid: dict = {}  # joueur -> (cible d'intention, vitesse de cible, évitement actif)
        self.c_dead: dict = {}  # joueur -> dans la zone morte au pas
        self.c_role: dict = {}  # joueur -> (rôle, instant du dernier changement)
        self.c_acc: dict = {}  # joueur -> [tracker, drapeaux de la fenêtre, première cible]
        self.c_windows = 0
        self.c_base: Counter = Counter()  # drapeau -> fenêtres
        self.c_turns: Counter = Counter()  # définition -> virages
        self.c_flag: Counter = Counter()  # (définition, drapeau) -> virages
        self.c_none: Counter = Counter()  # définition -> virages sans aucun drapeau
        self.c_cases: list = []  # virages de la définition déclarée : (t, joueur, poste, vitesse, drapeaux)

    def wrap_avoid(self, real):
        probe = self

        def wrapped(player, target, intensity, *args, **kwargs):
            out = real(player, target, intensity, *args, **kwargs)
            tv = args[5] if len(args) > 5 else kwargs.get("target_velocity", base.ZERO)
            active = out.target.distance_to(target) > 1e-9 or out.intensity < intensity - 1e-12
            probe.c_avoid[player.name] = (target, tv, active)
            return out
        return wrapped

    def wrap_step(self, real):
        probe = self

        def wrapped(state, dt, target, *args, **kwargs):
            probe.c_dead[state.name] = (target - state.position).length() <= DEADZONE_M
            return real(state, dt, target, *args, **kwargs)
        return wrapped

    def __call__(self, now_s, players, ball, scoring_team) -> None:
        super().__call__(now_s, players, ball, scoring_team)
        for p in players:
            if m1.GROUPS.get(p.poste) is None:
                continue
            it = self.intentions.get(p.name)
            role = it.role if it is not None else None
            last = self.c_role.get(p.name)
            if last is None:
                self.c_role[p.name] = (role, -1e9)
            elif last[0] != role:
                self.c_role[p.name] = (role, now_s)
            tracker = self.v_turns.get(p.name)
            acc = self.c_acc.get(p.name)
            if tracker is None or not tracker.called:
                self.c_acc.pop(p.name, None)
                continue
            tracker.called = False
            if acc is None or acc[0] is not tracker:
                acc = self.c_acc[p.name] = [tracker, set(), None]
            target, tv, active = self.c_avoid.get(p.name, (None, base.ZERO, False))
            flags = acc[1]
            if target is not None:
                if p.position.distance_to(target) <= NEAR_M:
                    flags.add("près de sa cible")
                if tv.length() > 1e-9:
                    flags.add("cible qui bouge")
                if acc[2] is None:
                    acc[2] = target
                elif target.distance_to(acc[2]) >= TARGET_MOVE_M:
                    flags.add("cible qui bouge")
            if self.c_dead.get(p.name):
                flags.add("zone morte")
            if active:
                flags.add("évitement")
            if not tracker.done:
                continue
            if now_s - self.c_role[p.name][1] <= ROLE_S:
                flags.add("rôle changé")
            if now_s - self.place_turn_t.get(p.name, -1e9) <= PLACE_S:
                flags.add("place retournée")
            self.c_windows += 1
            for f in flags:
                self.c_base[f] += 1
            for name, variant in DEFS:
                turned = tracker.turn if variant is None else variant in tracker.variant_turns
                if not turned:
                    continue
                self.c_turns[name] += 1
                for f in flags:
                    self.c_flag[(name, f)] += 1
                if not flags:
                    self.c_none[name] += 1
                if variant is None:
                    self.c_cases.append((round(now_s, 1), p.name, p.poste, round(p.velocity.length(), 2), sorted(flags)))
            acc[1], acc[2] = set(), None

    def result(self) -> dict:
        out = super().result()
        out.pop("v trace", None)
        j = lambda c: {"|".join(map(str, k)) if isinstance(k, tuple) else k: v for k, v in c.items()}  # noqa: E731
        out.update({"c fenêtres": self.c_windows, "c repère": dict(self.c_base), "c virages": dict(self.c_turns),
                    "c drapeaux": j(self.c_flag), "c aucun": dict(self.c_none), "c cas": self.c_cases})
        return out


def play(i: int) -> dict:
    probe = Probe(i)
    real_probe, real_avoid, real_step = base.Probe, match.avoid_teammates, match.step
    base.Probe = lambda: probe
    match.avoid_teammates = probe.wrap_avoid(real_avoid)
    match.step = probe.wrap_step(real_step)
    try:
        return base.play(i)
    finally:
        base.Probe, match.avoid_teammates, match.step = real_probe, real_avoid, real_step


def _field_time(m) -> float:
    return sum(m["v temps"].values())


def _per90(n, t) -> float:
    return n / (t / 5400.0) if t else float("nan")


def analyse(path: str, reference: str | None) -> None:
    ms = json.load(open(path, encoding="utf-8"))["matchs"]
    print(f"{len(ms)} matchs ; zone morte {DEADZONE_M} m")
    if reference:
        ref = json.load(open(reference, encoding="utf-8"))["matchs"]
        prints = {m["match"]: m["empreinte"] for m in ref}
        print(f"empreintes identiques à la référence : {sum(prints.get(m['match']) == m['empreinte'] for m in ms)}/{len(ms)}")
    t = sum(_field_time(m) for m in ms)
    windows = sum(m["c fenêtres"] for m in ms)
    rep, turns, fl, none = Counter(), Counter(), Counter(), Counter()
    for m in ms:
        rep.update(m["c repère"])
        turns.update(m["c virages"])
        fl.update(m["c drapeaux"])
        none.update(m["c aucun"])
    print(f"fenêtres de 0,5 s relevées : {windows}")
    for name, _ in DEFS:
        n = turns[name]
        print(f"\n-- virages, définition {name} : {_per90(n, t):.0f} par joueur de champ et par 90 min ({n} virages)")
        for f in FLAGS:
            k = fl[f"{name}|{f}"]
            print(f"   {f:17s} : {k / n if n else float('nan'):6.1%} des virages ; au hasard {rep[f] / windows:6.1%}"
                  f" ; {_per90(k, t):.0f} par 90 min")
        print(f"   {'aucun drapeau':17s} : {none[name] / n if n else float('nan'):6.1%}")
    n05 = turns["consécutives 0,5 m/s"]
    print(f"\nRelecture de la dette n° 13 (L141) : consécutives à 0,5 m/s {_per90(n05, t):.0f} par 90 min (seuil 204) ; "
          "cause portant la moitié des virages : "
          + (", ".join(f for f in FLAGS if n05 and fl[f'consécutives 0,5 m/s|{f}'] / n05 >= 0.5) or "aucune"))


def _paired(a: list, b: list) -> str:
    d = [y - x for x, y in zip(a, b)]
    n = len(d)
    mean = sum(d) / n
    sd = math.sqrt(sum((x - mean) ** 2 for x in d) / (n - 1)) if n > 1 else float("nan")
    ci = 1.96 * sd / math.sqrt(n)
    ref = sum(a) / n
    return f"{ref:8.1f} -> {sum(b) / n:8.1f} ; écart {mean:+.1f} ± {ci:.1f} ({mean / ref:+.1%}) ; n = {n}"


def comparer(before: str, after: str) -> None:
    a = {m["match"]: m for m in json.load(open(before, encoding="utf-8"))["matchs"]}
    b = {m["match"]: m for m in json.load(open(after, encoding="utf-8"))["matchs"]}
    keys = sorted(set(a) & set(b))
    print(f"{len(keys)} matchs appariés par graine ; IC95 de l'écart apparié (approximation normale) ; avant -> après")
    print("Garde des virages lents (déclarée : + 5 % au plus pour chaque définition), par joueur de champ et par 90 min :")
    for name, _ in DEFS:
        va = [_per90(a[k]["c virages"].get(name, 0), _field_time(a[k])) for k in keys]
        vb = [_per90(b[k]["c virages"].get(name, 0), _field_time(b[k])) for k in keys]
        pct = (sum(vb) - sum(va)) / sum(va)
        print(f"  {name:22s} {_paired(va, vb)} ; garde {'tenue' if pct <= 0.05 else 'FRANCHIE'}")
    print("Part des virages (définition déclarée) par drapeau, avant -> après :")
    for f in FLAGS:
        sa = sum(a[k]["c drapeaux"].get(f"déclarée|{f}", 0) for k in keys) / sum(a[k]["c virages"].get("déclarée", 0) for k in keys)
        sb = sum(b[k]["c drapeaux"].get(f"déclarée|{f}", 0) for k in keys) / sum(b[k]["c virages"].get("déclarée", 0) for k in keys)
        print(f"  {f:17s} {sa:6.1%} -> {sb:6.1%}")


def tirage(path: str) -> None:
    ms = json.load(open(path, encoding="utf-8"))["matchs"]
    cases = [(m["match"], m["affiche"], *c) for m in sorted(ms, key=lambda m: m["match"]) for c in m["c cas"]]
    rng = random.Random(SAMPLE_SEED)
    print(f"{SAMPLE_N} virages (définition déclarée) tirés parmi {len(cases)}, graine de tirage {SAMPLE_SEED} :")
    for c in sorted(rng.sample(cases, SAMPLE_N)):
        i, affiche, t, name, poste, speed, flags = c
        print(f"  match {i} (graine du banc {base.AUDIT_SEED + i}, {affiche}) ; {int(t // 60)}:{t % 60:04.1f} ; {name} ({poste}) ;"
              f" {speed} m/s ; {', '.join(flags) or 'aucun drapeau'}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("matchs", type=int, nargs="?", default=1)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--json")
    parser.add_argument("--analyse")
    parser.add_argument("--reference")
    parser.add_argument("--comparer", nargs=2)
    parser.add_argument("--tirage")
    args = parser.parse_args()
    if args.analyse:
        analyse(args.analyse, args.reference)
        return
    if args.comparer:
        comparer(*args.comparer)
        return
    if args.tirage:
        tirage(args.tirage)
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
