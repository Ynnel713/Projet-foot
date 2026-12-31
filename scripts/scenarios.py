"""Batterie de scénarios canoniques, fenêtre observée (lot methode/SCE-01, DEC-117, `docs/SCE_01_SCENARIOS.md`).

Aucun état initial n'est injecté : le moteur part toujours du coup d'envoi (`simulate_match`), et il ne lit pas le score.
Les matchs sont donc joués en entier, avec les graines et les affiches du banc (`scripts/measure_v2.run`, indice `k` :
graine `AUDIT_SEED + k`), puis on lit la fin de match dans la trace : de la minute jouée `--de` (85 par défaut) au coup
de sifflet final, temps additionnel compris. Chaque équipe est classée par son score à cette minute : mène, égalité, mené.

S1 observé : « mène » contre « égalité » ; S2 observé : « mené » contre « égalité ». Mesures par équipe dans la fenêtre :
  M1 part de possession (ballon vivant et tenu) ; M2 joueurs de champ à 30 m ou moins de leur ligne de but ;
  M3 fautes commises par 10 min ; M4 part de temps de jeu effectif (ballon vivant, commune au match) ;
  M5 joueurs de champ à plus de 40 m de leur ligne de but ; M6 part du temps où le gardien est hors de sa surface.
Outillage seul : lecture de la trace, rien n'est changé dans le moteur.

Usage :
  .venv\\Scripts\\python.exe -m scripts.scenarios --debut 201 --matchs 10 --processus 10 --json s1.json
"""

from __future__ import annotations

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)

import argparse
import hashlib
import json
import math
import random
import statistics
import sys
import time
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts.graines_validation import check_series
from scripts.measure_v2 import AUDIT_SEED, TICK_S
from v2engine.geometry import in_penalty_area
from v2engine.trace import MatchTrace

DEFENSIVE_DEPTH_M = 30.0  # M2 : « joueurs dans ses 30 m » (docs/SCE_01_SCENARIOS.md, S1)
HIGH_PRESS_DEPTH_M = 40.0  # M5 : « joueurs à plus de 40 m de leur but » (S2)
HALF_MINUTES = 45.0
GROUPS = ("mène", "égalité", "mené")
METRICS = ("M1 possession", "M2 joueurs dans ses 30 m", "M3 fautes par 10 min", "M4 temps de jeu effectif",
           "M5 joueurs à plus de 40 m", "M6 gardien hors de sa surface")
MIN_PER_GROUP = 5  # critère d'arrêt (DEC-117) : moins de 5 équipes dans un groupe comparé, référence non lisible
Z_95 = 1.96
OTHER = {"home": "away", "away": "home"}


def window_start(trace: MatchTrace, played_from: float) -> float:
    """Minute moteur où la minute jouée `played_from` (2e période) commence : l'horloge du moteur compte le temps
    additionnel de la 1re période (`added_time.played_minute`)."""
    shown = trace.second_half_minute(played_from) if played_from > HALF_MINUTES else None  # chrono affiché (format-court/01)
    if shown is not None:
        return shown
    if played_from <= HALF_MINUTES or trace.second_half_start_minute is None:
        return played_from
    return trace.second_half_start_minute + played_from - HALF_MINUTES


def score_at(trace: MatchTrace, minute: float) -> dict[str, int]:
    """Buts de chaque équipe marqués avant la minute moteur `minute`."""
    score = {"home": 0, "away": 0}
    for goal in trace.goals:
        if goal.minute < minute:
            score[goal.team] += 1
    return score


def group_of(team: str, score: dict[str, int]) -> str:
    diff = score[team] - score[OTHER[team]]
    return "mène" if diff > 0 else "mené" if diff < 0 else "égalité"


def depth_from_own_goal(team: str, x: float, pitch_length: float) -> float:
    """Distance à sa propre ligne de but : `home` attaque vers x = longueur du terrain, défend x = 0, les deux périodes
    (même sens de jeu, l'écran retourne la scène)."""
    return x if team == "home" else pitch_length - x


def window_metrics(trace: MatchTrace, start: float, pitch_length: float) -> dict[str, dict[str, float]]:
    """M1 à M6 de chaque équipe sur la fenêtre [start, fin de la trace]."""
    team_of = {p.name: p.team for p in trace.ticks[0].players} if trace.ticks else {}
    points = [b for b in trace.ball_track if b.minute >= start]
    live = [b for b in points if not b.dead]
    held = [b for b in live if b.holder is not None and b.holder in team_of]
    ticks = [t for t in trace.ticks if t.minute >= start]
    end = max([b.minute for b in points] + [t.minute for t in ticks] + [start])
    duration = end - start
    out: dict[str, dict[str, float]] = {}
    for team in ("home", "away"):
        deep = high = keeper_out = 0
        for t in ticks:
            for p in t.players:
                if p.team != team:
                    continue
                if p.poste == "GK":
                    keeper_out += not in_penalty_area(OTHER[team], p.position)
                    continue
                depth = depth_from_own_goal(team, p.position.x, pitch_length)
                deep += depth <= DEFENSIVE_DEPTH_M
                high += depth > HIGH_PRESS_DEPTH_M
        n_ticks = len(ticks)
        fouls = sum(1 for f in trace.fouls if f.minute >= start and f.team == team)
        out[team] = {
            "M1 possession": sum(1 for b in held if team_of[b.holder] == team) / len(held) if held else math.nan,
            "M2 joueurs dans ses 30 m": deep / n_ticks if n_ticks else math.nan,
            "M3 fautes par 10 min": 10.0 * fouls / duration if duration > 0 else math.nan,
            "M4 temps de jeu effectif": len(live) / len(points) if points else math.nan,
            "M5 joueurs à plus de 40 m": high / n_ticks if n_ticks else math.nan,
            "M6 gardien hors de sa surface": keeper_out / n_ticks if n_ticks else math.nan,
        }
    return out


