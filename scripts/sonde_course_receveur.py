r"""Course du receveur pendant la passe : élan du départ, ou correction une fois le ballon parti ? (V2, ticket v2-realisme/L190b).

Moteur inchangé, lecture seule. Mêmes passes que `scripts.sonde_espace_receveur` (`L190a`), avec la place du receveur juste avant le
départ. Contrat, définitions et seuils : fiche du ticket ; aucun n'est une constante du moteur. Une passe = une ligne (`COLUMNS`),
calculée par la même fonction `run` au moteur et sur les 20 matchs réels SkillCorner.

Usage :
  uv run python -m scripts.sonde_course_receveur jouer 36 --debut N --processus 4 --json moteur.json
  uv run python -m scripts.sonde_course_receveur reel --processus 4 --json reel.json
  uv run python -m scripts.sonde_course_receveur reunir a.json b.json --json moteur.json
  uv run python -m scripts.sonde_course_receveur lire --moteur moteur.json --reel reel.json"""

from __future__ import annotations

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)

import argparse
import math
import time
from collections import deque
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from scripts import sonde_espace_receveur as se
from scripts import suivi_reel as sr
from scripts.graines_validation import check_series
from v2engine import match

WINDOWS = (3, 5)  # images de 0,1 s avant le départ, pour lire la vitesse
STEPS = 40  # points du trajet où la direction est lue
HISTORY = 300  # pas gardés : une passe plus longue que 30 s n'est pas lue
FADE_S = 1.0  # élan qui s'éteint, sans vote
GAP_M, HALF, LOW, COVERED = 1.0, 0.50, 0.30, 0.80
CORRECTION, MOMENTUM, UNCLEAR, UNREAD = "correction", "élan", "ambigu", "aucun verdict"
RUNNING, AIMING, SHARED = "course du receveur", "visée de la passe", "part non tranchée"
COLUMNS = ("durée", "écart", "tiers", "rapprochement", "élan 3", "élan 5", "axe 3", "axe 5", "vers le passeur", "élan vers le passeur", "vitesse",
           "vu", "adversaire vu")
C = {name: k for k, name in enumerate(COLUMNS)}
AIMS = ("visé, axe", "visé, travers", "pris avant")  # moteur seul, voir `against_aim`


def closing(start: se.Man, end: se.Man, a: se.Man, b: se.Man) -> tuple[float, float]:
    """Direction moyenne, de `start` à `end`, qui rapproche d'un adversaire placé en `a` au départ et en `b` à la réception.

    Son produit par le déplacement est la part du receveur de `sonde_espace_receveur.facts`."""
    x = y = 0.0
    for k in range(STEPS):
        share = (k + 0.5) / STEPS
        px, py = start.x + (end.x - start.x) * share, start.y + (end.y - start.y) * share
        for foe in (a, b):
            d = math.hypot(foe.x - px, foe.y - py)
            if d > 0.0:
                x, y = x + (foe.x - px) / d, y + (foe.y - py) / d
    return x / (2 * STEPS), y / (2 * STEPS)


