"""Sonde du ticket v2-realisme/L55c : hauteur de contact des têtes et duels aériens ; mesure seule.

Contrat : fiche `L55c`, section « Contrat ». Lecture seule, aucun tirage, aucun flux : enveloppes de `match._head`
(tous les gestes joués de la tête) et de `match.resolve_aerial_duel`. Empreintes identiques à la référence exigées.

Unité 1 : contact joué de la tête (remise, tir, dégagement) : hauteur du bas du ballon, plafond nominal du joueur
(`portee.player_ceiling_m`), perte de timing (0 avant le `L55c`, `BallState.jump_timing` après), marge = plafond effectif -
hauteur (bornée à 0), disputé ou non, Heading, vitesse de départ d'une remise.
Unité 2 : duel aérien : Heading des deux joueurs, chance du premier, gagnant, pertes de timing.

Lancement (PC) :
  .venv\\Scripts\\python.exe .scratch\\v2-realisme\\mesures\\l55c_sonde.py 100 --processus 18 --json F --empreintes REF
  analyse seule : --analyse F [--empreintes REF]
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
sys.path.insert(2, os.path.abspath(os.path.join(HERE, "..", "..", "..", "src")))

import scripts.processus  # noqa: E402,F401  (en premier : un seul fil de calcul numérique, L159)

import argparse  # noqa: E402
import json  # noqa: E402
import random  # noqa: E402
import statistics  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import match, portee  # noqa: E402
from v2engine.duel_aerien import win_probability  # noqa: E402

HEADING_BINS = ((0, 50), (51, 64), (65, 99))
MARGIN_BINS = ((0.0, 0.05), (0.05, 0.10), (0.10, 0.20), (0.20, 0.40), (0.40, 9.0))
GAP_BINS = ((-99, -15), (-14, -5), (-4, 4), (5, 14), (15, 99))
BOOT, BOOT_SEED = 2000, 20261223


def note(p) -> float:
    return float((p.attributes or {}).get("Heading", 50))


class Probe:
    def __init__(self) -> None:
        self.now, self.ball = 0.0, None
        self.heads: list[dict] = []
        self.duels: list[dict] = []
        self.draws: list[dict] = []  # après le L55c : tous les tirages de timing du match (A2)
        self.waits: list[dict] = []  # après : ballons laissés au pas suivant (A5)
        self.limit: dict[str, dict] = {}  # après : ce qui limite l'attente au dernier contact jugé (A4)
        self.opponent_s = None
        self.judged: dict[str, float] = {}
        self.drops: list[dict] = []  # laisser descendre (43i) : le touche-t-il ensuite ?

    def drops_step(self, ball, now_s) -> None:
        for d in self.drops[-20:]:
            if d["joué"] is None:
                if ball.last_toucher == d["joueur"]:
                    d["joué"] = True
                elif ball.last_toucher != d["seq"] or now_s - d["t"] > 1.5 or ball.restart is not None:
                    d["joué"] = False

    def draw(self, real):
        def wrapped(ball, player, *args, **kwargs):
            had = player.name in ball.jump_timing
            out = real(ball, player, *args, **kwargs)
            if not had and player.name in ball.jump_timing:
                self.draws.append({"h": note(player), "perte": round(
                    portee.player_ceiling_m(player) - portee.effective_ceiling_m(player, ball.jump_timing[player.name]), 5)})
            return out
        return wrapped

    def opponent(self, real):
        def wrapped(*args, **kwargs):
            self.opponent_s = real(*args, **kwargs)
            return self.opponent_s
        return wrapped

    def instant(self, real):
        def wrapped(player, ceiling, first_s, ball, players, start, end, dt, z0, vz0, now_s):
            self.opponent_s = None
            out = real(player, ceiling, first_s, ball, players, start, end, dt, z0, vz0, now_s)
            front = portee.first_reachable_s(z0, vz0, ceiling - match.NECK_MARGIN_M, first_s, 1e9)
            self.limit[player.name] = {
                "t": now_s, "adversaire": self.opponent_s is not None and front is not None and self.opponent_s < front}
            if out > dt and not match._cannot_contest(player, ball, now_s):  # un joueur écarté ne l'aurait pas joué
                self.waits.append({"t": now_s, "joueur": player.name, "équipe": player.team, "seq": ball.last_toucher,
                                   "joué": None, "suite": None})
            return out
        return wrapped

    def settle(self, ball, now_s, players) -> None:
        """Attente jugée. `joué` (lecture d'origine de A5) : il est le premier à toucher le ballon dans la demi-seconde.
        `suite` (au premier pas suivant qui n'est pas une nouvelle attente) : rejugé (geste choisi, laisser descendre
        compris, ou duel), adversaire, coéquipier (qui a touché le ballon avant lui), sinon perdu par l'attente."""
        teams = {p.name: p.team for p in players}
        waiting = {w["joueur"] for w in self.waits if w["t"] == now_s}
        for w in self.waits[-40:]:
            if w["suite"] is None and w["t"] < now_s:
                duel = bool(self.duels) and self.duels[-1]["t"] == now_s and w["joueur"] in (self.duels[-1]["a"],
                                                                                            self.duels[-1]["b"])
                if self.judged.get(w["joueur"]) == now_s or duel:
                    w["suite"] = "rejugé"
                elif ball.restart is not None:
                    w["suite"] = "faute ou sortie"
                elif ball.last_toucher != w["seq"]:
                    w["suite"] = "adversaire" if teams.get(ball.last_toucher) != w["équipe"] else "coéquipier"
                elif w["joueur"] in waiting:
                    w["suite"] = "attend encore"
                else:
                    w["suite"] = "perdu"
            if w["joué"] is None:
                if ball.last_toucher == w["joueur"]:
                    w["joué"] = True
                elif ball.last_toucher != w["seq"] or now_s - w["t"] > 0.5 or ball.restart is not None:
                    w["joué"] = False

    def loss(self, player) -> float:
        """Perte de hauteur (m) due au timing ; 0 si le moteur n'en a pas (base)."""
        fn = getattr(portee, "timing_loss_m", None)
        dt = getattr(self.ball, "jump_timing", {}).get(player.name) if self.ball is not None else None
        return fn(dt) if fn is not None and dt is not None else 0.0

    def step(self, real):
        def wrapped(ball, dt, players, now_s=0.0, *args, **kwargs):
            self.ball, self.now = ball, now_s
            for w in self.waits[-10:]:  # écarté depuis son attente (bousculade, déséquilibre) : cause à part
                if w["suite"] is None:
                    w["écarté"] = any(p.name == w["joueur"] and match._cannot_contest(p, ball, now_s) for p in players)
            out = real(ball, dt, players, now_s, *args, **kwargs)
            self.settle(ball, now_s, players)
            self.drops_step(ball, now_s)
            return out
        return wrapped

    def resolve(self, real):
        def wrapped(a, b, *args, **kwargs):
            out = real(a, b, *args, **kwargs)
            p_a = out.probability if out.winner is a else 1.0 - out.probability
            self.duels.append({"t": self.now, "a": a.name, "b": b.name, "ha": note(a), "hb": note(b),
                               "p_a": round(p_a, 4), "p0_a": round(win_probability(a, b), 4), "gagnant": out.winner.name,
                               "perte_a": round(self.loss(a), 4), "perte_b": round(self.loss(b), 4)})
            return out
        return wrapped

    def head(self, real):
        def wrapped(ball, player, action, players, now_s, *args, **kwargs):
            z = args[4] if len(args) > 4 else kwargs.get("z_contact", 0.0)
            nominal, loss = portee.player_ceiling_m(player), self.pending_loss(player)
            floor = portee.field_ceiling_m(portee.player_height_m(player), 0.0)
            top = max(floor, nominal - loss)
            v_in = ball.velocity.length()
            out = real(ball, player, action, players, now_s, *args, **kwargs)
            self.heads.append({
                "t": round(now_s, 3), "joueur": player.name, "geste": action.kind, "heading": note(player),
                "z": round(z, 4), "plafond": round(nominal, 4), "debout": round(floor, 4), "perte": round(loss, 4),
                "marge": round(max(0.0, top - z), 4), "saut": z > portee.player_height_m(player),
                "disputé": bool(self.duels) and self.duels[-1]["t"] == self.now
                and self.duels[-1]["gagnant"] == player.name,
                "limité": self.limit.get(player.name, {}).get("t") == now_s and self.limit[player.name]["adversaire"],
                "jugé": self.limit.get(player.name, {}).get("t") == now_s,
                "v_in": round(v_in, 3), "v_out": round(ball.velocity.length(), 3)})
            return out
        return wrapped

    def pending_loss(self, player) -> float:
        """Au geste, le ballon vient d'être posé (`_ground`, tirages effacés) : perte relevée au choix du geste."""
        return self.chosen.get(player.name, 0.0) if hasattr(self, "chosen") else self.loss(player)

    def choice(self, real):
        def wrapped(player, *args, **kwargs):
            self.chosen = {player.name: self.loss(player)}
            self.judged[player.name] = self.now
            out = real(player, *args, **kwargs)
            if out is None:
                self.drops.append({"t": self.now, "joueur": player.name, "seq": self.ball.last_toucher, "joué": None})
            return out
        return wrapped


def play(i: int) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    names = ["_head", "_step_ball", "resolve_aerial_duel", "_header_choice"]
    if hasattr(match, "_draw_timing"):
        names += ["_draw_timing", "_opponent_instant", "_head_instant"]
    real = {n: getattr(match, n) for n in names}
    match._head = probe.head(real["_head"])
    match._step_ball = probe.step(real["_step_ball"])
    match.resolve_aerial_duel = probe.resolve(real["resolve_aerial_duel"])
    match._header_choice = probe.choice(real["_header_choice"])
    if "_draw_timing" in real:
        match._draw_timing = probe.draw(real["_draw_timing"])
        match._opponent_instant = probe.opponent(real["_opponent_instant"])
        match._head_instant = probe.instant(real["_head_instant"])
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=90.0)
    finally:
        for n, f in real.items():
            setattr(match, n, f)
    return {"match": i, "empreinte": fingerprint(trace), "têtes": probe.heads, "duels": probe.duels,
            "tirages": probe.draws, "attentes": probe.waits, "descendre": probe.drops, "témoins": {"buts": trace.home_goals + trace.away_goals, "tirs": len(trace.shots)}}


