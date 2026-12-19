r"""Sonde du `L183`, étape 1 (bloc trop loin derrière le pressing d'équipe, D-36, DEC-161, DEC-163), moteur inchangé :
lecture seule, aucun tirage ajouté. Étend la sonde du `L182` (`l182_sonde_disponibles.py`) : à chaque échantillon pressé
non couvert, porteur dans la moitié adverse, pressing d'équipe actif, relève en plus, pour chaque joueur du bloc, les
temps d'arrivée au point de couverture P depuis des positions fictives (même joueur, même vitesse, mêmes attributs,
même énergie) où seule la profondeur, ou seule la largeur, de son écart à P reste à couvrir, puis depuis P lui-même ;
et l'écart de sa position à sa place de référence dans le bloc (`bloc.reference`, ligne rapportée).
Axe u : unitaire porteur -> but défendu ; écart e = P - X ; e_prof = (e.u) u, e_larg = e - e_prof.
Définitions et règle de décision : ticket `L183`, section « Lancement » (déclarées avant la série).

Usage (PC) :
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l183_sonde_profondeur.py 100 --processus 18 --json f.json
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
import dataclasses  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import random  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

import l08b_sonde_equipes as l08b  # noqa: E402
import l172_sonde_couvreur as l172  # noqa: E402
import l182_sonde_disponibles as l182  # noqa: E402
from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from scripts.v2_indicators import PRESS_RADIUS_M  # noqa: E402
from v2engine import defense as defense_module  # noqa: E402
from v2engine import match  # noqa: E402
from v2engine.anticipation import reaction_delay_s  # noqa: E402
from v2engine.defense import COVER_DEPTH_M, _goal_side, arrival_time_s, own_goal  # noqa: E402
from v2engine.geometry import Vec2  # noqa: E402
from v2engine.situation import DEFENSE_PLACEE  # noqa: E402


def _at(player, position: Vec2):
    """Copie fictive de `player` à `position` (même vitesse, mêmes attributs, même énergie) ; l'original est intact."""
    return dataclasses.replace(player, position=position)


class Probe(l182.Probe):
    def __init__(self) -> None:
        super().__init__()
        self.bloc = None
        # échantillons non couverts, bloc seulement :
        # {"T": float, "d": [[t(X), délai, t(X_p), t(X_l), t(P), e_prof signé, e_larg, réf_prof signé, réf_larg], ...]}
        self.blocs: list[dict] = []

    def update(self, real):
        probe = self

        def keep(self_, players, ball, bloc, now_s, situations=None, memory=None):
            probe.bloc = bloc
            return real(self_, players, ball, bloc, now_s, situations, memory)
        return super().update(keep)

    def sample(self, roles, players, ball, now_s, situations) -> None:
        before = len(self.open)
        super().sample(roles, players, ball, now_s, situations)
        if len(self.open) == before:
            return  # pas un échantillon non couvert du périmètre
        holder = next(p for p in players if p.name == ball.holder)
        team = "away" if holder.team == "home" else "home"
        goal = own_goal(team)
        defenders = [p for p in players if p.team == team and p.poste != "GK"]
        presser = min((d for d in defenders if d.position.distance_to(holder.position) < PRESS_RADIUS_M),
                      key=lambda d: d.position.distance_to(holder.position))
        by_name = {p.name: p for p in players}
        spot = _goal_side(holder.position, goal, COVER_DEPTH_M)
        u = (goal - holder.position).normalized()
        situation = (situations or {}).get(team, DEFENSE_PLACEE)
        rows = []
        for d in defenders:
            if d is presser or self._category(roles, d, holder, ball, by_name, now_s) != "bloc":
                continue
            x = d.position
            e = spot - x
            e_prof = u * (e.x * u.x + e.y * u.y)
            e_larg = e - e_prof
            ref = self.bloc.reference(d, holder.position, situation, now_s) if self.bloc is not None else None
            # positions fictives : X_p = X + e_larg (seule la profondeur reste), X_l = X + e_prof (seule la largeur
            # reste) ; ligne (e), axes du terrain : X_x = (X.x, P.y) (seule la longueur reste), X_y = (P.x, X.y)
            rows.append([round(arrival_time_s(d, spot), 4), round(reaction_delay_s(d), 4),
                         round(arrival_time_s(_at(d, x + e_larg), spot), 4),
                         round(arrival_time_s(_at(d, x + e_prof), spot), 4),
                         round(arrival_time_s(_at(d, Vec2(x.x, spot.y)), spot), 4),
                         round(arrival_time_s(_at(d, Vec2(spot.x, x.y)), spot), 4),
                         round(x.x, 3), round(x.y, 3),
                         round(ref.x, 3) if ref else None, round(ref.y, 3) if ref else None])
        self.blocs.append({"T": self.open[-1]["T"], "P": [round(spot.x, 3), round(spot.y, 3)],
                           "u": [round(u.x, 5), round(u.y, 5)], "d": rows})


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
    return {"match": i, "empreinte": fingerprint(trace), "pressés": s[0], "couverts": s[1], "blocs": probe.blocs}


