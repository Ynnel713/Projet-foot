r"""Tableau de bord d'effet écran (ticket methode/ECRAN-01, DEC-258) : ce qu'un spectateur verrait, lu sur les seules
positions affichées (une image toutes les 0,5 s, comme `api/routers/v2.py`), jamais sur les rôles internes du moteur. Le
même script mesure donc un ancien moteur et le candidat. Lecture seule, aucun tirage.

1. Course inutile après une passe : mètres courus par match par les défenseurs de champ, à 4 m/s ou plus, vers un ballon
   de passe qui s'éloigne d'eux (cap à 30° du ballon au plus), quand la passe arrive et qu'ils finissent à plus de 5 m du
   receveur. Hausse : dégradation. Proxy : le repli normal derrière une passe vers l'avant y compte aussi ; la part partie
   à 2 m ou moins du ballon (l'adversaire collé au passeur qui part derrière la passe) est donnée en information, comme la
   part sans arrivée (le joueur n'est à 2 m ou moins du ballon à aucun moment des 2 s qui suivent la réception) : le reste
   finit en pressing, une baisse peut donc aussi venir de pressings perdus.
3. Attaquant laissé seul : part des attaquants sans ballon, à 25 m du but ou moins, sans défenseur de champ à moins de 5 m.
   Hausse : dégradation. Information : la même part sans les positions de hors-jeu (près de la moitié des attaquants
   seuls du moteur du 24/12/2026, laissés seuls à raison) ; réceptions à 40 m ou moins sans défenseur à moins de 5 m,
   suivies d'un tir de l'équipe en 5 s, par match (sens non établi : le réel en a peut-être plus).

Deux indicateurs essayés n'ont pas retrouvé leur défaut connu et sont sortis du tableau (ticket methode/ECRAN-01, dette D-84) :
porteur dévié par son adversaire, hésitation. Le délai de réaction, simple information, est sorti parce qu'il est hors de la
fourchette écrite d'avance. Leur code est gardé avec les relevés (`.scratch/methode/mesures/ecran01_sonde_complete.py`).

Seuils de lecture, jamais des constantes du moteur.

Usage : `jouer` à la racine du moteur à mesurer (copie de travail d'une autre révision comprise), le reste dans le dépôt :
  C:\simulafoot\.venv\Scripts\python.exe C:\simulafoot\scripts\tableau_ecran.py jouer 100 --debut 0 --processus 18 --json f.json
  .venv\Scripts\python.exe -m scripts.tableau_ecran comparer avant.json apres.json   (0-39.json,40-99.json : fichiers réunis)
  .venv\Scripts\python.exe -m scripts.tableau_ecran lire f.json"""

from __future__ import annotations

import os
import sys

for _variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):  # `scripts.processus`, absent des vieux moteurs
    os.environ.setdefault(_variable, "1")
sys.path.insert(0, os.getcwd())  # le moteur mesuré est celui du dossier courant
sys.path.insert(1, os.path.join(os.getcwd(), "src"))

import argparse  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import random  # noqa: E402
import statistics  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

AUDIT_SEED = 20260923  # graines du banc (`scripts.measure_v2`)
STEP_S = 0.1  # pas du moteur
SHOWN = 5  # une image affichée tous les 5 pas (`api/routers/v2.py`, `_RECORD_EVERY`)
IMAGE_S = STEP_S * SHOWN
LENGTH_M, WIDTH_M = 105.0, 68.0
RUN_MPS, CHASE_DEG, ARRIVED_M, TIGHT_M, REACH_S = 4.0, 30.0, 5.0, 2.0, 2.0  # 1
FREE_M, BOX_M, SHOT_ZONE_M, SHOT_S, KEEP_STEPS = 5.0, 25.0, 40.0, 5.0, 3  # 3
LEVEL_M = 0.3  # à hauteur, pas hors-jeu (`v2engine/offside.py`, `OFFSIDE_TOLERANCE_M`)
CASES = 40  # cas gardés par match et par indicateur, pour la relecture à la main


def angle(u, v) -> float:
    """Angle (degrés) entre deux vecteurs ; 0 si l'un est nul."""
    n = math.hypot(*u) * math.hypot(*v)
    return math.degrees(math.acos(max(-1.0, min(1.0, (u[0] * v[0] + u[1] * v[1]) / n)))) if n > 1e-12 else 0.0


def sub(a, b):
    return a[0] - b[0], a[1] - b[1]


def gap(a, b) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


