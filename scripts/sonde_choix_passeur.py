r"""À qui un passeur donne-t-il le ballon, et juge-t-il la distance ou le temps qu'aura son partenaire ? (V2, ticket v2-realisme/L190d,
étape 1), moteur inchangé.

Une passe = ses candidats (`COLUMNS`, une ligne par coéquipier de champ), décrits par la même fonction `candidates` au moteur et sur les 20
matchs réels SkillCorner, depuis la seule image du départ : la vraie réception n'est jamais lue dans le choix. Contrat, formes de la gêne et
seuils : fiche du ticket ; aucun n'est une constante du moteur.

Usage :
  uv run python -m scripts.sonde_choix_passeur reel --processus 4 --json reel.json
  uv run python -m scripts.sonde_choix_passeur jouer 36 --debut N --processus 4 --json moteur.json
  uv run python -m scripts.sonde_choix_passeur reunir a.json b.json --json moteur.json
  uv run python -m scripts.sonde_choix_passeur choix --processus 4 --json reel.json
  uv run python -m scripts.sonde_choix_passeur garde --json reel.json
  uv run python -m scripts.sonde_choix_passeur moteur --json moteur.json --reel reel.json"""

from __future__ import annotations

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)

import argparse
import math
import time
from collections import deque
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache

import numpy as np

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts import sonde_espace_receveur as se
from scripts import suivi_reel as sr
from scripts.graines_validation import check_series
from v2engine import match
from v2engine.couloirs import lateral
from v2engine.decision import REACTION_S
from v2engine.geometry import Vec2
from v2engine.movement import PlayerState, time_to_reach_s
from v2engine.possession import PRESSURE_RADIUS_M, RECEPTION_CALM_S

SPEED_FRAMES = 3  # images de 0,1 s avant le départ, pour lire la vitesse
FLIGHT = {"réel": (0.376, 0.0640), "moteur": (0.248, 0.0811)}  # durée prévue (s) = a + b x longueur, relevés du L190a
LOST_S = 5.0
SHIFTS = (0, -2, 2, -5, 5)
VOTING = ("0", "-2", "+2")
LENGTHS_M, FREE_M, NEAR_PATH_M = (6.0, 10.0, 15.0, 20.0, 30.0), (3.0, 5.0, 8.0, 12.0), (1.0, 2.0, 4.0)
AHEAD_DEG, BACK_DEG, PATH_CAP_M = 60.0, 120.0, 8.0
REFERENCE = 2  # tranche 5-8 m
FORMS = ("actuelle", "prolongée", "temps libre")
COLUMNS = ("choisi", "longueur", "angle", "tiers", "trajet", "adversaire", *FORMS, "vu", "tiers du receveur", "adversaire vu",
           "côté", "côté prévu", "avance", "côté du passeur", "avance du passeur")  # les cinq derniers : ticket v2-realisme/L190e
C = {name: k for k, name in enumerate(COLUMNS)}
DRAWS, RIDGE = 500, 1e-4
ESTABLISHED, NOT = "établi", "non établi"
SELF, NEXT, LATER = WAYS = "par lui-même", "sur sa passe suivante", "plus tard"


# --- une passe ----------------------------------------------------------------------------------------------------------------

@lru_cache(maxsize=1)
def average_notes() -> dict[str, float]:
    """Notes physiques moyennes de nos joueurs de champ : celles des vrais sont inconnues."""
    players = [p for club in load_clubs(CLUBS_PATH, "Ligue 1") for p in club.players if p.poste != "GK" and p.attributes]
    return {name: sum(p.attributes[name] for p in players) / len(players) for name in ("Pace", "Acceleration", "Agility")}


def runner(x: float, y: float, vx: float, vy: float) -> PlayerState:
    notes = average_notes()
    return PlayerState(name="x", team="away", poste="DC", position=Vec2(x, y), velocity=Vec2(vx, vy), pace=notes["Pace"],
                       acceleration=notes["Acceleration"], stamina=60.0, home_target=Vec2(x, y), attributes=dict(notes))


def speed(men: dict[str, se.Man], past: dict[str, se.Man], name: str) -> tuple[float, float]:
    """Vitesse (m/s) sur `SPEED_FRAMES` images ; nulle si le joueur n'y était pas."""
    if name not in past:
        return 0.0, 0.0
    a, b = past[name], men[name]
    return (b.x - a.x) * se.FRAMES_PER_S / SPEED_FRAMES, (b.y - a.y) * se.FRAMES_PER_S / SPEED_FRAMES


