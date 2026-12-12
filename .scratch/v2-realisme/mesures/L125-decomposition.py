"""L125 (diagnostic, mesure seule, moteur inchangé) : coulissement latéral, retard des joueurs sur leur place.

Reprend les fenêtres de coulissement de `scripts.sonde_suivi_place` (forme sans ballon, ballon déplacé en largeur d'au
moins 5 m en 2 s ou 8 m en 5 s ; suivi = déplacement latéral / déplacement du ballon, signé) et, pour chaque joueur de
champ de l'équipe qui défend, décompose l'écart de suivi place - joueur en :
- part « cible » = suivi de la place - suivi de sa cible (la cible n'est pas sa place : erreur de Positioning, ligne de
  passe, garde derrière le ballon, ou autre rôle) ;
- part « poursuite » = suivi de sa cible - suivi du joueur (loi d'allure du L119, montée en vitesse, vitesse atteinte).
Classes, fixées avant la série (ticket L125, Comments) :
- rôle : part des relevés de la fenêtre au rôle `replacement` (1 = toute la fenêtre) ; rôle dominant ;
- loi d'allure : en replacement, écart à la cible sous sa tolérance de Teamwork au début de la fenêtre (part
  d'allure < 1) ;
- exécution : vitesse réelle contre allure demandée (vitesse atteignable × intensité), moyennes de la fenêtre.
Effet : compacité autour du ballon (4 défenseurs les plus proches, définition du banc) et couverture du presseur en fin
de fenêtre, par tiers de retard moyen de l'équipe dans la fenêtre (association, pas causalité).

Usage (PC) :
  .venv\\Scripts\\python.exe .scratch\\v2-realisme\\mesures\\L125-decomposition.py 100 --processus 19 --json f.json
  .venv\\Scripts\\python.exe .scratch\\v2-realisme\\mesures\\L125-decomposition.py --analyse f.json
"""
from __future__ import annotations

import argparse
import json
import math
import random
import statistics
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from scripts import sonde_suivi_place as base  # noqa: E402
from scripts.v2_indicators import local_compactness, pressing_cover  # noqa: E402
from v2engine import bloc as bloc_module  # noqa: E402
from v2engine import match  # noqa: E402
from v2engine.bloc import teamwork_tolerance_m  # noqa: E402
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2  # noqa: E402
from v2engine.condition import effective_rating  # noqa: E402
from v2engine.movement import decel_max_mps2, direction_speed_factor, reachable_speed_mps  # noqa: E402
from v2engine.situation import DEFENSE_PLACEE  # noqa: E402


