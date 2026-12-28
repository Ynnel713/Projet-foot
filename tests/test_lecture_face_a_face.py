"""Lecture des face-à-face de la porte 3 (lot v2-realisme/L106) : issues, situations, règles G1, G3 et D-113, sur des relevés écrits à la main."""

from __future__ import annotations

import pytest

from scripts import lecture_face_a_face as lf
from v2engine import shooting


def _save(**kw):
    return {"issue": "capté", "suite": "gardien", "cote": "axe", "z": 1.0, "epaule": 1.5, "tir_apres": False} | kw


def _shot(**kw):
    return {"joueur": "att", "gardien": "gk", "minute": 1.0, "face": True, "arrete": True, "au_sol": False, "depasse": False, "but_m": 12.0,
            "gardien_m": 6.0, "profondeur_m": 5.0, "visee_m": 5.0, "bissectrice_m": 0.2, "angle_but": 30.0, "angle_libre": 12.0, "issue": "but",
            "arret": None, "reaction": None, "montant": False, "montant_suite": None, "tete": False,
            "notes": {"One on Ones": 70.0, "Positioning": 70.0, "Finishing": 70.0, "Composure": 70.0}} | kw


def _face(**kw):
    return {"porteur": "att", "gardien": "gk", "face": True, "issue": "passe", "detail": None, "direction": "latérale", "fin_s": 61.0, "face_s": 60.0,
            "traverse_m": None, "traverse_s": None, "sur_ligne": False, "gestes_gardien": 0, "gestes_defenseur": 0, "gestes_reussis": 0, "plonge": False, "au_sol": False,
            "plongeon_rate": False} | kw


def _match(i=0, faces=(), shots=(), dives=(), whims=()):
    return {"graine": i, "possessions": list(faces), "tirs": list(shots), "plongeons": list(dives), "sorties": list(whims), "penaltys": 0, "buts": 0}


@pytest.mark.parametrize("shot, expected", [
    (_shot(issue="capté", arret=_save()), "capté"),
    (_shot(issue="repoussé", arret=_save(issue="repoussé")), "repoussé dans l'axe"),
    (_shot(issue="claqué", arret=_save(issue="claqué", cote="latéral")), "repoussé de côté"),
    (_shot(issue="claqué", arret=_save(issue="claqué", suite="corner")), "dévié en corner"),
    (_shot(issue="contré"), "tir à côté, contré ou montant"),
])
def test_issue_of_a_shot(shot, expected):
    assert lf.outcome(_match(shots=[shot]), _face(issue="tir : sans but", tir=0)) == expected


def test_other_issues():
    assert lf.outcome(_match(), _face(issue="tir : but", tir=0)) == "but"
    dive = _save(porteur="att", s=61.1, issue="repoussé", cote="latéral")
    assert lf.outcome(_match(dives=[dive]), _face(issue="ballon pris par le gardien")) == "repoussé de côté"
    assert lf.outcome(_match(dives=[dive | {"s": 70.0}]), _face(issue="ballon pris par le gardien")) == "capté"  # autre plongeon
    assert lf.outcome(_match(), _face(issue="faute du gardien")) == "faute du gardien"
    assert lf.outcome(_match(), _face(issue="ballon pris par un défenseur")) == "ballon perdu, faute d'un défenseur ou autre"


def test_situations():
    assert lf.situation(_shot(depasse=True, gardien_m=2.0)) == "gardien dépassé"
    assert lf.situation(_shot(gardien_m=4.0)) == "gardien avancé au contact"
    assert lf.situation(_shot(profondeur_m=2.0)) == "gardien sur sa ligne"
    assert lf.situation(_shot()) == "gardien avancé, à distance"


@pytest.mark.parametrize("change, counted", [({}, True), ({"traverse_m": 3.0}, False), ({"sur_ligne": True}, False), ({"gestes_gardien": 1}, False),
                                             ({"plonge": True}, False), ({"au_sol": True}, False), ({"traverse_m": None}, False)])
def test_d113(change, counted):
    assert lf.unpunished(_face(traverse_m=1.0) | change) is counted


def test_gestures_are_given_with_their_success(capsys):
    lf.read([_match(i, [_face(gestes_defenseur=2, gestes_reussis=1), _face()], [_shot(), _shot(arrete=False)]) for i in range(10)], 1)
    text = capsys.readouterr().out
    assert "2.00 [2.00 ; 2.00]" in next(x for x in text.splitlines() if "gestes contre un défenseur" in x)
    assert "50.00 %" in next(x for x in text.splitlines() if "dont réussis" in x) and "(10 sur 20)" in text


def test_unexpected_exits_count_only_the_keepers_who_go(capsys):
    whims = [{"sort": True, "suite": "attaque", "tir_apres": True}, {"sort": True, "suite": "gardien", "tir_apres": False},
             {"sort": False, "suite": "attaque", "tir_apres": True}]
    lf.read([_match(i, [_face()], [_shot(), _shot(arrete=False)], whims=whims) for i in range(10)], 1)
    lines = capsys.readouterr().out.splitlines()
    line = lambda label: next(x for x in lines if label in x)  # noqa: E731
    assert "3.00" in line("occasions, par match") and "2.00" in line("il tente sa chance, par match")
    assert "(10 sur 20)" in line("joué ensuite par : attaque") and "(10 sur 20)" in line("tir de l'attaque dans les 5 s  ")


def test_nothing_to_read_gives_no_verdict(capsys):
    lf.read([_match(i) for i in range(5)], 1)
    text = capsys.readouterr().out
    assert "AUCUN TIR LU" in text and "AUCUN FACE-À-FACE LU" in text and "MANQUÉ" not in text and "REFUS" not in text


def test_d116_wants_a_dive_above_the_shoulder():
    dive = _shot(reaction=shooting.KEEPER_DIVE)
    assert lf.high_dive(_save(z=1.6), dive) and not lf.high_dive(_save(z=1.5), dive) and not lf.high_dive(_save(z=None), dive)
    assert not lf.high_dive(_save(z=1.6), _shot(reaction=None))


def test_read_applies_the_written_rules(capsys):
    good = [_match(i, [_face(), _face(issue="tir : but", tir=0)], [_shot(), _shot(arrete=i % 4 == 0)]) for i in range(40)]
    kept = lf.read(good, 1)
    text = capsys.readouterr().out
    assert kept["G1"][0] == pytest.approx(0.625) and kept["passe"][0] == kept["but"][0] == 0.5
    assert text.count("=> TENU") == 2 and "QUESTION" not in text
    bad = [_match(i, [_face(issue="tir : but", tir=0, traverse_m=1.0, traverse_s=60.0)], [_shot(arrete=i % 2 == 0)]) for i in range(40)]
    lf.read(bad, 1)
    text = capsys.readouterr().out
    assert "=> MANQUÉ" in text and "REFUS DU LOT" in text and "QUESTION AU PROPRIÉTAIRE" in text


def test_intervals_draw_whole_matches():
    t = lf.Table([_match(i, [_face()] * (i % 3)) for i in range(30)])
    value, low, high, top, under = t.value(lambda r: len(r["possessions"]))
    assert (value, top, under) == (1.0, 30, 30) and 0.6 < low < 1.0 < high < 1.4
    assert t.value(lambda r: 1, lambda r: 0)[0] != t.value(lambda r: 1, lambda r: 0)[0]  # rien à lire : « nan »
