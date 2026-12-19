r"""Sonde du `L172` (sonde de rôle « couvreur du presseur », D-36, DEC-138), moteur inchangé : lecture seule, aucun
tirage ajouté. Qui est dans l'ellipse de couverture du presseur (`scripts.v2_indicators.in_cover_zone`), avec quel rôle,
par moitié du porteur, pressing d'équipe actif ou non, et situation de l'équipe qui défend.

Enveloppes : `DefensiveRoles.update` (relevé juste après la mise à jour des rôles, au premier pas de chaque seconde) et
`DefensiveRoles._counter_press` (instant de la perte, pour le délai de réaction des suiveurs, comme au `L08d`).
Définitions et règle de décision : ticket `L172`, section « Lancement » (déclarées avant la série).

Usage (PC) :
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l172_sonde_couvreur.py 100 --processus 18 --json f.json
  analyse seule : ... l172_sonde_couvreur.py --analyse f.json [--empreintes L171-sonde-100.json]"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")))
sys.path.insert(1, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "src")))

import scripts.processus  # noqa: E402,F401  (en premier : un seul fil de calcul numérique, L159)

import argparse  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import random  # noqa: E402
import time  # noqa: E402
from collections import defaultdict  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from scripts.v2_indicators import PRESS_RADIUS_M, in_cover_zone  # noqa: E402
from v2engine import defense as defense_module  # noqa: E402
from v2engine import match  # noqa: E402
from v2engine.anticipation import reaction_delay_s  # noqa: E402
from v2engine.cerveau import CHASE_RADIUS_M  # noqa: E402
from v2engine.condition import effective_rating  # noqa: E402
from v2engine.defense import COMPENSATION, COUVERTURE, MARQUAGE, PRESSEUR, ZONE_SURFACE, own_goal  # noqa: E402
from v2engine.geometry import PITCH_LENGTH_M, Vec2  # noqa: E402
from v2engine.movement import time_to_reach_s  # noqa: E402
from v2engine.possession import pass_travel_s  # noqa: E402

ATTRS = ("Positioning", "Anticipation", "Teamwork", "Work Rate", "Pace", "Acceleration")
ATTITRE = "attitré"
SUIVEUR_OK, SUIVEUR_KO = "suiveur, receveur atteignable", "suiveur, receveur hors d'atteinte"
CATEGORIES = (ATTITRE, SUIVEUR_OK, SUIVEUR_KO, "marquage", "presseur désigné", "zone de surface", "lecteur de passe",
              "indiscipliné", "bloc")
ADVERSE, PROPRE = "moitié adverse", "moitié propre"


def _vec() -> list:
    return [0, 0, 0, 0, 0]  # échantillons pressés, couverts, 0, 1, 2 couvreurs ou plus


class Probe:
    def __init__(self) -> None:
        self.second = -1
        self.loss_at: dict[str, float] = {}
        self.samples: dict[str, list] = defaultdict(_vec)
        self.sample_has: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))  # échantillons avec la cat.
        self.coverers: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))  # couvreurs comptés un par un
        self.attrs: dict[str, dict[str, list]] = defaultdict(lambda: defaultdict(lambda: [0.0, 0.0, 0]))

    def counter_press(self, real):
        probe = self

        def wrapped(self, team, players, ball, now_s):
            real(self, team, players, ball, now_s)
            probe.loss_at[team] = now_s
        return wrapped

    def start_team_press(self, real):
        probe = self

        def wrapped(self, team, players, now_s, excluded=frozenset()):
            real(self, team, players, now_s, excluded)
            if probe.loss_at.get(team) != now_s:  # déclencheur (le contre-pressing note sa perte après coup)
                probe.loss_at.pop(team, None)
        return wrapped

    def _category(self, roles, d, holder, ball, by_name, now_s) -> str:
        a = roles.assignments.get(d.name)
        if a is None:
            if d.name in roles.reserved:
                return ATTITRE  # couvreur réservé d'une sortie de central (10b2)
            if d.name in ball.readers:
                return "lecteur de passe"
            if d.position.distance_to(ball.position) < CHASE_RADIUS_M and not roles.resting(d, now_s) \
                    and roles.leaving.get(d.name, (False, 0.0))[0]:
                return "indiscipliné"
            return "bloc"
        if a.role in (COUVERTURE, COMPENSATION):
            return ATTITRE
        if a.role == PRESSEUR:
            return "presseur désigné"
        if a.role == ZONE_SURFACE:
            return "zone de surface"
        if a.role == MARQUAGE and roles.followed.get(d.name) == a.mate and a.mate in by_name:
            receiver = by_name[a.mate]
            delay = 0.0
            if d.team in self.loss_at:
                delay = max(0.0, self.loss_at[d.team] + reaction_delay_s(d) - now_s)
            arrive = time_to_reach_s(d, a.target, delay)
            flight = pass_travel_s(holder.position.distance_to(receiver.position))
            return SUIVEUR_OK if arrive <= flight else SUIVEUR_KO
        return "marquage" if a.role == MARQUAGE else a.role

    def sample(self, roles, players, ball, now_s, situations) -> None:
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        if holder is None:
            return
        team = "away" if holder.team == "home" else "home"
        defenders = [p for p in players if p.team == team and p.poste != "GK"]
        pressers = [d for d in defenders if d.position.distance_to(holder.position) < PRESS_RADIUS_M]
        if not pressers:
            return
        presser = min(pressers, key=lambda d: d.position.distance_to(holder.position))
        goal = own_goal(team)
        own = holder.position.distance_to(Vec2(goal.x, holder.position.y)) <= PITCH_LENGTH_M / 2.0
        half = PROPRE if own else ADVERSE
        active = roles.trigger_until.get(team, 0.0) > now_s
        situation = (situations or {}).get(team, "?")
        key = f"{half} | {'pressing' if active else 'sans pressing'} | {situation}"
        by_name = {p.name: p for p in players}
        covers = [d for d in defenders if d is not presser and in_cover_zone(holder.position, goal, d.position)]
        row = self.samples[key]
        row[0] += 1
        row[1] += bool(covers)
        row[2 + min(2, len(covers))] += 1
        seen = set()
        for d in covers:
            cat = self._category(roles, d, holder, ball, by_name, now_s)
            self.coverers[key][cat] += 1
            seen.add(cat)
            for attr in ATTRS:
                cell = self.attrs[f"{half} | couvreur | {cat}"][attr]
                v = effective_rating(d, attr)
                cell[0] += v
                cell[1] += v * v
                cell[2] += 1
        for cat in seen:
            self.sample_has[key][cat] += 1
        for d in defenders:
            if d is presser:
                continue
            for attr in ATTRS:
                cell = self.attrs[f"{half} | éligible"][attr]
                v = effective_rating(d, attr)
                cell[0] += v
                cell[1] += v * v
                cell[2] += 1

    def update(self, real):
        probe = self

        def wrapped(self, players, ball, bloc, now_s, situations=None, memory=None):
            real(self, players, ball, bloc, now_s, situations, memory)
            second = int(math.floor(now_s + 1e-9))
            if second != probe.second:
                probe.second = second
                probe.sample(self, players, ball, now_s, situations)
        return wrapped


def play(i: int) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    cls = defense_module.DefensiveRoles
    real = (cls.update, cls._counter_press, cls.start_team_press)
    cls.update, cls._counter_press, cls.start_team_press = probe.update(real[0]), probe.counter_press(real[1]), \
        probe.start_team_press(real[2])
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=90.0)
    finally:
        cls.update, cls._counter_press, cls.start_team_press = real
    return {"match": i, "empreinte": fingerprint(trace), "échantillons": dict(probe.samples),
            "avec catégorie": {k: dict(v) for k, v in probe.sample_has.items()},
            "couvreurs": {k: dict(v) for k, v in probe.coverers.items()},
            "attributs": {k: {a: list(c) for a, c in v.items()} for k, v in probe.attrs.items()}}


# --- analyse ---------------------------------------------------------------------------------------------------------

def _cluster(pairs: list[tuple[float, float]]) -> tuple[float, float, float, float]:
    """Ratio regroupé sum(k) / sum(n) et son intervalle à 95 % (variance entre grappes, linéarisation)."""
    pairs = [(k, n) for k, n in pairs]
    K, N = sum(k for k, _ in pairs), sum(n for _, n in pairs)
    g = len(pairs)
    if not N or g < 2:
        return math.nan, math.nan, math.nan, N
    p = K / N
    nbar = N / g
    var = sum((k - p * n) ** 2 for k, n in pairs) / (g * (g - 1) * nbar * nbar)
    half = 1.96 * math.sqrt(var)
    return p, p - half, p + half, N


def _fmt(t) -> str:
    p, lo, hi, n = t
    if math.isnan(p):
        return "—"
    return f"{100 * p:5.1f} % [{100 * lo:5.1f} ; {100 * hi:5.1f}]"


def _keys(results, half, pressing=None):
    keys = set()
    for m in results:
        keys |= set(m["échantillons"])
    out = [k for k in keys if k.startswith(half)]
    if pressing is not None:
        out = [k for k in out if k.split(" | ")[1] == pressing]
    return sorted(out)


def _sample_share(results, keys, cat=None):
    """Part des échantillons couverts (cat None : part couverte des échantillons pressés)."""
    pairs = []
    for m in results:
        if cat is None:
            pairs.append((sum(m["échantillons"].get(k, _vec())[1] for k in keys),
                          sum(m["échantillons"].get(k, _vec())[0] for k in keys)))
        else:
            pairs.append((sum(m["avec catégorie"].get(k, {}).get(cat, 0) for k in keys),
                          sum(m["échantillons"].get(k, _vec())[1] for k in keys)))
    return _cluster(pairs)


def _coverer_share(results, keys, cats):
    pairs = []
    for m in results:
        pairs.append((sum(m["couvreurs"].get(k, {}).get(c, 0) for k in keys for c in cats),
                      sum(sum(m["couvreurs"].get(k, {}).values()) for k in keys)))
    return _cluster(pairs)


def _block(results, label, keys) -> None:
    tot = [sum(m["échantillons"].get(k, _vec())[j] for m in results for k in keys) for j in range(5)]
    print(f"\n== {label} : échantillons pressés {tot[0]}, couverts {_fmt(_sample_share(results, keys))} ; "
          f"0 / 1 / 2+ couvreurs : " + " / ".join(f"{100 * tot[j] / tot[0]:.1f} %" if tot[0] else "—"
                                                     for j in (2, 3, 4)))
    ncov = sum(sum(m["couvreurs"].get(k, {}).values()) for m in results for k in keys)
    print(f"   couvreurs comptés : {ncov}")
    print(f"   {'catégorie':36s} {'part des couvreurs':>28s}   {'échantillons couverts avec':>28s}")
    for cat in CATEGORIES:
        a, b = _coverer_share(results, keys, (cat,)), _sample_share(results, keys, cat)
        if a[0] == 0 and b[0] == 0:
            continue
        print(f"   {cat:36s} {_fmt(a):>28s}   {_fmt(b):>28s}")
    s = _coverer_share(results, keys, (SUIVEUR_OK, SUIVEUR_KO))
    print(f"   {'suiveurs (les deux)':36s} {_fmt(s):>28s}")


def analyse(results: list[dict], prints: str | None = None) -> None:
    print(f"matchs : {len(results)}")
    if prints:
        with open(prints, encoding="utf-8") as f:
            ref = {m["match"]: m["moteur"]["empreinte"] for m in json.load(f)["matchs"]}
        same = sum(1 for m in results if ref.get(m["match"]) == m["empreinte"])
        print(f"empreintes identiques à la référence ({os.path.basename(prints)}) : {same} / {len(results)}")
    for half in (ADVERSE, PROPRE):
        _block(results, f"{half}, toutes strates", _keys(results, half))
        for pressing in ("pressing", "sans pressing"):
            keys = _keys(results, half, pressing)
            _block(results, f"{half}, {pressing}, toutes situations", keys)
            for k in keys:
                _block(results, k, [k])
    print("\n== règle de décision (ticket L172, section « Lancement »)")
    adv = _keys(results, ADVERSE)
    att = _sample_share(results, adv, ATTITRE)
    press = _keys(results, ADVERSE, "pressing")
    s = _coverer_share(results, press, (SUIVEUR_OK, SUIVEUR_KO))
    b = _coverer_share(results, press, ("bloc",))
    print(f"part attitré (échantillons couverts, moitié adverse) : {_fmt(att)} (seuil 10 %)")
    print(f"pendant le pressing, moitié adverse : suiveurs {_fmt(s)} ; bloc {_fmt(b)} ; écart {100 * (s[0] - b[0]):+.1f} points")
    overlap = not (s[1] > b[2] or b[1] > s[2])
    ambiguous = abs(s[0] - b[0]) < 0.10 or overlap
    if att[0] >= 0.10:
        verdict = "D-36 requalifiée (part attitré >= 10 %)"
    elif ambiguous:
        verdict = "ambigu : sonde étendue aux graines 100 à 199, sans conclure"
    elif s[0] > b[0]:
        verdict = "D-36 confirmée : L173 activable à L142"
    else:
        verdict = "D-36 requalifiée (bloc majoritaire)"
    print(f"verdict : {verdict}")
    print("\n== attributs (note effective, moyenne ± écart type ; n)")
    keys = set()
    for m in results:
        keys |= set(m["attributs"])
    for key in sorted(keys):
        cells = {}
        for attr in ATTRS:
            s1 = sum(m["attributs"].get(key, {}).get(attr, [0, 0, 0])[0] for m in results)
            s2 = sum(m["attributs"].get(key, {}).get(attr, [0, 0, 0])[1] for m in results)
            n = sum(m["attributs"].get(key, {}).get(attr, [0, 0, 0])[2] for m in results)
            mean = s1 / n if n else math.nan
            sd = math.sqrt(max(0.0, s2 / n - mean * mean)) if n else math.nan
            cells[attr] = (mean, sd, n)
        n = next(iter(cells.values()))[2]
        print(f"   {key} (n = {n}) : " + " ; ".join(f"{a} {m:.1f} ± {sd:.1f}" for a, (m, sd, _) in cells.items()))


def main(argv: list[str]) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=10)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--json")
    parser.add_argument("--analyse")
    parser.add_argument("--empreintes")
    args = parser.parse_args(argv)
    if args.analyse:
        with open(args.analyse, encoding="utf-8") as f:
            analyse(json.load(f)["matchs"], args.empreintes)
        return
    started = time.perf_counter()
    indices = list(range(args.debut, args.debut + args.matchs))
    workers = max(1, min(args.processus, args.matchs))
    if workers == 1:
        results = [play(i) for i in indices]
    else:
        with ProcessPoolExecutor(workers) as pool:
            results = list(pool.map(play, indices))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump({"matchs": results}, f, ensure_ascii=False)
    analyse(results, args.empreintes)
    print(f"durée : {(time.perf_counter() - started) / 60.0:.1f} min")


if __name__ == "__main__":
    main(sys.argv[1:])
