r"""Joueurs figés : mécanisme de chaque épisode (V2, ticket v2-realisme/L119c, diagnostic), moteur inchangé.

Lecture seule. Reprend la sonde du bloc (`scripts.sonde_bloc.Probe`, mêmes enveloppes, même place : `Bloc.reference`,
sans l'erreur de Positioning, avec la situation perçue) et sa définition du joueur figé : moins de 1 m/s pendant 3 s
ou plus alors que sa place s'éloigne de plus de 5 m. Pour chaque épisode compté, trois relevés (début de l'immobilité,
instant où il est compté, fin de l'immobilité) :
- écart réel à sa place `d` ; cible visée par le moteur (`Intention.target`) : distance du joueur à elle `g`, distance
  cible-place `gr`, erreur de Positioning du moment (`Bloc.error_at`), ligne de passe fermée ou non ;
- part d'allure de la loi du L119 recalculée sur la cible, min(1, g / tolérance de Teamwork), allure demandée
  (`Intention.intensity`, qui la contient déjà au moteur L119), vitesse visée (allure × vitesse atteignable) et réelle ;
- rôle, action, situation perçue ; plus grand saut de la place entre deux relevés de l'épisode.

Mécanisme (`mechanism`, ordre fixé avant la série, après un essai de 2 matchs, graines 0 et 1) : démarrage après
départ de la place (il se met en mouvement moins de REACT_S après que sa place s'est écartée de LEAVE_M : il était
immobile à sa place, légitimement, avant ; la définition le compte figé) ; sinon, sur l'attente (relevés depuis le départ
de la place) : rôle sans retour (action autre que tenir sa place ou se replacer) ; cible distincte de la place (à
moins de NEAR_M de sa cible, la place ailleurs ; sous-type ligne de passe, erreur de Positioning, autre) ; loi
proportionnelle (cible à NEAR_M ou plus, vitesse visée médiane sous SLOW_MPS) ; inertie (vitesse visée atteinte non).
Indicateur à part : saut de place (JUMP_M ou plus entre deux relevés).

Coulissement (lien avec le retard derrière la place) : fenêtres de 2 s de l'équipe qui défend où le ballon se déplace
de 5 m ou plus en largeur ; déplacement en largeur, dans le sens du ballon, du joueur et de sa place, par groupe
(action et part d'allure au début de la fenêtre).

Usage (PC) :
  relevé : .venv\Scripts\python.exe -m scripts.sonde_figes 100 --processus 19 --json f.json
  analyse : .venv\Scripts\python.exe -m scripts.sonde_figes --analyse f.json
  comparaison : .venv\Scripts\python.exe -m scripts.sonde_figes --analyse apres.json --base avant.json"""

from __future__ import annotations

import argparse
import json
import math
import random
import statistics
import sys
import time
from collections import Counter, defaultdict, deque
from concurrent.futures import ProcessPoolExecutor

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts.graines_validation import check_series
from scripts.mesure_conduite_surface import _print
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint
from scripts.sonde_bloc import (FROZEN_DRIFT_M, FROZEN_LEAVE_M, FROZEN_REACT_S, FROZEN_S, FROZEN_SPEED_MPS, SAMPLE_S,
                                SHIFT_S, Probe)
from v2engine import bloc as bloc_module
from v2engine import match
from v2engine.bloc import return_share, teamwork_tolerance_m
from v2engine.movement import reachable_speed_mps

NEAR_M = 2.0  # à moins de 2 m de sa cible : il y est (la loi lui demande moins de 1 m/s dès ~1,5 m)
SLOW_MPS = 1.5  # vitesse visée sous laquelle il ne dépasse pas 1 m/s une fois freinage et virage comptés
JUMP_M = 3.0  # saut de place entre deux relevés (0,5 s) : 6 m/s, plus vite qu'un bloc qui glisse
SHIFT_BALL_M = 5.0
LEAVE_M = 2.0  # la place est partie : écart grandi de 2 m depuis le début de l'immobilité
REACT_S = 1.0  # en mouvement moins d'une seconde après : temps de réaction et de démarrage, pas un joueur figé
RETURN_ACTIONS = ("tenir sa place", "se replacer")
SECONDS_PER_MATCH = 95.0
PARALLEL_EFFICIENCY = 0.65


