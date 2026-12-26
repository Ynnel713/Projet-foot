"""Sonde avant/après du L201, même fichier pour les deux moteurs (lancée depuis le dossier du moteur), aucun tirage consommé.

Sortie : premier instant d'une possession où le ballon tenu, non borné, est hors du terrain (définitions de `l201_sorties.py`).
Ancien moteur : relais de `clamp_to_pitch` ; nouveau : ligne rendue par `_place_at_foot`. Ballon touché d'abord par un
adversaire dans le même pas (`_touch_intercepted`) : pas une sortie. Suite : sortie après une autre, sans arrêt entre les deux.
- temps exposé : jeu en cours, aucune sortie encore dans l'action ; les taux sont rapportés à 90 min de ce temps.
- K1 : le point non borné reste dehors 0,5 s de suite ou plus, le ballon encore tenu, hors joueur presque arrêté (déplacement réel).
- K2 (nouveau moteur) : reprise et équipe attendues, recalculées ici depuis le point et l'équipe du porteur.
- K3 A : entrées dans le but en conduite, « choisie » si son dernier choix de conduite était une entrée (`goal_entry`, perçue).
- K3 B : au premier choix d'entrer d'une possession où un tir était possible : marque-t-il avant de perdre le ballon ou
  l'arrêt, moins la chance de but réelle du tir abandonné (`shot_outcome_shares`).
- K3 C : part des entrées en conduite où le ballon est passé, dans la possession, à `KEEPER_STANDING_REACH_M` ou moins du
  gardien adverse debout, sans qu'il tente un tacle (seul geste qu'il ait sur un porteur, `ball.engaged`).
- ballon libre entre les poteaux et sous la barre (tir contré, le plus souvent), jugé corner ou sortie de but (`_ball_out`) ;
  hauteur lue au début du pas, ballon claqué par le gardien exclu : compté à part, défaut ancien.

  python l201_avant_apres.py DEBUT N SORTIE.json [--processus 18]
  python l201_avant_apres.py --comparer AVANT.json[,AVANT2.json] APRES.json[,APRES2.json] --graines DEBUT N
  python l201_avant_apres.py --neutre DEBUT N --contre SORTIE.json [--processus 9]
"""
import hashlib
import json
import math
import os
import random
import statistics
import sys

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src")]
import scripts.processus  # noqa: E402,F401
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from v2engine import conduite, decision, match, shooting  # noqa: E402
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M  # noqa: E402

SEED, TICK_S, EDGE_M, STUCK_S = 20260923, match.TICK_SECONDS, 0.1, 0.5
NEW = hasattr(decision, "goal_entry")
OTHER = {"home": "away", "away": "home"}
GOAL_X = {"home": PITCH_LENGTH_M, "away": 0.0}


def where(team, line, spot):
    if line == "touche":
        return "touche"
    own = (team == "home") == (spot.x < 1.0)
    if abs(spot.y - match.GOAL_CENTER_Y) < match.GOAL_WIDTH_M / 2.0:
        return "but contre son camp" if own else "but"
    return "ligne de but (la sienne)" if own else "ligne de but"


EXPECTED = {"touche": ("touche", 1), "but": ("engagement", 1), "but contre son camp": ("engagement", 0),
            "ligne de but": ("sortie de but", 1), "ligne de but (la sienne)": ("corner", 1)}  # 1 : à l'adversaire du porteur


