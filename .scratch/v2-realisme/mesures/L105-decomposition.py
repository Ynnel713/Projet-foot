r"""L105 : décomposition du délai de bascule à la perte (hors moteur, lecture seule, moteur courant).

Sur chaque perte dans le jeu (mêmes pertes que `scripts.sonde_bloc` : le porteur change d'équipe, hors remise en jeu),
pour chaque joueur de l'équipe qui perd à plus de 5 m de sa place (transition défensive) : au premier relevé (chaque
pas de jeu) où il a pris un rôle défensif (sa perception de la perte), on note
- sa vitesse vers sa place (négative : il court dans l'autre sens, l'élan à renverser) ;
- la vitesse visée vers sa place : allure demandée × vitesse atteignable × cos(direction de sa cible, direction de sa place) ;
- son rôle et son action ;
puis l'instant de son premier pas vers sa place (plus de 2 m/s vers elle, définition de la sonde du bloc).
Classe (ordre fixé avant la série) : cible ailleurs (cos < 0,5) ; allure basse (vitesse visée vers la place < 2 m/s) ;
élan (vitesse vers la place < - 1 m/s) ; autre. Rend, par classe : part des joueurs, délai médian rôle -> premier pas,
part jamais en 6 s ; et la dispersion dans l'équipe sans chaque classe.

Usage (PC, racine du dépôt) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L105-decomposition.py 100 19 sortie.json"""

from __future__ import annotations

import json
import os
import random
import statistics
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.getcwd())

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED  # noqa: E402
from scripts.sonde_bloc import LOSS_WINDOW_S, MOVE_TOWARD_MPS, Probe  # noqa: E402
from v2engine import bloc as bloc_module  # noqa: E402
from v2engine import match  # noqa: E402
from v2engine.cerveau import _OFFENSIVE_ROLES  # noqa: E402
from v2engine.movement import reachable_speed_mps  # noqa: E402
from v2engine.situation import TRANSITION_DEFENSIVE  # noqa: E402


def classify(row: dict) -> str:
    if row["cos"] < 0.5:
        return "cible ailleurs"
    if row["visée"] < MOVE_TOWARD_MPS:
        return "allure basse"
    if row["vers"] < -1.0:
        return "élan"
    return "autre"


class Decomp(Probe):
    def __init__(self) -> None:
        super().__init__()
        self.target: dict = {}
        self.rows: list[dict] = []
        self.snap: dict = {}  # (t de la perte, joueur) -> relevé à la prise de rôle

    def think(self, real):
        probe = self

        def wrapped(player, *args, **kwargs):
            intention = real(player, *args, **kwargs)
            probe.intent[player.name] = (intention.role, intention.action, round(intention.intensity, 3),
                                         intention.situation)
            probe.target[player.name] = intention.target
            return intention
        return wrapped

    def _follow_losses(self, now_s, field, ball, holder) -> None:
        for loss in self.open_losses:
            dt = now_s - loss["t"]
            if dt > LOSS_WINDOW_S + 1e-9:
                continue
            for p in field:
                if p.team != loss["équipe"] or p.name not in loss["loin"] or (loss["t"], p.name) in self.snap:
                    continue
                role, action, intensity, _ = self.intent.get(p.name, ("", "", 0.0, None))
                if role in _OFFENSIVE_ROLES:
                    continue
                place = self._place(p, ball, now_s, TRANSITION_DEFENSIVE)
                to = place - p.position
                n = to.length()
                if n < 1e-6:
                    continue
                ux, uy = to.x / n, to.y / n
                tgt = self.target.get(p.name, p.position) - p.position
                tn = tgt.length()
                cos = (tgt.x * ux + tgt.y * uy) / tn if tn > 1e-6 else 0.0
                self.snap[(loss["t"], p.name)] = {
                    "dt": round(dt, 2), "poste": p.poste, "rôle": role, "action": action,
                    "vers": round(p.velocity.x * ux + p.velocity.y * uy, 2), "cos": round(cos, 2),
                    "visée": round(intensity * reachable_speed_mps(p) * max(cos, 0.0), 2), "dist": round(n, 1)}
        before = {id(x) for x in self.open_losses}
        super()._follow_losses(now_s, field, ball, holder)
        for loss in self.losses[-5:]:
            if id(loss) in before and not loss.get("_vu"):
                loss["_vu"] = True
                firsts = []
                for name in loss["loin"]:
                    s = self.snap.pop((loss["t"], name), None)
                    if s is None:
                        continue
                    step = loss["pas vers sa place"].get(name)
                    s["pas"] = step
                    s["classe"] = classify(s)
                    self.rows.append(s)
                    if step is not None:
                        firsts.append((step, s["classe"]))
                if len(firsts) >= 2 and loss.get("durée", 0) >= 3.0:
                    self.rows.append({"dispersion": [[t, c] for t, c in firsts]})


def play(i: int) -> list:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Decomp()
    real_think, real_update = match.think, bloc_module.Bloc.update
    match.think = probe.think(real_think)
    bloc_module.Bloc.update = probe.bloc_update(real_update)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        match.simulate_match(home, away, duration_minutes=90.0, observer=probe)
    finally:
        match.think, bloc_module.Bloc.update = real_think, real_update
    return probe.rows


def report(rows: list) -> None:
    players = [r for r in rows if "classe" in r]
    disp = [r["dispersion"] for r in rows if "dispersion" in r]
    total = len(players)
    print(f"joueurs à plus de 5 m de leur place à la perte, rôle défensif pris : {total}")
    by = defaultdict(list)
    for r in players:
        by[r["classe"]].append(r)
    for c, v in sorted(by.items(), key=lambda kv: -len(kv[1])):
        steps = [r["pas"] - r["dt"] for r in v if r["pas"] is not None]
        never = sum(r["pas"] is None for r in v)
        print(f"  {c} : {len(v) / total:.0%} ; rôle -> premier pas médian {statistics.median(steps):.2f} s "
              f"(quartiles {statistics.quantiles(steps, n=4)[0]:.2f} / {statistics.quantiles(steps, n=4)[2]:.2f}) ; "
              f"jamais en 6 s {never / len(v):.0%} ; vitesse vers la place {statistics.median(r['vers'] for r in v):.2f} m/s, "
              f"visée vers elle {statistics.median(r['visée'] for r in v):.2f} m/s ; "
              f"actions : {', '.join(f'{k} {n / len(v):.0%}' for k, n in Counter(r['action'] for r in v).most_common(3))}")
    print(f"prise de rôle défensif après la perte : médiane {statistics.median(r['dt'] for r in players):.2f} s")
    full = [max(t for t, _ in d) - min(t for t, _ in d) for d in disp]
    print(f"dispersion dans l'équipe (dernier moins premier pas) : médiane {statistics.median(full):.2f} s (n = {len(full)})")
    for c in by:
        kept = [[t for t, k in d if k != c] for d in disp]
        vals = [max(k) - min(k) for k in kept if len(k) >= 2]
        print(f"  sans « {c} » : médiane {statistics.median(vals):.2f} s (n = {len(vals)})")
    last = Counter(max(d, key=lambda x: x[0])[1] for d in disp)
    print("classe du dernier à faire son premier pas : " + ", ".join(f"{k} {v / len(disp):.0%}" for k, v in last.most_common()))


def main() -> None:
    n, workers, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    with ProcessPoolExecutor(workers) as pool:
        rows = [r for part in pool.map(play, range(n)) for r in part]
    with open(out, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False)
    print(f"moteur lu dans {os.getcwd()}, {n} matchs (graines 0 à {n - 1})")
    report(rows)


if __name__ == "__main__":
    main()
