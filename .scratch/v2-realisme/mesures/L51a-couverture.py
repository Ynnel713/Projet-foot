r"""Diagnostic du ticket v2-realisme/L51a, Q4 (ancien `10c2`) : stabilité du couvreur de la profondeur
(`Bloc.depth_cover`, tracé dans `MatchTrace.depth_covers`). Mesure seule, moteur inchangé : la sonde ne fait que lire la
trace d'un match du banc (graine `AUDIT_SEED + i`, clubs du banc, `simulate_match` sans enveloppe).

Définitions (déclarées avant la série, contrat DEC-060) :
- épisode : état « X couvre » d'une équipe, de son enregistrement au changement suivant de la même équipe (`player`
  vide = personne ne couvre) ; durée en secondes de match ;
- épisode fini par une passe : à l'instant où il finit, le ballon n'a pas de porteur (piste du ballon, un point par pas)
  et son dernier porteur était un joueur de l'équipe adverse (perte du porteur adverse) ;
- passe adverse de plus de 20 m vers l'avant : décision « pass » du journal, ballon suivi de la décision au point où il
  retrouve un porteur ; avancée vers le but de l'équipe qui défend (`bloc._progress`) supérieure à 20 m ;
- couvreur qui disparaît pendant la passe : l'équipe qui défend avait un couvreur au départ de la passe, et un
  enregistrement « personne » de cette équipe tombe entre le départ et la réception.
Lecture (contrat) : une part d'au moins 50 % (épisodes finis par une passe, ou passes en profondeur où le couvreur
disparaît) confirme la cause « couverture liée au porteur ».

  relevé  : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L51a-couverture.py 20 --processus 12 --json f.json
  lecture : ... L51a-couverture.py --analyse f.json
"""
from __future__ import annotations

import argparse
import bisect
import json
import os
import random
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.getcwd())

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import match  # noqa: E402
from v2engine.bloc import _progress  # noqa: E402

FORWARD_M = 20.0
OTHER = {"home": "away", "away": "home"}
KEY_TRANSITIONS = "changements d'état"


def play(i: int) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    random.seed(AUDIT_SEED + i)
    home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
    tr = match.simulate_match(home, away, duration_minutes=90.0)
    team_of = {p.name: p.team for p in tr.ticks[0].players}
    track = tr.ball_track
    minutes = [b.minute for b in track]

    def point_at(minute):
        k = max(0, bisect.bisect_right(minutes, minute) - 1)
        return k

    def last_holder_before(k):
        while k >= 0 and track[k].holder is None:
            k -= 1
        return track[k].holder if k >= 0 else None

    episodes, by_pass, transitions = [], 0, 0
    covers = {"home": [], "away": []}
    for rec in tr.depth_covers:
        covers[rec.team].append(rec)
    for team, recs in covers.items():
        prev = None
        for a, b in zip(recs, recs[1:] + [None]):
            if a.player != prev:
                transitions += 1
            prev = a.player
            if not a.player:
                continue
            end = b.minute if b is not None else track[-1].minute
            episodes.append(60.0 * (end - a.minute))
            if b is not None:
                k = point_at(b.minute)
                if track[k].holder is None and team_of.get(last_holder_before(k)) == OTHER[team]:
                    by_pass += 1
    deep, deep_lost = 0, 0
    for d in tr.decisions:
        if d.action != "pass":
            continue
        k0 = point_at(d.minute)
        k = k0 + 1
        while k < len(track) and track[k].holder is None:
            k += 1
        if k >= len(track):
            continue
        defending = OTHER[d.team]
        start, stop = track[k0].position, track[k].position
        if _progress(d.team, stop.x) - _progress(d.team, start.x) <= FORWARD_M:
            continue
        recs = covers[defending]
        j = bisect.bisect_right([r.minute for r in recs], d.minute) - 1
        if j < 0 or not recs[j].player:
            continue
        deep += 1
        if any(not r.player and d.minute < r.minute <= track[k].minute for r in recs[j + 1:]):
            deep_lost += 1
    return {"match": i, "affiche": f"{home.name} {tr.home_goals}-{tr.away_goals} {away.name}", "empreinte": fingerprint(tr),
            "épisodes (s)": episodes, "épisodes finis par une passe": by_pass, KEY_TRANSITIONS: transitions,
            "passes en profondeur couvertes": deep, "dont couvreur disparu": deep_lost}


def analyse(path: str) -> None:
    ms = json.load(open(path, encoding="utf-8"))["matchs"]
    n = len(ms)
    eps = [e for m in ms for e in m["épisodes (s)"]]
    ended = sum(m["épisodes finis par une passe"] for m in ms)
    deep = sum(m["passes en profondeur couvertes"] for m in ms)
    lost = sum(m["dont couvreur disparu"] for m in ms)
    rng = random.Random(51)

    def boot(f):
        vals = sorted(f([ms[rng.randrange(n)] for _ in range(n)]) for _ in range(2000))
        return vals[49], vals[1949]

    share_pass = lambda s: sum(m["épisodes finis par une passe"] for m in s) / max(1, sum(len(m["épisodes (s)"]) for m in s))  # noqa: E731
    share_deep = lambda s: sum(m["dont couvreur disparu"] for m in s) / max(1, sum(m["passes en profondeur couvertes"] for m in s))  # noqa: E731
    print(f"matchs : {n}")
    print(f"épisodes de couverture par match : {len(eps) / n:.1f} ; changements d'état par match : "
          f"{sum(m[KEY_TRANSITIONS] for m in ms) / n:.1f}")
    print(f"durée d'un épisode (s) : médiane {statistics.median(eps):.2f} ; quartiles {statistics.quantiles(eps, n=4)}")
    lo, hi = boot(share_pass)
    print(f"épisodes finis par la perte du porteur adverse (passe) : {ended / max(1, len(eps)):.1%} [{lo:.1%} ; {hi:.1%}]")
    lo, hi = boot(share_deep)
    print(f"passes adverses de plus de {FORWARD_M:.0f} m vers l'avant avec un couvreur au départ : {deep} ({deep / n:.1f} par match) ; "
          f"couvreur disparu pendant le vol : {lost / max(1, deep):.1%} [{lo:.1%} ; {hi:.1%}]")
    verdict = max(ended / max(1, len(eps)), lost / max(1, deep)) >= 0.5
    print(f"lecture (seuil 50 %) : {'cause « couverture liée au porteur » confirmée' if verdict else 'cause non confirmée'}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=20)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--json")
    parser.add_argument("--analyse")
    args = parser.parse_args()
    if args.analyse:
        analyse(args.analyse)
        return
    with ProcessPoolExecutor(max_workers=max(1, min(args.processus, args.matchs))) as pool:
        ms = sorted(pool.map(play, range(args.matchs)), key=lambda m: m["match"])
    for m in ms:
        print(m["match"], m["affiche"], m["empreinte"])
    with open(args.json, "w", encoding="utf-8") as h:
        json.dump({"matchs": ms}, h, ensure_ascii=False)
    analyse(args.json)


if __name__ == "__main__":
    main()
