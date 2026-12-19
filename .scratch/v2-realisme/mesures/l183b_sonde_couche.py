r"""Sonde du `L183b`, diagnostic de couche préalable (mesure seule, moteur inchangé : lecture seule, aucun tirage ajouté).
Étend la sonde du `L183` (`l183_sonde_profondeur.py`) : pour chaque joueur du bloc des échantillons non couverts (moitié
adverse, pressing d'équipe actif), relève en plus la dernière décision du cerveau (`cerveau.decide` : rôle, action, cible),
la place de référence (`bloc.reference`) et l'erreur de Positioning en cours (`bloc.error_at`, lecture seule, sans
tirage). Question : quelle couche place le joueur 2,5 m au-dessus de sa référence (ticket `L183b`, « Diagnostic
préalable ») ? Hypothèse et règle : ticket `L183b`, section « Diagnostic de couche », écrites avant la série.

Usage (PC) :
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l183b_sonde_couche.py 100 --processus 18 --json f.json
  analyse seule : ... --analyse f.json [--empreintes L183-sonde-100.json]"""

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
import random  # noqa: E402
import time  # noqa: E402
from collections import Counter  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

import l08b_sonde_equipes as l08b  # noqa: E402
import l172_sonde_couvreur as l172  # noqa: E402
import l183_sonde_profondeur as l183  # noqa: E402
from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from scripts.v2_indicators import PRESS_RADIUS_M  # noqa: E402
from v2engine import cerveau  # noqa: E402
from v2engine import defense as defense_module  # noqa: E402
from v2engine import match  # noqa: E402
from v2engine.defense import COVER_DEPTH_M, _goal_side, own_goal  # noqa: E402
from v2engine.situation import DEFENSE_PLACEE  # noqa: E402

# lois de place du bloc dans le cerveau : la cible est `bloc.replacement` / `bloc.target` / `bloc.reference`
PLACE_ROLES = {cerveau.REPLACEMENT, cerveau.REPLI, cerveau.GARDE, cerveau.TENIR}


class Probe(l183.Probe):
    def __init__(self) -> None:
        super().__init__()
        self.intentions: dict = {}  # nom -> (rôle, action, cible x, cible y), dernière décision du cerveau
        self.layers: list[dict] = []  # par échantillon non couvert : {"T", "P", "u", "d": [ligne par joueur du bloc]}

    def decide(self, real):
        probe = self

        def wrapped(player, role, *args, **kwargs):
            intention = real(player, role, *args, **kwargs)
            probe.intentions[player.name] = (intention.role, intention.action, intention.target.x, intention.target.y)
            return intention
        return wrapped

    def sample(self, roles, players, ball, now_s, situations) -> None:
        before = len(self.blocs)
        super().sample(roles, players, ball, now_s, situations)
        if len(self.blocs) == before:
            return
        holder = next(p for p in players if p.name == ball.holder)
        team = "away" if holder.team == "home" else "home"
        defenders = [p for p in players if p.team == team and p.poste != "GK"]
        presser = min((d for d in defenders if d.position.distance_to(holder.position) < PRESS_RADIUS_M),
                      key=lambda d: d.position.distance_to(holder.position))
        by_name = {p.name: p for p in players}
        situation = (situations or {}).get(team, DEFENSE_PLACEE)
        rows = []
        for d in defenders:  # même ordre et même filtre que la sonde du L183 : ligne k <-> ligne k
            if d is presser or self._category(roles, d, holder, ball, by_name, now_s) != "bloc":
                continue
            ref = self.bloc.reference(d, holder.position, situation, now_s)
            err = self.bloc.error_at(d, now_s)
            it = self.intentions.get(d.name)
            rows.append([it[0] if it else None, it[1] if it else None,
                         round(it[2], 3) if it else None, round(it[3], 3) if it else None,
                         round(ref.x, 3), round(ref.y, 3),
                         round(err.x, 3) if err else 0.0, round(err.y, 3) if err else 0.0, situation])
        last = self.blocs[-1]
        self.layers.append({"d": rows})
        assert len(rows) == len(last["d"])


def play(i: int) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe, teams = Probe(), l08b.Probe()
    cls = defense_module.DefensiveRoles
    real = (cls.update, cls._counter_press, cls.start_team_press)
    real_decide = cerveau.decide
    cls.update, cls._counter_press, cls.start_team_press = probe.update(real[0]), probe.counter_press(real[1]), \
        probe.start_team_press(real[2])
    cerveau.decide = probe.decide(real_decide)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=90.0, observer=teams.observer)
    finally:
        cls.update, cls._counter_press, cls.start_team_press = real
        cerveau.decide = real_decide
    return {"match": i, "empreinte": fingerprint(trace), "blocs": probe.blocs, "couches": probe.layers}


