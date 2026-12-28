"""Diagnostic du L100e, jeu INCHANGÉ : l'attaquant qui conduit près du gardien choisirait-il autrement s'il connaissait le plongeon
(Q1), et choisirait-il d'éliminer le gardien si ce duel avait une valeur à ses yeux (Q2) ?

Relais autour de `match.choose_action` (options tracées, `Action.audit`) et `match._record_decision` (heure). Aucun tirage du moteur
n'est rejoué : le hasard de l'ombre vient d'un générateur à elle. Décisions relevées : porteur de champ, au pied, hors coup franc et
hors première touche, dont au moins une conduite passe à portée du gardien adverse (`contact`).
- `contact` : premier instant (pas de 0,1 s) où le ballon est à portée du gardien : `shooting.keeper_reach_m`, élan nul, `keeper_profile` hors
  face-à-face, comme `match._dive_contact`. Le porteur part droit, de sa vitesse du moment (`movement.step`), à l'allure que
  `decision.free_point` lui prête, au moins jusqu'à sa prochaine décision (`DECISION_INTERVAL_S`) ; il pousse le ballon devant lui (`conduite.new_touch`, `ball_at`), le temps du plongeon court depuis la touche ou le relevé du gardien. Le gardien va pas à
  pas (`movement.step`) à la place que le moteur lui donne pour ce ballon : `bisector_point` et `face_depth` seul face à lui, sinon
  `placement` ; petits pas si `sets_for_the_shot`. Approximations, déclarées : ligne de sa défense et erreur de placement future ignorées,
  défenseurs immobiles. Rien si le porteur s'éloigne du but, ni avant que le gardien soit relevé. (Avis de Fred, second passage.)
- Classes du premier plongeon de chaque possession (`play`) : A, ballon en cours de contrôle, tenu plus de 0,5 s (`DECISION_INTERVAL_S`) ;
  B, 0,5 s ou moins ; D, après une conduite décidée ; à part : R, pendant une rotation ; 2, seconds plongeons ; autre.
- q : chance que le gardien gagne, `duel_probability(One on Ones, Dribbling)`, celle de `match._keeper_dive`.
- Trois lois : 0, actuelle ; 1, PRIX : toute conduite, contournement ou crochet à `contact` vaut (1 - q) x sa valeur - q x le coût de la
  perte à cet endroit ; 2, DUEL : dans chaque direction, le meilleur de la loi 1 (il s'arrête avant) et du passage en force : le chemin
  n'est plus fermé d'avance par le gardien ; s'il est battu (1 - q), il est au sol (`gardien.ground_time_s`), puis court : la conduite
  vaut ce qu'elle atteint alors, but compris. Aucune constante.
- Ombre : `DRAWS` tirages, mêmes erreurs pour les trois lois, règle de `decision.choose_action` ; l'erreur par direction est celle du match. Par possession (décisions de suite du même
  joueur), chance d'au moins un choix changé : compte haut, 1 - produit des (1 - part changée) ; compte bas, la plus grande part.
- Avis de Fred du 27/12/2026 repris : gardien déjà au sol, la voie est ouverte (loi 2) ; entrée jugée au franchissement de la ligne ;
  variante « goût du risque » (Flair) sur le contact ; suite réelle des plongeons ratés contre la suite prévue.

- Après le code (28/12/2026) : le même relevé joue l'ancien et le nouveau moteur. `LAW` : loi du moteur joué, lue au code ; « rejoué », « contact
  joué » et l'écart de calcul se lisent sur elle. Nouveau moteur : ses propres valeurs pour la loi 2 (prix d'un geste retiré pour les lois 0 et 1) ;
  `carry` garde l'ancien temps d'arrivée (`before_ground`), car elle ajoute elle-même le temps au sol. Par décision en plus : choix de la loi 0
  avec les tirages mêmes du moteur (« loi 0 au contact »), et « passe » : la conduite jouée est celle qui passe le gardien.

  python l100e_sonde.py jouer DEBUT N DOSSIER [--processus 4]     python l100e_sonde.py reunir DEBUT N DOSSIER SORTIE
"""
import hashlib
import json
import math
import os
import random
import sys
from contextlib import redirect_stdout

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src")]
import scripts.processus  # noqa: E402,F401
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from dataclasses import replace  # noqa: E402

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.pitch_geometry import GOAL_WIDTH_M  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from v2engine import conduite, decision, gardien, match, movement, shooting  # noqa: E402
from v2engine.attributes import duel_probability  # noqa: E402
from v2engine.condition import effective_rating  # noqa: E402
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2, in_penalty_area  # noqa: E402
from v2engine.portee import CONTROL_RADIUS_M  # noqa: E402
from v2engine.possession import pressure  # noqa: E402

AUDIT_SEED, FIRST, COUNT, BARE = 20260923, 6500, 300, 8
NEAR_M = decision.DRIBBLE_REACH_M + decision.DRIBBLE_STEP_M + shooting.KEEPER_DIVE_REACH_M
CEILING = 2 * 0.139  # plafond de refus : 2 x le haut de R (M1, StatsBomb, 27/12/2026), règle écrite avant la mesure
WIDE, EXTREME = 0.305, 0.958  # hauts des repères réels par match : ballon vraiment pris (compte large), avec les ballons jamais reçus (borne extrême)
MINUTES = float(os.environ.get("L100E_MINUTES", "90"))  # raccourci pour les seuls contrôles techniques
DRAWS, TICK, LAWS, CARRY = 64, 0.1, (0, 1, 2), ("dribble", "take_on", "hook")
OLD = "e4d0bf4948f0d48e"  # moteur d'avant le L100e
LAW = 2 if hasattr(gardien, "dive_ahead") else 0  # loi du moteur joué : 2 depuis le code du L100e
NOTES = (("One on Ones", 60), ("One on Ones", 85), ("Dribbling", 60), ("Dribbling", 85))


