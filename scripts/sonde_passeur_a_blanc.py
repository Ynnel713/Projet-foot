r"""Calcul à blanc : si le porteur pesait le risque réel de perte selon la place du receveur au départ, qui servirait-il ? (V2, ticket
v2-realisme/L190d, dernier essai, DEC-338). Moteur inchangé, lecture seule.

Chaque décision du porteur, ballon en jeu, est rejugée avec les mêmes options et les mêmes tirages : une fois avec les valeurs du moteur
(témoin, il doit redonner le choix du match), une fois avec la règle candidate, sur les seules passes au sol ordinaires :
`garder = réussite x K(d) / K(12 m et plus)` à la place de `réussite x (1 - 0,5 x gêne)`. La suite du match n'est pas rejouée : le calcul
sert à refuser, jamais à valider. Contrat et seuils : fiche du ticket.

Usage :
  uv run python -m scripts.sonde_passeur_a_blanc jouer 36 --debut N --processus 4 --json blanc.json
  uv run python -m scripts.sonde_passeur_a_blanc reunir a.json b.json --json blanc.json
  uv run python -m scripts.sonde_passeur_a_blanc lire --json blanc.json --reel reel.json"""

from __future__ import annotations

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)

import argparse
import math
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace

import numpy as np

from scripts import sonde_choix_passeur as cp
from scripts import sonde_espace_receveur as se
from scripts.graines_validation import check_series
from v2engine import decision as dec
from v2engine import match
from v2engine.geometry import in_penalty_area
from v2engine.possession import pressure

# K(d) / K(12 m et plus), lu sur les vrais matchs (`sonde_choix_passeur garde`, image 0) : place moyenne de la tranche (m), rapport
CURVE = ((2.1, 0.809), (4.0, 0.873), (6.5, 0.906), (9.9, 0.955), (14.1, 1.0))
GROUND, AIR, THROUGH = "passe au sol", "passe en l'air", "passe en profondeur"
CARRY, CONTROL = "conduite", "contrôle"
KINDS = (GROUND, AIR, THROUGH, CARRY, "tir", "dégagement", CONTROL)
MATE = ("longueur", "angle", "tiers", "trajet", "adversaire")  # une ligne par coéquipier de champ
KNOWN = {"avance de liberté": 0.46, "adversaire au départ": 7.8, "réceptions à 3 m ou moins": 0.30}
NEAR, TIGHT_M, TIGHT_DROP, BAND = 0.10, 3.0, 0.007, 0.05
REBUILT = 0.99  # part des décisions que le témoin doit redonner
NEAR_M = 0.11  # avance de liberté : 1,96 x erreur type de deux séries de 36 matchs réunies
EXTRA = (0.031, 0.011)  # surcroît connu de la zone saturée (`decision.SATURATED_EXTRA_LOSS_PASS`), passes reçues
PLAYED = ("longueur", "adversaire", "avance", "reçue", "perdue", "zone", "angle", "tiers", "arrivée")  # une ligne par passe jouée, au départ sauf « arrivée »
P = {name: k for k, name in enumerate(PLAYED)}
STARTS_M = (2.0, 4.0, 6.0, 8.0, 10.0, 12.0)


def kept_share(d: float) -> float:
    """Part gardée d'un receveur dont l'adversaire est à `d` m, rapportée à celle d'un receveur très libre ; constante hors de la courbe."""
    return float(np.interp(d, *zip(*CURVE)))


class Both(float):
    """Valeur du moteur ; `new` : la même option avec la règle. Se comporte comme le nombre du moteur."""
    new: float

    def __new__(cls, value: float, new: float):
        out = super().__new__(cls, value)
        out.new = new
        return out


def engine_value(v: float) -> float:
    return float(v)


def rule_value(v: float) -> float:
    return getattr(v, "new", v)