def run(passer: str, receiver: str, past: dict[int, dict[str, se.Man]], before: dict[str, se.Man], after: dict[str, se.Man],
        flight_s: float) -> list[float] | None:
    """Une passe reçue (`COLUMNS`) ; `past` : photo prise `WINDOWS` images avant le départ. None s'il manque quelqu'un."""
    if passer not in before or receiver not in before or receiver not in after or any(receiver not in past.get(w, {}) for w in WINDOWS):
        return None
    start, end, server = before[receiver], after[receiver], before[passer]
    foes0, foes1 = se.rivals(before, start.team), se.rivals(after, start.team)
    last = se.nearest(end, foes1) if foes1 else None
    if last not in foes0:
        return None
    a, b = foes0[last], foes1[last]
    total = ((se.gap(start, a) - se.gap(end, a)) + (se.gap(start, b) - se.gap(end, b))) / 2.0
    ux, uy = closing(start, end, a, b)
    speed = {w: ((start.x - past[w][receiver].x) * se.FRAMES_PER_S / w, (start.y - past[w][receiver].y) * se.FRAMES_PER_S / w) for w in WINDOWS}
    drift = {w: (vx * ux + vy * uy) * flight_s for w, (vx, vy) in speed.items()}
    path = max(se.gap(server, end), 1e-9)
    lx, ly = (end.x - server.x) / path, (end.y - server.y) / path  # ligne du ballon : du passeur au départ au receveur à la réception
    along = {w: ((end.x - start.x - vx * flight_s) * lx + (end.y - start.y - vy * flight_s) * ly) * (ux * lx + uy * ly)
             for w, (vx, vy) in speed.items()}
    apart = max(se.gap(start, server), 1e-9)
    sx, sy = (server.x - start.x) / apart, (server.y - start.y) / apart  # vers le passeur, à sa place du départ
    vx, vy = speed[WINDOWS[0]]
    seen = start.seen and end.seen and all(past[w][receiver].seen for w in WINDOWS)
    return [round(v, 3) for v in (flight_s, apart, se.third(start), total, drift[3], drift[5], along[3], along[5], (end.x - start.x) * sx + (end.y - start.y) * sy,
                                  (vx * sx + vy * sy) * flight_s, math.hypot(vx, vy), seen, a.seen and b.seen)]


def against_aim(start: se.Man, server: se.Man, end: se.Man, velocity: tuple[float, float], flight_s: float, aim: tuple[float, float]) -> list[float]:
    """Point visé par la passe, le long de la ligne du ballon et en travers, depuis la place où son élan menait le receveur ; et de
    combien il a pris le ballon avant ce point (négatif : après)."""
    path = max(se.gap(server, end), 1e-9)
    lx, ly = (end.x - server.x) / path, (end.y - server.y) / path
    dx, dy = aim[0] - start.x - velocity[0] * flight_s, aim[1] - start.y - velocity[1] * flight_s
    return [round(v, 3) for v in (dx * lx + dy * ly, abs(dx * ly - dy * lx), (aim[0] - end.x) * lx + (aim[1] - end.y) * ly)]


# --- sonde du moteur --------------------------------------------------------------------------------------------------------

class RunProbe(se.PassProbe):
    """Les passes du `L190a`, avec les places des joueurs à chaque pas pour lire la course du receveur avant le départ."""

    def __init__(self, seed: int, keep_cases: bool = False) -> None:
        super().__init__(seed, keep_cases)
        self.runs: list[list[float]] = []
        self.unread = 0  # receveur ou adversaire inconnu avant la passe
        self.past: deque = deque(maxlen=HISTORY)
        self.aims: list[list[float]] = []  # passes reçues par le joueur visé
        self.aim: tuple[float, float] | None = None  # point visé de la dernière passe, tel que le match l'a tiré

    def install(self):
        restore, real_launch = super().install(), match.pass_launch

        def launch(*args, **kwargs):
            velocity, aim = real_launch(*args, **kwargs)
            self.aim = (aim.x, aim.y)
            return velocity, aim
        match.pass_launch = launch

        def undo() -> None:
            match.pass_launch = real_launch
            restore()
        return undo

    def settle(self, holder, men, now_s) -> None:
        passer, target, before, start_s = self.open
        known = len(self.rows)
        super().settle(holder, men, now_s)
        if len(self.rows) > known:
            photos = {round((start_s - t) * se.FRAMES_PER_S): m for t, m in self.past}
            row = run(passer, holder, {w: photos.get(w, {}) for w in WINDOWS}, before, men, now_s - start_s)
            if row is None:
                self.unread += 1
            else:
                self.runs.append(row)
                if holder == target and self.aim is not None:
                    a, b = photos[WINDOWS[0]][holder], before[holder]
                    speed = tuple((u - v) * se.FRAMES_PER_S / WINDOWS[0] for u, v in ((b.x, a.x), (b.y, a.y)))
                    self.aims.append(against_aim(b, before[passer], men[holder], speed, now_s - start_s, self.aim))

    def __call__(self, now_s, players, ball, scoring_team) -> None:
        self.past.append((now_s, se.photo(players)))
        super().__call__(now_s, players, ball, scoring_team)


