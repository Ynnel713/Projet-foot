r"""Mesure M1 du ticket v2-realisme/L51c (Fred, niveau 1, boucle ouverte, moteur `134a5f2` non modifié).

Sur la trajectoire réelle, à chaque mise à jour du bloc et pour chaque équipe sans ballon, quatre plafonds de la dernière
ligne sont calculés (sans être appliqués) :
- actuel : attaquant le plus avancé tel que le perçoit l'ancre (défenseur de champ le plus bas), gain de cet attaquant ;
- E1 : enveloppe, minimum sur tous les attaquants de (progression perçue par l'ancre + `TRAP_DEPTH_M` - gain(a)) ;
- A : perception de la dernière ligne : pour chaque attaquant, la vue la plus récente parmi les défenseurs de la dernière
  ligne (`home_target` à 1 m de la plus basse, comme `last` du couvreur ; égalité : le plus bas, puis le nom), extrapolée
  avec l'Anticipation de ce défenseur ; attaquant le plus avancé et son gain ;
- E1 + A.
Hauteur contrefactuelle de chaque variante : max(min(base + pression, plafond), marge), mêmes termes que le moteur. On
compte, par variante, les sauts francs (plus de 2 m en un pas) dont le plafond bouge (|Δ plafond| > 2 m), par minute
d'équipe sans ballon. Aux pas où le plafond actuel saute, la cause (i, ii, iii) est relevée comme dans `L51c-diag.py`,
avec la part du gain dans la marche (cause i), et l'on note si E1, A, E1 + A sautent encore à ces mêmes pas.
Lecture déclarée (Fred) : (a) cause (i) : Δgain > Δprogression dans plus de la moitié des sauts ; (b) E1 + A : sauts
francs du plafond ≤ 1,6 par minute ; E1 retire ≥ 80 % de la cause (i) ; A retire ≥ 80 % de la cause (ii) ; sinon retour à
Fred.
Usage (racine) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L51c-m1.py 20 --processus 14 --json f.json"""
import argparse
import json
import os
import random
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.getcwd())
from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts import sonde_hauteur_ligne as S  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import bloc as B  # noqa: E402
from v2engine import match  # noqa: E402
from v2engine.movement import reachable_speed_mps  # noqa: E402
from v2engine.offside import TRAP_DEPTH_M  # noqa: E402

VARIANTS = ("actuel", "E1", "A", "E1 + A")


def caps(team, players, memory, now_s):
    """Plafonds des quatre variantes et éléments de diagnostic de la variante actuelle."""
    P = B._progress
    own = [p for p in players if p.team == team and p.poste != "GK"]
    rivals = [p for p in players if p.team != team and p.poste != "GK"]
    back = min(P(team, p.home_target.x) for p in own)
    last = [p for p in own if P(team, p.home_target.x) <= back + 1.0]
    slowest = min(reachable_speed_mps(p) for p in last)
    gain = {a.name: max(0.0, 1.0 - slowest / reachable_speed_mps(a)) * B.CUSHION_RUN_M for a in rivals}
    anchor = min(own, key=lambda p: P(team, p.position.x))
    seen_anchor = {a.name: P(team, memory.perceived_position(anchor, a.name, now_s).x) for a in rivals}
    shared = {}
    for a in rivals:
        best = max(last, key=lambda d: (memory._seen[d.name][a.name][4], -P(team, d.position.x), d.name))
        shared[a.name] = P(team, memory.perceived_position(best, a.name, now_s).x)
    out = {}
    for name, where in (("actuel", seen_anchor), ("A", shared)):
        deepest = max(rivals, key=lambda a: -where[a.name])  # même choix que le moteur (premier maximum)
        out[name] = where[deepest.name] + TRAP_DEPTH_M - gain[deepest.name]
        if name == "actuel":
            info = (anchor.name, deepest.name, memory._seen[anchor.name][deepest.name][4], where[deepest.name],
                    gain[deepest.name])
    out["E1"] = min(seen_anchor[a.name] + TRAP_DEPTH_M - gain[a.name] for a in rivals)
    out["E1 + A"] = min(shared[a.name] + TRAP_DEPTH_M - gain[a.name] for a in rivals)
    return out, info