def boot_mean(per_match: list[list[float]]) -> tuple[float, float, float]:
    """Moyenne groupée et intervalle à 95 % par rééchantillonnage des matchs."""
    sums = [(sum(x), len(x)) for x in per_match]
    n = sum(c for _, c in sums)
    if not n:
        return 0.0, 0.0, 0.0
    rng, vals = random.Random(BOOT_SEED), []
    for _ in range(BOOT):
        pick = [sums[rng.randrange(len(sums))] for _ in sums]
        d = sum(c for _, c in pick)
        if d:
            vals.append(sum(s for s, _ in pick) / d)
    vals.sort()
    return sum(s for s, _ in sums) / n, vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]


def show(label: str, per_match: list[list[float]], pct: bool = False) -> None:
    m, lo, hi = boot_mean(per_match)
    k = 100.0 if pct else 1.0
    print(f"  {label} : {k * m:.3f} [{k * lo:.3f} ; {k * hi:.3f}] (n = {sum(len(x) for x in per_match)})")


def analyse(results: list[dict], prints: str | None) -> None:
    if prints:
        with open(prints, encoding="utf-8") as f:
            data = json.load(f)
        ref = {r["match"]: r["empreinte"] for r in (data["matchs"] if isinstance(data, dict) else data)}
        same = sum(ref.get(r["match"]) == r["empreinte"] for r in results)
        print(f"empreintes égales à {os.path.basename(prints)} : {same} sur {len(results)}")
    n = len(results)
    print(f"matchs {n} ; buts {sum(r['témoins']['buts'] for r in results) / n:.2f} ; tirs "
          f"{sum(r['témoins']['tirs'] for r in results) / n:.2f} ; têtes jouées "
          f"{sum(len(r['têtes']) for r in results) / n:.2f} ; duels aériens {sum(len(r['duels']) for r in results) / n:.2f}")
    for flag, name in ((False, "seul"), (True, "disputé")):
        def pick(key, keep=lambda h: True, f=flag):
            return [[key(h) for h in r["têtes"] if h["disputé"] == f and keep(h)] for r in results]
        print(f"contact {name} :")
        show("marge moyenne (m)", pick(lambda h: h["marge"]))
        show("en saut (%)", pick(lambda h: h["saut"]), True)
        for lo, hi in MARGIN_BINS:
            show(f"marge {lo:.2f}-{hi:.2f} m (%)", pick(lambda h, lo=lo, hi=hi: lo <= h["marge"] < hi), True)
        for kind in ("pass", "shot", "clearance"):
            show(f"part du geste {kind} (%)", pick(lambda h, k=kind: h["geste"] == k), True)
    print("remises, vitesse de départ (m/s) par marge :")
    for lo, hi in MARGIN_BINS:
        show(f"marge {lo:.2f}-{hi:.2f} m", [[h["v_out"] for h in r["têtes"] if h["geste"] == "pass"
                                            and lo <= h["marge"] < hi] for r in results])
    print("perte de timing (m) par Heading, duellistes :")
    for lo, hi in HEADING_BINS:
        show(f"Heading {lo}-{hi}", [[d[f"perte_{s}"] for d in r["duels"] for s in "ab" if lo <= d[f"h{s}"] <= hi]
                                    for r in results])
    print("chance du duel (tirage exclu) et victoires selon l'écart de Heading (vu de chaque duelliste) :")
    for lo, hi in GAP_BINS:
        def rows(win, lo=lo, hi=hi):
            out = []
            for r in results:
                xs = []
                for d in r["duels"]:
                    if lo <= d["ha"] - d["hb"] <= hi:
                        xs.append(float(d["gagnant"] == d["a"]) if win else d["p_a"])
                    if lo <= d["hb"] - d["ha"] <= hi:
                        xs.append(float(d["gagnant"] == d["b"]) if win else 1.0 - d["p_a"])
                out.append(xs)
            return out
        show(f"écart {lo} à {hi} : chance (%)", rows(False), True)
        show(f"écart {lo} à {hi} : victoires (%)", rows(True), True)
    criteria(results)
    gaps = [abs(d["ha"] - d["hb"]) for r in results for d in r["duels"]]
    if gaps:
        print(f"  écart absolu de Heading entre duellistes : médiane {statistics.median(gaps):.0f}")


