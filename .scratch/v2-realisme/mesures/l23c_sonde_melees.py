r"""Sonde du `L23c` (étape 1, mesure seule ; protocole de Fred, niveau 1, DEC-201, écrit à la fiche avant la série).

Q-A, cause de l'excès à 10 et 15 m : chaque défenseur de champ (équipe sans ballon) à moins du rayon reçoit une
catégorie exclusive : (i) cible = ballon ou porteur, hors pressing ; (ii) pressing attribué (presseur « presser »,
11g « couvrir », couverture) ; (iii) marqueur dont l'homme est dans le rayon ; (iv) marqueur dont l'homme est hors du
rayon ; (v) replacement dont la place est dans le rayon ; (vi) replacement qui traverse ; sinon « autre : <rôle> ».
Échantillonnage du collecteur du banc (une image par seconde, ballon en jeu, `Collector._geometry`).

Q-B, mêlées : au moins 3 joueurs de champ (deux équipes) à moins de R du ballon en jeu (R = 2 m, sensibilité 1,5 et
2,5 m), à chaque pas (10 Hz) ; épisode = pas strictement consécutifs ; par épisode (R = 2 m) : durée, zone, surface,
composition, catégorie des joueurs au-delà des deux premiers (porteur et son adversaire le plus proche ; sans porteur,
les deux plus proches du ballon), porteur ou libre, duels tracés, issue. Même définition sur le suivi réel
(`--reel` : SkillCorner natif 10 Hz, Metrica ramené de 25 à 10 Hz).

Témoin (DEC-201) : épisodes du `L23b` (sonde `l23b_sonde_premier_touche.py`, jouée dans le même match, population hors
receveur désigné, référence « tacle ») ; un épisode est « en mêlée » si une mêlée (2 m) est active sur un pas de
[t0, t0 + T_A] ; part plus forte chez les disputés que chez les non disputés, intervalle excluant 0.

Lecture seule, aucun tirage ajouté : enveloppe de `match.think` (intention rendue telle quelle), observateur du match.

Usage (PC) :
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l23c_sonde_melees.py 100 --processus 18 --json f.json \
      --empreintes .scratch\v2-realisme\mesures\L23b-sonde-100.json
  réel : ... --reel --json r.json --processus 18 ; analyse : ... --analyse f.json --reel-json r.json [--base b.json]"""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
sys.path.insert(1, os.path.abspath(os.path.join(HERE, "..", "..", "..", "src")))

import scripts.processus  # noqa: E402,F401  (en premier : un seul fil de calcul numérique, L159)

import argparse  # noqa: E402
import importlib.util  # noqa: E402
import json  # noqa: E402
import random  # noqa: E402
import statistics  # noqa: E402
import time  # noqa: E402
from collections import Counter, defaultdict  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from scripts.v2_indicators import NEAR_BALL_RADII_M, engagement_role, players_within, zone  # noqa: E402
from v2engine import match  # noqa: E402
from v2engine.cerveau import BALLON_LIBRE, REPLACEMENT  # noqa: E402
from v2engine.defense import COUVERTURE, MARQUAGE, PRESSEUR  # noqa: E402
from v2engine.geometry import Vec2, in_penalty_area  # noqa: E402
from v2engine.jeu_aerien import BALLON_AERIEN  # noqa: E402
from v2engine.trace import DEGAGEMENT, DUEL_EPAULE, PASSE, PERTE, TACLE_CONTRE, TACLE_GLISSE, TIR  # noqa: E402

_spec = importlib.util.spec_from_file_location("l23b_sonde", os.path.join(HERE, "l23b_sonde_premier_touche.py"))
l23b = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(l23b)

MELEE_RADII_M = (1.5, 2.0, 2.5)  # 2 m : définition du propriétaire (09/12/2026) ; 1,5 et 2,5 : sensibilité (DEC-201)
MELEE_R = 2.0
MELEE_MIN = 3
QA_RADII_M = (10.0, 15.0)
DUELS = (TACLE_GLISSE, TACLE_CONTRE, PERTE, DUEL_EPAULE)
CATS = ("(i) ballon ou porteur", "(ii) pressing attribué", "(iii) marqueur, homme dans le rayon",
        "(iv) marqueur, homme hors du rayon", "(v) replacement, place dans le rayon", "(vi) replacement qui traverse")


