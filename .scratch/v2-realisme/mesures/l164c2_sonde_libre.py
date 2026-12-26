r"""Sonde du `L164c2` (critère C2, correction du contrôleur de sonde) : chasseurs désignés sur un vrai ballon libre.

`cerveau.designate_chasers` désigne aussi pendant une passe en vol (91 % des désignations sur 2 matchs), où le joueur tient
un autre rôle. Ici, seules comptent les désignations sans receveur (`ball.receiver is None`), à chaque pas : chasseurs qui
s'éloignent du ballon à plus de 1 m/s (élan lu contre la position du ballon à cet instant : un joueur qui court devant un
ballon qui roule compte aussi, limite déclarée ; `écart` compte ceux dont la distance au ballon augmente vraiment, vitesse
du ballon comprise), à la désignation d'un nouveau chasseur et en tout ; relais d'un pas à l'autre. Une situation sur
`EVERY` est copiée pour la prévision. Enveloppe sans tirage : l'original est appelé une fois, son résultat rendu tel quel.

À lancer à la racine du moteur mesuré (copie de travail comprise) :
  ...python.exe C:\simulafoot\.scratch\v2-realisme\mesures\l164c2_sonde_libre.py jouer 100 --processus 18 --sortie F.pkl.gz \
      --empreintes SERIE.json
  ...python.exe ... lire AVANT.pkl.gz [APRES.pkl.gz]      (à la racine du dépôt ; un fichier : base, prévision, puissance)"""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.getcwd())  # le moteur mesuré est celui du dossier courant
sys.path.insert(1, os.path.join(os.getcwd(), "src"))

import scripts.processus  # noqa: E402,F401  (en premier : un seul fil de calcul numérique, L159)

import argparse  # noqa: E402
import copy  # noqa: E402
import gzip  # noqa: E402
import json  # noqa: E402
import pickle  # noqa: E402
import random  # noqa: E402
import statistics  # noqa: E402
import time  # noqa: E402
from collections import Counter  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import match  # noqa: E402

EVERY = 41  # une situation copiée sur 41, environ 80 par match
AWAY_MPS = 1.0  # même seuil que le `L164c1`
DRAWS = 2000


def away_mps(player, point, ball_velocity=None) -> float:
    """Vitesse (m/s) à laquelle `player` s'éloigne de `point` ; avec `ball_velocity`, vitesse d'éloignement réelle."""
    dx, dy = point.x - player.position.x, point.y - player.position.y
    length = max((dx * dx + dy * dy) ** 0.5, 1e-9)
    vx, vy = player.velocity.x, player.velocity.y
    if ball_velocity is not None:
        vx, vy = vx - ball_velocity.x, vy - ball_velocity.y
    return -(vx * dx + vy * dy) / length


def play(i: int) -> dict:
    count, kept, last = Counter(), [], {}
    real = match.designate_chasers

    def designate_chasers(ball, players):
        out = real(ball, players)
        if not out or ball.receiver is not None:
            count["désignations, passe en vol"] += len(out)
            last.clear()
            return out
        for team, name in out.items():
            chaser = next(p for p in players if p.name == name)
            wrong, gap = away_mps(chaser, ball.position) > AWAY_MPS, away_mps(chaser, ball.position, ball.velocity) > AWAY_MPS
            count["désignations"] += 1
            count["contresens"] += wrong
            count["écart"] += gap
            if last.get(team) != name:  # un joueur prend la course : première désignation ou relais
                count["prises"] += 1
                count["prises à contresens"] += wrong
                count["relais"] += team in last
            last[team] = name
            if count["désignations"] % EVERY == 0:
                kept.append({"famille": "chasseur", "t": 0.0, "ballon": ball.position, "vitesse du ballon": ball.velocity,
                             "joueurs": [copy.copy(p) for p in players if p.team == team and p.poste != "GK"],
                             "point": ball.position, "titulaire": ball.chasers.get(team), "retenu": name})
        return out
    match.designate_chasers = designate_chasers
    try:
        clubs = load_clubs(CLUBS_PATH, "Ligue 1")
        random.seed(AUDIT_SEED + i)
        trace = match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=90.0)
    finally:
        match.designate_chasers = real
    return {"match": i, "empreinte": fingerprint(trace), "compte": dict(count), "décisions": kept}


SHARES = (("à contresens (C2)", "contresens", "désignations"), ("nouveau chasseur à contresens", "prises à contresens", "prises"),
          ("s'éloigne vraiment du ballon", "écart", "désignations"), ("relais par désignation", "relais", "désignations"))


def paired(label: str, cells: list[tuple], rng) -> tuple[float, float]:
    """(écart, demi-intervalle) entre deux parts, matchs rééchantillonnés par paires ; imprime la ligne."""
    def gap(picked):
        a, n, b, m = (sum(c[k] for c in picked) for k in range(4))
        return a / n, b / m
    base, now = gap(cells)
    draws = sorted(y - x for x, y in (gap(rng.choices(cells, k=len(cells))) for _ in range(DRAWS)))
    low, high = draws[round(0.025 * (DRAWS - 1))], draws[round(0.975 * (DRAWS - 1))]
    print(f"  {label:32s} {100 * base:5.2f} % -> {100 * now:5.2f} %  écart {100 * (now - base):+.2f} points "
          f"[{100 * low:+.2f} ; {100 * high:+.2f}]  ({100 * (now / base - 1):+.0f} %)")
    return now - base, (high - low) / 2.0