class Probe:
    def __init__(self) -> None:
        self.names = ["clamp_to_pitch", "_place_at_foot", "_touch_intercepted", "choose_action", "_ball_out"]
        self.real = {n: getattr(match, n) for n in self.names}
        self.shares, self.entry = decision.shot_outcome_shares, getattr(decision, "goal_entry", None)
        self.raw, self.on, self.rows, self.stuck, self.choices = [], False, [], [], []
        self.holder, self.out, self.new, self.run = None, None, None, 0
        self.places, self.action, self.exposed, self.live = {}, False, 0, 0
        self.seen, self.chances, self.entering, self.open = [], [], None, None
        self.near, self.gesture, self.free_in = False, False, 0
        self.k2 = {"justes": 0, "faux": [], "avantage": 0}
        self.dead = set()  # pas de jeu qui suivent une sortie sans arrêt : le nouveau moteur les aurait arrêtés

    def install(self):
        for name, relay in zip(self.names, (self.clamped, self.placed, self.intercepted, self.chosen, self.ball_out)):
            setattr(match, name, relay)
        decision.shot_outcome_shares = self.shared
        if NEW:
            decision.goal_entry = self.entered

    def remove(self):
        for name in self.names:
            setattr(match, name, self.real[name])
        decision.shot_outcome_shares = self.shares
        if NEW:
            decision.goal_entry = self.entry

    def clamped(self, point):
        if self.on:
            self.raw.append(point)
        return self.real["clamp_to_pitch"](point)

    def ball_out(self, ball, line, point, *args, **kwargs):
        if self.new is None and line == "but" and abs(point.y - match.GOAL_CENTER_Y) < match.GOAL_WIDTH_M / 2.0 \
                and ball.z < match.GOAL_HEIGHT_M and ball.log.events[-1].detail != "claqué":
            self.free_in += 1
        return self.real["_ball_out"](ball, line, point, *args, **kwargs)

    def shared(self, shooter, *args, **kwargs):
        got = self.shares(shooter, *args, **kwargs)
        self.chances.append((shooter.name, got[0]))
        return got

    def entered(self, *args, **kwargs):
        got = self.entry(*args, **kwargs)
        self.seen.append(None if got is None else got[0])
        return got

    def chosen(self, holder, *args, **kwargs):
        self.seen, self.chances = [], []
        action = self.real["choose_action"](holder, *args, **kwargs)
        if action is None or action.kind != "dribble":
            self.entering = None
            return action
        # ses cinq dernières conduites évaluées sont celles qu'il perçoit
        self.entering = holder.name if any(p is not None and p == action.point for p in self.seen[-5:]) else None
        if self.entering and self.open is None:
            chance = next((c for name, c in self.chances if name == holder.name), None)
            shot = any(o.kind == "shot" for o in (action.audit[3] if len(action.audit) > 3 else ()))
            self.open = {"joueur": holder.name, "equipe": holder.team, "tir": shot, "chance": chance if shot else None,
                         "distance": round(holder.position.distance_to(match.OPPONENT_GOAL[holder.team]), 1), "marque": False}
            self.choices.append(self.open)
        return action

    def intercepted(self, ball, holder, *args, **kwargs):
        taker = self.real["_touch_intercepted"](ball, holder, *args, **kwargs)
        if taker is not None and self.new is not None:  # l'adversaire d'abord : pas une sortie
            self.rows.pop()
            self.new, self.out = None, None
        return taker

    def placed(self, ball, holder, now_s):
        before, touch = ball.position, ball.touch
        turning = ball.pending is not None and ball.pending[0] == holder.name
        controlling, self.raw, self.on = bool(ball.receiving), [], True
        blocked = holder.in_hands or (ball.set_piece is not None and ball.set_piece.taker == holder.name)
        try:
            out = self.real["_place_at_foot"](ball, holder, now_s)
        finally:
            self.on = False
        if self.holder != holder.name:
            self.holder, self.out, self.run, self.near, self.gesture = holder.name, None, 0, False, False
        if out is None and not blocked:
            clamp = self.real["clamp_to_pitch"]
            point = next((p for p in reversed(self.raw) if clamp(p) == ball.position), None)
            crossing = None if point is None else match.exit_point(before, point)
        else:
            crossing = out
        moved = (holder.position - self.places.get(holder.name, holder.position)) * (1.0 / TICK_S)
        rolling = touch is not None and touch.carrier == holder.name and not (controlling or turning) and (
            NEW or ball.touch is touch)
        still = not rolling and moved.length() < conduite._HEADING_MPS
        self.run = self.run + 1 if crossing is not None and not still else 0
        if self.run == round(STUCK_S / TICK_S):
            self.stuck.append({"s": round(now_s, 1), "joueur": holder.name})
        if crossing is None or (NEW and out is None):  # nouveau moteur : ballon gardé en jeu, pas une sortie
            return out
        line, spot = crossing
        if self.out is not None:
            return out
        aim = ball.dribble[1] if ball.dribble is not None and ball.dribble[0] == holder.name else None
        self.out = self.new = {
            "s": round(now_s, 1), "joueur": holder.name, "equipe": holder.team, "poste": holder.poste,
            "ligne": where(holder.team, line, spot), "facon": "contrôle" if controlling else "rotation" if turning else "conduite",
            "choisi": self.entering == holder.name, "suite": self.action, "gardien_passif": self.near and not self.gesture, "mains": bool(blocked), "pose": still,
            "x": round(spot.x, 1), "y": round(spot.y, 1),
            "vise_dehors": aim is not None and not (EDGE_M <= aim.x <= PITCH_LENGTH_M - EDGE_M and EDGE_M <= aim.y <= PITCH_WIDTH_M - EDGE_M)}
        self.rows.append(self.out)
        return out

    def tick(self, now_s, players, ball, scoring_team) -> None:
        if self.new is not None:
            self.action = True
            if NEW:
                kind, other = EXPECTED[self.new["ligne"]]
                team = OTHER[self.new["equipe"]] if other else self.new["equipe"]
                scored = {"but": self.new["equipe"], "but contre son camp": OTHER[self.new["equipe"]]}.get(self.new["ligne"])
                got = (None, None) if ball.restart is None else (ball.restart.kind, ball.restart.team)
                if got == (kind, team) and scoring_team == scored:
                    self.k2["justes"] += 1
                elif got[0] in ("coup franc", "penalty") and got[1] == self.new["equipe"] and scoring_team is None:
                    self.k2["avantage"] += 1
                else:
                    self.k2["faux"].append([self.new["s"], self.new["ligne"], *got, scoring_team])
            self.new = None
        if self.open is not None:
            if scoring_team is not None:
                self.open["marque"] = scoring_team == self.open["equipe"]
            if scoring_team is not None or ball.restart is not None or (ball.holder is not None and ball.holder != self.open["joueur"]):
                self.open = None
        if ball.restart is not None:
            self.action = False
        else:
            self.live += 1
            if self.action:
                self.dead.add(round(now_s / TICK_S))
            self.exposed += not self.action
        if ball.holder != self.holder:
            self.holder, self.out, self.run = None, None, 0
        else:
            holder = next((p for p in players if p.name == ball.holder), None)
            keeper = None if holder is None else next((p for p in players if p.team != holder.team and p.poste == "GK"), None)
            if keeper is not None:
                self.gesture |= keeper.name in ball.engaged
                self.near |= keeper.position.distance_to(ball.position) <= shooting.KEEPER_STANDING_REACH_M \
                    and ball.down_until_s.get(keeper.name, 0.0) <= now_s
        self.places = {p.name: p.position for p in players}