def category(intent, ball_at: Vec2, radius: float, pos: dict) -> str:
    """Catégorie exclusive (DEC-201) d'un défenseur, d'après son intention du pas."""
    if intent is None:
        return "autre : inconnu"
    role, action = intent.role, intent.action
    if (role == PRESSEUR and action in ("presser", "couvrir")) or role == COUVERTURE:
        return CATS[1]
    if role in (PRESSEUR, BALLON_LIBRE, BALLON_AERIEN):
        return CATS[0]
    if role == MARQUAGE:
        man = pos.get(intent.mate)
        return CATS[2] if man is not None and man.distance_to(ball_at) < radius else CATS[3]
    if role == REPLACEMENT:
        return CATS[4] if intent.target.distance_to(ball_at) < radius else CATS[5]
    return "autre : " + engagement_role(role, action, intent.reason)


class Probe:
    def __init__(self) -> None:
        self.intent: dict = {}
        self.trace = None
        self.team = None  # équipe en possession, au sens du collecteur du banc (dernier porteur ; remis à zéro au but)
        self.last_sample = -float("inf")
        self.qa = defaultdict(float)  # (zone, rayon, catégorie) -> joueurs cumulés ; (zone, rayon, "échantillons")
        self.near = defaultdict(float)  # contrôle contre le collecteur : r -> somme des comptes, "n"
        self.ticks = 0  # pas de ballon en jeu
        self.melee_ticks = Counter()  # r -> pas en mêlée
        self.open = None  # épisode en cours (R = 2 m)
        self.episodes: list[dict] = []
        self.spans = {r: [] for r in MELEE_RADII_M}  # (début, fin) des épisodes à chaque rayon
        self.cur = {r: None for r in MELEE_RADII_M}

    def think(self, real):
        probe = self

        def wrapped(player, *args, **kwargs):
            intent = real(player, *args, **kwargs)
            probe.intent[player.name] = intent
            return intent
        return wrapped

    def observe(self, now_s, players, ball, scoring) -> None:
        team_of = {p.name: p.team for p in players}
        if ball.holder is not None:
            self.team = team_of[ball.holder]
        if scoring is not None:
            self.team = None
        in_play = ball.restart is None
        field = [p for p in players if p.poste != "GK"]
        if in_play and now_s - self.last_sample >= 1.0 - 1e-9:
            self.last_sample = now_s
            self.sample(field, ball)
        elif not in_play and now_s - self.last_sample >= 1.0 - 1e-9:
            self.last_sample = now_s  # le collecteur avance son horloge même ballon mort
        self.melee(now_s, field, ball, team_of, in_play)

    def sample(self, field, ball) -> None:
        at = ball.position
        everyone = [p.position for p in field]
        for r in NEAR_BALL_RADII_M:
            self.near[r] += players_within(at, everyone, r)
        self.near["n"] += 1
        if self.team is None:
            return
        pos = {p.name: p.position for p in field}
        defending = "away" if self.team == "home" else "home"
        z = zone(defending, at.x)
        for r in QA_RADII_M:
            self.qa[(z, r, "échantillons")] += 1
            for p in field:
                if p.team == defending and p.position.distance_to(at) < r:
                    self.qa[(z, r, category(self.intent.get(p.name), at, r, pos))] += 1
            self.qa[(z, r, "témoin : équipe avec ballon")] += sum(
                1 for p in field if p.team == self.team and p.position.distance_to(at) < r)

    def melee(self, now_s, field, ball, team_of, in_play) -> None:
        at = ball.position
        dist = sorted((p.position.distance_to(at), p.name, p) for p in field) if in_play else []
        if in_play:
            self.ticks += 1
        for r in MELEE_RADII_M:
            on = in_play and sum(1 for d, _, _ in dist if d < r) >= MELEE_MIN
            self.melee_ticks[r] += on
            if on and self.cur[r] is None:
                self.cur[r] = now_s
            elif not on and self.cur[r] is not None:
                self.spans[r].append((round(self.cur[r], 2), round(now_s, 2)))
                self.cur[r] = None
        on = in_play and sum(1 for d, _, _ in dist if d < MELEE_R) >= MELEE_MIN
        events = len(self.trace.events) if self.trace is not None else 0
        fouls = len(self.trace.fouls) if self.trace is not None else 0
        if on:
            inside = [(d, n, p) for d, n, p in dist if d < MELEE_R]
            if self.open is None:
                self.open = {"t0": now_s, "ev0": events, "fouls0": fouls, "x": at.x, "y": at.y,
                             "equipe0": self.team, "porteur0": ball.holder, "pas": 0, "pas porteur": 0,
                             "max": 0, "cats": Counter(), "ii": Counter(), "surface": any(in_penalty_area(t, at) for t in ("home", "away"))}
            ep = self.open
            ep["pas"] += 1
            ep["pas porteur"] += ball.holder is not None
            ep["max"] = max(ep["max"], len(inside))
            if ball.holder is not None:
                holder_team = team_of[ball.holder]
                opp = next((n for _, n, p in inside if p.team != holder_team), None)
                first = {ball.holder, opp}
            else:
                first = {n for _, n, _ in inside[:2]}
            pos = {p.name: p.position for p in field}
            for _, n, p in inside:
                if n in first:
                    continue
                side = "avec ballon" if p.team == self.team else "sans ballon"
                cat = category(self.intent.get(n), at, MELEE_R, pos) if side == "sans ballon" else \
                    "attaque : " + (self.intent[n].role if n in self.intent else "inconnu")
                ep["cats"][f"{side} | {cat}"] += 1
                if cat == CATS[1]:  # L54a : pressing attribué, presseur et couverture séparés (descriptif)
                    ep["ii"]["couverture" if self.intent[n].role == COUVERTURE else self.intent[n].action] += 1
        elif self.open is not None:
            ep, self.open = self.open, None
            kinds = [e.kind for e in self.trace.events[ep["ev0"]:]] if self.trace is not None else []
            if not in_play:
                issue = "arrêt (faute)" if fouls > ep["fouls0"] else "arrêt (autre)"
            elif ball.holder is not None:
                issue = "conservé" if team_of[ball.holder] == ep["equipe0"] else "changement d'équipe"
            else:
                last = next((k for k in reversed(kinds) if k in (PASSE, TIR, DEGAGEMENT)), None)
                issue = f"ballon parti ({last})" if last is not None else "ballon libre"
            self.episodes.append({"t0": round(ep["t0"], 2), "duree": round(ep["pas"] * match.TICK_SECONDS, 2),
                                  "x": round(ep["x"], 1), "y": round(ep["y"], 1), "surface": ep["surface"],
                                  "zone": zone(ep["equipe0"], ep["x"]) if ep["equipe0"] else "sans possession",
                                  "part porteur": round(ep["pas porteur"] / ep["pas"], 3), "max": ep["max"],
                                  "duels": sum(1 for k in kinds if k in DUELS), "issue": issue,
                                  "cats": dict(ep["cats"]), "ii": dict(ep["ii"])})


