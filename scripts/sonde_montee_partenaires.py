r"""Après une passe au sol vers l'avant, quand et pourquoi les partenaires du passeur montent-ils trop ? (V2, ticket v2-realisme/L27c, D-143, étape 1) Même
lecture sur 20 vrais matchs SkillCorner et dans les nôtres. Moteur inchangé, lecture seule.

Partenaires : les cinq coéquipiers de champ les plus proches du passeur au départ de la passe, receveur exclu (`sonde_passe_et_va`). Avance : mètres gagnés
vers le but adverse depuis le départ de la passe, de 2 s avant à 4 s après. Nos passes sont repesées sur celles du réel (gain du ballon, tiers du passeur).
`ligne` : hauteur des quatre joueurs de champ les plus reculés (médiane) selon celle du porteur, possession de 5 s ou plus. Contrat : fiche du ticket.

Usage :
  uv run python -m scripts.sonde_montee_partenaires reel --json reel.json
  uv run python -m scripts.sonde_montee_partenaires jouer 36 --debut 13000 --json moteur.json
  uv run python -m scripts.sonde_montee_partenaires puissance --moteur lot-*.json --reel reel.json     # demi-intervalles, sans aucun écart
  uv run python -m scripts.sonde_montee_partenaires lire --moteur lot-*.json --reel reel.json"""

from __future__ import annotations

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)

import argparse
import math
import statistics
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from scripts import sonde_choix_passeur as cp
from scripts import sonde_espace_receveur as se
from scripts import sonde_largeur_possession as lp
from scripts import sonde_passe_et_va as g
from scripts import suivi_reel as sr
from scripts.graines_validation import check_series
from v2engine import match
from v2engine.bloc import LINE_BALL_FOLLOW
from v2engine.cerveau import APPEL
from v2engine.possession import LONG_PASS_M

SEEDS, REAL = range(13000, 13036), 20
BEFORE_S, AFTER_S, LATE_S = 2.0, 2.0, 4.0
GROUPS = lp.GROUPS  # à leur place, en appel, autre rôle ; au moteur seulement
MOMENTS = ("- 2 s", "- 1 s", "réception", "+ 2 s", "+ 4 s")
FIELDS = ("gain", "tiers", "vol", *MOMENTS, *(f"{w}, {n}" for n in GROUPS for w in ("nombre", "avance")))
N = {n: k for k, n in enumerate(FIELDS)}
GAINS_M = (5.0, 12.0)  # bornes des tranches de gain du ballon
CELLS = 3 * (len(GAINS_M) + 1)
SETTLED_S, LINE_BAND_M, LAST = 5.0, (10.0, 80.0), 4  # ligne : possession posée ; au-delà de 80 m le plafond du moteur joue
LEAST_M, HALF = 0.65, 0.5
READER = (0.40, 0.60)  # notre propre pente, consigne 0,5 : hors de là, la ligne n'est pas lisible
HEIGHT_BIN_M, BINS = 10.0, 7
NOTHING, PLACES, RUNS, MIXED = "excès non établi ou trop petit", "les joueurs à leur place portent l'excès", "les appels portent l'excès", "cause dispersée"
UNSEEN = "NE PAS LIRE"
SLOPE, EARLY, NO_FORM = "forme 1 : suivi du ballon plus faible", "forme 2 : ligne tenue pendant le vol", "aucune forme : dette"


