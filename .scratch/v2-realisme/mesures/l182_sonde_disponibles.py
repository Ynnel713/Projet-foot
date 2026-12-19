r"""Sonde du `L182` (couverture du presseur dans le pressing haut, D-36, DEC-158, DEC-159), moteur inchangé : lecture
seule, aucun tirage ajouté. Étend la sonde du `L173` (`l173_sonde_couvreur.py`, elle-même sur celle du `L172`) : à chaque
échantillon pressé **non couvert**, porteur dans la moitié adverse, pressing d'équipe actif, relève pour chaque défenseur
de champ autre que le presseur :
- sa catégorie (`L172`) ;
- son temps d'arrivée au point de couverture du moteur P (`defense.arrival_time_s` vers `_goal_side(porteur, but,
  COVER_DEPTH_M)`, 6 m derrière le porteur côté but), son délai de réaction (`anticipation.reaction_delay_s`) et son
  temps d'arrivée au premier point de l'ellipse de couverture sur la droite qui le mène à P (ligne de sensibilité) ;
- s'il marque un receveur proche (rôle `MARQUAGE` sur un adversaire de champ à `FOLLOW_M` ou moins du porteur) ;
et, par échantillon, l'échéance T = temps d'arrivée du porteur en P (règle de comblement d'un trou,
`defense.py`, `deadline = arrival_time_s(attacker, place)`, DEC Fred niveau 1 du L182), et le vol de la passe du porteur
vers son coéquipier de champ le plus proche à `FOLLOW_M` ou moins (`possession.pass_travel_s`, sensibilité).
Définitions et règle de décision : ticket `L182`, section « Lancement » (déclarées avant la série).

Usage (PC) :
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l182_sonde_disponibles.py 100 --processus 18 --json f.json
  analyse seule : ... --analyse f.json [--empreintes L173-sonde2-avant-100.json]"""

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
import time  # noqa: E402
from collections import defaultdict  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

import l08b_sonde_equipes as l08b  # noqa: E402
import l172_sonde_couvreur as l172  # noqa: E402
import l173_sonde_couvreur as l173  # noqa: E402
from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from scripts.v2_indicators import PRESS_RADIUS_M, in_cover_zone  # noqa: E402
from v2engine import defense as defense_module  # noqa: E402
from v2engine import match  # noqa: E402
from v2engine.anticipation import reaction_delay_s  # noqa: E402
from v2engine.defense import COVER_DEPTH_M, FOLLOW_M, MARQUAGE, _goal_side, arrival_time_s, own_goal  # noqa: E402
from v2engine.geometry import PITCH_LENGTH_M, Vec2  # noqa: E402
from v2engine.possession import pass_travel_s  # noqa: E402

# Définitions déclarées avant la série (ticket L182, section « Lancement »)
FIXED_S = (1.0, 1.5, 2.0)  # seuils fixes, lignes de sensibilité sans effet sur la règle
NEVER_AVAILABLE = ("presseur désigné", "zone de surface")  # rôles déjà tenus, jamais comptés disponibles
STRICT, EFFECTIVE = "stricte", "effective"


class Probe(l173.Probe):
    def __init__(self) -> None:
        super().__init__()
        # échantillons non couverts : {"vol": float | None, "d": [[catégorie, marque un receveur proche, t], ...]}
        self.open: list[dict] = []

    def sample(self, roles, players, ball, now_s, situations) -> None:
        super().sample(roles, players, ball, now_s, situations)
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        if holder is None:
            return
        team = "away" if holder.team == "home" else "home"
        if roles.trigger_until.get(team, 0.0) <= now_s:
            return
        goal = own_goal(team)
        if holder.position.distance_to(Vec2(goal.x, holder.position.y)) <= PITCH_LENGTH_M / 2.0:
            return  # moitié propre du défenseur : hors du périmètre
        defenders = [p for p in players if p.team == team and p.poste != "GK"]
        pressers = [d for d in defenders if d.position.distance_to(holder.position) < PRESS_RADIUS_M]
        if not pressers:
            return
        presser = min(pressers, key=lambda d: d.position.distance_to(holder.position))
        if any(d is not presser and in_cover_zone(holder.position, goal, d.position) for d in defenders):
            return  # couvert
        by_name = {p.name: p for p in players}
        near = {p.name for p in players if p.team == holder.team and p.name != holder.name and p.poste != "GK"
                and p.position.distance_to(holder.position) <= FOLLOW_M}
        spot = _goal_side(holder.position, goal, COVER_DEPTH_M)
        rows = []
        for d in defenders:
            if d is presser:
                continue
            a = roles.assignments.get(d.name)
            marks_near = a is not None and a.role == MARQUAGE and a.mate in near
            rows.append([self._category(roles, d, holder, ball, by_name, now_s), marks_near,
                         round(arrival_time_s(d, spot), 3), round(reaction_delay_s(d), 3),
                         round(arrival_time_s(d, _ellipse_entry(holder.position, goal, d.position, spot)), 3)])
        mates = [by_name[n] for n in near]
        flight = pass_travel_s(min(holder.position.distance_to(m.position) for m in mates)) if mates else None
        self.open.append({"T": round(arrival_time_s(holder, spot), 3), "vol": flight, "d": rows})


