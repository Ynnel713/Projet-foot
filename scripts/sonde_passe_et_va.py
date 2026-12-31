r"""Après une passe au sol vers l'avant, le passeur accompagne-t-il l'action ? (V2, ticket v2-realisme/L48a, DEC-351, étape 1) Même lecture sur 20 vrais
matchs SkillCorner et dans les nôtres. Moteur inchangé, lecture seule.

Avance propre : mètres gagnés vers le but par le passeur en 2 s, moins la moyenne de ses cinq coéquipiers de champ les plus proches au départ (receveur
exclu ; au réel, parmi ceux que la caméra voit au départ et à 2 s). Contrat et seuils : fiche du ticket.

Usage :
  uv run python -m scripts.sonde_passe_et_va reel --json reel.json
  uv run python -m scripts.sonde_passe_et_va jouer 36 --debut 12800 --json moteur.json
  uv run python -m scripts.sonde_passe_et_va puissance --moteur lot-*.json --reel reel.json     # effectifs et demi-intervalles, sans aucun écart
  uv run python -m scripts.sonde_passe_et_va lire --moteur lot-*.json --reel reel.json"""

from __future__ import annotations

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)

import argparse
import math
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from scripts import sonde_choix_passeur as cp
from scripts import sonde_espace_receveur as se
from scripts import suivi_reel as sr
from scripts.graines_validation import check_series
from v2engine.possession import LONG_PASS_M

AFTER_S, BACK_S, LATE_S = 2.0, 3.0, 5.0  # lecture du passeur ; retours servis
CLOSE_M = 20.0  # cinquième coéquipier au plus : passes que la caméra peut lire, des deux côtés (sans vote)
VISIBLE = 2.8 / 1.96  # effet vu 8 fois sur 10, en demi-intervalles
MATES, OWN_M, LEAST_M = 5, 2.0, 0.5  # coéquipiers comparés ; avance propre d'au moins 2 m ; A1
FIELDS = ("avance propre", "avance", "distance", "vitesse max", "retour en 3 s", "retour en 5 s", "avance au retour", "longueur", "tiers", "adversaire", "vers l'avant", "cinquième")
N = {n: k for k, n in enumerate(FIELDS)}
SEEDS, REAL = range(12800, 12836), 20
MISSING, NO_GAP, WRONG = "nos passeurs avancent moins que les vrais : manque établi", "pas de code : manque non établi ou trop petit", "mesure illisible"


def way(team: str) -> float:
    return 1.0 if team == "home" else -1.0


def reading(passer: str, receiver: str, shots: list[dict[str, se.Man]], back_s: float | None, strict: bool) -> list[float] | None:
    """Une passe (`FIELDS`). `shots[k]` : joueurs `k` dixièmes après le départ, jusqu'à 2 s ; `back_s` : instant où le passeur retrouve le ballon ; `strict` :
    le passeur et les coéquipiers comparés sont vus par la caméra au départ et à 2 s."""
    first, last = shots[0], shots[-1]
    me, him = first.get(passer), first.get(receiver)
    if me is None or him is None or me.keeper or him.keeper or passer not in last or se.gap(me, him) > LONG_PASS_M:
        return None
    if strict and not (me.seen and last[passer].seen):
        return None
    others = {n: m for n, m in first.items() if m.team == me.team and not m.keeper and n not in (passer, receiver) and n in last and (not strict or (m.seen and last[n].seen))}
    near = sorted(others, key=lambda n: se.gap(me, others[n]))[:MATES]
    foes = se.rivals(first, me.team)
    if len(near) < MATES or not foes or any(passer not in s for s in shots):
        return None
    side = way(me.team)
    gained = side * (last[passer].x - me.x)
    mates = sum(side * (last[n].x - first[n].x) for n in near) / MATES
    path = [s[passer] for s in shots]
    pace = max(se.gap(path[k + 3], path[k]) / 0.3 for k in range(len(path) - 3))  # sur 0,3 s : bruit du suivi
    k = None if back_s is None else min(len(shots) - 1, round(back_s * se.FRAMES_PER_S))
    return [round(v, 3) for v in (gained - mates, gained, se.gap(last[passer], me), pace, back_s is not None and back_s <= BACK_S, back_s is not None and back_s <= LATE_S,
                                  math.nan if k is None else side * (shots[k][passer].x - me.x), se.gap(me, him), se.third(me), se.gap(me, foes[se.nearest(me, foes)]), side * (him.x - me.x) >= 0.0, se.gap(me, others[near[-1]]))]


