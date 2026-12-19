r"""Sonde du `L173` (couvreur du presseur pendant le pressing d'équipe, D-36 option B, DEC-154, DEC-156) : lecture
seule, aucun tirage ajouté. Reprend la sonde du `L172` (catégories des couvreurs dans l'ellipse, échantillon au premier
pas de chaque seconde) et la sonde du `L08b` (PPDA, récupérations dans le tiers adverse), et ajoute :
- K5, stabilité du rôle : changements de titulaire du rôle `COUVERTURE` pour le même porteur (porteur tenu, deux pas
  consécutifs avec un couvreur), par minute de pressing d'équipe, par moitié du porteur ;
- K6, receveurs proches marqués : à l'échantillon, pendant le pressing d'équipe, part des adversaires de champ à
  `FOLLOW_M` ou moins du porteur qui ont un marqueur (`MARQUAGE`), par moitié du porteur.
Définitions et critères : ticket `L173`, section « Lancement » (déclarés avant la série).

Usage (PC) :
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l173_sonde_couvreur.py 100 --processus 18 --json f.json
  analyse : ... --analyse f.json ; comparaison appariée : ... --comparer avant.json apres.json"""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
sys.path.insert(1, os.path.abspath(os.path.join(HERE, "..", "..", "..", "src")))
sys.path.insert(2, HERE)

import scripts.processus  # noqa: E402,F401  (en premier : un seul fil de calcul numérique, L159)

import argparse  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import random  # noqa: E402
import statistics  # noqa: E402
import time  # noqa: E402
from collections import defaultdict  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

import l08b_sonde_equipes as l08b  # noqa: E402
import l172_sonde_couvreur as l172  # noqa: E402
from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import defense as defense_module  # noqa: E402
from v2engine import match  # noqa: E402
from v2engine.defense import COUVERTURE, FOLLOW_M, MARQUAGE, own_goal  # noqa: E402
from v2engine.geometry import PITCH_LENGTH_M, Vec2  # noqa: E402

Z = 1.96


class Probe(l172.Probe):
    def __init__(self) -> None:
        super().__init__()
        self.prev: dict[tuple[int, str], tuple[str, str]] = {}  # (objet, équipe) -> (porteur, couvreur) au pas d'avant
        self.k5 = defaultdict(float)  # « moitié | changements » et « moitié | minutes »
        self.k6 = defaultdict(int)  # « moitié | receveurs », « moitié | marqués »
        # M1 (Fred, niveau 1, après la série 0 à 99) : passes lancées pendant le pressing d'équipe vers un receveur à
        # FOLLOW_M ou moins du porteur ; issue = prochain porteur (coéquipier : réussie, sinon perdue)
        self.m1 = defaultdict(int)  # « moitié | lancées », « moitié | réussies »
        self.last_holder = None  # porteur (joueur) au pas précédent
        self.pending: tuple[str, str] | None = None  # (moitié, équipe du passeur) de la passe en attente d'issue
        # temps dans le rôle COUVERTURE par poste, pendant le pressing d'équipe (s)
        self.posts = defaultdict(float)  # « moitié | poste »

    def passes(self, roles, players, ball, now_s) -> None:
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        if holder is not None and self.pending is not None:
            half, team = self.pending
            self.m1[f"{half} | réussies"] += holder.team == team
            self.pending = None
        previous, self.last_holder = self.last_holder, holder
        if holder is not None or previous is None or ball.receiver is None or ball.last_pass_team != previous.team:
            return
        receiver = next((p for p in players if p.name == ball.receiver), None)
        defending = "away" if previous.team == "home" else "home"
        if receiver is None or roles.trigger_until.get(defending, 0.0) <= now_s \
                or receiver.position.distance_to(previous.position) > FOLLOW_M:
            return
        goal = own_goal(defending)
        half = l172.PROPRE if previous.position.distance_to(Vec2(goal.x, previous.position.y)) <= PITCH_LENGTH_M / 2.0 \
            else l172.ADVERSE
        self.m1[f"{half} | lancées"] += 1
        self.pending = (half, previous.team)

    def tick(self, roles, players, ball, now_s) -> None:
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        if holder is None:
            return
        team = "away" if holder.team == "home" else "home"
        goal = own_goal(team)
        half = l172.PROPRE if holder.position.distance_to(Vec2(goal.x, holder.position.y)) <= PITCH_LENGTH_M / 2.0 \
            else l172.ADVERSE
        key = (id(roles), team)
        cover = next((n for n, a in roles.assignments.items() if a.role == COUVERTURE and a.mate == holder.name), None)
        if roles.trigger_until.get(team, 0.0) > now_s:
            self.k5[f"{half} | minutes"] += 0.1 / 60.0
            if cover is not None:
                poste = next((p.poste for p in players if p.name == cover), "?")
                self.posts[f"{half} | {poste}"] += 0.1
            before = self.prev.get(key)
            if cover is not None and before is not None and before[0] == holder.name and before[1] != cover:
                self.k5[f"{half} | changements"] += 1
        self.prev[key] = (holder.name, cover) if cover is not None else None

    def receivers(self, roles, players, ball, now_s) -> None:
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        if holder is None:
            return
        team = "away" if holder.team == "home" else "home"
        if roles.trigger_until.get(team, 0.0) <= now_s:
            return
        goal = own_goal(team)
        half = l172.PROPRE if holder.position.distance_to(Vec2(goal.x, holder.position.y)) <= PITCH_LENGTH_M / 2.0 \
            else l172.ADVERSE
        marked = {a.mate for a in roles.assignments.values() if a.role == MARQUAGE}
        for p in players:
            if p.team == holder.team and p.name != holder.name and p.poste != "GK" \
                    and p.position.distance_to(holder.position) <= FOLLOW_M:
                self.k6[f"{half} | receveurs"] += 1
                self.k6[f"{half} | marqués"] += p.name in marked

    def update(self, real):
        probe = self

        def wrapped(self, players, ball, bloc, now_s, situations=None, memory=None):
            real(self, players, ball, bloc, now_s, situations, memory)
            probe.passes(self, players, ball, now_s)
            probe.tick(self, players, ball, now_s)
            second = int(math.floor(now_s + 1e-9))
            if second != probe.second:
                probe.second = second
                probe.sample(self, players, ball, now_s, situations)
                probe.receivers(self, players, ball, now_s)
        return wrapped


