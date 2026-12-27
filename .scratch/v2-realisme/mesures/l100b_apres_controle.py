"""Contrôles de `l100b_apres.py` sur des cas à la main, sans match."""
import os
import random
import sys
from types import SimpleNamespace

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.getcwd(), os.path.join(os.getcwd(), "src")]
import l100b_apres as s
from tests.scenes import player
from v2engine import gardien, shooting
from v2engine.geometry import Vec2

F, P = gardien.FACE_A_FACE, gardien.PLACEMENT
A, B = SimpleNamespace(name="A"), SimpleNamespace(name="B")
# critère 5 : (suite d'états et de porteurs, passages attendus) ; `None` : ballon mort, sans porteur adverse ou autre état
for steps, expected in (("FPF", 1), ("PFP", 1), ("FPFP", 2), ("FPPF", 0), ("FFF", 0), ("F-F", 0), ("FP-PF", 0)):
    probe = s.Probe()
    for c in steps:
        probe.track("G", {"F": F, "P": P, "-": None}[c], A if c != "-" else None)
    assert probe.flips == expected, (steps, probe.flips)
probe = s.Probe()
for state, holder in ((F, A), (P, B), (F, A)):
    probe.track("G", state, holder)
assert probe.flips == 0
print("critère 5 : passages comptés comme attendu, porteur différent et ballon mort exclus")

# critère 4 : portée debout de la sonde = celle du moteur, bornes comprises
for note in (40, 60, 75, 85, 99):
    keeper = player("G", "away", 101.0, 34.0, "GK", **{"One on Ones": note, "Reflexes": 70})
    assert abs(s.standing(note) - shooting.keeper_profile(keeper, True)[1]) < 1e-9, note
print("critère 4 : portée debout 60 / 85 :", round(s.standing(60), 4), "/", round(s.standing(85), 4))

# critère 4 : une meilleure note baisse la chance de but ; un tir qui passe à 1 m du gardien, juste après sa réaction, distingue 60 et 85
goal, shooter = Vec2(105.0, 34.0), player("A", "home", 93.0, 34.0, "BU")
keeper = player("G", "away", 102.0, 34.0, "GK", **{"One on Ones": 70, "Reflexes": 70, "Agility": 65})
low, high = s.noted_chances(shooter, goal, keeper, [keeper], [])
assert low > high, (low, high)
reach = [shooting.keeper_reach_m(0.30, 0.0, 0.32, s.standing(note), 6.0) for note in s.NOTES]
assert reach[0] < 1.0 < reach[1], reach
print(f"critère 4 : tireur à 12 m, chance de but {low:.3f} contre 60, {high:.3f} contre 85 ; tir à 1,0 m du gardien : manqué à 60, arrêté à 85")

# contrôle du profil : gardien au sol, instant du moteur (pas x durée) contre celui de la sonde (minutes x 60), au dernier chiffre près
differ = 0
for i in range(1, 54000):
    a, b = i * 0.1, (i * 0.1 / 60.0) * 60.0
    if a != b:
        p, q = (shooting.keeper_profile(gardien.on_the_ground(keeper, {"G": a + 0.7}, t), True) for t in (a, b))
        differ += p != q
        assert s.same_profile(p, q)
        if differ > 20:
            break
assert differ and not s.same_profile((0.3, 1.0, 6.0), (0.3, 1.01, 6.0)) and not s.same_profile(None, (0.3, 1.0, 6.0))
print("contrôle du profil : arrondis admis, vraie différence refusée")

# lecture : série identique à elle-même (écarts nuls) puis série modifiée dans le mauvais sens (chaque critère doit pouvoir manquer)
rng = random.Random(5)


def fake(speed, still, kept, edge, flips, shots):
    rows = []
    for i in range(60):
        lus = []
        for _ in range(3):
            e = rng.uniform(-1, 1)
            lus.append({"vitesse": 0.5 if rng.random() < still else 4.0, "erreur de côté": e, "de côté": kept * e + rng.gauss(0, 0.1), "profondeur": 5.0,
                        "visée": 4.0, "distance": 14.0, "selon la note": [0.3 + edge * rng.uniform(0.5, 1.5), 0.3], "dépassé": False, "au sol": False, "issue": "but", "chance": 0.3})
        judged = [{"arrêt": u < 0.4, "rejeu": u < 0.4, "notes": [u < 0.4, u < 0.5], "profil": True} for u in (rng.random() for _ in range(4))]
        rows.append({"graine": i, "tirs": shots + rng.randint(-2, 2), "buts": 5, "épisodes": 16, "pas": [[speed + rng.gauss(0, 0.2), 1.0]] * 5, "tirs lus": lus,
                     "jugés": judged, "passages": flips + (rng.random() < 0.1), "bascules": 3, "décisions": [{"tir": True, "écart lu": 0.0, "loin": False}]})
    return rows


base = fake(1.5, 0.97, 0.9, 0.05, 0, 30)
print("\n--- bon correctif : tout tenu attendu")
s.read(base, fake(4.0, 0.75, 0.9, 0.05, 0, 30))
print("\n--- mauvais correctif : 1, 2, 3, 4, 5 manqués et tirs en alerte attendus")
s.read(base, fake(1.4, 0.45, 0.3, 0.03, 2, 40))
print("\n--- One on Ones affaibli de 15 % : à cheval attendu")
s.read(base, fake(4.0, 0.75, 0.9, 0.0425, 0, 30))
