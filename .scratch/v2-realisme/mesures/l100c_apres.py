"""Série avant/après du L100c (critères définitifs du 27/12/2026). La même sonde joue l'ancien et le nouveau moteur ; aucun tirage,
aucune écriture dans le jeu. Reprend `l100b_apres.py` (passages d'un seul pas, One on Ones à 60 et 85, face-à-face) et ajoute, au
départ de TOUT tir hors penalty :
- v0, v1 : chance de but, contres et dévissés compris, de chacun des deux côtés (`l100c_sonde.sides`, lois du moteur, coéquipiers et
  gardien au sol compris) ; côté réellement pris (lu dans le tirage du moteur) ; côté où part le ballon ;
- part prévue : `shooting.aim_shares` du moteur joué ; ancien moteur : une chance sur deux ;
- contrôle : chance moyenne selon cette part contre la qualité inscrite par le moteur (`ShotEvent.quality`) ; ancien moteur : hors
  gardien au sol, qu'il inscrivait debout ;
- mêmes tirs, notes changées (critères 1 et 4) : Decisions 60 et 85 (part du bon côté) ; Finishing 60 et 85, au pied dans la surface, par
  le seul côté (chances des deux côtés figées) et par la seule précision (part figée) ; Positioning du gardien 60 et 85 : son erreur
  de placement du moment remise à l'échelle de la note (gardien debout, erreur appliquée au même instant ; approximation : il est
  supposé arrivé à sa place décalée, bord de la surface ignoré) ;
- témoin : décisions seul face au gardien, autre choix que tirer, meilleur côté valant 0,15 de plus que le choix fait.

  python l100c_apres.py jouer DEBUT N DOSSIER [--processus 4]     python l100c_apres.py reunir DEBUT N DOSSIER SORTIE
  python l100c_apres.py lire AVANT.json APRES.json
"""
import hashlib
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src"), HERE]
import scripts.processus  # noqa: E402,F401
from collections import Counter  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from dataclasses import replace  # noqa: E402

import l100b_apres as b  # noqa: E402
import l100c_sonde as c  # noqa: E402
from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from v2engine import decision, gardien, match, shooting  # noqa: E402
from v2engine.geometry import in_penalty_area  # noqa: E402
from v2engine.possession import pressure  # noqa: E402

FIRST, COUNT, BARE = 6200, 300, 8
MINUTES = float(os.environ.get("L100C_MINUTES", "90"))  # raccourci pour les seuls contrôles techniques
BEFORE = "fe2e6d66f1d7dc84"  # moteur d'avant (L100b, b2f5be7f)
SAVED = (shooting.HELD, shooting.PARRIED, shooting.TIPPED)
NEW, OPEN, NOTES = hasattr(shooting, "aim_shares"), 0.15, (60.0, 85.0)


def law(shooter, v) -> float:
    """Chance de viser le côté 0, loi du moteur joué."""
    return shooting.aim_shares(shooter, tuple(v))[0] if NEW else 0.5


def value(pair, p: float) -> float:
    return p * pair[0] + (1.0 - p) * pair[1]