class Film:
    """Un match filmé : positions à chaque pas, porteur, ballon mort. `teams`, `keepers` par rang de joueur."""

    def __init__(self, names, teams, keepers) -> None:
        self.names, self.teams, self.keepers = list(names), list(teams), list(keepers)
        self.pos: list[tuple] = []  # par pas : ((x, y), ...) par rang
        self.ball: list[tuple[float, float]] = []
        self.holder: list[int | None] = []
        self.dead: list[bool] = []
        self.shots: list[tuple[int, str]] = []  # (pas, équipe)

    def add(self, positions, ball, holder: str | None, dead: bool) -> None:
        self.pos.append(tuple(positions))
        self.ball.append(ball)
        self.holder.append(self.names.index(holder) if holder is not None else None)
        self.dead.append(dead)

    def field(self, team: str, same: bool) -> list[int]:
        return [k for k, t in enumerate(self.teams) if (t == team) is same and not self.keepers[k]]

    def goal(self, team: str) -> tuple[float, float]:
        """But attaqué par `team` : le moteur garde le même sens de jeu tout le match."""
        return (LENGTH_M if team == "home" else 0.0), WIDTH_M / 2.0

    def passes(self) -> list[tuple[int, int, int, int]]:
        """Ballons partis d'un joueur et arrivés à un coéquipier : (pas du départ, pas de l'arrivée, passeur, receveur)."""
        out, last, left = [], None, None
        for n, (h, dead) in enumerate(zip(self.holder, self.dead)):
            if dead:
                last = left = None
            elif h is None:
                left = n if left is None and last is not None else left
            else:
                if last is not None and h != last and self.teams[h] == self.teams[last]:
                    out.append((left if left is not None else n, n, last, h))
                last, left = h, None
        return out


def reaches_ball(film: Film, k: int, end: int) -> bool:
    """Le joueur `k` est à `TIGHT_M` ou moins du ballon dans les `REACH_S` qui suivent la réception, ballon en jeu."""
    for n in range(end, min(end + round(REACH_S / STEP_S), len(film.pos) - 1) + 1):
        if film.dead[n]:
            return False
        if gap(film.pos[n][k], film.ball[n]) <= TIGHT_M:
            return True
    return False


