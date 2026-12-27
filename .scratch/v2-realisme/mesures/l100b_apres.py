"""Série avant/après du L100b (contrat du 27/12/2026, critères 1 à 6 et témoins T1 à T6). La même sonde joue l'ancien et le
nouveau moteur ; aucun tirage, aucune écriture dans le jeu. Reprend les relais de `l100b_sonde.py` (tirs, pente de Positioning,
épisodes) sans sa recherche de meilleure place, et ajoute :
- pas en face-à-face, gardien debout, à plus de 1,5 m AVANT le pas de sa place SANS erreur (`bisector_point` + `face_depth`, calcul
  identique sur les deux moteurs) : vitesse après le pas, et part de cette vitesse vers la place (critère 1, T3) ;
- tirs en face-à-face : chance de but (`shooting.physical_shot_chance`) avec One on Ones lu à 60 puis à 85, tout le reste égal
  (critère 4) ; contrôle : le profil recalculé avec la vraie note est celui du tir joué ; témoin : arrêts rejugés à 60 et à 85 ;
- états X-Y-X sur trois pas de suite entre placement et face-à-face, même porteur adverse, sans ballon mort (critère 5) ;
- décisions d'un porteur seul face au gardien (`match.choose_action`, hors tête et choix en une touche) : part de tirs, place lue contre vraie place (T1, T2) ;
- bascules pleine allure / petits pas pendant le face-à-face (T6) ; tirs et buts du match, penaltys exclus des tirs, comme le banc (critère 6).

  python l100b_apres.py jouer DEBUT N DOSSIER [--processus 4]     python l100b_apres.py reunir DEBUT N DOSSIER SORTIE
  python l100b_apres.py lire AVANT.json APRES.json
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
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from dataclasses import replace  # noqa: E402

import l100b_sonde as m1  # noqa: E402
from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from v2engine import gardien, match, shooting  # noqa: E402

FIRST, COUNT, BARE = 5600, 300, 8
MINUTES = float(os.environ.get("L100B_MINUTES", "90"))  # raccourci pour les seuls contrôles techniques
BEFORE = "3ef2a32aca0b7703"  # moteur d'avant (af7e5581)
FAR_M, NOTES, KEPT = 1.5, (60.0, 85.0), 0.15
BISECTOR = gardien.bisector_point
STATES = (gardien.PLACEMENT, gardien.FACE_A_FACE)
m1.best_place = lambda *args: (None, None)


def standing(note: float) -> float:
    """Portée debout en face-à-face pour One on Ones `note` (même loi que `shooting.keeper_profile`)."""
    low, high = shooting.KEEPER_STANDING_BOUNDS_M
    return min(high, max(low, shooting.KEEPER_STANDING_REACH_M + shooting.KEEPER_ONE_ON_ONE_M_PER_POINT * (note - shooting.KEEPER_REFERENCE_NOTE)))


def noted_chances(shooter, goal, keeper, opponents, mates) -> list[float]:
    """Chance de but contre le même gardien, sa note de One on Ones lue à chacune des `NOTES`."""
    others, out = [p for p in opponents if p.name != keeper.name], []
    for note in NOTES:
        k = replace(keeper, attributes={**(keeper.attributes or {}), "One on Ones": note})
        out.append(shooting.physical_shot_chance(shooter, goal, k, others + [k], mates))
    return out


def same_profile(played, again) -> bool:
    """Égalité à un arrondi près : le moteur et la sonde ne calculent pas l'instant par la même opération (temps au sol restant)."""
    return played is not None and again is not None and all(abs(a - b) < 1e-6 for a, b in zip(played, again))


def own_place(keeper, ball_at, line):
    return BISECTOR(keeper, ball_at, line, gardien.face_depth(ball_at.distance_to(gardien.own_goal(keeper.team))))


