r"""Étape 0 du `L132`, complément (mesure seule) : bascules du placement de construction (25b) et de la situation
perçue en possession. Pour chaque bascule : durée de l'état quitté. Un état qui dure moins de 1 s puis revient est
un clignotement. Lecture de `Bloc.update` et de `Bloc.replacement`, sans rien changer au jeu.

  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L132-etape0-bascules.py 2
"""
import importlib.util, sys
from collections import Counter
from pathlib import Path

_spec = importlib.util.spec_from_file_location("l132", Path(__file__).with_name("L132-etape0.py"))
l132 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(l132)
trace, bloc_module = l132.trace, l132.bloc_module


def play(i):
    build, sits = [], {}
    real_update, real_repl = bloc_module.Bloc.update, bloc_module.Bloc.replacement

    def update(bloc, players, ball, now_s=0.0, memory=None):
        real_update(bloc, players, ball, now_s, memory)
        build.append((now_s, tuple(sorted((t, round(v, 2)) for t, v in bloc.build_up.items()))))

    def repl(bloc, player, ball, situation, now_s):
        if situation in trace.WITH_BALL and player.poste != "GK":
            sits.setdefault(player.team, {})[round(now_s, 1)] = situation
        return real_repl(bloc, player, ball, situation, now_s)
    bloc_module.Bloc.update, bloc_module.Bloc.replacement = update, repl
    try:
        out = trace.play(i)
    finally:
        bloc_module.Bloc.update, bloc_module.Bloc.replacement = real_update, real_repl
    return out["empreinte"], build, sits


def runs(seq):
    """[(état, début, fin)] d'une suite [(t, état)]."""
    out = []
    for t, s in seq:
        if out and out[-1][0] == s and t - out[-1][2] <= 0.15:
            out[-1][2] = t
        else:
            out.append([s, t, t])
    return out


def report(name, rs):
    changes = len(rs) - 1
    short = [r for r in rs[1:-1] if r[2] - r[1] + 0.1 < 1.0]
    back = sum(1 for a, b, c in zip(rs, rs[1:], rs[2:]) if a[0] == c[0] and b[2] - b[1] + 0.1 < 1.0)
    durs = sorted(r[2] - r[1] + 0.1 for r in rs[1:-1])
    med = durs[len(durs) // 2] if durs else 0
    print(f"  {name} : {changes} bascules ; durée médiane d'un état {med:.1f} s ; états de moins de 1 s {len(short)}"
          f" ({len(short) / max(1, len(rs) - 2):.0%}) ; aller-retour en moins de 1 s {back}")


for i in range(int(sys.argv[1]) if len(sys.argv) > 1 else 1):
    fp, build, sits = play(i)
    print(f"match {i} {fp[:8]}")
    report("construction, phase (équipe qui construit)", runs([(t, tuple(k for k, _ in b)) for t, b in build]))
    report("construction, phase et écartement", runs(build))
    for team, d in sorted(sits.items()):
        report(f"situation perçue {team} (au moins un joueur)", runs(sorted(d.items())))
