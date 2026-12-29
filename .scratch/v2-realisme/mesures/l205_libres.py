"""Ballons libres qui franchissent une ligne (`L205`, dettes D-107 et D-108) : où, à quelle hauteur, d'où ils viennent, qui
pouvait les toucher avant la ligne, et ce que le moteur en fait ; ballons rendus au gardien (joints ou non). Lecture seule ;
tourne sur les moteurs d'avant et d'après. Un tir en vol (`ball.shot_flight`) ou déjà jugé (`ball.shot_for`) n'en fait pas
partie : il a son propre jugement.

  python l205_libres.py lire FICHIER.json                    comptage d'un moteur, intervalles à 95 % (matchs tirés)
  python l205_libres.py comparer AVANT.json APRES.json       C1 à C4 du contrat, témoins
Relevé : `l106_releves.py --sondes libres205`."""
import json
import os
import random
import statistics
import sys

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src")]
from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from v2engine import hauteur, match, portee, shooting, trace  # noqa: E402
from v2engine.geometry import PITCH_LENGTH_M, exit_point  # noqa: E402
from v2engine.restart import FREE_KICK, PENALTY, THROW_IN  # noqa: E402

SEED = 20260923
UNDER = match.GOAL_HEIGHT_M - 2.0 * match.BALL_RADIUS_M  # bas du ballon sous lequel tout le ballon passe sous la barre
NOT_A_TOUCH = (trace.DUEL_EPAULE, trace.FAUTE, trace.PERTE, trace.HORS_JEU, trace.CONTOURNEMENT, trace.CROCHET)  # événements sans contact avec le ballon
ORIGINS = ("tir contré, cadré", "tir contré, hors cadre", "plongeon dans les pieds", "tir relâché ou repoussé", "claqué",
           "passe au gardien jamais touchée", "contrôle raté du gardien, ballon de son équipe", "contrôle raté du gardien, ballon adverse",
           "contrôle raté, autre", "passe ou dégagement", "remise en jeu", "conduite", "autre")


def crossing(ball, dt, players, now_s):
    """La ligne que ce ballon libre franchirait pendant ce pas si personne ne le touchait, ou None."""
    start, end = ball.position, ball.position + ball.velocity * dt
    out = exit_point(start, end)
    if out is None:
        return None
    line, point = out
    step = start.distance_to(end)
    exit_s = dt * start.distance_to(point) / step if step > 1e-9 else 0.0
    z = hauteur.step_height(ball.z, ball.vz, exit_s).z
    airborne = ball.z > 0.0 or ball.vz != 0.0
    ground_s = hauteur.step_height(ball.z, ball.vz, dt).first_contact_s
    before = []  # joueurs autorisés qui l'atteignent au plus tard sur la ligne ; en l'air, plafond du moteur (saut non tiré : sans écart)
    for entry, _, p in match._ball_contacts(start, end, dt, players, ball):
        at_s = entry * dt
        if at_s > exit_s or now_s < portee.can_touch_from_s(p, ball):
            continue
        if airborne:
            leave_s = match._exit_share(start, end, dt, p, match._reach_radius(p, ball)) * dt
            at_s = match._reach_instant(ball.z, ball.vz, match._jump_ceiling(p, ball, not ball.landed), at_s, leave_s, ground_s)
            if at_s is None or at_s > exit_s:
                continue
        before.append([p.name, p.team, p.poste, round(at_s, 3)])
    toucher = next((p for p in players if p.name == ball.last_toucher), None)
    return {"t": round(now_s, 1), "ligne": line, "x": point.x, "y": round(point.y, 2), "z": round(z, 2),
            "poteaux": line == "but" and abs(point.y - match.GOAL_CENTER_Y) < match.GOAL_WIDTH_M / 2.0, "sous": z < UNDER,
            "en l'air": airborne, "vitesse": round(ball.velocity.length(), 1), "toucheur": toucher.team if toucher else None,
            "poste": toucher.poste if toucher else None, "but de": "home" if point.x < PITCH_LENGTH_M / 2.0 else "away",
            "gardien à": round(min((p.position.distance_to(point) for p in players if p.poste == "GK"), default=99.0), 1),
            "gardien empêché": any(p.poste == "GK" and p.name == ball.last_toucher and now_s < portee.can_touch_from_s(p, ball)
                                   for p in players), "avant la ligne": before}


