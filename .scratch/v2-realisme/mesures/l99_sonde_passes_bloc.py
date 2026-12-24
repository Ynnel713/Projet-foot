r"""Sonde du `L99` (étape 1, mesure seule ; protocole de Fred, niveau 1, DEC-203, écrit à la fiche avant la série).

Extension de `L139a-sonde.py` (instrument de la garde K1 : mêmes champs, même issue, `L38b-analyse.py controler` la lit
telle quelle). Ajouts, sans aucun tirage :
- décision (P, C) : enveloppe de `match.choose_action` ; pour une passe au sol choisie, chance de la passe sur les
  adversaires perçus passés en argument (p_vu) et sur les vrais (p_vrai_dec), valeurs réelle et perçue, groupes à la
  décision, et options de passe au sol évaluées (`Action.audit`) vers les autres coéquipiers (valeur réelle, perçue,
  groupe) ; coéquipiers de groupe 0 non vus (hors de `audit[0]`) ;
- lancement (M, E) : par adversaire à moins de 8 m de la ligne (ou éligible à la lecture), écart signé, chance de coupe,
  part coupe seule (keep_coupe), éligibilité à la lecture (amendement DEC-204 : condition de
  `anticipation.pass_readers` reproduite sans le tirage ; position, vitesse de pointe effective, distance au point de la
  ligne, avancée bornée, marge d'avance, chance de lecture selon Anticipation), lecteur ou non (enveloppe de
  `match.pass_readers`, tirage rendu tel quel) ; la loi DEC-188 de la série 1 est abandonnée ;
- issue : premier toucheur (nom, instant après le lancement), comme L139a.

Usage (PC, à la racine) :
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l99_sonde_passes_bloc.py 100 --processus 18 \
      --json .scratch\v2-realisme\mesures\L99-sonde2-100.json --empreintes .scratch\v2-realisme\mesures\L23c-sonde-100.json"""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
sys.path.insert(1, os.path.abspath(os.path.join(HERE, "..", "..", "..", "src")))

import scripts.processus  # noqa: E402,F401  (en premier : un seul fil de calcul numérique, L159)

import argparse  # noqa: E402
import inspect  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import random  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from dataclasses import replace  # noqa: E402

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import match, possession  # noqa: E402
from v2engine.anticipation import READING_LANE_M, read_pass_probability  # noqa: E402
from v2engine.condition import effective_rating  # noqa: E402
from v2engine.geometry import Vec2  # noqa: E402
from v2engine.movement import max_speed_mps  # noqa: E402

NEAR_LINE_M = 8.0  # adversaires gardés : à 8 m au plus de la ligne ou du receveur (L139a)
NEAR_PASSER_M = possession._NEAR_PASSER_M  # 3 m : en deçà, l'adversaire n'est pas compté sur la trajectoire (DEC-203)
BANDS_M = (2.0, 4.0)  # bande principale et sensibilité (DEC-203, C3)
DENSITY_M = 10.0  # strate de densité : défenseurs à moins de 10 m du passeur
FREE_MATE_M = 40.0  # coéquipiers non vus de groupe 0 rapportés jusqu'à 40 m (indicateur rapporté seulement)


def geometry(start: Vec2, end: Vec2, opponents) -> dict:
    """Comptage DEC-203 (C3) sur le segment `start` -> `end` : adversaires entre 3 m d'avancée et la longueur, à moins
    de 2 m (et 4 m) de la ligne ; côtés (porte / file) ; près du passeur et au-delà du receveur, rapportés."""
    sx, sy = start.x, start.y
    px, py = end.x - sx, end.y - sy
    d = math.hypot(px, py)
    out = {"g2": 0, "g4": 0, "s2": [], "s4": [], "pres": 0, "dela": 0}
    if d < 1e-9:
        return out
    dx, dy = px / d, py / d
    for o in opponents:
        ox, oy = o.position.x - sx, o.position.y - sy
        along = ox * dx + oy * dy
        signed = ox * dy - oy * dx
        gap = abs(signed)
        if along <= NEAR_PASSER_M:
            if along > 0.0 and gap < BANDS_M[0]:
                out["pres"] += 1
            continue
        if along >= d:
            if o.position.distance_to(end) < BANDS_M[0]:
                out["dela"] += 1
            continue
        side = 1 if signed > 0 else -1
        if gap < BANDS_M[0]:
            out["g2"] += 1
            out["s2"].append(side)
        if gap < BANDS_M[1]:
            out["g4"] += 1
            out["s4"].append(side)
    return out