class Probe(b.Probe):
    def __init__(self):
        super().__init__()
        self.all, self.refused, self.header, self.error, self.error_m = [], 0, None, {}, gardien.positioning_error_m

    def misplaced(self, real):
        def relay(keeper, holder, now_s, store):
            out = real(keeper, holder, now_s, store)
            self.error[keeper.name] = (now_s, out)
            return out
        return relay

    def execute(self, real):
        """Joueurs à l'instant du geste : le relais du `L100b` (`face_to_face`) les lisait un pas plus tôt, avant leur déplacement."""
        def relay(ball, holder, action, players, *args, **kwargs):
            self.players = players
            return real(ball, holder, action, players, *args, **kwargs)
        return relay

    def shot(self, real):
        def relay(shooter, goal, opponents, keeper=None, *rest):
            aims = c.Spy(shooting.aim_angles(shooter, goal))
            aims.taken, angles = [], shooting.aim_angles
            shooting.aim_angles = lambda *args: aims
            try:
                out = real(shooter, goal, opponents, keeper, *rest)
            finally:
                shooting.aim_angles = angles
            assert len(aims.taken) == 1, aims.taken
            self.on_shot(shooter, goal, opponents, keeper)
            self.record(shooter, goal, opponents, keeper, aims.taken[0], None if out is None else int((out[0] > 0.0) != (tuple(aims)[0] > 0.0)))
            return out
        return relay

    def record(self, shooter, goal, opponents, keeper, taken, gone) -> None:
        mates = [p for p in self.players if p.team == shooter.team and p.name != shooter.name]
        true = gardien.on_the_ground(keeper, self.down, self.now)
        chances = lambda who, k=true: [s[0] for s in c.sides(who, goal, k, opponents, mates)]  # noqa: E731
        v, headed = chances(shooter), self.header == shooter.name
        p, best = law(shooter, v), int(v[1] > v[0])
        s = {"v": v, "p": p, "côté": taken, "parti": gone, "joueur": shooter.name, "tête": headed, "face": shooting.one_on_one(shooter, goal, opponents),
             "au sol": true is not None and true.down_s > 0.0, "surface": in_penalty_area(shooter.team, shooter.position)}
        if NEW:
            share = [law(c.with_note(shooter, Decisions=n), v) for n in NOTES]
            s["bon côté selon Decisions"] = [q if best == 0 else 1.0 - q for q in share]
            if s["surface"] and not headed:
                who = [c.with_note(shooter, Finishing=n) for n in NOTES]
                s["Finishing par le côté"] = [value(v, law(w, v)) for w in who]
                s["Finishing par la précision"] = [value(chances(w), p) for w in who]
        when, error = self.error.get(keeper.name, (-1.0, None)) if keeper is not None else (-1.0, None)
        if error is not None and self.now - when <= 0.15 and error.length() > 0.0 and not s["au sol"]:
            own = self.error_m(keeper)
            places = [keeper.position - error + error * (self.error_m(c.with_note(keeper, Positioning=n)) / own) for n in NOTES]
            s["Positioning"] = [value(w, law(shooter, w)) for w in (chances(shooter, replace(true, position=at)) for at in places)]
        self.all.append(s)

    def choose(self, real):
        inner = super().choose(real)

        def relay(holder, players, goal, keeper, mode=None, planned=None, felt=None, set_piece=False, seen=None, one_touch=False, *args, **kwargs):
            size = len(self.decisions)
            action = inner(holder, players, goal, keeper, mode, planned, felt, set_piece, seen, one_touch, *args, **kwargs)
            if one_touch:  # le relais du `L100b` n'écarte les choix en une touche que passés par nom
                del self.decisions[size:]
            self.header = holder.name if kwargs.get("header") and action is not None and action.kind == "shot" else None
            if keeper is not None and not (kwargs.get("header") or one_touch or set_piece) and action.kind != "shot":
                opponents = [p for p in players if p.team != holder.team]
                shot = next((o for o in action.audit[3] if o.kind == "shot"), None)
                if shot is not None and shooting.one_on_one(holder, goal, opponents):
                    mates = [p for p in players if p.team == holder.team and p.name != holder.name]
                    true = replace(next(p for p in players if p.name == keeper.name), down_s=keeper.down_s)
                    keep = decision.rotation_keep_probability(holder, pressure(holder, opponents), shot.rotation_s)
                    worth = [decision.with_rotation(decision.shot_value(holder, mode, *two, goal), holder, mode, keep)
                             for two in c.sides(holder, goal, true, opponents, mates)]
                    self.refused += max(worth) - action.value >= OPEN
            return action
        return relay


