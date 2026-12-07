r"""Défense de la surface ou décision de tirer (V2, ticket v2-realisme/55) : sans changer le moteur, prolonge le relevé
du `54` (`scripts.mesure_conduite_surface`) :

- épisodes de conduite (décisions de conduite successives du même porteur), selon la zone de départ : mètres gagnés vers
  le but, durée, vitesse de progression, issue (tir, passe, perte, autre) ;
- chemin du but barré : à chaque décision du porteur, défenseurs de champ dans le couloir porteur - centre du but
  (`CORRIDOR_M` au plus de la ligne, plus près du but que le porteur) ;
- tacles : tentatives (enveloppe de `match.resolve_tackle`, qui appelle le vrai tacle une fois, sans tirage ajouté) par
  seconde de possession adverse en jeu, et réussite, selon la zone du porteur ;
- dépossession sans biais : les conduites suivies d'un tir restent au dénominateur, leurs pertes (tirs contrés) sortent
  du numérateur ;
- tir du tireur : part des tirs précédés d'une conduite du tireur dans les 3 s, distance conduite ;
- valeur du tir : qualité de l'occasion annoncée par le moteur (`ShotEvent.quality`, chance de but contre compris)
  contre buts marqués ; répartition de l'xG neutre (tirs où `xg` est défini : penaltys exclus).

Seuils validés par le propriétaire le 03/12/2026 (ticket `.scratch/v2-realisme/issues/55-*.md`).

Usage (PC) :
  relevé : .venv\Scripts\python.exe -m scripts.mesure_defense_surface 100 --processus 10 --json f.json
  analyse : .venv\Scripts\python.exe -m scripts.mesure_defense_surface --analyse f.json"""

from __future__ import annotations

import argparse
import json
import math
import random
import statistics
import sys
import time
from concurrent.futures import ProcessPoolExecutor

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts.graines_validation import check_series
from scripts.mesure_conduite_surface import (AUDIT_SEED, LAST_M, MIDDLE_M, SurfaceProbe, _bootstrap, _print, depth,
                                             rows)
from scripts.mesure_valeur_conduites import CARRY_S, Track, fingerprint
from v2engine import match
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2, in_penalty_area

CORRIDOR_M = 2.0
EPISODE_GAP_S = CARRY_S + 0.1  # deux décisions de conduite du même porteur à moins de 1,6 s : même épisode
SHOOTER_CARRY_S = 3.0
XG_BANDS = ((0.0, 0.05, "moins de 0,05"), (0.05, 0.10, "0,05-0,10"), (0.10, 0.30, "0,10-0,30"),
            (0.30, math.inf, "0,30 et plus"))
ZONES = ("surface", "30 derniers mètres hors surface", "milieu (35-70 m)", "ailleurs")
# seuils validés (ticket 55)
PROGRESS_SHARE = 0.80
BARRED_SHARE = 0.50
BOX_TACKLE_SHARE = 0.50
SHOT_OVERVALUED = 0.20
LOW_XG = 0.05
LOW_XG_SHARE = 0.40
SECONDS_PER_MATCH = 120.0
PARALLEL_EFFICIENCY = 0.65


def zone(team: str, position: Vec2) -> str:
    """Zone du porteur de `team` (qui attaque le but adverse) : surface adverse, reste des 30 derniers mètres, milieu."""
    if in_penalty_area(team, position):
        return ZONES[0]
    d = depth(team, position)
    if d <= LAST_M:
        return ZONES[1]
    if MIDDLE_M[0] <= d <= MIDDLE_M[1]:
        return ZONES[2]
    return ZONES[3]


def barring(team: str, holder: Vec2, opponents) -> int:
    """Défenseurs de champ dans le couloir entre le porteur et le centre du but qu'il attaque."""
    goal = Vec2(PITCH_LENGTH_M if team == "home" else 0.0, PITCH_WIDTH_M / 2.0)
    dx, dy = goal.x - holder.x, goal.y - holder.y
    length = math.hypot(dx, dy)
    if length < 1e-9:
        return 0
    ux, uy = dx / length, dy / length
    count = 0
    for o in opponents:
        ox, oy = o.x - holder.x, o.y - holder.y
        along = ox * ux + oy * uy
        if 0.0 < along < length and abs(ox * uy - oy * ux) <= CORRIDOR_M:
            count += 1
    return count