def play(i: int) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe, teams = Probe(), l08b.Probe()
    cls = defense_module.DefensiveRoles
    real = (cls.update, cls._counter_press, cls.start_team_press)
    cls.update, cls._counter_press, cls.start_team_press = probe.update(real[0]), probe.counter_press(real[1]), \
        probe.start_team_press(real[2])
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=90.0, observer=teams.observer)
    finally:
        cls.update, cls._counter_press, cls.start_team_press = real
    teams.close(trace)
    c = {k: teams.c["home"][k] + teams.c["away"][k] for k in ("passes adverses zone", "actions défensives zone",
                                                             "récupérations tiers adverse")}
    return {"match": i, "empreinte": fingerprint(trace), "échantillons": dict(probe.samples),
            "couvreurs": {k: dict(v) for k, v in probe.coverers.items()},
            "avec": {k: dict(v) for k, v in probe.sample_has.items()},
            "k5": dict(probe.k5), "k6": dict(probe.k6), "m1": dict(probe.m1), "postes": dict(probe.posts), "équipes": c}


# --- lecture -------------------------------------------------------------------------------------------------------

def _sum(rows: dict, half: str, pressing: str | None) -> list[int]:
    out = [0] * 5
    for key, row in rows.items():
        h, p, _ = key.split(" | ")
        if h == half and (pressing is None or p == pressing):
            out = [a + b for a, b in zip(out, row)]
    return out


def per_match(m: dict) -> dict[str, float | None]:
    """Valeurs par match (lignes des critères)."""
    out: dict[str, float | None] = {}
    for half in (l172.ADVERSE, l172.PROPRE):
        s = _sum(m["échantillons"], half, "pressing")
        out[f"K1 couverture, {half}, pressing"] = s[1] / s[0] if s[0] else None
        out[f"K1 échantillons pressés, {half}, pressing"] = float(s[0])
        covered = sum(v[l172.ATTITRE] for k, v in m["avec"].items()
                      if k.startswith(f"{half} | pressing") and l172.ATTITRE in v)
        out[f"K1 attitré présent (échantillons couverts), {half}, pressing"] = covered / s[1] if s[1] else None
        minutes = m["k5"].get(f"{half} | minutes", 0.0)
        out[f"K5 changements de couvreur par minute de pressing, {half}"] = \
            m["k5"].get(f"{half} | changements", 0.0) / minutes if minutes else None
        out[f"K1 minutes de pressing, {half}"] = minutes
        rec = m["k6"].get(f"{half} | receveurs", 0)
        out[f"K6 receveurs proches marqués, {half}, pressing"] = m["k6"].get(f"{half} | marqués", 0) / rec if rec else None
        launched = m.get("m1", {}).get(f"{half} | lancées", 0)
        out[f"M1 passes vers un receveur proche pendant le pressing, réussies (part), {half}"] = \
            m["m1"].get(f"{half} | réussies", 0) / launched if launched else None
        out[f"M1 passes vers un receveur proche pendant le pressing, lancées, {half}"] = float(launched) \
            if "m1" in m else None
        for poste in ("MDC", "DC", "MC"):
            out[f"M3 secondes dans le rôle de couvreur pendant le pressing, {poste}, {half}"] = \
                m.get("postes", {}).get(f"{half} | {poste}", 0.0) if "postes" in m else None
        cats = defaultdict(int)
        for k, v in m["couvreurs"].items():
            if k.startswith(f"{half} | pressing"):
                for cat, n in v.items():
                    cats[cat] += n
        total = sum(cats.values())
        for cat in ("presseur désigné", "indiscipliné", l172.SUIVEUR_OK, l172.SUIVEUR_KO, "bloc", l172.ATTITRE):
            out[f"K7 part des couvreurs : {cat}, {half}, pressing"] = cats[cat] / total if total else None
    t = m["équipes"]
    out["K6 PPDA (deux équipes)"] = t["passes adverses zone"] / t["actions défensives zone"] \
        if t["actions défensives zone"] else None
    out["K6 récupérations dans le tiers adverse"] = float(t["récupérations tiers adverse"])
    return out