def meeting(server: se.Man, mate: se.Man, v: tuple[float, float], law: tuple[float, float]) -> tuple[float, float, float]:
    """Durée prévue du vol (s) et place du receveur, course tenue, quand le ballon arrive."""
    t = law[0] + law[1] * se.gap(server, mate)
    for _ in range(3):
        x, y = mate.x + v[0] * t, mate.y + v[1] * t
        t = law[0] + law[1] * math.hypot(x - server.x, y - server.y)
    return t, x, y


def share(value: float) -> float:
    return min(1.0, max(0.0, value))


def off_path(server: se.Man, mate: se.Man, foes: list[se.Man]) -> float:
    """Distance (m) au trajet de l'adversaire le plus proche, entre le passeur et le receveur ; `se.CAP_M` : personne."""
    lx, ly = mate.x - server.x, mate.y - server.y
    length = math.hypot(lx, ly)
    best = se.CAP_M
    if length > 0.0:
        for foe in foes:
            along = ((foe.x - server.x) * lx + (foe.y - server.y) * ly) / length
            if 0.0 < along < length:
                best = min(best, abs((foe.x - server.x) * ly - (foe.y - server.y) * lx) / length)
    return best


def candidates(passer: str, target: str, men: dict[str, se.Man], past: dict[str, se.Man], law: tuple[float, float]) -> list[list[float]] | None:
    """Une passe : une ligne par coéquipier de champ du passeur, le visé compris (`COLUMNS`) ; None s'il manque quelqu'un."""
    if passer not in men or target not in men or men[target].keeper or men[target].team != men[passer].team:
        return None
    server, foes = men[passer], se.rivals(men, men[passer].team)
    if not foes:
        return None
    moves = {n: speed(men, past, n) for n in men}
    runners = {n: runner(f.x, f.y, *moves[n]) for n, f in foes.items()}
    way = 1.0 if server.team == "home" else -1.0
    rows = []
    for name, mate in men.items():
        if mate.team != server.team or mate.keeper or name == passer:
            continue
        closest = foes[se.nearest(mate, foes)]
        near = se.gap(mate, closest)
        t, x, y = meeting(server, mate, moves[name], law)
        later = min(math.hypot(f.x + moves[n][0] * t - x, f.y + moves[n][1] * t - y) for n, f in foes.items())
        first = min(time_to_reach_s(r, Vec2(x, y), REACTION_S) for r in runners.values())
        angle = math.degrees(math.atan2(abs(mate.y - server.y), way * (mate.x - server.x)))
        rows.append([float(name == target), round(se.gap(server, mate), 2), round(angle, 1), se.third(server),
                     round(off_path(server, mate, list(foes.values())), 2), round(min(near, se.CAP_M), 2),
                     round(share(1.0 - near / PRESSURE_RADIUS_M), 4), round(share(1.0 - later / PRESSURE_RADIUS_M), 4),
                     round(share(1.0 - (first - t) / RECEPTION_CALM_S), 4), float(mate.seen), se.third(mate), float(closest.seen),
                     *(round(v, 1) for v in (lateral(mate.team, mate.y), lateral(mate.team, y), se.advance(mate),
                                             lateral(server.team, server.y), se.advance(server)))])
    return rows


# --- suivi réel ---------------------------------------------------------------------------------------------------------------

def how_lost(events: list[dict], k: int) -> str | None:
    """Comment le ballon de la possession `k` est perdu dans les `LOST_S` (`WAYS`) ; None : gardé."""
    if not lost_soon(events, k):
        return None
    if k + 1 < len(events) and events[k + 1]["team_id"] == events[k]["team_id"] and not events[k]["game_interruption_after"]:
        return LATER
    return NEXT if events[k]["end_type"] == "pass" else SELF


def lost_soon(events: list[dict], k: int) -> bool:
    """Le ballon de la possession `k` est-il à l'adversaire, ou sorti avec remise pour lui, dans les `LOST_S` ? Ni tir, ni faute obtenue avant."""
    first, limit = events[k], int(events[k]["frame_start"]) + LOST_S * se.FRAMES_PER_S
    for a in events[k:]:
        if a["period"] != first["period"] or int(a["frame_start"]) > limit:
            return False
        if a["team_id"] != first["team_id"]:
            return True
        if a["end_type"] in ("shot", "foul_suffered"):
            return False
        if a["game_interruption_after"]:
            return a["game_interruption_after"].endswith("_against") and int(a["frame_end"]) <= limit
    return False


