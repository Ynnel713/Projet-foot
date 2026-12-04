"""Analyse des tirs par distance (ticket v2-realisme/57a) : statistiques et verdicts sur des lignes construites."""

from __future__ import annotations

from scripts.mesure_tirs_par_distance import STATS, analyse, by_match, origins, replay, replay_saved


def _shot(match: int, distance: float, issue: str, xg: float, evaluated: float, note: int = 60) -> dict:
    return {"match": match, "distance": distance, "surface": distance < 16.0, "issue": issue, "xg": xg,
            "évaluée": evaluated, "note": note}


def test_stats_on_built_rows() -> None:
    shots = [_shot(0, 10.0, "but", 0.2, 0.25), _shot(0, 10.0, "capté", 0.2, 0.25),
             _shot(0, 10.0, "contré", 0.1, 0.1), _shot(0, 10.0, "à côté", 0.1, 0.1)]
    assert STATS["conversion"](shots) == 0.25
    assert abs(STATS["buts / xG neutre"](shots) - 1 / 0.6) < 1e-9
    assert abs(STATS["buts / chance annoncée"](shots) - 1 / 0.7) < 1e-9
    assert STATS["part contrée"](shots) == 0.25
    assert abs(STATS["part cadrée (non contrés)"](shots) - 2 / 3) < 1e-9
    assert STATS["part arrêtée (cadrés)"](shots) == 0.5
    assert [r["match"] for r in by_match(shots + [_shot(3, 5.0, "but", 0.4, 0.4)])] == [0, 3]


def test_verdicts() -> None:
    # au-delà de 16 m : 1 but sur 4 tirs d'xG 0,05 (buts / xG = 5) dans chaque match ; dans la surface, xG 0,3
    shots = []
    for m in range(6):
        shots += [_shot(m, 20.0, "but", 0.05, 0.25), *(_shot(m, 20.0, "à côté", 0.05, 0.25) for _ in range(3)),
                  _shot(m, 10.0, "but", 0.3, 0.5), _shot(m, 10.0, "capté", 0.3, 0.5)]
    out = analyse(shots)
    assert out["(n) notes des tireurs (1,25 et IC au-dessus de 1)"] is True
    assert out["(l) loi commune trop généreuse (1,25 fois le repère)"] is True  # xG neutre 30 % dans la surface
    assert out["cohérence buts / chance annoncée entre 0,9 et 1,1 par zone"] is True
    assert out["par zone"]["hors de la surface"]["tirs"] == 24
    assert set(out["par tranche de distance (m)"]) == {"[8 ; 12[", "[20 ; 25["}


def test_replay_saved() -> None:
    # portée au temps 0,5 s : min(2,8 ; 1 + 6 x 0,2) = 2,2 m ; à plongeon 10 : min(2,8 ; 3) = 2,8 m
    shots = [{**_shot(0, 10.0, "but", 0.2, 0.2), "écart au gardien": 2.5, "temps au gardien": 0.5},
             {**_shot(0, 10.0, "capté", 0.2, 0.2), "écart au gardien": 1.5, "temps au gardien": 0.5},
             {**_shot(0, 10.0, "à côté", 0.2, 0.2), "écart au gardien": None, "temps au gardien": None}]
    assert replay_saved(shots, 6.0, 0.30, 2.8) == 0.5
    assert replay_saved(shots, 10.0, 0.30, 2.8) == 1.0
    rows = replay(shots)["part arrêtée des cadrés, rejeu, dans la surface"]
    assert rows["observé"] == "50.0%" and rows["plongeon 6, réaction 0.30, portée 2.8"] == "50.0%"

def _open(match: int, origin: str, distance: float, issue: str, pressure: float = 0.0, cone: int = 0) -> dict:
    return {**_shot(match, distance, issue, 0.1, 0.1), "origine": origin, "pression": pressure, "dans le cône": cone}


def test_origins_served_and_unserved() -> None:
    # chaque match : 2 tirs servis (1 but), 2 tirs non servis de près sous la pression maximale (1 but), 1 coup franc
    shots = []
    for m in range(5):
        shots += [_open(m, "passe au sol", 14.0, "but"), _open(m, "centre", 9.0, "capté", cone=1),
                  _open(m, "dribble", 6.0, "but", pressure=0.4, cone=2), _open(m, "dribble", 10.0, "contré", 0.4, 1),
                  _open(m, "coup franc", 22.0, "but")]
    out = origins(shots)
    assert out["tirs en jeu ouvert"] == 20
    assert out["part des tirs non servis (réel : au moins 53 %)"].startswith("50.0%")
    assert out["tirs servis (repère 14,09 %)"]["conversion"].startswith("50.0%")
    assert out["tirs non servis (repère 6,71 %)"]["part sous la pression maximale"].startswith("100.0%")
    assert out["tirs servis (repère 14,09 %)"]["part sans défenseur dans le cône"].startswith("50.0%")
    assert out["(u) tirs non servis trop efficaces (1,25 fois, IC au-dessus de 6,71 %)"] is True
    assert out["(p) tirs de près efficaces sous la pression maximale (15 %, IC au-dessus de 10 %)"] is True
    assert out["tirs non servis à moins de 12 m, conversion selon la pression"]["pression maximale"].endswith("(n = 10)")