def last_touch(events) -> tuple[str, str | None]:
    """Dernier événement où le ballon a été touché : un duel d'épaule ou une faute n'en sont pas."""
    event = next((e for e in reversed(events) if e.kind not in NOT_A_TOUCH), None)
    return (event.kind, event.detail) if event is not None else ("?", None)


def direct_restart(events, toucher: str | None) -> str | None:
    """Genre de la remise en jeu d'où vient le ballon, si son tireur est le dernier à l'avoir touché : `REMISE`, ou, pour un
    coup franc, `REMISE` puis sa passe."""
    touches = [e for e in events[-12:] if e.kind not in NOT_A_TOUCH][-2:]
    if not touches or touches[-1].player != toucher:
        return None
    if touches[-1].kind == trace.REMISE:
        return touches[-1].detail
    if len(touches) == 2 and touches[-1].kind == trace.PASSE and touches[0].kind == trace.REMISE \
            and (touches[0].player, touches[0].detail) == (toucher, FREE_KICK):
        return FREE_KICK
    return None


def origin(row: dict, kind: str, detail, given, blocked, own_ball: bool) -> str:
    if kind == trace.CONTRE:
        return ORIGINS[0] if blocked and blocked[0] else ORIGINS[1]
    if kind == trace.PLONGEON:
        return ORIGINS[2]
    if kind == trace.ARRET:
        return "claqué" if detail == shooting.TIPPED else ORIGINS[3]
    if kind == trace.CONTROLE_RATE:
        return ORIGINS[8] if row["poste"] != "GK" else ORIGINS[6] if own_ball else ORIGINS[7]
    if given is not None and not given["touché"]:
        return ORIGINS[5]
    if kind == trace.REMISE:
        return ORIGINS[10]
    return {trace.PASSE: ORIGINS[9], trace.DEGAGEMENT: ORIGINS[9], trace.TOUCHE_LONGUE: ORIGINS[11]}.get(kind, "autre")


def frame(ball, players, now_s) -> list:
    """Ballon (x, y, z, vitesse), dernier toucheur, gardien le plus proche du ballon et joueur de champ le plus proche (nom,
    équipe, x, y, vitesse, empêché de jouer)."""
    out = [round(ball.position.x, 1), round(ball.position.y, 1), round(ball.z, 1), round(ball.velocity.length(), 1), ball.last_toucher]
    for keeper in (True, False):
        p = min((p for p in players if (p.poste == "GK") == keeper), key=lambda p: p.position.distance_to(ball.position), default=None)
        out.append(None if p is None else [p.name, p.team, round(p.position.x, 1), round(p.position.y, 1), round(p.velocity.length(), 1),
                                           now_s < portee.can_touch_from_s(p, ball)])
    return out


def own_net(ball, team: str) -> bool:
    """La passe, prolongée tout droit, entrerait-elle entre les poteaux de `team` ?"""
    goal_x = match._OPPONENT_GOAL["away" if team == "home" else "home"].x
    if (goal_x - ball.position.x) * ball.velocity.x <= 0.0:
        return False
    y = ball.position.y + ball.velocity.y * (goal_x - ball.position.x) / ball.velocity.x
    return abs(y - match.GOAL_CENTER_Y) < match.GOAL_WIDTH_M / 2.0


