r"""Largeur de l'équipe qui a le ballon : base, puis essai à blanc d'une largeur visée de 52 m (V2, ticket v2-realisme/L190e, étape 2, DEC-342).

Moteur inchangé : à chaque image de possession relevée par `sonde_offre_choix`, la place de chaque joueur dans le bloc est recalculée avec la
largeur candidate, sans être jouée. Mêmes définitions sur les 20 matchs réels SkillCorner. Contrat : fiche du ticket.

Usage :
  uv run python -m scripts.sonde_largeur_possession reel --processus 4 --json reel.json
  uv run python -m scripts.sonde_largeur_possession jouer 36 --debut 12416 --processus 4 --json moteur.json
  uv run python -m scripts.sonde_largeur_possession lire --moteur moteur.json --reel reel.json"""

from __future__ import annotations

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)

import argparse
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager

import numpy as np

from scripts import sonde_choix_passeur as cp
from scripts import sonde_espace_receveur as se
from scripts import sonde_offre_choix as oc
from scripts import suivi_reel as sr
from scripts.graines_validation import check_series
from v2engine import bloc as bloc_module
from v2engine import match
from v2engine.cerveau import APPEL, GARDE, REPLACEMENT, TENIR
from v2engine.couloirs import lateral
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M
from v2engine.situation import DERNIER_TIERS, FINAL_THIRD_M, POSSESSION_INSTALLEE

CANDIDATE_M = 52.0  # largeur réelle en construction (`docs/INDICATEURS_V2.md`), choisie par le propriétaire le 29/12/2026
ZONE_M = (35.0, 70.0)  # progression du porteur où les deux largeurs se comparent
TOUCHLINE_M = 2.0
TEAM = 10
HELD = (POSSESSION_INSTALLEE, DERNIER_TIERS)
AT_PLACE = frozenset({TENIR, GARDE, REPLACEMENT})  # rôles dont la cible est la place du bloc (comme `sonde_trace_sans_ballon`)
GROUPS = ("à leur place", "en appel", "autre rôle")
HALF_GAP = 0.5
SPREAD = "largeur"  # [images, somme, somme des coéquipiers sur les ailes], porteur dans ZONE_M
STAGES = ("à la réception", "contrôle fini", "quand il rend le ballon")
NO_PREMISE, TOO_SMALL, GO = "pas de code : écart de largeur non établi", "pas de code : trop peu de joueurs en plus sur les ailes", "calcul à blanc tenu"
UNREADABLE, KNOWN, KNOWN_TOL = "mesure illisible", (1.922, 2.459), 0.001  # coéquipiers sur les ailes, moteur et réel (étape 1)


def wanted_width(progress: float, building: float) -> float:
    """Largeur candidate : 52 m, fondue vers la largeur d'aujourd'hui entre 70 et 80 m de progression du ballon, et pendant la relance."""
    now = bloc_module.SHAPE_WITH_BALL[1]
    fade = min(max((FINAL_THIRD_M + bloc_module.WIDTH_FADE_M - progress) / bloc_module.WIDTH_FADE_M, 0.0), 1.0)
    return now + (CANDIDATE_M - now) * fade * (1.0 - building)


@contextmanager
def width(value: float):
    kept = bloc_module.SHAPE_WITH_BALL
    bloc_module.SHAPE_WITH_BALL = (kept[0], value)
    try:
        yield
    finally:
        bloc_module.SHAPE_WITH_BALL = kept


def spread_of(men: dict[str, se.Man], holder: str) -> list[float] | None:
    """[1, largeur des dix joueurs de champ, coéquipiers sur les ailes], porteur entre 35 et 70 m de son but ; None sinon."""
    who = men[holder]
    ys = [m.y for m in men.values() if m.team == who.team and not m.keeper]
    if len(ys) != TEAM or not ZONE_M[0] <= se.advance(who) <= ZONE_M[1]:
        return None
    return [1.0, max(ys) - min(ys), float(oc.wide_mates(men, holder)[oc.WIDE])]


def on_wing(side: float) -> bool:
    return bool(oc.zones(np.array([side]))[0] == oc.WIDE)