class Probe(m1.Probe):
    def __init__(self):
        super().__init__()
        self.steps, self.last, self.flips, self.switches, self.pace = [], {}, 0, 0, {}
        self.judged, self.call, self.decisions, self.lines, self.reach = [], None, [], {}, None
        self.down, self.profile = {}, None

    def player(self, real):
        def relay(player, ball, dt, minute, players=None, runs=None, intentions=None, situations=None, bloc=None, *args, **kwargs):
            if player.poste != "GK":
                return real(player, ball, dt, minute, players, runs, intentions, situations, bloc, *args, **kwargs)
            at, line = ball.position, bloc.lines.get(player.team) if bloc else None
            holder = next((p for p in players if p.name == ball.holder and p.team != player.team), None)
            dead, before = ball.restart is not None, player.position
            place = own_place(player, at, line)  # avant le pas : la place ne dépend pas de sa position
            moved = real(player, ball, dt, minute, players, runs, intentions, situations, bloc, *args, **kwargs)
            self.lines[player.team] = line
            intention, now = intentions[player.name], minute * 60.0
            state = intention.reason.split(" :", 1)[0]
            self.track(player.name, state if not dead and holder is not None and state in STATES else None, holder)
            face = state == gardien.FACE_A_FACE
            lying = now < ball.down_until_s.get(player.name, 0.0)
            full = intention.intensity >= 0.5 if face and not lying else None  # au sol, le moteur force l'allure : pas une bascule
            if full is not None and self.pace.get(player.name) is not None and self.pace[player.name] != full:
                self.switches += 1
            self.pace[player.name] = full
            gap = before.distance_to(place)
            if face and gap > FAR_M and not lying:
                way = (place - before).normalized()
                self.steps.append((round(moved.velocity.length(), 4), round(moved.velocity.x * way.x + moved.velocity.y * way.y, 4)))
            return moved
        return relay

    def track(self, name, state, holder) -> None:
        """Trois derniers pas (état, porteur) : X-Y-X avec le même porteur compte un passage d'un seul pas."""
        past = self.last.setdefault(name, [])
        past.append((state, holder.name if holder is not None else None))
        del past[:-3]
        if len(past) == 3 and all(s for s, _ in past) and len({h for _, h in past}) == 1:
            self.flips += past[0][0] == past[2][0] != past[1][0]

    def choose(self, real):
        def relay(holder, players, goal, keeper, *args, **kwargs):
            action = real(holder, players, goal, keeper, *args, **kwargs)
            if keeper is not None and not kwargs.get("header") and not kwargs.get("one_touch") and shooting.one_on_one(holder, goal, [p for p in players if p.team != holder.team]):
                true = next(p for p in players if p.name == keeper.name)
                self.decisions.append({"tir": action.kind == "shot", "écart lu": round(keeper.position.distance_to(true.position), 3),
                                       "loin": true.position.distance_to(own_place(true, holder.position, self.lines.get(true.team))) > FAR_M})
            return action
        return relay

    def on_shot(self, shooter, goal, opponents, keeper) -> None:
        size = len(self.shots)
        super().on_shot(shooter, goal, opponents, keeper)
        if len(self.shots) > size and self.face_shot:
            depth, grounded = abs(keeper.position.x - goal.x), gardien.on_the_ground(keeper, self.down, self.now)
            mates = [p for p in self.players if p.team == shooter.team and p.name != shooter.name]
            self.profile = shooting.keeper_profile(grounded, True)
            self.shots[-1]["selon la note"] = noted_chances(shooter, goal, grounded, opponents, mates)
            self.shots[-1] |= {"instant": round(self.now, 2), "tireur": shooter.name, "dépassé": depth >= shooter.position.distance_to(goal) - 1.0,
                               "au sol": self.now < self.down.get(keeper.name, 0.0)}

    def read(self, real):
        inner = super().read(real)

        def relay(player, ball, now_s):
            self.down = ball.down_until_s
            return inner(player, ball, now_s)
        return relay

    def reached(self, real):
        def relay(elapsed, toward=0.0, reaction=shooting.KEEPER_REACTION_S, stand=shooting.KEEPER_STANDING_REACH_M, dive=shooting.KEEPER_DIVE_MPS):
            self.reach = (elapsed, toward, reaction, stand, dive)
            return real(elapsed, toward, reaction, stand, dive)
        return relay

    def judge(self, real):
        def relay(ball, flight, start, end, dt, players, now_s, shots):
            waiting, self.reach = flight.keeper_at_m is not None, None
            same = not self.face_shot or same_profile(flight.keeper_profile, self.profile)
            saved = real(ball, flight, start, end, dt, players, now_s, shots)
            if waiting and flight.keeper_at_m is None and self.face_shot:
                if self.reach is None:  # au-dessus de ses mains : aucun gardien ne l'arrête
                    self.judged.append({"arrêt": saved, "rejeu": False, "notes": [False, False], "profil": same})
                else:
                    gap, (elapsed, toward, reaction, stand, dive) = shots[flight.rank].keeper_gap_m, self.reach
                    again = [gap <= shooting.keeper_reach_m(elapsed, toward, reaction, s, dive) for s in (stand, *map(standing, NOTES))]
                    self.judged.append({"arrêt": saved, "rejeu": again[0], "notes": again[1:], "profil": same})
            return saved
        return relay


