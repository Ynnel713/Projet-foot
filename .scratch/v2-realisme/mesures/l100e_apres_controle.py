"""Cas à la main du lecteur `l100e_apres.py` et du critère 5 (`l100e_sonde.outcome`) : chaque critère peut être tenu et manqué (aucun match)."""
import io
import json
import os
import sys
import tempfile
from contextlib import redirect_stdout
from types import SimpleNamespace

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src"), os.path.dirname(os.path.abspath(__file__))]
import l100e_apres as a  # noqa: E402
import l100e_sonde as s  # noqa: E402

m, a.DRAWS = s.match, 100  # contrôle : peu de tirages suffisent
event = lambda kind, team, **more: SimpleNamespace(**{"kind": kind, "team": team, "detail": "", "other": None, **more})  # noqa: E731
missed = event(m.PLONGEON, "away", detail=m.DIVE_MISSED)
for after, wanted in (
        ([event(m.TIR_EVENT, "home")], True), ([event(m.BUT, "home")], True), ([event(m.PASSE, "home"), event(m.TIR_EVENT, "home")], True),
        ([event(m.TACLE_CONTRE, "home"), event(m.PASSE, "home"), event(m.TIR_EVENT, "home")], True),
        ([event(m.PERTE, "home"), event(m.TIR_EVENT, "home")], False), ([event(m.PASSE, "away"), event(m.TIR_EVENT, "home")], False),
        ([event(m.TOUCHE_LONGUE, "home", other="Défenseur"), event(m.TIR_EVENT, "home")], False),
        ([event(m.TOUCHE_LONGUE, "home"), event(m.TIR_EVENT, "home")], True),
        ([event(m.REMISE, "home"), event(m.TIR_EVENT, "home")], False), ([event(m.TIR_EVENT, "away")], False),
        ([event(m.PLONGEON, "away", detail=m.DIVE_MISSED), event(m.TIR_EVENT, "home")], True),
        ([event(m.PLONGEON, "away", detail="capté"), event(m.TIR_EVENT, "home")], False), ([], False)):
    assert s.outcome([event(m.TIR_EVENT, "home"), missed, *after], missed) is wanted, [e.kind for e in after]
print("critère 5 : 13 suites de plongeon, toutes bien classées")


at = lambda second, kind, team, **more: event(kind, team, minute=second / 60.0, **more)  # noqa: E731
for after, wanted in (
        ([at(12, m.BUT, "home")], True), ([at(10, m.TIR_EVENT, "home"), at(11, m.TIR_EVENT, "home"), at(12, m.BUT, "home")], True),
        ([at(11, m.PLONGEON, "away", detail=m.DIVE_MISSED), at(13.9, m.BUT, "home")], True), ([at(9.9, m.PERTE, "away"), at(10, m.PERTE, "away"), at(12, m.BUT, "home")], True),
        ([at(15, m.BUT, "home")], False), ([at(12, m.BUT, "away")], False), ([at(11, m.PERTE, "home"), at(12, m.BUT, "home")], False),
        ([at(11, m.REMISE, "home"), at(12, m.BUT, "home")], False), ([at(11, m.PASSE, "away"), at(12, m.BUT, "home")], False),
        ([at(11, m.PLONGEON, "away", detail="capté"), at(12, m.BUT, "home")], False), ([at(9, m.BUT, "home")], False), ([], False)):
    assert s.scores(after, "home", 10.0) is wanted, [(e.kind, e.minute * 60.0) for e in after]
print("critère 2d : 12 suites de décision, toutes bien classées")


def choice(at: bool, rank: int = 1, passe: bool = False, old: bool = False, when: float = 10.0) -> dict:
    return {"possession": rank, "contact joué": 0.3 if at else None, "passe": passe, "loi 0 au contact": old, "s": when, "joueur": "A", "rejoué": True, "face": True, "but_m": 8.0, "gardien": [102.0, 34.0], "but en 4 s": True,
            "passé": 0.9, "contact": [0.0, 0.0, 0.1, 0.2, 0.1, 0.1, 0.3, 0.1]}


row = lambda *choices: {"décisions": list(choices)}  # noqa: E731
for flags, wanted in (("101", 1), ("1001", 1), ("0110", 0), ("11", 0), ("10", 0), ("01010", 1), ("", 0)):
    assert a.hesitates({"suites": [[f == "1" for f in flags]]}) == wanted, flags
assert a.hesitates({"suites": [[True, False], [True]]}) == 0, "deux possessions"
assert a.contacts(row(choice(True), choice(True), choice(True, 2), choice(False, 3))) == 2
assert a.beating(row(choice(True, 1, True), choice(True, 2, True, True), choice(True, 3), choice(False, 4))) == 1
far, crowd = choice(True) | {"but_m": 10.1}, choice(True) | {"face": False}
assert [c["s"] for c in a.alone(row(far, crowd, choice(True, when=11.0), choice(True, when=12.0), choice(False, 2, when=13.0)))] == [11.0, 13.0]
assert a.close(row(far, crowd)) == 0 and a.close(row(far, choice(True), choice(True, 2))) == 2
print("critères 2 et 4 : possessions au contact, passages et hésitations bien comptés")