class WidthProbe(oc.OfferProbe):
    def __init__(self, seed: int) -> None:
        super().__init__(seed)
        self.bloc, self.intent = None, {}
        self.spread, self.blank = [0.0, 0.0, 0.0], Counter()
        self.spell: dict | None = None  # ballon reçu au sol : place en largeur à chaque étape
        self.spells: list[dict] = []
        self.kind: str | None = None

    def install(self):
        restore = super().install()
        real_update, real_think, real_execute = bloc_module.Bloc.update, match.think, match._execute
        probe = self

        def update(self, *args, **kwargs):
            probe.bloc = self
            return real_update(self, *args, **kwargs)

        def think(player, *args, **kwargs):
            out = real_think(player, *args, **kwargs)
            probe.intent[player.name] = (out.role, out.situation)
            return out

        def execute(ball, holder, action, players, rivals_, goal, keeper, now_s, set_piece, fouls, shots, lost, memory=None, header=None):
            out = real_execute(ball, holder, action, players, rivals_, goal, keeper, now_s, set_piece, fouls, shots, lost, memory, header)
            if probe.spell is not None and probe.spell["qui"] == holder.name and action.kind in ("pass", "shot", "clearance"):
                probe.close("perdu" if lost else "centre" if action.kind == "pass" and action.cross else action.kind)
            return out
        bloc_module.Bloc.update, match.think, match._execute = update, think, execute

        def undo() -> None:
            bloc_module.Bloc.update, match.think, match._execute = real_update, real_think, real_execute
            restore()
        return undo

    def close(self, how: str) -> None:
        one, self.spell = self.spell, None
        one["contrôle fini"] = one["contrôle fini"] if one["contrôle fini"] is not None else one["fin"]
        self.spells.append({k: v for k, v in one.items() if k not in ("qui", "équipe")} | {"comment": how})

    def settle(self, holder, men, now_s) -> None:
        passer, _, before, _ = self.open
        ground = not self.up
        super().settle(holder, men, now_s)
        if ground and holder is not None and holder != passer and men[holder].team == before[passer].team and not men[holder].keeper:
            team = men[holder].team
            here = round(lateral(team, men[holder].y), 1)
            self.spell = {"qui": holder, "équipe": team, "départ": round(lateral(team, before[holder].y), 1), "réception": here, "contrôle fini": None, "fin": here}

    def __call__(self, now_s, players, ball, scoring_team) -> None:
        count = self.presence[0]
        super().__call__(now_s, players, ball, scoring_team)
        self._follow(players, ball)
        if self.presence[0] > count and self.bloc is not None:
            men = se.photo(players)
            row = spread_of(men, ball.holder)
            if row is not None:
                self.spread = [a + b for a, b in zip(self.spread, row)]
            self._blank(now_s, players, ball, men[ball.holder].team)

    def _follow(self, players, ball) -> None:
        if self.spell is None:
            return
        if ball.holder != self.spell["qui"]:
            self.close("perdu")
            return
        who = next(p for p in players if p.name == ball.holder)
        self.spell["fin"] = round(lateral(who.team, who.position.y), 1)
        if self.spell["contrôle fini"] is None and not ball.receiving:
            self.spell["contrôle fini"] = self.spell["fin"]

    def _blank(self, now_s, players, ball, team) -> None:
        progress = ball.position.x if team == "home" else PITCH_LENGTH_M - ball.position.x
        value = wanted_width(progress, self.bloc.build_up_share.get(team, 0.0))
        self.blank["images"] += 1
        for p in players:
            if p.team != team or p.poste == "GK" or p.name == ball.holder:
                continue
            role, situation = self.intent.get(p.name, (None, None))
            here = lateral(team, p.position.y)
            self.blank["joueurs"] += on_wing(here)
            if situation is None:
                self.blank["sans situation"] += 1
                continue
            now = self.bloc.reference(p, ball.position, situation, now_s)
            new = now
            if situation in HELD:
                with width(value):
                    new = self.bloc.reference(p, ball.position, situation, now_s)
            for label, place in (("places", now), ("places à blanc", new)):
                self.blank[label] += on_wing(lateral(team, place.y))
                self.blank[f"{label}, près de la touche"] += abs(lateral(team, place.y)) > PITCH_WIDTH_M / 2.0 - TOUCHLINE_M
            group = GROUPS[0] if role in AT_PLACE else GROUPS[1] if role == APPEL else GROUPS[2]
            there = lateral(team, now.y)
            self.blank[group] += 1
            self.blank[f"{group}, place sur l'aile"] += on_wing(there)
            self.blank[f"{group}, joueur sur l'aile"] += on_wing(here)
            self.blank[f"{group}, place sur l'aile, joueur non"] += on_wing(there) and not on_wing(here)
            self.blank[f"{group}, place sur l'aile : retard vers l'axe (m)"] += (abs(there) - abs(here)) * on_wing(there)
            self.blank["joueurs à blanc"] += on_wing(here + (lateral(team, new.y) - there) * (role in AT_PLACE))