def _ellipse_entry(holder: Vec2, goal: Vec2, start: Vec2, spot: Vec2) -> Vec2:
    """Premier point de l'ellipse de couverture sur le segment `start` -> `spot` (`spot` y est : 6 m côté but)."""
    if in_cover_zone(holder, goal, start):
        return start
    lo, hi = 0.0, 1.0
    steps = 40
    for k in range(1, steps + 1):  # premier pas dans l'ellipse, puis bissection
        if in_cover_zone(holder, goal, start + (spot - start) * (k / steps)):
            lo, hi = (k - 1) / steps, k / steps
            break
    for _ in range(20):
        mid = (lo + hi) / 2.0
        lo, hi = (lo, mid) if in_cover_zone(holder, goal, start + (spot - start) * mid) else (mid, hi)
    return start + (spot - start) * hi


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
    s = l172._vec()
    for k, row in probe.samples.items():
        if k.startswith(f"{l172.ADVERSE} | pressing"):
            s = [a + b for a, b in zip(s, row)]
    return {"match": i, "empreinte": fingerprint(trace), "pressés": s[0], "couverts": s[1], "non couverts": probe.open}


# --- lecture -------------------------------------------------------------------------------------------------------
# Une ligne de défenseur : [catégorie, marque un receveur proche, temps vers P, délai de réaction, temps vers l'ellipse]

def available(row, definition: str) -> bool:
    cat, marks_near = row[0], row[1]
    if cat in NEVER_AVAILABLE:
        return False
    if not marks_near:
        return True
    return definition == EFFECTIVE and cat == l172.SUIVEUR_KO  # suiveur qui ne tient déjà pas son receveur


def on_time(sample: dict, row, line: str) -> bool:
    """Le défenseur `row` est-il à temps selon la ligne de lecture `line` ?"""
    _, _, t, delay, t_ellipse = row
    if line == "principale":
        return t + delay <= sample["T"]
    if line == "sans délai de réaction":
        return t <= sample["T"]
    if line == "ellipse":
        return t_ellipse + delay <= sample["T"]
    if line == "vol de la passe":
        return sample["vol"] is not None and t + delay <= sample["vol"]
    return t <= float(line.split()[0])  # seuil fixe « 1.5 s » (sans délai, comme écrit à la création du ticket)


LINES = ("principale", "sans délai de réaction", "ellipse", "vol de la passe") + tuple(f"{t} s" for t in FIXED_S)


def first(sample: dict, definition: str, line: str = "principale"):
    """Catégorie du disponible à temps le plus rapide (temps vers P + délai), ou None."""
    rows = [r for r in sample["d"] if available(r, definition) and on_time(sample, r, line)]
    return min(rows, key=lambda r: r[2] + r[3])[0] if rows else None


def share(results, hit) -> tuple[float, float, float, int]:
    """Part regroupée des échantillons non couverts où `hit(sample)` est vrai, intervalle à 95 % par grappes (match)."""
    return l172._cluster([(sum(1 for s in m["non couverts"] if hit(s)), len(m["non couverts"])) for m in results])


def classe(p: float) -> str:
    return "positif" if p >= 0.5 else "négatif" if p < 0.25 else "ambigu"


