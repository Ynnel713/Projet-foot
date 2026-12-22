"""Sonde du ticket v2-realisme/L55a : remises de la tête (vitesse, hauteur, direction, issue) ; mesure seule.

Contrat : fiche `L55a`, section « Base », écrit avant la série (DEC-229). Lecture seule, aucun tirage, aucun flux :
enveloppes de `match._head` (état avant et après le geste) et de `match._step_ball` (premier joueur suivant à toucher
le ballon). Empreintes identiques à la référence exigées (sonde neutre).

Unité : remise de la tête (geste « pass »). Pour chacune : vitesse horizontale reçue, angle de déviation (ballon reçu /
départ), vitesse de départ, z de départ et z du contact (trace `HeaderRecord`), écart angulaire entre le départ et la
direction du visé, angle entre le départ et l'orientation du corps, vitesse du corps, Heading, issue (visé, coéquipier,
adversaire, arrêt de jeu, aucun en 6 s). Si le moteur expose `header_max_speed_mps` (après le `L55a`), le plafond est
relevé aussi.

Lancement (PC) :
  .venv\\Scripts\\python.exe .scratch\\v2-realisme\\mesures\\l55a_sonde.py 100 --processus 18 \\
      --json .scratch\\v2-realisme\\mesures\\L55a-base-100.json --empreintes .scratch\\v2-realisme\\mesures\\L65a-base-100.json
  analyse seule : ... --analyse f.json [--empreintes ...] ; autotest : ... --autotest
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
sys.path.insert(1, os.path.abspath(os.path.join(HERE, "..", "..", "..", "src")))

import scripts.processus  # noqa: E402,F401  (en premier : un seul fil de calcul numérique, L159)

import argparse  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import random  # noqa: E402
import statistics  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import match  # noqa: E402
from v2engine.geometry import Vec2  # noqa: E402

# --- seuils d'instrument (contrat L55a ; aucun n'est une constante produit) -----------------------------------------
HORIZON_S = 6.0
HEADING_BINS = ((0, 50), (51, 64), (65, 99))
DEVIATION_BINS = ((0.0, 30.0), (30.0, 150.0), (150.0, 180.1))
BOOT, BOOT_SEED = 2000, 20261222


def angle_deg(a: Vec2, b: Vec2) -> float | None:
    """Angle non orienté entre deux vecteurs (degrés), None si l'un est nul."""
    la, lb = a.length(), b.length()
    if la < 1e-9 or lb < 1e-9:
        return None
    c = max(-1.0, min(1.0, (a.x * b.x + a.y * b.y) / (la * lb)))
    return math.degrees(math.acos(c))


class Probe:
    def __init__(self) -> None:
        self.cases: list[dict] = []
        self.pending: list[tuple[dict, str, float]] = []

    def head(self, real):
        def wrapped(ball, player, action, players, now_s, *args, **kwargs):
            if action.kind != "pass":
                return real(ball, player, action, players, now_s, *args, **kwargs)
            v_in = Vec2(ball.velocity.x, ball.velocity.y)
            facing, body = Vec2(player.facing.x, player.facing.y), Vec2(player.velocity.x, player.velocity.y)
            target = action.target
            to_target = (target.position - player.position) if target is not None else None
            real(ball, player, action, players, now_s, *args, **kwargs)
            v_out = Vec2(ball.velocity.x, ball.velocity.y)
            case = {"t": round(now_s, 3), "joueur": player.name, "équipe": player.team,
                    "visé": target.name if target is not None else None,
                    "heading": float((player.attributes or {}).get("Heading", 50)),
                    "v_in": round(v_in.length(), 3), "v_out": round(v_out.length(), 3),
                    "déviation": _r(angle_deg(v_in, v_out)), "écart_visé": _r(angle_deg(v_out, to_target))
                    if to_target is not None else None,
                    "corps": _r(angle_deg(v_out, facing)), "v_corps": round(body.length(), 3),
                    "z_départ": round(ball.z, 3), "vz_départ": round(ball.vz, 3)}
            cap = getattr(match, "header_max_speed_mps", None)
            if cap is not None and to_target is not None:  # même direction que le moteur : vers le visé
                case["plafond"] = round(cap(v_in, to_target, player), 3)
            self.cases.append(case)
            self.pending.append((case, player.name, now_s))
            return None
        return wrapped

    def step(self, real):
        def wrapped(ball, dt, players, now_s=0.0, *args, **kwargs):
            out = real(ball, dt, players, now_s, *args, **kwargs)
            if self.pending:
                teams = {p.name: p.team for p in players}
                keep = []
                for case, who, t0 in self.pending:
                    toucher = ball.last_toucher
                    if toucher is not None and toucher != who:
                        case["issue"] = ("visé" if toucher == case["visé"] else
                                         "coéquipier" if teams.get(toucher) == case["équipe"] else "adversaire")
                    elif ball.restart is not None or out is not None:
                        case["issue"] = "arrêt de jeu"
                    elif now_s - t0 > HORIZON_S:
                        case["issue"] = "aucun"
                    else:
                        keep.append((case, who, t0))
                self.pending = keep
            return out
        return wrapped