def judged_twice(real_option):
    """`decision._pass_option` (fonction pure), dont la valeur porte aussi celle de la règle."""
    def option(holder, mate, opponents, *args, **kwargs):
        out = real_option(holder, mate, opponents, *args, **kwargs)
        if out.lofted or out.cross or kwargs.get("through") or kwargs.get("header_cap_mps") is not None:
            return out
        near = min((mate.position.distance_to(o.position) for o in opponents), default=math.inf)
        factor = kept_share(near) / (1.0 - dec.PRESSURE_KEEP_SHARE * pressure(mate, opponents))
        value, penalty = dec.option_value, dec.zone_penalty
        dec.option_value = lambda h, mode, keep, *rest: value(h, mode, keep * factor, *rest)
        dec.zone_penalty = lambda h, mode, keep, *rest: penalty(h, mode, keep * factor, *rest)
        try:
            new = real_option(holder, mate, opponents, *args, **kwargs).value
        finally:
            dec.option_value, dec.zone_penalty = value, penalty
        return replace(out, value=Both(out.value, new))
    return option


def choice(call: dict, read) -> object:
    """Le choix de `decision.choose_action` sur les options et les tirages relevés, valeurs lues par `read`."""
    holder, goal, options = call["holder"], call["goal"], call["options"]
    margin = 0.0 if call["set_piece"] or in_penalty_area(holder.team, holder.position) else dec.LONG_SHOT_MARGIN

    def worth(o) -> float:
        return read(o.value) - (margin if o.kind == "shot" else 0.0)
    best = max(options, key=worth)
    if len(options) == 1:
        return best
    scale = max(abs(worth(best)), 1e-3)
    sigma, appetite = dec.perception_error(holder, call["gene"]) * scale, dec.risk_appetite(holder) * scale
    seen_as = {o.point: s for o, s in zip(call["conduites"], call["conduites vues"])}
    order = {o.point: k for k, o in enumerate(call["conduites"])}
    drive = max((o for o in options if o.kind == "dribble"), default=None,
                key=lambda o: seen_as.get(o.point, o).value + call["felt"][order[o.point]] * sigma)
    judged = ([drive] if drive is not None else []) + [o for o in options if o.kind != "dribble"]
    noise = call["tirages"][-len(judged):]
    assert len(noise) == len(judged)

    def seen(o) -> float:
        s = seen_as.get(o.point, o) if o.kind == "dribble" else o
        v = read(s.value if s.seen_value is None else s.seen_value) + (appetite if appetite and dec.is_risky_option(holder, o, goal) else 0.0)
        return v - (margin if o.kind == "shot" else 0.0)
    scored = [(seen(o) + sigma * z, -k) for k, (o, z) in enumerate(zip(judged, noise))]
    return judged[-max(scored)[1]]


def kind(o, one_touch: bool) -> str:
    if one_touch and not (o.kind == "pass" and o.one_touch):
        return CONTROL  # il contrôle, puis juge de nouveau
    if o.kind == "pass":
        return THROUGH if o.through else AIR if o.lofted or o.cross else GROUND
    return {"dribble": CARRY, "take_on": CARRY, "hook": CARRY, "shot": "tir", "clearance": "dégagement"}[o.kind]


def mates_of(passer: str, men: dict[str, se.Man]) -> dict[str, list[float]]:
    """Coéquipiers de champ du porteur, décrits comme dans `sonde_choix_passeur.candidates`."""
    server, foes = men[passer], se.rivals(men, men[passer].team)
    way, rivals = 1.0 if server.team == "home" else -1.0, list(foes.values())
    return {n: [round(se.gap(server, m), 2), round(math.degrees(math.atan2(abs(m.y - server.y), way * (m.x - server.x))), 1), se.third(server),
                round(cp.off_path(server, m, rivals), 2), round(min(se.CAP_M, min(se.gap(m, f) for f in rivals)), 2)]
            for n, m in men.items() if m.team == server.team and not m.keeper and n != passer}