def play(i: int) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe, pb = Probe(), l23b.Probe()
    real = (match.think, match._step_loose_ball, match.attempt_control)
    match.think = probe.think(real[0])
    match._step_loose_ball, match.attempt_control = pb.step_loose(real[1]), pb.attempt(real[2])

    def observe(now_s, players, ball, scoring):
        pb.observe(now_s, players, ball, scoring)
        probe.observe(now_s, players, ball, scoring)

    def on_start(t):
        probe.trace = t
        pb.trace = t
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=90.0, observer=observe, on_start=on_start)
    finally:
        match.think, match._step_loose_ball, match.attempt_control = real
    return {"match": i, "empreinte": fingerprint(trace), "pas en jeu": probe.ticks,
            "pas en mêlée": {str(r): probe.melee_ticks[r] for r in MELEE_RADII_M},
            "spans": {str(r): probe.spans[r] for r in MELEE_RADII_M}, "episodes": probe.episodes,
            "qa": [[z, r, c, v] for (z, r, c), v in probe.qa.items()],
            "near": {str(k): v for k, v in probe.near.items()},
            "l23b": [[r[0], r[1], r[3], r[5]] for r in pb.rows]}  # t0, receveur, t_B (tacle), T_A


# --- suivi réel ----------------------------------------------------------------------------------------------------
def real_match(job) -> dict:
    from scripts import suivi_distributions as sd
    from scripts import suivi_reel as sr
    source, mid = job
    if source == "skillcorner":
        meta = json.loads((sr.DATA_DIR / "skillcorner" / mid / f"{mid}_match.json").read_text(encoding="utf-8"))
        keepers = {str(p["id"]) for p in meta["players"] if (p.get("player_role") or {}).get("acronym") == "GK"}
        frames = sr.read_skillcorner(mid, sr.DATA_DIR)
        fps = 10.0
    else:
        keepers = sd._metrica_goalkeepers(int(mid), sr.DATA_DIR)
        frames = sr.read_metrica(int(mid), sr.DATA_DIR)
        fps = sr.METRICA_FPS
    out = {"source": source, "match": mid}
    for variant in ("ballon suivi", "possession connue"):
        out[variant] = {"pas": 0, **{str(r): {"pas": 0, "episodes": []} for r in MELEE_RADII_M}}
    cur = {(v, r): None for v in ("ballon suivi", "possession connue") for r in MELEE_RADII_M}
    prev_slot, prev_key = None, None
    for i, f in enumerate(frames):
        slot = (f.period, int(round(f.time_s * 10.0)))  # 10 Hz : une image par dixième de seconde
        if fps != 10.0 and slot == prev_slot:
            continue
        contiguous = prev_slot is not None and slot[0] == prev_slot[0] and slot[1] == prev_slot[1] + 1
        prev_slot = slot
        field = [Vec2(p.x, p.y) for p in f.players if p.id not in keepers]
        for variant in ("ballon suivi", "possession connue"):
            ok = f.ball is not None and (variant == "ballon suivi" or source != "skillcorner" or f.possession is not None)
            if ok:
                out[variant]["pas"] += 1
            for r in MELEE_RADII_M:
                on = ok and players_within(Vec2(*f.ball), field, r) >= MELEE_MIN
                key = (variant, r)
                if cur[key] is not None and (not on or not contiguous):
                    out[variant][str(r)]["episodes"].append(cur[key])
                    cur[key] = None
                if on:
                    out[variant][str(r)]["pas"] += 1
                    cur[key] = (cur[key] or 0) + 1
    for (variant, r), n in cur.items():
        if n:
            out[variant][str(r)]["episodes"].append(n)
    return out


