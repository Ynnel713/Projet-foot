r"""Coulissement et demi-tours (V2, ticket v2-realisme/L54b2b), moteur inchangé : partie lisible sur un ancien moteur.

Lecture seule, aucun tirage. Rien n'est importé de `scripts` : comme `scripts/tableau_ecran.py`, le fichier se lance à la
racine du moteur à mesurer (copie de travail d'une autre révision comprise). La même classe lit le moteur et le suivi réel
(`scripts.sonde_coulissement`). Règles de lecture : fiche du ticket. Seuils : réglages d'instrument, jamais du moteur.

1. Coulissement (`Slides`, D-09) : fenêtres de la ligne 6 de la porte 2 (`scripts.sonde_suivi_place`), sans les arrêts de
   jeu, que cette ligne traverse ; elle est relevée à part (`LineSix`) pour le contrôle. Relevé toutes les 0,5 s ; une fenêtre : ballon déplacé en largeur d'au moins 8 m en 5 s, même équipe au ballon, sans arrêt. Pour chaque
   joueur de champ qui défend, présent (et vu) aux deux bouts : suivi = mètres parcourus en largeur, dans le sens du ballon,
   divisés par ceux du ballon. Au moteur : mètres du joueur = mètres de sa place + rattrapage (retard au début moins retard
   à la fin). Cases : déplacement du ballon x côté x retard au début x rôle x côté à la fin. Côté faible : le joueur part du
   côté opposé à celui où le ballon finit.
2. Demi-tours (`Turns`, D-84 (b)) : au moins `TURN_M` en ligne droite dans la seconde avant, autant dans la seconde après,
   plus de `TURN_DEG` entre les deux ; instants séparés d'une seconde au plus réunis en un cas, daté au plus lent. Deux
   lectures : positions brutes, et moyennes sur `SMOOTH_S` (le même lissage pour le moteur et le suivi réel).

Usage, à la racine du moteur à mesurer :
  C:\simulafoot\.venv\Scripts\python.exe C:\simulafoot\scripts\suivi_lateral.py 100 --processus 18 --json f.json
  ... suivi_lateral.py 1 --minutes 10 --joueur Zakaria --json f.json   (garde aussi le trajet du joueur)"""

from __future__ import annotations

import os
import sys

for _variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):  # `scripts.processus`, absent des vieux moteurs
    os.environ.setdefault(_variable, "1")
if __name__ in ("__main__", "__mp_main__"):  # lancé comme fichier : le moteur mesuré est celui du dossier courant
    sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src")]

import argparse  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import random  # noqa: E402
import time  # noqa: E402
from collections import defaultdict, deque  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from functools import partial  # noqa: E402

AUDIT_SEED = 20260923  # graines du banc (`scripts.measure_v2`)
SAMPLE_S, WINDOW_S, MOVED_M = 0.5, 5.0, 8.0
STRATA_M = (8.0, 12.0, 20.0)  # déplacement du ballon (bornes basses)
LATE_M = (-2.0, 2.0)  # retard au début : en avance, à sa place, en retard
LATES = ("en avance", "à sa place", "en retard")
SIDES = ("faible", "fort")
SAME, CHANGED, OTHER, NO_ROLE = "se replace", "rôle changé", "autre rôle", "-"
FIELDS = ("n", "ballon", "joueur", "place", "rattrapage", "ballon à mi-temps", "suivi")
TURN_M, TURN_DEG, TURN_S = 1.0, 90.0, 1.0
JUST_S = 1.0  # « vient de » : rôle changé, place retournée
ROLE, PLACE = "rôle", "place"
SMOOTH_S = 0.5
NEAR_M = ((10.0, "ballon à 10 m ou moins"), (25.0, "10-25 m"), (1e9, "plus de 25 m"))
RAW, SMOOTH = "brut", "lissé"
REPLACEMENT = "replacement"


def stratum(moved: float) -> str:
    low = max(s for s in STRATA_M if s <= moved + 1e-9)
    return {8.0: "8-12 m", 12.0: "12-20 m", 20.0: "20 m et plus"}[low]


def late(metres: float) -> str:
    return LATES[(metres >= LATE_M[0]) + (metres > LATE_M[1])]


