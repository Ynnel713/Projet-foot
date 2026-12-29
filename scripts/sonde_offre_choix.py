r"""Trop peu de passes vers les ailes : l'offre (qui s'y trouve) ou le choix (qui est servi) ? (V2, ticket v2-realisme/L190e, étape 1),
moteur inchangé.

Une passe = ses candidats (`sonde_choix_passeur.candidates`), avec leur place en largeur et celle du passeur. Un logit conditionnel par côté
redonne la part de passes vers chaque couloir ; croiser les situations d'un côté avec les choix de l'autre partage l'écart réel − moteur en trois :
la place du passeur, l'offre et le choix. Contrat et seuils : fiche du ticket ; aucun n'est une constante du moteur, aucun ne le règle.

Usage :
  uv run python -m scripts.sonde_offre_choix reel --processus 4 --json reel.json
  uv run python -m scripts.sonde_offre_choix jouer 36 --debut N --processus 4 --json moteur.json
  uv run python -m scripts.sonde_offre_choix reunir a.json b.json --json moteur.json
  uv run python -m scripts.sonde_offre_choix lire --moteur moteur.json --reel reel.json --processus 4"""

from __future__ import annotations

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)

import argparse
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from ligue1sim.pitch_geometry import PENALTY_AREA_DEPTH_M
from scripts import sonde_choix_passeur as cp
from scripts import sonde_espace_receveur as se
from scripts import suivi_reel as sr
from scripts.graines_validation import check_series
from v2engine import match
from v2engine.couloirs import LANE_EDGES_M
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M

C = cp.C
WIDE_M, AXIS_M = LANE_EDGES_M[3], LANE_EDGES_M[2]
AXIS, HALF, WIDE = ZONES = (0, 1, 2)  # couloirs gauche et droit réunis
ZONE_NAMES = ("axe", "demi-espaces", "ailes")
CELLS = se.THIRDS * len(ZONES)  # place du passeur : tiers x couloir
LANE_COLUMNS = 2 * CELLS + 2  # goût pour un couloir : demi-espace et aile selon la place du passeur, puis du côté opposé
PLACE, OFFER, CHOICE = PARTS = ("place du passeur", "offre", "choix")
PLACEMENT, PASSER, UNCLEAR, NO_GAP, UNREADABLE = "placement", "choix", "ambigu", "pas d'écart établi", "mesure illisible"
VALID_GAP, FREE_WING_M, STEP_M, SIDEWAYS_M, REACH_M, POCKET_FREE_M = 0.03, 8.0, 10.0, 20.0, 25.0, 5.0
SAMPLE = 10  # une image de possession sur dix : une par seconde
QUICK_DRAWS = 100  # lectures sans vote


# --- relevé ---------------------------------------------------------------------------------------------------------------------

def wide_mates(men: dict[str, se.Man], holder: str) -> list[int]:
    """Coéquipiers de champ du porteur dans l'axe, les demi-espaces et sur les ailes."""
    team = men[holder].team
    z = zones(np.array([m.y - PITCH_WIDTH_M / 2.0 for n, m in men.items() if m.team == team and n != holder and not m.keeper]))
    return np.bincount(z, minlength=len(ZONES)).tolist()


def zones(side: np.ndarray) -> np.ndarray:
    """Couloir d'écarts à l'axe ; une limite est au couloir le plus proche de l'axe, comme `couloirs.lane`."""
    return np.searchsorted((AXIS_M, WIDE_M), np.abs(side), side="left")