# --- moteur -------------------------------------------------------------------------------------------------------------------------

class AfterProbe(se.PassProbe):
    def __init__(self, seed: int, keep_cases: bool = False) -> None:
        super().__init__(seed, keep_cases)
        self.follow: list[dict] = []
        self.last_s: float | None = None  # départ de la dernière passe suivie
        self.table: list[list[float]] = []
        self.lost = {"perdue avant 2 s": 0, "écartée": 0}

    def settle(self, holder, men, now_s) -> None:
        passer, _, before, start_s = self.open
        super().settle(holder, men, now_s)
        for one in self.follow:
            if one["départ"] == start_s and one["passeur"] == passer:
                if holder is None or holder == passer or men[holder].team != before[passer].team:
                    one["mort"] = now_s  # pas reçue par un partenaire
                else:
                    one["receveur"] = holder

    def __call__(self, now_s, players, ball, scoring_team) -> None:
        if self.open is not None and now_s <= self.open[3] + 0.1 + 1e-9 and self.open[3] != self.last_s:  # une seule fois, au départ
            passer, _, before, start_s = self.open
            self.last_s = start_s
            self.follow.append({"passeur": passer, "équipe": before[passer].team, "départ": start_s, "images": [before], "receveur": None, "mort": None, "retour": None})
        super().__call__(now_s, players, ball, scoring_team)
        if not self.follow:
            return
        men, held = se.photo(players), next((p.team for p in players if p.name == ball.holder), None)
        for one in self.follow:
            if now_s <= one["départ"] + 1e-9:
                continue
            if len(one["images"]) <= AFTER_S * se.FRAMES_PER_S:
                one["images"].append(men)
            if one["mort"] is None and (ball.restart is not None or scoring_team is not None or held not in (None, one["équipe"])):
                one["mort"] = now_s
            if one["mort"] is None and one["retour"] is None and one["receveur"] is not None and ball.holder == one["passeur"]:
                one["retour"] = now_s - one["départ"]
        over = [o for o in self.follow if now_s - o["départ"] >= LATE_S - 1e-9]
        self.follow = [o for o in self.follow if now_s - o["départ"] < LATE_S - 1e-9]
        for one in over:
            self.close(one)

    def close(self, one: dict) -> None:
        if one["receveur"] is None or (one["mort"] is not None and one["mort"] - one["départ"] <= AFTER_S + 1e-9):
            self.lost["perdue avant 2 s"] += 1
            return
        row = reading(one["passeur"], one["receveur"], one["images"], one["retour"], False)
        if row is None:
            self.lost["écartée"] += 1
        else:
            self.table.append(row)


def play(i: int, duration_minutes: float = 26.4) -> dict:
    probe = AfterProbe(i)
    out = se.play(i, duration_minutes, collector=probe)
    return {k: out[k] for k in ("graine", "score", "empreinte")} | {"lignes": probe.table, "à part": probe.lost}


# --- suivi réel -----------------------------------------------------------------------------------------------------------------------