def play(i: int, duration_minutes: float = 28.8) -> dict:
    probe = WidthProbe(i)
    out = se.play(i, duration_minutes, collector=probe)
    return {k: out[k] for k in ("graine", "score", "empreinte")} | {"présence": probe.presence, SPREAD: probe.spread, "blanc": dict(probe.blank), "fil": probe.spells}


# --- suivi réel -------------------------------------------------------------------------------------------------------------------

def real_match(match_id: str) -> dict:
    events = se.possessions(match_id)
    ground = [(start, target, k) for start, _, target, k in cp.aimed_passes(events, se.ball_heights(match_id)) if k is not None]
    wanted = {f for start, _, k in ground for f in (start, int(events[k]["frame_start"]), int(events[k]["frame_end"]))}
    photos, presence, spread = {}, [0, 0, 0, 0], [0.0, 0.0, 0.0]
    for f in sr.read_skillcorner(match_id):
        sampled = f.number % oc.SAMPLE == 0 and f.holder is not None
        if f.number not in wanted and not sampled:
            continue
        men = {p.id: se.Man(p.team, p.x, p.y, p.role == "GK", p.detected) for p in f.players}
        if f.number in wanted:
            photos[f.number] = men
        if sampled and f.holder in men and not men[f.holder].keeper:
            presence = [a + b for a, b in zip(presence, [1, *oc.wide_mates(men, f.holder)])]
            row = spread_of(men, f.holder) if f.phase != "set_play" else None
            if row is not None:
                spread = [a + b for a, b in zip(spread, row)]
    spells = []
    for start, who, k in ground:
        seen = [photos.get(f, {}).get(who) for f in (start, int(events[k]["frame_start"]), int(events[k]["frame_end"]))]
        if all(m is not None and not m.keeper for m in seen):
            a, b, c = (round(lateral(m.team, m.y), 1) for m in seen)
            how = {"pass": "pass", "shot": "shot", "clearance": "clearance"}.get(events[k]["end_type"], "perdu")
            spells.append({"départ": a, "réception": b, "contrôle fini": None, "fin": c, "comment": how})
    return {"match": match_id, "présence": presence, SPREAD: spread, "fil": spells}


# --- lecture ----------------------------------------------------------------------------------------------------------------------

def ratio(rows: list[tuple[float, float]], seed: int = 190) -> np.ndarray:
    """Rapport des sommes par match : point, puis tirages par matchs."""
    s = np.array(rows, float)
    every = np.vstack([np.ones(len(s)), cp.resampled(len(s), seed)]) @ s
    with np.errstate(invalid="ignore", divide="ignore"):
        return every[:, 0] / every[:, 1]


def path(rows: list[dict], seed: int) -> dict[str, np.ndarray]:
    """Ballons au sol envoyés à un joueur placé sur une aile : où il en est ensuite, et ce qu'il en fait."""
    out = {}
    wing = [[s for s in r["fil"] if on_wing(s["départ"])] for r in rows]
    for label, key in zip(STAGES, ("réception", "contrôle fini", "fin")):
        if all(s[key] is not None for w in wing for s in w):
            out[f"encore sur l'aile {label}"] = ratio([(sum(on_wing(s[key]) for s in w), len(w)) for w in wing], seed)
    for how in ("pass", "centre", "shot", "clearance", "perdu"):
        out[f"il finit par : {how}"] = ratio([(sum(s["comment"] == how for s in w), len(w)) for w in wing], seed)
    return out


def blank_gain(rows: list[dict], label: str) -> np.ndarray:
    return ratio([(r["blanc"].get(f"{label} à blanc", 0) - r["blanc"].get(label, 0), r["blanc"]["images"]) for r in rows], 191)


def verdict(gap: tuple[float, float, float], gain: float, lack: float) -> str:
    """`gap` : largeur réel − moteur ; `gain` : places sur les ailes en plus ; `lack` : coéquipiers qui manquent sur les ailes."""
    if gap[1] <= 0.0:
        return NO_PREMISE
    return GO if gain >= HALF_GAP * lack else TOO_SMALL


