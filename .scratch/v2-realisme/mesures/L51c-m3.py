r"""Mesure M3 du ticket v2-realisme/L51c (Fred, boucle ouverte, moteur `134a5f2` non modifié) : ancre de la ligne par la
forme.

Variantes du plafond de la dernière ligne, calculées sans être appliquées :
- actuel : ancre = défenseur de champ le plus bas à cet instant (moteur) ;
- forme : ancre = défenseur de la dernière ligne de la forme (`home_target` à 1 m de la plus basse, ensemble du moteur)
  le plus proche de l'axe du terrain en largeur, puis l'ordre des noms ; attaquant le plus avancé tel qu'elle le perçoit ;
- forme + E1 : même ancre, minimum sur tous les attaquants de (progression perçue + `TRAP_DEPTH_M` - gain(a)).
Relevés : (1) sauts francs (> 2 m en un pas) dont le plafond bouge, par minute d'équipe sans ballon, et part retirée des
causes (i) autre attaquant, (ii) autre ancre, (iii) vue rafraîchie, aux pas où l'actuel saute ; causes de la variante
forme ; (2) changements d'ancre par minute ; (3) « dans le dos » (attaquant réellement le plus avancé sous la ligne) :
part des pas où l'ancre ne le voit pas, erreur perçue ; (4) distance médiane (en profondeur) entre l'ancre de forme et le
défenseur le plus bas.
Lecture déclarée (Fred) : (ii) - 80 % ou plus ; angle mort dans ± 25 % de 28,3 % ; (iii) pas plus de + 20 % ; E1 retenu
s'il retire 15 % de sauts de plus ; sinon retour à Fred.
Usage (racine) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L51c-m3.py 20 --processus 14 --json f.json"""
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
from v2engine.geometry import PITCH_WIDTH_M  # noqa: E402
from v2engine.movement import reachable_speed_mps  # noqa: E402
from v2engine.offside import TRAP_DEPTH_M  # noqa: E402

VARIANTS = ("actuel", "forme", "forme + E1")
SEEN_S = 0.1 + 1e-6  # le bloc lit la mémoire avant sa mise à jour du pas : une vue « actuelle » a l'âge d'un pas


def caps(team, players, memory, now_s):
    P = B._progress
    own = [p for p in players if p.team == team and p.poste != "GK"]
    rivals = [p for p in players if p.team != team and p.poste != "GK"]
    back = min(P(team, p.home_target.x) for p in own)
    last = [p for p in own if P(team, p.home_target.x) <= back + 1.0]
    slowest = min(reachable_speed_mps(p) for p in last)
    gain = {a.name: max(0.0, 1.0 - slowest / reachable_speed_mps(a)) * B.CUSHION_RUN_M for a in rivals}
    anchors = {"actuel": min(own, key=lambda p: P(team, p.position.x)),
               "forme": min(last, key=lambda p: (abs(p.home_target.y - PITCH_WIDTH_M / 2), p.name))}
    out, info = {}, {}
    for key, anchor in anchors.items():
        where = {a.name: P(team, memory.perceived_position(anchor, a.name, now_s).x) for a in rivals}
        deepest = max(rivals, key=lambda a: -where[a.name])
        out[key] = where[deepest.name] + TRAP_DEPTH_M - gain[deepest.name]
        info[key] = (anchor.name, deepest.name, memory._seen[anchor.name][deepest.name][4])
        if key == "forme":
            out["forme + E1"] = min(where[a.name] + TRAP_DEPTH_M - gain[a.name] for a in rivals)
            info["forme + E1"] = info["forme"]
    return out, info, anchors, rivals


def why(p, c):
    if p[1] != c[1]:
        return "i autre attaquant"
    if p[0] != c[0]:
        return "ii autre ancre"
    if p[2] != c[2]:
        return "iii vue rafraîchie"
    return "iv sans nouvelle vue"