def play(i: int, bare: bool = False) -> dict:
    clubs, probe = load_clubs(CLUBS_PATH, "Ligue 1"), Probe()
    names = ((gardien, "has_read_pass", probe.read), (gardien, "face_to_face", probe.face), (gardien, "state", probe.state),
             (gardien, "placement_error", probe.misplaced), (match, "draw_shot_error", probe.shot), (match, "_step_player", probe.player),
             (match, "choose_action", probe.choose), (match, "_execute", probe.execute))
    kept = [getattr(module, name) for module, name, _ in names]
    if not bare:
        for (module, name, relay), real in zip(names, kept):
            setattr(module, name, relay(real))
    try:
        random.seed(c.AUDIT_SEED + i)
        trace = match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=MINUTES)
    finally:
        for (module, name, _), real in zip(names, kept):
            setattr(module, name, real)
    played, worst = [e for e in trace.shots if e.origin != "penalty"], 0.0
    if not bare:
        assert [e.player for e in played] == [s["joueur"] for s in probe.all]
        worst = max([abs(e.quality - value(s["v"], s["p"])) for e, s in zip(played, probe.all) if NEW or not s["au sol"]], default=0.0)
    return {"graine": i, "empreinte": hashlib.sha256(repr(trace).encode()).hexdigest()[:16], "tirs": len(played), "buts": len(trace.goals),
            "issues": Counter(e.outcome for e in played), "écart de calcul": worst, "tous": probe.all, "refus": probe.refused, "passages": probe.flips,
            "tirs lus": [s["selon la note"] for s in probe.shots if s["face"]], "décisions": [d["tir"] for d in probe.decisions]}


def bare(i: int) -> str:
    return play(i, True)["empreinte"]


def uneven(r: dict) -> list[dict]:
    return [s for s in r["tous"] if abs(s["v"][0] - s["v"][1]) >= OPEN]


def good(s: dict, side) -> bool:
    return side is not None and s["v"][side] > s["v"][1 - side]