# --- lecture (définitions de Fred, niveau 1, ticket L183, section « Lancement ») -------------------------------------
# Une ligne du bloc : [A = t(X->P), délai, A(X_p), A(X_l), A(X_x), A(X_y), X.x, X.y, réf.x, réf.y]

def _r(s: dict, row) -> float:
    return row[0] + row[1] - s["T"]


def _fastest(s: dict):
    return min(s["d"], key=lambda r: r[0] + r[1]) if s["d"] else None


def _shapley(a: float, only_first: float, only_second: float) -> tuple[float, float]:
    """Parts exactes (Shapley, deux facteurs) de `a` = A(X) ; A(P) = 0 (distance nulle, `time_to_reach_s`).
    `only_first` : temps quand seul le premier facteur reste à couvrir ; `only_second` : seul le second."""
    first = 0.5 * ((a - only_second) + only_first)
    return first, a - first


def _along(s: dict, row) -> float:
    """e.u, e = P - X : < 0, le joueur est côté but de P (« trop bas ») ; > 0, côté porteur (« dépassé »)."""
    (px, py), (ux, uy) = s["P"], s["u"]
    return (px - row[6]) * ux + (py - row[7]) * uy


def _late(results, every: bool = False):
    """Par match : [(échantillon, ligne)] des joueurs du bloc en retard (R > 0) ; le plus rapide seul, ou tous."""
    out = []
    for m in results:
        rows = []
        for s in m["blocs"]:
            cand = [r for r in s["d"] if _r(s, r) > 0.0] if every else [r for r in [_fastest(s)] if r and _r(s, r) > 0.0]
            rows += [(s, r) for r in cand]
        out.append(rows)
    return out


def _ratio(groups, num, den):
    return l172._cluster([(sum(num(s, r) for s, r in g), sum(den(s, r) for s, r in g)) for g in groups])


def _quart(values) -> str:
    v = sorted(values)
    return " / ".join(f"{v[int(x * (len(v) - 1))]:.2f}" for x in (0.25, 0.5, 0.75)) if v else "—"


def _side(p, lo, hi) -> str:
    return "au-dessus de 1/2" if lo > 0.5 else "sous 1/2" if hi < 0.5 else "à cheval sur 1/2"


def _class(p) -> str:
    """Classe de dominance (sans le sens) : profondeur, largeur ou mixte."""
    if p[0] >= 2 / 3 and p[1] > 0.5:
        return "profondeur"
    if p[0] <= 1 / 3 and p[2] < 0.5:
        return "largeur"
    return "mixte"