def aimed_passes(events: list[dict], heights: dict, kept=None) -> list[tuple[int, str, str, int | None]]:
    """(image du départ, passeur, receveur visé, rang de la possession du receveur ; None : passe non reçue, dite réussie ou non).
    `kept` : tri selon la hauteur du ballon ; sans lui, les passes au sol."""
    kept, out = kept or se.on_ground, []
    for k, (a, b) in enumerate(zip(events, events[1:])):
        if not se.ordinary_pass(a):
            continue
        start = int(a["frame_end"])
        if not kept(heights, start, int(b["frame_start"]) if b["period"] == a["period"] else start + se.FRAMES_PER_S):
            continue
        if se.received(a, b):
            out.append((start, a["player_id"], b["player_id"], k + 1))
        elif a["pass_outcome"] in ("successful", "unsuccessful") and a["player_targeted_id"]:
            out.append((start, a["player_id"], str(int(float(a["player_targeted_id"]))), None))
    return out


def real_match(match_id: str) -> dict:
    events = se.possessions(match_id)
    passes = aimed_passes(events, se.ball_heights(match_id))
    wanted = {start + s - w for start, *_ in passes for s in SHIFTS for w in (0, SPEED_FRAMES)}
    photos = {f.number: {p.id: se.Man(p.team, p.x, p.y, p.role == "GK", p.detected) for p in f.players}
              for f in sr.read_skillcorner(match_id) if f.number in wanted}
    out: dict[str, list] = {f"{s:+d}" if s else "0": [] for s in SHIFTS}
    for start, passer, target, k in passes:
        for s in SHIFTS:
            men = photos.get(start + s, {})
            rows = candidates(passer, target, men, photos.get(start + s - SPEED_FRAMES, {}), FLIGHT["réel"])
            if rows is not None:
                out[f"{s:+d}" if s else "0"].append({"candidats": rows, "reçue": k is not None, "perdue": None if k is None else lost_soon(events, k),
                                                            "comment": None if k is None else how_lost(events, k)})
    return {"match": match_id, "passes": out}


# --- sonde du moteur ----------------------------------------------------------------------------------------------------------

class ChoiceProbe(se.PassProbe):
    """Les passes du `L190a`, avec leurs candidats au départ et ce que devient le ballon après la réception."""

    def __init__(self, seed: int, keep_cases: bool = False) -> None:
        super().__init__(seed, keep_cases)
        self.past: deque = deque(maxlen=SPEED_FRAMES + 2)
        self.passes: list[dict] = []
        self.follow: list[list] = []  # passe reçue, équipe, instant de la réception, receveur, comment elle se perdrait à cet instant

    def install(self):
        restore, real_execute = super().install(), match._execute

        def execute(ball, holder, action, *args, **kwargs):
            if action.kind == "shot":  # le ballon n'est pas perdu, il est joué
                self.follow.clear()
            for one in self.follow:
                if holder.team == one[1]:
                    one[4] = LATER if holder.name != one[3] or one[4] == LATER else NEXT if action.kind == "pass" else SELF
            return real_execute(ball, holder, action, *args, **kwargs)
        match._execute = execute

        def undo() -> None:
            match._execute = real_execute
            restore()
        return undo

    def settle(self, holder, men, now_s) -> None:
        passer, target, before, start_s = self.open
        super().settle(holder, men, now_s)
        if holder == passer:
            return
        past = {round((start_s - t) * se.FRAMES_PER_S): m for t, m in self.past}
        got = holder is not None and men[holder].team == before[passer].team
        if got and men[holder].keeper:
            return
        rows = candidates(passer, holder if got else target, before, past.get(SPEED_FRAMES, {}), FLIGHT["moteur"])
        if rows is None:
            return
        one = {"candidats": rows, "reçue": got, "perdue": False if got else None, "comment": None}
        self.passes.append(one)
        if got:
            self.follow.append([one, before[passer].team, now_s, holder, SELF])

    def __call__(self, now_s, players, ball, scoring_team) -> None:
        self.past.append((now_s, se.photo(players)))
        super().__call__(now_s, players, ball, scoring_team)
        side = next((p.team for p in players if p.name == ball.holder), None)
        against = side if ball.restart is None else ball.restart.team
        still = []
        for watched in self.follow:
            one, team, since, who, way = watched
            if ball.holder is not None and side == team and ball.holder != who:
                watched[4] = LATER
            if now_s - since > LOST_S + 1e-9 or scoring_team is not None:
                continue
            if against is not None and against != team:
                one["perdue"], one["comment"] = True, way
            elif ball.restart is None:
                still.append(watched)
        self.follow = still


def play(i: int, duration_minutes: float = 90.0, keep_cases: bool = False) -> dict:
    probe = ChoiceProbe(i, keep_cases)
    out = se.play(i, duration_minutes, keep_cases=keep_cases, collector=probe)
    return {k: v for k, v in out.items() if k in ("graine", "affiche", "score", "empreinte", "comptes", "cas")} | {"passes": {"0": probe.passes}}