def play(i: int) -> dict:
    clubs, step, block, control = load_clubs(CLUBS_PATH, "Ligue 1"), match._step_loose_ball, match._blocked, match.attempt_control
    rows, shot, film, returns, keepers = [], {}, [], [], []  # `returns` : passes adressées au gardien par son équipe

    def blocked(ball, flight, *a, **k):
        done = block(ball, flight, *a, **k)
        if done:
            shot["dernier"] = [flight.on_target, flight.team]
        return done

    def attempt(player, velocity, *a, **k):
        done = control(player, velocity, *a, **k)
        if player.poste == "GK":
            shot["de son équipe"] = shot.get("passe") == player.team
            goal = match._OPPONENT_GOAL["away" if player.team == "home" else "home"]
            keepers.append([shot.get("passe") == player.team, round(velocity.length(), 1), round(player.position.distance_to(goal), 1), done])
        return done

    def loose(ball, dt, players, now_s, *a, **k):
        shot["passe"] = ball.last_pass_team
        if film and now_s - film[-1][0] > dt * 1.5:
            film.clear()  # une autre action
        film.append((now_s, frame(ball, players, now_s)))
        flying = ball.shot_flight is not None or ball.shot_for is not None
        keeper = next((p for p in players if p.name == ball.receiver and p.poste == "GK" and p.team == ball.last_pass_team), None)
        given = shot.get("rendu")
        if given is not None and now_s - given["fin"] > dt * 1.5:  # une autre action : cette passe est finie
            if given["suite"] == "en cours":
                given["suite"] = "interrompue"
            given = shot["rendu"] = None
        if keeper is not None and (given is None or given["passeur"] != ball.last_toucher):
            goal = match._OPPONENT_GOAL["away" if keeper.team == "home" else "home"]
            given = shot["rendu"] = {"t": round(now_s, 1), "passeur": ball.last_toucher, "gardien": keeper.name, "touché": False, "raté": False,
                                     "distance": round(ball.position.distance_to(keeper.position), 1), "vitesse": round(ball.velocity.length(), 1),
                                     "gardien à son but": round(keeper.position.distance_to(goal), 1), "vers son but": own_net(ball, keeper.team),
                                     "au plus près": 99.0, "vitesse du gardien": 0.0, "suite": "en cours", "fin": now_s}
            returns.append(given)
        live = given is not None and given["suite"] == "en cours" and not flying
        row = None if flying else crossing(ball, dt, players, now_s)
        events, kind, detail = len(ball.log.events), *last_touch(ball.log.events)
        direct = direct_restart(ball.log.events, ball.last_toucher)
        before = ball.last_toucher
        scored = step(ball, dt, players, now_s, *a, **k)
        new = [e.kind for e in ball.log.events[events:]]
        touched = ball.holder is not None or ball.last_toucher != before or any(n not in (*NOT_A_TOUCH, trace.BUT) for n in new)
        if given is not None:
            given["fin"] = now_s  # tant que le ballon reste libre
        if live:
            man = next((p for p in players if p.name == given["gardien"]), None)
            if man is not None:
                gap = man.position.distance_to(ball.position)
                if gap < given["au plus près"] and row is None:
                    given["au plus près"], given["vitesse du gardien"] = round(gap, 2), round(man.velocity.length(), 1)
            if touched:
                given["touché"] = ball.last_toucher == given["gardien"] or ball.holder == given["gardien"]
                given["raté"] = given["touché"] and ball.holder is None
                given["suite"] = "contrôlé" if ball.holder == given["gardien"] else "raté" if given["raté"] else "un autre joueur"
            elif row is not None:
                given["suite"] = "sorti ou entré sans être touché"
        if row is not None:
            row |= {"remise directe": direct, "laisse descendre": sorted(ball.let_drop), "issue": "but" if scored is not None else ball.restart.kind if ball.restart is not None
                    else "contrôlé" if ball.holder is not None else "en jeu", "touché": touched, "graine": i,
                    "origine": origin(row, kind, detail, given if live or (given and given["raté"] and given["gardien"] == before) else None,
                                      shot.get("dernier"), shot.get("de son équipe", False))}
            if row["poteaux"] or row["avant la ligne"]:
                row["film"] = [[round(t, 1), *f] for t, f in film[-40:]]
                if given is not None and (live or given["raté"]):
                    row["rendu"] = dict(given)
            rows.append(row)
        return scored
    match._step_loose_ball, match._blocked, match.attempt_control = loose, blocked, attempt
    try:
        random.seed(SEED + i)
        game = match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=90.0,
                                    tick_seconds=match.TICK_SECONDS)
    finally:
        match._step_loose_ball, match._blocked, match.attempt_control = step, block, control
    return {"match": i, "sorties": rows, "buts": game.home_goals + game.away_goals, "tirs": len(game.shots),
            "contre son camp": sum(g.own_goal for g in game.goals), "gardiens": keepers, "rendus": returns,
            "corners": sum(r.kind == "corner" for r in game.restarts)}