def play(i: int, bare: bool = False) -> dict:
    clubs, probe = load_clubs(CLUBS_PATH, "Ligue 1"), Probe()
    names = ((gardien, "has_read_pass", probe.read), (gardien, "face_to_face", probe.face), (gardien, "state", probe.state),
             (match, "draw_shot_error", probe.shot), (match, "_step_player", probe.player), (match, "choose_action", probe.choose),
             (match, "keeper_reach_m", probe.reached), (match, "_keeper_reaches", probe.judge))
    kept = [getattr(module, name) for module, name, _ in names]
    if not bare:
        for (module, name, relay), real in zip(names, kept):
            setattr(module, name, relay(real))
    try:
        random.seed(m1.AUDIT_SEED + i)
        trace = match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=MINUTES)
    finally:
        for (module, name, _), real in zip(names, kept):
            setattr(module, name, real)
    for name in list(probe.open):
        probe.close(name)
    for s in probe.shots:  # issue du tir : même tireur, même instant
        if s["face"]:
            same = [e for e in trace.shots if e.player == s["tireur"] and abs(e.minute * 60.0 - s["instant"]) < 0.06]
            s["issue"] = same[0].outcome if len(same) == 1 else None
    return {"graine": i, "empreinte": hashlib.sha256(repr(trace).encode()).hexdigest()[:16], "tirs": sum(e.origin != "penalty" for e in trace.shots), "buts": len(trace.goals),
            "épisodes": len(probe.episodes), "pas": probe.steps, "tirs lus": [s for s in probe.shots if s["face"]], "jugés": probe.judged,
            "passages": probe.flips, "bascules": probe.switches, "décisions": probe.decisions}


def bare(i: int) -> str:
    return play(i, True)["empreinte"]


def ratio(items, value):
    """Moyenne de `value` sur les éléments `items(match)`, tous matchs du tirage confondus."""
    return lambda rows: (sum(value(x) for r in rows for x in items(r)) / n if (n := sum(len(items(r)) for r in rows)) else math.nan)


def per_match(value):
    return lambda rows: sum(value(r) for r in rows) / len(rows)


def positioning(rows) -> float:
    return m1.slope([(s["erreur de côté"], s["de côté"]) for r in rows for s in r["tirs lus"] if s["erreur de côté"] is not None])


def one_on_ones(rows) -> float:
    """E : chance de but contre un gardien à 60 moins contre le même à 85, moyenne sur tous les tirs en face-à-face."""
    gaps = [s["selon la note"][0] - s["selon la note"][1] for r in rows for s in r["tirs lus"]]
    return sum(gaps) / len(gaps) if gaps else math.nan