def waiting(ep: dict) -> tuple[float, list]:
    """(attente en s depuis le départ de la place jusqu'au mouvement, relevés de cette attente). Série : [t, d, g,
    vitesse visée, vitesse réelle] ; fin de l'épisode : relevé suivant le dernier (il bouge), ou fin du match."""
    series = ep["série"]
    d0 = series[0][1]
    leave = next(r for r in series if r[1] - d0 > LEAVE_M)
    end = series[-1][0] + (SAMPLE_S if ep["terminé"] else 0.0)
    return round(end - leave[0], 2), [r for r in series if r[0] >= leave[0]]


def counted_now(ep: dict) -> bool:
    """L'épisode (ancienne définition, toujours suivie ici) est-il compté par la définition de la sonde du bloc depuis
    le ticket v2-realisme/L119d (encore immobile `FROZEN_REACT_S` après le départ de sa place) ? Rejoue la règle en
    ligne de `sonde_bloc` sur la série de l'épisode."""
    series = ep["série"]
    t0, d0 = series[0][0], series[0][1]
    leave = None
    for t, d, *_ in series:
        if leave is None and d - d0 > FROZEN_LEAVE_M:
            leave = t
        if t - t0 >= FROZEN_S - 1e-9 and d - d0 > FROZEN_DRIFT_M and leave is not None \
                and t - leave >= FROZEN_REACT_S - 1e-9:
            return True
    return False


def mechanism(ep: dict) -> tuple[str, str]:
    """(mécanisme, sous-type) d'un épisode figé (ordre du docstring du module)."""
    wait, rows = waiting(ep)
    if wait <= REACT_S + 1e-9:
        return "démarrage après départ de la place", "saut de place" if ep["saut"] >= JUMP_M else "glissement"
    snap = ep["compté"]
    if snap["action"] not in RETURN_ACTIONS:
        return "rôle sans retour", snap["rôle"]
    if statistics.median(r[2] for r in rows) < NEAR_M:
        if snap["ligne"]:
            return "cible distincte de la place", "ligne de passe"
        if snap["err"] >= 0.5 * snap["gr"]:
            return "cible distincte de la place", "erreur de Positioning"
        return "cible distincte de la place", "autre décalage"
    if statistics.median(r[3] for r in rows) < SLOW_MPS:
        return "loi proportionnelle", "vitesse visée trop basse"
    return "inertie", "vitesse visée non atteinte"