class OfferProbe(cp.ChoiceProbe):
    """Les passes du L190d, plus les passes hautes (à part), l'espace du receveur d'une passe reçue et la présence sur les ailes."""

    def __init__(self, seed: int, keep_cases: bool = False) -> None:
        super().__init__(seed, keep_cases)
        self.high, self.up, self.presence, self.steps = [], False, [0, 0, 0, 0], 0

    def install(self):
        restore, real_execute = super().install(), match._execute

        def execute(ball, holder, action, players, rivals_, goal, keeper, now_s, set_piece, fouls, shots, lost, memory=None, header=None):
            up = action.kind == "pass" and action.lofted and not lost and header is None and not holder.in_hands
            up = up and not (set_piece or self.restart or ball.box_restart_taker == holder.name)
            before = se.photo(players) if up else None
            out = real_execute(ball, holder, action, players, rivals_, goal, keeper, now_s, set_piece, fouls, shots, lost, memory, header)
            if up:
                self.open, self.up = (holder.name, action.target.name, before, now_s), True
            elif self.open is not None and self.open[3] == now_s:
                self.up = False
            return out
        match._execute = execute

        def undo() -> None:
            match._execute = real_execute
            restore()
        return undo

    def settle(self, holder, men, now_s) -> None:
        passer, target, before, start_s = self.open
        if not self.up:
            count = len(self.passes)
            super().settle(holder, men, now_s)
            if len(self.passes) > count:
                self.passes[-1]["espace"] = space(passer, holder, before, men) if self.passes[-1]["reçue"] else None
            return
        self.open = None
        if holder == passer:
            return
        got = holder is not None and men[holder].team == before[passer].team
        if got and men[holder].keeper:
            return
        past = {round((start_s - t) * se.FRAMES_PER_S): m for t, m in self.past}
        rows = cp.candidates(passer, holder if got else target, before, past.get(cp.SPEED_FRAMES, {}), cp.FLIGHT["moteur"])
        if rows is not None:
            self.high.append({"candidats": rows, "reçue": got})

    def __call__(self, now_s, players, ball, scoring_team) -> None:
        super().__call__(now_s, players, ball, scoring_team)
        if ball.holder is not None and ball.restart is None:
            self.steps += 1
            men = se.photo(players)
            if self.steps % SAMPLE == 0 and not men[ball.holder].keeper:
                self.presence = [a + b for a, b in zip(self.presence, [1, *wide_mates(men, ball.holder)])]


def space(passer: str, receiver: str, before: dict, after: dict) -> list[float] | None:
    """Adversaire du receveur au départ et à la réception, réception dans la zone de D-59, receveur vu (comme au L190a)."""
    row = se.facts(passer, receiver, before, after, 0.0)
    if row is None:
        return None
    return [row[se.C["d0"]], row[se.C["d1"]], float(row[se.C["poche"]]), float(before[receiver].seen and after[receiver].seen)]


def play(i: int, duration_minutes: float = 90.0) -> dict:
    probe = OfferProbe(i)
    out = se.play(i, duration_minutes, collector=probe)
    return {k: v for k, v in out.items() if k in ("graine", "affiche", "score", "empreinte", "comptes")} | {
        "passes": {"0": probe.passes, "hautes": probe.high}, "présence": probe.presence}


def in_the_air(heights: dict, start: int, stop: int) -> bool:
    """Ballon vu pendant la première seconde, et pas au sol."""
    seen = any(heights.get(k) is not None for k in range(start, min(start + se.FRAMES_PER_S, stop) + 1))
    return seen and not se.on_ground(heights, start, stop)