def with_note(player, name: str, note: int):
    return replace(player, attributes={**(player.attributes or {}), name: note})


def contact(holder, keeper, heading, length: float, speed: float, field=()):
    """(instant, point) où le plongeon atteint le ballon sur les `length` premiers mètres du porteur, et au moins jusqu'à sa prochaine
    décision ; `None` sinon."""
    goal = gardien.own_goal(keeper.team)
    guard = keeper if keeper.down_s == 0.0 else replace(keeper, down_s=0.0)
    reaction, reach, dive = shooting.keeper_profile(guard, False)
    carrier, pace_share = holder, speed / decision.max_speed_mps(effective_rating(holder, "Pace"))
    touch = conduite.new_touch(carrier, 0.0, holder.position + heading * CONTROL_RADIUS_M, holder.position + heading * 20.0, CONTROL_RADIUS_M)
    for k in range(100):  # 10 s au plus
        t = k * TICK
        if k:
            carrier = movement.step(carrier, TICK, holder.position + heading * 20.0, 0.0, pace_share, look_at=conduite.ball_at(touch, t))
        if t > decision.DECISION_INTERVAL_S + 1e-9 and holder.position.distance_to(carrier.position) > length:
            break
        if k and conduite.touch_due(touch, t):
            touch = conduite.new_touch(carrier, t, conduite.ball_at(touch, t), carrier.position + heading * 20.0, CONTROL_RADIUS_M)
        ball = conduite.ball_at(touch, t)
        if k and t > keeper.down_s:
            seen = [*field, guard]
            place = gardien.bisector_point(guard, ball, None, gardien.face_depth(ball.distance_to(goal))) \
                if gardien.face_to_face(guard, carrier, seen) else gardien.placement(guard, ball)
            pace = gardien.SET_INTENSITY if gardien.sets_for_the_shot(guard, carrier, place) else 1.0
            guard = movement.step(guard, TICK, place, 0.0, pace, look_at=ball)
        if t < keeper.down_s or not gardien.not_leaving_goal(guard, carrier):
            continue
        if guard.position.distance_to(ball) <= shooting.keeper_reach_m(t - max(keeper.down_s, touch.start_s), 0.0, reaction, reach, dive):
            return t, ball
    return None


def keeper_wins(holder, keeper) -> float:
    return duel_probability(effective_rating(keeper, "One on Ones"), effective_rating(holder, "Dribbling"))


def before_ground(opponent, point, projection: float = 1.0) -> float:
    """`decision.arrival_s` d'avant le L100e : le temps au sol n'y compte pas."""
    start = opponent.position + opponent.velocity * (projection * decision.REACTION_S)
    return decision.REACTION_S + start.distance_to(point) / decision.max_speed_mps(effective_rating(opponent, "Pace"))


def carry(*args) -> list[tuple]:
    """`_carry` avec l'ancien temps d'arrivée, que le moteur joué soit l'ancien ou le nouveau."""
    kept, decision.arrival_s = decision.arrival_s, before_ground
    try:
        return _carry(*args)
    finally:
        decision.arrival_s = kept


def _carry(holder, field, keeper, mode, gene: float, projection: float, law: int) -> list[tuple]:
    """(valeur, contact, chance de marquer balle au pied, la même s'il est déjà passé) des cinq conduites selon la loi ; loi 0 :
    `decision.dribble_options`, au bit près."""
    d, forward, out = decision, 1.0 if holder.team == "home" else -1.0, []
    keep, factor = d.keep_ball_probability(holder, gene), d.dribble_speed_factor(holder, gene)
    speed = d.max_speed_mps(effective_rating(holder, "Pace")) * factor
    weight, cost = d._TRANSITION_WEIGHTS[mode][1], lambda at: d.loss_cost(at, holder.team)
    q, everyone = keeper_wins(holder, keeper), field + [keeper]

    def value(heading, rivals, late=None) -> tuple:
        """Valeur, longueur du trajet et chance de marquer, `rivals` fermant le chemin ; `late` : le gardien, battu, ne court qu'à partir de là."""
        def shut(point, run_s) -> bool:
            return late is not None and late + d.arrival_s(replace(keeper, velocity=Vec2(0.0, 0.0)), point) < run_s + d.DRIBBLE_MARGIN_S
        reached = d.free_point(holder, rivals, heading, projection, factor)
        while reached is not None and shut(reached, holder.position.distance_to(reached) / speed):
            step = holder.position.distance_to(reached) - d.DRIBBLE_STEP_M
            reached = holder.position + heading * step if step > 1e-6 else None
        entry = d.goal_entry(holder, rivals, heading, projection, factor, reached)
        if entry is not None and not shut(holder.position + heading * (entry[1] * speed), entry[1]):  # au franchissement, comme `goal_entry`
            lost = d.dribble_loss_probability(holder, gene, entry[1])
            return (1.0 - lost) - lost * weight * cost(holder.position), entry[1] * speed, 1.0 - lost
        point = reached or holder.position + heading * d.DRIBBLE_STEP_M
        gone = d.exit_point(holder.position, point)
        if gone is not None and (gone[0] == "touche" or abs(gone[1].y - PITCH_WIDTH_M / 2.0) >= GOAL_WIDTH_M / 2.0):
            return -weight * cost(gone[1]), 0.0, 0.0
        end = reached or holder.position
        gained = d.danger(end, holder.team)
        worth = d.option_value(holder, mode, keep, gained, holder.position)
        return worth - d.zone_penalty(holder, mode, keep, gained, end, everyone, d.SATURATED_EXTRA_LOSS_CARRY), holder.position.distance_to(point), 0.0
    for angle in d.DRIBBLE_DIRECTIONS_DEG:
        rad = math.radians(angle)
        heading = Vec2(forward * math.cos(rad) if abs(angle) < 90.0 else 0.0, math.sin(rad))
        ways = [(everyone, None)] + ([(field, True)] if law == 2 else [])  # loi 2 : il peut aussi s'arrêter avant, comme aujourd'hui
        rows, beaten = [], None
        for rivals, through in ways:
            worth, length, scores = value(heading, rivals)
            met = contact(holder, keeper, heading, length, speed, field) if length else None
            if through and met is None and keeper.down_s <= 0.0:
                continue
            if through:  # battu, ou déjà au sol et relevé trop tard pour plonger
                worth, _, scores = value(heading, rivals, keeper.down_s if met is None else met[0] + gardien.ground_time_s(keeper))
                beaten = scores if met is not None else None
            if law and met is not None:
                worth, scores = (1.0 - q) * worth - q * weight * cost(met[1]), (1.0 - q) * scores
            rows.append((worth, met, scores))
        out.append((*max(rows, key=lambda r: r[0]), beaten))
    return out