def _r(x):
    return None if x is None else round(x, 2)


def play(i: int) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    real = (match._head, match._step_ball)
    match._head = probe.head(real[0])
    match._step_ball = probe.step(real[1])
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=90.0)
    finally:
        match._head, match._step_ball = real
    contacts = {(round(h.minute * 60.0, 3), h.player): h.ball_z_m for h in trace.headers}
    for c in probe.cases:
        c["z_contact"] = contacts.get((c["t"], c["joueur"]))
        c.setdefault("issue", "aucun")
    gestures: dict[str, int] = {}
    for h in trace.headers:
        gestures[h.gesture] = gestures.get(h.gesture, 0) + 1
    return {"match": i, "empreinte": fingerprint(trace), "cas": probe.cases,
            "témoins": {"buts": trace.home_goals + trace.away_goals, "tirs": len(trace.shots),
                        "têtes": len(trace.headers), **{f"têtes : {k}": v for k, v in sorted(gestures.items())}}}


# --- lecture -------------------------------------------------------------------------------------------------------

def ratio_ci(pm):
    num, den = sum(a for a, _ in pm), sum(b for _, b in pm)
    if not den:
        return 0.0, 0.0, 0.0
    rng = random.Random(BOOT_SEED)
    n, vals = len(pm), []
    for _ in range(BOOT):
        pick = [pm[rng.randrange(n)] for _ in range(n)]
        d = sum(b for _, b in pick)
        vals.append(sum(a for a, _ in pick) / d if d else 0.0)
    vals.sort()
    return num / den, vals[int(0.025 * BOOT)], vals[int(0.975 * BOOT) - 1]


def fmt(ci):
    return f"{100 * ci[0]:.1f} % [{100 * ci[1]:.1f} ; {100 * ci[2]:.1f}]"


