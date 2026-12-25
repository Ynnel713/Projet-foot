r"""Duel du porteur face au défenseur (V2, ticket v2-realisme/57d), moteur inchangé.

NE PLUS LIRE ses relevés postérieurs au 07/12/2026 : depuis le tacle glissé (`v2-realisme/L19`), le second appel de
`best_placed_tackler` par pas ferme toutes les confrontations ouvertes. Duels : `scripts/sonde_profils.py` (`L54c`).

Confrontation : une paire (porteur, défenseur de champ) à moins de `match.TACKLE_RADIUS_M` sur des pas consécutifs du
même porteur, lue dans `match.best_placed_tackler` (défenseurs que le moteur considère pour le tacle). Issue, au premier
événement décisif : dépossédé par tacle, faute, tacle raté (le porteur passe), dépossédé en conduite (le défenseur
prend le ballon perdu), sinon, à la sortie : ballon joué (le porteur a changé) ou passé sans tacle (le défenseur n'est
plus à portée, le porteur garde le ballon). Réussite du porteur : passé (tacle raté ou sans tacle) / (passé + dépossédé
+ faute). Tirs (penaltys exclus) : origine et, pour un tir « dribble », réception d'avant la conduite.

Repères réels R-duel (Opta Analyst, extraits) : réussite des dribbles 36,7 % (Premier League 2025-26) à 52 % (dix
saisons, joueurs d'au moins 10 tentatives) ; R-assist (`57c`) : 6,71 % et 14,09 %. Seuils validés le 04/12/2026
(ticket `.scratch/v2-realisme/issues/57d-*.md`).

Usage (PC) :
  relevé : .venv\Scripts\python.exe -m scripts.mesure_duels 100 --processus 10 --json f.json
  analyse : .venv\Scripts\python.exe -m scripts.mesure_duels --analyse f.json"""

from __future__ import annotations

import argparse
import json
import math
import random
import sys
import time
from concurrent.futures import ProcessPoolExecutor

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts.graines_validation import check_series
from scripts.mesure_conduite_surface import _bootstrap, _print
from scripts.mesure_defense_surface import ZONES, zone
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint
from v2engine import match

REAL_TAKE_ON = (0.367, 0.52)
REAL_SERVED, REAL_UNSERVED = 0.1409, 0.0671
SERVED = ("passe au sol", "passe en profondeur", "passe en retrait", "centre")
# seuils validés (ticket 57d)
CARRIER_EXCESS = 1.25
NO_ATTEMPT_SHARE = 0.50
UNSERVED_EXCESS = 1.25
STEP_GAP_S = 0.15  # deux appels à moins de 0,15 s : pas consécutifs (pas du moteur 0,1 s)
SECONDS_PER_MATCH = 120.0
PARALLEL_EFFICIENCY = 0.65

TACKLED, FOUL, MISSED, LOST, PLAYED, PASSED = (
    "dépossédé (tacle)", "faute", "passé (tacle raté)", "dépossédé (conduite)", "ballon joué", "passé (sans tacle)")
CARRIER_WINS = (MISSED, PASSED)
DEFENDER_WINS = (TACKLED, LOST, FOUL)