class _Draws:
    """Relais de `decision.PERCEPTION` : mêmes tirages, écarts notés en écarts-types."""

    def __init__(self, real) -> None:
        self._real, self.units = real, []

    def gauss(self, mu: float, sigma: float) -> float:
        v = self._real.gauss(mu, sigma)
        self.units.append((v - mu) / sigma if sigma > 0.0 else 0.0)
        return v

    def __getattr__(self, name):
        return getattr(self._real, name)


class BlankProbe(cp.ChoiceProbe):
    """Les passes de `ChoiceProbe` et chaque décision ballon en jeu, jugée deux fois."""
    twice = staticmethod(judged_twice)

    def __init__(self, seed: int, keep_cases: bool = False) -> None:
        super().__init__(seed, keep_cases)
        self.decisions: list[list] = []  # [choix du moteur, de la règle, coéquipier servi par l'un, par l'autre, coéquipiers, contrôle non fait]
        self.checked = {"décisions": 0, "témoin identique": 0, "coup franc": 0}
        self.zone = False

    def install(self):
        restore, real_choose, real_execute = super().install(), match.choose_action, match._execute

        def choose(holder, players, goal, keeper, mode=None, planned=None, felt=None, set_piece=False, seen_opponents=None, one_touch=False, *args, **kwargs):
            if kwargs.get("header") or set_piece or holder.in_hands:
                self.checked["coup franc"] += bool(set_piece)
                return real_choose(holder, players, goal, keeper, mode, planned, felt, set_piece, seen_opponents, one_touch, *args, **kwargs)
            saved = {n: getattr(dec, n) for n in ("PERCEPTION", "_pass_option", "dribble_options", "foot_clearance_options")}
            relay, drives, cleared = _Draws(saved["PERCEPTION"]), [], []

            def noted(name, into):
                def call(*a, **k):
                    into.append(saved[name](*a, **k))
                    return into[-1]
                return call
            dec.PERCEPTION, dec._pass_option = relay, self.twice(saved["_pass_option"])
            dec.dribble_options, dec.foot_clearance_options = noted("dribble_options", drives), noted("foot_clearance_options", cleared)
            felt = {} if felt is None else felt
            try:
                action = real_choose(holder, players, goal, keeper, mode, planned, felt, set_piece, seen_opponents, one_touch, *args, **kwargs)
            finally:
                for n, v in saved.items():
                    setattr(dec, n, v)
            real, seen = drives[1] if len(drives) > 1 else [], drives[2] if len(drives) > 2 else []
            self.judge(dict(holder=holder, goal=goal, set_piece=set_piece, options=list(action.audit[3]) + (cleared[0] if cleared else []), felt=felt,
                            gene=pressure(holder, [p for p in players if p.team != holder.team]), tirages=relay.units), real, seen, action, players, one_touch)
            return action

        def execute(ball, holder, action, players, rivals, *args, **kwargs):
            zone = action.kind == "pass" and pressure(action.target, rivals) == 0.0 and dec.saturated(action.target.position, holder.team, rivals)
            out = real_execute(ball, holder, action, players, rivals, *args, **kwargs)
            self.zone = zone
            return out
        match.choose_action, match._execute = choose, execute

        def undo() -> None:
            match.choose_action, match._execute = real_choose, real_execute
            restore()
        return undo

    def judge(self, call: dict, real: list, seen: list, action, players, one_touch: bool) -> None:
        call |= {"conduites": real, "conduites vues": seen}
        old, new = choice(call, engine_value), choice(call, rule_value)
        self.checked["décisions"] += 1
        same = old.kind == action.kind and old.value == action.value and getattr(old.target, "name", None) == getattr(action.target, "name", None)
        self.checked["témoin identique"] += same
        kinds = [kind(o, one_touch) for o in (old, new)]
        served = [o.target.name if k == GROUND else None for o, k in zip((old, new), kinds)]
        if not any(served):
            self.decisions.append([*map(KINDS.index, kinds), None, None, None, int(one_touch)])
            return
        mates = mates_of(call["holder"].name, se.photo(players))
        names = list(mates)
        self.decisions.append([*map(KINDS.index, kinds), *(names.index(n) if n in mates else None for n in served), list(mates.values()), int(one_touch)])

    def settle(self, holder, men, now_s) -> None:
        before = len(self.passes)
        super().settle(holder, men, now_s)
        if len(self.passes) > before:
            one = self.passes[-1]
            one["zone"], one["arrivée"] = self.zone, None
            if one["reçue"]:
                near = min(se.gap(men[holder], f) for f in se.rivals(men, men[holder].team).values())
                one["arrivée"] = round(min(near, se.CAP_M), 2)