def slope(xs, ys):
    if len(xs) < 3:
        return float("nan")
    mx, my = statistics.mean(xs), statistics.mean(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx if sxx else float("nan")


def corr(xs, ys):
    if len(xs) < 3:
        return float("nan")
    try:
        return statistics.correlation(xs, ys)
    except statistics.StatisticsError:
        return float("nan")


def analyse(results: list[dict], prints: str | None = None) -> None:
    n = len(results)
    print(f"matchs : {n}")
    if prints:
        with open(prints, encoding="utf-8") as f:
            d = json.load(f)
        ref = {m["match"]: m["empreinte"] for m in (d["matchs"] if isinstance(d, dict) else d) if "empreinte" in m}
        same = sum(1 for r in results if ref.get(r["match"]) == r["empreinte"])
        print(f"empreintes identiques à {os.path.basename(prints)} : {same}/{n}")
    cases = [c for r in results for c in r["cas"]]
    print(f"remises de la tête : {len(cases)} ({len(cases) / n:.2f} par match)")
    if not cases:
        return
    z0 = sum(1 for c in cases if abs(c["z_départ"]) < 1e-6)
    zc = [c for c in cases if c["z_contact"] is not None]
    near = sum(1 for c in zc if abs(c["z_départ"] - c["z_contact"]) <= 0.05)
    print(f"z de départ nul : {100 * z0 / len(cases):.1f} % ; z de départ = z du contact ± 0,05 m : "
          f"{100 * near / max(1, len(zc)):.1f} % ({len(zc)} appariés) ; z du contact médian "
          f"{statistics.median(c['z_contact'] for c in zc):.2f} m" if zc else "z du contact : non apparié")
    capped = [c for c in cases if "plafond" in c]
    if capped:
        over = sum(1 for c in capped if c["v_out"] > c["plafond"] + 1e-6)
        print(f"plafond relevé : {len(capped)} remises ; au-dessus du plafond : {over}")
    vin = [c["v_in"] for c in cases]
    vout = [c["v_out"] for c in cases]
    print(f"vitesse reçue médiane {statistics.median(vin):.2f} m/s ; vitesse de départ médiane {statistics.median(vout):.2f} "
          f"m/s ; corrélation départ / reçue {corr(vin, vout):.3f} ; pente {slope(vin, vout):.3f}")
    for lo, hi in DEVIATION_BINS:
        sub = [c for c in cases if c["déviation"] is not None and lo <= c["déviation"] < hi]
        if sub:
            print(f"  déviation {lo:.0f}-{min(hi, 180):.0f}° : {len(sub)} ({100 * len(sub) / len(cases):.1f} %) ; "
                  f"départ médian {statistics.median(c['v_out'] for c in sub):.2f} m/s ; reçue médiane "
                  f"{statistics.median(c['v_in'] for c in sub):.2f} ; pente {slope([c['v_in'] for c in sub], [c['v_out'] for c in sub]):.3f}")
    corps = [c["corps"] for c in cases if c["corps"] is not None]
    print(f"angle départ / corps : médiane {statistics.median(corps):.1f}° ; au-delà de 90° "
          f"{100 * sum(a > 90.0 for a in corps) / len(corps):.1f} % ; vitesse du corps médiane "
          f"{statistics.median(c['v_corps'] for c in cases):.2f} m/s")
    issues = ("visé", "coéquipier", "adversaire", "arrêt de jeu", "aucun")
    for issue in issues:
        pm = [(sum(1 for c in r["cas"] if c["issue"] == issue), len(r["cas"])) for r in results]
        print(f"issue {issue} : {fmt(ratio_ci(pm))}")
    print("par Heading :")
    for lo, hi in HEADING_BINS:
        sub = [c for c in cases if lo <= c["heading"] <= hi]
        if not sub:
            continue
        errs = [c["écart_visé"] for c in sub if c["écart_visé"] is not None]
        pm = [(sum(1 for c in r["cas"] if lo <= c["heading"] <= hi and c["issue"] == "visé"),
               sum(1 for c in r["cas"] if lo <= c["heading"] <= hi)) for r in results]
        print(f"  Heading {lo}-{hi} : {len(sub)} remises ; écart au visé médian "
              f"{statistics.median(errs):.2f}° ; départ médian {statistics.median(c['v_out'] for c in sub):.2f} m/s ; "
              f"au visé {fmt(ratio_ci(pm))}")
    t = [r["témoins"] for r in results]
    keys = sorted({k for x in t for k in x})
    print("témoins par match : " + " ; ".join(f"{k} {statistics.mean(x.get(k, 0) for x in t):.2f}" for k in keys))


def autotest() -> None:
    assert abs(angle_deg(Vec2(1.0, 0.0), Vec2(0.0, 2.0)) - 90.0) < 1e-9
    assert abs(angle_deg(Vec2(1.0, 0.0), Vec2(-3.0, 0.0)) - 180.0) < 1e-9
    assert angle_deg(Vec2(0.0, 0.0), Vec2(1.0, 0.0)) is None
    assert abs(slope([1, 2, 3, 4], [2, 4, 6, 8]) - 2.0) < 1e-9
    pm = [(1, 2), (1, 2)]
    assert ratio_ci(pm)[0] == 0.5
    print("  autotest : OK")


def main(argv: list[str]) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=2)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--json")
    parser.add_argument("--analyse")
    parser.add_argument("--empreintes")
    parser.add_argument("--autotest", action="store_true")
    args = parser.parse_args(argv)
    if args.autotest:
        autotest()
        return
    if args.analyse:
        with open(args.analyse, encoding="utf-8") as f:
            analyse(json.load(f)["matchs"], args.empreintes)
        return
    seeds = list(range(args.debut, args.debut + args.matchs))
    start = time.time()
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