def interval(values: list[float], weights: list[float] | None = None) -> str:
    """Moyenne par match (ou rapport de sommes) et son intervalle à 95 %, matchs tirés avec remise."""
    rng, n = random.Random(205), len(values)

    def read(rows) -> float:
        bottom = sum(weights[r] for r in rows) if weights else len(rows)
        return sum(values[r] for r in rows) / bottom if bottom else float("nan")
    draws = sorted(read([rng.randrange(n) for _ in range(n)]) for _ in range(2000))
    return f"{read(range(n)):.2f} [{draws[49]:.2f} ; {draws[1949]:.2f}]"


def inside(row: dict) -> bool:
    return row["poteaux"] and row["sous"]


def refused(row: dict) -> bool:
    """Remise en jeu directe dont on ne marque pas : dans son propre but, ou une touche dans le but adverse (règle 6)."""
    return row["remise directe"] is not None and (row["toucheur"] == row["but de"] or row["remise directe"] == THROW_IN)


def goal_due(row: dict) -> bool:
    """Ballon que la règle du `L205` compte but : entré sous la barre, ni claqué, ni remise directe, ni joueur à portée avant."""
    return inside(row) and row["origine"] != "claqué" and not refused(row) and not row["avant la ligne"]


def load(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)["matchs"]


def count(games: list[dict], keep) -> list[int]:
    return [sum(1 for r in g["sorties"] if keep(r)) for g in games]


def read(path: str) -> None:
    games = load(path)
    print(f"{len(games)} matchs, graines {games[0]['match']} à {games[-1]['match']} ; par match, intervalle à 95 %")
    print("buts", interval([g["buts"] for g in games]), "| contre son camp", interval([g["contre son camp"] for g in games]),
          "| tirs", interval([g["tirs"] for g in games]), "| corners", interval([g["corners"] for g in games]))
    print("ballons libres qui franchissent une ligne", interval(count(games, lambda r: True)))
    print("entrés entre les poteaux, sous la barre, hors claqué", interval(count(games, lambda r: inside(r) and r["origine"] != "claqué")))
    print("  dont but selon la règle du L205 (personne à portée avant la ligne, remises directes refusées)", interval(count(games, goal_due)),
          "; contre son camp", interval(count(games, lambda r: goal_due(r) and r["toucheur"] == r["but de"] and r["origine"] != ORIGINS[0])))
    print("  dont remise en jeu directe", sum(count(games, lambda r: inside(r) and r["remise directe"] is not None)))
    for name in ORIGINS:
        got = count(games, lambda r, name=name: inside(r) and r["origine"] == name)
        if sum(got):
            issues = sorted({r["issue"] for g in games for r in g["sorties"] if inside(r) and r["origine"] == name})
            print(f"  {name} : {sum(got)}, {interval(got)} ; issues : {', '.join(issues)}")
    print("entre les poteaux, au-dessus de la barre", sum(count(games, lambda r: r["poteaux"] and not r["sous"])))
    for line, air in (("touche", False), ("but", False), ("touche", True), ("but", True)):
        keep = lambda r, line=line, air=air: r["ligne"] == line and r["en l'air"] == air and bool(r["avant la ligne"])  # noqa: E731
        got = [r for g in games for r in g["sorties"] if keep(r)]
        print(f"joueur qui pouvait toucher avant la ligne, {line}, ballon {'en l air' if air else 'au sol'} : {len(got)}, {interval(count(games, keep))}"
              f" ; touché par le moteur : {sum(r['touché'] for r in got)}")
    given = [r for g in games for r in g["rendus"]]
    print("passes adressées au gardien", interval([len(g["rendus"]) for g in games]))
    for name in sorted({r["suite"] for r in given}):
        got = [r for r in given if r["suite"] == name]
        print(f"  {name} : {len(got)} ({100 * len(got) / len(given):.1f} %), {interval([sum(r['suite'] == name for r in g['rendus']) for g in games])} ; "
              f"vers son but {100 * sum(r['vers son but'] for r in got) / len(got):.0f} %")
    for name in ("un autre joueur", "sorti ou entré sans être touché"):
        got = [r["au plus près"] for r in given if r["suite"] == name]
        if got:
            print(f"  {name} : au plus près du ballon, médiane {statistics.median(got):.1f} m")
    lost = [r for g in games for r in g["sorties"] if inside(r) and "rendu" in r]
    for name in ORIGINS[5:8]:
        got = [r for r in lost if r["origine"] == name]
        if got:
            show = lambda key, src=got: statistics.median(r["rendu"][key] for r in src)  # noqa: E731
            print(f"entrés, {name} : {len(got)} ; passe {show('distance'):.0f} m, {show('vitesse'):.0f} m/s, gardien à {show('gardien à son but'):.0f} m de son but, "
                  f"visée entre ses poteaux {sum(r['rendu']['vers son but'] for r in got)} ; au plus près {show('au plus près'):.1f} m à {show('vitesse du gardien'):.1f} m/s ; "
                  f"entrée à {statistics.median(r['vitesse'] for r in got):.1f} m/s, gardien à {statistics.median(r['gardien à'] for r in got):.1f} m, "
                  f"empêché de jouer {sum(r['gardien empêché'] for r in got)}")
    own = [k for g in games for k in g["gardiens"] if k[0]]
    print(f"contrôles du gardien sur un ballon de son équipe : {len(own) / len(games):.1f} par match, ratés {100 * sum(not k[3] for k in own) / len(own):.1f} %")