def lines(passes: list[dict]) -> list[list]:
    """Une ligne (`PLAYED`) par passe jouée."""
    done = []
    for one in passes:
        near, r = [r[cp.C["adversaire"]] for r in one["candidats"]], next(r for r in one["candidats"] if r[0] == 1.0)
        done.append([r[cp.C["longueur"]], r[cp.C["adversaire"]], round(r[cp.C["adversaire"]] - sum(near) / len(near), 3), int(one["reçue"]),
                     int(one["perdue"] is not False), int(one["zone"]), r[cp.C["angle"]], r[cp.C["tiers du receveur"]], one["arrivée"]])
    return done


def play(i: int, duration_minutes: float = 90.0) -> dict:
    probe = BlankProbe(i)
    out = se.play(i, duration_minutes, collector=probe)
    return {k: out[k] for k in ("graine", "affiche", "score", "empreinte")} | {"contrôle": probe.checked, "décisions": probe.decisions, "jouées": lines(probe.passes)}


# --- lecture ------------------------------------------------------------------------------------------------------------------

def played(r: dict) -> np.ndarray:
    return np.array(r["jouées"], float).reshape(-1, len(PLAYED))


def cell_of(length, start) -> np.ndarray:
    return np.searchsorted(se.LENGTHS_M, length, side="right") * (len(STARTS_M) + 1) + np.searchsorted(STARTS_M, start, side="right")


def tight_table(rows: list[dict]) -> np.ndarray:
    """Part de réceptions à `TIGHT_M` ou moins par longueur x espace, tous deux au départ, tous matchs ; case vide : moyenne de la longueur."""
    t = np.concatenate([played(r) for r in rows])
    t = t[t[:, P["reçue"]] == 1.0]
    return by_cell(t, t[:, P["arrivée"]] <= TIGHT_M)


def lost_table(rows: list[dict]) -> np.ndarray:
    """Mêmes cases : part des passes perdues dans notre match, pas reçues ou perdues dans les 5 s."""
    t = np.concatenate([played(r) for r in rows])
    return by_cell(t, t[:, P["perdue"]] == 1.0)


def by_cell(t: np.ndarray, hit: np.ndarray) -> np.ndarray:
    n = np.zeros((len(se.LENGTHS_M) + 1) * (len(STARTS_M) + 1))
    k = cell_of(t[:, P["longueur"]], t[:, P["adversaire"]])
    hits = np.bincount(k, hit, len(n)).reshape(len(se.LENGTHS_M) + 1, -1)
    n = np.bincount(k, minlength=len(n)).reshape(hits.shape)
    rate = hits.sum(1) / np.maximum(n.sum(1), 1)
    return np.where(n > 0, hits / np.maximum(n, 1), rate[:, None]).ravel()


def foretold(rows: list[dict], table: np.ndarray) -> float:
    """La table appliquée aux réceptions du moteur : elle doit redonner leur vrai taux."""
    t = np.concatenate([played(r) for r in rows])
    t = t[t[:, P["reçue"]] == 1.0]
    return float(table[cell_of(t[:, P["longueur"]], t[:, P["adversaire"]])].mean())


