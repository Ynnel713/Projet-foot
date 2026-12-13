r"""Mesure M1 du ticket v2-realisme/L135 (DEC-031, mesure seule, moteur inchangé) : virages de plus de 90° des joueurs
de champ, tous rôles, comparés à l'ordre de grandeur réel (Bloomfield et al. 2007, environ 102 par joueur et par match).

Dérive `L135-termes-de-la-place.py` (même enveloppe, même contrôle des empreintes) ; méthode et seuils de lecture
déclarés avant la série dans le ticket `.scratch/v2-realisme/issues/L135-changements-de-sens-de-la-place.md`.

  relevé  : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L135-virages-joueur.py 10 --processus 10 --json f.json
  lecture : ... L135-virages-joueur.py --analyse f.json [--reference L130-main-trace-100.json]
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import random
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, os.getcwd())

_spec = importlib.util.spec_from_file_location("l135", Path(__file__).with_name("L135-termes-de-la-place.py"))
base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(base)

from v2engine.bloc import _WITHOUT_BALL  # noqa: E402
from v2engine.cerveau import REPLACEMENT, TENIR  # noqa: E402

GROUPS = {"DC": "défenseur", "LB": "défenseur", "RB": "défenseur", "MDC": "milieu", "MC": "milieu", "MOC": "milieu",
          "AG": "attaquant", "AD": "attaquant", "BU": "attaquant"}
CATS = ("tenir sa place", "replacement", "autres")
REFERENCE_TURNS = 102.0  # Bloomfield et al. 2007, tableau 6 (ordre de grandeur)
SEUIL_1 = 2.0 * REFERENCE_TURNS
SEUIL_2 = 1.5
PLACE_LINK_S = 1.0
TELEPORT_M = 2.0  # déplacement en un pas au-delà duquel le joueur est replacé d'office (remise en jeu) : série remise à zéro
# lecture de sensibilité, ajoutée après la série et publiée comme complément non déclaré : fenêtres consécutives
# (sans fenêtre lente entre les deux), déplacement minimal par fenêtre de 0,5 s
VARIANTS = (("consécutives, 0,5 m/s", 0.25), ("consécutives, 1 m/s", 0.5), ("consécutives, 2 m/s", 1.0))
TRACE_NAME, TRACE_FROM_S, TRACE_TO_S = "Zakaria", 567.0, 587.0  # fenêtre du contrôle visuel du L131 (9:27-9:47)


class PlayerTurns:
    def __init__(self) -> None:
        self.last = None
        self.n = 0
        self.acc = base.ZERO
        self.before = None
        self.previous = None  # fenêtre précédente, quelle qu'elle soit
        self.variant_turns: list = []

    def add(self, move) -> tuple[bool, bool]:
        """Renvoie (virage à 0,1 s, virage à 0,5 s) pour ce pas."""
        step_turn = window_turn = False
        if self.last is not None and self.last.length() >= base.STEP_MOVE_M and move.length() >= base.STEP_MOVE_M:
            step_turn = base._dot(move, self.last) < 0.0
        self.last = move
        self.n += 1
        self.acc = self.acc + move
        self.variant_turns = []
        if self.n >= base.WINDOW_STEPS:
            cur = self.acc
            if self.previous is not None:
                for name, low in VARIANTS:
                    if cur.length() >= low and self.previous.length() >= low and base._dot(cur, self.previous) < 0.0:
                        self.variant_turns.append(name)
            self.previous = cur
            if cur.length() >= base.WIN_MOVE_M:
                if self.before is not None and base._dot(cur, self.before) < 0.0:
                    window_turn = True
                self.before = cur
            self.n, self.acc = 0, base.ZERO
        return step_turn, window_turn


class Probe(base.Probe):
    def __init__(self, match_index: int) -> None:
        super().__init__()
        self.match_index = match_index
        self.v_last: dict = {}  # joueur -> (instant, position)
        self.v_turns: dict = {}  # joueur -> PlayerTurns
        self.v_time: Counter = Counter()  # (groupe, catégorie, état) -> s
        self.v_count: Counter = Counter()  # (échelle, groupe, catégorie, état) -> virages
        self.v_variants: Counter = Counter()  # (variante, groupe, catégorie) -> virages
        self.v_linked: Counter = Counter()  # virages à 0,5 s en « tenir sa place » : (lié à la place ?) -> nombre
        self.v_trace: list = []

    def __call__(self, now_s, players, ball, scoring_team) -> None:
        state = self._state(ball)
        super().__call__(now_s, players, ball, scoring_team)
        for p in players:
            group = GROUPS.get(p.poste)
            if group is None:
                continue
            last = self.v_last.get(p.name)
            self.v_last[p.name] = (now_s, p.position)
            if last is None or now_s - last[0] > base.MAX_GAP_S:
                self.v_turns[p.name] = PlayerTurns()
                continue
            move = p.position - last[1]
            if move.length() > TELEPORT_M:
                self.v_turns[p.name] = PlayerTurns()
                continue
            it = self.intentions.get(p.name)
            if it is not None and it.situation is not None and it.role == TENIR and it.situation not in _WITHOUT_BALL \
                    and p.name != ball.holder:
                cat = "tenir sa place"
            elif it is not None and it.situation in _WITHOUT_BALL and it.role == REPLACEMENT:
                cat = "replacement"
            else:
                cat = "autres"
            self.v_time[(group, cat, state)] += now_s - last[0]
            tracker = self.v_turns.setdefault(p.name, PlayerTurns())
            step_turn, window_turn = tracker.add(move)
            for name in tracker.variant_turns:
                self.v_variants[(name, group, cat)] += 1
            if step_turn:
                self.v_count[("0,1 s", group, cat, state)] += 1
            linked = False
            if window_turn:
                self.v_count[("0,5 s", group, cat, state)] += 1
                if cat == "tenir sa place":
                    linked = now_s - self.place_turn_t.get(p.name, -1e9) <= PLACE_LINK_S
                    self.v_linked[str(linked)] += 1
            if self.match_index == 0 and TRACE_NAME in p.name and TRACE_FROM_S <= now_s <= TRACE_TO_S:
                place = it.target if it is not None else None
                self.v_trace.append((round(now_s, 1), round(p.velocity.length(), 2), cat, state,
                                     round(p.position.distance_to(place), 2) if place is not None else None,
                                     int(window_turn), int(linked), int(now_s - self.place_turn_t.get(p.name, -1e9) < 0.05)))

    def result(self) -> dict:
        out = super().result()
        j = lambda c: {"|".join(map(str, k)): v for k, v in c.items()}  # noqa: E731
        out.update({"v temps": j(self.v_time), "v virages": j(self.v_count), "v liés": dict(self.v_linked), "v variantes": j(self.v_variants),
                    "v trace": self.v_trace})
        return out


def play(i: int) -> dict:
    real_probe = base.Probe
    base.Probe = lambda: Probe(i)
    try:
        return base.play(i)
    finally:
        base.Probe = real_probe


def analyse(path: str, reference: str | None) -> None:
    ms = json.load(open(path, encoding="utf-8"))["matchs"]
    print(f"{len(ms)} matchs")
    if reference:
        ref = json.load(open(reference, encoding="utf-8"))["matchs"]
        prints = {m["match"]: m["empreinte"] for m in ref}
        print(f"empreintes identiques à la référence : {sum(prints.get(m['match']) == m['empreinte'] for m in ms)}/{len(ms)}")
    tm, ct = base._merge(ms, "v temps"), base._merge(ms, "v virages")
    linked = Counter()
    for m in ms:
        linked.update(m["v liés"])
    total_t = sum(tm.values())
    per90 = lambda n, t: n / (t / 5400.0) if t else float("nan")  # noqa: E731
    for scale in ("0,1 s", "0,5 s"):
        n = sum(v for k, v in ct.items() if k[0] == scale)
        print(f"\n-- échelle {scale} : {per90(n, total_t):.0f} virages par joueur de champ et par 90 min de jeu"
              f" (référence réelle environ {REFERENCE_TURNS:.0f}{', seuil 1 : ' + format(SEUIL_1, '.0f') if scale == '0,5 s' else ''})")
        for g in ("défenseur", "milieu", "attaquant"):
            tg = sum(v for k, v in tm.items() if k[0] == g)
            ng = sum(v for k, v in ct.items() if k[0] == scale and k[1] == g)
            print(f"   {g} : {per90(ng, tg):.0f}")
        for c in CATS:
            tc = sum(v for k, v in tm.items() if k[1] == c)
            nc = sum(v for k, v in ct.items() if k[0] == scale and k[2] == c)
            print(f"   {c} : {tc / total_t:.0%} du temps, {nc / n:.0%} des virages ({nc / n / (tc / total_t):.2f} fois sa part du temps) ;"
                  f" {nc / (tc / 60.0):.2f} par minute de ce rôle")
        if scale == "0,5 s":
            n_all = per90(n, total_t)
            tc = sum(v for k, v in tm.items() if k[1] == "tenir sa place")
            nc = sum(v for k, v in ct.items() if k[0] == scale and k[2] == "tenir sa place")
            ratio = nc / n / (tc / total_t)
            yes, no = linked.get("True", 0), linked.get("False", 0)
            print(f"   seuil 1 : {n_all:.0f} <= {SEUIL_1:.0f} ? {'tenu' if n_all <= SEUIL_1 else 'FRANCHI'}"
                  f"{' (à moins de 10 % : rejeu 100 à 199)' if abs(n_all - SEUIL_1) <= 0.1 * SEUIL_1 else ''}")
            print(f"   seuil 2 : {ratio:.2f} <= {SEUIL_2} ? {'tenu' if ratio <= SEUIL_2 else 'FRANCHI'}"
                  f"{' (à moins de 10 % : rejeu 100 à 199)' if abs(ratio - SEUIL_2) <= 0.1 * SEUIL_2 else ''}")
            print(f"   virages en « tenir sa place » précédés d'un changement de sens de la place dans la seconde : {yes / (yes + no):.0%} ({yes} sur {yes + no})")
            for st in base.STATES:
                ts = sum(v for k, v in tm.items() if k[1] == "tenir sa place" and k[2] == st)
                ns = sum(v for k, v in ct.items() if k[0] == scale and k[2] == "tenir sa place" and k[3] == st)
                if ts:
                    print(f"     tenir sa place, {st} : {ns / (ts / 60.0):.2f} virages par minute de ce temps")
    vr = base._merge(ms, "v variantes")
    print("\nSensibilité à la définition (complément non déclaré, ajouté après la série), virages par joueur de champ et par 90 min :")
    for name, _ in VARIANTS:
        n = sum(v for k, v in vr.items() if k[0] == name)
        groups = " ; ".join(f"{g} {per90(sum(v for k, v in vr.items() if k[0] == name and k[1] == g), sum(v for k, v in tm.items() if k[0] == g)):.0f}"
                            for g in ("défenseur", "milieu", "attaquant"))
        tc = sum(v for k, v in tm.items() if k[1] == "tenir sa place")
        nc = sum(v for k, v in vr.items() if k[0] == name and k[2] == "tenir sa place")
        print(f"   {name} : {per90(n, total_t):.0f} ({groups}) ; « tenir sa place » {nc / n / (tc / total_t) if n else float('nan'):.2f} fois sa part du temps")
    m0 = next((m for m in ms if m["match"] == 0), None)
    if m0 and m0["v trace"]:
        print(f"\nFenêtre du L131 (match 0, {m0['affiche']}, {TRACE_NAME}, 9:27-9:47) : t ; vitesse ; rôle ; ballon ;"
              " écart à sa cible ; virage 0,5 s ; lié à la place ; la place vient de changer de sens")
        rows = m0["v trace"]
        print(f"  virages à 0,5 s : {sum(r[5] for r in rows)}, dont liés à la place : {sum(r[6] for r in rows)} ;"
              f" changements de sens de la place : {sum(r[7] for r in rows)}")
        for r in rows:
            if r[5] or r[7] or abs(r[0] * 2 - round(r[0] * 2)) < 1e-6:
                print("  " + " ; ".join(str(x) for x in r))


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