def slope(rows: list[tuple[float, float]]) -> float:
    """Pente des moindres carrés (points de chance par point de Heading)."""
    n = len(rows)
    mx, my = sum(x for x, _ in rows) / n, sum(y for _, y in rows) / n
    den = sum((x - mx) ** 2 for x, _ in rows)
    return sum((x - mx) * (y - my) for x, y in rows) / den if den else 0.0


def criteria(results: list[dict]) -> None:
    if any(r.get("descendre") for r in results):
        show("laisser descendre (43i) : retouché par lui en premier (%)",
             [[float(d["joué"] is True) for d in r["descendre"]] for r in results], True)
    if not any(r.get("tirages") for r in results):
        return
    print("A2, perte de timing (m) par classe de Heading, tous les tirages :")
    for lo, hi in HEADING_BINS:
        show(f"Heading {lo}-{hi}", [[d["perte"] for d in r["tirages"] if lo <= d["h"] <= hi] for r in results])
    rows = [[(d["ha"] - d["hb"], 100.0 * (d["p_a"] - d["p0_a"])) for d in r["duels"]] for r in results]
    rows = [m + [(-x, -y) for x, y in m] for m in rows]  # vu des deux duellistes : pente sans dépendre de l'ordre
    rng, vals = random.Random(BOOT_SEED), []
    for _ in range(BOOT):
        vals.append(slope([x for m in (rows[rng.randrange(len(rows))] for _ in rows) for x in m]))
    vals.sort()
    print(f"A3, pente de l'écart apparié (points de chance par point de Heading) : {slope([x for m in rows for x in m]):.4f} "
          f"[{vals[int(0.025 * BOOT)]:.4f} ; {vals[int(0.975 * BOOT) - 1]:.4f}] (duels {sum(len(r['duels']) for r in results)})")
    free = [[float(h["marge"] >= 0.15) for h in r["têtes"] if h["jugé"] and not h["limité"]] for r in results]
    show("A4, têtes sans adversaire qui limite : marge de 0,15 m ou plus (%)", free, True)
    judged = sum(h["jugé"] for r in results for h in r["têtes"])
    print(f"  têtes jugées {judged} ; limitées par un adversaire "
          f"{sum(h['jugé'] and h['limité'] for r in results for h in r['têtes'])} ; gagnants non jugés (atteints après le premier) "
          f"{sum(not h['jugé'] for r in results for h in r['têtes'])}")
    waits = [w for r in results for w in r["attentes"]]
    heads = sum(len(r["têtes"]) for r in results)
    lost = sum(w["joué"] is not True for w in waits)
    after = {k: sum(w["suite"] == k for w in waits)
             for k in ("rejugé", "attend encore", "adversaire", "coéquipier", "faute ou sortie", "perdu", None)}
    foes = [w for w in waits if w["suite"] == "adversaire"]
    print(f"  touches d'un adversaire sans duel : {len(foes)}, dont joueur écarté entre-temps "
          f"{sum(w.get('écarté', False) for w in foes)} ; autres (à classer) : "
          f"{[(r['match'], w['t'], w['joueur']) for r in results for w in r['attentes'] if w['suite'] == 'adversaire' and not w.get('écarté')]}")
    print(f"A5, suite des attentes : {after} ; perdus par l'attente "
          f"{100.0 * after['perdu'] / max(1, heads):.2f} % des têtes jouées")
    print(f"  lecture d'origine, ballons laissés au pas suivant : {len(waits)} ; jamais touchés par lui {lost} "
          f"({100.0 * lost / max(1, heads):.2f} % des {heads} têtes jouées)")