def real_jobs():
    from scripts import suivi_reel as sr
    return [("skillcorner", m) for m in sr.skillcorner_ids()] + [("metrica", str(g)) for g in sr.METRICA_GAMES]


# --- analyse -------------------------------------------------------------------------------------------------------
def boot_ci(values, stat=statistics.fmean, n=2000, seed=0):
    rng = random.Random(seed)
    k = len(values)
    if k < 2:
        return (values[0], values[0]) if values else (None, None)
    draws = sorted(stat([values[rng.randrange(k)] for _ in range(k)]) for _ in range(n))
    return draws[int(0.025 * n)], draws[int(0.975 * n) - 1]


def ratio_ci(pairs, n=2000, seed=0):
    """Part regroupée sum(a)/sum(b) et intervalle bootstrap par match."""
    rng = random.Random(seed)
    k = len(pairs)
    tot = sum(a for a, _ in pairs) / max(1e-9, sum(b for _, b in pairs))
    if k < 2:
        return tot, tot, tot
    draws = []
    for _ in range(n):
        s = [pairs[rng.randrange(k)] for _ in range(k)]
        draws.append(sum(a for a, _ in s) / max(1e-9, sum(b for _, b in s)))
    draws.sort()
    return tot, draws[int(0.025 * n)], draws[int(0.975 * n) - 1]


def pct(v):
    return None if v is None else round(100 * v, 2)