def reading(passer: str, receiver: str, shot, received_s: float, dead_s: float | None, strict: bool, roles: dict | None = None) -> list[float] | None:
    """Une passe (`FIELDS`). `shot(k)` : joueurs `k` dixièmes après le départ (négatif : avant), None s'ils manquent ; `strict` : passeur et partenaires vus par la
    caméra au départ et à 2 s."""
    first, last = shot(0), shot(round(AFTER_S * se.FRAMES_PER_S))
    if first is None or last is None or passer not in first or receiver not in first or passer not in last or (dead_s is not None and dead_s <= AFTER_S + 1e-9):
        return None
    me, him = first[passer], first[receiver]
    if me.keeper or him.keeper or se.gap(me, him) > LONG_PASS_M or (strict and not (me.seen and last[passer].seen)):
        return None
    side, caught = g.way(me.team), shot(round(received_s * se.FRAMES_PER_S))
    if side * (him.x - me.x) < 0.0 or caught is None or receiver not in caught:
        return None
    others = {n: m for n, m in first.items() if m.team == me.team and not m.keeper and n not in (passer, receiver) and n in last and (not strict or (m.seen and last[n].seen))}
    near = sorted(others, key=lambda n: se.gap(me, others[n]))[:g.MATES]
    if len(near) < g.MATES:
        return None

    def rise(k: int) -> float:
        men = shot(k)
        return math.nan if men is None or any(n not in men for n in near) else sum(side * (men[n].x - first[n].x) for n in near) / g.MATES
    late = math.nan if dead_s is not None and dead_s <= LATE_S + 1e-9 else rise(round(LATE_S * se.FRAMES_PER_S))
    row = [side * (caught[receiver].x - me.x), se.third(me), received_s, rise(-round(BEFORE_S * se.FRAMES_PER_S)), rise(-se.FRAMES_PER_S), rise(round(received_s * se.FRAMES_PER_S)),
           rise(round(AFTER_S * se.FRAMES_PER_S)), late]
    for group in range(len(GROUPS)):
        mine = [n for n in near if roles is not None and group_of(roles.get(n)) == group]
        row += [len(mine), sum(side * (last[n].x - first[n].x) for n in mine)]
    return [round(v, 3) for v in row]


def group_of(role: str | None) -> int:
    return 0 if role in lp.AT_PLACE else 1 if role == APPEL else 2


def line_point(men: dict[str, se.Man], holder: str) -> list[float] | None:
    """[hauteur du porteur, hauteur de la dernière ligne de son équipe, équipe (1 : domicile), joueurs de cette ligne vus par la caméra], depuis leur but."""
    who = men[holder]
    mates = sorted((m for m in men.values() if m.team == who.team and not m.keeper), key=se.advance)
    if who.keeper or len(mates) != lp.TEAM or not LINE_BAND_M[0] <= se.advance(who) <= LINE_BAND_M[1]:
        return None
    return [round(se.advance(who), 2), round(statistics.median(se.advance(m) for m in mates[:LAST]), 2), int(who.team == "home"), sum(m.seen for m in mates[:LAST])]


# --- moteur -------------------------------------------------------------------------------------------------------------------------

class RiseProbe(se.PassProbe):
    def __init__(self, seed: int) -> None:
        super().__init__(seed)
        self.frames: dict[int, dict[str, se.Man]] = {}
        self.intent: dict[str, str] = {}
        self.follow: list[dict] = []
        self.last_s: float | None = None
        self.table: list[list[float]] = []
        self.line: list[list[float]] = []
        self.lost = {"non reçue ou perdue avant 2 s": 0, "écartée": 0}
        self.team, self.team_since = None, 0.0

    def install(self):
        restore, real_think = super().install(), match.think

        def think(player, *args, **kwargs):
            out = real_think(player, *args, **kwargs)
            self.intent[player.name] = out.role
            return out
        match.think = think

        def undo() -> None:
            match.think = real_think
            restore()
        return undo

    def settle(self, holder, men, now_s) -> None:
        passer, _, before, start_s = self.open
        super().settle(holder, men, now_s)
        for one in self.follow:
            if one["départ"] == start_s and one["passeur"] == passer:
                if holder is None or holder == passer or men[holder].team != before[passer].team:
                    one["mort"] = now_s
                else:
                    one["receveur"], one["reçu"] = holder, now_s

    def __call__(self, now_s, players, ball, scoring_team) -> None:
        if self.open is not None and now_s <= self.open[3] + 0.1 + 1e-9 and self.open[3] != self.last_s:
            passer, _, before, start_s = self.open
            self.last_s, self.frames[round(start_s * 10)] = start_s, before
            self.follow.append({"passeur": passer, "équipe": before[passer].team, "départ": start_s, "rôles": dict(self.intent), "receveur": None, "reçu": None, "mort": None})
        super().__call__(now_s, players, ball, scoring_team)
        men, tick = se.photo(players), round(now_s * 10)
        self.frames.setdefault(tick, men)
        for old in [k for k in self.frames if k < tick - round(10 * (BEFORE_S + LATE_S)) - 2]:
            del self.frames[old]
        held, dead = men[ball.holder].team if ball.holder is not None else None, ball.restart is not None or scoring_team is not None
        for one in self.follow:
            if one["mort"] is None and now_s > one["départ"] + 1e-9 and (dead or held not in (None, one["équipe"])):
                one["mort"] = now_s
        self._line(now_s, men, ball.holder, held, dead, tick)
        for one in [o for o in self.follow if now_s - o["départ"] >= LATE_S - 1e-9]:
            self.follow.remove(one)
            self.close(one)

    def _line(self, now_s, men, holder, held, dead, tick) -> None:
        if dead or (held is not None and held != self.team):
            self.team, self.team_since = None if dead else held, now_s
        if holder is not None and not dead and tick % 5 == 0 and now_s - self.team_since >= SETTLED_S:
            point = line_point(men, holder)
            if point is not None:
                self.line.append(point)

    def close(self, one: dict) -> None:
        start = round(one["départ"] * 10)
        dead_s = None if one["mort"] is None else one["mort"] - one["départ"]
        if one["receveur"] is None or (dead_s is not None and dead_s <= AFTER_S + 1e-9):
            self.lost["non reçue ou perdue avant 2 s"] += 1
            return
        row = reading(one["passeur"], one["receveur"], lambda k: self.frames.get(start + k), one["reçu"] - one["départ"], dead_s, False, one["rôles"])
        if row is None:
            self.lost["écartée"] += 1
        else:
            self.table.append(row)