def _eligible(start: Vec2, speed: float, aim: Vec2, opponent) -> tuple[bool, float, float, float]:
    """Condition de `anticipation.pass_readers` sans le tirage (DEC-204), mêmes opérations dans le même ordre :
    (éligible, distance au point de la ligne, avancée bornée, vitesse de pointe effective)."""
    vmax = max_speed_mps(effective_rating(opponent, "Pace"))
    path = aim - start
    length = path.length()
    if length < 1e-9 or speed < 1e-9:
        return False, math.inf, 0.0, vmax
    direction = path * (1.0 / length)
    rel = opponent.position - start
    along = min(length, max(0.0, rel.x * direction.x + rel.y * direction.y))
    point = start + direction * along
    dist = opponent.position.distance_to(point)
    if dist > READING_LANE_M:
        return False, dist, along, vmax
    return not (dist / vmax > along / speed), dist, along, vmax


def _flags(action):
    through = bool(getattr(action, "through", False))
    return dict(backheel=bool(getattr(action, "backheel", False)), one_touch=bool(getattr(action, "one_touch", False)),
                arrival_mps=getattr(action, "arrival_mps", possession.IDEAL_ARRIVAL_MPS), through=through)


def _aimed(action):
    spot = getattr(action, "spot", None)
    return action.target if spot is None else replace(action.target, position=spot, velocity=Vec2(0.0, 0.0))