def play(i: int, duration_minutes: float = 26.4, keep_cases: bool = False, watch=None) -> dict:
    probe = RunProbe(i, keep_cases)
    out = se.play(i, duration_minutes, keep_cases=keep_cases, watch=watch, collector=probe)
    return {k: v for k, v in out.items() if k in ("graine", "affiche", "score", "empreinte", "comptes", "cas")} | {
        "passes": {"base": probe.runs}, "visées": probe.aims, "reçues": len(probe.rows), "sans course": probe.unread}


# --- suivi réel ---------------------------------------------------------------------------------------------------------------

def real_match(match_id: str) -> dict:
    """Les passes réelles du `L190a`, relues avec la course du receveur, et une version par décalage d'images."""
    cases = se.real_match(match_id, keep_cases=True)["cas"]
    moves = {"base": (0, 0)} | {f"départ {s:+d}": (s, 0) for s in se.SHIFTS} | {f"réception {s:+d}": (0, s) for s in se.SHIFTS}
    wanted = {k for start, stop, *_ in cases for s, e in moves.values() for k in (start + s, stop + e, *(start + s - w for w in WINDOWS))}
    photos = {f.number: {p.id: se.Man(p.team, p.x, p.y, p.role == "GK", p.detected) for p in f.players}
              for f in sr.read_skillcorner(match_id) if f.number in wanted}
    rows: dict[str, list] = {}
    for start, stop, passer, who, _ in cases:
        for name, (s, e) in moves.items():
            row = run(passer, who, {w: photos.get(start + s - w, {}) for w in WINDOWS}, photos.get(start + s, {}), photos.get(stop + e, {}),
                      max(0, stop + e - start - s) / se.FRAMES_PER_S)
            if row is not None:
                rows.setdefault(name, []).append(row)
    return {"match": match_id, "passes": rows, "reçues": len(cases), "sans course": len(cases) - len(rows.get("base", []))}


# --- lecture ------------------------------------------------------------------------------------------------------------------

def table(rows: list[list[float]]) -> np.ndarray:
    return np.array(rows, float).reshape(-1, len(COLUMNS))


def variant(matches: list[dict], name: str, keep=None) -> list[np.ndarray]:
    out = [table(m["passes"].get(name, [])) for m in matches]
    return out if keep is None else [t[keep(t)] for t in out]


def by_pass(t: np.ndarray) -> np.ndarray:
    """Case de chaque passe : distance passeur-receveur au départ, durée du vol, tiers du terrain."""
    return ((np.searchsorted(se.LENGTHS_M, t[:, C["écart"]], side="right") * (len(se.FLIGHTS_S) + 1)
             + np.searchsorted(se.FLIGHTS_S, t[:, C["durée"]], side="right")) * se.THIRDS + t[:, C["tiers"]].astype(int))


def faded(t: np.ndarray) -> np.ndarray:
    """Élan d'une vitesse qui s'éteint en `FADE_S`."""
    d = np.maximum(t[:, C["durée"]], 1e-9)
    return t[:, C["élan 3"]] * FADE_S * (1.0 - np.exp(-d / FADE_S)) / d


def split(ours: list[np.ndarray], real: list[np.ndarray], window: int = WINDOWS[0], drift=None, cells=by_pass) -> dict:
    """Écarts réel − moteur, à passe égale : élan, correction, rapprochement, correction dans l'axe du ballon ; S, A et T,
    parts du rapprochement dues à la correction, à sa part dans l'axe et à sa part en travers."""
    drift = drift or (lambda t: t[:, C[f"élan {window}"]])

    def values(t):
        return np.column_stack([drift(t), t[:, C["rapprochement"]] - drift(t), t[:, C["rapprochement"]], t[:, C[f"axe {window}"]]])
    g, covered = se.balanced(se.sums(ours, cells, values), se.sums(real, cells, values))
    return {"élan": se.interval(g[:, 0]), "correction": se.interval(g[:, 1]), "R": se.interval(g[:, 2]), "axe": se.interval(g[:, 3]),
            "S": se.interval(g[:, 1] / g[:, 2]), "A": se.interval(g[:, 3] / g[:, 2]), "T": se.interval((g[:, 1] - g[:, 3]) / g[:, 2]), "couverture": covered}