class M3(S.Probe):
    def __init__(self) -> None:
        super().__init__()
        self.prev: dict[str, tuple] = {}
        self.big = Counter()
        self.cause = Counter()  # (variante, cause) des sauts francs de chaque variante
        self.still = Counter()  # (cause actuelle, variante) : la variante saute encore à ce pas
        self.anchor_changes = Counter()
        self.back_n = 0
        self.blind = Counter()
        self.err = {"actuel": 0.0, "forme": 0.0}
        self.gap = []
        self.check = 0
        self.steps2 = 0

    def _after_update(self, bloc, players, ball, now_s, memory) -> None:
        super()._after_update(bloc, players, ball, now_s, memory)
        if memory is None:
            return
        live = ball.restart is None and ball.set_piece is None
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        P = B._progress
        for team in list(bloc.shapes):
            parts = S.components(bloc, team, players, ball, now_s, memory)
            line = bloc.lines.get(team)
            if parts is None or line is None:
                self.prev.pop(team, None)
                continue
            base, press, cap = parts[0], parts[1], parts[2]
            c, info, anchors, rivals = caps(team, players, memory, now_s)
            if abs(c["actuel"] - cap) > 1e-6:
                self.check += 1
            lines = {v: max(min(base + press, c[v]), B._DEPTH_MARGIN_M) for v in VARIANTS}
            prev = self.prev.get(team)
            without = holder is None or holder.team != team
            if live and without:
                a = min(rivals, key=lambda p: P(team, p.position.x))
                if P(team, a.position.x) < line:
                    self.back_n += 1
                    for key in ("actuel", "forme"):
                        self.blind[key] += memory.age_s(anchors[key].name, a.name, now_s) > SEEN_S
                        self.err[key] += memory.error_m(anchors[key], a, now_s)
                if len(self.gap) < 200000 and self.steps2 % 10 == 0:
                    self.gap.append(round(abs(P(team, anchors["forme"].position.x) - P(team, anchors["actuel"].position.x)), 2))
            if live and without and prev is not None:
                self.steps2 += 1
                p_c, p_lines, p_info = prev
                for key in ("actuel", "forme"):
                    self.anchor_changes[key] += p_info[key][0] != info[key][0]
                jumped = {}
                for v in VARIANTS:
                    jumped[v] = abs(c[v] - p_c[v]) > S.BIG_JUMP_M
                    if abs(lines[v] - p_lines[v]) > S.BIG_JUMP_M and jumped[v]:
                        self.big[v] += 1
                        self.cause[f"{v} | {why(p_info[v], info[v])}"] += 1
                if abs(lines["actuel"] - p_lines["actuel"]) > S.BIG_JUMP_M and jumped["actuel"]:
                    w = why(p_info["actuel"], info["actuel"])
                    for v in VARIANTS[1:]:
                        if jumped[v]:
                            self.still[f"{w} | {v}"] += 1
            self.prev[team] = (c, lines, info)

    def result(self) -> dict:
        out = super().result()
        out.update({"m3 sauts": dict(self.big), "m3 causes": dict(self.cause), "m3 encore": dict(self.still),
                    "m3 ancres": dict(self.anchor_changes), "m3 dos": self.back_n, "m3 aveugle": dict(self.blind),
                    "m3 erreur": self.err, "m3 écart": self.gap, "m3 contrôle": self.check, "m3 pas": self.steps2})
        return out


def play(i: int) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = M3()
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
    minutes = sum(m["m3 pas"] for m in ms) * 0.1 / 60.0
    tot = lambda key: sum((Counter(m[key]) for m in ms), Counter())  # noqa: E731
    print(f"matchs : {len(ms)} ; minutes d'équipe sans ballon : {minutes:.1f} ; plafond « actuel » différent du moteur : "
          f"{sum(m['m3 contrôle'] for m in ms)} pas")
    big, causes, still = tot("m3 sauts"), tot("m3 causes"), tot("m3 encore")
    print("(1) sauts francs dont le plafond bouge, par minute :")
    for v in VARIANTS:
        print(f"    {v} : {big[v] / minutes:.2f} ({big[v] / big['actuel'] - 1:+.1%})")
        for k, n in sorted(causes.items()):
            if k.startswith(v + " |"):
                print(f"        {k.split(' | ')[1]} : {n / minutes:.2f}")
    print("    part retirée, aux pas où l'actuel saute :")
    for w in ("i autre attaquant", "ii autre ancre", "iii vue rafraîchie"):
        n = causes[f"actuel | {w}"]
        print(f"        {w} : " + " ; ".join(f"{v} retire {1 - still[f'{w} | {v}'] / n:.0%}" for v in VARIANTS[1:]))
    anc = tot("m3 ancres")
    print(f"(2) changements d'ancre par minute : actuel {anc['actuel'] / minutes:.2f} ; forme {anc['forme'] / minutes:.2f}")
    n = sum(m["m3 dos"] for m in ms)
    blind = tot("m3 aveugle")
    for key in ("actuel", "forme"):
        err = sum(m["m3 erreur"][key] for m in ms) / n
        print(f"(3) dans le dos ({n} pas), {key} : ancre aveugle {blind[key] / n:.1%}, erreur perçue {err:.2f} m")
    g = sorted(x for m in ms for x in m["m3 écart"])
    print(f"(4) écart en profondeur entre l'ancre de forme et le défenseur le plus bas : médiane {g[len(g) // 2]:.2f} m, "
          f"quartile haut {g[3 * len(g) // 4]:.2f} m, 95e centile {g[95 * len(g) // 100]:.2f} m")
    ii_a, ii_f = causes["actuel | ii autre ancre"], causes["forme | ii autre ancre"]
    iii_a, iii_f = causes["actuel | iii vue rafraîchie"], causes["forme | iii vue rafraîchie"]
    blind_ratio = blind["forme"] / blind["actuel"]
    e1 = 1 - big["forme + E1"] / big["forme"]
    print(f"lecture déclarée : (ii) {ii_f / ii_a - 1:+.0%} ({'tenu' if ii_f <= 0.2 * ii_a else 'manqué'}) ; angle mort "
          f"{blind_ratio - 1:+.0%} de l'actuel ({'tenu' if abs(blind_ratio - 1) <= 0.25 else 'manqué'}) ; (iii) "
          f"{iii_f / iii_a - 1:+.0%} ({'tenu' if iii_f <= 1.2 * iii_a else 'manqué'}) ; E1 retire {e1:.0%} de plus "
          f"({'retenu' if e1 >= 0.15 else 'non retenu'})")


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