def play(i: int, duration_minutes: float = 28.8) -> dict:
    probe = RiseProbe(i)
    out = se.play(i, duration_minutes, collector=probe)
    return {k: out[k] for k in ("graine", "score", "empreinte")} | {"lignes": probe.table, "ligne": probe.line, "à part": probe.lost}


# --- suivi réel -----------------------------------------------------------------------------------------------------------------------

def settled(events: list[dict]) -> list[tuple[int, str]]:
    """(image, porteur), toutes les 0,5 s, équipe en possession depuis 5 s ou plus."""
    out, team, since = [], None, 0
    for k, one in enumerate(events):
        start, end = int(one["frame_start"]), int(one["frame_end"])
        broken = k == 0 or events[k - 1]["period"] != one["period"] or events[k - 1]["game_interruption_after"]
        if broken or one["team_id"] != team:
            team, since = one["team_id"], start
        first = max(start, since + round(SETTLED_S * se.FRAMES_PER_S))
        out += [(n, one["player_id"]) for n in range(first, end + 1) if n % 5 == 0]
    return out


def real_match(match_id: str) -> dict:
    events = se.possessions(match_id)
    passes = [(start, passer, who, k) for start, passer, who, k in cp.aimed_passes(events, se.ball_heights(match_id)) if k is not None and not se.after_stoppage(events[k - 1])]
    calm, span = settled(events), range(-round(BEFORE_S * se.FRAMES_PER_S), round(LATE_S * se.FRAMES_PER_S) + 1)
    wanted = {start + j for start, *_ in passes for j in span} | {n for n, _ in calm}
    photos = {f.number: {p.id: se.Man(p.team, p.x, p.y, p.role == "GK", p.detected) for p in f.players} for f in sr.read_skillcorner(match_id) if f.number in wanted}
    rows, wide, out = [], [], {"non reçue ou perdue avant 2 s": 0, "écartée": 0}
    for start, passer, who, k in passes:
        dead, _ = g.dead_and_back(events, k, passer, start)
        dead_s = None if dead is None else (dead - start) / se.FRAMES_PER_S
        if dead_s is not None and dead_s <= AFTER_S + 1e-9:
            out["non reçue ou perdue avant 2 s"] += 1
            continue
        caught = (int(events[k]["frame_start"]) - start) / se.FRAMES_PER_S
        row, loose = (reading(passer, who, lambda j, s=start: photos.get(s + j), caught, dead_s, seen) for seen in (True, False))
        if loose is not None:
            wide.append(loose)
        if row is None:
            out["écartée"] += 1
        else:
            rows.append(row)
    points = [line_point(photos[n], who) for n, who in calm if who in photos.get(n, {})]
    return {"match": match_id, "lignes": rows, "larges": wide, "ligne": [p for p in points if p is not None], "à part": out}