def analyse(results, reel=None, base=None, prints=print) -> dict:
    out = {}
    n = len(results)
    prints(f"== moteur : {n} matchs")
    for r in MELEE_RADII_M:
        tot, lo, hi = ratio_ci([(m["pas en mêlée"][str(r)], m["pas en jeu"]) for m in results])
        out[f"moteur part en mêlée {r}"] = (tot, lo, hi)
        prints(f"   part du temps en jeu en mêlée (R = {r} m) : {pct(tot)} % [{pct(lo)} ; {pct(hi)}]")
    eps = [e for m in results for e in m["episodes"]]
    durs = sorted(e["duree"] for e in eps)
    if durs:
        prints(f"   épisodes (2 m) : {len(eps)} ({len(eps) / n:.1f} par match) ; durée médiane {statistics.median(durs):.1f} s,"
               f" 90e centile {durs[int(0.9 * len(durs))]:.1f} s, max {durs[-1]:.1f} s ; en surface "
               f"{100 * sum(e['surface'] for e in eps) / len(eps):.1f} %")
        prints("   issues : " + ", ".join(f"{k} {100 * v / len(eps):.1f} %" for k, v in Counter(e['issue'] for e in eps).most_common()))
        prints(f"   duels tracés par épisode : {statistics.fmean(e['duels'] for e in eps):.2f} ; "
               f"épisodes de 1 s et plus : {sum(1 for d in durs if d >= 1.0)}, dont sans duel "
               f"{sum(1 for e in eps if e['duree'] >= 1.0 and e['duels'] == 0)}")
        prints(f"   part du temps avec porteur pendant la mêlée : {statistics.fmean(e['part porteur'] for e in eps):.3f}")
        cats = Counter()
        for e in eps:
            cats.update(e["cats"])
        tot = sum(cats.values())
        prints(f"   joueurs au-delà des deux premiers (pas-joueurs, {tot}) :")
        for k, v in cats.most_common(14):
            prints(f"      {k} : {100 * v / max(1, tot):.1f} %")
        out["catégories mêlée"] = dict(cats)
        defs = Counter({k.split(" | ", 1)[1]: v for k, v in cats.items() if k.startswith("sans ballon")})
        out["catégorie dominante (défenseurs)"] = defs.most_common(1)[0][0] if defs else None
    # Q-A
    qa = defaultdict(float)
    for m in results:
        for z, r, c, v in m["qa"]:
            qa[(z, r, c)] += v
    prints("== Q-A : défenseurs par échantillon, par zone vue de l'équipe qui défend")
    for z in ("tiers défensif", "tiers médian", "tiers offensif"):
        for r in QA_RADII_M:
            s = qa.get((z, r, "échantillons"), 0)
            if not s:
                continue
            rows = sorted(((v / s, c) for (zz, rr, c), v in qa.items() if zz == z and rr == r and c != "échantillons"),
                          reverse=True)
            prints(f"   {z}, {r:g} m (n = {int(s)}) : " + " ; ".join(f"{c} {v:.2f}" for v, c in rows if v >= 0.02))
    out["qa"] = {f"{z} | {r} | {c}": v for (z, r, c), v in qa.items()}
    # contrôle contre le collecteur
    near = defaultdict(float)
    for m in results:
        for k, v in m["near"].items():
            near[k] += v
    prints("== contrôle : joueurs de champ à moins de 10 / 15 / 20 m (sonde) : " +
           " / ".join(f"{near[str(r)] / max(1, near['n']):.4f}" for r in NEAR_BALL_RADII_M))
    if base is not None:
        agg = base.get("agrégé", {})
        vals = []
        for r in NEAR_BALL_RADII_M:
            key = f"engagement : joueurs de champ à moins de {r:g} m du ballon"
            vals.append(agg.get(key))
        prints(f"   banc (L23c-base) : {vals}")
    # témoin
    ins = {"disputés": [], "non disputés": []}
    for m in results:
        spans = m["spans"][str(MELEE_R)]
        per = {"disputés": [0, 0], "non disputés": [0, 0]}
        for t0, rec, tb, ta in m["l23b"]:
            if rec:
                continue
            g = "disputés" if tb <= ta else "non disputés"
            hit = any(a <= t0 + ta + 1e-9 and b > t0 - 1e-9 for a, b in spans)
            per[g][0] += hit
            per[g][1] += 1
        for g in per:
            ins[g].append(tuple(per[g]))
    d, dlo, dhi = ratio_ci(ins["disputés"])
    nd, ndlo, ndhi = ratio_ci(ins["non disputés"])
    diff_pairs = list(zip(ins["disputés"], ins["non disputés"]))
    rng = random.Random(1)
    draws = []
    for _ in range(2000):
        s = [diff_pairs[rng.randrange(len(diff_pairs))] for _ in range(len(diff_pairs))]
        a = sum(x[0][0] for x in s) / max(1, sum(x[0][1] for x in s))
        b = sum(x[1][0] for x in s) / max(1, sum(x[1][1] for x in s))
        draws.append(a - b)
    draws.sort()
    lo, hi = draws[50], draws[1949]
    valid = lo > 0
    prints(f"== témoin (L23b) : en mêlée, disputés {pct(d)} % (n = {sum(x[1] for x in ins['disputés'])}), non disputés "
           f"{pct(nd)} % (n = {sum(x[1] for x in ins['non disputés'])}) ; écart {pct(d - nd)} pt [{pct(lo)} ; {pct(hi)}] "
           f"-> {'instrument valide' if valid else 'INSTRUMENT INVALIDE'}")
    out["témoin valide"] = valid
    # réel
    if reel is not None:
        prints("== réel")
        bounds = []
        for source in ("skillcorner", "metrica"):
            ms = [m for m in reel if m["source"] == source]
            for variant in ("ballon suivi", "possession connue"):
                if source == "metrica" and variant == "possession connue":
                    continue
                for r in MELEE_RADII_M:
                    tot, lo_, hi_ = ratio_ci([(m[variant][str(r)]["pas"], m[variant]["pas"]) for m in ms])
                    epis = [x for m in ms for x in m[variant][str(r)]["episodes"]]
                    med = statistics.median(epis) / 10.0 if epis else None
                    p90 = sorted(epis)[int(0.9 * len(epis))] / 10.0 if epis else None
                    images = sum(m[variant][str(r)]["pas"] for m in ms)
                    prints(f"   {source}, {variant}, R = {r} m ({len(ms)} matchs) : {pct(tot)} % [{pct(lo_)} ; {pct(hi_)}] ;"
                           f" images {images} ; épisodes {len(epis)}, durée médiane {med} s, 90e centile {p90} s")
                    if r == MELEE_R:
                        bounds.append((source, variant, lo_, hi_, images))
        low = min(b[2] for b in bounds)
        high = max(b[3] for b in bounds)
        tot, lo_e, hi_e = out[f"moteur part en mêlée {MELEE_R}"]
        metrica_imgs = sum(b[4] for b in bounds if b[0] == "metrica")
        verdict = ("AMBIGU (référence limitée)" if metrica_imgs < 100 else
                   "POSITIF" if lo_e > high else "NÉGATIF" if hi_e <= high else "AMBIGU")
        prints(f"   intervalle réel (2 m) : [{pct(low)} ; {pct(high)}] ; moteur {pct(tot)} % [{pct(lo_e)} ; {pct(hi_e)}] ;"
               f" images de mêlée Metrica {metrica_imgs} -> {verdict}")
        out["verdict"] = verdict
    return out