def real_match(match_id: str) -> dict:
    events, heights = se.possessions(match_id), se.ball_heights(match_id)
    ground, high = cp.aimed_passes(events, heights), cp.aimed_passes(events, heights, in_the_air)
    stopped = {int(a["frame_end"]): se.after_stoppage(a) for a in events}
    wanted = {start + s - w for start, *_ in ground + high for s in cp.SHIFTS for w in (0, cp.SPEED_FRAMES)}
    wanted |= {int(events[k]["frame_start"]) for *_, k in ground if k is not None}
    photos, presence = {}, [0, 0, 0, 0]
    for f in sr.read_skillcorner(match_id):
        sampled = f.number % SAMPLE == 0 and f.holder is not None
        if f.number not in wanted and not sampled:
            continue
        men = {p.id: se.Man(p.team, p.x, p.y, p.role == "GK", p.detected) for p in f.players}
        if f.number in wanted:
            photos[f.number] = men
        if sampled and f.holder in men and not men[f.holder].keeper:
            presence = [a + b for a, b in zip(presence, [1, *wide_mates(men, f.holder)])]
    out: dict[str, list] = {named(s): [] for s in cp.SHIFTS} | {"hautes": []}
    jobs = [(p, s, named(s)) for p in ground for s in cp.SHIFTS] + [(p, 0, "hautes") for p in high]
    for (start, passer, target, k), s, name in jobs:
        men = photos.get(start + s, {})
        rows = cp.candidates(passer, target, men, photos.get(start + s - cp.SPEED_FRAMES, {}), cp.FLIGHT["réel"])
        if rows is None:
            continue
        one = {"candidats": rows, "reçue": k is not None, "arrêt": stopped[start]}
        if name == "0":
            one["espace"] = None if k is None else space(passer, target, men, photos.get(int(events[k]["frame_start"]), {}))
        out[name].append(one)
    return {"match": match_id, "passes": out, "présence": presence}


def named(shift: int) -> str:
    return f"{shift:+d}" if shift else "0"


# --- modèle ---------------------------------------------------------------------------------------------------------------------

def cell_of(t: np.ndarray) -> np.ndarray:
    return t[:, C["tiers"]].astype(int) * len(ZONES) + zones(t[:, C["côté du passeur"]])


def lanes(t: np.ndarray, column: str) -> np.ndarray:
    """Goût pour un couloir, contre l'axe : selon la place du passeur, plus le côté opposé pour un passeur hors de l'axe."""
    z, cell = zones(t[:, C[column]]), cell_of(t)
    across = (t[:, C[column]] * t[:, C["côté du passeur"]] < 0.0) & (cell % len(ZONES) != AXIS)
    return np.column_stack([(z == a) & (cell == c) for a in (HALF, WIDE) for c in range(CELLS)] + [(z == a) & across for a in (HALF, WIDE)])


class Side:
    """Les passes d'un côté, prêtes à être jugées par les coefficients de l'autre."""

    def __init__(self, picked: list[list[np.ndarray]], column: str = "côté") -> None:
        tables = [np.concatenate(m) for m in picked]
        self.n, self.data = len(tables), cp.Choices(tables, [np.array([len(t) for t in m]) for m in picked],
                                                    lambda t: np.hstack([lanes(t, column), cp.by_distance(t)]).astype(float))
        t = np.concatenate(tables)
        self.cell, z = cell_of(t[self.data.start]), zones(t[:, C[column]])
        self.target = np.column_stack([z == k for k in ZONES]).astype(float)
        self.wide = np.add.reduceat(self.target[:, WIDE], self.data.start).astype(int)

    def curve(self, beta: np.ndarray) -> np.ndarray:
        """Inverse de la courbure de la vraisemblance, tous les matchs."""
        d, p = self.data, self.data.chances(beta)
        mean = np.add.reduceat(d.x * p[:, None], d.start)
        return np.linalg.inv((d.x * p[:, None]).T @ d.x - mean.T @ mean + cp.RIDGE * np.eye(len(beta)))

    def refit(self, w: np.ndarray, beta: np.ndarray, inverse: np.ndarray) -> np.ndarray:
        """Même maximum que `Choices.fit`, sans recalculer la courbure à chaque pas ; sinon, `Choices.fit`."""
        d, each = self.data, np.repeat(w[self.data.match], self.data.sizes)
        start = beta
        for _ in range(60):
            move = inverse @ (d.x.T @ (each * (d.chosen - d.chances(beta))) - cp.RIDGE * beta)
            beta = beta + move
            if np.abs(move).max() < 1e-6:
                return beta
            if not np.abs(beta).max() < 1e3:
                break
        return d.fit(w, start)

    def served(self, beta: np.ndarray, w: np.ndarray) -> np.ndarray:
        """[place du passeur, 1 + couloir] : nombre de passes, puis passes vers chaque couloir, si ces situations étaient jugées avec `beta`."""
        by_pass = np.add.reduceat(self.target * self.data.chances(beta)[:, None], self.data.start)
        each = w[self.data.match]
        return np.column_stack([np.bincount(self.cell, each, CELLS), *(np.bincount(self.cell, each * by_pass[:, k], CELLS) for k in ZONES)])

    def misfit(self) -> tuple[float, float]:
        """Écart moyen entre part prédite et part vue, par nombre de coéquipiers sur les ailes, match laissé de côté ; écart par place, tout compris."""
        whole, one = self.data.fit(), np.ones(self.n)
        inverse = self.curve(whole)
        chosen, got = self.target[self.data.chosen, WIDE], np.zeros(len(self.data.start))
        for m in range(self.n):
            w = one.copy()
            w[m] = 0.0
            mine = self.data.match == m
            got[mine] = np.add.reduceat(self.target[:, WIDE] * self.data.chances(self.refit(w, whole, inverse)), self.data.start)[mine]
        k = np.minimum(self.wide, 3)
        held = sum(abs((got[k == j] - chosen[k == j]).sum()) for j in range(4)) / len(got)
        s = self.served(whole, one)
        return float(held), float(np.abs(s[:, 1 + WIDE] - np.bincount(self.cell, chosen, CELLS)).max() / len(got))