# --- quel coéquipier ? (logit conditionnel) -------------------------------------------------------------------------------------

def tranche(values: np.ndarray, limits: tuple[float, ...], reference: int) -> np.ndarray:
    """Une colonne de 0 et de 1 par tranche, sauf la tranche de référence."""
    k = np.searchsorted(limits, values, side="right")
    return np.column_stack([k == j for j in range(len(limits) + 1) if j != reference]).astype(float)


def controls(t: np.ndarray) -> np.ndarray:
    """Ce qui guide le choix hors de la place du receveur : longueur, direction croisée avec le tiers, adversaire près du trajet."""
    way = np.searchsorted((AHEAD_DEG, BACK_DEG), t[:, C["angle"]], side="right")
    crossed = np.column_stack([(way == w) & (t[:, C["tiers"]] == k) for w in (0, 2) for k in range(se.THIRDS)]).astype(float)
    # termes continus : sans eux, la longueur qui reste dans une tranche passe dans le temps libre, qui contient la durée du ballon
    length, angle, path = t[:, C["longueur"]] / 10.0, np.radians(t[:, C["angle"]]), np.minimum(t[:, C["trajet"]], PATH_CAP_M) / 4.0
    smooth = [length, length ** 2, *(np.cos(angle) * (t[:, C["tiers"]] == k) for k in range(se.THIRDS)), np.cos(2.0 * angle), path, path ** 2]
    return np.column_stack([tranche(t[:, C["longueur"]], LENGTHS_M, 2), crossed, tranche(t[:, C["trajet"]], NEAR_PATH_M, len(NEAR_PATH_M)), *smooth])


def by_distance(t: np.ndarray) -> np.ndarray:
    return tranche(t[:, C["adversaire"]], FREE_M, REFERENCE)


def by_form(name: str):
    return lambda t: t[:, (C[name],)]


class Choices:
    """Les passes de plusieurs matchs, prêtes pour l'ajustement : `x` par candidat, `start` : premier candidat de chaque passe."""

    def __init__(self, matches: list[np.ndarray], sizes: list[np.ndarray], feature) -> None:
        t = np.concatenate(matches)
        self.x = np.hstack([feature(t), controls(t)])
        self.sizes = np.concatenate(sizes).astype(int)
        self.start = np.concatenate([[0], np.cumsum(self.sizes)[:-1]]).astype(int)
        self.chosen = t[:, C["choisi"]] == 1.0
        assert np.array_equal(np.add.reduceat(self.chosen, self.start), np.ones(len(self.start)))
        self.match = np.repeat(np.arange(len(matches)), [len(s) for s in sizes])

    def chances(self, beta: np.ndarray) -> np.ndarray:
        u = self.x @ beta
        u = np.exp(u - np.repeat(np.maximum.reduceat(u, self.start), self.sizes))
        return u / np.repeat(np.add.reduceat(u, self.start), self.sizes)

    def fit(self, weights: np.ndarray | None = None, beta: np.ndarray | None = None) -> np.ndarray:
        """Maximum de vraisemblance (Newton) ; `weights` : poids de chaque match."""
        w = np.ones(len(self.start)) if weights is None else weights[self.match]
        each, beta = np.repeat(w, self.sizes), np.zeros(self.x.shape[1]) if beta is None else beta
        for _ in range(60):
            p = self.chances(beta)
            mean = np.add.reduceat(self.x * p[:, None], self.start)
            slope = self.x.T @ (each * (self.chosen - p)) - RIDGE * beta
            curve = (self.x * (each * p)[:, None]).T @ self.x - (mean * w[:, None]).T @ mean + RIDGE * np.eye(len(beta))
            move = np.linalg.solve(curve, slope)
            beta = beta + move * min(1.0, 5.0 / max(np.abs(move).max(), 1e-12))
            if np.abs(move).max() < 1e-7:
                return beta
        raise RuntimeError("ajustement non terminé")

    def likelihood(self, beta: np.ndarray) -> np.ndarray:
        """Log-vraisemblance de chaque passe."""
        return np.log(self.chances(beta)[self.chosen])


def passes_of(rows: list[dict], name: str, keep=None, seen_only: bool = True, foe_seen: bool = False) -> tuple[list[np.ndarray], list[np.ndarray], list[list[dict]]]:
    """Par match : candidats, nombre de candidats de chaque passe, passes. Une passe à moins de deux candidats ne dit rien d'un choix."""
    tables, sizes, kept = [], [], []
    for r in rows:
        picked = []
        for one in r["passes"][name]:
            t = np.array(one["candidats"], float)
            t = t[t[:, C["vu"]] == 1.0] if seen_only else t
            t = t[t[:, C["adversaire vu"]] == 1.0] if foe_seen else t
            if len(t) >= 2 and t[:, C["choisi"]].any() and (keep is None or keep(one, t)):
                picked.append((t, one))
        tables.append(np.concatenate([t for t, _ in picked]) if picked else np.zeros((0, len(COLUMNS))))
        sizes.append(np.array([len(t) for t, _ in picked], int))
        kept.append([one for _, one in picked])
    return tables, sizes, kept