class DefenceProbe(SurfaceProbe):
    """Relevé du `54` plus, à chaque décision : position du porteur et défenseurs barrant ; et chaque tacle tenté (zone
    du porteur, gagné)."""

    def __init__(self) -> None:
        super().__init__()
        self.decisions: list[tuple[float, str, str, str, float, float, int]] = []
        self.tackles: list[tuple[str, bool]] = []

    def install(self):
        restore_inner = super().install()
        inner_record, inner_tackle = match._record_decision, match.resolve_tackle

        def record_decision(decisions, memory, holder, rivals, action, now_s, set_piece):
            inner_record(decisions, memory, holder, rivals, action, now_s, set_piece)
            if not set_piece:
                field = [r.position for r in rivals if r.poste != "GK"]
                self.decisions.append((now_s, holder.name, holder.team, action.kind, holder.position.x,
                                       holder.position.y, barring(holder.team, holder.position, field)))

        def resolve_tackle(challenger, holder, **kwargs):  # `sliding` : tacle glissé (v2-realisme/04j)
            result = inner_tackle(challenger, holder, **kwargs)
            self.tackles.append((zone(holder.team, holder.position), bool(result.won)))
            return result

        match._record_decision, match.resolve_tackle = record_decision, resolve_tackle

        def restore() -> None:
            match._record_decision, match.resolve_tackle = inner_record, inner_tackle
            restore_inner()
        return restore


def episodes(decisions: list[tuple], track: Track) -> list[list]:
    """Épisodes de conduite : [zone de départ, mètres gagnés vers le but, durée (s), issue]. Fin : décision suivante du
    même porteur dans `EPISODE_GAP_S` (issue : son type), sinon la conduite suivie dans la piste (perte ou autre)."""
    by_player: dict[str, list[tuple]] = {}
    for d in decisions:
        by_player.setdefault(d[1], []).append(d)
    out = []
    for seq in by_player.values():
        seq.sort(key=lambda d: d[0])
        k = 0
        while k < len(seq):
            if seq[k][3] != "dribble":
                k += 1
                continue
            start = seq[k]
            j = k
            while j + 1 < len(seq) and seq[j + 1][3] == "dribble" and seq[j + 1][0] - seq[j][0] <= EPISODE_GAP_S:
                j += 1
            last = seq[j]
            team, origin = start[2], Vec2(start[4], start[5])
            nxt = seq[j + 1] if j + 1 < len(seq) and seq[j + 1][0] - last[0] <= EPISODE_GAP_S else None
            if nxt is not None:
                end, t_end, outcome = Vec2(nxt[4], nxt[5]), nxt[0], {"shot": "tir", "pass": "passe"}.get(nxt[3], "autre")
            else:
                lost, held, _ended = track.carry(last[0], last[1])
                end = held if held is not None else Vec2(last[4], last[5])
                t_end, outcome = last[0] + CARRY_S, "perte" if lost else "autre"
            out.append([zone(team, origin), depth(team, origin) - depth(team, end), max(0.0, t_end - start[0]),
                        outcome])
            k = j + 1
    return out


def possession_seconds(track: Track, dead: list[bool]) -> dict[str, float]:
    """Secondes de possession en jeu par zone du porteur (pour le taux de tentatives de tacle)."""
    out = {z: 0.0 for z in ZONES}
    for k in range(len(track.t) - 1):
        h = track.holder[k]
        if h is None or dead[k]:
            continue
        team = track.team.get(h)
        if team is None:
            continue
        out[zone(team, track.pos[k])] += track.t[k + 1] - track.t[k]
    return out


def shooter_rows(trace, decisions: list[tuple]) -> list[list]:
    """Par tir : [qualité annoncée, but, xG neutre, conduite du tireur dans les 3 s, distance conduite (m)]."""
    by_player: dict[str, list[tuple]] = {}
    for d in decisions:
        if d[3] == "dribble":
            by_player.setdefault(d[1], []).append(d)
    out = []
    for s in trace.shots:
        ts = s.minute * 60.0
        carried = [d for d in by_player.get(s.player, []) if ts - SHOOTER_CARRY_S <= d[0] <= ts]
        distance = math.hypot(s.x - carried[0][4], s.y - carried[0][5]) if carried else 0.0
        out.append([s.quality, s.outcome == "but", s.xg, bool(carried), distance])
    return out


def play(i: int, duration_minutes: float = 90.0, probe: bool = True) -> dict:
    """Un match du banc (graine `AUDIT_SEED + i`), relevé ou non."""
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    collector = DefenceProbe()
    restore = collector.install() if probe else (lambda: None)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes)
    finally:
        restore()
    out = {"match": i, "affiche": f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}",
           "empreinte": fingerprint(trace), "buts": trace.home_goals + trace.away_goals}
    if probe:
        track = Track(trace)
        dead = [p.dead for p in trace.ball_track]
        near = [d for d in collector.decisions if d[3] == "dribble"]
        out.update({"conduites": rows(trace, collector.records, collector.log)["conduites"],
                    "épisodes": episodes(collector.decisions, track),
                    "barrés": [[zone(d[2], Vec2(d[4], d[5])), d[6]] for d in near],
                    "tacles": collector.tackles,
                    "possession": possession_seconds(track, dead),
                    "tirs": shooter_rows(trace, collector.decisions)})
    del trace
    return out