def mixed(lane: np.ndarray, rest: np.ndarray) -> np.ndarray:
    return np.concatenate([lane[:LANE_COLUMNS], rest[LANE_COLUMNS:]])


def parts(ours: Side, real: Side, bo: np.ndarray, br: np.ndarray, wo: np.ndarray, wr: np.ndarray) -> np.ndarray:
    """[place, offre, choix, dont goût du couloir, offre A, choix A] x couloir : l'écart réel − moteur (formules de la fiche)."""
    s = {(a, b): side.served(beta, w) for a, side, w in (("m", ours, wo), ("r", real, wr))
         for b, beta in (("m", bo), ("r", br), ("lane", mixed(br, bo)), ("rest", mixed(bo, br)))}
    count = {a: s[a, a][:, 0] for a in "mr"}
    assert count["m"].all() and count["r"].all(), "une place du passeur sans passe"
    p = {a: count[a] / count[a].sum() for a in "mr"}
    rate = {k: v[:, 1:] / v[:, :1] for k, v in s.items()}
    total = {k: v[:, 1:].sum(0) / v[:, 0].sum() for k, v in s.items()}
    mean = (p["m"] + p["r"]) / 2.0
    lane = sum(rate[a, "lane"] - rate[a, "m"] + rate[a, "r"] - rate[a, "rest"] for a in "mr") / 4.0
    return np.array([(p["r"] - p["m"]) @ (rate["r", "r"] + rate["m", "m"]) / 2.0,
                     mean @ (rate["r", "m"] - rate["m", "m"] + rate["r", "r"] - rate["m", "r"]) / 2.0,
                     mean @ (rate["m", "r"] - rate["m", "m"] + rate["r", "r"] - rate["r", "m"]) / 2.0,
                     mean @ lane,
                     (total["r", "m"] - total["m", "m"] + total["r", "r"] - total["m", "r"]) / 2.0,
                     (total["m", "r"] - total["m", "m"] + total["r", "r"] - total["r", "m"]) / 2.0])


def _drawn(job) -> list[np.ndarray]:
    ours, real, weights, (bo, co), (br, cr) = job
    return [parts(ours, real, ours.refit(wo, bo, co), real.refit(wr, br, cr), wo, wr) for wo, wr in weights]