class FrozenProbe(Probe):
    def __init__(self) -> None:
        super().__init__()
        self.target: dict = {}  # joueur -> cible visée par le moteur (`Intention.target`)
        self.avoid: dict = {}  # joueur -> (distance à la cible après évitement, allure après évitement)
        self.stepped: dict = {}  # joueur -> vitesse rendue par `movement.step`, avant les collisions
        self.live = True
        self.episodes: list[dict] = []
        self.open: dict[str, dict] = {}  # joueur -> épisode d'immobilité en cours
        self.windows: deque = deque()  # relevés pour le coulissement
        self.slide = defaultdict(lambda: [0, 0.0, 0.0, 0.0])  # groupe -> [n, joueur, place, ballon] (sens du ballon)

    def _snap(self, p, ball, now_s, d) -> dict:
        role, action, intensity, situation = self.intent.get(p.name, ("", "", 0.0, None))
        target = self.target.get(p.name, p.position)
        place = self._place(p, ball, now_s, situation)
        error = self.bloc.error_at(p, now_s) if hasattr(self.bloc, "error_at") else None
        lane = self.bloc.lanes.get(p.name)
        g = p.position.distance_to(target)
        tol = teamwork_tolerance_m(p)
        avoid_g, avoid_intensity = self.avoid.get(p.name, (g, intensity))
        return {"t": round(now_s, 1), "d": round(d, 2), "g": round(g, 2), "gr": round(target.distance_to(place), 2),
                "err": round(error.length(), 2) if error is not None else 0.0,
                "ligne": lane is not None and lane.distance_to(target) < 0.01, "tol": round(tol, 2),
                "part": round(return_share(p, target), 3), "allure": intensity,  # loi du moteur (L128)
                "vvisée": round(intensity * reachable_speed_mps(p), 2), "v": round(p.velocity.length(), 2),
                "év_g": round(avoid_g, 2), "év_vvisée": round(avoid_intensity * reachable_speed_mps(p), 2),
                "v_pas": round(self.stepped.get(p.name, 0.0), 2), "vivant": self.live,
                "rôle": role, "action": action, "sit": situation}

    def think(self, real):
        probe = self

        def wrapped(player, *args, **kwargs):
            intention = real(player, *args, **kwargs)
            probe.intent[player.name] = (intention.role, intention.action, round(intention.intensity, 2),
                                         intention.situation)
            probe.target[player.name] = intention.target
            return intention
        return wrapped

    def avoid_teammates(self, real):
        probe = self

        def wrapped(player, target, intensity, *args, **kwargs):
            out = real(player, target, intensity, *args, **kwargs)
            probe.avoid[player.name] = (player.position.distance_to(out.target), out.intensity)
            return out
        return wrapped

    def step(self, real):
        probe = self

        def wrapped(state, *args, **kwargs):
            out = real(state, *args, **kwargs)
            probe.stepped[state.name] = out.velocity.length()
            return out
        return wrapped

    def _sample(self, now_s, field, ball) -> None:
        self.live = ball.restart is None and ball.set_piece is None
        super()._sample(now_s, field, ball)
        for p in field:
            situation = self.intent.get(p.name, (None,) * 4)[3]
            if situation is None:
                continue
            d = p.position.distance_to(self._place(p, ball, now_s, situation))
            ep = self.open.get(p.name)
            if p.velocity.length() < FROZEN_SPEED_MPS:
                if ep is None:
                    snap = self._snap(p, ball, now_s, d)
                    self.open[p.name] = {"poste": p.poste, "début": snap, "fin": snap, "d0": d, "dprec": d,
                                         "saut": 0.0, "compté": None, "sits": {situation},
                                         "série": [[snap["t"], snap["d"], snap["g"], snap["vvisée"], snap["v"]]]}
                    continue
                ep["saut"] = max(ep["saut"], d - ep["dprec"])
                ep["dprec"] = d
                ep["sits"].add(situation)
                ep["fin"] = snap = self._snap(p, ball, now_s, d)
                ep["série"].append([snap["t"], snap["d"], snap["g"], snap["vvisée"], snap["v"]])
                if ep["compté"] is None and now_s - ep["début"]["t"] >= FROZEN_S - 1e-9 and d - ep["d0"] > FROZEN_DRIFT_M:
                    ep["compté"] = ep["fin"]
            elif ep is not None:
                self._close(p.name, True)
        self._slide(now_s, field, ball)

    def _close(self, name: str, moved: bool) -> None:
        ep = self.open.pop(name)
        if ep["compté"] is None:
            return
        series = ep["série"]
        middle = series[len(series) // 2]
        self.episodes.append({"poste": ep["poste"], "début": ep["début"], "compté": ep["compté"], "fin": ep["fin"],
                              "milieu": middle, "série": series, "terminé": moved,
                              "durée": round(ep["fin"]["t"] - ep["début"]["t"], 1), "saut": round(ep["saut"], 2),
                              "situations": sorted(ep["sits"])})

    def _slide(self, now_s, field, ball) -> None:
        if self.holder_team is None:
            self.windows.clear()
            return
        defending = "away" if self.holder_team == "home" else "home"
        rows = {}
        for p in field:
            if p.team != defending:
                continue
            role, action, intensity, situation = self.intent.get(p.name, ("", "", 0.0, None))
            if situation is None:
                continue
            target = self.target.get(p.name, p.position)
            share = return_share(p, target)  # loi du moteur (L128)
            rows[p.name] = (p.position.y, self._place(p, ball, now_s, situation).y, action, share)
        self.windows.append((now_s, defending, ball.position.y, rows))
        while self.windows and now_s - self.windows[0][0] >= SHIFT_S - 1e-9:
            t0, team, by0, rows0 = self.windows.popleft()
            dball = ball.position.y - by0
            if team != defending or abs(dball) < SHIFT_BALL_M:
                continue
            sign = math.copysign(1.0, dball)
            for name, (y0, r0, action, share) in rows0.items():
                if name not in rows:
                    continue
                y1, r1 = rows[name][0], rows[name][1]
                if action in RETURN_ACTIONS:
                    group = f"{action}, part {'< 1' if share < 1.0 else '= 1'}"
                else:
                    group = "autre action"
                for key in (group, "tous"):
                    cell = self.slide[key]
                    cell[0] += 1
                    cell[1] += (y1 - y0) * sign
                    cell[2] += (r1 - r0) * sign
                    cell[3] += abs(dball)

    def finish(self) -> None:
        for name in list(self.open):
            self._close(name, False)

    def result(self) -> dict:
        base = super().result()
        return {"figés": base["figés"], "épisodes": self.episodes,
                "coulissement par groupe": {k: [v[0], round(v[1], 1), round(v[2], 1), round(v[3], 1)]
                                            for k, v in self.slide.items()}}


def play(i: int, duration_minutes: float = 90.0) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = FrozenProbe()
    real_think, real_update = match.think, bloc_module.Bloc.update
    real_avoid, real_step = match.avoid_teammates, match.step
    match.think = probe.think(real_think)
    bloc_module.Bloc.update = probe.bloc_update(real_update)
    match.avoid_teammates, match.step = probe.avoid_teammates(real_avoid), probe.step(real_step)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes, observer=probe)
    finally:
        match.think, bloc_module.Bloc.update = real_think, real_update
        match.avoid_teammates, match.step = real_avoid, real_step
    probe.finish()
    out = {"match": i, "affiche": f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}",
           "empreinte": fingerprint(trace), **probe.result()}
    del trace
    return out