# --- agrégation -------------------------------------------------------------------------------------------------------

NEAR = ZONES[:2]  # 30 derniers mètres : surface et abords


def _div(a: float, b: float) -> float:
    return a / b if b and not math.isnan(b) else math.nan


def _interval(results: list[dict], stat, fmt: str = "{:.1%}") -> tuple[str, tuple[float, float, float]]:
    value, low, high = _bootstrap(results, stat)
    return f"{fmt.format(value)} [{fmt.format(low)} ; {fmt.format(high)}]", (value, low, high)


def _speed(results: list[dict], zones: tuple[str, ...]) -> float:
    eps = [e for res in results for e in res["épisodes"] if e[0] in zones]
    duration = sum(e[2] for e in eps)
    return sum(e[1] for e in eps) / duration if duration > 0 else math.nan


def progression(results: list[dict]) -> dict:
    out: dict = {}
    for label, zones in (("30 derniers mètres", NEAR), ("milieu (35-70 m)", (ZONES[2],))):
        eps = [e for res in results for e in res["épisodes"] if e[0] in zones]
        issues = {o: sum(e[3] == o for e in eps) / max(1, len(eps)) for o in ("tir", "passe", "perte", "autre")}
        out[f"épisodes, {label}"] = (
            f"n = {len(eps)} ({len(eps) / max(1, len(results)):.1f} par match), gain moyen "
            f"{statistics.mean(e[1] for e in eps) if eps else math.nan:.2f} m en "
            f"{statistics.mean(e[2] for e in eps) if eps else math.nan:.2f} s ; issues : "
            + ", ".join(f"{k} {v:.1%}" for k, v in issues.items()))
        out[f"vitesse de progression vers le but, {label} (m/s, IC 95 %)"] = _interval(
            results, lambda rs, z=zones: _speed(rs, z), "{:.2f}")[0]
    text, (value, low, high) = _interval(results, lambda rs: _div(_speed(rs, NEAR), _speed(rs, (ZONES[2],))), "{:.2f}")
    out["vitesse 30 derniers mètres / milieu (IC 95 %)"] = text
    out["(a) progression non freinée (au moins 80 % du milieu)"] = bool(value >= PROGRESS_SHARE)
    return out


def corridor(results: list[dict]) -> dict:
    out: dict = {}

    def share(zones):
        return lambda rs: statistics.mean(b[1] > 0 for res in rs for b in res["barrés"] if b[0] in zones) \
            if any(b[0] in zones for res in rs for b in res["barrés"]) else math.nan

    for label, zones in (("surface", (ZONES[0],)), ("30 derniers mètres hors surface", (ZONES[1],)),
                         ("30 derniers mètres", NEAR), ("milieu (35-70 m)", (ZONES[2],))):
        out[f"décisions de conduite avec un défenseur barrant, {label} (IC 95 %)"] = _interval(results, share(zones))[0]
    value = share(NEAR)(results)
    out["(a) chemin rarement barré (moins de 50 % dans les 30 derniers mètres)"] = bool(value < BARRED_SHARE)
    return out


def tackles(results: list[dict]) -> dict:
    out: dict = {}

    def rate(z):
        def stat(rs):
            seconds = sum(res["possession"][z] for res in rs)
            return sum(t[0] == z for res in rs for t in res["tacles"]) / seconds if seconds > 0 else math.nan
        return stat

    for z in ZONES[:3]:
        tries = [t for res in results for t in res["tacles"] if t[0] == z]
        won = statistics.mean(t[1] for t in tries) if tries else math.nan
        out[f"tacles, porteur en {z}"] = (
            f"{len(tries) / max(1, len(results)):.2f} tentés par match, réussite {won:.1%}, "
            f"{sum(res['possession'][z] for res in results) / max(1, len(results)) / 60.0:.1f} min de possession "
            "adverse par match")
        out[f"tentatives par minute de possession adverse, {z} (IC 95 %)"] = _interval(
            results, lambda rs, z=z: 60.0 * rate(z)(rs), "{:.2f}")[0]
    text, (value, _l, _h) = _interval(results, lambda rs: _div(rate(ZONES[0])(rs), rate(ZONES[1])(rs)), "{:.2f}")
    out["tentatives dans la surface / hors surface dans les 30 derniers mètres (IC 95 %)"] = text
    out["(a) prudence de surface (au plus la moitié)"] = bool(value <= BOX_TACKLE_SHARE)
    return out