def read(before: list[dict], after: list[dict]) -> None:
    assert [r["graine"] for r in before] == [r["graine"] for r in after]
    n, rng = len(before), random.Random(1)
    samples = [[rng.randrange(n) for _ in range(n)] for _ in range(4000)]

    def ratio(items, f):
        """Moyenne de `f` sur les éléments `items(match)` ; sommes par match calculées une fois."""
        sums = {id(r): (sum(map(f, items(r))), len(items(r))) for r in before + after}
        return lambda rows: (sum(sums[id(r)][0] for r in rows) / d if (d := sum(sums[id(r)][1] for r in rows)) else math.nan)

    def per_match(f):
        values = {id(r): f(r) for r in before + after}
        return lambda rows: sum(values[id(r)] for r in rows) / len(rows)

    def bounds(values):
        v = sorted(x for x in values if not math.isnan(x)) or [math.nan]
        return v[int(0.025 * len(v))], v[max(0, int(0.975 * len(v)) - 1)]

    def show(label, f, verdict=None):
        """Avant, après, écart, intervalles à 95 % ; les deux matchs d'une graine tirés ensemble."""
        pairs = [(f([before[i] for i in ix]), f([after[i] for i in ix])) for ix in samples]
        x, y, ix, iy, d = f(before), f(after), bounds(p[0] for p in pairs), bounds(p[1] for p in pairs), bounds(p[1] - p[0] for p in pairs)
        print(f"  {label:<74}{x:7.3f} [{ix[0]:.3f} ; {ix[1]:.3f}] -> {y:7.3f} [{iy[0]:.3f} ; {iy[1]:.3f}] ; écart {y - x:+.3f} [{d[0]:+.3f} ; {d[1]:+.3f}]"
              + (f"  => {verdict(y, iy, d)}" if verdict else ""))

    def one(label, f, verdict=None):
        """Nouveau moteur seul."""
        y, iy = f(after), bounds(f([after[i] for i in ix]) for ix in samples)
        print(f"  {label:<74}{y:+7.4f} [{iy[0]:+.4f} ; {iy[1]:+.4f}]" + (f"  => {verdict(y, iy)}" if verdict else ""))

    held = lambda ok: "TENU" if ok else "MANQUÉ"  # noqa: E731
    shots, delta = (lambda r: r["tous"]), (lambda key: lambda s: s[key][1] - s[key][0])
    having = lambda key: lambda r: [s for s in r["tous"] if key in s]  # noqa: E731
    worst = [max(r["écart de calcul"] for r in rows) for rows in (before, after)]
    print(f"{n} matchs par moteur ; tirs {sum(r['tirs'] for r in before)} -> {sum(r['tirs'] for r in after)} ; à côtés inégaux {sum(len(uneven(r)) for r in before)} -> {sum(len(uneven(r)) for r in after)}")
    print("CRITÈRES D'ARRÊT")
    print(f"  3. chance selon la part prévue contre qualité inscrite par le moteur, plus grand écart : {worst[0]:.1e} et {worst[1]:.1e}  => {held(max(worst) < 1e-9)}")
    show("1. côtés inégaux : part visée du bon côté", ratio(uneven, lambda s: good(s, s["côté"])), lambda y, iy, d: held(iy[0] > 0.80))
    one("1. part visée moins part prévue par la loi, mêmes tirs", ratio(uneven, lambda s: good(s, s["côté"]) - (s["p"] if s["v"][0] > s["v"][1] else 1.0 - s["p"])), lambda y, iy: held(abs(y) <= 0.03))
    one("1. mêmes tirs, bon côté : Decisions 85 moins 60", ratio(lambda r: [s for s in uneven(r) if "bon côté selon Decisions" in s], delta("bon côté selon Decisions")), lambda y, iy: held(iy[0] > 0.0))
    show("2. ballons partis du côté nettement moins bon, par match", per_match(lambda r: sum(s["parti"] is not None and not good(s, s["parti"]) for s in uneven(r))), lambda y, iy, d: held(d[1] < 0.0))
    side, precision = ratio(having("Finishing par le côté"), delta("Finishing par le côté")), ratio(having("Finishing par le côté"), delta("Finishing par la précision"))
    one("4. Finishing 85 moins 60, chance de but par le côté", side)
    one("4. Finishing 85 moins 60, chance de but par la précision", precision)
    one("4.   côté moins précision", lambda rows: side(rows) - precision(rows), lambda y, iy: held(iy[1] < 0.0))
    kept = lambda y, iy, d: held(iy[0] > 0.0)  # noqa: E731
    show("4. One on Ones du gardien 60 moins 85, chance de but (face-à-face)", ratio(lambda r: r["tirs lus"], lambda t: t[0] - t[1]), kept)
    show("4. Positioning du gardien 60 moins 85, chance de but", ratio(having("Positioning"), lambda s: s["Positioning"][0] - s["Positioning"][1]), kept)
    show("5. passages d'un seul pas, par match", per_match(lambda r: r["passages"]), lambda y, iy, d: held(d[0] <= 0.0))
    print("GARDE (6) : bande max(5 % ; 1,96 SE appariée), hausse annoncée")
    for label, f in (("tirs par équipe", lambda r: r["tirs"] / 2.0), ("buts par match", lambda r: r["buts"])):
        gaps = [f(y) - f(x) for x, y in zip(before, after)]
        base, mean = sum(map(f, before)) / n, sum(gaps) / n
        se = math.sqrt(sum((g - mean) ** 2 for g in gaps) / (n - 1) / n) if n > 1 else math.nan
        band = max(0.05 * base, 1.96 * se)
        stop = "  ARRÊT : hausse entièrement au-dessus de + 1,0" if label.startswith("buts") and mean - 1.96 * se > 1.0 else ""
        print(f"  6. {label:<20} {base:.3f} -> {base + mean:.3f}, écart {mean:+.3f} [{mean - 1.96 * se:+.3f} ; {mean + 1.96 * se:+.3f}], bande {band:.3f}  => "
              f"{'ALERTE' if mean > band else 'baisse hors bande, rapportée' if mean < -band else 'dans la bande'}{stop}")
    print("TÉMOINS, sans verdict")
    saved = lambda r: sum(k for o, k in r["issues"].items() if o in SAVED)  # noqa: E731
    framed = {id(r): (saved(r), r["issues"].get("but", 0)) for r in before + after}
    show("part des cadrés arrêtés", lambda rows: sum(framed[id(r)][0] for r in rows) / max(1, sum(sum(framed[id(r)]) for r in rows)))
    show("buts par tir", lambda rows: sum(r["issues"].get("but", 0) for r in rows) / max(1, sum(r["tirs"] for r in rows)))
    show("tirs en face-à-face par match", per_match(lambda r: len(r["tirs lus"])))
    show("part des décisions en face-à-face qui sont un tir", ratio(lambda r: r["décisions"], float))
    show("décisions seul face au gardien, tir ignoré valant 0,15 de plus, par match", per_match(lambda r: r["refus"]))
    show("ballons partis du côté nettement moins bon, seul face au gardien", per_match(lambda r: sum(s["face"] and s["parti"] is not None and not good(s, s["parti"]) for s in uneven(r))))
    show("tirs à côtés inégaux par match", per_match(lambda r: len(uneven(r))))
    show("part de tirs hors de la surface", ratio(shots, lambda s: not s["surface"]))
    for name in sorted({o for r in before + after for o in r["issues"]}):
        show(f"issue « {name} », par match", per_match(lambda r, name=name: r["issues"].get(name, 0)))