def cause(c: dict) -> str:
    """Lecture d'un seul cas."""
    if c["couverture"] < COVERED or not c["R"][2] < -GAP_M:
        return UNREAD
    if c["S"][0] >= HALF and c["S"][1] > LOW:
        return CORRECTION
    return MOMENTUM if c["S"][2] < LOW else UNCLEAR


def verdict(cases: dict[str, dict]) -> str:
    """« base » seule rend la mesure illisible ; une cause n'est écrite que si tous les cas la disent."""
    first = cause(cases["base"])
    return first if first == UNREAD or all(cause(c) == first for c in cases.values()) else UNCLEAR


def carrier(cases: dict[str, dict]) -> str:
    """Si le verdict est « correction », ce qui porte à lui seul la moitié de l'écart entier : la course dans l'axe du ballon (A), ou
    la visée de la passe, en travers (T)."""
    along, across = (all(c[k][0] >= HALF and c[k][1] > LOW for c in cases.values()) for k in "AT")
    return SHARED if along == across else RUNNING if along else AIMING


def voting(ours: list[dict], real: list[dict]) -> dict[str, dict]:
    e, r = variant(ours, "base"), variant(real, "base")
    out = {"base": split(e, r), "vitesse lue sur 0,5 s": split(e, r, WINDOWS[1])}
    for when in ("départ", "réception"):
        for s in (-2, 2):
            out[f"réel décalé de {s:+d} images, {when}"] = split(e, variant(real, f"{when} {s:+d}"))
    return out


def shown(v, signed: bool = True) -> str:
    return "{:{f}} [{:{f}} ; {:{f}}]".format(*v, f="+.2f" if signed else ".2f")


def line(name: str, c: dict) -> str:
    return (f"  {name:46} rapprochement {shown(c['R'])} ; élan {shown(c['élan'])} ; correction {shown(c['correction'])} ; "
            f"dont axe du ballon {shown(c['axe'])} ; "
            f"S {shown(c['S'], False)} ; A {shown(c['A'], False)} ; T {shown(c['T'], False)} ; couverture {c['couverture']:.2f} ; {cause(c)}")