def analyse(results: list[dict], prints: str | None = None) -> None:
    print(f"matchs : {len(results)}")
    if prints:
        with open(prints, encoding="utf-8") as f:
            data = json.load(f)
        rows = data["matchs"] if isinstance(data, dict) else data
        ref = {m["match"]: m["empreinte"] for m in rows}
        same = sum(1 for m in results if ref.get(m["match"]) == m["empreinte"])
        print(f"empreintes identiques à la référence ({os.path.basename(prints)}) : {same} / {len(results)}")
    n_open = sum(len(m["blocs"]) for m in results)
    with_bloc = sum(1 for m in results for s in m["blocs"] if s["d"])
    groups = _late(results)
    n_late = sum(len(g) for g in groups)
    print(f"moitié adverse, pressing : non couverts {n_open}, avec un joueur du bloc {with_bloc} ; bloc le plus rapide "
          f"en retard (R > 0) {n_late}, à temps exclus {with_bloc - n_late}")

    print("\n== contrôles de la sonde (critère d'arrêt de Fred)")
    worst = 0.0
    for g in groups:
        for s, r in g:
            sp, sl = _shapley(r[0], r[2], r[3])
            worst = max(worst, abs(sp + sl - r[0]))
    print(f"   max |S_prof + S_larg - A| : {worst:.2e} s")
    allr = [_r(s, _fastest(s)) for m in results for s in m["blocs"] if s["d"]]
    print(f"   R du bloc le plus rapide, tous échantillons avec bloc : {_quart(allr)} s (L182 : 1,12 / 1,53 / 1,97)")
    print(f"   même joueur sans délai (A - T) : {_quart(_fastest(s)[0] - s['T'] for m in results for s in m['blocs'] if s['d'])}"
          f" s (L182 : 0,57 / 0,97 / 1,40, plus rapide sans délai, pas forcément le même joueur)")

    def s_prof(s, r):
        return _shapley(r[0], r[2], r[3])[0]

    print("\n== ligne principale : disponible du bloc le plus rapide en retard")
    rho = _ratio(groups, lambda s, r: min(_r(s, r), r[0]), lambda s, r: _r(s, r))
    pi = _ratio(groups, s_prof, lambda s, r: r[0])
    sigma = _ratio(groups, lambda s, r: s_prof(s, r) if _along(s, r) < 0.0 else 0.0, s_prof)
    print(f"   rho, part du retard résorbable par la position : {l172._fmt(rho)}  ({_side(*rho[:3])})")
    share_delay = _ratio(groups, lambda s, r: 1.0 if r[1] > s["T"] else 0.0, lambda s, r: 1.0)
    print(f"   part des échantillons où délai > T : {l172._fmt(share_delay)}")
    print(f"   pi, part du temps de course due à la profondeur : {l172._fmt(pi)}  ({_side(*pi[:3])})")
    print(f"   sigma, part de S_prof « trop bas » (joueur côté but de P) : {l172._fmt(sigma)}  ({_side(*sigma[:3])})")
    low = _ratio(groups, lambda s, r: 1.0 if _along(s, r) < 0.0 else 0.0, lambda s, r: 1.0)
    print(f"   part des échantillons « trop bas » : {l172._fmt(low)}")
    print(f"   quartiles : A {_quart(r[0] for g in groups for _, r in g)} s ; S_prof "
          f"{_quart(s_prof(s, r) for g in groups for s, r in g)} s ; S_larg "
          f"{_quart(r[0] - s_prof(s, r) for g in groups for s, r in g)} s ; e.u {_quart(_along(s, r) for g in groups for s, r in g)} m")

    print("\n== lignes de sensibilité (sans effet sur la règle, sauf (e) : désaccord => mixte)")
    every = _late(results, every=True)
    pa = _ratio(every, s_prof, lambda s, r: r[0])
    print(f"   (a) tous les joueurs du bloc en retard ({sum(len(g) for g in every)}) : pi {l172._fmt(pa)} ({_class(pa)})")
    print("   (b) R sans délai de réaction : pi identique par construction ; rho = 1 par construction (R - A = -T < 0)")

    def geo(s, r, part):
        a = _along(s, r)
        (px, py) = s["P"]
        e2 = (px - r[6]) ** 2 + (py - r[7]) ** 2
        return a * a if part else e2
    pc = _ratio(groups, lambda s, r: geo(s, r, True), lambda s, r: geo(s, r, False))
    print(f"   (c) géométrique, somme |e_prof|^2 / somme |e|^2 : {l172._fmt(pc)} ({_class(pc)})")
    pd = _ratio(groups, lambda s, r: _r(s, r) * s_prof(s, r) / r[0] if r[0] > 0 else 0.0, lambda s, r: _r(s, r))
    print(f"   (d) pondérée par le retard : {l172._fmt(pd)} ({_class(pd)})")
    pe = _ratio(groups, lambda s, r: _shapley(r[0], r[4], r[5])[0], lambda s, r: r[0])
    print(f"   (e) axes du terrain, part de la longueur (x) : {l172._fmt(pe)} ({_class(pe)})")

    print("\n== écart à la place de référence du bloc (ligne rapportée ; même joueur)")
    refd = [(s, r) for g in groups for s, r in g if r[8] is not None]
    if refd:
        def proj(s, ax, ay):
            ux, uy = s["u"]
            return ax * ux + ay * uy
        x_ref = [proj(s, r[8] - r[6], r[9] - r[7]) for s, r in refd]  # > 0 : sa référence est côté but de lui (joueur au-dessus de sa référence)
        p_ref = [proj(s, s["P"][0] - r[8], s["P"][1] - r[9]) for s, r in refd]  # < 0 : P est côté porteur de la réf.
        dist_xr = [math.hypot(r[8] - r[6], r[9] - r[7]) for s, r in refd]
        dist_pr = [math.hypot(s["P"][0] - r[8], s["P"][1] - r[9]) for s, r in refd]
        print(f"   {len(refd)} échantillons ; distance joueur -> référence {_quart(dist_xr)} m ; référence -> P {_quart(dist_pr)} m")
        print(f"   sur u (axe porteur -> but, > 0 vers le but) : (réf - X).u {_quart(x_ref)} m ; "
              f"(P - réf).u {_quart(p_ref)} m")
        lows = [(a, b) for a, b, (s, r) in zip(x_ref, p_ref, refd) if _along(s, r) < 0.0]
        if lows:
            tot = sum(-(a + b) for a, b in lows)
            print(f"   échantillons « trop bas » ({len(lows)}) : part de l'écart en profondeur portée par la référence "
                  f"(P - réf) {sum(-b for _, b in lows) / tot:.1%}, par le retard du joueur sur sa référence "
                  f"(réf - X) {sum(-a for a, _ in lows) / tot:.1%}")
    else:
        print("   non relevé")

    print("\n== règle de décision (ticket L183, section « Lancement »), dans l'ordre")
    if rho[2] < 0.5:
        verdict = "issue 4 : retard non expliqué par la position (D-36 reformulée, retour au propriétaire)"
    else:
        cls = _class(pi)
        if cls == "profondeur" and _class(pe) != "profondeur":
            verdict = "mixte : la ligne (e) diverge de la ligne principale (retour au propriétaire)"
        elif cls == "largeur" and _class(pe) != "largeur":
            verdict = "mixte : la ligne (e) diverge de la ligne principale (retour au propriétaire)"
        elif cls == "profondeur":
            if sigma[1] > 0.5:
                verdict = "profondeur dominante, sens « trop bas » : étape 2 = hauteur du bloc pendant le pressing"
            elif sigma[2] < 0.5:
                verdict = "profondeur dominante, sens « dépassé » : course de repli, pas de correctif désigné (propriétaire)"
            else:
                verdict = "profondeur dominante, sens ambigu : retour au propriétaire"
        elif cls == "largeur":
            verdict = "largeur dominante : étape 2 = coulissement côté ballon pendant le pressing"
        else:
            verdict = "mixte : étape 2 = référence du bloc sur ses deux composantes, ou propriétaire sur avis de Fred"
    print(f"verdict : {verdict}")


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