def dispossession(results: list[dict]) -> dict:
    """Conduites `rows` du `54` : [annoncée, profondeur, tir 3 s, but 5 s, xG, dépossédé, …] ; perte suivie d'un tir
    (tir contré) retirée du numérateur seulement."""
    def rate(select):
        def stat(rs):
            pool = [r for res in rs for r in res["conduites"] if select(r[1])]
            return sum(r[5] and not r[2] for r in pool) / len(pool) if pool else math.nan
        return stat

    def near(d):
        return d <= LAST_M

    def middle(d):
        return MIDDLE_M[0] <= d <= MIDDLE_M[1]

    return {"dépossession sans les tirs contrés, 30 derniers mètres (IC 95 %)": _interval(results, rate(near))[0],
            "dépossession sans les tirs contrés, milieu (IC 95 %)": _interval(results, rate(middle))[0],
            "écart 30 derniers mètres - milieu (IC 95 %)": _interval(
                results, lambda rs: rate(near)(rs) - rate(middle)(rs), "{:+.2%}")[0]}


def shots(results: list[dict]) -> dict:
    pool = [s for res in results for s in res["tirs"]]
    out: dict = {"tirs relevés": len(pool), "tirs par équipe et par match": round(len(pool) / max(1, 2 * len(results)), 2)}
    out["tirs précédés d'une conduite du tireur dans les 3 s (IC 95 %)"] = _interval(
        results, lambda rs: statistics.mean(s[3] for res in rs for s in res["tirs"]))[0]
    carried = [s[4] for s in pool if s[3]]
    if carried:
        out["distance conduite par le tireur avant le tir (m), moyenne / médiane"] = (
            f"{statistics.mean(carried):.2f} / {statistics.median(carried):.2f}")

    def ratio(rs):
        p = [s for res in rs for s in res["tirs"]]
        quality = sum(s[0] for s in p)
        return sum(s[1] for s in p) / quality if quality > 0 else math.nan

    out["qualité annoncée moyenne / buts par tir"] = (
        f"{statistics.mean(s[0] for s in pool):.3f} / {statistics.mean(s[1] for s in pool):.3f}" if pool else "—")
    text, (value, _l, high) = _interval(results, ratio, "{:.2f}")
    out["buts / qualité annoncée (IC 95 %)"] = text
    out["(b) tir surévalué (buts au moins 20 % sous l'annoncé, IC sous 0,80)"] = bool(high < 1.0 - SHOT_OVERVALUED)
    pool_sorted = sorted(pool, key=lambda s: s[0])
    for q in range(5):
        part = pool_sorted[q * len(pool_sorted) // 5:(q + 1) * len(pool_sorted) // 5]
        if part:
            out[f"qualité annoncée Q{q + 1}"] = (f"annoncée {statistics.mean(s[0] for s in part):.3f} / buts par tir "
                                                f"{statistics.mean(s[1] for s in part):.3f} (n = {len(part)})")
    with_xg = [s[2] for s in pool if s[2] is not None]
    out["tirs avec xG neutre défini (penaltys exclus)"] = len(with_xg)
    for low, high_, label in XG_BANDS:
        out[f"xG neutre {label}"] = f"{sum(low <= x < high_ for x in with_xg) / max(1, len(with_xg)):.1%}"
    text, (value, _l, _h) = _interval(
        results, lambda rs: statistics.mean(s[2] < LOW_XG for res in rs for s in res["tirs"] if s[2] is not None))
    out["tirs à moins de 0,05 d'xG neutre (IC 95 %)"] = text
    out["(b) tirs sur faibles occasions (plus de 40 %)"] = bool(value > LOW_XG_SHARE)
    return out


def analyse(results: list[dict]) -> dict:
    return {"matchs": len(results), "buts par match": round(statistics.mean(r["buts"] for r in results), 2),
            "épisodes de conduite": progression(results), "chemin du but": corridor(results),
            "tacles": tackles(results), "dépossession": dispossession(results), "tirs": shots(results)}


def _load(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)["matchs"]


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=10)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--json")
    parser.add_argument("--analyse", help="JSON d'un relevé : analyse sans relancer de match")
    args = parser.parse_args(argv)
    if args.analyse:
        _print(analyse(_load(args.analyse)))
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
    for r in results:
        print(f"  {r['match']:3d} {r['affiche']}  épisodes {len(r['épisodes'])}  tirs {len(r['tirs'])}", flush=True)
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump({"matchs": results}, f, ensure_ascii=False)
    out = analyse(results)
    out["durée (min)"] = round((time.perf_counter() - started) / 60.0, 1)
    _print(out)


if __name__ == "__main__":
    main(sys.argv[1:])