def play(i: int, bare: bool = False) -> dict:
    clubs, probe = load_clubs(CLUBS_PATH, "Ligue 1"), Probe()
    if not bare:
        probe.install()
    try:
        random.seed(SEED + i)
        trace = match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=90.0,
                                     **({} if bare else {"observer": probe.tick}))
    finally:
        probe.remove()
    kinds = {}
    for e in trace.restarts:
        kinds[e.kind] = kinds.get(e.kind, 0) + 1
    near = [s for s in trace.shots if math.hypot(GOAL_X[s.team] - s.x, PITCH_WIDTH_M / 2.0 - s.y) <= 16.0]
    after = lambda minute: {round(minute * 60.0 / TICK_S), round(minute * 60.0 / TICK_S) - 1} & probe.dead
    carried = sum(e.kind == "but" and e.detail == "balle au pied" for e in trace.events)
    return {"graine": i, "moteur": os.getcwd(), "nouveau": NEW, "empreinte": hashlib.sha256(repr(trace).encode()).hexdigest()[:16],
            "sorties": probe.rows, "bloques": probe.stuck, "choix": probe.choices, "k2": probe.k2,
            "expose_min": probe.exposed * TICK_S / 60.0, "jeu_min": probe.live * TICK_S / 60.0,
            "buts": trace.home_goals + trace.away_goals, "buts_pied": carried, "libre_poteaux": probe.free_in, "tirs": len(trace.shots), "tirs_16": len(near),
            "tirs_16_apres": sum(bool(after(s.minute)) for s in near), "tirs_apres": sum(bool(after(s.minute)) for s in trace.shots),
            "buts_apres": sum(bool(after(e.minute)) for e in trace.events if e.kind == "but"),
            "pertes": sum(e.kind == "perte" for e in trace.events), "remises": kinds}


