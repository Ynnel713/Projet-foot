r"""Diagnostic du ticket v2-realisme/L51c (mesure seule, moteur inchangé) : d'où viennent les sauts francs de la hauteur de
la dernière ligne liés au plafond de l'attaquant le plus avancé (`bloc.Bloc.update` : ligne au plus `TRAP_DEPTH_M`
au-dessus de l'attaquant le plus avancé tel que le défenseur le plus bas de l'équipe, l'« ancre », le perçoit, moins le
gain de vitesse).

Enveloppe de `scripts/sonde_hauteur_ligne.py` (mêmes pas, même définition d'un saut franc : plus de 2 m en un pas,
équipe sans ballon, jeu en cours). Pour chaque saut franc dont la cause est le plafond (`sonde_hauteur_ligne.cause`) :
- ce qui a bougé : le plafond lui-même (|Δ plafond| > 2 m, hauteur sans plafond stable), la hauteur sans plafond (ballon,
  pression) qui franchit un plafond stable, ou les deux ;
- quand le plafond bouge : (i) autre attaquant le plus avancé ; (ii) même attaquant, autre ancre (le défenseur le plus bas
  a changé : on lit la mémoire d'un autre joueur) ; (iii) même attaquant, même ancre, vue rafraîchie (instant de la
  dernière vue de l'attaquant par l'ancre changé depuis le pas précédent : lecture interne `PerceptionMemory._seen`, mesure) ; (iv) même attaquant, même ancre, sans changement de
  vue (extrapolation, gain de vitesse) ;
- écart entre le déplacement perçu de l'attaquant et son déplacement réel dans le pas.
Usage (racine) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L51c-diag.py 20 --processus 14 --json f.json"""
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

PLAFOND = ("plafond : s'applique ou cesse", "plafond : autre attaquant", "plafond : même attaquant déplacé")


class Diag(S.Probe):
    def __init__(self) -> None:
        super().__init__()
        self.state: dict[str, tuple] = {}  # équipe -> (parts, ancre, attaquant, vu, x réel, x perçu)
        self.what = Counter()
        self.why = Counter()
        self.gap_real = []  # (déplacement perçu - réel) des sauts « vue rafraîchie »
        self.steps2 = 0

    def _after_update(self, bloc, players, ball, now_s, memory) -> None:
        super()._after_update(bloc, players, ball, now_s, memory)
        live = ball.restart is None and ball.set_piece is None
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        for team in list(bloc.shapes):
            parts = S.components(bloc, team, players, ball, now_s, memory)
            line = bloc.lines.get(team)
            if parts is None or line is None:
                self.state.pop(team, None)
                continue
            own = [p for p in players if p.team == team and p.poste != "GK"]
            anchor = min(own, key=lambda p: B._progress(team, p.position.x))
            deepest = parts[4]
            real = next(p for p in players if p.name == deepest)
            seen = memory._seen[anchor.name][deepest][4] if memory is not None else now_s  # instant de la dernière vue
            perceived = memory.perceived_position(anchor, deepest, now_s).x if memory is not None else real.position.x
            cur = (parts, anchor.name, deepest, seen, real.position.x, perceived, line)
            prev = self.state.get(team)
            without = holder is None or holder.team != team
            if live and without and prev is not None:
                self.steps2 += 1
                if abs(line - prev[6]) > S.BIG_JUMP_M:
                    why = S.cause(prev[0], parts)
                    if why in PLAFOND:
                        b, a = prev[0], parts
                        d_cap, d_free = abs(a[2] - b[2]), abs((a[0] + a[1]) - (b[0] + b[1]))
                        if d_cap > S.BIG_JUMP_M and d_free <= S.BIG_JUMP_M:
                            moved = "le plafond bouge"
                        elif d_free > S.BIG_JUMP_M and d_cap <= S.BIG_JUMP_M:
                            moved = "la hauteur sans plafond (ballon, pression) franchit le plafond"
                        elif d_free > S.BIG_JUMP_M:
                            moved = "les deux bougent"
                        else:
                            moved = "petits mouvements cumulés"
                        self.what[moved] += 1
                        if d_cap > S.BIG_JUMP_M:
                            if prev[2] != deepest:
                                self.why["autre attaquant le plus avancé"] += 1
                            elif prev[1] != anchor.name:
                                self.why["même attaquant, autre ancre (défenseur le plus bas changé)"] += 1
                            elif prev[3] != seen:
                                self.why["même attaquant, même ancre, vue rafraîchie"] += 1
                                self.gap_real.append(abs((perceived - prev[5]) - (real.position.x - prev[4])))
                            else:
                                self.why["même attaquant, même ancre, sans nouvelle vue (extrapolation, gain)"] += 1
            self.state[team] = cur

    def result(self) -> dict:
        out = super().result()
        out.update({"ce qui bouge": dict(self.what), "pourquoi le plafond bouge": dict(self.why),
                    "écart perçu - réel (m)": self.gap_real, "pas diag": self.steps2})
        return out


def play(i: int) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Diag()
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
    minutes = sum(m["pas diag"] for m in ms) * 0.1 / 60.0
    big = Counter()
    for m in ms:
        big.update(m["sauts francs"])
    print(f"matchs : {len(ms)} ; minutes d'équipe sans ballon : {minutes:.1f} ; écarts de décomposition : "
          f"{sum(m['écarts de décomposition'] for m in ms)}")
    print("sauts francs par cause (par minute) :")
    for k, v in big.most_common():
        print(f"    {k} : {v / minutes:.2f}")
    for key in ("ce qui bouge", "pourquoi le plafond bouge"):
        c = Counter()
        for m in ms:
            c.update(m[key])
        tot = sum(c.values())
        print(f"{key} (sauts francs du plafond, {tot / minutes:.2f} par minute) :")
        for k, v in c.most_common():
            print(f"    {k} : {v / minutes:.2f} ({v / tot:.0%})")
    gaps = sorted(g for m in ms for g in m["écart perçu - réel (m)"])
    if gaps:
        print(f"vue rafraîchie : écart entre déplacement perçu et réel dans le pas, médiane {gaps[len(gaps) // 2]:.2f} m, "
              f"quartile haut {gaps[3 * len(gaps) // 4]:.2f} m (n = {len(gaps)})")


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