class Probe:
    def __init__(self, seed: int):
        self.rng, self.choices, self.last, self.rank, self.waiting, self.worst, self.alone = random.Random(seed), [], None, 0, None, 0.0, 0
        self.gaps = self.values = self.other = 0
        self.trail: dict = {}  # par possession, chaque choix du porteur : au contact ou non, choix loin du gardien compris (critère 4)
        self.held, self.dives, self.state = {}, [], None

    def shot(self, real):
        def relay(shooter, goal, opponents, *rest):
            self.alone += shooting.one_on_one(shooter, goal, opponents)
            return real(shooter, goal, opponents, *rest)
        return relay

    def dive(self, real):
        """État du porteur au plongeon, sans tirage : classe, décision qui précède, tir de première choisi."""
        def relay(ball, holder, players, start, dt, now_s, memory):
            h = self.held
            if h.get("porteur") != holder.name or now_s - h["vu"] > 0.25:  # nouveau porteur, ou ballon libre entre-temps
                h = self.held = {"porteur": holder.name, "depuis": now_s, "geste": None, "quand": None, "plongeons": 0}
            h["vu"] = now_s
            guard = next((p for p in players if p.poste == "GK" and p.team != holder.team), None)
            chance = None if guard is None else keeper_wins(holder, guard)  # avant le plongeon : l'état des joueurs change après
            turning, receiving = ball.pending is not None, ball.receiving or h["geste"] is None
            out = real(ball, holder, players, start, dt, now_s, memory)
            if out is not None:
                kind = "2" if h["plongeons"] else "R" if turning else \
                    ("A" if now_s - h["depuis"] > decision.DECISION_INTERVAL_S + 1e-6 else "B") if receiving else "D" if h["geste"] in CARRY else "autre"
                h["plongeons"] += 1
                self.dives.append([kind, None if h["quand"] is None else round(h["quand"], 1), kind in "AB" and h["geste"] == "shot", chance])
            return out
        return relay

    def record(self, real):
        def relay(decisions, memory, holder, rivals, action, now_s, set_piece):
            if self.waiting is not None:
                self.waiting["s"] = round(now_s, 1)
                self.waiting = None
            return real(decisions, memory, holder, rivals, action, now_s, set_piece)
        return relay

    def evaluated(self, real):
        """État du hasard une fois les options jugées (les passes en tirent), juste avant les erreurs du choix : lu, jamais tiré."""
        def relay(*args, **kwargs):
            options = real(*args, **kwargs)
            if self.state is not None:
                self.state[0] = decision.PERCEPTION.getstate()
            return options
        return relay

    def choose(self, real):
        def relay(holder, players, goal, keeper, mode=None, planned=None, felt=None, set_piece=False, seen=None, one_touch=False, *args, **kwargs):
            near = keeper is not None and holder.position.distance_to(keeper.position) <= NEAR_M
            self.state = [None, len(felt or ())] if near else None
            action = real(holder, players, goal, keeper, mode, planned, felt, set_piece, seen, one_touch, *args, **kwargs)
            self.waiting = None
            if action is not None and self.held.get("porteur") == holder.name:
                self.held["geste"], self.held["quand"] = action.kind, self.held["vu"]
            if holder.name != self.last:
                self.last, self.rank = holder.name, self.rank + 1
            if not (kwargs.get("header") or set_piece or one_touch or kwargs.get("one_touch") or keeper is None or holder.poste == "GK"):
                self.on_choice(holder, players, goal, keeper, mode, seen, action, {} if felt is None else felt)
            return action
        return relay

    def on_choice(self, holder, players, goal, keeper, mode, seen, action, felt) -> None:
        trail = self.trail.setdefault(self.rank, [])
        trail.append(False)
        if holder.position.distance_to(keeper.position) > NEAR_M:
            return
        options = action.audit[3]
        opponents = [p for p in players if p.team != holder.team]
        world = opponents if seen is None else seen
        gene, share = pressure(holder, opponents), decision.anticipation_share(holder)
        fields = [[o for o in side if o.name != keeper.name] for side in (opponents, world)]
        speed = decision.max_speed_mps(effective_rating(holder, "Pace")) * decision.dribble_speed_factor(holder, gene)
        told = (keeper,) if LAW else ()
        engine = decision.dribble_options(holder, opponents, gene, mode, 1.0, *told), decision.dribble_options(holder, world, gene, mode, share, *told)
        ways = {o.point: i for i, o in enumerate(engine[0])}  # les options tracées sont rangées par valeur : la direction se lit au point
        drives = {k: ways[o.point] for k, o in enumerate(options) if o.kind == "dribble"}
        weight, risk = decision._TRANSITION_WEIGHTS[mode][1], keeper_wins(holder, keeper)

        def scene(who, guard, law: int):
            """Par option : (valeur réelle, valeur perçue, contact, chance de marquer balle au pied, la même s'il est déjà passé)."""
            real, viewed = (carry(who, field, guard, mode, gene, part, law) for field, part in zip(fields, (1.0, share)))
            rows, q = [], keeper_wins(who, guard)
            for k, o in enumerate(options):
                if o.kind == "dribble":
                    i = drives[k]
                    rows.append((real[i][0], viewed[i][0], *real[i][1:]))
                    continue
                seen_value, met = o.value if o.seen_value is None else o.seen_value, None
                if o.kind in CARRY:
                    way = o.point - holder.position
                    met = contact(holder, guard, way.normalized(), way.length(), speed, fields[0])
                    free = (o.value, seen_value)
                    if LAW and met is not None:  # le nouveau moteur a déjà compté le prix : valeur d'avant
                        free = tuple((v + risk * weight * decision.loss_cost(met[1], holder.team)) / (1.0 - risk) for v in free)
                    if law and met is not None:
                        price = q * weight * decision.loss_cost(met[1], holder.team)
                        rows.append(((1.0 - q) * free[0] - price, (1.0 - q) * free[1] - price, met, 0.0, None))
                        continue
                    o, seen_value = decision.replace(o, value=free[0]), free[1]
                rows.append((o.value, seen_value, met, 0.0, None))
            return rows
        laws = [scene(holder, keeper, law) for law in LAWS]
        if not any(r[2] is not None for law in laws for r in law):
            return
        gaps = [abs(laws[LAW][k][j] - engine[j][i].value) for k, i in drives.items() for j in (0, 1)] + [abs(laws[LAW][k][0] - options[k].value) for k in drives]
        self.worst, self.gaps, self.values = max([self.worst] + gaps), self.gaps + sum(g > 1e-9 for g in gaps), self.values + len(gaps)
        for j in (0, 1):  # meilleure direction, valeur réelle puis perçue : celle de la loi mesurée est-elle une des meilleures du moteur ?
            top = max(drives, key=lambda k: laws[LAW][k][j])
            self.other += engine[j][drives[top]].value < max(o.value for o in engine[j]) - 1e-9
        if LAW:  # la loi 2 du moteur joué fait foi
            laws[LAW] = [(engine[0][drives[k]].value, engine[1][drives[k]].value, *r[2:]) if k in drives else r for k, r in enumerate(laws[LAW])]
        extra = [scene(with_note(holder, n, v) if n == "Dribbling" else holder, with_note(keeper, n, v) if n != "Dribbling" else keeper, 2) for n, v in NOTES]
        picks = self.replay(holder, options, laws + extra + [laws[2]], gene, goal, {k: felt[i] for k, i in drives.items()})  # dernière : loi 2 et goût du risque
        low, high = extra[2:]  # Dribbling 60 et 85
        played = next((k for k, o in enumerate(options) if o.kind == action.kind and (
            (o.target is action.target and (o.value, o.seen_value, o.backheel, o.lofted, o.cross, o.through) == (action.value, action.seen_value, action.backheel, action.lofted, action.cross, action.through)) if o.kind == "pass" else o.kind == "shot" or o.point == action.point)), None)
        if action.kind == "dribble":  # `choose_action` rend le point tel qu'il le voit : la direction est la même
            aim = (action.point - holder.position).normalized()
            played = max(drives, key=lambda k: (options[k].point - holder.position).normalized().x * aim.x + (options[k].point - holder.position).normalized().y * aim.y)
        again, old = (self.replay(holder, options, [law], gene, goal, {k: felt[i] for k, i in drives.items()}, self.own_draws(len(felt)))[0][0] for law in (laws[LAW], laws[0]))
        kinds, n = [o.kind for o in options], len(picks)
        met = [[r[2] is not None for r in law] for law in laws + extra + [laws[2]]]
        shot_chance = next((shooting.occasion_quality(holder, goal, keeper, opponents, [p for p in players if p.team == holder.team and p.name != holder.name])
                            for o in options if o.kind == "shot"), 0.0)
        chance = [[shot_chance if kinds[k] == "shot" else row[3] for k, row in enumerate(law)] for law in laws]
        best = [max(range(len(options)), key=lambda k, law=law: law[k][0]) for law in laws]
        mine = None if played is None else laws[LAW][played][2]
        trail[-1] = mine is not None
        self.waiting = {
            "possession": self.rank, "s": None, "rejoué": again == played, "joueur": holder.name, "équipe": holder.team, "place": where(holder), "gardien": where(keeper), "au sol": keeper.down_s > 0.0,
            "face": shooting.one_on_one(holder, goal, opponents), "surface": in_penalty_area(holder.team, holder.position), "q": keeper_wins(holder, keeper),
            "but_m": round(holder.position.distance_to(goal), 1), "passé": None if played is None else laws[2][played][4],
            "au pied": [sum(rows[p[j]][3] for p in picks) / n for rows, j in ((low, 5), (high, 5), (high, 6))],
            "geste": action.kind, "contact joué": None if mine is None else round(mine[0], 1),
            "loi 0 au contact": laws[0][old][2] is not None, "passe": LAW == 2 and mine is not None and kinds[played] == "dribble" and laws[2][played][0] > laws[1][played][0] + 1e-12,
            "tir": [sum(kinds[p[j]] == "shot" for p in picks) / n for j in LAWS],
            "contact": [sum(met[j][p[j]] for p in picks) / n for j in range(len(met))],
            "ombre au contact": sum(met[0][p[0]] for p in picks) / n,
            "changé": [sum(p[j] != p[0] for p in picks) / n for j in LAWS],
            "évite": [sum(met[0][p[0]] and p[j] != p[0] and not met[j][p[j]] for p in picks) / n for j in LAWS],
            "y va": [sum(met[j][p[j]] and not met[0][p[0]] for p in picks) / n for j in LAWS],
            "but": [sum(chance[j][p[j]] for p in picks) / n for j in LAWS],
            "meilleur": [kinds[k] + (" au contact" if met[j][k] else "") for j, k in enumerate(best)],
            "même meilleur": [best[j] == best[0] for j in LAWS],
            "perdu": [laws[j][best[j]][0] - laws[j][best[0]][0] for j in LAWS]}
        self.choices.append(self.waiting)

    def own_draws(self, directions: int):
        """Les tirages mêmes du moteur pour ce choix : erreurs par direction qui manquaient, puis une erreur fraîche par option jugée."""
        own = random.Random()
        own.setstate(self.state[0])
        for _ in range(directions - self.state[1]):
            own.gauss(0.0, 1.0)
        return own

    def replay(self, holder, options, laws, gene: float, goal, felt: dict, own=None) -> list[list[int]]:
        """Option choisie sous chaque loi, mêmes tirages : règle de `decision.choose_action`. `felt` : son erreur réelle sur
        chaque direction, gardée pendant la possession ; seule l'erreur fraîche est tirée. Dernière loi : goût du risque aussi au contact."""
        margin = 0.0 if in_penalty_area(holder.team, holder.position) else decision.LONG_SHOT_MARGIN
        ready = []
        for j, law in enumerate(laws):
            less = [margin if o.kind == "shot" else 0.0 for o in options]
            best = max(abs(max(r[0] - m for r, m in zip(law, less))), 1e-3)
            appetite = decision.risk_appetite(holder) * best
            ready.append((decision.perception_error(holder, gene) * best,
                          [r[1] - m + (appetite if decision.is_risky_option(holder, o, goal) or (own is None and j == len(laws) - 1 and r[2] is not None) else 0.0) for r, m, o in zip(law, less, options)]))
        drives, picks = [k for k, o in enumerate(options) if o.kind == "dribble"], []
        for _ in range(DRAWS if own is None else 1):
            fresh = [self.rng.gauss(0.0, 1.0) for _ in options] if own is None else None
            row = []
            for sigma, score in ready:
                drive = max(drives, key=lambda k: score[k] + felt[k] * sigma, default=None)
                if own is not None:  # ordre du moteur : la conduite retenue, puis les autres options
                    fresh = {k: own.gauss(0.0, 1.0) for k in [drive] * (drive is not None) + [k for k in range(len(options)) if k not in drives]}
                row.append(max((k for k in range(len(options)) if k == drive or k not in drives), key=lambda k: score[k] + fresh[k] * sigma))
            picks.append(row)
        return picks