def dead_and_back(events: list[dict], k: int, passer: str, start: int) -> tuple[int | None, int | None]:
    """(image où l'équipe n'a plus le ballon, image où le passeur le retrouve) après la passe reçue en `events[k]`."""
    team, back = events[k]["team_id"], None
    for one in events[k:]:
        at = int(one["frame_start"])
        if one["period"] != events[k]["period"]:
            return at, back
        if one["team_id"] != team:
            return at, back
        if at - start > LATE_S * se.FRAMES_PER_S:
            return None, back
        if one["player_id"] == passer and back is None:
            back = at
        if one["game_interruption_after"]:
            return int(one["frame_end"]), back
    return None, back


def real_match(match_id: str) -> dict:
    events, span = se.possessions(match_id), round(AFTER_S * se.FRAMES_PER_S)
    passes = [(start, passer, who, k) for start, passer, who, k in cp.aimed_passes(events, se.ball_heights(match_id)) if k is not None and not se.after_stoppage(events[k - 1])]
    wanted = {start + j for start, *_ in passes for j in range(span + 1)}
    photos = {f.number: {p.id: se.Man(p.team, p.x, p.y, p.role == "GK", p.detected) for p in f.players} for f in sr.read_skillcorner(match_id) if f.number in wanted}
    rows, wide, out = [], [], {"perdue avant 2 s": 0, "écartée": 0}
    for start, passer, who, k in passes:
        dead, back = dead_and_back(events, k, passer, start)
        if dead is not None and dead - start <= span:
            out["perdue avant 2 s"] += 1
            continue
        shots = [photos.get(start + j) for j in range(span + 1)]
        full, back_s = all(s is not None for s in shots), None if back is None else (back - start) / se.FRAMES_PER_S
        row, loose = (reading(passer, who, shots, back_s, seen) if full else None for seen in (True, False))
        if loose is not None:
            wide.append(loose)
        if row is None:
            out["écartée"] += 1
        else:
            rows.append(row)
    return {"match": match_id, "lignes": rows, "larges": wide, "à part": out}


# --- lecture --------------------------------------------------------------------------------------------------------------------------

def table(r: dict) -> np.ndarray:
    return np.array(r["lignes"], float).reshape(-1, len(FIELDS))


def forward(t: np.ndarray) -> np.ndarray:
    return t[:, N["vers l'avant"]] == 1.0


def mean(rows: list[dict], value, base=forward, seed: int = 190) -> np.ndarray:
    """Moyenne de `value` sur les passes de `base` : point, puis tirages par matchs."""
    tops = []
    for r in rows:
        t = table(r)
        v = np.asarray(value(t[base(t)]), float)
        v = v[np.isfinite(v)]
        tops.append((v.sum(), len(v)))
    s = np.array(tops, float)
    every = np.vstack([np.ones(len(s)), cp.resampled(len(s), seed)]) @ s
    with np.errstate(invalid="ignore", divide="ignore"):
        return every[:, 0] / every[:, 1]


def column(name: str):
    return lambda t: t[:, N[name]]


def partners(t: np.ndarray) -> np.ndarray:
    """Avance moyenne des cinq coéquipiers comparés."""
    return t[:, N["avance"]] - t[:, N["avance propre"]]


def gap(ours: list[dict], real: list[dict], value=column("avance propre"), base=forward) -> tuple[float, float, float]:
    """Réel − moteur ; tirages des deux côtés indépendants."""
    return se.interval(mean(real, value, base) - mean(ours, value, base, 191))


def verdict(a1: tuple[float, float, float]) -> str:
    return MISSING if a1[0] >= LEAST_M and a1[1] > 0.0 else NO_GAP


def power(ours: list[dict], real: list[dict]) -> str:
    v = gap(ours, real)
    visible = VISIBLE * (v[2] - v[1]) / 2.0
    return (f"passes vers l'avant ou à hauteur : {sum(int(forward(table(r)).sum()) for r in ours)} dans {len(ours)} matchs, {sum(int(forward(table(r)).sum()) for r in real)} dans {len(real)} vrais ; "
            f"demi-intervalle de A1 {(v[2] - v[1]) / 2.0:.3f} m, effet visible 8 fois sur 10 {visible:.3f} m : {'lire' if visible <= LEAST_M else 'NE PAS LIRE'}")


