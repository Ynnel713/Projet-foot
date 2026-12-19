r"""Sonde du lot `L44`, partie `v2-realisme/11m` : qui percute qui dans les contacts francs entre coéquipiers ?
Lecture seule : enveloppes de `match._step_player` (pour lire les intentions et les rôles défensifs du tick) et de
`match.contact_share` (appelée au chevauchement, avant sa correction) ; résultat du moteur rendu tel quel.

Définitions (déclarées avant la série, ticket `L44`, section « Partie 11m : diagnostic ») :
- contact franc entre coéquipiers : chevauchement de deux joueurs de la même équipe dont la vitesse de rapprochement
  le long de la normale dépasse `CONTACT_MIN_CLOSING_MPS` (indicateur des 11a à 11k) ;
- percuteur : celui des deux dont la vitesse vers l'autre (composante le long de la normale) est la plus grande ;
  percuté : l'autre ; « percuté immobile » : sa vitesse vers le percuteur est sous 0,5 m/s en valeur absolue et sa
  vitesse totale sous 1 m/s ;
- cible dans le couloir (piste a) : le percuté est à moins de 1 m du segment qui va du percuteur à sa cible, et la
  cible du percuteur est à moins de 3 m du percuté (il court vers une place que l'autre occupe) ;
- vitesse du percuteur : moins de 3 m/s, 3 à 5,5 m/s, plus de 5,5 m/s (piste c : horizon trop court à haute vitesse) ;
- rôle : rôle de l'intention du tick ; « suiveur » pour un partenaire qui marque un receveur pendant un pressing
  d'équipe (`DefensiveRoles.followed`) ; phase : l'équipe a le ballon ou non ;
- « près de sa cible » : à moins de 2 m de la cible de son intention ; cibles à moins de 1 m l'une de l'autre.

Usage (PC) :
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l44_sonde_contacts.py 20 --processus 18 --json f.json"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")))
sys.path.insert(1, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "src")))

import scripts.processus  # noqa: E402,F401  (en premier : un seul fil de calcul numérique, L159)

import argparse  # noqa: E402
import json  # noqa: E402
import random  # noqa: E402
import time  # noqa: E402
from collections import Counter  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from v2engine import match  # noqa: E402
from v2engine.duel import CONTACT_MIN_CLOSING_MPS  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED  # noqa: E402

HIGH_MPS = 5.5


def _segment_distance(p, a, b) -> float:
    ab = b - a
    length2 = ab.x * ab.x + ab.y * ab.y
    if length2 <= 0.0:
        return p.distance_to(a)
    t = max(0.0, min(1.0, ((p.x - a.x) * ab.x + (p.y - a.y) * ab.y) / length2))
    return p.distance_to(a + ab * t)


class Probe:
    def __init__(self) -> None:
        self.c = Counter()
        self.intentions: dict = {}
        self.defense = None
        self.holder_team: str | None = None

    def step_player(self, real):
        probe = self

        def wrapped(player, ball, *args, **kwargs):
            if len(args) > 4 and args[4] is not None:
                probe.intentions = args[4]
            if len(args) > 7 and args[7] is not None:
                probe.defense = args[7]
            holder = ball.holder
            probe.holder_team = None
            if holder and args[2]:
                probe.holder_team = next((p.team for p in args[2] if p.name == holder), None)
            return real(player, ball, *args, **kwargs)
        return wrapped

    def _role(self, p) -> str:
        followed = getattr(self.defense, "followed", {}) or {}
        if p.name in followed:
            return "suiveur"
        intention = self.intentions.get(p.name)
        return intention.role if intention is not None else "inconnu"

    def contact_share(self, real):
        probe = self

        def wrapped(a, b, *args, **kwargs):
            share = real(a, b, *args, **kwargs)
            probe.record(a, b)
            return share
        return wrapped

    def record(self, a, b) -> None:
        if a.team != b.team:
            return
        delta = b.position - a.position
        if delta.length() <= 0.0:
            return
        n = delta.normalized()
        va, vb = a.velocity.x * n.x + a.velocity.y * n.y, -(b.velocity.x * n.x + b.velocity.y * n.y)
        if va + vb <= CONTACT_MIN_CLOSING_MPS:
            return
        hitter, hit = (a, b) if va >= vb else (b, a)
        v_hit = min(va, vb)
        c = self.c
        c["contacts"] += 1
        c["phase : " + ("avec ballon" if self.holder_team == a.team else "sans ballon")] += 1
        speed = hitter.velocity.length()
        c["vitesse du percuteur : " + ("< 3 m/s" if speed < 3.0 else "3-5,5 m/s" if speed <= HIGH_MPS else "> 5,5 m/s")] += 1
        still = abs(v_hit) < 0.5 and hit.velocity.length() < 1.0
        c["percuté immobile"] += still
        ia, ib = self.intentions.get(hitter.name), self.intentions.get(hit.name)
        if ia is not None:
            lane = _segment_distance(hit.position, hitter.position, ia.target) < 1.0
            c["cible dans le couloir (piste a)"] += lane and ia.target.distance_to(hit.position) < 3.0
            c["percuté dans le couloir du percuteur"] += lane
            c["percuteur près de sa cible (< 2 m)"] += hitter.position.distance_to(ia.target) < 2.0
            c["cible du percuteur mobile"] += ia.target_velocity.length() > 0.0
        if ib is not None:
            c["percuté près de sa cible (< 2 m)"] += hit.position.distance_to(ib.target) < 2.0
        if ia is not None and ib is not None:
            c["cibles à moins de 1 m"] += ia.target.distance_to(ib.target) < 1.0
        rh, rt = self._role(hitter), self._role(hit)
        c[f"rôle du percuteur : {rh}"] += 1
        c[f"paire (percuteur > percuté) : {rh} > {rt}"] += 1
        c["un suiveur du pressing en jeu"] += "suiveur" in (rh, rt)
        c["un presseur en jeu"] += "presseur" in (rh, rt)


def play(i: int) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    real = (match._step_player, match.contact_share)
    match._step_player, match.contact_share = probe.step_player(real[0]), probe.contact_share(real[1])
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        match.simulate_match(home, away, duration_minutes=90.0)
    finally:
        match._step_player, match.contact_share = real
    return {"match": i, "relevé": dict(probe.c)}


def analyse(results: list[dict]) -> None:
    total = Counter()
    for m in results:
        total.update(m["relevé"])
    n, contacts = len(results), total["contacts"]
    print(f"matchs : {n} ; contacts francs entre coéquipiers : {contacts} ({contacts / n:.1f} par match)")
    for key in sorted(k for k in total if k != "contacts" and not k.startswith(("paire", "rôle"))):
        print(f"   {key} : {total[key]} ({100.0 * total[key] / contacts:.1f} %)")
    print("-- rôle du percuteur")
    for key, v in sorted(((k, v) for k, v in total.items() if k.startswith("rôle")), key=lambda kv: -kv[1]):
        print(f"   {key[len('rôle du percuteur : '):]} : {v} ({100.0 * v / contacts:.1f} %)")
    print("-- paires (percuteur > percuté), 15 premières")
    for key, v in sorted(((k, v) for k, v in total.items() if k.startswith("paire")), key=lambda kv: -kv[1])[:15]:
        print(f"   {key[len('paire (percuteur > percuté) : '):]} : {v} ({100.0 * v / contacts:.1f} %)")


def main(argv: list[str]) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--json")
    args = parser.parse_args(argv)
    started = time.perf_counter()
    indices = list(range(args.debut, args.debut + args.matchs))
    workers = max(1, min(args.processus, args.matchs))
    if workers == 1:
        results = [play(i) for i in indices]
    else:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(play, indices))
    print(f"durée : {(time.perf_counter() - started) / 60:.1f} min")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump({"matchs": results}, f, ensure_ascii=False)
    analyse(results)


if __name__ == "__main__":
    main(sys.argv[1:])