def where(player) -> list[float]:
    return [round(player.position.x, 2), round(player.position.y, 2)]


def play(i: int, bare: bool = False) -> dict:
    clubs, probe = load_clubs(CLUBS_PATH, "Ligue 1"), Probe(i)
    kept = match.choose_action, match._record_decision, match.draw_shot_error, match._keeper_dive, decision.evaluate_options
    if not bare:
        match.choose_action, match._record_decision, match.draw_shot_error, match._keeper_dive, decision.evaluate_options = \
            probe.choose(kept[0]), probe.record(kept[1]), probe.shot(kept[2]), probe.dive(kept[3]), probe.evaluated(kept[4])
    try:
        random.seed(AUDIT_SEED + i)
        trace = match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=MINUTES)
    finally:
        match.choose_action, match._record_decision, match.draw_shot_error, match._keeper_dive, decision.evaluate_options = kept
    dives = []
    for e in trace.events:
        if e.kind == match.PLONGEON:  # suite, 3 s : but de son équipe, tir de lui, ballon perdu par lui
            after = [x for x in trace.events if 0.0 <= (x.minute - e.minute) * 60.0 <= 3.0 + 1e-6]
            dives.append([round(e.minute * 60.0, 1), e.detail, e.player, e.other, any(x.kind == match.BUT and x.team != e.team for x in after),
                          any(x.kind == match.TIR_EVENT and x.player == e.other for x in after),
                          any(x.kind in (match.PERTE, match.TOUCHE_LONGUE, match.TACLE_CONTRE) and x.player == e.other for x in after),
                          *(probe.dives[len(dives)][:3] if not bare else ("", None, False)),
                          any(x.kind == match.PERTE and x.team == e.team and 0.0 <= (e.minute - x.minute) * 60.0 <= 3.0 for x in trace.events), None if bare else probe.dives[len(dives)][3], outcome(trace.events, e)])
    assert bare or len(dives) == len(probe.dives)
    for c in probe.choices:
        c["but en 4 s"] = None if c["s"] is None else scores(trace.events, c["équipe"], c["s"])
    return {"graine": i, "empreinte": hashlib.sha256(repr(trace).encode()).hexdigest()[:16], "tirs": len(trace.shots), "buts": len(trace.goals),
            "buts au pied": sum(e.kind == match.BUT and e.detail == "balle au pied" for e in trace.events),
            "tirs seul face au gardien": probe.alone, "écart de calcul": probe.worst, "écarts": [probe.gaps, probe.values, probe.other], "suites": [t for t in probe.trail.values() if sum(t) >= 2], "plongeons": dives, "décisions": probe.choices}