def bare(i: int) -> str:
    return play(i, True)["empreinte"]


def close_verdict(five: tuple[float, float], rate: tuple[float, float]) -> str:
    """K5 (règle écrite avant la seconde série) : écart et bande par match, puis du taux par 90 min exposées."""
    if abs(five[0]) <= five[1]:
        return "tenu, taux en baisse ; cité au propriétaire" if rate[0] < -rate[1] else "tenu"
    if five[0] > 0:
        return "hausse, à expliquer ; propriétaire"
    return ("baisse compatible" if rate[0] >= -(rate[1] + 0.78) else "baisse non expliquée") + " ; propriétaire"


def compare(before: list[dict], after: list[dict], start: int, count: int) -> None:
    for side in (before, after):  # toutes les graines annoncées, une fois chacune, un seul moteur
        assert sorted(r["graine"] for r in side) == list(range(start, start + count)), "graines manquantes ou en double"
        assert len({r["moteur"] for r in side}) == 1
    after = {r["graine"]: r for r in after}
    pairs = [(r, after[r["graine"]]) for r in before]
    assert not pairs[0][0]["nouveau"] and pairs[0][1]["nouveau"], "ordre : ancien moteur puis nouveau"
    n, rng = len(pairs), random.Random(1)
    samples = [[rng.randrange(n) for _ in range(n)] for _ in range(4000)]
    print(f"{n} matchs appariés ; {pairs[0][0]['moteur']} -> {pairs[0][1]['moteur']}")

    def line(label, num, den=None, scale=1.0, rule="", allowed=0.0):
        a = [[num(r) for r in side] for side in zip(*pairs)]
        d = [[1.0 if den is None else den(r) for r in side] for side in zip(*pairs)]

        def value(side, idx):
            total = sum(d[side][i] for i in idx)
            return scale * sum(a[side][i] for i in idx) / total if total else math.nan
        old, new = value(0, range(n)), value(1, range(n))
        boots = sorted(v for v in (value(1, s) - value(0, s) for s in samples) if not math.isnan(v))
        low, high = boots[int(0.025 * len(boots))], boots[int(0.975 * len(boots)) - 1]
        band = max(0.05 * abs(old), 1.96 * statistics.stdev(boots))  # DEC-155, erreur type de la différence appariée
        fall = "tenue" if new - old >= -band else "baisse attendue, compatible" if new - old >= -band - allowed else "baisse non expliquée"
        note = {"": "", "baisse par construction": "garde cassée" if new - old > band else "au-dessus de l'attendu" if new > old else fall,
                "baisse": "tenu" if high < 0 else "manqué", "bande haute": "au-delà de la bande" if new - old > band else "tenue",
                "bande": "hors bande" if abs(new - old) > band else "tenue"}[rule]
        print(f"  {label:<62} {old:7.2f} -> {new:7.2f} ; écart {new - old:+.2f} [{low:+.2f} ; {high:+.2f}] ; bande {band:.2f} {note}")
        return new - old, band

    def level(num, den):  # niveau du nouveau moteur seul, pour K3 C
        got = sorted(100.0 * sum(num(pairs[i][1]) for i in s) / d for s in samples if (d := sum(den(pairs[i][1]) for i in s)))
        print(f"       nouveau moteur seul : [{got[int(0.025 * len(got))]:.1f} ; {got[int(0.975 * len(got)) - 1]:.1f}], seuil 50")

    def many(test=lambda s: True):
        return lambda r: sum(bool(test(s)) and not s["suite"] for s in r["sorties"])
    out = ("ligne de but", "ligne de but (la sienne)", "touche")
    exposed = lambda r: r["expose_min"]  # noqa: E731
    carry = lambda s: s["ligne"] == "but" and s["facon"] == "conduite"  # noqa: E731
    blind = lambda s: s["vise_dehors"] and s["ligne"] in out  # noqa: E731
    line("K1, resté dehors 0,5 s ou plus (par match)", lambda r: len(r["bloques"]))
    good, bad, adv = (sum(f(r[1]["k2"]) for r in pairs) for f in (lambda k: k["justes"], lambda k: len(k["faux"]), lambda k: k["avantage"]))
    hands = sum(s["mains"] for r in pairs for s in r[1]["sorties"])
    print(f"  K2, reprises justes {good}, fausses {bad}, retour à la faute {adv} ; mains du gardien ou coup franc {hands}")
    print("  taux par 90 min de jeu exposé (aucune sortie encore dans l'action)")
    line("K3 A, entrées dans le but en conduite", many(carry), exposed, 90.0, "bande haute")
    line("     dont choisies", many(lambda s: carry(s) and s["choisi"]), exposed, 90.0)
    line("     dont non choisies", many(lambda s: carry(s) and not s["choisi"]), exposed, 90.0)
    line("     entrées en contrôle ou rotation", many(lambda s: s["ligne"] == "but" and s["facon"] != "conduite"), exposed, 90.0)
    line("K3 C, entrées en conduite, gardien passif à portée (%)", many(lambda s: carry(s) and s["gardien_passif"]), many(carry), 100.0)
    level(many(lambda s: carry(s) and s["gardien_passif"]), many(carry))
    for name, picked in (("choisies", True), ("non choisies", False)):
        group = [s for r in pairs for s in r[1]["sorties"] if carry(s) and not s["suite"] and s["choisi"] == picked]
        print(f"       nouveau moteur, {name} : {sum(s['gardien_passif'] for s in group)} sur {len(group)}")
    line("K4a, sorties visées dehors, hors du but", many(blind), exposed, 90.0, "baisse")
    line("K4b, sorties hors du but", many(lambda s: s["ligne"] in out), exposed, 90.0, "bande haute")
    chosen = [[c for c in r[1]["choix"] if c["tir"] and c["chance"] is not None] for r in pairs]
    cases = [c for g in chosen for c in g]
    if cases:
        gain = lambda idx: [c["marque"] - c["chance"] for i in idx for c in chosen[i]]  # noqa: E731
        boots = sorted(statistics.mean(g) for g in map(gain, samples) if g)
        print(f"  K3 B, {len(cases)} choix d'entrer avec tir possible (sur {sum(len(r[1]['choix']) for r in pairs)}) : marqués "
              f"{100 * statistics.mean(c['marque'] for c in cases):.1f} %, tir abandonné {100 * statistics.mean(c['chance'] for c in cases):.1f} %, "
              f"écart {100 * statistics.mean(gain(range(n))):+.1f} points, tirs abandonnés sans aucune chance {sum(c['chance'] < 0.005 for c in cases)} [{100 * boots[int(0.025 * len(boots))]:+.1f} ; {100 * boots[int(0.975 * len(boots)) - 1]:+.1f}]")
    print("  par match")
    five = line("K5, tirs à 16 m ou moins", lambda r: r["tirs_16"], rule="bande")
    close = line("     taux par 90 min exposées, hors tirs d'après une sortie : 16 m ou moins",
                 lambda r: r["tirs_16"] - r.get("tirs_16_apres", 0), exposed, 90.0)
    counted = all("tirs_16_apres" in x for r in pairs for x in r)  # relevés d'avant le comptage : taux sans objet
    print(f"     K5 : {close_verdict(five, close) if counted else 'tirs après une sortie non relevés, taux sans objet'} ; "
          f"choix d'entrer avec tir possible, par match : {sum(c['tir'] for r in pairs for c in r[1]['choix']) / n:.2f} (tolérance bâtie sur 0,67)")
    line("     taux par 90 min exposées, hors tirs d'après une sortie : tous les tirs", lambda r: r["tirs"] - r.get("tirs_apres", 0), exposed, 90.0)
    line("     buts d'après une sortie", lambda r: r.get("buts_apres", 0))
    line("tirs", lambda r: r["tirs"], rule="bande")
    line("buts", lambda r: r["buts"])
    line("buts entrés balle au pied", lambda r: r["buts_pied"])
    line("autres buts", lambda r: r["buts"] - r["buts_pied"], rule="baisse par construction", allowed=0.63)
    line("autres buts par tir (%), D-83", lambda r: r["buts"] - r["buts_pied"], lambda r: r["tirs"], 100.0, "baisse par construction", 1.9)
    print(f"       chance de but des tirs abandonnés pour entrer, par match : {sum(c['chance'] for c in cases) / n:.2f}")
    line("buts par tir (%), entrées comptées comme des tirs", lambda r: r["buts"], lambda r: r["tirs"] + r["buts_pied"], 100.0)
    line("gardien qui entre dans son but balle au pied", many(lambda s: s["poste"] == "GK" and s["ligne"] == "but contre son camp"))
    line("autres buts contre son camp balle au pied", many(lambda s: s["poste"] != "GK" and s["ligne"] == "but contre son camp"))
    line("ballon libre entré entre les poteaux, pas compté but", lambda r: r["libre_poteaux"])
    line("pertes", lambda r: r["pertes"], rule="bande")
    line("sorties, premières de l'action", many())
    line("temps exposé (min)", exposed)
    line("temps de jeu (min)", lambda r: r["jeu_min"])
    for kind in sorted({k for p in pairs for r in p for k in r["remises"]}):
        line(f"remise en jeu : {kind}", lambda r: r["remises"].get(kind, 0))


