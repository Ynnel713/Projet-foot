r"""Mesure M2 du ticket v2-realisme/L51c (Fred, boucle ouverte, moteur `134a5f2` non modifié) : la perception mise en
commun de la dernière ligne (variante A de M1) garde-t-elle l'angle mort dans le dos de la ligne (esprit du `08e`) ?

À chaque mise à jour du bloc, équipe sans ballon, jeu en cours : l'attaquant RÉELLEMENT le plus avancé est rangé « dans
le dos » (sa vraie progression sous la hauteur de la ligne) ou « devant la ligne ». On relève :
(1) p_ancre : part des pas où l'ancre (défenseur de champ le plus bas) ne le voit pas ; p_ligne : part où aucun
    défenseur de la dernière ligne (`home_target` à 1 m de la plus basse) ne le voit (vue datée d'au plus un pas,
    `SEEN_S` : le bloc lit la mémoire avant sa mise à jour du pas) ;
(2) erreur entre position perçue et réelle (m), actuel (ancre) contre A (vue la plus récente de la ligne) ;
(3) âge de la vue retenue (s), actuel contre A.
Lecture déclarée (Fred) : « dans le dos », p_ligne ≥ 0,5 × p_ancre : l'angle mort tient, A part au propriétaire ; sinon
retour à Fred ; erreur « dans le dos » sous A en baisse de plus de 50 % : alerte à citer.
Usage (racine) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L51c-m2.py 20 --processus 14 --json f.json"""
import argparse
import json
import os
import random
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.getcwd())
from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts import sonde_hauteur_ligne as S  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import bloc as B  # noqa: E402
from v2engine import match  # noqa: E402

ZONES = ("dans le dos", "devant la ligne")
# le bloc lit la mémoire avant sa mise à jour du pas : une vue « actuelle » y a l'âge d'un pas (0,1 s)
SEEN_S = 0.1 + 1e-6


class M2(S.Probe):
    def __init__(self) -> None:
        super().__init__()
        self.n = defaultdict(int)
        self.unseen_anchor = defaultdict(int)
        self.unseen_line = defaultdict(int)
        self.err = {z: {"actuel": [], "A": []} for z in ZONES}
        self.age = {z: {"actuel": 0.0, "A": 0.0} for z in ZONES}

    def _after_update(self, bloc, players, ball, now_s, memory) -> None:
        super()._after_update(bloc, players, ball, now_s, memory)
        if memory is None or ball.restart is not None or ball.set_piece is not None:
            return
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        P = B._progress
        for team in list(bloc.shapes):
            line = bloc.lines.get(team)
            if line is None or (holder is not None and holder.team == team):
                continue
            own = [p for p in players if p.team == team and p.poste != "GK"]
            rivals = [p for p in players if p.team != team and p.poste != "GK"]
            if not own or not rivals:
                continue
            back = min(P(team, p.home_target.x) for p in own)
            last = [p for p in own if P(team, p.home_target.x) <= back + 1.0]
            anchor = min(own, key=lambda p: P(team, p.position.x))
            a = min(rivals, key=lambda p: P(team, p.position.x))
            seen = lambda d: memory.age_s(d.name, a.name, now_s) <= SEEN_S  # noqa: E731
            zone = ZONES[0] if P(team, a.position.x) < line else ZONES[1]
            self.n[zone] += 1
            self.unseen_anchor[zone] += not seen(anchor)
            self.unseen_line[zone] += not any(seen(d) for d in last)
            best = max(last, key=lambda d: (memory._seen[d.name][a.name][4], -P(team, d.position.x), d.name))
            for key, obs in (("actuel", anchor), ("A", best)):
                self.err[zone][key].append(round(memory.error_m(obs, a, now_s), 2))
                self.age[zone][key] += memory.age_s(obs.name, a.name, now_s)

    def result(self) -> dict:
        out = super().result()
        out.update({"m2 n": dict(self.n), "m2 ancre": dict(self.unseen_anchor), "m2 ligne": dict(self.unseen_line),
                    "m2 erreurs": self.err, "m2 âges": self.age})
        return out


def play(i: int) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = M2()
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
    for z in ZONES:
        n = sum(m["m2 n"].get(z, 0) for m in ms)
        pa = sum(m["m2 ancre"].get(z, 0) for m in ms) / n
        pl = sum(m["m2 ligne"].get(z, 0) for m in ms) / n
        print(f"{z} : {n} pas ; p_ancre {pa:.1%} ; p_ligne {pl:.1%} ; rapport {pl / pa if pa else float('nan'):.2f}")
        for key in ("actuel", "A"):
            e = sorted(x for m in ms for x in m["m2 erreurs"][z][key])
            age = sum(m["m2 âges"][z][key] for m in ms) / n
            print(f"    {key} : erreur moyenne {sum(e) / len(e):.2f} m, quartile haut {e[3 * len(e) // 4]:.2f} m, "
                  f"âge moyen de la vue {age:.2f} s")
        if z == ZONES[0]:
            ea = sum(x for m in ms for x in m["m2 erreurs"][z]["A"])
            ec = sum(x for m in ms for x in m["m2 erreurs"][z]["actuel"])
            print(f"    lecture : angle mort {'tenu' if pl >= 0.5 * pa else 'perdu'} (p_ligne ≥ 0,5 × p_ancre) ; "
                  f"erreur sous A {ea / ec - 1:+.0%} ({'alerte' if ea < 0.5 * ec else 'pas d alerte'})")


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