class DuelProbe:
    """Confrontations [zone, issue, tacle tenté] et tirs [origine, réception d'avant la conduite, but]."""

    def __init__(self) -> None:
        self.now = 0.0
        self.encounters: list[list] = []
        self.open: dict[str, dict] = {}  # défenseur -> confrontation ouverte
        self.holder: str | None = None
        self.last_call = -math.inf
        self.in_shot = False
        self.receptions: list[str | None] = []
        self.lost_alone = 0

    def _close(self, name: str, outcome: str) -> None:
        enc = self.open.pop(name)
        self.encounters.append([enc["zone"], outcome, enc["attempt"]])

    def _close_all(self, outcome: str) -> None:
        for name in list(self.open):
            self._close(name, outcome)

    def install(self):
        saved = {k: getattr(match, k) for k in ("_step_ball", "best_placed_tackler", "resolve_tackle",
                                                "_ball_won_at_contact", "long_touch_velocity", "occasion_quality",
                                                "_shot_origin")}

        def step_ball(ball, dt, players, now_s=0.0, *args, **kwargs):
            self.now = now_s
            return saved["_step_ball"](ball, dt, players, now_s, *args, **kwargs)

        def best_placed_tackler(holder, candidates, radius_m, *args, **kwargs):
            if holder.name != self.holder or self.now - self.last_call > STEP_GAP_S:
                self._close_all(PLAYED)  # porteur changé ou ballon parti entre-temps
                self.holder = holder.name
            self.last_call = self.now
            in_range = {p.name for p in candidates if p.team != holder.team and p.poste != "GK"
                        and holder.position.distance_to(p.position) < radius_m}
            for name in list(self.open):
                if name not in in_range:
                    self._close(name, PASSED)
            for name in in_range - set(self.open):
                self.open[name] = {"zone": zone(holder.team, holder.position), "attempt": False}
            return saved["best_placed_tackler"](holder, candidates, radius_m, *args, **kwargs)

        def resolve_tackle(tackler, holder, **kwargs):  # `sliding` : tacle glissé (v2-realisme/04j)
            result = saved["resolve_tackle"](tackler, holder, **kwargs)
            if tackler.name in self.open:
                self.open[tackler.name]["attempt"] = True
                self._close(tackler.name, TACKLED if result.won else FOUL if result.foul else MISSED)
            return result

        def ball_won_at_contact(ball, winner, holder, *args, **kwargs):  # ticket v2-realisme/L151 : contournement raté
            if winner.name in self.open:  # le tacle gagné est déjà clos par `resolve_tackle`
                self._close(winner.name, LOST)
            return saved["_ball_won_at_contact"](ball, winner, holder, *args, **kwargs)

        def long_touch_velocity(heading):  # perte pendant la rotation : touche trop longue, sans attribution (L151)
            self.lost_alone += 1
            return saved["long_touch_velocity"](heading)

        def occasion_quality(holder, goal, keeper, opponents, mates=()):  # coéquipiers : écrans (lot L36, 05k)
            self.in_shot = True  # appelée une fois par tir tracé, juste avant `_shot_origin` (`match._execute`)
            return saved["occasion_quality"](holder, goal, keeper, opponents, mates)

        def shot_origin(ball, shooter, set_piece):
            origin = saved["_shot_origin"](ball, shooter, set_piece)
            if self.in_shot:
                self.in_shot = False
                came = ball.came_from
                self.receptions.append(came[1] if origin == "dribble" and came is not None else None)
            return origin

        match._step_ball, match.best_placed_tackler, match.resolve_tackle = step_ball, best_placed_tackler, resolve_tackle
        match._ball_won_at_contact, match.long_touch_velocity = ball_won_at_contact, long_touch_velocity
        match.occasion_quality, match._shot_origin = occasion_quality, shot_origin

        def restore() -> None:
            for k, v in saved.items():
                setattr(match, k, v)
        return restore


def play(i: int, duration_minutes: float = 90.0, probe: bool = True) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    collector = DuelProbe()
    restore = collector.install() if probe else (lambda: None)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes)
    finally:
        restore()
    out = {"match": i, "affiche": f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}",
           "empreinte": fingerprint(trace)}
    if probe:
        collector._close_all(PLAYED)
        shots = [s for s in trace.shots if s.origin != "penalty"]
        assert len(shots) == len(collector.receptions), (len(shots), len(collector.receptions))
        out["confrontations"] = collector.encounters
        out["pertes sans confrontation"] = collector.lost_alone
        out["tirs"] = [[s.origin, r, s.outcome == "but"] for s, r in zip(shots, collector.receptions)]
    del trace
    return out


# --- agrégation -------------------------------------------------------------------------------------------------------

def _ratio(num: float, den: float) -> float:
    return num / den if den else math.nan


def _ci(results: list[dict], stat, fmt: str = "{:.1%}") -> tuple[str, tuple[float, float, float]]:
    value, low, high = _bootstrap(results, stat)
    return f"{fmt.format(value)} [{fmt.format(low)} ; {fmt.format(high)}]", (value, low, high)


def _encounters(results: list[dict], zones) -> list[list]:
    return [e for r in results for e in r["confrontations"] if e[0] in zones]


def carrier_success(rows: list[list]) -> float:
    decided = [e for e in rows if e[1] in CARRIER_WINS or e[1] in DEFENDER_WINS]
    return _ratio(sum(e[1] in CARRIER_WINS for e in decided), len(decided))