class Probe(base.Probe):
    def __init__(self) -> None:
        super().__init__()
        self.rows: list[tuple] = []
        self.wins: list[tuple] = []  # (fenêtre, durée, compacité, couverture (1/0/None))
        self.snaps2: list[tuple] = []  # (instant, équipe, ballon y, {joueur: infos})

    def _snap(self, now_s, field, ball) -> None:
        super()._snap(now_s, field, ball)
        if self.holder_team is None:
            self.snaps2 = []
            return
        defending = "away" if self.holder_team == "home" else "home"
        info = {}
        for p in field:
            if p.team != defending:
                continue
            role, action, intensity, situation = self.intent.get(p.name, ("", "", 0.0, None))
            place = self.bloc.reference(p, ball.position, DEFENSE_PLACEE, now_s)
            target = self.targets.get(p.name) or place
            asked_v = reachable_speed_mps(p) * intensity
            dist_t = p.position.distance_to(target)
            braking = int(dist_t < asked_v * asked_v / (2.0 * decel_max_mps2(effective_rating(p, "Agility"))) + 0.5)
            info[p.name] = (p.position.y, place.y, target.y, role, dist_t,
                            teamwork_tolerance_m(p), p.velocity.length(), asked_v, p.poste, braking,
                            direction_speed_factor(p.facing, target - p.position))
        self.snaps2 = [s for s in self.snaps2 if s[1] == defending and now_s - s[0] <= 5.0 + 1e-9]
        self.snaps2.append((now_s, defending, ball.position.y, info))
        for window, minimum in base.WINDOWS:
            old = next((s for s in self.snaps2 if abs(now_s - s[0] - window) < 1e-6), None)
            if old is None or abs(ball.position.y - old[2]) < minimum:
                continue
            sign = 1.0 if ball.position.y > old[2] else -1.0
            moved = abs(ball.position.y - old[2])
            inside = [s for s in self.snaps2 if old[0] - 1e-9 <= s[0] <= now_s + 1e-9]
            wid = len(self.wins)
            defenders = [p for p in field if p.team == defending]
            holder = next((p for p in field if p.name == ball.holder), None)
            cover = None
            if holder is not None and holder.team != defending:
                goal = Vec2(0.0 if defending == "home" else PITCH_LENGTH_M, PITCH_WIDTH_M / 2.0)
                c = pressing_cover(holder, defenders, goal)
                cover = None if c is None else int(c)
            self.wins.append((wid, window, round(local_compactness(ball.position, defenders), 2), cover))
            for name, now_i in info.items():
                if name not in old[3]:
                    continue
                o = old[3][name]
                seq = [s[3][name] for s in inside if name in s[3]]
                roles = Counter(x[3] for x in seq)
                repl = roles.get("replacement", 0) / max(1, len(seq))
                speed = statistics.fmean(x[6] for x in seq)
                asked = statistics.fmean(x[7] for x in seq)
                self.rows.append((wid, window, round(sign * (now_i[0] - o[0]) / moved, 3),
                                  round(sign * (now_i[1] - o[1]) / moved, 3), round(sign * (now_i[2] - o[2]) / moved, 3),
                                  round(repl, 2), roles.most_common(1)[0][0], int(o[4] < o[5]), round(speed, 2),
                                  round(asked, 2), now_i[8], round(moved, 2),
                                  round(statistics.fmean(x[4] for x in seq), 2),
                                  round(statistics.fmean(x[9] for x in seq), 2),
                                  round(statistics.fmean(x[10] for x in seq), 3)))

    def result(self) -> dict:
        return {"lignes": self.rows, "fenetres": self.wins}


def play(i: int) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    real_think, real_update = match.think, bloc_module.Bloc.update
    match.think = probe.think(real_think)
    bloc_module.Bloc.update = probe.bloc_update(real_update)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=90.0, observer=probe)
    finally:
        match.think, bloc_module.Bloc.update = real_think, real_update
    return {"match": i, "empreinte": fingerprint(trace), **probe.result()}


def _m(xs):
    xs = list(xs)
    return statistics.fmean(xs) if xs else float("nan")