BANDS = ((0.0, 1.0), (1.0, 2.0), (2.0, 5.0), (5.0, 1e9))  # distance du chasseur au ballon, en m (information)


def by_distance(games) -> None:
    """Information : part à contresens selon la distance au ballon, sur les situations copiées."""
    for low, high in BANDS:
        wrong = n = 0
        for d in (d for m in games.values() for d in m["décisions"]):
            chaser = next(p for p in d["joueurs"] if p.name == d["retenu"])
            distance = chaser.position.distance_to(d["point"])
            if low < distance <= high:
                n, wrong = n + 1, wrong + (away_mps(chaser, d["point"]) > AWAY_MPS)
        print(f"    {low:.0f} à {high:.0f} m : {wrong} sur {n} ({100 * wrong / n:.1f} %)")


def read(paths: list[str]) -> None:
    series = []
    for path in paths:
        with gzip.open(path, "rb") as f:
            series.append({m["match"]: m for m in pickle.load(f)})
    rng, before = random.Random(20260923), series[0]
    total = sum((Counter(m["compte"]) for m in before.values()), Counter())
    n = len(before)
    print(f"base : {n} matchs ; désignations par match {(total['désignations'] + total['désignations, passe en vol']) / n:.0f}, dont "
          f"passe en vol {100 * total['désignations, passe en vol'] / (total['désignations'] + total['désignations, passe en vol']):.1f} % ; "
          f"ballon libre {total['désignations'] / n:.0f}, prises {total['prises'] / n:.1f}, relais {total['relais'] / n:.1f}")
    for games in (g for g in series if all("décisions" in m for m in g.values())):  # absentes des séries du `L164d`
        print("à contresens selon la distance au ballon (situations copiées)")
        by_distance(games)
    if len(series) > 1:
        after = series[1]
        games = sorted(set(before) & set(after))
        print(f"moteur avant -> après ({len(games)} matchs)")
        for label, k, m in SHARES:
            paired(label, [(before[g]["compte"].get(k, 0), before[g]["compte"].get(m, 0), after[g]["compte"].get(k, 0),
                            after[g]["compte"].get(m, 0)) for g in games], rng)
        for key in ("désignations", "prises", "relais"):
            x, y = ([s[g]["compte"].get(key, 0) for g in games] for s in (before, after))
            mean, gaps = statistics.mean(x), [b - a for a, b in zip(x, y)]
            half = 1.96 * statistics.stdev(gaps) / len(games) ** 0.5
            band = max(0.05 * mean, half)
            gap = statistics.mean(gaps)
            print(f"  {key:14s} par match {mean:7.1f} -> {statistics.mean(y):7.1f}  ({100 * gap / mean:+.1f} % ± {100 * half / mean:.1f}), "
                  f"bande ± {100 * band / mean:.1f} % : {'HORS' if abs(gap) > band else 'dans la bande'}")
        return
    sys.path.insert(0, HERE)
    import l164c_instrument as ins
    from l164c1_analyse import decide

    def counts(decisions, law):
        names = [d["retenu"] if law is None else decide(d, law)[0] for d in decisions]
        chosen = [next(p for p in d["joueurs"] if p.name == name) for d, name in zip(decisions, names)]
        return sum(away_mps(p, d["point"]) > AWAY_MPS for p, d in zip(chosen, decisions)), len(decisions)
    print("prévision sur les mêmes situations, moteur d'avant -> loi B")
    gap, _ = paired(SHARES[0][0], [(*counts(m["décisions"], None), *counts(m["décisions"], ins.law_brake_s))
                                   for m in before.values() if m["décisions"]], rng)
    # puissance : deux séries dont les matchs divergent, donc écarts de part indépendants d'un match à l'autre
    for label, k, m in SHARES[:2]:
        shares = [g["compte"].get(k, 0) / g["compte"][m] for g in before.values()]
        se = statistics.stdev(shares) * (2.0 / n) ** 0.5
        power = [100 * (1.0 - statistics.NormalDist().cdf(1.96 - abs(gap) * part / se)) for part in (1.0, 0.75, 0.5)]
        print(f"puissance, {label} ({100 * total[k] / total[m]:.2f} %) : effet prévu {power[0]:.0f} %, aux trois quarts "
              f"{power[1]:.0f} %, à la moitié {power[2]:.0f} %")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("jouer", "lire"))
    parser.add_argument("arguments", nargs="+")
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--processus", type=int, default=18)
    parser.add_argument("--sortie")
    parser.add_argument("--empreintes")
    args = parser.parse_args()
    if args.mode == "lire":
        read(args.arguments)
        return 0
    games, started = range(args.debut, args.debut + int(args.arguments[0])), time.time()
    with ProcessPoolExecutor(min(args.processus, len(games))) as pool:
        results = list(pool.map(play, games))
    with gzip.open(args.sortie, "wb") as f:
        pickle.dump(results, f)
    print(f"{len(results)} matchs en {time.time() - started:.0f} s, moteur {os.getcwd()}")
    if args.empreintes:
        with open(args.empreintes, encoding="utf-8") as f:
            data = json.load(f)
        known = {m["match"]: m["empreinte"] for m in (data["matchs"] if isinstance(data, dict) else data)}
        same = [known.get(r["match"]) == r["empreinte"] for r in results]
        print(f"empreintes égales à la référence : {sum(same)} sur {len(same)}")
        return 0 if all(same) else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