def one_match(r: dict, table: np.ndarray, settled: bool = False) -> np.ndarray:
    """(moteur, règle) x (décisions, passes, conduites, passes au sol, vers l'avant, avance de liberté, réceptions serrées prévues, par genre...).
    `settled` : sans les décisions d'avant le contrôle."""
    out = np.zeros((2, 7 + len(KINDS)))
    for row in r["décisions"]:
        if settled and row[5]:
            continue
        for side in (0, 1):
            k, served, mates = row[side], row[2 + side], row[4]
            out[side, 0] += 1
            out[side, 1] += KINDS[k] in (GROUND, AIR, THROUGH)
            out[side, 2] += KINDS[k] == CARRY
            out[side, 7 + k] += 1
            if served is not None:
                m = mates[served]
                out[side, 3:7] += (1, m[1] < cp.AHEAD_DEG, m[4] - sum(x[4] for x in mates) / len(mates), table[cell_of(m[0], m[4])])
    return out


FIGURES = {"part de passes": (1, 0), "part de conduites": (2, 0), "passes au sol vers l'avant": (4, 3), "avance de liberté du visé (m)": (5, 3),
           "réceptions serrées prévues": (6, 3)}
SHARES = tuple(FIGURES)[:3]


def compared(matches: np.ndarray) -> dict[str, dict]:
    """Par grandeur : moteur, règle, écart et son intervalle, bande de garde. Tirages par matchs, les deux côtés ensemble."""
    w = np.vstack([np.ones(len(matches)), cp.resampled(len(matches))])
    s = np.tensordot(w, matches, 1)
    out = {}
    for name, (top, base) in ({**FIGURES} | {f"part : {k}": (7 + j, 0) for j, k in enumerate(KINDS)}).items():
        v = s[:, :, top] / s[:, :, base]
        gap = v[:, 1] - v[:, 0]
        out[name] = {"moteur": float(v[0, 0]), "règle": float(v[0, 1]), "écart": se.interval(gap),
                     "bande": max(BAND * abs(float(v[0, 0])), 1.96 * float(gap[1:].std()))}
    return out


def known(rows: list[dict]) -> dict[str, float]:
    done = np.concatenate([played(r) for r in rows])
    got = done[done[:, P["reçue"]] == 1.0]
    return {"avance de liberté": float(got[:, P["avance"]].mean()), "adversaire au départ": float(got[:, P["adversaire"]].mean()),
            "réceptions à 3 m ou moins": float((got[:, P["arrivée"]] <= TIGHT_M).mean())}


def valid(figures: dict[str, float], rebuilt: float) -> bool:
    return rebuilt >= REBUILT and all(abs(figures[k] - v) <= (NEAR_M if k == "avance de liberté" else NEAR * v) for k, v in KNOWN.items())


def refusals(c: dict[str, dict], real_forward: float) -> list[str]:
    """Les points du contrat qui manquent ; vide : pas de refus."""
    out = []
    if c["avance de liberté du visé (m)"]["écart"][1] <= 0.0:
        out.append("avance de liberté du visé : hausse non établie")
    if c["réceptions serrées prévues"]["écart"][1] > -TIGHT_DROP:
        out.append("réceptions serrées prévues : une baisse de 0,7 point est hors de l'intervalle")
    for name in SHARES:
        v = c[name]
        if abs(v["écart"][0]) <= v["bande"]:
            continue
        if name == "passes au sol vers l'avant" and abs(v["règle"] - real_forward) < abs(v["moteur"] - real_forward):
            continue
        out.append(f"{name} : hors de la bande")
    return out