def scores(events, team: str, since: float, within: float = 4.0) -> bool:
    """Critère 2d : dans les 4 s après cette décision, son équipe marque avant que l'adversaire joue le ballon ou qu'il sorte. Un tir repoussé
    puis repris compte ; un événement du même pas que la décision n'arrête rien (il peut la précéder)."""
    for x in events:
        late = x.minute * 60.0 - since
        if late < -0.05:
            continue
        if late > within + 1e-6:
            return False
        if x.kind == match.BUT:
            return x.team == team
        if late > 0.05 and stops(x, team):
            return False
    return False


def stops(x, team: str) -> bool:
    """Le ballon est perdu par cette équipe, sort, ou le jeu s'arrête (tirs, plongeons et buts à part)."""
    return (x.kind in (match.PERTE, match.HORS_JEU, match.REMISE, match.FAUTE) or x.kind == match.TOUCHE_LONGUE and bool(x.other)
            or x.team != team and x.kind in (match.PASSE, match.DEGAGEMENT, match.TIR_EVENT)
            or x.kind == match.PLONGEON and x.team != team and x.detail != match.DIVE_MISSED)


def outcome(events, dive) -> bool:
    """Critère 5 : après ce plongeon, l'équipe du porteur tire ou marque avant que l'adversaire joue le ballon ou qu'il sorte."""
    team, there = next(p for p in ("home", "away") if p != dive.team), False
    for x in events:
        if x is dive:
            there = True
        elif there and x.team == team and x.kind in (match.TIR_EVENT, match.BUT):
            return True
        elif there and (x.kind == match.BUT or stops(x, team)):
            return False
    return False