def read(before: list[dict], after: list[dict]) -> None:
    assert [r["graine"] for r in before] == [r["graine"] for r in after]
    n, rng = len(before), random.Random(1)
    samples = [[rng.randrange(n) for _ in range(n)] for _ in range(4000)]

    def bounds(values):
        v = sorted(x for x in values if not math.isnan(x)) or [math.nan]
        return v[int(0.025 * len(v))], v[max(0, int(0.975 * len(v)) - 1)]

    def show(label, value, verdict=None):
        """Avant, après, écart (après moins avant), intervalles à 95 % ; les deux matchs d'une graine tirés ensemble."""
        pairs = [(value([before[i] for i in ix]), value([after[i] for i in ix])) for ix in samples]
        a, b = value(before), value(after)
        ia, ib, id_ = bounds(p[0] for p in pairs), bounds(p[1] for p in pairs), bounds(p[1] - p[0] for p in pairs)
        print(f"  {label:<72}{a:7.3f} [{ia[0]:.3f} ; {ia[1]:.3f}] -> {b:7.3f} [{ib[0]:.3f} ; {ib[1]:.3f}] ; écart {b - a:+.3f} "
              f"[{id_[0]:+.3f} ; {id_[1]:+.3f}]" + (f"  => {verdict(a, b, ia, ib, id_)}" if verdict else ""))

    held = lambda ok: "TENU" if ok else "MANQUÉ"  # noqa: E731
    shots, steps, choices = (lambda r: r["tirs lus"]), (lambda r: r["pas"]), (lambda r: r["décisions"])
    past = lambda r: [s for s in r["tirs lus"] if s["dépassé"]]  # noqa: E731
    print(f"{n} matchs par moteur ; tirs en face-à-face {sum(len(shots(r)) for r in before)} -> {sum(len(shots(r)) for r in after)} ; "
          f"pas lus {sum(len(steps(r)) for r in before)} -> {sum(len(steps(r)) for r in after)}")
    print("CRITÈRES D'ARRÊT")
    show("1. vitesse du gardien loin de sa place (m/s)", ratio(steps, lambda s: s[0]), lambda a, b, ia, ib, d: held(d[0] > 0.0))
    show("2. gardien arrêté au tir (part)", ratio(shots, lambda s: s["vitesse"] < gardien.FACE_STOPPED_MPS), lambda a, b, ia, ib, d: held(ib[0] > 0.5))
    show("   dont hors gardiens au sol", ratio(lambda r: [s for s in shots(r) if not s["au sol"]], lambda s: s["vitesse"] < gardien.FACE_STOPPED_MPS))
    show("3. pente de Positioning", positioning, lambda a, b, ia, ib, d: held(d[1] >= 0.0))
    wrong = [sum(j["arrêt"] != j["rejeu"] or not j["profil"] for r in rows for j in r["jugés"]) for rows in (before, after)]
    print(f"   One on Ones, contrôle : arrêts ou profils non retrouvés {wrong[0]} et {wrong[1]} sur {sum(len(r['jugés']) for r in before)} et {sum(len(r['jugés']) for r in after)} tirs jugés")
    show("4. E, chance de but en plus contre un gardien à 60 au lieu de 85", one_on_ones)
    change = lambda ix: one_on_ones([after[i] for i in ix]) / one_on_ones([before[i] for i in ix]) - 1.0  # noqa: E731
    low, high = bounds(map(change, samples))
    verdict = "SONDE REFUSÉE" if any(wrong) else "TENU" if low > -KEPT else "MANQUÉ" if high < -KEPT else "À CHEVAL, PROPRIÉTAIRE"
    print(f"  4. R, E après / E avant - 1 : {change(range(n)):+.3f} [{low:+.3f} ; {high:+.3f}], seuil {-KEPT:+.2f}  => {verdict}")
    show("5. passages d'un seul pas, par match", per_match(lambda r: r["passages"]), lambda a, b, ia, ib, d: held(d[0] <= 0.0))
    print("GARDE (6) : bande max(5 % ; 1,96 SE appariée), hausse seule")
    for label, value in (("tirs par équipe", lambda r: r["tirs"] / 2.0), ("buts par match", lambda r: r["buts"])):
        gaps = [value(b) - value(a) for a, b in zip(before, after)]
        base, mean = sum(map(value, before)) / n, sum(gaps) / n
        band = max(0.05 * base, 1.96 * math.sqrt(sum((g - mean) ** 2 for g in gaps) / (n - 1) / n)) if n > 1 else math.nan
        print(f"  6. {label:<20} {base:.3f} -> {base + mean:.3f}, écart {mean:+.3f}, bande {band:.3f}  => "
              f"{'ALERTE' if mean > band else 'baisse hors bande, rapportée' if mean < -band else 'dans la bande'}")
    print("TÉMOINS, sans verdict")
    show("T1 tirs en face-à-face par match", per_match(lambda r: len(shots(r))))
    show("base : tireur au but (m) [14,4 ± 0,7]", ratio(shots, lambda s: s["distance"]))
    show("base : gardien à sa ligne au tir (m) [5,4 ± 0,6]", ratio(shots, lambda s: s["profondeur"]))
    show("T1 part des décisions en face-à-face qui sont un tir", ratio(choices, lambda d: d["tir"]))
    show("T2 écart entre place lue et vraie place (m)", ratio(choices, lambda d: d["écart lu"]))
    show("T2 décisions, gardien à plus de 1,5 m de sa place (part)", ratio(choices, lambda d: d["loin"]))
    show("T3 vitesse vers sa place (m/s)", ratio(steps, lambda s: s[1]))
    show("T4 écart à la profondeur visée au tir (m)", ratio(shots, lambda s: abs(s["profondeur"] - s["visée"])))
    show("T5 tirs avec gardien dépassé, par match", per_match(lambda r: len(past(r))))
    for name in sorted({s["issue"] or "issue non retrouvée" for rows in (before, after) for r in rows for s in shots(r)}):
        show(f"T5 {name}, gardien dépassé, par match", per_match(lambda r, name=name: sum((s["issue"] or "issue non retrouvée") == name for s in past(r))))
        show(f"   {name}, tous tirs en face-à-face, par match", per_match(lambda r, name=name: sum((s["issue"] or "issue non retrouvée") == name for s in shots(r))))
    show("T6 bascules d'allure par épisode", lambda rows: sum(r["bascules"] for r in rows) / max(1, sum(r["épisodes"] for r in rows)))
    show("épisodes de face-à-face par match", per_match(lambda r: r["épisodes"]))
    show("chance de but au tir, à la vraie place", ratio(shots, lambda s: s["chance"]))
    for k, note in enumerate(NOTES):
        show(f"One on Ones {note:.0f}, part arrêtée des tirs jugés", ratio(lambda r: r["jugés"], lambda j, k=k: j["notes"][k]))
    show("part arrêtée des tirs jugés en face-à-face", ratio(lambda r: r["jugés"], lambda j: j["arrêt"]))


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