def report(ours: list[dict], real: list[dict]) -> str:
    e, r = variant(ours, "base"), variant(real, "base")
    cases, fading = voting(ours, real), split(e, r, drift=faded)
    found = verdict(cases)
    fragile = " (vitesse tenue ; " + ("non robuste" if fading["S"][0] >= HALF else "robuste") + " si l'élan s'éteint)"
    out = [f"{len(ours)} matchs du moteur, {len(real)} réels ; {sum(map(len, e))} et {sum(map(len, r))} passes lues, "
           f"{sum(m['sans course'] for m in ours)} et {sum(m['sans course'] for m in real)} sans course ou sans adversaire suivi",
           "Écart = réel − moteur, en mètres, vers l'adversaire ; S : part de l'écart due à la correction ; A et T : dont dans l'axe du ballon, en travers", "\nCas qui votent"]
    out += [line(n, c) for n, c in cases.items()] + [f"  => VERDICT : {found}" + (f", {carrier(cases)}" if found == CORRECTION else fragile if found == MOMENTUM else ""), "\nSans vote"]
    out += [line(f"réel décalé de {s:+d} images, {when}", split(e, variant(real, f"{when} {s:+d}"))) for when in ("départ", "réception") for s in (-5, 5)]
    out.append(line("élan qui s'éteint en 1 s (axe à vitesse tenue)", fading))
    out.append(line("receveur vu sur toute la fenêtre", split(e, variant(real, "base", lambda t: t[:, C["vu"]] == 1.0))))
    seen = variant(real, "base", lambda t: t[:, C["adversaire vu"]] == 1.0)
    out.append(line("adversaire vu au départ et à la réception", split(e, seen)))
    out.append(line("toutes passes confondues", split(e, r, cells=se.together)))
    for k in range(se.THIRDS):
        side = [variant(m, "base", lambda t, k=k: t[:, C["tiers"]] == k) for m in (ours, real)]
        out.append(line(f"tiers {k + 1} du terrain", split(*side)))
    lines = (("rapprochement (m)", lambda t: t[:, C["rapprochement"]]), ("dont élan", lambda t: t[:, C["élan 3"]]),
             ("dont correction", lambda t: t[:, C["rapprochement"]] - t[:, C["élan 3"]]), ("dont correction dans l'axe du ballon", lambda t: t[:, C["axe 3"]]),
             ("vitesse au départ (m/s)", lambda t: t[:, C["vitesse"]]),
             ("dont vers l'adversaire (m/s)", lambda t: t[:, C["élan 3"]] / t[:, C["durée"]]),
             ("déplacement vers le passeur (m)", lambda t: t[:, C["vers le passeur"]]), ("dont élan, vers le passeur", lambda t: t[:, C["élan vers le passeur"]]),
             ("dont correction, vers le passeur", lambda t: t[:, C["vers le passeur"]] - t[:, C["élan vers le passeur"]]),
             ("distance passeur-receveur au départ (m)", lambda t: t[:, C["écart"]]), ("durée du vol (s)", lambda t: t[:, C["durée"]]))
    out += [f"  {label:46} moteur {shown(se.mean(e, f))} ; réel {shown(se.mean(r, f))}" for label, f in lines]

    def toward(t):
        return np.column_stack([t[:, C["élan vers le passeur"]], t[:, C["vers le passeur"]] - t[:, C["élan vers le passeur"]]])
    g, _ = se.balanced(se.sums(e, by_pass, toward), se.sums(r, by_pass, toward))
    out.append(f"  à passe égale, vers le passeur, réel − moteur : élan {shown(se.interval(g[:, 0]))} ; correction {shown(se.interval(g[:, 1]))}")
    aims = [np.array(m["visées"], float).reshape(-1, len(AIMS)) for m in ours]
    named = zip(AIMS, ("point visé, au-delà de sa place prévue par l'élan, dans l'axe (m)", "point visé, à côté de cette place, en travers (m)",
                       "ballon pris avant le point visé (m)"))
    out += [f"  moteur, {sum(map(len, aims))} passes : {label} {shown(se.mean(aims, lambda t, k=k: t[:, k]))}" for k, (_, label) in enumerate(named)]
    return "\n".join(out)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="action", required=True)
    playing, real, joining, reading = (sub.add_parser(n) for n in ("jouer", "reel", "reunir", "lire"))
    playing.add_argument("graines", type=int)
    playing.add_argument("--debut", type=int, required=True)
    playing.add_argument("--minutes", type=float, default=26.4)
    joining.add_argument("fichiers", nargs="+")
    for p in (playing, real):
        p.add_argument("--processus", type=int, default=1)
    for p in (playing, real, joining):
        p.add_argument("--json", required=True)
    for name in ("--moteur", "--reel"):
        reading.add_argument(name, nargs="+", required=True)
    args = parser.parse_args(argv)
    started = time.perf_counter()
    if args.action == "jouer":
        check_series(args.debut, args.graines)
        seeds = range(args.debut, args.debut + args.graines)
        with ProcessPoolExecutor(max(1, min(args.processus, len(seeds)))) as pool:
            se.write(list(pool.map(play, seeds, [args.minutes] * len(seeds))), args.json)
        print(f"{len(seeds)} matchs, {(time.perf_counter() - started) / 60.0:.1f} min", flush=True)
    elif args.action == "reel":
        with ProcessPoolExecutor(args.processus) as pool:
            se.write(list(pool.map(real_match, sr.skillcorner_ids())), args.json)
        print(f"suivi réel lu, {(time.perf_counter() - started) / 60.0:.1f} min")
    elif args.action == "reunir":
        rows = sorted(se.load(args.fichiers), key=lambda r: r["graine"])
        se.write(rows, args.json)
        print(f"{len(rows)} matchs réunis")
    else:
        print(report(se.load(args.moteur), se.load(args.reel)))


if __name__ == "__main__":
    main()