def shared(ours: Side, real: Side, pool=map, workers: int = 1, draws: int | None = None) -> np.ndarray:
    """[tirage, ligne de `parts`, couloir] ; matchs retirés des deux côtés, indépendamment, modèles réajustés."""
    draws = cp.DRAWS if draws is None else draws
    bo, br = ours.data.fit(), real.data.fit()
    pairs = list(zip(cp.resampled(ours.n, 191)[:draws], cp.resampled(real.n, 190)[:draws]))
    chunks = [(ours, real, pairs[k::workers], (bo, ours.curve(bo)), (br, real.curve(br))) for k in range(workers)]
    return np.array([parts(ours, real, bo, br, np.ones(ours.n), np.ones(real.n)), *(p for c in pool(_drawn, chunks) for p in c)])


def reading(d: np.ndarray, z: int = WIDE) -> dict:
    v = d[:, :, z]
    return {"écart": se.interval(v[:, :3].sum(1)), **{k: se.interval(v[:, j]) for j, k in enumerate(PARTS)}, "choix − offre": se.interval(v[:, 2] - v[:, 1]),
            "goût du couloir": se.interval(v[:, 3]), "offre A": se.interval(v[:, 4]), "choix A": se.interval(v[:, 5])}


def verdict(cases: list[dict]) -> str:
    """Tous les cas qui votent doivent dire la même chose."""
    if not all(c["écart"][1] > 0.0 for c in cases):
        return NO_GAP
    if all(c["choix − offre"][2] < 0.0 and c["offre"][1] > 0.0 for c in cases):
        return PLACEMENT
    if all(c["choix − offre"][1] > 0.0 and c["choix A"][0] >= c["écart"][0] / 2.0 for c in cases):
        return PASSER
    return UNCLEAR


# --- choix des passes -----------------------------------------------------------------------------------------------------------

def is_cross(t: np.ndarray) -> bool:
    """Passe haute partie d'une aile, dans le dernier tiers, vers la surface."""
    him = t[t[:, 0] == 1.0][0]
    return bool(zones(him[[C["côté du passeur"]]])[0] == WIDE and him[C["tiers"]] == se.THIRDS - 1 and abs(him[C["côté"]]) <= WIDE_M
                and him[C["avance"]] >= PITCH_LENGTH_M - PENALTY_AREA_DEPTH_M)


def pick(rows: list[dict], name: str = "0", seen: bool = False, reach: float | None = None, high: bool = False, running: bool = False) -> list[list[np.ndarray]]:
    """Par match, la table de chaque passe retenue ; au moins deux candidats, le choisi compris."""
    out = []
    for r in rows:
        mine = []
        for k, one in enumerate(r["passes"][name] + (r["passes"]["hautes"] if high else [])):
            if running and one.get("arrêt"):
                continue
            t = np.array(one["candidats"], float)
            t = t[t[:, C["vu"]] == 1.0] if seen else t
            t = t if reach is None else t[t[:, C["longueur"]] <= reach]
            if len(t) >= 2 and t[:, 0].any() and not (k >= len(r["passes"][name]) and is_cross(t)):
                mine.append(t)
        out.append(mine)
    return out


# --- portrait -------------------------------------------------------------------------------------------------------------------