# --- analyse ----------------------------------------------------------------------------------------------------------

def _share(counter: Counter, total: int, top: int = 12) -> dict:
    return {k: f"{v / max(total, 1):.1%} ({v})" for k, v in counter.most_common(top)}


def _median(values) -> float:
    values = list(values)
    return round(statistics.median(values), 2) if values else math.nan


def analyse(results: list[dict]) -> dict:
    n = len(results)
    eps = [e for m in results for e in m["épisodes"]]
    total = len(eps)
    counted = sum(sum(m["figés"].values()) for m in results)
    out: dict = {"matchs": n, "épisodes par match": round(total / max(n, 1), 1),
                 "figés de la sonde du bloc par match (définition du L119d)": round(counted / max(n, 1), 1),
                 "épisodes comptés par la définition du L119d, rejouée sur les séries, par match":
                     round(sum(counted_now(e) for e in eps) / max(n, 1), 1)}
    mech, sub, by_post, by_role, jump = Counter(), Counter(), Counter(), Counter(), Counter()
    for e in eps:
        m, s = mechanism(e)
        mech[m] += 1
        sub[f"{m} | {s}"] += 1
        by_post[f"{e['poste']} | {m}"] += 1
        by_role[f"{e['compté']['rôle']} | {e['compté']['action']} | {m}"] += 1
        jump[(m, e["saut"] >= JUMP_M)] += 1
    out["mécanisme"] = _share(mech, total)
    out["mécanisme | sous-type"] = _share(sub, total)
    out["poste | mécanisme"] = _share(by_post, total, 15)
    out["rôle | action | mécanisme"] = _share(by_role, total, 15)
    out["saut de place (3 m ou plus en 0,5 s), par mécanisme"] = {
        m: f"{jump[(m, True)] / max(jump[(m, True)] + jump[(m, False)], 1):.0%}" for m in mech}
    snaps = {}
    for moment in ("début", "compté", "fin"):
        rows = [e[moment] for e in eps]
        snaps[moment] = (f"d {_median(r['d'] for r in rows)} m, g {_median(r['g'] for r in rows)} m, "
                         f"cible-place {_median(r['gr'] for r in rows)} m, erreur {_median(r['err'] for r in rows)} m, "
                         f"part {_median(r['part'] for r in rows)}, allure {_median(r['allure'] for r in rows)}, "
                         f"vitesse visée {_median(r['vvisée'] for r in rows)} m/s, réelle {_median(r['v'] for r in rows)}, "
                         f"après évitement {_median(r.get('év_vvisée', math.nan) for r in rows)} m/s "
                         f"(cible à {_median(r.get('év_g', math.nan) for r in rows)} m), "
                         f"rendue par le pas {_median(r.get('v_pas', math.nan) for r in rows)} m/s, "
                         f"ballon vivant {sum(bool(r.get('vivant')) for r in rows) / max(len(rows), 1):.0%}")
    out["médianes (début, compté, fin)"] = snaps
    out["durée de l'immobilité (médiane)"] = f"{_median(e['durée'] for e in eps)} s"
    by_mech = defaultdict(list)
    for e in eps:
        by_mech[mechanism(e)[0]].append(e)
    out["attente après le départ de la place, par mécanisme (médiane ; vitesse visée, g)"] = {
        m: (f"{_median(waiting(e)[0] for e in v)} s ; {_median(statistics.median(r[3] for r in waiting(e)[1]) for e in v)} m/s, "
            f"{_median(statistics.median(r[2] for r in waiting(e)[1]) for e in v)} m (n = {len(v)})")
        for m, v in sorted(by_mech.items(), key=lambda kv: -len(kv[1]))}
    out["situation à l'instant compté"] = _share(Counter(e["compté"]["sit"] for e in eps), total, 8)
    slide = defaultdict(lambda: [0, 0.0, 0.0, 0.0])
    for m in results:
        for k, v in m["coulissement par groupe"].items():
            for j in range(4):
                slide[k][j] += v[j]
    out["coulissement (ballon 5 m ou plus en largeur sur 2 s) : joueur / ballon, place / ballon"] = {
        k: f"{v[1] / v[3]:.3f}, {v[2] / v[3]:.3f} (n = {v[0]})" for k, v in sorted(slide.items()) if v[3]}
    return out