def analyse(results: list[dict], prints: str | None = None) -> None:
    print(f"matchs : {len(results)}")
    if prints:
        with open(prints, encoding="utf-8") as f:
            data = json.load(f)
        rows = data["matchs"] if isinstance(data, dict) else data
        ref = {m["match"]: m["empreinte"] for m in rows}
        same = sum(1 for m in results if ref.get(m["match"]) == m["empreinte"])
        print(f"empreintes identiques à la référence ({os.path.basename(prints)}) : {same} / {len(results)}")
    pressed, covered = sum(m["pressés"] for m in results), sum(m["couverts"] for m in results)
    n_open = sum(len(m["non couverts"]) for m in results)
    print(f"moitié adverse, pressing : pressés {pressed}, couverts {covered / max(1, pressed):.1%}, non couverts {n_open}")
    ts = sorted(s["T"] for m in results for s in m["non couverts"])
    if ts:
        print("échéance T (porteur en P) : quartiles " + " / ".join(f"{ts[int(x * (len(ts) - 1))]:.2f}"
                                                               for x in (0.25, 0.5, 0.75)) + " s")
    classes = {}
    for definition in (EFFECTIVE, STRICT):
        print(f"\n== définition {definition} : part des échantillons non couverts avec au moins un disponible à temps")
        for line in LINES:
            p = share(results, lambda s, line=line: first(s, definition, line) is not None)
            classes[(definition, line)] = classe(p[0])
            print(f"   {line:28s} {l172._fmt(p)}   ({classe(p[0])})")
        p = share(results, lambda s: not any(available(r, definition) for r in s["d"]))
        print(f"   {'aucun disponible (à tout temps)':28s} {l172._fmt(p)}")
        cats = defaultdict(int)
        for m in results:
            for s in m["non couverts"]:
                c = first(s, definition)
                if c is not None:
                    cats[c] += 1
        hits = sum(cats.values())
        print(f"   catégorie du disponible à temps le plus rapide, ligne principale ({hits} échantillons) :")
        for cat, n in sorted(cats.items(), key=lambda kv: -kv[1]):
            print(f"      {cat:36s} {n / max(1, hits):6.1%}")
    print("\n== rôles exclus des disponibles : échantillons où eux seuls seraient à temps (ligne principale, effective)")
    for cat in NEVER_AVAILABLE:
        p = share(results, lambda s, cat=cat: first(s, EFFECTIVE) is None and any(
            r[0] == cat and on_time(s, r, "principale") for r in s["d"]))
        print(f"   {cat:28s} {l172._fmt(p)}")
    comp = defaultdict(lambda: [0, 0, 0])
    for m in results:
        for s in m["non couverts"]:
            for r in s["d"]:
                comp[r[0]][0] += 1
                comp[r[0]][1] += r[1]
                comp[r[0]][2] += on_time(s, r, "principale")
    print("\n== défenseurs des échantillons non couverts : catégorie, nombre par échantillon, part qui marque un receveur "
          "proche, part à temps (ligne principale)")
    for cat, (n, k, ok) in sorted(comp.items(), key=lambda kv: -kv[1][0]):
        print(f"   {cat:36s} {n / max(1, n_open):5.2f}   {k / max(1, n):6.1%}   {ok / max(1, n):6.1%}")
    def quartiles(values) -> str:
        v = sorted(values)
        return " / ".join(f"{v[int(x * (len(v) - 1))]:.2f}" for x in (0.25, 0.5, 0.75)) if v else "—"

    print("\n== retards (quartiles, s ; ajout de la réserve A2 de l'expert, lecture seule du même JSON)")
    fastest = [(min(r[2] + r[3] for r in s["d"] if r[0] == "bloc"), min(r[2] for r in s["d"] if r[0] == "bloc"), s["T"])
               for m in results for s in m["non couverts"] if any(r[0] == "bloc" for r in s["d"])]
    print(f"   disponible du bloc le plus rapide, temps vers P + délai de réaction : {quartiles(f for f, _, _ in fastest)}")
    print(f"   même joueur, retard sur l'échéance T : {quartiles(f - t for f, _, t in fastest)} ; sans délai de réaction "
          f"(bloc le plus rapide sans délai) : {quartiles(g - t for _, g, t in fastest)}")
    print("   délai de réaction de tous les défenseurs relevés : "
          + quartiles(r[3] for m in results for s in m["non couverts"] for r in s["d"]))
    print("   suiveurs d'un receveur hors d'atteinte, retard sur T (temps vers P + délai - T) : "
          + quartiles(r[2] + r[3] - s["T"] for m in results for s in m["non couverts"] for r in s["d"]
                      if r[0] == l172.SUIVEUR_KO))
    print("\n== règle de décision (ticket L182, section « Lancement ») : définition effective, ligne principale")
    p = share(results, lambda s: first(s, EFFECTIVE) is not None)
    verdict = {"positif": "positif : joueurs disponibles mais mal placés (L175 porte D-36, couverture en garde "
                          "« ne baisse pas »)",
               "négatif": "négatif : effectif saturé (D-36 dette acceptée, avec D-34 et D-38)",
               "ambigu": "ambigu : regroupé avec le palier d'entrée de L175"}[classe(p[0])]
    print(f"part : {l172._fmt(p)} ; verdict : {verdict}")
    other = sorted({f"{d}, {line}" for (d, line), c in classes.items() if c != classe(p[0])})
    print("verdict sensible à la définition : " + ("; ".join(other) if other else "non (toutes les lignes dans la "
                                                                                   "même classe)"))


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
            analyse(json.load(f), args.empreintes)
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
            json.dump(results, f, ensure_ascii=False)
    analyse(results, args.empreintes)
    print(f"durée : {(time.perf_counter() - started) / 60.0:.1f} min")


if __name__ == "__main__":
    main(sys.argv[1:])
