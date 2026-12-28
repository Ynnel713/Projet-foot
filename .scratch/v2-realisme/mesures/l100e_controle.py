"""Cas à la main de `l100e_sonde.py` : instant du contact, prix, duel, lectures atteignables (quelques secondes, aucun match)."""
import io
import math
import os
import random
import sys
from contextlib import redirect_stdout

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src"), os.path.dirname(os.path.abspath(__file__))]
import l100e_sonde as s  # noqa: E402
from v2engine.geometry import Vec2  # noqa: E402
from v2engine.movement import PlayerState  # noqa: E402

GOAL, AHEAD, STILL = Vec2(105.0, 34.0), Vec2(1.0, 0.0), Vec2(0.0, 0.0)
NAMES = ("Finishing", "Long Shots", "Composure", "Decisions", "Reflexes", "One on Ones", "Agility", "Anticipation", "Eccentricity", "Dribbling", "Pace", "Tackling", "Vision", "Passing")


def player(name, team, poste, x, y=34.0, velocity=STILL, down=0.0, **notes):
    return PlayerState(name, team, poste, Vec2(x, y), velocity, 70, 70, 70, Vec2(x, y), attributes={**dict.fromkeys(NAMES, 70), **{k.replace("_", " "): v for k, v in notes.items()}}, down_s=down)


# 1. contact. Gardien figé (déplacement neutralisé), ballon tenu au pied (touche sans avance) : calcul à la main, porteur à 5 m/s, gardien
#    4 m devant, notes 70, ballon devant lui de 0,46 m (rayon du joueur et du ballon) : réaction 0,32 s, plongeon 6,2 m/s, portée debout 1 m ;
#    portée atteinte quand 4 - r - 5 t <= 1 + 6,2 (t - 0,32) si la touche dure : t = (3 - r + 1,98) / 11,2, au dixième supérieur
holder, keeper = player("A", "home", "BU", 91.0, velocity=Vec2(5.0, 0.0)), player("G", "away", "GK", 95.0)
ahead = s.CONTROL_RADIUS_M
kept = s.movement.step, s.conduite.new_touch, s.conduite.touch_due
s.movement.step = lambda state, dt, *rest, **more: state if state.poste == "GK" else s.replace(state, position=state.position + state.velocity * dt)
s.conduite.new_touch = lambda carrier, now, ball, toward, foot: s.conduite.Touch(carrier.name, now, ball, AHEAD, 5.0, 0.0, 9.0, 0.0, foot)
reaction, reach, dive = s.shooting.keeper_profile(keeper, False)
by_hand = math.ceil((4.0 - ahead - reach + dive * reaction) / (5.0 + dive) * 10.0 - 1e-9) / 10.0
met = s.contact(holder, keeper, AHEAD, 10.0, 5.0)
print(f"gardien figé à 4 m, porteur à 5 m/s : contact à {met[0]:.1f} s ; à la main {by_hand:.1f} s")
assert math.isclose(met[0], by_hand, abs_tol=1e-9)
s.movement.step, s.conduite.new_touch, s.conduite.touch_due = kept
#    gardien qui bouge : parti de sa ligne, il s'avance et se décale : il atteint un attaquant que, figé, il n'atteindrait pas
far, line = player("A", "home", "BU", 88.0, 30.0), player("G", "away", "GK", 104.5, 36.0)
moving = s.contact(far, line, AHEAD, 14.0, 6.0)
s.movement.step = lambda state, *rest, **more: state if state.poste == "GK" else kept[0](state, *rest, **more)
frozen = s.contact(far, line, AHEAD, 14.0, 6.0)
s.movement.step = kept[0]
print("seul à 17 m, de côté, gardien parti de sa ligne :", moving, "; figé :", frozen)
assert moving is not None and frozen is None
assert s.contact(player("A", "home", "BU", 96.5), keeper, Vec2(-1.0, 0.0), 10.0, 5.0) is None, "il s'éloigne du but"
assert s.contact(holder, player("G", "away", "GK", 95.0, down=5.0), AHEAD, 10.0, 5.0) is None, "gardien au sol"
assert s.contact(player("A", "home", "BU", 85.0), keeper, AHEAD, 2.0, 5.0) is None, "il s'arrête avant"