def compare(before: str, after: str) -> None:
    old, new = load(before), load(after)
    assert [g["match"] for g in old] == [g["match"] for g in new], "graines différentes"
    apart = lambda r: refused(r) or r["issue"] in (FREE_KICK, PENALTY)  # noqa: E731
    lines = {"C1, entré sous la barre, pas compté but, pas touché (hors remise directe refusée et retour à une faute laissée en avantage)":
             lambda r: inside(r) and not r["touché"] and r["issue"] != "but" and not apart(r),
             "C2, claqué compté but": lambda r: r["origine"] == "claqué" and r["issue"] == "but",
             "C3, ballon au sol sorti alors qu'un joueur pouvait le toucher avant la ligne":
             lambda r: bool(r["avant la ligne"]) and not r["en l'air"] and not r["touché"] and r["issue"] not in (FREE_KICK, PENALTY),
             "à relire un par un, ballon en l'air sorti, joueur sous lui avant la ligne":
             lambda r: bool(r["avant la ligne"]) and r["en l'air"] and not r["touché"],
             "remises directes refusées comptées but": lambda r: refused(r) and r["issue"] == "but"}
    for name, keep in lines.items():
        got = [r for g in new for r in g["sorties"] if keep(r)]
        print(f"{name} : avant {sum(count(old, keep))}, après {len(got)}")
        for r in got[:20]:
            print("   ", {k: v for k, v in r.items() if k != "film"})
    free = lambda games: count(games, lambda r: r["issue"] == "but")  # noqa: E731
    for name, a, b in (("C4, buts autres que sur ballon libre", [g["buts"] - f for g, f in zip(old, free(old))], [g["buts"] - f for g, f in zip(new, free(new))]),
                       ("buts sur ballon libre", free(old), free(new)),
                       *((name, [g[name] for g in old], [g[name] for g in new]) for name in ("buts", "contre son camp", "tirs", "corners"))):
        gap = [y - x for x, y in zip(a, b)]
        base, half = statistics.mean(a), 1.96 * statistics.stdev(gap) / len(gap) ** 0.5
        band = max(0.05 * base, half)
        print(f"{name} : {base:.2f} -> {statistics.mean(b):.2f}, écart {statistics.mean(gap):+.2f} [{statistics.mean(gap) - half:+.2f} ; {statistics.mean(gap) + half:+.2f}], "
              f"bande ± {band:.2f} : {'dans la bande' if abs(statistics.mean(gap)) <= band else 'HORS BANDE'}")


if __name__ == "__main__":
    if sys.argv[1] == "lire":
        read(sys.argv[2])
    else:
        compare(sys.argv[2], sys.argv[3])
