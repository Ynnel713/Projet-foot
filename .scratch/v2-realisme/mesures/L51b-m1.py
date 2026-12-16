r"""Mesure M1 du ticket v2-realisme/L51b (Fred, niveau 1, boucle ouverte, moteur non modifié).

Hypothèse : tenir pendant une passe adverse en vol le terme de pression du dernier porteur adverse (au lieu de 0)
supprime le saut du départ et ne laisse à la réception qu'un saut égal à la différence passeur / receveur.
Enveloppe de `scripts/sonde_hauteur_ligne.py` : pour chaque équipe sans ballon, à chaque mise à jour du bloc, la
hauteur réelle (décomposition du moteur) et une hauteur contrefactuelle (même ballon, même plafond, même marge ;
terme de pression remplacé, à l'état « passe adverse », par sa valeur au dernier pas « porteur adverse » de l'équipe,
0 sans valeur). Les défenseurs suivent la ligne réelle : les deux hauteurs partagent les mêmes positions.
Relevés pour les deux hauteurs : sauts francs (> 2 m en un pas) par cause (`sonde_hauteur_ligne.cause`, et pour la
passe : départ ou réception) ; changements de sens (variation > 0,5 m en un pas suivie d'une variation opposée
> 0,5 m en 1 s ou moins), par minute d'équipe sans ballon.
Lecture déclarée (Fred) : sauts « passe » − 50 % au moins et changements de sens en baisse -> (E) soumis au
propriétaire ; − 40 à − 50 % -> soumis, marge faible ; moins de − 40 % ou changements de sens en hausse -> pas de code.
Usage (racine) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L51b-m1.py 20 --processus 12 --json f.json"""
import argparse
import json
import os
import random
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.getcwd())
from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts import sonde_hauteur_ligne as S  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import bloc as bloc_module  # noqa: E402
from v2engine import match  # noqa: E402

FLIP_M, FLIP_S = 0.5, 1.0
PASSE = "pression : passe (porteur adverse perdu ou retrouvé)"


class M1(S.Probe):
    def __init__(self) -> None:
        super().__init__()
        self.held: dict[str, float] = {}  # équipe -> terme au dernier pas « porteur adverse »
        self.prev: dict[str, tuple] = {}  # équipe -> (hauteur réelle, hauteur contrefactuelle, parts cf, état)
        self.big2 = {"réel": Counter(), "contrefactuel": Counter()}
        self.flips = {"réel": 0, "contrefactuel": 0}
        self.last_var: dict[tuple[str, str], tuple[int, float]] = {}
        self.cf_steps = 0

    def _after_update(self, bloc, players, ball, now_s, memory) -> None:
        super()._after_update(bloc, players, ball, now_s, memory)
        live = ball.restart is None and ball.set_piece is None
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        for team in list(bloc.shapes):
            parts = S.components(bloc, team, players, ball, now_s, memory)
            line = bloc.lines.get(team)
            if parts is None or line is None:
                self.prev.pop(team, None)
                continue
            base, press, cap, _, name, state = parts
            if state == "porteur adverse":
                self.held[team] = press
            cf_press = self.held.get(team, 0.0) if state == "passe adverse" else press
            cf_line = max(min(base + cf_press, cap), bloc_module._DEPTH_MARGIN_M)
            cf_parts = (base, cf_press, cap, cap < base + cf_press, name, state)
            without = holder is None or holder.team != team
            before = self.prev.get(team)
            if live and without and before is not None:
                self.cf_steps += 1
                for kind, h, b_h, p_now, p_before in (("réel", line, before[0], parts, before[2]),
                                                     ("contrefactuel", cf_line, before[1], cf_parts, before[3])):
                    d = h - b_h
                    if abs(d) > S.BIG_JUMP_M:
                        why = S.cause(p_before, p_now)
                        if why == PASSE:
                            why += " : départ" if p_now[5] == "passe adverse" else " : réception" \
                                if p_before[5] == "passe adverse" else " : autre"
                        self.big2[kind][why] += 1
                    if abs(d) > FLIP_M:
                        sign = 1 if d > 0 else -1
                        last = self.last_var.get((team, kind))
                        if last is not None and last[0] != sign and now_s - last[1] <= FLIP_S:
                            self.flips[kind] += 1
                        self.last_var[(team, kind)] = (sign, now_s)
            elif not (live and without):
                self.last_var.pop((team, "réel"), None)
                self.last_var.pop((team, "contrefactuel"), None)
            self.prev[team] = (line, cf_line, parts, cf_parts)

    def result(self) -> dict:
        out = super().result()
        out.update({"pas m1": self.cf_steps, "sauts francs m1": {k: dict(v) for k, v in self.big2.items()},
                    "changements de sens m1": self.flips})
        return out


def play(i: int) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = M1()
    real_update = bloc_module.Bloc.update
    bloc_module.Bloc.update = probe.bloc_update(real_update)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=90.0, observer=probe)
    finally:
        bloc_module.Bloc.update = real_update
    out = {"match": i, "affiche": f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}",
           "empreinte": fingerprint(trace), **probe.result()}
    del trace
    return out


def analyse(results: list[dict]) -> None:
    for r in results:
        print(r["match"], r["affiche"], r["empreinte"])
    minutes = sum(r["pas m1"] for r in results) * 0.1 / 60.0
    print(f"matchs : {len(results)} ; minutes d'équipe sans ballon : {minutes:.1f} ; écarts de décomposition : "
          f"{sum(r['écarts de décomposition'] for r in results)}")
    tot = {}
    for kind in ("réel", "contrefactuel"):
        c = Counter()
        for r in results:
            c.update(r["sauts francs m1"][kind])
        tot[kind] = c
        flips = sum(r["changements de sens m1"][kind] for r in results)
        passe = sum(v for k, v in c.items() if k.startswith(PASSE))
        print(f"{kind} : sauts francs {sum(c.values()) / minutes:.2f} par minute, dont passe {passe / minutes:.2f} ; "
              f"changements de sens {flips / minutes:.2f} par minute")
        for k, v in c.most_common():
            print(f"    {k} : {v / minutes:.2f}")
    p = {k: sum(v for kk, v in tot[k].items() if kk.startswith(PASSE)) for k in tot}
    f = {k: sum(r["changements de sens m1"][k] for r in results) for k in tot}
    print(f"sauts francs « passe » : {p['contrefactuel'] / p['réel'] - 1:+.1%} ; "
          f"changements de sens : {f['contrefactuel'] / f['réel'] - 1:+.1%}")


def main(argv) -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("matchs", type=int, nargs="?", default=20)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--json")
    parser.add_argument("--analyse")
    args = parser.parse_args(argv)
    if args.analyse:
        with open(args.analyse, encoding="utf-8") as fh:
            analyse(json.load(fh)["matchs"])
        return
    started = time.perf_counter()
    with ProcessPoolExecutor(max(1, min(args.processus, args.matchs))) as pool:
        results = list(pool.map(play, range(args.matchs)))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump({"matchs": results}, fh, ensure_ascii=False)
    analyse(results)
    print(f"durée : {(time.perf_counter() - started) / 60:.1f} min")


if __name__ == "__main__":
    main(sys.argv[1:])
