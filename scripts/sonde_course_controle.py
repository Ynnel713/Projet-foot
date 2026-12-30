r"""Pendant son contrôle, le joueur prolonge sa course (V2, ticket v2-realisme/L27a, DEC-345) : la forme à coder, contre deux vrais matchs jamais lus,
puis à blanc dans nos matchs. Moteur inchangé.

`metrica` : Metrica Sports, matchs 1 et 2, joueurs suivis à 25 images/s ; mêmes calculs que `sonde_controle` (une seconde de `movement.step`). `jouer` et
`portee` : chaque contrôle de nos matchs rejoué à côté avec la forme à coder. Contrat, seuils : fiche du ticket.

Usage :
  uv run python -m scripts.sonde_course_controle metrica --processus 2
  uv run python -m scripts.sonde_course_controle jouer 36 --debut 12416 --processus 4 --json moteur.json
  uv run python -m scripts.sonde_course_controle portee --moteur moteur.json --reel reel.json     # reel : `sonde_controle reel`"""

from __future__ import annotations

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)

import argparse
import csv
import math
import statistics
import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from scripts import sonde_choix_passeur as cp
from scripts import sonde_controle as sc
from scripts import sonde_espace_receveur as se
from scripts import sonde_largeur_possession as lp
from scripts import suivi_reel as sr
from scripts.graines_validation import check_series
from v2engine.decision import DRIBBLE_REACH_M, DRIBBLE_STEP_M
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2
from v2engine.movement import PlayerState, step
from v2engine.possession import RECEPTION_SPEED_FACTOR

STILL_MPS = 0.5  # sous cette vitesse, `movement.step` ne lit plus la direction de course
RUN = "course à coder"
SKIPPED = ("HEAD", "CROSS", "GOAL KICK", "CLEARANCE", "DEEP BALL")  # passes de la tête ou en l'air, d'après l'étiquette
METRICA_STEP = 0.1 * sr.METRICA_FPS  # une image de 0,1 s en images Metrica
BETTER, WORSE = "la course ressemble plus au réel que la cible d'aujourd'hui", "pas de code : la course ne ressemble pas plus au réel"


def control_run(player: PlayerState) -> Vec2 | None:
    """Cap de sa course au début du contrôle ; None : presque arrêté."""
    speed = player.velocity.length()
    return None if speed < STILL_MPS else player.velocity * (1.0 / speed)


def control_target(position: Vec2, run: Vec2 | None) -> Vec2:
    """Cible du porteur pendant son contrôle : droit devant sa course ; près d'une ligne, il la longe ; sinon il reste sur place."""
    if run is None:
        return position
    ahead = position + run * DRIBBLE_STEP_M
    x = run.x if 0.0 <= ahead.x <= PITCH_LENGTH_M else 0.0
    y = run.y if 0.0 <= ahead.y <= PITCH_WIDTH_M else 0.0
    along = math.hypot(x, y)
    return position if along < 1e-6 else position + Vec2(x / along, y / along) * DRIBBLE_REACH_M


class RunShadow(sc.Shadow):
    """Le porteur rejoué avec la forme à coder."""

    def __init__(self, player: PlayerState, aim: str = RUN) -> None:
        super().__init__(player, aim)
        self.run = control_run(player)

    def read(self, now_s: float, seen) -> None:
        """Il ne lit ni l'espace, ni l'adversaire."""

    def move(self, dt: float, fetch: Vec2 | None = None) -> None:
        self.player = step(self.player, dt, control_target(self.player.position, self.run), 0.0, RECEPTION_SPEED_FACTOR, look_at=None)


# --- Metrica ----------------------------------------------------------------------------------------------------------------------

def receptions(rows: list[dict]) -> list[tuple[int, int, str, str]]:
    """(période, image de la réception, passeur, receveur) des passes suivies d'au moins 1,0 s de possession du receveur."""
    out = []
    for a, b in zip(rows, rows[1:]):
        if a["Type"] != "PASS" or any(w in a["Subtype"] for w in SKIPPED) or not a["To"]:
            continue
        got, side = int(a["End Frame"]), a["Team"].lower()
        if a["Period"] == b["Period"] and b["Team"] == a["Team"] and b["From"].replace(" ", "") == a["To"].replace(" ", "") and int(b["Start Frame"]) - got >= sc.HORIZON * METRICA_STEP:
            out.append((int(a["Period"]), got, f"{side}-{a['From'].replace(' ', '')}", f"{side}-{a['To'].replace(' ', '')}"))
    return out


