"""L100e, garde « seul à 8 m », M1 : la conduite qui passe le gardien marque-t-elle aussi souvent que la loi le dit, et que le tir ?
Règle : fiche L100e, « Garde permanente en échec », écrite avant. Porteur arrêté à 8 m dans l'axe, notes neutres, gardien à 1 m puis 2 m de sa
ligne ; le moteur joue 4 s. Bras, mêmes graines : (a) premier choix forcé, tir ; (b) conduite droit au but tenue à chaque choix jusqu'au premier
plongeon, puis jeu libre ; (c) comme (b), sans choc tant que le gardien est au sol ; (i) information, sans verdict : seul le premier choix est la
conduite. Mesure : but de son équipe. Chance prévue : celle de la loi au premier choix, (1 - q) x garder le ballon ; pour (a), celle du premier tir
seulement, alors que les buts comptent aussi les rebonds (biais minime). Trois issues par écart (fiche) : TENU, AMBIGU, MANQUÉ.

  python l100e_garde_m1.py [N]          (1 000 graines, à partir de 0 ; au plus une extension, à 4 000, si une issue est ambiguë)
"""
import os
import random
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src"), os.path.dirname(os.path.abspath(__file__))]
import l100e_sonde as s  # noqa: E402
import tests.scenes as scenes  # noqa: E402
from tests.scenes import Scene, player, run, seed_scene  # noqa: E402
from v2engine import match  # noqa: E402

LIMIT = 0.10  # seuil du critère 1c
ARMS, SECONDS = ("a", "b", "c", "i"), 4.0


def one(job: tuple[int, float, str]) -> dict:
    seed, line_m, arm = job
    holder, keeper = player("Buteur", "home", 97.0, 34.0, "BU"), player("Gardien", "away", 105.0 - line_m, 34.0, "GK")
    holder.facing, keeper.facing = s.Vec2(1.0, 0.0), s.Vec2(-1.0, 0.0)
    scene = Scene.full([holder, keeper], holder="Buteur")
    scene.ball.log = match.EventLog([])
    forced, choose, collide = {}, match.choose_action, scenes._resolve_player_collisions

    def first(who, players, goal, guard, *args, **kwargs):
        action = choose(who, players, goal, guard, *args, **kwargs)
        dived = any(e.kind == match.PLONGEON for e in scene.ball.log.events)
        if who.name != "Buteur" or dived or (forced and arm in "ai"):
            return action
        options = [o for o in action.audit[3] if o.kind == ("shot" if arm == "a" else "dribble")]
        option = max(options, key=lambda o: o.value if arm == "a" else (o.point - who.position).normalized().x)
        if forced:
            return s.decision.replace(option, audit=action.audit)
        rows = s.carry(who, [], guard, None, s.pressure(who, [guard]), 1.0, 2)
        chance = s.shooting.occasion_quality(who, goal, guard, [guard], []) if arm == "a" else rows[0][2]
        forced.update(prévu=chance, valeur=option.value, dehors=arm != "a" and option.point.x > 105.0, instant=scene.now_s)
        return s.decision.replace(option, audit=action.audit)

    def apart(players):
        down = scene.ball.down_until_s.get("Gardien", 0.0) > scene.now_s
        if down and players[0].position.distance_to(players[1].position) < players[0].radius_m + players[1].radius_m:
            forced["corps"] = True
            if arm == "c":
                return []
        return collide(players)
    match.choose_action, scenes._resolve_player_collisions = first, apart
    try:
        seed_scene(seed)
        run(scene, SECONDS, until=lambda sc: sc.scored is not None)
    finally:
        match.choose_action, scenes._resolve_player_collisions = choose, collide
    kinds = [(e.kind, e.detail) for e in scene.ball.log.events]
    dives = [d for k, d in kinds if k == match.PLONGEON]
    return {**forced, "but": scene.scored == "home", "plongeon": dives[0] if dives else None, "tir": any(k == match.TIR_EVENT for k, _ in kinds),
            "fin": "but" if scene.scored == "home" else kinds[-1][0] if kinds else "rien"}