def bare(i: int) -> str:
    return play(i, True)["empreinte"]


def followed(row: dict, c: dict, within: float) -> bool:
    """Un plongeon réel contre ce porteur dans les `within` secondes après la décision."""
    return c["s"] is not None and any(d[3] == c["joueur"] and -1e-6 <= d[0] - c["s"] <= within for d in row["plongeons"])


def before(row: dict, dive: list) -> dict | None:
    """La dernière décision relevée du porteur, 1 s au plus avant ce plongeon, si c'est une conduite."""
    mine = [c for c in row["décisions"] if c["joueur"] == dive[3] and c["s"] is not None and 0.0 <= dive[0] - c["s"] <= 1.0]
    return mine[-1] if mine and mine[-1]["geste"] in CARRY else None


def kinds(row: dict, *names: str) -> list:
    """Plongeons de ces classes."""
    return [d for d in row["plongeons"] if d[7] in names]


def foreseen(row: dict, dive: list) -> bool:
    """Contact prévu à la décision de conduite qui précède ce plongeon."""
    return any(c["joueur"] == dive[3] and c["s"] is not None and abs(c["s"] - dive[8]) < 0.15 and c["contact joué"] is not None for c in row["décisions"])


def beaten(row: dict) -> list[tuple[float, bool, bool, bool]]:
    """Plongeons ratés après une conduite relevée dont la loi 2 prévoit la suite : (chance de marquer balle au pied prévue, but, tir, perte)."""
    found = [(before(row, d), d) for d in row["plongeons"] if d[1] == match.DIVE_MISSED]
    return [(c["passé"], *d[4:7]) for c, d in found if c is not None and c["passé"] is not None]


def once(row: dict, key: str, law: int) -> float:
    """Possessions attendues avec au moins un tel choix."""
    none: dict = {}
    for c in row["décisions"]:
        none[c["possession"]] = none.get(c["possession"], 1.0) * (1.0 - c[key][law])
    return sum(1.0 - p for p in none.values())


def most(row: dict, key: str, law: int) -> float:
    """Le même compte, au plus bas : la plus grande chance de la possession (l'erreur par direction est gardée, les décisions se ressemblent)."""
    top: dict = {}
    for c in row["décisions"]:
        top[c["possession"]] = max(top.get(c["possession"], 0.0), c[key][law])
    return sum(top.values())