def resampled(n: int, seed: int = 190) -> np.ndarray:
    """Poids des matchs de chaque tirage."""
    rng = np.random.default_rng(seed)
    return np.array([np.bincount(rng.integers(0, n, n), minlength=n) for _ in range(DRAWS)], float)


def coefficients(data: Choices, n: int, first: int) -> np.ndarray:
    """Les `first` premiers coefficients : point, puis tirages par matchs."""
    whole = data.fit()
    return np.array([whole[:first]] + [data.fit(w, whole)[:first] for w in resampled(n)])


def held_out(data: Choices, n: int) -> np.ndarray:
    """Vraisemblance moyenne par passe de chaque match, jugé par un modèle ajusté sur les autres ; (somme, nombre)."""
    whole, out = data.fit(), []
    for m in range(n):
        weights = np.ones(n)
        weights[m] = 0.0
        out.append((data.likelihood(data.fit(weights, whole))[data.match == m].sum(), (data.match == m).sum()))
    return np.array(out)


def gain(a: np.ndarray, b: np.ndarray) -> tuple[float, float, float]:
    """Vraisemblance par passe de `a` moins celle de `b`, mêmes passes."""
    assert np.array_equal(a[:, 1], b[:, 1])
    d, w = a[:, 0] - b[:, 0], resampled(len(a))
    return se.interval(np.array([d.sum() / a[:, 1].sum(), *((w @ d) / (w @ a[:, 1]))]))


FOE_SEEN = "candidats dont l'adversaire le plus proche est vu"
PICKS = {"passes reçues": lambda one, t: one["reçue"], FOE_SEEN: None,
         **{f"tiers {k + 1}": lambda one, t, k=k: t[0, C["tiers"]] == k for k in range(se.THIRDS)}}


def read_choice(rows: list[dict], name: str, keep: str | None = None, seen_only: bool = True) -> dict:
    """V1 et V2 dans un cas ; `keep` : une sélection de `PICKS`."""
    tables, sizes, _ = passes_of(rows, name, PICKS.get(keep), seen_only, keep == FOE_SEEN)
    n = len(tables)
    space = coefficients(Choices(tables, sizes, by_distance), n, len(FREE_M))
    judged = {f: Choices(tables, sizes, by_form(f)) for f in FORMS}
    scores = {f: held_out(d, n) for f, d in judged.items()}
    return {"passes": int(sum(map(len, sizes))), "candidats": float(np.concatenate(sizes).mean()),
            "tranches": [se.interval(space[:, j]) for j in range(space.shape[1])],
            "vraisemblance": {f: float(s[:, 0].sum() / s[:, 1].sum()) for f, s in scores.items()},
            "poids": {f: float(d.fit()[0]) for f, d in judged.items()},
            "gains": {(a, b): gain(scores[a], scores[b]) for a, b in (("prolongée", "actuelle"), ("temps libre", "actuelle"), ("temps libre", "prolongée"))}}


def v1(cases: dict[str, dict]) -> bool:
    return all(c["tranches"][-1][1] > 0.0 for c in cases.values())


def better(cases: dict[str, dict]) -> list[str]:
    """Formes qui prédisent mieux que l'actuelle dans tous les cas."""
    return [f for f in FORMS[1:] if all(c["gains"][(f, "actuelle")][1] > 0.0 for c in cases.values())]


def kept_form(cases: dict[str, dict]) -> str | None:
    """Forme retenue ; None : aucune ne bat l'actuelle. Les deux la battent : la plus prédictive si l'écart est établi partout, sinon le temps libre."""
    good = better(cases)
    if len(good) < 2:
        return good[0] if good else None
    return "prolongée" if all(c["gains"][("temps libre", "prolongée")][2] < 0.0 for c in cases.values()) else "temps libre"


def balanced_weight(t: np.ndarray, form: str, lost: np.ndarray) -> np.ndarray:
    """Sommes par case (tiers du receveur, longueur) d'un match : nombre, gêne, gêne², gardés, gêne x gardés."""
    g, kept = t[:, C[form]], 1.0 - lost
    cell = t[:, C["tiers du receveur"]].astype(int) * (len(LENGTHS_M) + 1) + np.searchsorted(LENGTHS_M, t[:, C["longueur"]], side="right")
    return np.array([np.bincount(cell, v, se.THIRDS * (len(LENGTHS_M) + 1)) for v in (np.ones(len(g)), g, g * g, kept, g * kept)])