class Slides:
    """`feed` toutes les 0,5 s : équipe au ballon, écart signé du ballon à l'axe, joueurs {clé: (écart à l'axe, vu, écart de
    sa place ou None, rôle ou None)}. `reset` à chaque arrêt de jeu."""

    def __init__(self) -> None:
        self.samples: deque = deque()
        self.team: str | None = None
        self.cells: dict[str, list[float]] = defaultdict(lambda: [0.0] * len(FIELDS))

    def reset(self) -> None:
        self.samples.clear()
        self.team = None

    def feed(self, t: float, team: str, ball: float, men: dict[str, tuple]) -> None:
        if team != self.team:
            self.reset()
            self.team = team
        self.samples.append((t, ball, men))
        while t - self.samples[0][0] > WINDOW_S + 0.05:
            self.samples.popleft()
        start, ball0, men0 = self.samples[0]
        moved = abs(ball - ball0)
        if t - start < WINDOW_S - 0.05 or moved < MOVED_M:
            return
        sign, band = 1.0 if ball > ball0 else -1.0, stratum(moved)
        i = next(k for k, s in enumerate(self.samples) if s[0] - start >= WINDOW_S / 2.0 - 1e-6)
        (t1, b1, _), (t2, b2, _) = self.samples[i - 1], self.samples[i]
        half = sign * (b1 + (b2 - b1) * (start + WINDOW_S / 2.0 - t1) / (t2 - t1) - ball0)  # ballon à mi-temps, interpolé
        for key, (side, seen, place, _) in men.items():
            if key not in men0 or not seen or not men0[key][1]:
                continue
            side0, _, place0, _ = men0[key]
            metres = sign * (side - side0)
            behind, role, shift, caught = "-", NO_ROLE, 0.0, 0.0
            if place is not None and place0 is not None:
                before, after = sign * (place0 - side0), sign * (place - side)
                behind, shift, caught = late(before), sign * (place - place0), before - after
                roles = {s[2][key][3] for s in self.samples if key in s[2]}
                role = SAME if roles == {REPLACEMENT} else CHANGED if len(roles) > 1 else OTHER
            cell = self.cells["|".join((band, SIDES[side0 * ball >= 0.0], behind, role, SIDES[side * ball >= 0.0]))]
            for i, value in enumerate((1.0, moved, metres, shift, caught, half, metres / moved)):
                cell[i] += value

    def result(self) -> dict:
        return {k: [round(x, 4) for x in v] for k, v in self.cells.items()}


class LineSix(Slides):
    """Ligne 6 de la porte 2 telle quelle : les fenêtres traversent les arrêts de jeu, le côté est celui où le joueur finit."""

    def result(self) -> dict:
        out: dict = defaultdict(lambda: [0.0, 0.0])
        for key, cell in self.cells.items():
            side = out[key.split("|")[4]]
            side[0] += cell[0]
            side[1] += cell[-1]
        return {k: [n, round(v, 4)] for k, (n, v) in out.items()}


def near(metres: float) -> str:
    return next(label for limit, label in NEAR_M if metres <= limit)


def turned(a, b, c) -> float:
    """Angle (degrés) du demi-tour en `b` ; 0 si l'un des deux déplacements est trop court ou l'angle trop faible."""
    ux, uy, vx, vy = b[0] - a[0], b[1] - a[1], c[0] - b[0], c[1] - b[1]
    before, after = math.hypot(ux, uy), math.hypot(vx, vy)
    if before < TURN_M or after < TURN_M:
        return 0.0
    angle = math.degrees(math.acos(max(-1.0, min(1.0, (ux * vx + uy * vy) / (before * after)))))
    return angle if angle > TURN_DEG else 0.0


class Turns:
    """Demi-tours d'un point suivi à pas régulier `step_s`. `feed` rend l'instant et l'angle d'un demi-tour quand il est clos,
    sinon None ; `reset` si le point est perdu de vue ou replacé."""

    def __init__(self, step_s: float) -> None:
        self.half = round(TURN_S / step_s)
        self.points: deque = deque(maxlen=2 * self.half + 1)
        self.open: list[tuple[float, float, float]] = []  # (vitesse, instant, angle) du demi-tour en cours

    def _done(self):
        done = min(self.open)[1:] if self.open else None
        self.open = []
        return done

    def reset(self):
        self.points.clear()
        return self._done()

    def feed(self, t: float, point) -> tuple[float, float] | None:
        self.points.append((t, point))
        if len(self.points) < self.points.maxlen:
            return None
        middle = self.points[self.half]
        angle = turned(self.points[0][1], middle[1], self.points[-1][1])
        done = self._done() if self.open and middle[0] - self.last > TURN_S + 1e-6 else None
        if angle:
            self.last = middle[0]
            self.open.append((math.dist(self.points[self.half - 1][1], self.points[self.half + 1][1]), middle[0], angle))
        return done

    @property
    def full(self) -> bool:
        return len(self.points) == self.points.maxlen