def drops_compare(before: list[dict], after: list[dict]) -> None:
    """A5b : part des laisser-descendre jamais retouchés par le joueur, appariée par graine (bande DEC-155)."""
    def share(r):
        return statistics.mean(float(d["joué"] is not True) for d in r["descendre"]) if r["descendre"] else None
    ref = {r["match"]: share(r) for r in before}
    pairs = [(ref[r["match"]], share(r)) for r in after if ref.get(r["match"]) is not None and share(r) is not None]
    gaps, base = [b - a for a, b in pairs], statistics.mean(a for a, _ in pairs)
    se = statistics.stdev(gaps) / len(gaps) ** 0.5
    band = max(0.05, 1.96 * se / base) if base else 0.0
    n0, n1 = (sum(len(r["descendre"]) for r in x) / len(x) for x in (before, after))
    print(f"A5b, laisser-descendre jamais retouchés : {100 * base:.1f} % -> {100 * statistics.mean(b for _, b in pairs):.1f} % ; "
          f"écart {100 * statistics.mean(gaps) / base:+.1f} % de la base ; bande ± {100 * band:.1f} % ; {len(pairs)} matchs ; "
          f"nombre par match {n0:.2f} -> {n1:.2f}")
    waited = {(r["match"], w["joueur"], round(w["t"] + 0.1, 3)) for r in after for w in r["attentes"]}
    born = [d for r in after for d in r["descendre"] if (r["match"], d["joueur"], round(d["t"], 3)) in waited]
    print(f"  nés d'une attente : {len(born)}, jamais retouchés {sum(d['joué'] is not True for d in born)}")
    for name in ("têtes", "duels"):
        ref = {r["match"]: len(r[name]) for r in before}
        gaps = [len(r[name]) - ref[r["match"]] for r in after]
        base, se = statistics.mean(ref.values()), statistics.stdev(gaps) / len(gaps) ** 0.5
        print(f"{name} par match : {base:.2f} -> {base + statistics.mean(gaps):.2f} ({100 * statistics.mean(gaps) / base:+.1f} %) ; "
              f"bande DEC-155 ± {100 * max(0.05, 1.96 * se / base):.1f} %")


def main(argv: list[str]) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=2)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--json")
    parser.add_argument("--analyse")
    parser.add_argument("--empreintes")
    parser.add_argument("--avant", help="relevé de la base, pour A5b et les volumes appariés (avec --analyse)")
    args = parser.parse_args(argv)
    if args.analyse:
        with open(args.analyse, encoding="utf-8") as f:
            results = json.load(f)["matchs"]
        analyse(results, args.empreintes)
        if args.avant:
            with open(args.avant, encoding="utf-8") as f:
                drops_compare(json.load(f)["matchs"], results)
        return
    seeds, start = list(range(args.debut, args.debut + args.matchs)), time.time()
    if args.processus > 1:
        with ProcessPoolExecutor(max_workers=min(args.processus, len(seeds))) as pool:
            results = list(pool.map(play, seeds))
    else:
        results = [play(i) for i in seeds]
    print(f"durée : {(time.time() - start) / 60.0:.1f} min")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump({"matchs": results}, f, ensure_ascii=False)
    analyse(results, args.empreintes)


if __name__ == "__main__":
    main(sys.argv[1:])