def report(ours: list[dict], real: list[dict]) -> str:
    def pair(top, bottom):
        a, b = (ratio([(top(r), bottom(r)) for r in rows], seed) for rows, seed in ((ours, 191), (real, 190)))
        return a, b
    there = pair(lambda r: r["présence"][3], lambda r: r["présence"][0])
    if any(abs(v[0] - k) > KNOWN_TOL for v, k in zip(there, KNOWN)):
        return f"coéquipiers sur les ailes {there[0][0]:.4f} | {there[1][0]:.4f}, attendus {KNOWN}\n\n=> VERDICT : {UNREADABLE}"
    wide = pair(lambda r: r[SPREAD][1], lambda r: r[SPREAD][0])
    held = pair(lambda r: r[SPREAD][2], lambda r: r[SPREAD][0])
    lines = [f"{len(ours)} matchs du moteur, {len(real)} vrais"]
    for name, (a, b) in (("coéquipiers sur les ailes, toute la possession", there), ("largeur, porteur entre 35 et 70 m (m)", wide), ("coéquipiers sur les ailes, même zone", held)):
        lines.append(f"  {name} : {cp.shown(se.interval(a), 3)} | {cp.shown(se.interval(b), 3)} ; réel − moteur {cp.shown(se.interval(b - a), 3)}")
    gains = {k: blank_gain(ours, k) for k in ("places", "joueurs")}
    lines.append("\nÀ blanc, 52 m, par image de possession")
    lines.append(f"  places sur les ailes : {cp.shown(se.interval(ratio([(r['blanc'].get('places', 0), r['blanc']['images']) for r in ours], 191)), 3)}, en plus {cp.shown(se.interval(gains['places']), 3)}")
    lines.append(f"  joueurs sur les ailes, seuls ceux qui tiennent ou rejoignent leur place décalés (sans vote) : en plus {cp.shown(se.interval(gains['joueurs']), 3)}")
    for k in (*(f"{g}{s}" for g in GROUPS for s in ("", ", place sur l'aile", ", joueur sur l'aile", ", place sur l'aile, joueur non")), "places, près de la touche", "places à blanc, près de la touche", "sans situation"):
        lines.append(f"  {k} : {cp.shown(se.interval(ratio([(r['blanc'].get(k, 0), r['blanc']['images']) for r in ours], 191)), 3)}")
    for g in GROUPS:
        lines.append(f"  {g}, place sur l'aile : retard vers l'axe (m) : {cp.shown(se.interval(ratio([(r['blanc'].get(f'{g}, place sur l{chr(39)}aile : retard vers l{chr(39)}axe (m)', 0), r['blanc'].get(f'{g}, place sur l{chr(39)}aile', 0)) for r in ours], 191)))}")
    gap, lack = se.interval(wide[1] - wide[0]), float(there[1][0] - there[0][0])
    lines.append(f"  il faut {HALF_GAP * lack:.3f} place en plus au moins")
    lines.append(f"\n=> VERDICT : {verdict(gap, float(gains['places'][0]), lack)}")
    a, b = path(ours, 191), path(real, 190)
    lines.append("\nJoueur servi au sol sur une aile (sans vote) : moteur | réel")
    lines += [f"  {k} : {cp.shown(se.interval(v), 3)} | {cp.shown(se.interval(b[k]), 3) if k in b else 'non lu'}" for k, v in a.items()]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="commande", required=True)
    truth, playing, reader = (sub.add_parser(n) for n in ("reel", "jouer", "lire"))
    playing.add_argument("matchs", type=int)
    playing.add_argument("--debut", type=int, required=True)
    playing.add_argument("--minutes", type=float, default=28.8)
    reader.add_argument("--moteur", nargs="+", required=True)
    reader.add_argument("--reel", required=True)
    for p in (truth, playing):
        p.add_argument("--json", required=True)
        p.add_argument("--processus", type=int, default=4)
    args = parser.parse_args(argv)
    start = time.time()
    if args.commande == "lire":
        print(report(se.load(args.moteur), se.load([args.reel])))
        return
    with ProcessPoolExecutor(max_workers=args.processus) as pool:
        if args.commande == "reel":
            se.write(list(pool.map(real_match, sr.skillcorner_ids())), args.json)
        else:
            check_series(args.debut, args.matchs)
            se.write(list(pool.map(play, range(args.debut, args.debut + args.matchs), [args.minutes] * args.matchs)), args.json)
    print(f"{(time.time() - start) / 60.0:.1f} min")


if __name__ == "__main__":
    main()