class M1(S.Probe):
    def __init__(self) -> None:
        super().__init__()
        self.prev: dict[str, tuple] = {}
        self.big = Counter()  # variante -> sauts francs dont le plafond bouge
        self.cause = Counter()
        self.still = Counter()  # (cause, variante) -> le plafond de la variante saute encore à ce pas
        self.gain_share = Counter()  # cause (i) : gain prépondérant ou non
        self.check = 0
        self.steps2 = 0

    def _after_update(self, bloc, players, ball, now_s, memory) -> None:
        super()._after_update(bloc, players, ball, now_s, memory)
        if memory is None:
            return
        live = ball.restart is None and ball.set_piece is None
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        for team in list(bloc.shapes):
            parts = S.components(bloc, team, players, ball, now_s, memory)
            line = bloc.lines.get(team)
            if parts is None or line is None:
                self.prev.pop(team, None)
                continue
            base, press, cap = parts[0], parts[1], parts[2]
            c, info = caps(team, players, memory, now_s)
            if abs(c["actuel"] - cap) > 1e-6:
                self.check += 1
            lines = {v: max(min(base + press, c[v]), B._DEPTH_MARGIN_M) for v in VARIANTS}
            prev = self.prev.get(team)
            without = holder is None or holder.team != team
            if live and without and prev is not None:
                self.steps2 += 1
                p_c, p_lines, p_info = prev
                jumped = {}
                for v in VARIANTS:
                    jumped[v] = abs(c[v] - p_c[v]) > S.BIG_JUMP_M
                    if abs(lines[v] - p_lines[v]) > S.BIG_JUMP_M and jumped[v]:
                        self.big[v] += 1
                if abs(lines["actuel"] - p_lines["actuel"]) > S.BIG_JUMP_M and jumped["actuel"]:
                    if p_info[1] != info[1]:
                        why = "i autre attaquant"
                        d_gain, d_prog = abs(info[4] - p_info[4]), abs(info[3] - p_info[3])
                        self.gain_share["gain prépondérant" if d_gain > d_prog else "progression prépondérante"] += 1
                    elif p_info[0] != info[0]:
                        why = "ii autre ancre"
                    elif p_info[2] != info[2]:
                        why = "iii vue rafraîchie"
                    else:
                        why = "iv sans nouvelle vue"
                    self.cause[why] += 1
                    for v in VARIANTS[1:]:
                        if jumped[v]:
                            self.still[f"{why} | {v}"] += 1
            self.prev[team] = (c, lines, info)

    def result(self) -> dict:
        out = super().result()
        out.update({"m1 sauts": dict(self.big), "m1 causes": dict(self.cause), "m1 encore": dict(self.still),
                    "m1 gain": dict(self.gain_share), "m1 contrôle": self.check, "m1 pas": self.steps2})
        return out


def play(i: int) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = M1()
    real_update = B.Bloc.update
    B.Bloc.update = probe.bloc_update(real_update)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=90.0, observer=probe)
    finally:
        B.Bloc.update = real_update
    return {"match": i, "affiche": f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}",
            "empreinte": fingerprint(trace), **probe.result()}


def analyse(ms) -> None:
    for m in ms:
        print(m["match"], m["affiche"], m["empreinte"])
    minutes = sum(m["m1 pas"] for m in ms) * 0.1 / 60.0
    tot = lambda key: sum((Counter(m[key]) for m in ms), Counter())  # noqa: E731
    print(f"matchs : {len(ms)} ; minutes d'équipe sans ballon : {minutes:.1f} ; écarts de décomposition : "
          f"{sum(m['écarts de décomposition'] for m in ms)} ; plafond « actuel » différent du moteur : "
          f"{sum(m['m1 contrôle'] for m in ms)} pas")
    big = tot("m1 sauts")
    print("sauts francs dont le plafond bouge, par minute d'équipe sans ballon :")
    for v in VARIANTS:
        print(f"    {v} : {big[v] / minutes:.2f} ({big[v] / big['actuel'] - 1:+.1%})")
    causes, still, gain = tot("m1 causes"), tot("m1 encore"), tot("m1 gain")
    print("causes des sauts du plafond actuel, et part retirée par chaque variante à ces mêmes pas :")
    for why, n in sorted(causes.items()):
        removed = " ; ".join(f"{v} retire {1 - still[f'{why} | {v}'] / n:.0%}" for v in VARIANTS[1:])
        print(f"    {why} : {n / minutes:.2f} par minute ; {removed}")
    g = sum(gain.values())
    if g:
        print(f"cause (i) : gain prépondérant dans {gain['gain prépondérant'] / g:.0%} des sauts (n = {g})")
    ok_a = g and gain["gain prépondérant"] / g > 0.5
    ok_b = big["E1 + A"] / minutes <= 1.6
    i_n, ii_n = causes.get("i autre attaquant", 0), causes.get("ii autre ancre", 0)
    ok_e1 = i_n and 1 - still["i autre attaquant | E1"] / i_n >= 0.8
    ok_a2 = ii_n and 1 - still["ii autre ancre | A"] / ii_n >= 0.8
    print(f"lecture déclarée : (a) {'tenu' if ok_a else 'manqué'} ; (b) E1 + A ≤ 1,6 : {'tenu' if ok_b else 'manqué'} ; "
          f"E1 ≥ 80 % de (i) : {'tenu' if ok_e1 else 'manqué'} ; A ≥ 80 % de (ii) : {'tenu' if ok_a2 else 'manqué'}")


def main(argv) -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("matchs", type=int, nargs="?", default=20)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--json")
    parser.add_argument("--analyse")
    args = parser.parse_args(argv)
    if args.analyse:
        analyse(json.load(open(args.analyse, encoding="utf-8"))["matchs"])
        return
    with ProcessPoolExecutor(max(1, min(args.processus, args.matchs))) as pool:
        ms = list(pool.map(play, range(args.matchs)))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump({"matchs": ms}, fh, ensure_ascii=False)
    analyse(ms)


if __name__ == "__main__":
    main(sys.argv[1:])