def analyse(results: list[dict]) -> None:
    for window in (5.0, 2.0):
        rows = [r for res in results for r in res["lignes"] if r[1] == window]
        print(f"\n=== fenêtres de {window:g} s : {len(rows)} lignes joueur-fenêtre ===")
        pl, pp, pt = _m(r[2] for r in rows), _m(r[3] for r in rows), _m(r[4] for r in rows)
        print(f"suivi : joueur {pl:.3f}, place {pp:.3f}, cible {pt:.3f} ; écart place - joueur {pp - pl:.3f} = "
              f"cible {pp - pt:.3f} + poursuite {pt - pl:.3f}")
        groups = {
            "replacement toute la fenêtre": [r for r in rows if r[5] >= 0.999],
            "replacement en partie": [r for r in rows if 0.0 < r[5] < 0.999],
            "autre rôle toute la fenêtre": [r for r in rows if r[5] == 0.0],
        }
        total_gap = sum(r[3] - r[2] for r in rows)
        for name, g in groups.items():
            if not g:
                continue
            gap = sum(r[3] - r[2] for r in g)
            print(f"- {name}: {len(g) / len(rows):.0%} des lignes, {gap / total_gap:.0%} de l'écart ; joueur "
                  f"{_m(r[2] for r in g):.3f}, place {_m(r[3] for r in g):.3f}, cible {_m(r[4] for r in g):.3f} ; "
                  f"part cible {_m(r[3] - r[4] for r in g):.3f}, part poursuite {_m(r[4] - r[2] for r in g):.3f}")
        full = groups["replacement toute la fenêtre"]
        print("  replacement toute la fenêtre, selon la tolérance de Teamwork au début :")
        for flag, label in ((1, "sous la tolérance au début (loi d'allure active)"), (0, "au-delà de la tolérance")):
            g = [r for r in full if r[7] == flag]
            if g:
                print(f"    {label}: {len(g) / max(1, len(full)):.0%} ; poursuite {_m(r[4] - r[2] for r in g):.3f} ; "
                      f"vitesse réelle {_m(r[8] for r in g):.2f} m/s, demandée {_m(r[9] for r in g):.2f} m/s")
        classes = Counter()
        for r in full:
            needed = abs(r[3]) * r[11] / window  # vitesse latérale de la place (m/s)
            cls = ("allure demandée insuffisante (loi de retour)" if r[9] < needed
                   else "freinage d'arrivée (place traitée comme fixe)" if r[13] >= 0.5
                   else "exécution (montée en vitesse, course de côté)")
            classes[cls] += r[4] - r[2]
        full_gap = sum(r[4] - r[2] for r in full)
        execu = [r for r in full if r[9] >= abs(r[3]) * r[11] / window and r[13] < 0.5]
        if execu:
            print(f"  exécution : vitesse réelle / demandée {_m(r[8] for r in execu) / max(1e-9, _m(r[9] for r in execu)):.2f} ; "
                  f"facteur de direction moyen (1 = de face, 0,65 = à reculons) {_m(r[14] for r in execu):.2f}")
        print("  poursuite en replacement complet, par classe (part de la poursuite de ce groupe) :")
        for cls, g in classes.most_common():
            print(f"    {cls}: {g / full_gap:.0%}")
        print(f"    distance moyenne à la cible {_m(r[12] for r in full):.2f} m ; part des relevés en freinage {_m(r[13] for r in full):.0%}")
        others = Counter(r[6] for r in groups["autre rôle toute la fenêtre"] + groups["replacement en partie"])
        gap_by_role = defaultdict(float)
        for r in groups["autre rôle toute la fenêtre"] + groups["replacement en partie"]:
            gap_by_role[r[6]] += r[3] - r[2]
        print("  rôles dominants hors replacement complet (part des lignes, part de l'écart total) :")
        for role, n in others.most_common(8):
            print(f"    {role or '(aucun)'}: {n / len(rows):.0%}, {gap_by_role[role] / total_gap:.0%}")
        print("  par poste : joueur / place (écart)")
        for poste in sorted({r[10] for r in rows}):
            g = [r for r in rows if r[10] == poste]
            print(f"    {poste}: {_m(r[2] for r in g):.3f} / {_m(r[3] for r in g):.3f} ({_m(r[3] - r[2] for r in g):+.3f}, {len(g)})")
        wins = {(res['match'], w[0]): w for res in results for w in res["fenetres"] if w[1] == window}
        lag = defaultdict(list)
        for res in results:
            for r in res["lignes"]:
                if r[1] == window:
                    lag[(res["match"], r[0])].append(r[3] - r[2])
        keyed = sorted((statistics.fmean(v), k) for k, v in lag.items() if k in wins)
        if len(keyed) >= 3:
            n = len(keyed)
            print("  effet, par tiers de retard moyen de l'équipe : compacité (m), couverture du presseur (part)")
            for t, part in enumerate((keyed[: n // 3], keyed[n // 3: 2 * n // 3], keyed[2 * n // 3:])):
                comp = _m(wins[k][2] for _, k in part)
                covs = [wins[k][3] for _, k in part if wins[k][3] is not None]
                print(f"    tiers {t + 1} (retard {_m(x for x, _ in part):+.3f}) : compacité {comp:.2f}, "
                      f"couverture {(_m(covs) if covs else float('nan')):.3f} ({len(covs)} fenêtres avec presseur)")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("matchs", type=int, nargs="?", default=2)
    ap.add_argument("--processus", type=int, default=1)
    ap.add_argument("--json")
    ap.add_argument("--analyse")
    a = ap.parse_args()
    if a.analyse:
        analyse(json.loads(Path(a.analyse).read_text(encoding="utf-8")))
        return
    t0 = time.perf_counter()
    if a.processus > 1:
        with ProcessPoolExecutor(a.processus) as ex:
            results = list(ex.map(play, range(a.matchs)))
    else:
        results = [play(i) for i in range(a.matchs)]
    if a.json:
        Path(a.json).write_text(json.dumps(results, ensure_ascii=False), encoding="utf-8")
    analyse(results)
    print(f"durée {time.perf_counter() - t0:.0f} s")


if __name__ == "__main__":
    main()