def portrait(rows: list[dict]) -> dict[str, tuple[float, float, float]]:
    """La boussole des lots de passes : parts et nombres par passe, D-59, intervalles par matchs."""
    lines = []
    for r in rows:
        passes = r["passes"]["0"]
        t = [np.array(one["candidats"], float) for one in passes]
        got, him = np.array([one["reçue"] for one in passes], bool), np.array([x[x[:, 0] == 1.0][0] for x in t])
        aimed, start, n = zones(him[:, C["côté"]]), zones(him[:, C["côté du passeur"]]), len(t)
        mates = np.array([np.bincount(zones(x[:, C["côté"]]), minlength=3) for x in t])
        free = sum(((zones(x[:, C["côté"]]) == WIDE) & (x[:, C["adversaire"]] >= FREE_WING_M)).sum() for x in t)
        turn = np.radians(him[:, C["angle"]])
        along, across = him[:, C["longueur"]] * np.cos(turn), him[:, C["longueur"]] * np.abs(np.sin(turn))
        pocket = np.array([one["espace"] for one in passes if one.get("espace") and one["espace"][2] and one["espace"][3]], float).reshape(-1, 4)
        line = {}
        for z, label in enumerate(ZONE_NAMES):
            line[f"passes vers : {label}"] = ((aimed == z).sum(), n)
            line[f"passes reçues : {label}"] = (((aimed == z) & got).sum(), got.sum())
            line[f"passeur : {label}"] = ((start == z).sum(), n)
            line[f"coéquipiers au moment d'une passe : {label}"] = (mates[:, z].sum(), n)
            line[f"coéquipiers pendant toute la possession : {label}"] = (r["présence"][1 + z], r["présence"][0])
        line |= {"coéquipiers seuls à 8 m sur les ailes, par passe": (free, n), "passes reçues": (got.sum(), n),
                 "recule de 10 m ou plus": ((along <= -STEP_M).sum(), n), "avance de 10 m ou plus": ((along >= STEP_M).sum(), n),
                 "de côté de 20 m ou plus": ((across >= SIDEWAYS_M).sum(), n),
                 "D-59, libre à 5 m à la réception": ((pocket[:, 1] > POCKET_FREE_M).sum(), len(pocket)),
                 "D-59, libre à 5 m au départ": ((pocket[:, 0] > POCKET_FREE_M).sum(), len(pocket))}
        lines.append(line)
    s = np.array([list(line.values()) for line in lines], float)
    every = np.tensordot(np.vstack([np.ones(len(s)), cp.resampled(len(s))]), s, 1)
    with np.errstate(invalid="ignore", divide="ignore"):
        out = {k: se.interval(every[:, j, 0] / every[:, j, 1]) for j, k in enumerate(lines[0])}
    return out | {"cas de D-59": (float(s[:, list(lines[0]).index("D-59, libre à 5 m au départ"), 1].sum()),) * 3}


# --- lecture --------------------------------------------------------------------------------------------------------------------

SILENT = {"-5 images": ({}, {"name": "-5"}, "côté"), "+5 images": ({}, {"name": "+5"}, "côté"), "vus par la caméra seulement": ({}, {"seen": True}, "côté"),
          "candidats à 25 m ou moins": ({"reach": REACH_M}, {"reach": REACH_M}, "côté"), "au sol et hautes, sans les centres": ({"high": True}, {"high": True}, "côté"),
          "couloir au point de rencontre prévu": ({}, {}, "côté prévu"), "réel sans les suites d'arrêt": ({}, {"running": True}, "côté")}


def lines_of(d: np.ndarray) -> list[str]:
    out = []
    for z in (WIDE, AXIS):
        r = reading(d, z)
        out.append(f"  {ZONE_NAMES[z]} : écart {cp.shown(r['écart'], 3)} = " + " ; ".join(f"{k} {cp.shown(r[k], 3)}" for k in PARTS))
        out.append(f"    choix − offre {cp.shown(r['choix − offre'], 3)} ; dans le choix, goût du couloir {cp.shown(r['goût du couloir'], 3)} ; "
                   f"lecture A : offre {cp.shown(r['offre A'], 3)}, choix {cp.shown(r['choix A'], 3)}")
    return out


def known(ours: list[dict], real: list[dict]) -> dict[str, tuple[float, float, float]]:
    """Chiffres déjà connus (L190a, L190d) : lu, attendu, tolérance. Aucun ne parle des couloirs."""
    m, t = cp.known_figures(ours), portrait(real)
    return {"moteur, avance de liberté (m)": (m["avance de liberté"], 0.46, 0.11), "moteur, adversaire au départ (m)": (m["adversaire au départ"], 7.8, 0.78),
            "réel, passes": (float(sum(len(r["passes"]["0"]) for r in real)), 11609.0, 0.5), "réel, reçues": (t["passes reçues"][0], 0.901, 0.0006),
            "réel, reculent": (t["recule de 10 m ou plus"][0], 0.114, 0.0006), "réel, avancent": (t["avance de 10 m ou plus"][0], 0.193, 0.0006),
            "réel, cas de D-59": (t["cas de D-59"][0], 221.0, 0.5)}