def read(rows: list[dict]) -> None:
    n, rng = len(rows), random.Random(1)
    samples = [[rng.randrange(n) for _ in range(n)] for _ in range(4000)]


    def show(label, top, bottom=None, verdict=None):
        """Par match, ou rapport de deux sommes ; intervalle à 95 % par tirage des matchs."""
        up, down = [top(r) for r in rows], [1.0 if bottom is None else bottom(r) for r in rows]
        value = lambda ix: sum(up[i] for i in ix) / d if (d := sum(down[i] for i in ix)) else math.nan  # noqa: E731
        boots = sorted(v for v in map(value, samples) if not math.isnan(v))
        low, high = (boots[int(0.025 * len(boots))], boots[int(0.975 * len(boots)) - 1]) if boots else (math.nan,) * 2
        print(f"  {label:<104}{value(range(n)):7.3f} [{low:.3f} ; {high:.3f}]" + (f"  => {verdict(low, high)}" if verdict else ""))
        return low, high

    def both(label, key, law, verdict, bottom=None) -> None:
        """Les deux comptes ; le verdict ne vaut que si les deux le donnent."""
        found = {verdict(*show(f"{label}, {name}", lambda r, f=f: f(r, key, law), bottom)) for name, f in (("compte haut", once), ("compte bas", most))}
        print(f"  VERDICT : {found.pop() if len(found) == 1 else 'AMBIGU (' + ' / '.join(sorted(found)) + ')'}")
    every = lambda f: lambda r: sum(f(c) for c in r["décisions"])  # noqa: E731
    count = lambda r: len(r["décisions"])  # noqa: E731
    print(f"{n} matchs ; {sum(map(count, rows))} décisions avec une conduite à portée du gardien")
    print("VALIDITÉ")
    worst = max(r["écart de calcul"] for r in rows)
    gaps, values, other = (sum(r["écarts"][k] for r in rows) if "écarts" in rows[0] else 0 for k in (0, 1, 2))
    new, readings = rows[0]["moteur"][:16] != OLD, 2 * sum(map(count, rows))  # règle du ticket : ancien moteur, aucun écart ; nouveau, 1 % de directions au plus
    print(f"  valeur des conduites, sonde contre moteur, plus grand écart : {worst:.1e} ; valeurs différentes {gaps} sur {values} ; "
          f"meilleures directions différentes {other} sur {readings}  => {'BON' if (other <= 0.01 * readings if new else worst < 1e-9) else 'SONDE REFUSÉE'}")
    again = sum(c["rejoué"] for r in rows for c in r["décisions"])
    total = sum(map(count, rows))
    print(f"  choix du match refaits avec les tirages mêmes du moteur : {again} sur {total}  => {'BON' if again == total else 'SONDE REFUSÉE'}")
    show("ombre moins jouée, part des choix au contact (information : bruit du tirage)", every(lambda c: c["ombre au contact"] - (c["contact joué"] is not None)), count)
    show("ombre moins jouée, part de tirs (information : bruit du tirage)", every(lambda c: c["tir"][0] - (c["geste"] == "shot")), count)
    print("VALIDITÉ DE LA PARTIE LOI 2 (valeur centrale : la moitié au moins, sinon Q1, Q2, fréquence et suite ne se lisent pas)")
    soon = lambda c: c["contact joué"] is not None and c["contact joué"] <= 0.5  # noqa: E731
    show("contacts prévus dans les 0,5 s : plongeon réel dans les 0,7 s", lambda r: sum(soon(c) and followed(r, c, 0.7) for c in r["décisions"]), every(soon))
    show("plongeons de classe D prévus à la décision", lambda r: sum(foreseen(r, d) for d in kinds(r, "D")), lambda r: len(kinds(r, "D")))
    parts = [[sum(soon(c) and followed(r, c, 0.7) for r in rows for c in r["décisions"]), sum(soon(c) for r in rows for c in r["décisions"])],
             [sum(foreseen(r, d) for r in rows for d in kinds(r, "D")), sum(len(kinds(r, "D")) for r in rows)]]
    print("  comptes :", *(f"{top} sur {bottom}" for top, bottom in parts), " => ", "LOI 2 LISIBLE" if all(2 * t >= b > 0 for t, b in parts) else "LOI 2 NON LUE")
    print("CLASSES, premier plongeon de chaque possession, par match")
    show("A, contrôle tenu plus de 0,5 s [aucun repère propre ; compte large au réel : 0,252]", lambda r: len(kinds(r, "A")), None,
         lambda lo, hi: "EXCÈS EN CONTRÔLE" if lo > WIDE else "D-105 INCHANGÉE" if hi < WIDE else "RAPPORTÉE")
    show("    part de A dans A + B + D (A : approximation de D-105)", lambda r: len(kinds(r, "A")), lambda r: len(kinds(r, "A", "B", "D")),
         lambda lo, hi: "CAUSE PRINCIPALE" if lo > 0.5 else "PAS LA CAUSE PRINCIPALE" if hi < 0.5 else "NON TRANCHÉ")
    show("    dont il avait choisi de tirer de première", lambda r: sum(d[9] for d in kinds(r, "A")), lambda r: len(kinds(r, "A")),
         lambda lo, hi: "PORTEUR L30" if lo > 0.5 else "PORTEUR L27" if hi < 0.5 else "LES DEUX" if lo == lo else "AUCUN CAS")
    show("B, ballon à peine pris [aucun repère propre]", lambda r: len(kinds(r, "B")))
    show("    dont après un ballon perdu par l'équipe du gardien, dans les 3 s", lambda r: sum(d[10] for d in kinds(r, "B")), lambda r: len(kinds(r, "B")))
    show("D, conduite décidée [réel, T : 0,186]", lambda r: len(kinds(r, "D")))
    show("A + D, ballon au pied [réel, compte large : 0,252, haut 0,305]", lambda r: len(kinds(r, "A", "D")), None,
         lambda lo, hi: "EXCÈS ÉTABLI" if lo > WIDE else "PAS D'EXCÈS" if hi < WIDE else "AMBIGU")
    show("A + B + D, tout ballon vraiment pris [réel : 0,263, haut 0,305 ; borne extrême 0,958]", lambda r: len(kinds(r, "A", "B", "D")), None,
         lambda lo, hi: "EXCÈS ÉTABLI, QUEL QUE SOIT LE CLASSEMENT" if lo > EXTREME else "EXCÈS ÉTABLI" if lo > WIDE else "PAS D'EXCÈS" if hi < WIDE else "AMBIGU")
    show("à part : seconds plongeons", lambda r: len(kinds(r, "2")))
    show("à part : pendant une rotation, autres", lambda r: len(kinds(r, "R", "autre")))
    show("plongeons réels par match [L100a1 : 3,6]", lambda r: len(r["plongeons"]))
    show("    dont gagnés par le gardien", lambda r: sum(d[1] != match.DIVE_MISSED for d in r["plongeons"]), lambda r: len(r["plongeons"]))
    show("BASE, choix joués : conduite au contact, par match", every(lambda c: c["contact joué"] is not None))
    show("BASE : chance q que le gardien gagne, moyenne", every(lambda c: c["q"]), count)
    print("Q1 PRIX DU PLONGEON, possessions attendues par match (loi 1 contre loi actuelle)")
    both("au moins un choix changé", "changé", 1, lambda lo, hi: "POSITIF" if lo > 0.5 else "NÉGATIF" if hi < 0.2 else "AMBIGU")
    show("    dont il renonce au contact", lambda r: once(r, "évite", 1))
    print("Q2 ÉLIMINER LE GARDIEN, possessions attendues par match (loi 2 contre loi actuelle)")
    both("il va au contact, choix qu'il ne ferait pas aujourd'hui", "y va", 2,
         lambda lo, hi: "POSITIF" if lo > 0.2 else "NÉGATIF" if hi < 0.05 else "AMBIGU")
    for name, keep in (("à 10 m du but ou moins", lambda c: c["but_m"] <= 10.0), ("au-delà de 10 m", lambda c: c["but_m"] > 10.0)):
        show(f"    dont {name}", lambda r, keep=keep: once({"décisions": [c for c in r["décisions"] if keep(c)]}, "y va", 2))
    show("    avec le goût du risque en plus (variante) : possessions avec un choix au contact", lambda r: once(r, "contact", 7))
    show("    sans lui : possessions avec un choix au contact", lambda r: once(r, "contact", 2))
    show("    dont seul face au gardien", lambda r: once({"décisions": [c for c in r["décisions"] if c["face"]]}, "y va", 2))
    show("au moins un choix changé", lambda r: once(r, "changé", 2))
    show("    dont il renonce au contact", lambda r: once(r, "évite", 2))
    show("décisions où l'éliminer est le meilleur choix réel, et n'est pas celui d'aujourd'hui, par match",
         every(lambda c: c["meilleur"][2].endswith("au contact") and not c["même meilleur"][2]))
    print(f"FRÉQUENCE, pour un tir seul face au gardien ; plafond de refus {CEILING:.3f} (2 x le haut du repère réel, L100e-statsbomb.log)")
    lone = lambda r: r["tirs seul face au gardien"]  # noqa: E731
    over = lambda lo, hi: "TROP FRÉQUENT" if lo > CEILING else "SOUS LE PLAFOND" if hi < CEILING else "AMBIGU"  # noqa: E731
    show("tirs seul face au gardien par match [L100b : 2,1 ; réel : 1,67]", lone)
    show("plongeons de classe D joués aujourd'hui [réel : 0,111]", lambda r: len(kinds(r, "D")), lone)
    show("possessions avec un choix au contact, loi actuelle, compte haut", lambda r: once(r, "contact", 0), lone)
    show("possessions avec un choix au contact, loi duel, compte haut", lambda r: once(r, "contact", 2), lone, over)
    show("possessions avec un choix au contact, loi duel, compte bas", lambda r: most(r, "contact", 2), lone, over)
    show("loi duel moins actuelle, compte haut", lambda r: once(r, "contact", 2) - once(r, "contact", 0), lone,
         lambda lo, hi: "MOINS QU'AUJOURD'HUI" if hi < 0.0 else "PLUS QU'AUJOURD'HUI" if lo > 0.0 else "PAS DE DIFFÉRENCE ÉTABLIE")
    print("  Refus de la loi 2 : TROP FRÉQUENT aux deux comptes ET pas établi moins qu'aujourd'hui.")
    print("SUITE D'UN PLONGEON RATÉ, dans les 3 s : ce que la loi 2 prévoit contre ce qui arrive")
    size = lambda r: len(beaten(r))  # noqa: E731
    show("cas par match", size)
    show("chance de marquer prévue, balle au pied", lambda r: sum(b[0] for b in beaten(r)), size)
    show("buts de son équipe, tir compris", lambda r: sum(b[1] for b in beaten(r)), size)
    show("tirs de lui", lambda r: sum(b[2] for b in beaten(r)), size)
    show("ballons perdus par lui", lambda r: sum(b[3] for b in beaten(r)), size)
    show("prévu moins observé, tous les cas", lambda r: sum(b[0] - b[1] for b in beaten(r)), size)
    sure = lambda r: [b for b in beaten(r) if b[0] > 0.0]  # noqa: E731
    show("prévu moins observé, entrée dans le but prévue (sans verdict : le jeu actuel n'a pas la loi 2)", lambda r: sum(b[0] - b[1] for b in sure(r)), lambda r: len(sure(r)))
    print("PRÉVISIONS PAR LOI, décisions relevées, sans réaction du jeu (description, sans verdict)")
    for law, name in enumerate(("actuelle", "prix", "duel")):
        show(f"loi {name} : part des choix au contact", every(lambda c, law=law: c["contact"][law]), count)
        show(f"loi {name} : part de tirs", every(lambda c, law=law: c["tir"][law]), count)
        show(f"loi {name} : somme des chances de but du choix (tir, entrée balle au pied), par match", every(lambda c, law=law: c["but"][law]))
        show(f"loi {name} : valeur perdue par décision en suivant le meilleur choix d'aujourd'hui", every(lambda c, law=law: c["perdu"][law]), count)
    show("tir puis but, loi duel moins actuelle, par match", every(lambda c: c["but"][2] - c["but"][0]))
    show("tirs, loi duel moins actuelle, par match", every(lambda c: c["tir"][2] - c["tir"][0]))
    for k, (note, value) in enumerate(NOTES):
        show(f"loi duel : part des choix au contact, {note} {value}", every(lambda c, k=k: c["contact"][len(LAWS) + k]), count)
    show("loi duel : Dribbling 85 moins 60", every(lambda c: c["contact"][6] - c["contact"][5]), count)
    show("loi duel : One on Ones 85 moins 60", every(lambda c: c["contact"][4] - c["contact"][3]), count)
    show("marquer balle au pied, Dribbling 85 moins 60, par match", every(lambda c: c["au pied"][2] - c["au pied"][0]))
    show("    part due à la réussite (mêmes choix)", every(lambda c: c["au pied"][1] - c["au pied"][0]))
    show("    part due au choix", every(lambda c: c["au pied"][2] - c["au pied"][1]))
    show("    choix moins réussite", every(lambda c: c["au pied"][2] - 2.0 * c["au pied"][1] + c["au pied"][0]), None,
         lambda lo, hi: "le choix pèse moins" if hi < 0.0 else "PROPRIÉTAIRE")
    show("témoins : tirs", lambda r: r["tirs"])
    show("témoins : buts", lambda r: r["buts"])
    show("témoins : buts balle au pied", lambda r: r["buts au pied"])


if __name__ == "__main__":
    action, start, count, folder = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    seeds = range(start, start + count)
    if action == "jouer":
        from scripts import porte
        workers = int(sys.argv[sys.argv.index("--processus") + 1]) if "--processus" in sys.argv else os.cpu_count()
        first = next((a for a in (FIRST, FIRST + COUNT) if a <= start < a + COUNT), start)  # diagnostic, puis avant/après ; témoins sans sonde : une seule fois, au début de la série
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
            json.dump(json.loads(json.dumps(rows), parse_float=lambda x: round(float(x), 5)), f, ensure_ascii=False)
        with open(sys.argv[5] + ".log", "w", encoding="utf-8") as f, redirect_stdout(f):
            print("moteur", engines.pop()[:16], "; graines", start, "à", start + count - 1)
            print("empreintes égales avec et sans sonde :", same, "sur", len(twice))
            read(rows)