def match_record(k: int, trace: MatchTrace, played_from: float, pitch_length: float) -> dict:
    """Relevé d'un match : score à la minute jouée `played_from`, score final, groupe et mesures de chaque équipe."""
    start = window_start(trace, played_from)
    score = score_at(trace, start)
    metrics = window_metrics(trace, start, pitch_length)
    return {"indice": k, "domicile": trace.home, "extérieur": trace.away,
            "score à la fenêtre": [score["home"], score["away"]],
            "score final": [trace.home_goals, trace.away_goals],
            "début de la fenêtre (minute moteur)": round(start, 4),
            "équipes": [{"côté": team, "groupe": group_of(team, score), **metrics[team]} for team in ("home", "away")]}


def play(k: int, played_from: float) -> dict:
    """Joue le match d'indice `k` en entier (graine et affiche du banc) et renvoie son relevé."""
    import v2engine.match as match
    from ligue1sim.pitch_geometry import PITCH_LENGTH_M
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    random.seed(AUDIT_SEED + k)
    home, away = clubs[(2 * k) % len(clubs)], clubs[(2 * k + 1) % len(clubs)]
    trace = match.simulate_match(home, away, tick_seconds=TICK_S)
    return match_record(k, trace, played_from, PITCH_LENGTH_M)


def compare(records: Sequence[dict], group: str, reference: str = "égalité") -> dict:
    """Écart des moyennes `group` - `reference` pour chaque mesure, avec son IC à 95 % (approximation normale,
    indicatif sous une trentaine d'équipes). `lisible` : au moins `MIN_PER_GROUP` équipes de chaque côté (DEC-117)."""
    teams = [t for r in records for t in r["équipes"]]
    a = [t for t in teams if t["groupe"] == group]
    b = [t for t in teams if t["groupe"] == reference]
    out = {"groupe": group, "référence": reference, "équipes": len(a), "équipes de référence": len(b),
           "lisible": len(a) >= MIN_PER_GROUP and len(b) >= MIN_PER_GROUP, "mesures": {}}
    for m in METRICS:
        va = [t[m] for t in a if not math.isnan(t[m])]
        vb = [t[m] for t in b if not math.isnan(t[m])]
        if not va or not vb:
            continue
        ma, mb = statistics.fmean(va), statistics.fmean(vb)
        se = math.sqrt((statistics.variance(va) / len(va) if len(va) > 1 else 0.0)
                       + (statistics.variance(vb) / len(vb) if len(vb) > 1 else 0.0))
        diff = ma - mb
        ic = (diff - Z_95 * se, diff + Z_95 * se)
        out["mesures"][m] = {"moyenne": ma, "moyenne de référence": mb, "écart": diff, "ic95": list(ic),
                             "écart-type": statistics.stdev(va) if len(va) > 1 else 0.0,
                             "écart-type de référence": statistics.stdev(vb) if len(vb) > 1 else 0.0,
                             "verdict": "IC excluant 0" if ic[0] > 0 or ic[1] < 0 else "IC contenant 0"}
    return out


def fingerprint(records: Sequence[dict]) -> str:
    """Empreinte des relevés (déterminisme : deux séries identiques, même empreinte)."""
    return hashlib.sha256(json.dumps(list(records), sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def run_series(start: int, n_matches: int, processes: int, played_from: float) -> list[dict]:
    check_series(start, n_matches)
    indices = range(start, start + n_matches)
    if processes > 1:
        with ProcessPoolExecutor(max_workers=min(processes, n_matches)) as pool:
            return list(pool.map(play, indices, [played_from] * n_matches))
    return [play(k, played_from) for k in indices]


def report(records: Sequence[dict]) -> str:
    lines = []
    for r in records:
        groups = " / ".join(f"{t['côté']} {t['groupe']}" for t in r["équipes"])
        lines.append(f"  indice {r['indice']} : {r['domicile']} - {r['extérieur']}, {r['score à la fenêtre'][0]}-"
                     f"{r['score à la fenêtre'][1]} à la fenêtre, {r['score final'][0]}-{r['score final'][1]} final ; {groups}")
    for group in ("mène", "mené"):
        c = compare(records, group)
        label = "S1 observé" if group == "mène" else "S2 observé"
        lines.append(f"{label} : {group} ({c['équipes']}) contre égalité ({c['équipes de référence']}) ; "
                     f"{'lisible' if c['lisible'] else 'NON LISIBLE (moins de 5 équipes dans un groupe)'}")
        for m, v in c["mesures"].items():
            lines.append(f"  {m} : {v['moyenne']:.3f} contre {v['moyenne de référence']:.3f}, écart {v['écart']:+.3f} "
                         f"IC [{v['ic95'][0]:+.3f} ; {v['ic95'][1]:+.3f}] ({v['verdict']})")
    lines.append(f"empreinte : {fingerprint(records)}")
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--debut", type=int, default=201)
    parser.add_argument("--matchs", type=int, default=10)
    parser.add_argument("--processus", type=int, default=10)
    parser.add_argument("--de", type=float, default=85.0, help="minute jouée du début de la fenêtre")
    parser.add_argument("--json", help="fichier de sortie des relevés")
    args = parser.parse_args(argv)
    began = time.perf_counter()
    records = run_series(args.debut, args.matchs, args.processus, args.de)
    print(report(records))
    print(f"durée : {(time.perf_counter() - began) / 60.0:.1f} min")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump({"relevés": records, "S1": compare(records, "mène"), "S2": compare(records, "mené"),
                       "empreinte": fingerprint(records)}, f, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