def duels(results: list[dict]) -> dict:
    out: dict = {"matchs": len(results)}
    n = max(1, len(results))
    last30 = ZONES[:2]
    verdicts = {}
    for label, zones in (("surface", (ZONES[0],)), ("30 derniers mètres (surface comprise)", last30),
                         ("milieu (35-70 m)", (ZONES[2],)), ("partout", tuple(ZONES))):
        rows = _encounters(results, zones)
        block: dict = {"confrontations par match": round(len(rows) / n, 1)}
        for outcome in (TACKLED, LOST, FOUL, MISSED, PASSED, PLAYED):
            block[f"part {outcome}"] = f"{_ratio(sum(e[1] == outcome for e in rows), len(rows)):.1%}"
        block["part sans tacle tenté (confrontations décidées)"], no_attempt = _ci(
            results, lambda rs, z=zones: (lambda d: _ratio(sum(not e[2] for e in d), len(d)))(
                [e for e in _encounters(rs, z) if e[1] != PLAYED]))
        block["réussite du tacle tenté"] = _ci(
            results, lambda rs, z=zones: (lambda t: _ratio(sum(e[1] == TACKLED for e in t), len(t)))(
                [e for e in _encounters(rs, z) if e[2]]))[0]
        text, success = _ci(results, lambda rs, z=zones: carrier_success(_encounters(rs, z)))
        block[f"réussite du porteur (repère {REAL_TAKE_ON[0]:.1%} à {REAL_TAKE_ON[1]:.0%})"] = text
        out[label] = block
        if zones == last30:
            verdicts["d"] = success[0] >= CARRIER_EXCESS * REAL_TAKE_ON[1] and success[1] > REAL_TAKE_ON[1]
            verdicts["t"] = no_attempt[0] >= NO_ATTEMPT_SHARE
    out["pertes en conduite sans confrontation, par match"] = round(
        sum(r["pertes sans confrontation"] for r in results) / n, 1)
    out["(d) le porteur gagne trop (65 %, IC au-dessus de 52 %)"] = bool(verdicts["d"])
    out["(t) le défenseur ne tente pas (au moins 50 % sans tacle)"] = bool(verdicts["t"])
    return out


def _shots(rs: list[dict], select) -> list[list]:
    return [s for r in rs for s in r["tirs"] if select(s)]


def strict_unserved(s: list) -> bool:
    """Tir non assisté au sens d'Opta : récupération, rebond, ou conduite après une récupération ou un rebond."""
    return s[0] in ("récupération", "rebond") or (s[0] == "dribble" and s[1] not in SERVED)


def shots(results: list[dict]) -> dict:
    out: dict = {}
    conversion = lambda select: (lambda rs: (lambda p: _ratio(sum(s[2] for s in p), len(p)))(_shots(rs, select)))  # noqa: E731
    groups = (("conduite après une passe", lambda s: s[0] == "dribble" and s[1] in SERVED),
              ("conduite après une récupération ou un rebond", lambda s: s[0] == "dribble" and s[1] not in SERVED),
              ("non servis au sens strict (repère 6,71 %)", strict_unserved),
              ("servis au sens d'Opta, conduite après une passe comprise (repère 14,09 %)",
               lambda s: s[0] in SERVED or (s[0] == "dribble" and s[1] in SERVED)))
    open_play = lambda s: s[0] != "coup franc"  # noqa: E731
    total = sum(len(_shots([r], open_play)) for r in results)
    for label, select in groups:
        count = sum(len(_shots([r], select)) for r in results)
        out[label] = (f"{_ci(results, conversion(select))[0]} (n = {count}, "
                      f"{_ratio(count, total):.1%} des tirs en jeu ouvert)")
    _, (value, low, _) = _ci(results, conversion(strict_unserved))
    out["non servis au sens strict / repère"] = f"{value / REAL_UNSERVED:.2f}"
    out["(u') non servis au sens strict trop efficaces (1,25 fois, IC au-dessus de 6,71 %)"] = bool(
        value >= UNSERVED_EXCESS * REAL_UNSERVED and low > REAL_UNSERVED)
    _, (value, _, _) = _ci(results, conversion(groups[3][1]))
    out["servis au sens d'Opta / repère"] = f"{value / REAL_SERVED:.2f}"
    return out


def analyse(results: list[dict]) -> dict:
    return {"duels": duels(results), "tirs": shots(results)}


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=10)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--json")
    parser.add_argument("--analyse", help="JSON d'un relevé de ce script")
    args = parser.parse_args(argv)
    if args.analyse:
        with open(args.analyse, encoding="utf-8") as f:
            _print(analyse(json.load(f)["matchs"]))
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
