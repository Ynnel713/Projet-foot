r"""Diagnostic du `L164b` (mesure seule, après la série « après ») : d'où viennent les ballons libres disputés en plus ?
Enveloppe de `cerveau.interpret` (aucun tirage) : appels où un joueur de champ prend le rôle `BALLON_LIBRE`, classés par
contexte du ballon : (A) passe ADVERSE en vol (pas de porteur, receveur désigné, dernière passe de l'autre équipe) ;
(B) passe de son équipe en vol ; (C) ballon vraiment libre (ni porteur ni receveur). Par contexte : appels, et
premières prises du rôle (le joueur n'avait pas ce rôle à son appel précédent). Rôle `LECTURE` compté à part.

Usage (à la racine du moteur mesuré, base dans un worktree) :
  .venv\Scripts\python.exe <chemin>\l164b_sonde_chasseurs.py 20 --processus 18 --json sortie.json"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.getcwd())
sys.path.insert(1, os.path.join(os.getcwd(), "src"))

import scripts.processus  # noqa: E402,F401

import argparse  # noqa: E402
import json  # noqa: E402
import random  # noqa: E402
from collections import Counter  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED  # noqa: E402
from v2engine import cerveau, match  # noqa: E402


def play(i: int) -> dict:
    count, last = Counter(), {}
    real = cerveau.interpret

    def interpret(player, ball, *args, **kwargs):
        role = real(player, ball, *args, **kwargs)
        if player.poste != "GK":
            if ball.holder is None and ball.receiver is not None:
                ctx = "A passe adverse en vol" if ball.last_pass_team not in (None, player.team) else "B passe de son équipe"
            elif ball.holder is None:
                ctx = "C ballon libre"
            else:
                ctx = "D porteur"
            if role == cerveau.BALLON_LIBRE:
                count[f"{ctx} : appels BALLON_LIBRE"] += 1
                if last.get(player.name) != role:
                    count[f"{ctx} : prises du rôle BALLON_LIBRE"] += 1
            elif role == cerveau.LECTURE:
                count[f"{ctx} : appels LECTURE"] += 1
            last[player.name] = role
        return role

    cerveau.interpret = interpret
    try:
        random.seed(AUDIT_SEED + i)
        clubs = load_clubs(CLUBS_PATH, "Ligue 1")
        match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=90.0)
    finally:
        cerveau.interpret = real
    return {"match": i, "compte": dict(count)}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("matchs", type=int)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--json", required=True)
    args = parser.parse_args()
    with ProcessPoolExecutor(max_workers=max(1, min(args.processus, args.matchs))) as pool:
        results = list(pool.map(play, range(args.matchs)))
    total = Counter()
    for r in results:
        total.update(r["compte"])
    for key in sorted(total):
        print(f"{key} : {total[key] / len(results):.1f} par match")
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump({"matchs": results}, f)


if __name__ == "__main__":
    main()