def judge(gap: tuple, beat: tuple) -> str:
    """Prévu moins buts : manqué si tout l'intervalle dépasse + 0,10, tenu s'il est tout en dessous. Buts moins ceux du tir : manqué si tout
    l'intervalle est sous 0, tenu s'il est tout au-dessus de - 0,10. Entre les deux : ambigu."""
    if gap[1] > LIMIT or beat[2] < 0.0:
        return "MANQUÉ"
    return "TENU" if gap[2] < LIMIT and beat[1] > -LIMIT else "AMBIGU"


def whole(*places: str) -> str:
    return next((v for v in ("MANQUÉ", "AMBIGU") if v in places), "TENU")


def interval(values: list[float]) -> tuple[float, float, float]:
    n, rng = len(values), random.Random(1)
    boots = sorted(sum(rng.choices(values, k=n)) / n for _ in range(4000))
    return sum(values) / n, boots[100], boots[-101]


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    found = {}
    with ProcessPoolExecutor(int(os.environ.get("L100E_PROCESSUS", "4"))) as pool:
        for line_m in (1.0, 2.0):
            arms = {arm: list(pool.map(one, [(k, line_m, arm) for k in range(n)], chunksize=20)) for arm in ARMS}
            print(f"GARDIEN À {line_m:.0f} m DE SA LIGNE, {n} graines par bras")
            for arm, name in zip(ARMS, ("(a) tir", "(b) conduite tenue", "(c) conduite tenue, sans choc avec le gardien au sol", "(i) conduite au premier choix seulement")):
                rows = arms[arm]
                assert all("prévu" in r for r in rows) and (arm == "a" or all(r["dehors"] for r in rows)), "premier choix non forcé, ou conduite qui n'entre pas dans le but"
                won = [r for r in rows if r["plongeon"] == match.DIVE_MISSED]
                print(f"  {name} : valeur {rows[0]['valeur']:.3f} ; prévu {rows[0]['prévu']:.3f} ; buts {sum(r['but'] for r in rows) / n:.3f} ; premier plongeon",
                      dict(Counter(r["plongeon"] for r in rows)), f"; gardien battu {len(won)}, dont but {sum(r['but'] for r in won)}, tir {sum(r['tir'] for r in won)},"
                      f" choc avec lui au sol {sum(r.get('corps', False) for r in won)} ; fins sans but après l'avoir battu", dict(Counter(r["fin"] for r in won if not r["but"])))
            gap = {arm: interval([r["prévu"] - r["but"] for r in arms[arm]]) for arm in ARMS}
            beat = {arm: interval([x["but"] - y["but"] for x, y in zip(arms[arm], arms["a"])]) for arm in "bci"}
            for arm in ARMS:
                print(f"  prévu moins buts ({arm}) : {gap[arm][0]:+.3f} [{gap[arm][1]:+.3f} ; {gap[arm][2]:+.3f}]" + ("" if arm == "a" else f" ; buts ({arm}) moins (a) : {beat[arm][0]:+.3f} [{beat[arm][1]:+.3f} ; {beat[arm][2]:+.3f}]"))
            shock = interval([x["but"] - y["but"] for x, y in zip(arms["c"], arms["b"])])
            print(f"  rôle du choc, buts (c) moins (b) : {shock[0]:+.3f} [{shock[1]:+.3f} ; {shock[2]:+.3f}]  => {'ÉTABLI' if shock[1] > 0.0 else 'NON ÉTABLI'}")
            found[line_m] = {arm: judge(gap[arm], beat[arm]) for arm in "bc"} | {"choc": shock[1] > 0.0}
            print("  verdicts :", found[line_m])
    main, bare = (whole(*(f[arm] for f in found.values())) for arm in "bc")
    fix = main == "MANQUÉ" and bare != "MANQUÉ" and all(f["choc"] for f in found.values() if f["b"] == "MANQUÉ")
    print(f"M1 : {main} ; bras sans choc : {bare} ; correction du corps au sol permise : {'oui' if fix else 'non'}")