def _misfit(side: Side) -> tuple[float, float]:
    return side.misfit()


def report(ours: list[dict], real: list[dict], pool=map, workers: int = 1) -> str:
    """La validité d'abord ; manquée, ni portrait ni partage."""
    figures = known(ours, real)
    out = [f"{len(ours)} matchs du moteur ({sum(len(r['passes']['0']) for r in ours)} passes), {len(real)} vrais", "\nValidité",
           *(f"  {k} : {v:.4g} (attendu {e:.4g} ± {tol:.2g})" for k, (v, e, tol) in figures.items())]
    mine, truth = Side(pick(ours)), {n: Side(pick(real, n)) for n in cp.VOTING}
    fits = dict(zip(("moteur", *truth), pool(_misfit, [mine, *truth.values()])))
    out += [f"  modèle, {n} : match laissé de côté {f[0]:.4f} ; par place du passeur (convergence seule) {f[1]:.5f}" for n, f in fits.items()]
    if not (all(abs(v - e) <= tol for v, e, tol in figures.values()) and all(f[0] <= VALID_GAP and f[1] <= 0.001 for f in fits.values())):
        return "\n".join([*out, f"\n=> VERDICT : {UNREADABLE}"])
    a, b = portrait(ours), portrait(real)
    out += ["\nPortrait : moteur | réel", *(f"  {k} : {cp.shown(a[k], 3)} | {cp.shown(b[k], 3)}" for k in a)]
    votes = []
    for n, side in truth.items():
        d = shared(mine, side, pool, workers)
        votes.append(reading(d))
        out += [f"\nRéel {n}", *lines_of(d)]
    out.append(f"\n=> VERDICT : {verdict(votes)}\n\nSans vote")
    for n, (for_ours, for_real, column) in SILENT.items():
        out += [f"{n}", *lines_of(shared(Side(pick(ours, **for_ours), column), Side(pick(real, **for_real), column), pool, workers, min(QUICK_DRAWS, cp.DRAWS)))]
    return "\n".join(out)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="commande", required=True)
    truth, playing, joining, reader = (sub.add_parser(n) for n in ("reel", "jouer", "reunir", "lire"))
    playing.add_argument("matchs", type=int)
    playing.add_argument("--debut", type=int, required=True)
    playing.add_argument("--minutes", type=float, default=90.0)
    joining.add_argument("fichiers", nargs="+")
    reader.add_argument("--moteur", nargs="+", required=True)
    reader.add_argument("--reel", required=True)
    for p in (truth, playing, joining):
        p.add_argument("--json", required=True)
    for p in (truth, playing, reader):
        p.add_argument("--processus", type=int, default=4)
    args = parser.parse_args(argv)
    start = time.time()
    if args.commande == "reunir":
        se.write(sorted(se.load(args.fichiers), key=lambda m: m["graine"]), args.json)
        return
    with ProcessPoolExecutor(max_workers=args.processus) as pool:
        if args.commande == "reel":
            se.write(list(pool.map(real_match, sr.skillcorner_ids())), args.json)
        elif args.commande == "jouer":
            check_series(args.debut, args.matchs)
            se.write(list(pool.map(play, range(args.debut, args.debut + args.matchs), [args.minutes] * args.matchs)), args.json)
        else:
            print(report(se.load(args.moteur), se.load([args.reel]), pool.map, args.processus))
    print(f"{(time.time() - start) / 60.0:.1f} min")


if __name__ == "__main__":
    main()