def report(ours: list[dict], real: list[dict]) -> str:
    a1, out = gap(ours, real), [power(ours, real)]
    wrong = [r["graine"] for r in ours] != list(SEEDS) or len(real) != REAL
    out.append(f"  avance propre (m) : moteur {cp.shown(se.interval(mean(ours, column('avance propre'), seed=191)), 3)} | réel {cp.shown(se.interval(mean(real, column('avance propre'))), 3)}")
    out.append(f"  A1, réel − moteur : {cp.shown(a1, 3)} ; au moins + {LEAST_M} m, intervalle au-dessus de 0\n\n=> VERDICT A1 : {WRONG if wrong else verdict(a1)}\n\nSans vote : moteur | réel")

    def both(label, value, base=forward, digits=3) -> None:
        out.append(f"  {label} : {cp.shown(se.interval(mean(ours, value, base, 191)), digits)} | {cp.shown(se.interval(mean(real, value, base)), digits)}")
    both("avance propre d'au moins 2 m", lambda t: t[:, N["avance propre"]] >= OWN_M)
    for name in ("avance", "distance", "vitesse max", "retour en 3 s", "retour en 5 s", "avance au retour", "longueur", "adversaire"):
        both(name, column(name))
    for label, name, low, high in (("longueur sous 10 m", "longueur", 0, 10), ("10 à 18 m", "longueur", 10, 18), ("18 m et plus", "longueur", 18, 99), ("tiers défensif", "tiers", 0, 1), ("tiers médian", "tiers", 1, 2),
                                   ("tiers offensif", "tiers", 2, 3), ("adversaire à moins de 3 m", "adversaire", 0, 3), ("3 à 8 m", "adversaire", 3, 8), ("8 m et plus", "adversaire", 8, 999)):
        both(f"avance propre, {label}", column("avance propre"), lambda t, n=name, a=low, b=high: forward(t) & (t[:, N[n]] >= a) & (t[:, N[n]] < b))
    both("avance des cinq partenaires (ajouté après lecture)", partners)
    out.append(f"  avance des cinq partenaires, réel − moteur : {cp.shown(gap(ours, real, partners), 3)} ; avance du passeur, réel − moteur : {cp.shown(gap(ours, real, column('avance')), 3)}")
    for label, low, high in (("à moins de 3 m", 0, 3), ("à 3 à 8 m", 3, 8), ("à 8 m et plus", 8, 999)):
        both(f"retour en 3 s, adversaire du passeur {label} (ajouté après lecture)", column("retour en 3 s"), lambda t, a=low, b=high: forward(t) & (t[:, N["adversaire"]] >= a) & (t[:, N["adversaire"]] < b))
    out.append(f"  avance propre, réel, places estimées comprises : {cp.shown(se.interval(mean([r | {'lignes': r['larges']} for r in real], column('avance propre'))), 3)}")
    both("avance propre, cinquième coéquipier à 20 m ou moins", column("avance propre"), lambda t: forward(t) & (t[:, N["cinquième"]] <= CLOSE_M))
    both("avance propre, passes en retrait", column("avance propre"), lambda t: ~forward(t))
    out.append("  à part : moteur " + ", ".join(f"{k} {sum(r['à part'][k] for r in ours)}" for k in ours[0]["à part"]) + " | réel " + ", ".join(f"{k} {sum(r['à part'][k] for r in real)}" for k in real[0]["à part"]))
    return "\n".join(out)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="commande", required=True)
    truth, playing, sizing, reading_ = (sub.add_parser(n) for n in ("reel", "jouer", "puissance", "lire"))
    playing.add_argument("matchs", type=int)
    playing.add_argument("--debut", type=int, required=True)
    playing.add_argument("--minutes", type=float, default=26.4)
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
