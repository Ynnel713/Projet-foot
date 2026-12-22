"""Sonde du ticket v2-realisme/L55b : état au contact des remises de la tête (duel, déséquilibre, geste) ; mesure seule.

Contrat : fiche `L55b`, section « Base », écrit avant la série. Lecture seule, aucun tirage, aucun flux : reprend la
sonde du `L55a` (enveloppes de `match._head` et `match._step_ball`) et ajoute des enveloppes de
`match.resolve_aerial_duel`, `match.aerial_rival` et `match.aerial_under` (appels réels, résultat relevé). Empreintes
identiques à la référence exigées (sonde neutre).

Unité : remise de la tête (geste « pass »). En plus des champs du `L55a` : déséquilibré au contact (contact perdu
avant la tête, `off_balance` encore actif) et sa pénalité ; ballon disputé (rival aérien) ; adversaire dessous ;
gagnant du duel aérien perdant du contact (Strength, `contact_loser`) et la pénalité du geste en déséquilibre qu'il
aurait (`duel.off_balance_penalty`, Balance) ; état « seul » sinon.

Lancement (PC) :
  .venv\\Scripts\\python.exe .scratch\\v2-realisme\\mesures\\l55b_sonde.py 100 --processus 18 \\
      --json .scratch\\v2-realisme\\mesures\\L55b-base-100.json --empreintes .scratch\\v2-realisme\\mesures\\L55a-apres-100.json
  analyse seule : ... --analyse f.json [--empreintes ...] ; autotest : ... --autotest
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

import l55a_sonde as base  # noqa: E402
from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import match  # noqa: E402
from v2engine import possession  # noqa: E402
from dataclasses import replace  # noqa: E402

from v2engine.duel import after_contact_speed_loss, off_balance_penalty  # noqa: E402
from v2engine.tete import RESTITUTION, header_max_speed_mps  # noqa: E402

# --- seuils d'instrument (contrat L55b ; aucun n'est une constante produit) -----------------------------------------
STATES = ("seul", "dessous", "disputé gagné au corps", "disputé perdu au corps", "déséquilibré")
VIN_BINS = ((0.0, 8.0), (8.0, 12.0), (12.0, 16.0), (16.0, 99.0))
DEV_BINS = ((0.0, 60.0), (60.0, 90.0), (90.0, 120.0), (120.0, 150.0), (150.0, 180.1))
BODY_BINS = ((0.0, 30.0), (30.0, 60.0), (60.0, 90.0), (90.0, 180.1))


class Probe(base.Probe):
    def __init__(self) -> None:
        super().__init__()
        self.duel: tuple[float, str, frozenset[str]] | None = None
        self.rival: set[tuple[float, str]] = set()
        self.under: set[tuple[float, str]] = set()
        self.launch: dict | None = None
        self.duels = 0
        self.dropped_after_duel = 0

    def choice(self, real):
        """M2 de Fred : ballon disputé que le gagnant du duel laisse descendre (aucun geste de la tête)."""
        def wrapped(player, *args, **kwargs):
            out = real(player, *args, **kwargs)
            if out is None and self.duel is not None and self.duel[0] == self.now and self.duel[1] == player.name:
                self.dropped_after_duel += 1
            return out
        return wrapped

    def pass_launch(self, real):
        """Remise de la tête : écart-type de direction appliqué (`possession.pass_error_sigmas`, mêmes arguments) et
        écart tiré, angle signé entre le point tiré et le point idéal (dans la course, `pass_aim` sans l'écart) ;
        appels déterministes, aucun tirage."""
        def wrapped(passer, target, opponents=(), backheel=False, one_touch=False, lofted=False, *args, **kwargs):
            out = real(passer, target, opponents, backheel, one_touch, lofted, *args, **kwargs)
            cap = kwargs.get("header_cap_mps")
            if cap is not None:
                dist = passer.position.distance_to(target.position)
                travel = possession.pass_travel_s(dist, cap, kwargs.get("arrival_mps", possession.IDEAL_ARRIVAL_MPS))
                ideal = target.position + target.velocity * (travel * possession.dosage_quality(passer))
                sig_dir, sig_len = possession.pass_error_sigmas(passer, target, opponents, backheel, one_touch, lofted,
                                                                header=True)
                a, b = ideal - passer.position, out[1] - passer.position
                err = base.math.degrees(base.math.atan2(a.x * b.y - a.y * b.x, a.x * b.x + a.y * b.y))
                stretch = b.length() / a.length() - 1.0 if a.length() > 1e-9 else 0.0
                self.launch = {"sigma_dir": round(base.math.degrees(sig_dir), 3), "sigma_long": round(sig_len, 4),
                               "erreur_dir": round(err, 3), "erreur_long": round(stretch, 4)}
                if "header_spread" in kwargs:  # après le L55b : S tel que le moteur l'utilise (spread × S_REF)
                    from v2engine.tete import S_REF
                    self.launch["S_moteur"] = round(kwargs["header_spread"] * S_REF, 4)
            return out
        return wrapped

    def resolve(self, real):
        def wrapped(*args, **kwargs):
            out = real(*args, **kwargs)
            self.duel = (self.now, out.winner.name, frozenset(p.name for p in out.contact_loser))
            self.duels += 1
            return out
        return wrapped

    def seen(self, real, store):
        def wrapped(player, *args, **kwargs):
            out = real(player, *args, **kwargs)
            if out is not None:
                store.add((self.now, player.name))
            return out
        return wrapped

    def step(self, real):
        inner = super().step(real)

        def wrapped(ball, dt, players, now_s=0.0, *args, **kwargs):
            self.now = now_s
            return inner(ball, dt, players, now_s, *args, **kwargs)
        return wrapped

    def head(self, real):
        inner = super().head(real)

        def wrapped(ball, player, action, players, now_s, *args, **kwargs):
            if action.kind != "pass":
                return inner(ball, player, action, players, now_s, *args, **kwargs)
            unsteady = player.off_balance if player.off_balance > 0.0 and now_s < player.off_balance_until_s else 0.0
            duel = self.duel if self.duel is not None and self.duel[0] == now_s and self.duel[1] == player.name \
                else None
            lost_body = duel is not None and player.name in duel[2]
            penalty = off_balance_penalty(player)  # Balance seule, déterministe : ce qu'il aurait après un contact
            v_in = (ball.velocity.x, ball.velocity.y)
            body = (player.velocity.x, player.velocity.y)
            slowed_cap = None
            if lost_body and action.target is not None:  # M2 : plafond avec la vitesse perdue au contact (12c)
                slow = replace(player, velocity=player.velocity * (1.0 - after_contact_speed_loss(player)))
                slowed_cap = header_max_speed_mps(ball.velocity, action.target.position - player.position, slow)
            n = len(self.cases)
            self.launch = None
            out = inner(ball, player, action, players, now_s, *args, **kwargs)
            if len(self.cases) > n:
                c = self.cases[-1]
                c["déséquilibre"] = round(unsteady, 4)
                c["disputé"] = duel is not None
                c["perdu_au_corps"] = lost_body
                c["dessous"] = duel is None and (now_s, player.name) in self.under
                c["pénalité_balance"] = round(penalty, 4)
                c.update(self.launch or {})
                c["vin_xy"] = [round(v_in[0], 4), round(v_in[1], 4)]
                c["vout_xy"] = [round(ball.velocity.x, 4), round(ball.velocity.y, 4)]
                c["corps_xy"] = [round(body[0], 4), round(body[1], 4)]
                if slowed_cap is not None:
                    c["plafond_ralenti"] = round(slowed_cap, 3)
                c["état"] = ("déséquilibré" if unsteady > 0.0 else "disputé perdu au corps" if lost_body
                             else "disputé gagné au corps" if duel is not None
                             else "dessous" if c["dessous"] else "seul")
            return out
        return wrapped


def play(i: int) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    probe.now = 0.0
    real = (match._head, match._step_ball, match.resolve_aerial_duel, match.aerial_rival, match.aerial_under,
            match.pass_launch, match._header_choice)
    match.pass_launch = probe.pass_launch(real[5])
    match._header_choice = probe.choice(real[6])
    match._head = probe.head(real[0])
    match._step_ball = probe.step(real[1])
    match.resolve_aerial_duel = probe.resolve(real[2])
    match.aerial_rival = probe.seen(real[3], probe.rival)
    match.aerial_under = probe.seen(real[4], probe.under)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=90.0)
    finally:
        (match._head, match._step_ball, match.resolve_aerial_duel, match.aerial_rival,
         match.aerial_under, match.pass_launch, match._header_choice) = real
    contacts = {(round(h.minute * 60.0, 3), h.player): h.ball_z_m for h in trace.headers}
    for c in probe.cases:
        c["z_contact"] = contacts.get((c["t"], c["joueur"]))
        c.setdefault("issue", "aucun")
    gestures: dict[str, int] = {}
    for h in trace.headers:
        gestures[h.gesture] = gestures.get(h.gesture, 0) + 1
    return {"match": i, "empreinte": fingerprint(trace), "cas": probe.cases, "duels": probe.duels,
            "laissés_après_duel": probe.dropped_after_duel,
            "témoins": {"buts": trace.home_goals + trace.away_goals, "tirs": len(trace.shots),
                        "têtes": len(trace.headers), **{f"têtes : {k}": v for k, v in sorted(gestures.items())}}}


def _line(results, keep, label):
    sub = [c for r in results for c in r["cas"] if keep(c)]
    if not sub:
        print(f"  {label} : 0")
        return
    errs = [c["écart_visé"] for c in sub if c["écart_visé"] is not None]
    pm = [(sum(1 for c in r["cas"] if keep(c) and c["issue"] == "visé"), sum(1 for c in r["cas"] if keep(c)))
          for r in results]
    drawn = [abs(c["erreur_dir"]) for c in sub if "erreur_dir" in c]
    sig = [c["sigma_dir"] for c in sub if "sigma_dir" in c]
    extra = (f" ; écart tiré |direction| médian {statistics.median(drawn):.2f}° (RMS "
             f"{(sum(d * d for d in drawn) / len(drawn)) ** 0.5:.2f}°) ; sigma appliqué moyen {statistics.mean(sig):.2f}°"
             if drawn else "")
    print(f"  {label} : {len(sub)} ; écart au visé médian {statistics.median(errs):.2f}° (moyen "
          f"{statistics.mean(errs):.2f}°) ; au visé {base.fmt(base.ratio_ci(pm))}{extra}")


def analyse(results: list[dict], prints: str | None = None) -> None:
    base.analyse(results, prints)
    cases = [c for r in results for c in r["cas"]]
    if not cases or "état" not in cases[0]:
        return
    print("par état au contact :")
    for s in STATES:
        _line(results, lambda c, s=s: c["état"] == s, s)
    unsteady = [c["déséquilibre"] for c in cases if c["déséquilibre"] > 0]
    if unsteady:
        print(f"  pénalité de déséquilibre au contact : médiane {statistics.median(unsteady):.3f}")
    lost = [c["pénalité_balance"] for c in cases if c["perdu_au_corps"]]
    if lost:
        print(f"  pénalité Balance des perdants au corps : médiane {statistics.median(lost):.3f}")
    analyse_s(results)
    print("par vitesse reçue (seul) :")
    for lo, hi in VIN_BINS:
        _line(results, lambda c, lo=lo, hi=hi: c["état"] == "seul" and lo <= c["v_in"] < hi, f"{lo:.0f}-{hi:.0f} m/s")
    print("par déviation (seul) :")
    for lo, hi in DEV_BINS:
        _line(results, lambda c, lo=lo, hi=hi: c["état"] == "seul" and c["déviation"] is not None
              and lo <= c["déviation"] < hi, f"{lo:.0f}-{min(hi, 180):.0f}°")
    print("par angle départ / corps (seul) :")
    for lo, hi in BODY_BINS:
        _line(results, lambda c, lo=lo, hi=hi: c["état"] == "seul" and c["corps"] is not None
              and lo <= c["corps"] < hi, f"{lo:.0f}-{min(hi, 180):.0f}°")


def sensitivity(v_in, v_out, body, e=RESTITUTION):
    """S de Fred (L55b) : sensibilité de la direction de sortie à l'orientation du front, vitesse de la tête le long de
    n gardée ; n = (v_out - v_in)/λ. None si indéfini."""
    dx, dy = v_out[0] - v_in[0], v_out[1] - v_in[1]
    lam = (dx * dx + dy * dy) ** 0.5
    vo = (v_out[0] ** 2 + v_out[1] ** 2) ** 0.5
    if lam < 1e-9 or vo < 1e-9:
        return None
    n = (dx / lam, dy / lam)
    nperp = (-n[1], n[0])
    g = (v_in[0] - body[0], v_in[1] - body[1])
    gn = g[0] * nperp[0] + g[1] * nperp[1]
    d = (-(1 + e) * gn * n[0] + lam * nperp[0], -(1 + e) * gn * n[1] + lam * nperp[1])
    t = (-v_out[1] / vo, v_out[0] / vo)
    return abs(t[0] * d[0] + t[1] * d[1]) / vo


def _q(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(q * len(xs)))]


def analyse_s(results):
    cases = [c for r in results for c in r["cas"] if "vin_xy" in c]
    if not cases:
        return
    print("M1 : sensibilité S (loi du choc) :")
    ss = [s for s in (sensitivity(c["vin_xy"], c["vout_xy"], c["corps_xy"]) for c in cases) if s is not None]
    print(f"  toutes : {len(ss)} ; médiane {statistics.median(ss):.3f} ; p05 {_q(ss, 0.05):.2f} ; p95 {_q(ss, 0.95):.2f} ; "
          f"p99 {_q(ss, 0.99):.2f} ; max {max(ss):.2f}")
    for st in STATES:
        sub = [s for s in (sensitivity(c["vin_xy"], c["vout_xy"], c["corps_xy"]) for c in cases if c["état"] == st)
               if s is not None]
        if sub:
            print(f"  {st} : médiane {statistics.median(sub):.3f} ; p95 {_q(sub, 0.95):.2f}")
    duels = sum(r.get("duels", 0) for r in results)
    dropped = sum(r.get("laissés_après_duel", 0) for r in results)
    print(f"M2 : duels aériens {duels} ; gagnant qui laisse descendre {dropped} ({100 * dropped / max(1, duels):.2f} %)")
    lost = [c for c in cases if "plafond_ralenti" in c]
    short = sum(1 for c in lost if c["plafond_ralenti"] + 1e-6 < c["v_out"])
    print(f"  remises perdu au corps : {len(lost)} ; plafond ralenti sous la vitesse jouée : {short} "
          f"({100 * short / max(1, len(lost)):.1f} %)")


def autotest() -> None:
    base.autotest()
    assert abs(sensitivity((6.0, 0.0), (-10.0, 0.0001), (0.0, 0.0)) - 1.6) < 1e-3
    assert abs(sensitivity((20.0, 0.0), (-10.0, 0.0001), (0.0, 0.0)) - 3.0) < 1e-3
    p = Probe()
    p.now = 1.5
    seen = p.seen(lambda player, *a: object(), p.under)

    class P:
        name = "x"
    seen(P())
    assert (1.5, "x") in p.under
    print("  autotest L55b : OK")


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
