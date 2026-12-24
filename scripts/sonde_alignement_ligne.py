r"""Alignement en profondeur de la dernière ligne (V2, ticket v2-realisme/L54a, ligne 18 de la porte 2), moteur inchangé.

Lecture seule, sans tirage : observateur du match et enveloppe de `match.pass_launch` et `match._play_restart`.

- Écart d'alignement (m) : distance à son but médiane des défenseurs de métier (`BACKS`) moins celle du plus reculé
  d'entre eux, sur les positions réelles. Relevé toutes les `STEP_S`, ballon en jeu, tenu par un joueur adverse, à plus
  de `FAR_M` du but défendu ; en deçà, valeur à part (information : la règle du `L191` y change la place). La médiane
  tolère la sortie d'un central. Aucun rôle interne du moteur dans la définition.
- Indicateur direct (information, DEC-185 point 6) : à chaque passe du jeu (remises exclues), attaquants que le
  défenseur de champ le plus reculé est seul à garder en jeu : devant le ballon, dans la moitié défendue, au-delà de la
  tolérance du hors-jeu derrière l'avant-dernier défenseur de champ, pas derrière le plus reculé.

`FAR_M` et `STEP_S` sont des réglages d'instrument, pas des constantes produit ; pas de repère réel trouvé.

Usage (PC) : .venv\Scripts\python.exe -m scripts.sonde_alignement_ligne 100 --processus 18 --json f.json
  cas à vérifier à la main : ... -m scripts.sonde_alignement_ligne 1 --cas 10"""

from __future__ import annotations

import argparse
import json
import random
import statistics
import time
from concurrent.futures import ProcessPoolExecutor

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)
from ligue1sim.clubs import load_clubs
from scripts.measure_v2 import AUDIT_SEED, CLUBS_PATH
from scripts.mesure_passes_contrees import fingerprint
from v2engine import match
from v2engine.geometry import PITCH_LENGTH_M
from v2engine.offside import OFFSIDE_TOLERANCE_M

BACKS = frozenset({"DC", "LB", "RB", "LWB", "RWB"})
FAR_M = 25.0
STEP_S = 0.5


def depth(team: str, x: float) -> float:
    """Distance à son propre but (domicile défend x = 0)."""
    return x if team == "home" else PITCH_LENGTH_M - x


def spread(depths: list[float]) -> float | None:
    """Médiane moins le plus reculé ; None à moins de trois défenseurs."""
    return statistics.median(depths) - min(depths) if len(depths) >= 3 else None


def kept_onside(defenders: list[float], attackers: list[float], ball: float) -> int:
    """Attaquants que le défenseur de champ le plus reculé est seul à garder en jeu (distances au but défendu)."""
    last, second = sorted(defenders)[:2]
    limit = min(second, ball, PITCH_LENGTH_M / 2.0)
    return sum(last - OFFSIDE_TOLERANCE_M <= a < limit - OFFSIDE_TOLERANCE_M for a in attackers)


class Probe:
    def __init__(self, keep_cases: bool = False) -> None:
        self.players = ()
        self.last_s = -1e9
        self.far: list[float] = []
        self.near: list[float] = []
        self.passes = self.passes_kept = self.kept = 0
        self.restart = False
        self.cases: list[dict] | None = [] if keep_cases else None

    def __call__(self, now_s, players, ball, scoring_team) -> None:
        self.players = players
        if now_s - self.last_s < STEP_S - 1e-9 or ball.restart is not None or ball.set_piece is not None:
            return
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        if holder is None:
            return
        self.last_s = now_s
        team = "away" if holder.team == "home" else "home"
        backs = [p for p in players if p.team == team and p.poste in BACKS]
        value = spread([depth(team, p.position.x) for p in backs])
        if value is None:
            return
        away = depth(team, ball.position.x)
        (self.far if away > FAR_M else self.near).append(value)
        if self.cases is not None:
            self.cases.append({"t": round(now_s, 1), "équipe": team, "ballon": round(away, 2), "écart": round(value, 2),
                               "défenseurs": {f"{p.name} ({p.poste})": round(depth(team, p.position.x), 2)
                                              for p in backs}})

    def launch(self, real):
        def pass_launch(passer, *args, **kwargs):
            if not self.restart and self.players:
                team = "away" if passer.team == "home" else "home"
                own = [depth(team, p.position.x) for p in self.players if p.team == team and p.poste != "GK"]
                rivals = [depth(team, p.position.x) for p in self.players
                          if p.team == passer.team and p.poste != "GK" and p.name != passer.name]
                if len(own) >= 2:
                    kept = kept_onside(own, rivals, depth(team, passer.position.x))
                    self.passes += 1
                    self.passes_kept += kept > 0
                    self.kept += kept
            return real(passer, *args, **kwargs)
        return pass_launch

    def restart_wrap(self, real):
        def play_restart(*args, **kwargs):
            self.restart = True
            try:
                return real(*args, **kwargs)
            finally:
                self.restart = False
        return play_restart


def play(i: int, duration_minutes: float = 90.0, keep_cases: bool = False) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe(keep_cases)
    real = match.pass_launch, match._play_restart
    match.pass_launch, match._play_restart = probe.launch(real[0]), probe.restart_wrap(real[1])
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes, observer=probe)
    finally:
        match.pass_launch, match._play_restart = real
    mean = lambda v: statistics.fmean(v) if v else None  # noqa: E731
    return {"match": i, "affiche": f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}",
            "empreinte": fingerprint(trace), "écart d'alignement (m)": mean(probe.far), "relevés": len(probe.far),
            "écart d'alignement, ballon à 25 m ou moins (m)": mean(probe.near), "relevés à 25 m ou moins": len(probe.near),
            "passes": probe.passes, "passes avec attaquant gardé en jeu par le plus reculé seul": probe.passes_kept,
            "attaquants gardés en jeu par le plus reculé seul": probe.kept,
            **({"cas": probe.cases} if keep_cases else {})}


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--json")
    parser.add_argument("--cas", type=int, default=0, help="affiche N relevés répartis dans le match (contrôle à la main)")
    args = parser.parse_args(argv)
    if args.cas:
        cases = play(args.debut, keep_cases=True)["cas"]
        for k in range(args.cas):
            print(json.dumps(cases[(2 * k + 1) * len(cases) // (2 * args.cas)], ensure_ascii=False))
        return
    started = time.perf_counter()
    with ProcessPoolExecutor(max(1, min(args.processus, args.matchs))) as pool:
        results = list(pool.map(play, range(args.debut, args.debut + args.matchs)))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump({"matchs": results}, f, ensure_ascii=False)
    for key in ("écart d'alignement (m)", "écart d'alignement, ballon à 25 m ou moins (m)"):
        print(f"{key} : {statistics.fmean(r[key] for r in results if r[key] is not None):.3f}")
    passes = sum(r["passes"] for r in results)
    kept = sum(r["passes avec attaquant gardé en jeu par le plus reculé seul"] for r in results)
    print(f"passes avec un attaquant gardé en jeu par le plus reculé seul : {kept / passes:.3%} ({kept} sur {passes})")
    print(f"durée (min) : {(time.perf_counter() - started) / 60.0:.1f}")


if __name__ == "__main__":
    main()