class Probe:
    def __init__(self, i: int):
        self.i = i
        self.rows: list[dict] = []
        self.open: dict | None = None
        self.restart = False
        self.now = 0.0
        self.pending: dict[str, dict] = {}
        self.decisions = 0

    def close(self, lost, received, how):
        row = self.open
        if row is not None:
            row["lost"], row["received"], row["how"] = lost, received, how
            self.open = None

    # --- décision (P, C) -------------------------------------------------------------------------------------
    def choose(self, real):
        signature = inspect.signature(real)

        def choose_action(*args, **kwargs):
            action = real(*args, **kwargs)
            if action is None or kwargs.get("header"):  # L54a : aucun geste possible (L57b), ou choix de la tête (la
                return action  # chance à la décision n'est lue que pour le pied ; au lancement, elle l'est pour les deux)
            if action.kind != "pass" or action.lofted or action.cross or action.target is None:
                return action
            bound = signature.bind(*args, **kwargs)
            bound.apply_defaults()
            holder, players = bound.arguments["holder"], bound.arguments["players"]
            truth = [p for p in players if p.team != holder.team]
            seen = bound.arguments["seen_opponents"]
            seen = truth if seen is None else list(seen)
            flags = _flags(action)
            mate = _aimed(action)
            p_vu = possession.pass_success_probability(holder, mate, seen, **flags)
            p_vrai = possession.pass_success_probability(holder, mate, truth, **flags)
            geo_t = geometry(holder.position, mate.position, truth)
            geo_s = geometry(holder.position, mate.position, seen)
            audit = action.audit or ()
            evaluated = audit[3] if len(audit) > 3 else ()
            seen_mates = audit[0] if audit else frozenset()
            seen_chosen = audit[4] if len(audit) > 4 else None
            alts = []
            targets = set()
            for o in evaluated:
                if o.kind != "pass" or o.target is None:
                    continue
                targets.add(o.target.name)
                if o.lofted or o.cross or o.target.name == action.target.name:
                    continue
                g = geometry(holder.position, _aimed(o).position, truth)
                alts.append([round(o.value, 5), round(o.value if o.seen_value is None else o.seen_value, 5),
                             g["g2"], g["g4"]])
            unseen_free = sum(1 for p in players if p.team == holder.team and p.name != holder.name
                              and p.poste != "GK" and p.name not in seen_mates and p.name not in targets
                              and holder.position.distance_to(p.position) < FREE_MATE_M
                              and geometry(holder.position, p.position, truth)["g2"] == 0)
            self.pending[holder.name] = {
                "t": round(self.now, 2), "target": action.target.name, "p_vu": round(p_vu, 5),
                "p_vrai": round(p_vrai, 5), "value": round(action.value, 5),
                "seen_value": None if seen_chosen is None else round(seen_chosen, 5),
                "best": bool(action.best), "g2_t": geo_t["g2"], "g4_t": geo_t["g4"], "g2_s": geo_s["g2"],
                "g4_s": geo_s["g4"], "alts": alts, "unseen_free": unseen_free, "one_touch": flags["one_touch"],
                "through": flags["through"]}
            self.decisions += 1
            return action
        return choose_action

    # --- lancement (M, E) ------------------------------------------------------------------------------------
    def launch(self, real):
        def pass_launch(passer, target, opponents=(), backheel=False, one_touch=False, lofted=False, cross=False,
                        arrival_mps=possession.IDEAL_ARRIVAL_MPS, through=False, **head):
            # `head` (L54a) : remise de la tête (L55a, L55b), plafond du choc et difficulté du geste, passés tels quels
            self.close(False, False, "passe suivante")
            aerial = lofted or cross
            if self.restart:
                return real(passer, target, opponents, backheel, one_touch, lofted, cross=cross,
                            arrival_mps=arrival_mps, through=through, **head)
            cap = head["header_cap_mps"] if head else possession._speed_cap_mps(passer, lofted)
            d = passer.position.distance_to(target.position)
            t = possession.pass_travel_s(d, cap, arrival_mps)
            ideal = target.position + target.velocity * (t * possession.dosage_quality(passer, cross))
            sd, sl = possession.pass_error_sigmas(passer, target, opponents, backheel, one_touch, aerial, cross,
                                                  through, **({"header": True, "header_spread": head["header_spread"]}
                                                              if head else {}))
            chance = possession.pass_success_probability(passer, target, opponents, backheel, one_touch, aerial,
                                                         cross, arrival_mps, through, **head)
            accuracy = possession.pass_accuracy_probability(passer, target, opponents, backheel, one_touch, aerial,
                                                           cross, arrival_mps, through, **head)
            velocity, aim = real(passer, target, opponents, backheel, one_touch, lofted, cross=cross,
                                 arrival_mps=arrival_mps, through=through, **head)
            axis = ideal - passer.position
            length = max(1e-9, axis.length())
            ux, uy = axis.x / length, axis.y / length
            off = aim - ideal
            sx, sy = passer.position.x, passer.position.y
            px, py = target.position.x - sx, target.position.y - sy
            inv = 1.0 / max(1e-9, d)
            dx, dy = px * inv, py * inv
            speed = velocity.length()
            opps, keep, weight = [], 1.0, 1.0
            cuts = []
            for o in opponents:
                ox, oy = o.position.x - sx, o.position.y - sy
                along = ox * dx + oy * dy
                signed = ox * dy - oy * dx
                gap = abs(signed)
                to_receiver = o.position.distance_to(target.position)
                cut = possession._cut_chance(passer.position, target.position, o)
                if cut > 0.0:
                    cuts.append(cut)
                if (0.0 < along < d and gap < NEAR_LINE_M) or to_receiver < NEAR_LINE_M:
                    entry = {"n": o.name, "along": along, "gap": gap, "rec": to_receiver, "cut": cut,
                             "side": 1 if signed > 0 else -1}
                    opps.append(entry)
                elif not aerial and _eligible(passer.position, speed, target.position, o)[0]:
                    opps.append({"n": o.name, "along": along, "gap": gap, "rec": to_receiver, "cut": cut,
                                 "side": 1 if signed > 0 else -1})
                if not aerial and opps and opps[-1]["n"] == o.name:
                    # DEC-204 : éligibilité à la lecture, condition de `pass_readers` reproduite sans le tirage
                    ok, dist, clipped, vmax = _eligible(passer.position, speed, target.position, o)
                    entry = opps[-1]
                    entry.update({"x": o.position.x, "y": o.position.y, "vmax": vmax, "dist": dist,
                                  "along_c": clipped, "elig": ok,
                                  "marge": (clipped / speed - dist / vmax) if speed > 1e-9 else None,
                                  "p_read": read_pass_probability(effective_rating(o, "Anticipation"))})
            for cut in sorted(cuts, reverse=True):  # part coupe seule, même produit que le code (ombre L38b)
                keep *= (1.0 - cut) ** weight
                weight *= possession.CUT_SHADOW
            geo = geometry(passer.position, target.position, opponents)
            geo_aim = geometry(passer.position, aim, opponents)
            dens = sum(1 for o in opponents if o.position.distance_to(passer.position) < DENSITY_M)
            dec = self.pending.pop(passer.name, None)
            if dec is not None and dec["target"] != target.name:
                dec = None
            row = {"m": self.i, "d": d, "t": t, "w": possession.receiver_zone_m(d, cap, arrival_mps), "sd": sd,
                   "sl": sl, "lat": -off.x * uy + off.y * ux, "lon": off.x * ux + off.y * uy, "ideal_d": length,
                   "lofted": aerial, "cross": cross, "backheel": backheel, "one_touch": one_touch, "through": through,
                   "header": bool(head),
                   "gk": passer.poste == "GK",
                   "note": possession.execution_note(passer, target, backheel, aerial, cross),
                   "pressure": possession.pressure(passer, opponents), "chance": chance, "acc": accuracy,
                   "team": passer.team, "receiver": target.name, "opp": opps,
                   "x": passer.position.x if passer.team == "home" else -passer.position.x,
                   "first": None, "lost": None,
                   "t0": round(self.now, 2), "keep_cut": keep, "speed": speed, "aim": [aim.x, aim.y], "g2": geo["g2"], "g4": geo["g4"],
                   "s2": geo["s2"], "s4": geo["s4"], "pres": geo["pres"], "dela": geo["dela"],
                   "g2_aim": geo_aim["g2"], "g4_aim": geo_aim["g4"], "dens": dens, "readers": None,
                   "first_t": None, "dec": dec}
            self.rows.append(row)
            self.open = row
            return velocity, aim
        return pass_launch

    def readers(self, real):
        def pass_readers(*args, **kwargs):
            found = real(*args, **kwargs)
            row = self.open
            if row is not None and row["readers"] is None:
                row["readers"] = sorted(found)
            return found
        return pass_readers

    def control(self, real):
        def attempt_control(player, *args, **kwargs):
            controlled = real(player, *args, **kwargs)
            row = self.open
            if row is not None:
                row["first"] = player.name
                row["first_t"] = round(self.now - row["t0"], 2)
                self.close(player.team != row["team"], player.name == row["receiver"] and controlled, "contact")
            return controlled
        return attempt_control

    def restart_wrap(self, real):
        def play_restart(*args, **kwargs):
            self.restart = True
            try:
                return real(*args, **kwargs)
            finally:
                self.restart = False
        return play_restart

    def observe(self, now_s, players, ball, scoring_team):
        self.now = now_s
        row = self.open
        if row is not None and ball.holder is None and ball.receiver is None:
            restart = getattr(ball, "restart", None)
            self.close(restart is not None and restart.team != row["team"], False, "sans contact")


