"""Classement des épisodes longs par cause dominante (ticket v2-realisme/L169, règle écrite avant la série)."""

from scripts.sonde_courses_pressing import CAUSES, cause


def _ep(duration=20.0, dead=0.0, loose=0.0, longest=2.0, changes=4, none=0, won=0, lost=0, nofollower=0):
    return {"duration": duration, "dead_s": dead, "loose_s": loose, "held_s": duration - dead - loose,
            "longest_s": longest, "changes": changes, "races_none": none, "races_won": won, "races_lost": lost,
            "races_nofollower": nofollower}


def test_ballon_mort_ou_libre_a_partir_de_la_moitie():
    assert cause(_ep(dead=6.0, loose=4.0, won=3)) == CAUSES[0]
    assert cause(_ep(dead=6.0, loose=3.9, won=3)) == CAUSES[3]


def test_porteur_qui_garde_sans_changement_ou_possession_de_la_moitie():
    assert cause(_ep(changes=0)) == CAUSES[1]
    assert cause(_ep(longest=10.0, won=3)) == CAUSES[1]


def test_aucun_receveur_proche_au_moins_aussi_frequent_que_les_courses_gagnees():
    assert cause(_ep(none=2, won=2)) == CAUSES[2]
    assert cause(_ep(none=1, won=2)) == CAUSES[3]


def test_autre_quand_la_chronologie_est_incoherente():
    assert cause(_ep(changes=3)) == CAUSES[4]
    assert cause(_ep(duration=0.0)) == CAUSES[4]