def weight(rows: list[dict], form: str, name: str = "0") -> dict:
    """Part du ballon gardée 5 s après la réception = k x (1 - p x gêne) : p, k et la part perdue par tranche de gêne. « p égal » : à tiers du
    receveur et longueur égaux (même pente dans chaque case, rapportée à la part gardée d'un receveur libre)."""
    sums, cells = [], []
    for r in rows:
        ones = [one for one in r["passes"][name] if one["reçue"]]
        t = np.array([next(x for x in one["candidats"] if x[0] == 1.0) for one in ones], float).reshape(-1, len(COLUMNS))
        seen = t[:, C["vu"]] == 1.0  # place estimée : hors du compte, comme dans le choix
        ones, t = [one for one, s in zip(ones, seen) if s], t[seen]
        got = np.column_stack([t[:, C[form]], np.array([one["perdue"] for one in ones], float)])
        cells.append(balanced_weight(t, form, got[:, 1]))
        g, kept = got[:, 0], 1.0 - got[:, 1]
        cell = np.minimum((g * 4).astype(int), 3)
        sums.append([len(g), g.sum(), (g * g).sum(), kept.sum(), (g * kept).sum(), *np.bincount(cell, minlength=4), *np.bincount(cell, got[:, 1], 4)])
    s = np.array(sums)
    every = np.vstack([s.sum(0), resampled(len(s)) @ s])
    n, a, aa, k, ak = every[:, :5].T
    slope = (n * ak - a * k) / (n * aa - a * a)
    top = (k - slope * a) / n
    with np.errstate(invalid="ignore", divide="ignore"):
        lost = every[:, 9:13] / every[:, 5:9]
    q = np.tensordot(np.vstack([np.ones(len(s)), resampled(len(s))]), np.array(cells), 1)
    filled = np.maximum(q[:, 0], 1.0)
    inner = (q[:, 4] - q[:, 1] * q[:, 3] / filled).sum(1) / (q[:, 2] - q[:, 1] ** 2 / filled).sum(1)
    return {"p": se.interval(-slope / top), "p égal": se.interval(-inner / ((k - inner * a) / n)), "k": se.interval(top), "perdu": [se.interval(lost[:, j]) for j in range(4)], "passes": every[0, 5:9].astype(int).tolist()}


def kept_by_space(rows: list[dict], name: str = "0") -> dict:
    """Part des ballons encore à nous 5 s après la réception selon l'adversaire au départ (tranches de `FREE_M`), à tiers du receveur, sens de la
    passe (avant, côté, arrière) et longueur égaux : même écart entre tranches dans chaque case (moindres carrés), rapporté à la part moyenne. Tirages par matchs."""
    size, n_cells = len(FREE_M) + 1, se.THIRDS * 3 * (len(LENGTHS_M) + 1)
    grids, places, ways = [], [], []
    for r in rows:
        ones = [one for one in r["passes"][name] if one["reçue"]]
        t = np.array([next(x for x in one["candidats"] if x[0] == 1.0) for one in ones], float).reshape(-1, len(COLUMNS))
        seen = t[:, C["vu"]] == 1.0
        ones, t = [one for one, s in zip(ones, seen) if s], t[seen]
        k = np.searchsorted(FREE_M, t[:, C["adversaire"]], side="right")
        way = np.searchsorted((AHEAD_DEG, BACK_DEG), t[:, C["angle"]], side="right")
        cell = (t[:, C["tiers du receveur"]].astype(int) * 3 + way) * (len(LENGTHS_M) + 1) + np.searchsorted(LENGTHS_M, t[:, C["longueur"]], side="right")
        kept = np.array([not one["perdue"] for one in ones], float)
        grids.append(np.array([np.bincount(cell * size + k, v, n_cells * size) for v in (np.ones(len(k)), kept)]).reshape(2, n_cells, size))
        places.append(np.bincount(k, t[:, C["adversaire"]], size))
        ways.append([np.bincount(k, [one.get("comment") == w for one in ones], size) for w in WAYS])
    grids, places, ways = np.array(grids), np.array(places), np.array(ways, float)

    def curve(weights: np.ndarray) -> np.ndarray:
        n, kept = np.tensordot(weights, grids, 1)
        total = np.maximum(n.sum(1), 1e-9)
        curve_ = np.diag(n.sum(0)) - (n / total[:, None]).T @ n
        slope = kept.sum(0) - (n / total[:, None]).T @ kept.sum(1)
        b = np.linalg.lstsq(curve_, slope, rcond=None)[0]
        return b + (kept.sum() - (n.sum(0) * b).sum()) / n.sum()
    every = np.vstack([np.ones(len(rows)), resampled(len(rows))])
    k = np.array([curve(w) for w in every])
    counts = grids[:, 0].sum((0, 1))
    raw = np.tensordot(every, ways, 1) / np.tensordot(every, grids[:, 0].sum(1), 1)[:, None, :]
    return {"passes": counts.astype(int).tolist(), "place": (places.sum(0) / counts).tolist(), "gardé": [se.interval(k[:, j]) for j in range(size)],
            "rapport": [se.interval(k[:, j] / k[:, -1]) for j in range(size)], "écart": se.interval(k[:, -1] - k[:, REFERENCE]),
            "comment": {w: [se.interval(raw[:, i, j]) for j in range(size)] for i, w in enumerate(WAYS)}}