# 2. loi 0 : la valeur du moteur, au bit près, sur 300 scènes tirées au hasard ; loi 1 : jamais au-dessus de la loi 0 quand la valeur est positive
rng, worst, seen = random.Random(1), 0.0, 0
for _ in range(300):
    who = player("A", "home", "BU", rng.uniform(75.0, 103.0), rng.uniform(18.0, 50.0), Dribbling=rng.randint(40, 95))
    guard = player("G", "away", "GK", min(104.5, who.position.x + rng.uniform(0.5, 5.0)), who.position.y + rng.uniform(-2.0, 2.0), down=rng.choice((0.0, 0.6)))
    field = [player(f"D{k}", "away", "DC", rng.uniform(80.0, 104.0), rng.uniform(20.0, 48.0)) for k in range(rng.randint(0, 3))]
    gene, share = s.pressure(who, field + [guard]), rng.choice((1.0, 0.6))
    kept_arrival, s.decision.arrival_s = s.decision.arrival_s, s.before_ground  # sans gardien transmis : la loi d'avant, sur les deux moteurs
    engine = [o.value for o in s.decision.dribble_options(who, field + [guard], gene, None, share)]
    s.decision.arrival_s = kept_arrival
    laws = [s.carry(who, field, guard, None, gene, share, law) for law in s.LAWS]
    worst = max([worst] + [abs(a - row[0]) for a, row in zip(engine, laws[0])])
    for now, price in zip(laws[0], laws[1]):
        assert (now[1] is None and price == now) or (now[1] is not None and (price[0] < now[0] or now[0] < 0.0))
        seen += now[1] is not None
    assert all(two[0] >= one[0] for one, two in zip(laws[1], laws[2]))
print(f"loi 0 contre moteur, plus grand écart : {worst:.1e} ; conduites au contact : {seen} sur 1 500")
assert worst == 0.0 and seen > 50

# 3. duel : seul à 14 m, gardien avancé à 5 m de sa ligne : aujourd'hui la voie est fermée ; dans la loi 2, elle vaut (1 - q) x la suite - q x la perte
for dribbling in (60, 70, 85):
    who, guard = player("A", "home", "BU", 96.0, Dribbling=dribbling), player("G", "away", "GK", 100.0)
    rows = [s.carry(who, [], guard, None, s.pressure(who, [guard]), 1.0, law)[0] for law in s.LAWS]
    print(f"seul à 9 m, gardien à 5 m de sa ligne, Dribbling {dribbling} : q {s.keeper_wins(who, guard):.2f} ; tout droit, lois 0, 1, 2 :",
          ", ".join(f"{r[0]:.3f}" for r in rows), "; marque", ", ".join(f"{r[2]:.2f}" for r in rows))
    assert rows[0][1] is None and rows[2][1] is not None and rows[2][0] > rows[0][0]


# 3 bis. gardien déjà au sol pour longtemps : voie fermée aujourd'hui, ouverte dans la loi 2, sans duel ; relevé vite, elle se referme
who = player("A", "home", "BU", 97.0)
for down, open_ in ((3.0, True), (0.0, False)):
    guard = player("G", "away", "GK", 100.0, 37.5, down=down)
    now, _, duel = (s.carry(who, [], guard, None, s.pressure(who, [guard]), 1.0, law)[0] for law in s.LAWS)
    print(f"gardien à 3,5 m de côté, au sol {down} s : tout droit, lois 0 et 2 : {now[0]:.3f}, {duel[0]:.3f} ; contact : {duel[1]}")
    assert (duel[0] > now[0] + 0.2 and duel[1] is None and duel[2] > 0.9) if open_ else duel[2] < 0.9


# 3 ter. même direction, contact seulement sous la loi 2 (il s'arrête avant aujourd'hui, il passe en force demain) : Q2 le compte, sans choix changé
who, guard = player("A", "home", "BU", 96.0), player("G", "away", "GK", 100.0)
options = s.decision.dribble_options(who, [guard], s.pressure(who, [guard]), None, 1.0, *((guard,) if s.LAW else ()))  # celles du moteur joué
straight = next(k for k, o in enumerate(options) if abs(o.point.y - 34.0) < 1e-9)
probe = s.Probe(1)
probe.state = (s.decision.PERCEPTION.getstate(), 5)
probe.on_choice(who, [who, guard], GOAL, guard, None, None, s.replace(options[straight], audit=(None, None, None, tuple(options[::-1]))),
                {k: 1000.0 * (k == straight) for k in range(5)})
c = probe.choices[0]
print(f"tout droit imposé : contact lois 0 et 2 : {c['contact'][0]:.2f}, {c['contact'][2]:.2f} ; y va {c['y va'][2]:.2f} ; choix changé {c['changé'][2]:.2f}")
assert c["contact"][0] == 0.0 and c["y va"][2] == 1.0 and c["changé"][2] == 0.0
assert math.isclose(c["y va"][2], c["contact"][2] - c["contact"][0] + c["évite"][2])