def between(a: dict[str, se.Man], b: dict[str, se.Man], part: float) -> dict[str, se.Man]:
    return {n: m._replace(x=m.x + part * (b[n].x - m.x), y=m.y + part * (b[n].y - m.y)) for n, m in a.items() if n in b}


def keepers(places: dict[str, list[float]]) -> set[str]:
    """Le joueur de chaque équipe dont la place médiane est la plus proche de son but (repère du moteur)."""
    mid = {n: statistics.median(v) for n, v in places.items()}
    home, away = ([n for n in mid if n.startswith(side)] for side in (sr.HOME, sr.AWAY))
    return {min(home, key=mid.get), max(away, key=mid.get)}


def metrica_match(game: int) -> list[dict]:
    with (sr.DATA_DIR / "metrica" / f"Sample_Game_{game}" / f"Sample_Game_{game}_RawEventsData.csv").open(encoding="utf-8-sig", newline="") as stream:
        passes = receptions(list(csv.DictReader(stream)))
    times = [k * METRICA_STEP for k in range(-cp.SPEED_FRAMES, sc.HORIZON + 1)]
    wanted = {got + f(t) for _, got, *_ in passes for t in times for f in (math.floor, math.ceil)}
    photos, places = {}, defaultdict(list)
    for number, f in enumerate(sr.read_metrica(game), start=1):  # une ligne par image, numérotées depuis 1
        if number % 250 == 0:
            for p in f.players:
                places[p.id].append(p.x)
        if number in wanted:
            photos[number] = (f.period, {p.id: se.Man(p.team, p.x, p.y) for p in f.players})
    goal = keepers(places)
    photos = {n: (period, {i: m._replace(keeper=i in goal) for i, m in men.items()}) for n, (period, men) in photos.items()}
    out = []
    for period, got, passer, who in passes:
        around = {k: [photos.get(got + f(t)) for f in (math.floor, math.ceil)] for k, t in zip(range(-cp.SPEED_FRAMES, sc.HORIZON + 1), times)}
        if who in goal or any(p is None or p[0] != period for pair in around.values() for p in pair):
            continue
        scene = {k: between(a[1], b[1], k * METRICA_STEP - math.floor(k * METRICA_STEP)) for k, (a, b) in around.items()}
        one = second_of(who, passer, scene)
        if one is not None:
            out.append(one | {"match": game, "receveur": f"{game}|{who}"})
    return out


def second_of(who: str, passer: str, photos: dict[int, dict[str, se.Man]]) -> dict | None:
    """Une seconde de contrôle d'un vrai joueur : écart (m) à sa vraie place, vers le but puis dans sa course."""
    if any(who not in photos[k] for k in photos):
        return None
    now, past, end = photos[0], photos[-cp.SPEED_FRAMES], photos[sc.HORIZON][who]
    start = sc.state(who, now, past, now.get(passer))
    shadows = (sc.Shadow(start, sc.GOAL), RunShadow(start))
    for _ in range(sc.HORIZON):
        for s in shadows:
            s.move(1.0 / se.FRAMES_PER_S)
    return {"but": math.dist(sc.spot(shadows[0].player), (end.x, end.y)), "course": math.dist(sc.spot(shadows[1].player), (end.x, end.y)),
            "vitesse": start.velocity.length(), "déplacement": math.dist((end.x, end.y), (now[who].x, now[who].y))}


def by_receiver(rows: list[dict], value) -> tuple[float, float, float]:
    """Moyenne par contrôle ; intervalle par tirage de receveurs."""
    cells = defaultdict(lambda: [0.0, 0])
    for r in rows:
        cells[r["receveur"]][0] += value(r)
        cells[r["receveur"]][1] += 1
    return se.interval(lp.ratio(list(cells.values()), 27))