def main(argv) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--json")
    parser.add_argument("--empreintes")
    parser.add_argument("--analyse")
    parser.add_argument("--reel", action="store_true")
    parser.add_argument("--reel-json")
    parser.add_argument("--base")
    args = parser.parse_args(argv)
    started = time.perf_counter()
    if args.reel:
        jobs = real_jobs()
        with ProcessPoolExecutor(max_workers=max(1, min(args.processus, len(jobs)))) as pool:
            res = list(pool.map(real_match, jobs))
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False)
        print(f"réel : {len(res)} matchs, {(time.perf_counter() - started) / 60:.1f} min")
        return
    if args.analyse:
        with open(args.analyse, encoding="utf-8") as f:
            results = json.load(f)
    else:
        indices = list(range(args.debut, args.debut + args.matchs))
        workers = max(1, min(args.processus, args.matchs))
        if workers == 1:
            results = [play(i) for i in indices]
        else:
            with ProcessPoolExecutor(max_workers=workers) as pool:
                results = list(pool.map(play, indices))
        print(f"durée : {(time.perf_counter() - started) / 60:.1f} min")
        if args.json:
            with open(args.json, "w", encoding="utf-8") as f:
                json.dump(results, f, ensure_ascii=False)
    if args.empreintes:
        with open(args.empreintes, encoding="utf-8") as f:
            data = json.load(f)
        ref = {m["match"]: m["empreinte"] for m in (data["matchs"] if isinstance(data, dict) else data)}
        same = sum(1 for m in results if ref.get(m["match"]) == m["empreinte"])
        print(f"empreintes identiques à la référence : {same} sur {len(results)}")
        if same != len(results):
            print("SONDE NON NEUTRE : aucune lecture du verdict")
            return
    reel = base = None
    if args.reel_json:
        with open(args.reel_json, encoding="utf-8") as f:
            reel = json.load(f)
    if args.base:
        with open(args.base, encoding="utf-8") as f:
            base = json.load(f)
    analyse(results, reel, base)


if __name__ == "__main__":
    main(sys.argv[1:])