def moves(rows: list[dict], table: np.ndarray) -> list[str]:
    """Sans vote (Fred, DEC-339) : visés serrés, d'où vient le gain, prix dans notre match."""
    tight, loss, gain, n = np.zeros(2), np.zeros(2), 0.0, np.zeros(2)
    other, kinds, every = 0, {}, 0
    for d in (d for r in rows for d in r["décisions"]):
        every += 1
        for side in (0, 1):
            if d[2 + side] is not None:
                m = d[4][d[2 + side]]
                n[side] += 1
                tight[side] += m[4] < TIGHT_M
                loss[side] += table[cell_of(m[0], m[4])]
        if d[0] != d[1]:
            pair = f"{KINDS[d[0]]} -> {KINDS[d[1]]}"
            kinds[pair] = kinds.get(pair, 0) + 1
        elif None not in (d[2], d[3]) and d[2] != d[3]:  # hors passe au gardien
            other += 1
            gain += d[4][d[3]][4] - d[4][d[2]][4]
    out = [f"  passes au sol vers un joueur à moins de 3 m : {tight[0] / n[0]:.4f} -> {tight[1] / n[1]:.4f}",
           f"  passes au sol perdues dans notre match, prévu par longueur x place : {loss[0] / n[0]:.4f} -> {loss[1] / n[1]:.4f}",
           f"  autre partenaire au sol : {100 * other / every:.2f} % des décisions, adversaire {gain / max(other, 1):+.2f} m"]
    return out + [f"  {k} : {100 * v / every:.2f} % des décisions" for k, v in sorted(kinds.items(), key=lambda kv: -kv[1])[:8]]


def as_choices(rows: list[dict], side: int) -> list[dict]:
    """Les passes au sol choisies par le moteur (0) ou la règle (1), au format de `sonde_choix_passeur`."""
    def table(row) -> list[list[float]]:
        out = []
        for k, m in enumerate(row[4]):
            line = [0.0] * len(cp.COLUMNS)
            line[0], line[cp.C["vu"]] = float(k == row[2 + side]), 1.0
            for name, v in zip(MATE, m):
                line[cp.C[name]] = v
            out.append(line)
        return out
    return [{"passes": {"0": [{"candidats": table(d), "reçue": True, "perdue": False} for d in r["décisions"] if d[2 + side] is not None]}} for r in rows]


def crowded(rows: list[dict]) -> dict:
    """Passes reçues : part perdue dans les 5 s en zone saturée moins ailleurs. « brut » : receveurs sans adversaire à 5 m (chiffre connu). « à place
    égale » : adversaire à 5-8 m, à tiers du receveur, sens et longueur égaux, place dans la tranche tenue (moindres carrés). Tirages par matchs."""
    w = np.vstack([np.ones(len(rows)), cp.resampled(len(rows))])
    raw, squares, cross, n = [], [], [], np.zeros(2, int)
    for r in rows:
        t = played(r)
        t = t[(t[:, P["reçue"]] == 1.0) & (t[:, P["adversaire"]] >= 5.0)]
        zone, lost = t[:, P["zone"]] == 1.0, t[:, P["perdue"]]
        raw.append([[(zone == z).sum(), lost[zone == z].sum()] for z in (False, True)])
        close = t[:, P["adversaire"]] < 8.0
        t, zone, lost = t[close], zone[close], lost[close]
        n += [(~zone).sum(), zone.sum()]
        way = np.searchsorted((cp.AHEAD_DEG, cp.BACK_DEG), t[:, P["angle"]], side="right")
        cell = ((t[:, P["tiers"]].astype(int) * 3 + way) * (len(cp.LENGTHS_M) + 1) + np.searchsorted(cp.LENGTHS_M, t[:, P["longueur"]], side="right"))
        x = np.column_stack([zone, t[:, P["adversaire"]] - 6.5, cell[:, None] == np.arange(se.THIRDS * 3 * (len(cp.LENGTHS_M) + 1))]).astype(float)
        squares.append(x.T @ x)
        cross.append(x.T @ lost)
    a = np.tensordot(w, np.array(raw, float), 1)
    rate = a[:, :, 1] / a[:, :, 0]
    level = [np.linalg.lstsq(q, y, rcond=None)[0][0] for q, y in zip(np.tensordot(w, np.array(squares), 1), w @ np.array(cross))]
    return {"passes": n.tolist(), "brut": se.interval(rate[:, 1] - rate[:, 0]), "à place égale": se.interval(np.array(level))}


def zone_verdict(z: dict) -> str:
    raw, level = z["brut"], z["à place égale"]
    if raw[2] < EXTRA[0] - EXTRA[1] or raw[1] > EXTRA[0] + EXTRA[1]:
        return "chiffre connu non retrouvé, aucune conclusion"
    if level[2] < EXTRA[0]:
        return "le surcroît compte en partie deux fois (borne haute sous 3 points)"
    return "à garder" if level[1] > 0.0 else "non tranché"