# --- lecture --------------------------------------------------------------------------------------------------------------------------

def cell(t: np.ndarray) -> np.ndarray:
    return (3 * np.digitize(t[:, N["gain"]], GAINS_M) + np.clip(t[:, N["tiers"]], 0, 2)).astype(int)


def sums(rows: list[dict], value, key: str = "lignes") -> np.ndarray:
    """(matchs, cases, 2) : somme de `value` et nombre de passes lues."""
    out = np.zeros((len(rows), CELLS, 2))
    for m, r in enumerate(rows):
        t = np.array(r[key], float).reshape(-1, len(FIELDS))
        v, c = np.asarray(value(t), float), cell(t)
        good = np.isfinite(v)
        np.add.at(out[m, :, 0], c[good], v[good])
        np.add.at(out[m, :, 1], c[good], 1.0)
    return out


def drawn(rows: list[dict], value, seed: int, key: str = "lignes") -> np.ndarray:
    """(1 + tirages, cases, 2), matchs rééchantillonnés ; le premier est le point."""
    s = sums(rows, value, key)
    return np.einsum("dm,mcv->dcv", np.vstack([np.ones(len(s)), cp.resampled(len(s), seed)]), s)


def pair(ours: list[dict], real: list[dict], value, key: str = "lignes") -> tuple[np.ndarray, np.ndarray]:
    """(moteur repesé, réel), point puis tirages : cases remplies des deux côtés, poids des vraies passes."""
    a, b = drawn(ours, value, 191), drawn(real, value, 190, key)
    both = (a[..., 1] > 0) & (b[..., 1] > 0)
    weight = np.where(both, b[..., 1], 0.0)
    weight /= weight.sum(1, keepdims=True)
    with np.errstate(invalid="ignore", divide="ignore"):
        return tuple(np.where(both, weight * x[..., 0] / x[..., 1], 0.0).sum(1) for x in (a, b))


def column(name: str):
    return lambda t: t[:, N[name]]


def carried(ours: list[dict], real: list[dict]) -> dict[str, np.ndarray]:
    """Part de l'excès à 2 s portée par chaque groupe : (avance du groupe − avance réelle moyenne) × part des partenaires, sur l'excès."""
    wanted = pair(ours, real, column("+ 2 s"))
    excess = wanted[0] - wanted[1]
    weights = {}
    for n in GROUPS:
        gained, count = (pair(ours, real, lambda t, w=w, n=n: t[:, N[f"{w}, {n}"]] / g.MATES if len(t) else t[:, 0])[0] for w in ("avance", "nombre"))
        weights[n] = (gained - count * wanted[1]) / excess
    return weights


def points(r: dict, seen_only: bool = False) -> np.ndarray:
    p = np.array(r["ligne"], float).reshape(-1, 4)
    return p[p[:, 3] == LAST] if seen_only else p


def heights(rows: list[dict], seen_only: bool = False) -> np.ndarray:
    """Répartition des hauteurs du porteur, par tranches de `HEIGHT_BIN_M`."""
    b = np.concatenate([points(r, seen_only)[:, 0] for r in rows])
    n = np.bincount(height_bin(b), minlength=BINS).astype(float)
    return n / n.sum()