# --- lecture --------------------------------------------------------------------------------------------------------
# ligne L183 : [A, délai, A(X_p), A(X_l), A(X_x), A(X_y), X.x, X.y, réf.x, réf.y]
# ligne couche : [rôle, action, cible.x, cible.y, réf.x, réf.y, err.x, err.y, situation]

def _u(s, ax, ay) -> float:
    ux, uy = s["u"]
    return ax * ux + ay * uy  # > 0 : vers le but défendu


def _pairs(results, every: bool):
    """Par match : [(échantillon L183, ligne L183, ligne couche)] ; le plus rapide en retard, ou tous les joueurs du bloc."""
    out = []
    for m in results:
        g = []
        for s, c in zip(m["blocs"], m["couches"]):
            if not s["d"]:
                continue
            idx = range(len(s["d"])) if every else \
                [min(range(len(s["d"])), key=lambda k: s["d"][k][0] + s["d"][k][1])]
            for k in idx:
                r = s["d"][k]
                if every or l183._r(s, r) > 0.0:
                    g.append((s, r, c["d"][k]))
        out.append(g)
    return out


def _share(groups, pred):
    return l172._cluster([(sum(1.0 for t in g if pred(*t)), float(len(g))) for g in groups])


def _gaps(s, r, c):
    """Décomposition sur u (> 0 : vers le but) de la position du joueur X par rapport à sa référence :
    (réf - X) = (réf - cible) + (cible - X) ; (cible - réf) = erreur de Positioning + autre couche."""
    rx, ry, ex, ey = c[4], c[5], c[6], c[7]
    ref_x = _u(s, rx - r[6], ry - r[7])
    if c[2] is None:
        return ref_x, None, None, None
    tgt_ref = _u(s, c[2] - rx, c[3] - ry)
    err = _u(s, ex, ey)
    return ref_x, tgt_ref, err, _u(s, c[2] - r[6], c[3] - r[7])


def _report(groups, label: str) -> None:
    n = sum(len(g) for g in groups)
    print(f"\n== {label} : {n} lignes")
    roles = Counter((c[0], c[1]) for g in groups for _, _, c in g)
    for (role, action), k in roles.most_common(10):
        print(f"   {role} / {action} : {k / n:.1%}")
    place = _share(groups, lambda s, r, c: c[0] in PLACE_ROLES)
    print(f"   part qui suit une loi de place du bloc ({', '.join(sorted(PLACE_ROLES))}) : {l172._fmt(place)}")
    sits = Counter(c[8] for g in groups for _, _, c in g)
    print(f"   situations : {', '.join(f'{k} {v / n:.1%}' for k, v in sits.most_common())}")
    rows = [_gaps(s, r, c) for g in groups for s, r, c in g]
    print(f"   (réf - X).u, joueur au-dessus de sa référence si > 0 : {l183._quart(a for a, *_ in rows)} m")
    known = [t for t in rows if t[1] is not None]
    print(f"   (cible - réf).u (< 0 : cible au-dessus de la référence, côté porteur) : {l183._quart(b for _, b, _, _ in known)} m")
    print(f"      dont erreur de Positioning err.u : {l183._quart(e for _, _, e, _ in known)} m ; "
          f"reste, autre couche (cible - réf - err).u : {l183._quart(b - e for _, b, e, _ in known)} m")
    print(f"   (cible - X).u, chemin restant vers sa cible (> 0 : il descend) : {l183._quart(t for *_, t in known)} m")
    up = _share(groups, lambda s, r, c: c[2] is not None and _gaps(s, r, c)[1] - _gaps(s, r, c)[2] < -1.0)
    print(f"   part des lignes dont la cible, hors erreur, est plus d'1 m au-dessus de la référence : {l172._fmt(up)}")
    for grp in ("place", "autre"):
        sub = [_gaps(s, r, c) for g in groups for s, r, c in g if (c[0] in PLACE_ROLES) == (grp == "place")]
        if sub:
            print(f"   [{grp}] {len(sub)} : (réf - X).u {l183._quart(a for a, *_ in sub)} m")


def analyse(results: list[dict], prints: str | None = None) -> None:
    print(f"matchs : {len(results)}")
    if prints:
        with open(prints, encoding="utf-8") as f:
            data = json.load(f)
        rows = data["matchs"] if isinstance(data, dict) else data
        ref = {m["match"]: m["empreinte"] for m in rows}
        same = sum(1 for m in results if ref.get(m["match"]) == m["empreinte"])
        print(f"empreintes identiques à la référence ({os.path.basename(prints)}) : {same} / {len(results)}")
    _report(_pairs(results, False), "ligne principale : disponible du bloc le plus rapide en retard (même sélection que L183)")
    _report(_pairs(results, True), "sélection témoin : tous les joueurs du bloc des mêmes échantillons")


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