def real_forward_share(rows: list[dict]) -> float:
    angles = [x[cp.C["angle"]] for r in rows for one in r["passes"]["0"] for x in one["candidats"] if x[0] == 1.0]
    return float(np.mean(np.array(angles) < cp.AHEAD_DEG))


def _preference(job) -> np.ndarray:
    return cp.preference(*job)


def report(rows: list[dict], real: list[dict], pool=map) -> str:
    check = {k: sum(r["contrôle"][k] for r in rows) for k in rows[0]["contrôle"]}
    figures, rebuilt = known(rows), check["témoin identique"] / check["décisions"]
    ok = valid(figures, rebuilt)
    out = [f"{len(rows)} matchs, {check['décisions']} décisions ballon en jeu, témoin identique {100 * rebuilt:.2f} %",
           *(f"  validité, {k} : {v:.3f} (connu {KNOWN[k]:g})" for k, v in figures.items()), f"  => {'valide' if ok else 'AUCUNE CONCLUSION'}"]
    table = tight_table(rows)
    out.append(f"  table des réceptions serrées, sur les réceptions du moteur : {foretold(rows, table):.4f} (vrai {figures['réceptions à 3 m ou moins']:.4f})")
    c, forward = compared(np.array([one_match(r, table) for r in rows])), real_forward_share(real)
    out += [f"  {n} : {v['moteur']:.4f} -> {v['règle']:.4f} ; écart {cp.shown(v['écart'], 4)} ; bande {v['bande']:.4f}" for n, v in c.items()]
    out.append(f"  passes au sol vers l'avant, réel : {forward:.4f}")
    changed = [r["décisions"] for r in rows]
    out.append(f"  décisions changées : {100 * np.mean([d[0] != d[1] or d[2] != d[3] for m in changed for d in m]):.1f} %")
    missing = refusals(c, forward)
    out += [f"  REFUS, {m}" for m in missing]
    out.append(f"  => {'AUCUNE CONCLUSION' if not ok else 'PAS DE CODE' if missing else 'pas de refus : courbe à soumettre au propriétaire'}")
    sides = [cp.shown(se.interval(v)) for v in pool(_preference, [(as_choices(rows, s), "0", 191) for s in (0, 1)])]
    out += ["Sans vote", f"  préférence pour 12 m et plus contre 5-8 m (décisions) : moteur {sides[0]} ; règle {sides[1]}"]
    calm = compared(np.array([one_match(r, table, settled=True) for r in rows]))
    out += [f"  hors décisions d'avant le contrôle, {n} : {calm[n]['moteur']:.4f} -> {calm[n]['règle']:.4f} ; bande {calm[n]['bande']:.4f}" for n in SHARES]
    out += moves(rows, lost_table(rows))
    z = crowded(rows)
    out.append(f"  zone saturée, perdu en plus : brut {cp.shown(z['brut'], 3)} (connu + 0,031) ; à place égale, 5-8 m {cp.shown(z['à place égale'], 3)} ({z['passes'][1]} contre {z['passes'][0]} passes) => {zone_verdict(z)}")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="commande", required=True)
    playing, joining, reading = (commands.add_parser(n) for n in ("jouer", "reunir", "lire"))
    playing.add_argument("matchs", type=int)
    playing.add_argument("--debut", type=int, required=True)
    playing.add_argument("--minutes", type=float, default=90.0)
    joining.add_argument("fichiers", nargs="+")
    reading.add_argument("--reel", required=True)
    for p in (playing, joining, reading):
        p.add_argument("--processus", type=int, default=4)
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
        else:
            print(report(se.load([args.json]), se.load([args.reel]), pool.map))
    print(f"{(time.time() - start) / 60.0:.1f} min")


if __name__ == "__main__":
    main()