def p1(curves: dict[str, dict]) -> bool:
    return all(c["écart"][1] > 0.0 for c in curves.values())


def preference(rows: list[dict], name: str = "0", seed: int = 190, seen_only: bool = True) -> np.ndarray:
    """Coefficient de « 12 m et plus » contre « 5-8 m » : point, puis tirages par matchs."""
    tables, sizes, _ = passes_of(rows, name, None, seen_only)
    data, n = Choices(tables, sizes, by_distance), len(tables)
    whole, j = data.fit(), len(FREE_M) - 1
    return np.array([whole[j]] + [data.fit(w, whole)[j] for w in resampled(n, seed)])


def p2(real: dict[str, np.ndarray], ours: np.ndarray) -> dict[str, tuple[float, float, float]]:
    """Écart réel − moteur de la préférence, contre le réel à chaque décalage ; tirages indépendants des deux côtés."""
    return {n: se.interval(np.concatenate([[r[0] - ours[0]], r[1:] - ours[1:]])) for n, r in real.items()}


# --- lecture ------------------------------------------------------------------------------------------------------------------

def curve_lines(c: dict) -> list[str]:
    names = ("0-3", "3-5", "5-8", "8-12", "12 et plus")
    return ["    gardé 5 s, à tiers, sens et longueur égaux : " + " ; ".join(f"{n} {shown(v, 3)}" for n, v in zip(names, c["gardé"])),
            f"    12 et plus moins 5-8 : {shown(c['écart'], 3)}",
            "    K(d) / K(12 et plus) : " + " ; ".join(f"{p:.1f} m {shown(v, 3)} ({n})" for p, v, n in zip(c["place"], c["rapport"], c["passes"]))]


def curve_report(rows: list[dict], voting: tuple[str, ...] = VOTING) -> str:
    curves, out = {n: kept_by_space(rows, n) for n in voting}, []
    for n, c in curves.items():
        out += [f"  {n}", *curve_lines(c)]
    out.append(f"  => P1 (mieux gardé à 12 m et plus qu'à 5-8 m) : {ESTABLISHED if p1(curves) else NOT}")
    out += [f"  perdu {w}, brut : " + " ; ".join(shown(v, 3) for v in curves[voting[0]]["comment"][w]) for w in WAYS]
    return "\n".join(out)


def known_figures(rows: list[dict]) -> dict[str, float]:
    """Passes reçues : avance de liberté du choisi sur la moyenne des candidats, son adversaire au départ (`L190a` : + 0,46 m ; 7,8 m)."""
    near = np.array([(next(x[C["adversaire"]] for x in one["candidats"] if x[0] == 1.0), np.mean([x[C["adversaire"]] for x in one["candidats"]]))
                     for r in rows for one in r["passes"]["0"] if one["reçue"]])
    return {"avance de liberté": float((near[:, 0] - near[:, 1]).mean()), "adversaire au départ": float(near[:, 0].mean())}


def _preference(job) -> np.ndarray:
    return preference(*job)


def ours_report(ours: list[dict], real: list[dict], pool=map) -> str:
    mine, *truth, every = pool(_preference, [(ours, "0", 191), *((real, n) for n in VOTING), (real, "0", 190, False)])
    gaps = p2(dict(zip(VOTING, truth)), mine)
    out = [f"{len(ours)} matchs du moteur, {len(real)} réels", *(f"  validité, {k} : {v:.2f} m" for k, v in known_figures(ours).items()), f"  préférence pour 12 m et plus contre 5-8 m : moteur {shown(se.interval(mine))}"]
    out += [f"    réel {n} : {shown(se.interval(t))} ; réel − moteur {shown(gaps[n])}" for n, t in zip(VOTING, truth)]
    out.append(f"  => P2 (préférence plus faible que la vraie) : {ESTABLISHED if all(g[1] > 0.0 for g in gaps.values()) else NOT}")
    out.append(f"  sans vote, réel tous coéquipiers {shown(se.interval(every))} ; réel − moteur {shown(p2({'0': every}, mine)['0'])}")
    return "\n".join([*out, "\nBallon gardé au moteur, sans vote", *curve_report(ours, ("0",)).split("\n")])