def metrica_verdict(each: list[float], both: tuple[float, float, float]) -> str:
    return BETTER if all(v < 0.0 for v in each) and both[2] < 0.0 else WORSE


def metrica_report(matches: list[list[dict]]) -> str:
    every, out = [r for m in matches for r in m], []

    def gap(r: dict) -> float:
        return r["course"] - r["but"]
    for label, rows in (*((f"match {g}", m) for g, m in zip(sr.METRICA_GAMES, matches)), ("réunis", every)):
        out.append(f"  {label} ({len(rows)} contrôles, {len({r['receveur'] for r in rows})} receveurs) : but {np.mean([r['but'] for r in rows]):.3f} m ; "
                   f"course {np.mean([r['course'] for r in rows]):.3f} m ; course − but {cp.shown(by_receiver(rows, gap), 3)}")
    out.append(f"  sans vote : vitesse à la réception {np.mean([r['vitesse'] for r in every]):.2f} m/s ; déplacement en 1,0 s {np.mean([r['déplacement'] for r in every]):.2f} m")
    verdict = metrica_verdict([float(np.mean([gap(r) for r in m])) for m in matches], by_receiver(every, gap))
    return "\n".join(["Metrica, écart (m) à la vraie place après 1,0 s de contrôle", *out, f"\n=> VERDICT : {verdict}"])


# --- moteur -----------------------------------------------------------------------------------------------------------------------

class RunProbe(sc.ControlProbe):
    """Le second double joue la forme à coder, rangée comme la règle du L190e (`sc.RULE`) : mêmes lectures."""

    def shadows_of(self, who: PlayerState) -> list[sc.Shadow]:
        return [sc.Shadow(who, sc.GOAL), RunShadow(who)]


def play(i: int, duration_minutes: float = 90.0) -> dict:
    probe = RunProbe(i)
    out = se.play(i, duration_minutes, collector=probe)
    return {k: out[k] for k in ("graine", "score", "empreinte")} | {"fil": probe.spells}


def came_inside(one: dict) -> bool:
    """Pendant la passe, le receveur s'est rapproché de l'axe de 0,5 m ou plus."""
    return abs(one["départ"]) - abs(one["réception"]) >= sc.MOVED_M


def reach_report(ours: list[dict], real: list[dict]) -> str:
    """Lecture du L190e, puis, sans vote, selon que le receveur est rentré ou non pendant la passe."""
    out = [sc.reach_report(ours, real).replace("à blanc, règle", "à blanc, course")]
    if sc.UNREADABLE not in out[0]:
        for label, wanted in (("rentré pendant la passe", True), ("non rentré", False)):
            rows = [{"fil": [s for s in r["fil"] if came_inside(s) == wanted]} for r in ours]
            count = sum(lp.on_wing(s["réception"]) for r in rows for s in r["fil"])
            out.append(f"  {label} ({count} joueurs) : contrôle fini {cp.shown(se.interval(sc.held(rows, 'contrôle fini', 191)), 3)} ; course {cp.shown(se.interval(sc.held(rows, sc.RULE, 191)), 3)}")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="commande", required=True)
    truth, playing, reader = (sub.add_parser(n) for n in ("metrica", "jouer", "portee"))
    playing.add_argument("matchs", type=int)
    playing.add_argument("--debut", type=int, required=True)
    playing.add_argument("--minutes", type=float, default=90.0)
    playing.add_argument("--json", required=True)
    reader.add_argument("--moteur", nargs="+", required=True)
    reader.add_argument("--reel", required=True)
    for p in (truth, playing):
        p.add_argument("--processus", type=int, default=2)
    args = parser.parse_args(argv)
    start = time.time()
    if args.commande == "portee":
        print(reach_report(se.load(args.moteur), se.load([args.reel])))
        return
    with ProcessPoolExecutor(max_workers=args.processus) as pool:
        if args.commande == "metrica":
            print(metrica_report(list(pool.map(metrica_match, sr.METRICA_GAMES))))
        else:
            check_series(args.debut, args.matchs)
            se.write(list(pool.map(play, range(args.debut, args.debut + args.matchs), [args.minutes] * args.matchs)), args.json)
    print(f"{(time.time() - start) / 60.0:.1f} min")


if __name__ == "__main__":
    main()