NAMES = ("choose_action", "pass_launch", "pass_readers", "attempt_control", "_play_restart")


def play(i: int) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe(i)
    real = {name: getattr(match, name) for name in NAMES}
    match.choose_action = probe.choose(real["choose_action"])
    match.pass_launch = probe.launch(real["pass_launch"])
    match.pass_readers = probe.readers(real["pass_readers"])
    match.attempt_control = probe.control(real["attempt_control"])
    match._play_restart = probe.restart_wrap(real["_play_restart"])
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=90.0, observer=probe.observe)
    finally:
        for name, fn in real.items():
            setattr(match, name, fn)
    probe.close(False, False, "fin")
    return {"match": i, "empreinte": fingerprint(trace), "decisions": probe.decisions, "rows": probe.rows}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("matchs", type=int)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--json", required=True)
    parser.add_argument("--empreintes")
    args = parser.parse_args()
    jobs = list(range(args.debut, args.debut + args.matchs))
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=max(1, min(args.processus, len(jobs)))) as pool:
        results = list(pool.map(play, jobs))
    print(f"{len(results)} matchs en {time.time() - t0:.0f} s ; passes {sum(len(r['rows']) for r in results)}")
    if args.empreintes:
        with open(args.empreintes, encoding="utf-8") as f:
            data = json.load(f)
        ref = {m["match"]: m["empreinte"] for m in (data["matchs"] if isinstance(data, dict) else data)}
        same = sum(1 for m in results if ref.get(m["match"]) == m["empreinte"])
        print(f"empreintes identiques à la référence : {same} sur {len(results)}")
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump({"matchs": results}, f)


if __name__ == "__main__":
    main()