if __name__ == "__main__":
    args = sys.argv[1:]
    workers = int(args[args.index("--processus") + 1]) if "--processus" in args else 1
    load = lambda p: json.load(open(p, encoding="utf-8"))  # noqa: E731
    if args[0] == "--comparer":
        k = args.index("--graines")
        both = [[r for path in arg.split(",") for r in load(path)] for arg in args[1:3]]
        compare(*both, int(args[k + 1]), int(args[k + 2]))
    elif args[0] == "--neutre":
        start, count = int(args[1]), int(args[2])
        known = {r["graine"]: r["empreinte"] for r in load(args[args.index("--contre") + 1])}
        with ProcessPoolExecutor(workers) as pool:
            got = list(pool.map(bare, range(start, start + count)))
        print(f"{os.getcwd()} : empreintes égales avec et sans sonde, {sum(known[start + k] == g for k, g in enumerate(got))} sur {count}")
    else:
        start, count, target = int(args[0]), int(args[1]), args[2]
        with ProcessPoolExecutor(workers) as pool:
            rows = list(pool.map(play, range(start, start + count)))
        json.dump(rows, open(target, "w", encoding="utf-8"), ensure_ascii=False)
        print(f"{count} matchs, moteur {os.getcwd()}, nouveau {NEW}")