def height_bin(b: np.ndarray) -> np.ndarray:
    return np.clip((b - LINE_BAND_M[0]) // HEIGHT_BIN_M, 0, BINS - 1).astype(int)


def slope(rows: list[dict], seed: int, wanted: np.ndarray | None = None, seen_only: bool = False) -> np.ndarray:
    """Mètres de ligne par mètre de ballon, à match et équipe égaux : point, puis tirages. `wanted` : répartition des hauteurs du porteur à reproduire."""
    own = heights(rows, seen_only)
    weight = np.ones(BINS) if wanted is None else np.divide(wanted, own, out=np.zeros(BINS), where=own > 0)
    parts = []
    for r in rows:
        p, top, low = points(r, seen_only), 0.0, 0.0
        for side in (0.0, 1.0):
            q = p[p[:, 2] == side]
            w = weight[height_bin(q[:, 0])]
            if w.sum() > 0.0:
                b, y = (q[:, k] - (w * q[:, k]).sum() / w.sum() for k in (0, 1))
                top, low = top + (w * b * y).sum(), low + (w * b * b).sum()
        parts.append((top, low))
    s = np.vstack([np.ones(len(parts)), cp.resampled(len(parts), seed)]) @ np.array(parts)
    return s[:, 0] / s[:, 1]


def unweighted(ours: list[dict], real: list[dict]) -> float:
    """Excès à 2 s sans repesage, passes de tous les matchs réunies."""
    a, b = (np.concatenate([np.array(r["lignes"], float).reshape(-1, len(FIELDS)) for r in s])[:, N["+ 2 s"]] for s in (ours, real))
    return float(np.nanmean(a) - np.nanmean(b))


def slopes(ours: list[dict], real: list[dict]) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """(moteur, réel) : tous les points, puis les seuls instants réels où la caméra voit les quatre derniers ; mêmes hauteurs du porteur des deux côtés."""
    return {name: (slope(ours, 191, heights(real, seen)), slope(real, 190, None, seen)) for name, seen in (("tous les points", False), ("quatre derniers vus", True))}


def speeds(ours: list[dict], real: list[dict]) -> dict[str, np.ndarray]:
    """Vitesse de l'excès (m/s) dans les 2 s d'avant la passe, pendant le vol, puis du contrôle à 2 s."""
    out = {}
    before, caught, late, flight = (pair(ours, real, column(n)) for n in ("- 2 s", "réception", "+ 2 s", "vol"))
    out["avant la passe"] = -(before[0] - before[1]) / BEFORE_S
    out["pendant le vol"] = caught[0] / flight[0] - caught[1] / flight[1]
    out["après le contrôle"] = (late[0] - caught[0]) / (AFTER_S - flight[0]) - (late[1] - caught[1]) / (AFTER_S - flight[1])
    return out


def cause(excess, wide, shares) -> str:
    """`wide` : excès lu avec les places réelles estimées ; s'il touche 0, la lecture principale peut venir du tri de la caméra."""
    if excess[0] < LEAST_M or excess[1] <= 0.0 or wide[1] <= 0.0:
        return NOTHING
    return PLACES if shares[GROUPS[0]] >= HALF else RUNS if shares[GROUPS[1]] >= HALF else MIXED


def form(lines: list[tuple], after, before) -> tuple[str, float | None]:
    """La forme choisie d'avance. `lines` : (moteur, réel, rapport) de chaque lecture de la ligne, avec intervalles ; `after`, `before` : vitesse de l'excès pendant
    le vol moins celle d'après le contrôle, et moins celle d'avant la passe."""
    if all(READER[0] <= e[0] <= READER[1] and r[2] < LINE_BALL_FOLLOW and q[2] < 1.0 for e, r, q in lines):
        return SLOPE, round(LINE_BALL_FOLLOW * max(q[0] for _, _, q in lines), 2)  # la moins forte des deux corrections
    return (EARLY, None) if after[1] > 0.0 and before[1] > 0.0 else (NO_FORM, None)


def power(ours: list[dict], real: list[dict]) -> str:
    a, b = pair(ours, real, column("+ 2 s"))
    v = se.interval(a - b)
    half = (v[2] - v[1]) / 2.0
    count = [sum(len(r["lignes"]) for r in s) for s in (ours, real)]
    return (f"passes vers l'avant : {count[0]} dans {len(ours)} matchs, {count[1]} dans {len(real)} vrais ; demi-intervalle de l'excès à 2 s {half:.3f} m, "
            f"visible 8 fois sur 10 {g.VISIBLE * half:.3f} m : {'lire' if g.VISIBLE * half <= LEAST_M else UNSEEN}")


def report(ours: list[dict], real: list[dict]) -> str:
    out = [power(ours, real)]
    wrong = [r["graine"] for r in ours] != list(SEEDS) or len(real) != REAL or UNSEEN in out[0]
    out.append("  avance des cinq partenaires (m) : moteur repesé | réel | écart")
    gaps = {}
    for name in MOMENTS:
        a, b = pair(ours, real, column(name))
        gaps[name] = a - b
        out.append(f"    {name:10s} {cp.shown(se.interval(a))} | {cp.shown(se.interval(b))} | {cp.shown(se.interval(a - b))}")
    excess, shares = se.interval(gaps["+ 2 s"]), carried(ours, real)
    wide = pair(ours, real, column("+ 2 s"), "larges")
    wide, plain = se.interval(wide[0] - wide[1]), unweighted(ours, real)
    out.append(f"  excès à 2 s, places réelles estimées comprises : {cp.shown(wide)} ; sans repesage (définition du L48a) : {plain:+.2f}")
    truth = pair(ours, real, column("+ 2 s"))[1]
    for n, v in shares.items():
        count, gained = (pair(ours, real, lambda t, w=w, n=n: t[:, N[f"{w}, {n}"]] / g.MATES)[0] for w in ("nombre", "avance"))
        with np.errstate(invalid="ignore", divide="ignore"):
            each = gained / count - truth
        out.append(f"  {n} : part de l'excès {cp.shown(se.interval(v))} ; part des partenaires {count[0]:.2f} ; excès par joueur {cp.shown(se.interval(each))} m")
    pace = speeds(ours, real)
    out.append("  vitesse de l'excès (m/s) : " + " ; ".join(f"{n} {cp.shown(se.interval(v))}" for n, v in pace.items()) + " ; vol (s) " + " | ".join(f"{v[0]:.2f}" for v in pair(ours, real, column("vol"))))
    after, before = (se.interval(pace["pendant le vol"] - pace[n]) for n in ("après le contrôle", "avant la passe"))
    out.append(f"  pendant le vol moins après le contrôle : {cp.shown(after)} ; moins avant la passe : {cp.shown(before)}")
    lines = []
    for name, (e, v) in slopes(ours, real).items():
        lines.append(tuple(se.interval(x) for x in (e, v, v / e)))
        out.append(f"  ligne par mètre de ballon, {name} : moteur {cp.shown(lines[-1][0], 3)} (consigne {LINE_BALL_FOLLOW}) | réel {cp.shown(lines[-1][1], 3)} | rapport {cp.shown(lines[-1][2], 3)}")
    wrong |= plain * excess[0] <= 0.0
    found = cause(excess, wide, {n: v[0] for n, v in shares.items()})
    out.append(f"\n=> VERDICT : {g.WRONG if wrong else found}")
    if found == PLACES and not wrong:
        chosen, value = form(lines, after, before)
        out.append(f"=> {chosen}" + ("" if value is None else f", {LINE_BALL_FOLLOW} -> {value}"))
    out.append("  à part : moteur " + ", ".join(f"{k} {sum(x['à part'][k] for x in ours)}" for k in ours[0]["à part"]) + " | réel " + ", ".join(f"{k} {sum(x['à part'][k] for x in real)}" for k in real[0]["à part"]))
    return "\n".join(out)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="commande", required=True)
    truth, playing, sizing, reading_ = (sub.add_parser(n) for n in ("reel", "jouer", "puissance", "lire"))
    playing.add_argument("matchs", type=int)
    playing.add_argument("--debut", type=int, required=True)
    playing.add_argument("--minutes", type=float, default=28.8)
    for p in (truth, playing):
        p.add_argument("--json", required=True)
        p.add_argument("--processus", type=int, default=4)
    for p in (sizing, reading_):
        p.add_argument("--moteur", nargs="+", required=True)
        p.add_argument("--reel", required=True)
    args = parser.parse_args(argv)
    if args.commande in ("puissance", "lire"):
        ours = sorted(se.load(args.moteur), key=lambda r: r["graine"])
        print((power if args.commande == "puissance" else report)(ours, se.load([args.reel])))
        return
    with ProcessPoolExecutor(max_workers=args.processus) as pool:
        if args.commande == "reel":
            se.write(list(pool.map(real_match, sr.skillcorner_ids())), args.json)
        else:
            check_series(args.debut, args.matchs)
            se.write(list(pool.map(play, range(args.debut, args.debut + args.matchs), [args.minutes] * args.matchs)), args.json)


if __name__ == "__main__":
    main()
