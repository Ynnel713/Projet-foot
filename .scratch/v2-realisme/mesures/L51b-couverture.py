r"""Critère 4 du ticket v2-realisme/L51b : le couvreur de la profondeur pendant le vol d'une passe adverse.

Lecture seule : `Bloc.update` est enveloppé. Pour chaque équipe sans ballon, chaque passe adverse en vol (même test que
le moteur : pas de porteur, receveur visé adverse, dernière passe adverse) est suivie du départ à la fin du vol ; si un
couvreur était désigné juste avant le départ, on note s'il disparaît pendant le vol et, à l'instant où il disparaît, si
l'espace existait encore (ligne à `DEPTH_SPACE_M` au moins de son but, attaquant le plus avancé perçu pas au-delà de la
ligne : mêmes lectures que `Bloc.update`). Passe « en profondeur » : le ballon a avancé de plus de 20 m vers le but de
l'équipe qui défend entre le départ (`ball.pass_from`) et la fin du vol (définition du `L51a`).
Critère déclaré (contrat du L51b) : 0 disparition pendant le vol d'une passe en profondeur avec l'espace encore là ;
les disparitions par perte de l'espace sont comptées à part.

  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L51b-couverture.py 20 --processus 14 --json f.json"""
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
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import bloc as B  # noqa: E402
from v2engine import match  # noqa: E402

FORWARD_M = 20.0


def _space(bloc, team, players, now_s, memory) -> bool:
    own = [p for p in players if p.team == team and p.poste != "GK"]
    rivals = [p for p in players if p.team != team and p.poste != "GK"]
    if memory is None:
        deepest_x = max(rivals, key=lambda p: -B._progress(team, p.position.x)).position.x
    else:
        anchor = min(own, key=lambda p: B._progress(team, p.position.x))
        where = {p.name: memory.perceived_position(anchor, p.name, now_s).x for p in rivals}
        deepest_x = where[max(rivals, key=lambda p: -B._progress(team, where[p.name])).name]
    line = bloc.lines.get(team)
    return line is not None and line >= B.DEPTH_SPACE_M and B._progress(team, deepest_x) >= line


class Probe:
    def __init__(self) -> None:
        self.flights: dict[str, dict] = {}
        self.out = Counter()

    def wrap(self, real):
        probe = self

        def wrapped(bloc, players, ball, now_s=0.0, memory=None):
            before = dict(bloc.depth_cover)
            res = real(bloc, players, ball, now_s, memory)
            probe.after(bloc, before, players, ball, now_s, memory)
            return res
        return wrapped

    def after(self, bloc, before, players, ball, now_s, memory) -> None:
        receiver = next((p for p in players if p.name == ball.receiver), None) \
            if ball.holder is None and ball.receiver and ball.last_pass_team is not None else None
        for team in ("home", "away"):
            flying = receiver is not None and receiver.team != team and ball.last_pass_team == receiver.team
            f = self.flights.get(team)
            if flying and f is None:
                f = self.flights[team] = {"cover": before.get(team), "lost": None,
                                          "from": ball.pass_from or ball.position, "receiver": receiver.name}
            if f is not None and (not flying or receiver.name != f["receiver"]):
                deep = B._progress(team, f["from"].x) - B._progress(team, ball.position.x) > FORWARD_M
                if f["cover"]:
                    kind = "profondeur" if deep else "autre"
                    self.out[f"passes {kind} couvertes"] += 1
                    if f["lost"]:
                        self.out[f"passes {kind} : couvreur perdu, {f['lost']}"] += 1
                del self.flights[team]
                f = None
                if flying:  # nouvelle passe adverse enchaînée
                    f = self.flights[team] = {"cover": before.get(team), "lost": None,
                                              "from": ball.pass_from or ball.position, "receiver": receiver.name}
            if f is not None and f["cover"] and f["lost"] is None and team not in bloc.depth_cover:
                f["lost"] = "espace disparu" if not _space(bloc, team, players, now_s, memory) else "espace encore là"


def play(i: int) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    real = B.Bloc.update
    B.Bloc.update = probe.wrap(real)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        tr = match.simulate_match(home, away, duration_minutes=90.0)
    finally:
        B.Bloc.update = real
    return {"match": i, "affiche": f"{home.name} {tr.home_goals}-{tr.away_goals} {away.name}",
            "empreinte": fingerprint(tr), **probe.out}


def analyse(ms) -> None:
    for m in ms:
        print(m["match"], m["affiche"], m["empreinte"])
    tot = Counter()
    for m in ms:
        tot.update({k: v for k, v in m.items() if isinstance(v, int) and k != "match"})
    print(f"matchs : {len(ms)}")
    for k in sorted(tot):
        print(f"  {k} : {tot[k]}")
    bad = tot["passes profondeur : couvreur perdu, espace encore là"]
    print(f"critère 4 (0 attendu) : couvreur perdu pendant une passe en profondeur, espace encore là : {bad} -> "
          f"{'tenu' if bad == 0 else 'MANQUÉ'}")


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