def dive(at: float, who: str, detail: str, q: float, goal: bool = False, chain: bool = False) -> list:
    """Champs de `l100e_sonde.play` : instant, issue, gardien, porteur, but, tir et perte en 3 s, classe, décision, première, perte avant, q, suite."""
    return [at, detail, "G", who, goal, False, False, "D", at - 0.2, False, False, q, chain]


def after_(seed: int) -> dict:
    """Nouveau moteur, tout bon : un passage choisi (possession 1), gardien battu une fois sur deux comme prévu, but 9 fois sur 10."""
    c = choice(True, 1, True)
    return {"graine": seed, "moteur": "neuf", "empreinte": "x", "sans sonde": "x", "écarts": [0, 10, 0], "décisions": [c, choice(False, when=12.0)], "suites": [[True, False]],
            "plongeons": [dive(10.2, "A", "capté" if seed % 2 else a.MISSED, 0.5, seed % 20 != 0, seed % 4 == 0)],
            "tirs": 30, "buts": 5, "buts au pied": 1, "tirs seul face au gardien": 6}


def before_(seed: int) -> dict:
    return after_(seed) | {"moteur": a.OLD, "décisions": [choice(True), choice(True, 2)], "suites": []}


def run(change=lambda r: None, old=lambda r: None) -> str:
    rows = [before_(k) for k in range(200)], [after_(k) for k in range(200)]
    for r in rows[0]:
        old(r)
    for r in rows[1]:
        change(r)
    with tempfile.TemporaryDirectory() as folder:
        paths = [os.path.join(folder, f"{k}.json") for k in range(2)]
        for path, some in zip(paths, rows):
            json.dump(some, open(path, "w", encoding="utf-8"))
        out = io.StringIO()
        with redirect_stdout(out):
            a.main(*paths)
    return out.getvalue()


assert "aucun critère manqué" in run(), run()
contact = lambda *values: lambda r: [c.update(contact=[0.0, 0.0, 0.1, *values, 0.1]) for c in r["décisions"]]  # noqa: E731
alter = lambda **more: lambda r: r.update(more)  # noqa: E731
one = lambda k, value: lambda r: r["plongeons"][0].__setitem__(k, value)  # noqa: E731
CASES = {
    "1a": [one(11, 0.3), one(11, 0.7)],  # dans un sens, dans l'autre
    "1b": [lambda r: r["plongeons"][0].__setitem__(3, "un autre")],
    "1c": [one(4, False)],
    "2a": [lambda r: (r["décisions"].append(choice(True, 2, True, True, 12.0)), r.update({"tirs seul face au gardien": 12}))],
    "2b": [alter(**{"tirs seul face au gardien": 3})],
    "2c": [lambda r: r["décisions"][0].update({"loi 0 au contact": True})],
    "2d": [lambda r: [c.update({"but en 4 s": r["graine"] % 2 == 0}) for c in r["décisions"]]],
    "3": [contact(0.1, 0.2, 0.1, 0.2), contact(0.2, 0.1, 0.2, 0.1)],  # One on Ones seul à l'envers, puis Dribbling seul
    "4": [alter(suites=[[True, False, True]])],
    "5": [one(12, False)],
    "6 (buts)": [alter(buts=7)]}
for number, changes in CASES.items():
    found = [run(change).splitlines()[-1].split(" : ")[-1] for change in changes]
    print(f"défaut fabriqué {number} : manqués", found)
    assert set(found) == {number}, number
few = run(lambda r: (r["décisions"][0].update({"passe": r["graine"] < 40}), one(4, False)(r)))
assert "sous 30 cas" in few and "1c" not in few.splitlines()[-1]
rare = run(lambda r: [c.update({"but en 4 s": False, "face": r["graine"] < 20}) for c in r["décisions"]])
assert "(sous 30 : rapporté)" in rare and "2d" not in rare.splitlines()[-1]
certain = run(lambda r: (one(1, "capté")(r), one(11, 1.0)(r))).splitlines()[-1]
assert "6 (capté)" in certain, certain
for change, old in ((lambda r: None, alter(écarts=[1, 10, 0])), (alter(écarts=[3, 10, 1]), lambda r: None), (alter(**{"sans sonde": "y"}), lambda r: None)):
    assert run(change, old).splitlines()[-1] == "RÉSULTAT : SÉRIE NON LUE, SONDE REFUSÉE"
assert "SONDE REFUSÉE" not in run(alter(écarts=[3, 10, 0])), "des valeurs différentes, mais la même meilleure direction"
print("1c sous 30 cas : rapporté ; issue presque certaine : arrêt ; sonde refusée : série non lue : bons")
