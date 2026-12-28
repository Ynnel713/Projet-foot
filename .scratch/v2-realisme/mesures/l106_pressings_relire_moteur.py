"""Dix fenêtres du moteur relues dans un journal brut, pas à pas (porteur, adversaire de champ le plus proche, arrêt de jeu), tenu à
part de la sonde. À lancer depuis le dossier du moteur : python l106_pressings_relire_moteur.py GRAINE"""
import os
import random
import sys

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src"), os.path.dirname(os.path.abspath(__file__))]
import scripts.processus  # noqa: E402,F401
from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from v2engine import match  # noqa: E402

import l106_pressings as d82  # noqa: E402

i, raw, probe, clubs = int(sys.argv[1]), [], d82.Probe(), load_clubs(CLUBS_PATH, "Ligue 1")


def watch(now_s, players, ball, scoring_team):
    probe(now_s, players, ball, scoring_team)
    me = [p for p in players if p.name == ball.holder]
    if me:
        x, y = me[0].position.x, me[0].position.y
        near = min((((p.position.x - x) ** 2 + (p.position.y - y) ** 2) ** 0.5, p.name) for p in players if p.team != me[0].team and p.poste != "GK")
        raw.append((now_s, me[0].name, me[0].team, near, x, ball.set_piece is not None and ball.set_piece.taker == me[0].name))
    else:
        raw.append((now_s, "-", "arrêt" if ball.restart is not None else "-", None, None, False))


random.seed(20260923 + i)
match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=90.0, observer=watch)
for c in random.Random(7).sample(probe.new.rows, 10):
    print(f"\nsonde : à {c['t0']} s, {c['presseur']} ({c['equipe']}) à {c['d']} m de {c['porteur']}, {c['case']}, {c['fin']} à {c['t1']} s")
    last = None
    for t, name, team, near, x, piece in raw:
        if c["t0"] - 0.35 <= t <= c["t0"] + 5.35:
            key = (name, team, piece)
            if key != last or abs(t - c["t0"]) < 0.15:
                print(f"   {t:.1f} s {name} {team}" + (f" x {x:.1f}, le plus proche {near[1]} à {near[0]:.2f} m" if near else "") + (" (coup de pied arrêté)" if piece else ""))
            last = key