# 3 quater. deux passes vers le même joueur, la moins bonne est jouée : la sonde retrouve celle-là, et non la mieux classée
who, guard, mate = player("A", "home", "BU", 96.0), player("G", "away", "GK", 100.0), player("M", "home", "AG", 97.0, 44.0)
kept_options, played_worse = s.decision.evaluate_options, 0
best = s.replace(options[0], kind="pass", target=mate, point=None, value=0.90, seen_value=0.90)
worse = s.replace(best, value=0.88, seen_value=0.88, lofted=True)
s.decision.evaluate_options = lambda *args, **kwargs: [best, worse, *options]
for seed in range(40):
    probe = s.Probe(seed)
    s.decision.PERCEPTION.seed(seed)
    s.decision.evaluate_options, original = probe.evaluated(s.decision.evaluate_options), s.decision.evaluate_options
    action = probe.choose(s.decision.choose_action)(who, [who, guard, mate], GOAL, guard, None, None, {}, False, None, False)
    s.decision.evaluate_options = original
    assert probe.choices[0]["rejoué"], (seed, action)
    played_worse += action.kind == "pass" and action.lofted
s.decision.evaluate_options = kept_options
print(f"deux passes vers le même joueur : 40 choix sur 40 refaits, dont {played_worse} fois la moins bonne")
assert played_worse


# 4. lectures : chaque verdict atteignable, possession comptée une fois
def row(change, go):
    c = {"possession": 1, "s": 10.0, "rejoué": True, "joueur": "A", "face": True, "surface": True, "au sol": False, "q": 0.5, "geste": "dribble", "contact joué": 0.3, "tir": [0.0] * 3,
         "contact": [go / 2] * 8, "but_m": 9.0, "passé": 0.9 if go else 0.0, "au pied": [0.1, 0.3, 0.3 + go], "ombre au contact": 1.0, "changé": [0.0, change, change], "évite": [0.0, change, 0.0], "y va": [0.0, 0.0, go], "but": [0.1] * 3,
         "meilleur": ["shot", "shot", "dribble au contact"], "même meilleur": [True, True, False], "perdu": [0.0, 0.0, 0.1]}
    return {"moteur": s.OLD, "tirs": 1, "buts": 1, "buts au pied": 0, "écart de calcul": 0.0, "tirs seul face au gardien": 2, "plongeons": [[10.4, "raté", "G", "A", go < 0.1, True, False, "D", 10.0, False, False], [50.0, "capté", "G", "B", False, False, False, "A", None, True, False]], "décisions": [c, c, {**c, "possession": 2}]}


assert math.isclose(s.once(row(0.5, 0.0), "changé", 1), 0.75 + 0.5)
assert s.followed(row(0, 0), row(0, 0)["décisions"][0], 0.7) and not s.followed(row(0, 0), row(0, 0)["décisions"][0], 0.3)
head = ["BON", "LOI 2 LISIBLE", "EXCÈS EN CONTRÔLE", "NON TRANCHÉ", "PORTEUR L30", "EXCÈS ÉTABLI", "EXCÈS ÉTABLI, QUEL QUE SOIT LE CLASSEMENT"]  # 1 plongeon A, 1 plongeon D par match
low = "SOUS LE PLAFOND"
for change, go, words in ((0.9, 0.9, ("POSITIF", "POSITIF", "TROP FRÉQUENT", "TROP FRÉQUENT", "PAS DE DIFFÉRENCE ÉTABLIE", "PROPRIÉTAIRE")),
                          (0.6, 0.2, ("POSITIF", "POSITIF", "SOUS LE PLAFOND", low, "PAS DE DIFFÉRENCE ÉTABLIE", "PROPRIÉTAIRE")),
                          (0.0, 0.0, ("NÉGATIF", "NÉGATIF", low, low, "PAS DE DIFFÉRENCE ÉTABLIE", "le choix pèse moins")),
                          (0.12, 0.03, ("AMBIGU", "AMBIGU", low, low, "PAS DE DIFFÉRENCE ÉTABLIE", "le choix pèse moins"))):
    with redirect_stdout(io.StringIO()) as out:
        s.read([row(change, go)] * 20)
    found = [line.split("=> " if "=> " in line else "VERDICT : ")[1].strip() for line in out.getvalue().splitlines() if "=> " in line or "VERDICT : " in line][1:]
    found = [w for w in found if w != "AMBIGU" or change]  # aucun cas : pas d'intervalle
    assert found == head + list(words), (change, go, found)
far = row(0.1, 0.1)  # aucun plongeon prévu, aucun plongeon A : partie loi 2 non lue, D-105 inchangée
far["plongeons"] = [[70.0, "raté", "G", "A", False, False, False, "D", 60.0, False, False]] * 2
with redirect_stdout(io.StringIO()) as out:
    s.read([far] * 20)
assert all(word in out.getvalue() for word in ("LOI 2 NON LUE", "D-105 INCHANGÉE", "EXCÈS ÉTABLI"))
print("possession comptée une fois, plongeon qui suit, classes, chaque lecture atteinte : bons")