def per_match(results: list[dict]) -> dict[int, Counter]:
    """Épisodes par mécanisme et par match (pour l'appariement entre deux moteurs)."""
    out = {}
    for m in results:
        c = Counter(mechanism(e)[0] for e in m["épisodes"])
        c["total"] = len(m["épisodes"])
        c["définition L119d"] = sum(counted_now(e) for e in m["épisodes"])
        out[m["match"]] = c
    return out


def compare(after: list[dict], before: list[dict]) -> dict:
    a, b = per_match(after), per_match(before)
    common = sorted(set(a) & set(b))
    keys = sorted({k for c in list(a.values()) + list(b.values()) for k in c})
    out = {"matchs appariés": len(common)}
    for k in keys:
        diffs = [a[i][k] - b[i][k] for i in common]
        mean = statistics.fmean(diffs)
        half = 1.96 * statistics.stdev(diffs) / math.sqrt(len(diffs)) if len(diffs) > 1 else math.nan
        out[k] = (f"base {statistics.fmean(b[i][k] for i in common):.2f}, après {statistics.fmean(a[i][k] for i in common):.2f}"
                  f" par match, écart {mean:+.2f} ± {half:.2f}")
    return out


def _load(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)["matchs"]


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=10)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--json")
    parser.add_argument("--analyse")
    parser.add_argument("--base")
    args = parser.parse_args(argv)
    if args.analyse:
        after = _load(args.analyse)
        _print(analyse(after))
        if args.base:
            before = _load(args.base)
            print("\n--- base ---")
            _print(analyse(before))
            print("\n--- appariement par match (après - base) ---")
            _print(compare(after, before))
        return
    check_series(args.debut, args.matchs)
    workers = max(1, min(args.processus, args.matchs))
    expected = args.matchs * SECONDS_PER_MATCH / (1 if workers == 1 else workers * PARALLEL_EFFICIENCY) / 60.0
    print(f"{args.matchs} matchs, {workers} processus : environ {expected:.0f} min", flush=True)
    started = time.perf_counter()
    indices = range(args.debut, args.debut + args.matchs)
    if workers == 1:
        results = [play(i) for i in indices]
    else:
        with ProcessPoolExecutor(workers) as pool:
            results = list(pool.map(play, indices))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump({"matchs": results}, f, ensure_ascii=False)
    out = analyse(results)
    out["durée (min)"] = round((time.perf_counter() - started) / 60.0, 1)
    _print(out)


if __name__ == "__main__":
    main(sys.argv[1:])