def useless_runs(film: Film, cases: list) -> tuple[float, float, float]:
    """Mètres courus pour rien ; dont ceux des défenseurs à `TIGHT_M` ou moins du ballon au départ de la passe ; dont ceux
    des défenseurs qui n'arrivent pas au ballon ensuite."""
    metres = tight = lost = 0.0
    for start, end, _, receiver in film.passes():
        there = film.pos[end][receiver]
        chasers = [k for k in film.field(film.teams[receiver], same=False) if gap(film.pos[end][k], there) > ARRIVED_M]
        first = -(-start // SHOWN) * SHOWN
        for n in range(first, end - SHOWN + 1, SHOWN):  # images entières du vol
            b0, b1 = film.ball[n], film.ball[n + SHOWN]
            for k in chasers:
                p, q = film.pos[n][k], film.pos[n + SHOWN][k]
                run = sub(q, p)
                if (math.hypot(*run) >= RUN_MPS * IMAGE_S and gap(q, b1) > gap(p, b0)
                        and angle(run, sub(b0, p)) <= CHASE_DEG):
                    metres += math.hypot(*run)
                    tight += math.hypot(*run) * (gap(film.pos[start][k], film.ball[start]) <= TIGHT_M)
                    lost += math.hypot(*run) * (not reaches_ball(film, k, end))
                    cases.append([round(n * STEP_S, 1), film.names[k], round(gap(p, b0), 1), round(gap(q, b1), 1),
                                  round(math.hypot(*run) / IMAGE_S, 1), round(gap(film.pos[end][k], there), 1)])
    return metres, tight, lost


def offside(film: Film, n: int, k: int) -> bool:
    """Position de hors-jeu (loi 11), lue sur les seules positions affichées."""
    goal_x = film.goal(film.teams[k])[0]
    to_line = [abs(goal_x - p[0]) for p in film.pos[n]]
    second_last = sorted(d for d, team in zip(to_line, film.teams) if team != film.teams[k])[1]  # gardien compris
    return to_line[k] < LENGTH_M / 2 and to_line[k] < min(abs(goal_x - film.ball[n][0]), second_last) - LEVEL_M


def alone_near_goal(film: Film, cases: list) -> tuple[int, int, int, int]:
    """Attaquants-instants seuls, attaquants-instants, puis les deux mêmes sans les positions de hors-jeu."""
    alone = total = alone_on = total_on = 0
    team = None
    for n in range(0, len(film.pos), SHOWN):
        h = film.holder[n]
        team = None if film.dead[n] else film.teams[h] if h is not None else team
        if team is None:
            continue
        goal, rivals = film.goal(team), film.field(team, same=False)
        for k in film.field(team, same=True):
            p = film.pos[n][k]
            if k == h or gap(p, goal) > BOX_M:
                continue
            near = min(gap(p, film.pos[n][r]) for r in rivals)
            onside = not offside(film, n, k)
            total += 1
            total_on += onside
            if near >= FREE_M:
                alone += 1
                alone_on += onside
                cases.append([round(n * STEP_S, 1), film.names[k], round(gap(p, goal), 1), round(near, 1)])
    return alone, total, alone_on, total_on


def free_then_shot(film: Film, cases: list) -> int:
    found, used = 0, set()
    for _, n, _, k in film.passes():
        team, p = film.teams[k], film.pos[n][k]
        if film.keepers[k] or gap(p, film.goal(team)) > SHOT_ZONE_M or film.holder[n:n + KEEP_STEPS] != [k] * KEEP_STEPS:
            continue
        near = min(gap(p, film.pos[n][r]) for r in film.field(team, same=False))
        if near < FREE_M:
            continue
        shot = next((s for s, t in film.shots if t == team and n <= s <= n + SHOT_S / STEP_S), None)
        if shot is None or shot in used or any(film.dead[n:shot]) or any(
                h is not None and film.teams[h] != team for h in film.holder[n:shot]):
            continue
        used.add(shot)  # un tir ne compte qu'une fois
        found += 1
        cases.append([round(n * STEP_S, 1), film.names[k], round(near, 1), round((shot - n) * STEP_S, 1)])
    return found


def read(film: Film) -> dict:
    cases: dict[str, list] = {c: [] for c in ("1", "3", "tir")}
    chased, tight, lost = useless_runs(film, cases["1"])
    alone, near, alone_on, near_on = alone_near_goal(film, cases["3"])
    return {"course inutile (m)": chased, "dont collés (m)": tight, "sans arrivée (m)": lost,
            "passes arrivées": len(film.passes()), "seuls": alone, "attaquants": near, "seuls en jeu": alone_on, "attaquants en jeu": near_on,
            "réception libre puis tir": free_then_shot(film, cases["tir"]), "tirs": len(film.shots),
            "cas": {c: v[:: max(1, len(v) // CASES)][:CASES] for c, v in cases.items()}}


HAUSSE = "hausse"
ROWS = (  # nom, valeur d'un match, sens de la dégradation (None : information)
    ("1. Course inutile après une passe (m par match)", lambda m: m["course inutile (m)"], HAUSSE),
    ("3. Attaquant seul à 25 m du but ou moins (part, %)",
     lambda m: 100.0 * m["seuls"] / m["attaquants"] if m["attaquants"] else None, HAUSSE),
    ("info. Course inutile partie à 2 m ou moins du ballon (m par match)", lambda m: m["dont collés (m)"], None),
    ("info. Course inutile sans arrivée au ballon en 2 s (m par match)", lambda m: m["sans arrivée (m)"], None),
    ("info. Attaquant seul, hors-jeu exclus (part, %)",
     lambda m: 100.0 * m["seuls en jeu"] / m["attaquants en jeu"] if m["attaquants en jeu"] else None, None),
    ("info. Réception libre puis tir en 5 s (par match)", lambda m: float(m["réception libre puis tir"]), None),
    ("info. Passes arrivées", lambda m: float(m["passes arrivées"]), None),
)


def play(i: int, duration_minutes: float = 90.0) -> dict:
    from ligue1sim.clubs import load_clubs
    from ligue1sim.season import CLUBS_PATH
    from v2engine import match
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    random.seed(AUDIT_SEED + i)
    box: dict = {}

    def observer(now_s, players, ball, scoring_team) -> None:
        if "film" not in box:
            box["film"] = Film([p.name for p in players], [p.team for p in players], [p.poste == "GK" for p in players])
            box["seen"] = 0
        film, by_name = box["film"], {p.name: p for p in players}
        dead = getattr(ball, "restart", None) is not None or getattr(ball, "set_piece", None) is not None
        if box["trace"].second_half_start_minute is not None and "pause" not in box:
            box["pause"] = dead = True  # reprise : joueurs replacés d'un coup, engagement joué dans le même pas
        film.add([(by_name[n].position.x, by_name[n].position.y) for n in film.names],
                 (ball.position.x, ball.position.y), ball.holder, dead)
        shots = box["trace"].shots
        film.shots += [(len(film.pos) - 1, s.team) for s in shots[box["seen"]:]]
        box["seen"] = len(shots)
    started = time.perf_counter()
    trace = match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], tick_seconds=STEP_S,
                                 duration_minutes=duration_minutes, observer=observer, on_start=lambda t: box.update(trace=t))
    return {"match": i, "score": [trace.home_goals, trace.away_goals], "secondes": round(time.perf_counter() - started, 1),
            **read(box["film"])}


def values(series: dict, extract) -> dict[int, float]:
    return {m["match"]: v for m in series["matchs"] if (v := extract(m)) is not None}


def show(series: dict) -> str:
    out = [f"{len(series['matchs'])} matchs, moteur {series['moteur']}"]
    for name, extract, _ in ROWS:
        v = list(values(series, extract).values())
        half = 1.96 * statistics.stdev(v) / len(v) ** 0.5 if len(v) > 1 else float("nan")
        out.append(f"{name} : {statistics.fmean(v):.2f} ± {half:.2f}" if v else f"{name} : aucun cas")
    return "\n".join(out)


def compare(before: dict, after: dict) -> list[dict]:
    """Écart apparié par graine ; bande max(± 5 %, ± 1,96·SE), comme la batterie de `docs/agents/portes.md`."""
    if sorted(m["match"] for m in before["matchs"]) != sorted(m["match"] for m in after["matchs"]):
        raise ValueError("séries non appariées : graines différentes")
    rows = []
    for name, extract, worse in ROWS:
        a, b = values(before, extract), values(after, extract)
        seeds = sorted(set(a) & set(b))
        if len(seeds) < 2:
            rows.append({"nom": name, "verdict": "non lu", "n": len(seeds)})
            continue
        gaps = [b[g] - a[g] for g in seeds]
        ref, diff = statistics.fmean(a[g] for g in seeds), statistics.fmean(gaps)
        half = 1.96 * statistics.stdev(gaps) / len(gaps) ** 0.5
        band = max(0.05 * abs(ref), half)
        verdict = "information" if worse is None else "dans la bande" if abs(diff) <= band else \
            "dégradé" if diff > 0 else "amélioré"
        rows.append({"nom": name, "avant": ref, "après": ref + diff, "écart": diff, "demi-intervalle": half,
                     "bande": band, "n": len(seeds), "verdict": verdict})
    return rows


def render(rows: list[dict]) -> str:
    out = ["| Effet à l'écran | Avant | Après | Écart [IC 95 %] | Bande | Matchs | Lecture |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        if r["verdict"] == "non lu":
            out.append(f"| {r['nom']} | — | — | — | — | {r['n']} | non lu |")
            continue
        out.append(f"| {r['nom']} | {r['avant']:.2f} | {r['après']:.2f} | {r['écart']:+.2f} "
                   f"[{r['écart'] - r['demi-intervalle']:+.2f} ; {r['écart'] + r['demi-intervalle']:+.2f}] | "
                   f"± {r['bande']:.2f} | {r['n']} | {r['verdict']} |")
    return "\n".join(out)


def _load(paths: str) -> dict:
    """Une série, ou plusieurs fichiers du même moteur réunis (chemins séparés par des virgules)."""
    parts = []
    for path in paths.split(","):
        with open(path, encoding="utf-8") as f:
            parts.append(json.load(f))
    out = {"moteur": parts[0]["moteur"], "matchs": [m for p in parts for m in p["matchs"]]}
    if len({p["moteur"] for p in parts}) > 1 or len({m["match"] for m in out["matchs"]}) < len(out["matchs"]):
        raise ValueError("fichiers à réunir : moteurs différents ou graines en double")
    return out


def main(argv: list[str] | None = None) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    sub_parsers = parser.add_subparsers(dest="action", required=True)
    p = sub_parsers.add_parser("jouer")
    p.add_argument("matchs", type=int)
    p.add_argument("--debut", type=int, default=0)
    p.add_argument("--processus", type=int, default=18)
    p.add_argument("--json", required=True)
    sub_parsers.add_parser("lire").add_argument("serie")
    p = sub_parsers.add_parser("comparer")
    p.add_argument("avant")
    p.add_argument("apres")
    args = parser.parse_args(argv)
    if args.action == "comparer":
        print(render(compare(_load(args.avant), _load(args.apres))))
        return
    if args.action == "lire":
        print(show(_load(args.serie)))
        return
    from v2engine import match
    series = {"moteur": os.path.dirname(os.path.dirname(os.path.abspath(match.__file__))), "matchs": []}
    started = time.perf_counter()
    with ProcessPoolExecutor(max(1, min(args.processus, args.matchs))) as pool:
        for m in pool.map(play, range(args.debut, args.debut + args.matchs)):
            series["matchs"].append(m)
            if len(series["matchs"]) % 18 == 0:
                print(f"{len(series['matchs'])}/{args.matchs} en {(time.perf_counter() - started) / 60:.1f} min", flush=True)
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump(series, f, ensure_ascii=False)
    print(show(series))


if __name__ == "__main__":
    main()