class Tracker:
    """Demi-tours de tous les joueurs d'un match, avec le temps suivi. `mark` note ce qui arrive au joueur (rôle changé, place
    retournée) ; un instant est classé une seconde plus tard, quand tout ce qui le précède est connu."""

    def __init__(self, step_s: float, smooth: bool = False) -> None:
        self.step_s = step_s
        self.width = 2 * round(SMOOTH_S / step_s / 2.0 - 0.01) + 1 if smooth else 1  # impair : moyenne centrée
        self.window: dict[str, deque] = {}
        self.men: dict[str, Turns] = {}
        self.sides: dict[str, deque] = {}  # joueur -> (instant, « camp|distance au ballon »)
        self.marks: dict[tuple[str, str], deque] = {}  # (joueur, quoi) -> instants
        self.cells: dict[str, float] = defaultdict(float)  # « camp|distance au ballon|rôle|place|temps » et « ...|demi-tours »
        self.cases: list[tuple] = []

    def lose(self, key: str) -> None:
        if key in self.men:
            self._close(key, self.men[key].reset())
            self.sides[key].clear()
            self.window[key].clear()

    def mark(self, key: str, what: str, t: float) -> None:
        self.marks.setdefault((key, what), deque(maxlen=100)).append(t)

    def feed(self, t: float, key: str, point, side: str) -> None:
        turns = self.men.setdefault(key, Turns(self.step_s))
        self.sides.setdefault(key, deque(maxlen=100)).append((t, side))
        window = self.window.setdefault(key, deque(maxlen=self.width))
        window.append((t, point))
        if len(window) < self.width:
            return
        done = turns.feed(window[self.width // 2][0], tuple(sum(q[1][i] for q in window) / self.width for i in (0, 1)))
        if turns.full:
            self.cells[f"{self.label(key, turns.points[turns.half][0])}|temps"] += self.step_s
        self._close(key, done)

    def label(self, key: str, t: float) -> str:
        side = min(self.sides[key], key=lambda row: abs(row[0] - t))[1]
        new, back = (any(0.0 <= t - m + 1e-6 <= JUST_S + 2e-6 for m in self.marks.get((key, what), ())) for what in (ROLE, PLACE))
        return f"{side}|{'rôle neuf' if new else 'rôle tenu'}|{'place retournée' if back else 'place régulière'}"

    def _close(self, key: str, done) -> None:
        if done is not None:
            label = self.label(key, done[0])
            self.cells[f"{label}|demi-tours"] += 1.0
            self.cases.append((round(done[0], 2), key, round(done[1]), label))

    def result(self) -> dict:
        for key in list(self.men):
            self.lose(key)
        return {k: round(v, 2) for k, v in self.cells.items()}


# --- Moteur -----------------------------------------------------------------------------------------------------------

JUMP_M = 2.0  # en un pas : joueur replacé d'office (remise en jeu)


class Observer:
    """Observateur du match : la place est lue sans l'erreur de Positioning (`Bloc.reference`), sans tirage."""

    def __init__(self, step_s: float, watch: str | None = None) -> None:
        self.step_s, self.watch = step_s, watch
        self.bloc = None
        self.intent: dict[str, tuple] = {}  # joueur -> (rôle, situation perçue)
        self.team: str | None = None
        self.next_s = 0.0
        self.slides, self.trackers = Slides(), {RAW: Tracker(step_s), SMOOTH: Tracker(step_s, True)}
        self.six, self.six_team, self.six_s = LineSix(), None, 0.0
        self.last: dict[str, tuple] = {}
        self.role: dict[str, str] = {}
        self.place: dict[str, Turns] = {}
        self.path: list[tuple] = []

    def think(self, real):
        def wrapped(player, *args, **kwargs):
            intention = real(player, *args, **kwargs)
            self.intent[player.name] = (intention.role, intention.situation)
            return intention
        return wrapped

    def bloc_update(self, real):
        def wrapped(bloc, *args, **kwargs):
            self.bloc = bloc
            return real(bloc, *args, **kwargs)
        return wrapped

    def __call__(self, now_s: float, players, ball, scoring_team) -> None:
        from v2engine.geometry import PITCH_WIDTH_M
        from v2engine.situation import DEFENSE_PLACEE
        dead = getattr(ball, "restart", None) is not None or getattr(ball, "set_piece", None) is not None or scoring_team is not None
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        field = [p for p in players if p.poste != "GK"]
        if scoring_team is not None:  # comme la sonde de la porte : un but vide les fenêtres
            self.six_team = None
            self.six.reset()
        elif holder is not None:
            self.six_team = holder.team
        if now_s + 1e-9 >= self.six_s:
            self.six_s = now_s + SAMPLE_S
            if self.six_team is not None and self.bloc is not None:
                self.six.feed(now_s, self.six_team, ball.position.y - PITCH_WIDTH_M / 2.0,
                              {p.name: (p.position.y - PITCH_WIDTH_M / 2.0, True, None, None) for p in field if p.team != self.six_team})
        if dead:
            self.team = None
            self.slides.reset()
            for p in field:
                self._lose(p.name)
            return
        if holder is not None:
            self.team = holder.team
        axis = PITCH_WIDTH_M / 2.0
        if self.team is not None:  # après un arrêt, aucun camp tant que personne n'a le ballon : rien n'est relevé, comme au réel
            for p in field:
                self._turns(now_s, p, ball)
        if now_s + 1e-9 < self.next_s:
            return
        self.next_s = now_s + SAMPLE_S
        if self.team is None or self.bloc is None:
            return
        men = {}
        for p in field:
            if p.team != self.team:
                place = self.bloc.reference(p, ball.position, DEFENSE_PLACEE, now_s)
                men[p.name] = (p.position.y - axis, True, place.y - axis, self.intent.get(p.name, ("", None))[0])
        self.slides.feed(now_s, self.team, ball.position.y - axis, men)

    def _lose(self, name: str) -> None:
        for tracker in self.trackers.values():
            tracker.lose(name)
        for memory in (self.last, self.role, self.place):
            memory.pop(name, None)

    def _mark(self, name: str, what: str, t: float) -> None:
        for tracker in self.trackers.values():
            tracker.mark(name, what, t)

    def turns(self) -> dict:
        return {name: tracker.result() for name, tracker in self.trackers.items()}

    def _turns(self, now_s: float, p, ball) -> None:
        point = (p.position.x, p.position.y)
        before = self.last.get(p.name)
        if before is not None and math.dist(before, point) > JUMP_M:
            self._lose(p.name)
        self.last[p.name] = point
        role, situation = self.intent.get(p.name, ("", None))
        if self.role.setdefault(p.name, role) != role:
            self.role[p.name] = role
            self._mark(p.name, ROLE, now_s)
        if self.bloc is not None and situation is not None:
            place = self.bloc.reference(p, ball.position, situation, now_s)
            turns = self.place.setdefault(p.name, Turns(self.step_s))
            turns.points.append((now_s, (place.x, place.y)))
            if turns.full and turned(turns.points[0][1], turns.points[turns.half][1], turns.points[-1][1]):
                self._mark(p.name, PLACE, turns.points[turns.half][0])
        side = "attaque" if p.team == self.team else "défend"
        label = f"{side}|{near(math.dist(point, (ball.position.x, ball.position.y)))}"
        for tracker in self.trackers.values():
            tracker.feed(now_s, p.name, point, label)
        if self.watch and self.watch in p.name:
            self.path.append((round(now_s, 2), round(point[0], 2), round(point[1], 2), role))


def fingerprint(trace) -> str:
    """Même empreinte que `scripts.mesure_valeur_conduites.fingerprint`."""
    key = repr((trace.home_goals, trace.away_goals, trace.shots, trace.fouls, trace.restarts, trace.offsides))
    return hashlib.sha256(key.encode()).hexdigest()


def play(i: int, duration_minutes: float = 90.0, watch: str | None = None, keep_cases: bool = False) -> dict:
    from ligue1sim.clubs import load_clubs
    from ligue1sim.season import CLUBS_PATH
    from v2engine import bloc as bloc_module
    from v2engine import match
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Observer(0.1, watch)
    real = match.think, bloc_module.Bloc.update
    match.think, bloc_module.Bloc.update = probe.think(real[0]), probe.bloc_update(real[1])
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes, observer=probe)
    finally:
        match.think, bloc_module.Bloc.update = real
    out = {"match": i, "affiche": f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}",
           "empreinte": fingerprint(trace), "coulissement": probe.slides.result(), "ligne 6": probe.six.result(), "demi-tours": probe.turns()}
    if watch or keep_cases:
        out["cas"], out["trajet"] = {name: tracker.cases for name, tracker in probe.trackers.items()}, probe.path
    return out


def main(argv: list[str] | None = None) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    parser.add_argument("matchs", type=int)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--minutes", type=float, default=90.0)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--joueur", help="garde le trajet de ce joueur et la liste des demi-tours")
    parser.add_argument("--json", required=True)
    args = parser.parse_args(argv)
    from v2engine import match
    started = time.perf_counter()
    run = partial(play, duration_minutes=args.minutes, watch=args.joueur)
    with ProcessPoolExecutor(max(1, min(args.processus, args.matchs))) as pool:
        rows = list(pool.map(run, range(args.debut, args.debut + args.matchs)))
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump({"moteur": os.path.dirname(os.path.dirname(os.path.abspath(match.__file__))), "matchs": rows}, f, ensure_ascii=False)
    print(f"{len(rows)} matchs, durée {(time.perf_counter() - started) / 60.0:.1f} min", flush=True)


if __name__ == "__main__":
    main()