def _pooled(results: list[dict]) -> None:
    for half in (l172.ADVERSE, l172.PROPRE):
        s = [0] * 5
        for m in results:
            s = [a + b for a, b in zip(s, _sum(m["échantillons"], half, "pressing"))]
        changes = sum(m["k5"].get(f"{half} | changements", 0.0) for m in results)
        minutes = sum(m["k5"].get(f"{half} | minutes", 0.0) for m in results)
        rec = sum(m["k6"].get(f"{half} | receveurs", 0) for m in results)
        mk = sum(m["k6"].get(f"{half} | marqués", 0) for m in results)
        print(f"== {half}, pressing : pressés {s[0]}, couverts {s[1] / max(1, s[0]):.1%} ; changements de couvreur "
              f"{changes:.0f} sur {minutes:.1f} min ({changes / max(minutes, 1e-9):.3f} par min) ; receveurs proches "
              f"marqués {mk / max(1, rec):.1%} ({rec})")


def analyse(results: list[dict]) -> None:
    print(f"matchs : {len(results)}")
    _pooled(results)
    rows = defaultdict(list)
    for m in results:
        for k, v in per_match(m).items():
            if v is not None:
                rows[k].append(v)
    for k in sorted(rows):
        v = rows[k]
        print(f"{k} : {statistics.fmean(v):.4g} (n = {len(v)})")


def compare(before: list[dict], after: list[dict]) -> None:
    b, a = {m["match"]: per_match(m) for m in before}, {m["match"]: per_match(m) for m in after}
    seeds = sorted(set(b) & set(a))
    print(f"comparaison appariée par graine : {len(seeds)} matchs")
    for k in sorted(next(iter(b.values()))):
        pairs = [(b[s][k], a[s][k]) for s in seeds if b[s][k] is not None and a[s][k] is not None]
        if len(pairs) < 10:
            continue
        d = [y - x for x, y in pairs]
        mean, ref = statistics.fmean(d), statistics.fmean(x for x, _ in pairs)
        half = Z * statistics.stdev(d) / math.sqrt(len(d))
        rel = f" ({mean / ref:+.1%}, bande ± {max(0.05, half / abs(ref)):.1%})" if ref else ""
        print(f"{k}\n  avant {ref:.4g} ; après {statistics.fmean(y for _, y in pairs):.4g} ; écart {mean:+.4g} "
              f"[{mean - half:+.4g} ; {mean + half:+.4g}]{rel} ; n = {len(d)}")


def main(argv: list[str]) -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("matchs", type=int, nargs="?", default=0)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--json")
    parser.add_argument("--analyse")
    parser.add_argument("--comparer", nargs=2)
    args = parser.parse_args(argv)
    if args.comparer:
        load = [json.load(open(p, encoding="utf-8")) for p in args.comparer]
        compare(load[0], load[1])
        return
    if args.analyse:
        analyse(json.load(open(args.analyse, encoding="utf-8")))
        return
    start = time.time()
    seeds = range(args.debut, args.debut + args.matchs)
    with ProcessPoolExecutor(max_workers=args.processus) as pool:
        results = list(pool.map(play, seeds))
    print(f"durée : {(time.time() - start) / 60:.1f} min")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False)
    analyse(results)


if __name__ == "__main__":
    main(sys.argv[1:])