def shown(v, digits: int = 2) -> str:
    return f"{v[0]:+.{digits}f} [{v[1]:+.{digits}f} ; {v[2]:+.{digits}f}]"


def described(label: str, c: dict) -> list[str]:
    return [f"  {label} : {c['passes']} passes, {c['candidats']:.1f} candidats",
            "    adversaire au départ, contre 5 à 8 m : " + " ; ".join(f"{n} {shown(v)}" for n, v in zip(("0-3", "3-5", "8-12", "12 et plus"), c["tranches"])),
            "    vraisemblance par passe, match laissé de côté : " + " ; ".join(f"{f} {v:.4f} (coefficient {c['poids'][f]:+.2f})" for f, v in c["vraisemblance"].items()),
            "    gains : " + " ; ".join(f"{a} - {b} {shown(v, 4)}" for (a, b), v in c["gains"].items())]


def choice_report(rows: list[dict], pool=map) -> str:
    extra = {"-5 images": ("-5", None, True), "+5 images": ("+5", None, True), "tous les coéquipiers, vus ou non": ("0", None, False)} | {
        name: ("0", name, True) for name in PICKS}
    names = [*VOTING, *extra]
    jobs = [(rows, n) for n in VOTING] + [(rows, *extra[n]) for n in extra]
    cases = dict(zip(names, pool(_read, jobs)))
    votes = {n: cases[n] for n in VOTING}
    out = [f"{len(rows)} vrais matchs", "\nCas qui votent (décalage de l'image du départ)"]
    for n in VOTING:
        out += described(n, cases[n])
    form = kept_form(votes)
    out += [f"  => V1 (12 m et plus préféré à 5-8 m) : {ESTABLISHED if v1(votes) else NOT}",
            f"  => V2 (forme qui bat l'actuelle partout) : {', '.join(better(votes)) or 'aucune'} ; retenue : {form or 'aucune'}",
            f"  => {'CONTINUER' if v1(votes) and form else 'PAS DE CODE'}", "\nSans vote"]
    for n in extra:
        out += described(n, cases[n])
    if form:
        for f in (form, FORMS[0]):
            w = weight(rows, f)
            out += [f"\nPoids de la gêne « {f} » : p à tiers du receveur et longueur égaux {shown(w['p égal'])} ; p brut {shown(w['p'])} ; k {shown(w['k'])}",
                    "  ballon perdu dans les 5 s, gêne de 0 à 1 par quarts : " + " ; ".join(f"{shown(v, 3)} ({n})" for v, n in zip(w["perdu"], w["passes"]))]
    return "\n".join(out)


def _read(job) -> dict:
    return read_choice(*job)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="commande", required=True)
    playing, truth, joining, reading = (commands.add_parser(n) for n in ("jouer", "reel", "reunir", "choix"))
    keeping, comparing = commands.add_parser("garde"), commands.add_parser("moteur")
    comparing.add_argument("--reel", required=True)
    playing.add_argument("matchs", type=int)
    playing.add_argument("--debut", type=int, required=True)
    playing.add_argument("--minutes", type=float, default=90.0)
    joining.add_argument("fichiers", nargs="+")
    for p in (playing, truth, reading, keeping, comparing):
        p.add_argument("--processus", type=int, default=4)
    for p in (playing, truth, joining, reading, keeping, comparing):
        p.add_argument("--json", required=True)
    args = parser.parse_args(argv)
    start = time.time()
    if args.commande == "reunir":
        matches = sorted(se.load(args.fichiers), key=lambda m: m["graine"])
        se.write(matches, args.json)
        print(f"{len(matches)} matchs réunis")
        return
    with ProcessPoolExecutor(max_workers=args.processus) as pool:
        if args.commande == "jouer":
            check_series(args.debut, args.matchs)
            se.write(list(pool.map(play, range(args.debut, args.debut + args.matchs), [args.minutes] * args.matchs)), args.json)
        elif args.commande == "reel":
            se.write(list(pool.map(real_match, sr.skillcorner_ids())), args.json)
        elif args.commande == "garde":
            print(curve_report(se.load([args.json])))
        elif args.commande == "moteur":
            print(ours_report(se.load([args.json]), se.load([args.reel]), pool.map))
        else:
            print(choice_report(se.load([args.json]), pool.map))
    print(f"{(time.time() - start) / 60.0:.1f} min")


if __name__ == "__main__":
    main()