if __name__ == "__main__":
    if sys.argv[1] == "lire":
        old, new = (json.load(open(path, encoding="utf-8")) for path in sys.argv[2:4])
        from scripts import porte
        here = porte.engine_fingerprint(".")  # à lancer depuis le dossier du moteur d'après
        assert old["moteur"].startswith(BEFORE) and new["moteur"] == here != old["moteur"], (old["moteur"], new["moteur"], here)
        print(f"avant {old['moteur'][:16]}, après {new['moteur'][:16]} ; témoins sans sonde égaux : {old['neutres']} et {new['neutres']}")
        read(old["matchs"], new["matchs"])
        sys.exit()
    action, start, count, folder = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    seeds = range(start, start + count)
    if action == "jouer":
        from scripts import porte
        workers = int(sys.argv[sys.argv.index("--processus") + 1]) if "--processus" in sys.argv else os.cpu_count()
        first = FIRST if FIRST <= start < FIRST + COUNT else start  # témoins sans sonde : une seule fois, au début de la série
        with ProcessPoolExecutor(workers) as pool:
            played = [pool.submit(play, i) for i in seeds]
            alone = {i: pool.submit(bare, i) for i in seeds if i < first + BARE}
            for i, job in zip(seeds, played):
                row = job.result() | {"moteur": porte.engine_fingerprint(".")}
                if i in alone:
                    row["sans sonde"] = alone[i].result()
                with open(os.path.join(folder, f"{i}.json"), "w", encoding="utf-8") as f:
                    json.dump(row, f, ensure_ascii=False)
    else:
        rows = [json.load(open(os.path.join(folder, f"{i}.json"), encoding="utf-8")) for i in seeds]
        engines, twice = {r["moteur"] for r in rows}, [r for r in rows if "sans sonde" in r]
        assert [r["graine"] for r in rows] == list(seeds) and len(engines) == 1
        same = sum(r["empreinte"] == r["sans sonde"] for r in twice)
        assert same == len(twice) == min(BARE, count), f"sonde non neutre ou témoins manquants : {same} sur {len(twice)}"
        with open(sys.argv[5] + ".json", "w", encoding="utf-8") as f:
            json.dump({"moteur": engines.pop(), "neutres": same, "matchs": rows}, f, ensure_ascii=False)
