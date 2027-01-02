"""Tableau de bord d'effet écran (`scripts/tableau_ecran.py`, ticket methode/ECRAN-01) : cas construits à la main."""

from __future__ import annotations

import pytest

from scripts import tableau_ecran as t

NAMES = ("A", "B", "G", "d", "e", "g")  # A, B, G (gardien) à domicile ; d, e, g (gardien) à l'extérieur
FAR = {"A": (50.0, 34.0), "B": (60.0, 10.0), "G": (5.0, 34.0), "d": (90.0, 60.0), "e": (90.0, 5.0), "g": (100.0, 34.0)}


def film(steps: int, holder, ball=lambda n: (50.0, 34.0), dead=lambda n: False, shots=(), **moves) -> t.Film:
    """`moves` : nom → position au pas n ; les autres joueurs ne bougent pas."""
    f = t.Film(NAMES, ("home",) * 3 + ("away",) * 3, (False, False, True) * 2)
    for n in range(steps):
        f.add([moves[k](n) if k in moves else FAR[k] for k in NAMES], ball(n), holder(n), dead(n))
    f.shots = list(shots)
    return f


def a_pass(n):  # A lâche le ballon au pas 10, B le reçoit au pas 30
    return "A" if n < 10 else None if n < 30 else "B"


def flying(n):  # 20 m/s vers B, le long de y = 34
    return (50.0 + 2.0 * max(0, min(n, 30) - 10), 34.0)


def line(x0, vx, y=34.0, vy=0.0):
    return lambda n: (x0 + vx * n * t.STEP_S, y + vy * n * t.STEP_S)


def test_passes_are_read_from_holders_only():
    assert film(40, a_pass).passes() == [(10, 30, 0, 1)]
    assert film(40, lambda n: "A" if n < 10 else None if n < 30 else "d").passes() == []  # interceptée
    assert film(40, a_pass, dead=lambda n: n == 20).passes() == []
    assert film(40, lambda n: "A" if n < 10 else "B").passes() == [(10, 10, 0, 1)]


def test_a_defender_running_behind_a_pass_is_a_useless_run():
    receiver = lambda n: (95.0, 34.0)  # noqa: E731
    chase = film(40, a_pass, flying, B=receiver, d=line(40.0, 6.0))
    assert t.useless_runs(chase, []) == (pytest.approx(12.0), 0.0, pytest.approx(12.0))  # 2 s de vol à 6 m/s
    assert t.useless_runs(film(40, a_pass, flying, B=receiver, d=line(45.0, 3.0)), []) == (0.0, 0.0, 0.0)  # trop lent
    assert t.useless_runs(film(40, a_pass, flying, B=receiver, d=line(45.0, -6.0)), []) == (0.0, 0.0, 0.0)  # il s'éloigne du ballon
    assert t.useless_runs(film(40, a_pass, flying, B=lambda n: (62.0, 34.0), d=line(40.0, 6.0)), []) == (0.0, 0.0, 0.0)  # il arrive au receveur
    assert t.useless_runs(film(40, a_pass, flying, B=receiver, g=line(40.0, 6.0)), []) == (0.0, 0.0, 0.0)  # gardien
    tight = t.useless_runs(film(40, a_pass, flying, B=receiver, d=line(43.0, 6.0)), [])  # à 1 m du ballon au départ
    assert tight[0] == tight[1] > 0.0


def test_a_run_that_gains_on_the_ball_is_not_useless():
    slow = lambda n: (50.0 + 0.4 * max(0, min(n, 30) - 10), 34.0)  # ballon à 4 m/s  # noqa: E731
    receiver = lambda n: (95.0, 34.0)  # noqa: E731
    assert t.useless_runs(film(40, a_pass, slow, B=receiver, d=line(30.0, 6.0)), []) == (0.0, 0.0, 0.0)  # il se rapproche
    assert t.useless_runs(film(40, a_pass, slow, B=receiver, d=line(30.0, 3.9)), []) == (0.0, 0.0, 0.0)  # sous 4 m/s


def test_a_run_that_ends_in_pressing_is_told_apart():
    receiver = lambda n: (95.0, 34.0)  # noqa: E731
    stays = lambda n: flying(n) if n < 45 else (60.0, 34.0)  # le ballon revient au défenseur 1,5 s après la réception  # noqa: E731
    metres, _, lost = t.useless_runs(film(60, a_pass, stays, B=receiver, d=line(40.0, 6.0)), [])
    assert metres == pytest.approx(12.0) and lost == pytest.approx(12.0)  # à 4,5 s il est à 67 m : ballon à 7 m
    back = lambda n: flying(n) if n < 45 else (67.0, 34.0)  # noqa: E731
    assert t.useless_runs(film(60, a_pass, back, B=receiver, d=line(40.0, 6.0)), []) == (pytest.approx(12.0), 0.0, 0.0)
    late = lambda n: flying(n) if n < 52 else (71.0, 34.0)  # 2,2 s après : trop tard  # noqa: E731
    assert t.useless_runs(film(60, a_pass, late, B=receiver, d=line(40.0, 6.0)), [])[2] == pytest.approx(12.0)
    dead = film(60, a_pass, back, dead=lambda n: n == 40, B=receiver, d=line(40.0, 6.0))
    assert t.useless_runs(dead, [])[2] == pytest.approx(12.0)  # ballon mort entre-temps


def test_offside_attackers_are_told_apart():
    there = {"B": lambda n: (90.0, 34.0)}  # but attaqué à x = 105 ; g à 100, d à 90 : B est à hauteur
    who = lambda n: "A"  # noqa: E731
    assert t.alone_near_goal(film(5, who, **there), []) == (1, 1, 1, 1)
    behind = {"d": lambda n: (80.0, 60.0), "e": lambda n: (80.0, 5.0)}
    assert t.alone_near_goal(film(5, who, **behind, **there), []) == (1, 1, 0, 0)  # derrière l'avant-dernier adversaire
    assert t.alone_near_goal(film(5, who, lambda n: (91.0, 34.0), **behind, **there), []) == (1, 1, 1, 1)  # derrière le ballon
    level = {"d": lambda n: (89.8, 60.0), "e": lambda n: (80.0, 5.0)}
    assert t.alone_near_goal(film(5, who, **level, **there), []) == (1, 1, 1, 1)  # 0,2 m : à hauteur
    left = film(5, lambda n: "e", d=lambda n: (15.0, 34.0), A=lambda n: (30.0, 60.0), B=lambda n: (30.0, 5.0))
    assert t.alone_near_goal(left, []) == (1, 1, 0, 0)  # l'autre équipe, but attaqué à x = 0


def test_both_teams_and_a_ball_in_flight_count_for_attackers_alone():
    away = {"d": lambda n: (15.0, 34.0)}  # attaquant à l'extérieur, but attaqué à x = 0
    assert t.alone_near_goal(film(5, lambda n: "e", **away), [])[:2] == (1, 1)
    assert t.alone_near_goal(film(5, lambda n: "e", A=lambda n: (17.0, 34.0), **away), [])[:2] == (0, 1)
    assert t.alone_near_goal(film(5, lambda n: "A", **away), [])[:2] == (0, 0)  # son équipe n'a pas le ballon
    there = {"B": lambda n: (90.0, 34.0)}
    assert t.alone_near_goal(film(15, lambda n: "A" if n < 5 else None, **there), [])[:2] == (3, 3)  # ballon en vol : encore compté
    flying_after_dead = film(15, lambda n: "A" if n < 5 else None, dead=lambda n: n == 5, **there)
    assert t.alone_near_goal(flying_after_dead, [])[:2] == (1, 1)  # ballon mort : plus d'équipe en possession


def test_free_reception_limits():
    shot = [(50, "home")]
    near, far = (lambda n: (70.0, 34.0)), (lambda n: (60.0, 34.0))
    assert t.free_then_shot(film(60, a_pass, shots=shot, B=near), []) == 1  # à 35 m du but
    assert t.free_then_shot(film(60, a_pass, shots=shot, B=far), []) == 0  # à 45 m
    assert t.free_then_shot(film(60, lambda n: a_pass(n) if n < 32 else None, shots=shot, B=near), []) == 0  # gardé 2 pas
    lost = lambda n: a_pass(n) if n < 40 else "d" if n < 45 else "B"  # noqa: E731
    assert t.free_then_shot(film(60, lost, shots=shot, B=near), []) == 0  # perdu avant le tir
    again = lambda n: a_pass(n) if n < 34 else None if n < 36 else "A" if n < 40 else None if n < 42 else "B"  # noqa: E731
    assert t.free_then_shot(film(60, again, shots=shot, A=near, B=near), []) == 1  # trois réceptions, un seul tir


def test_attacker_alone_near_goal_and_free_reception_before_a_shot():
    there = {"B": lambda n: (90.0, 34.0)}
    assert t.alone_near_goal(film(5, lambda n: "A", **there), [])[:2] == (1, 1)
    assert t.alone_near_goal(film(5, lambda n: "A", d=lambda n: (94.0, 34.0), **there), [])[:2] == (0, 1)
    assert t.alone_near_goal(film(5, lambda n: "A", dead=lambda n: True, **there), [])[:2] == (0, 0)
    assert t.alone_near_goal(film(5, lambda n: "B", **there), [])[:2] == (0, 0)  # le porteur n'est pas compté
    assert t.free_then_shot(film(60, a_pass, shots=[(50, "home")], **there), []) == 1
    assert t.free_then_shot(film(60, a_pass, shots=[(50, "away")], **there), []) == 0
    assert t.free_then_shot(film(90, a_pass, shots=[(85, "home")], **there), []) == 0  # plus de 5 s
    assert t.free_then_shot(film(60, a_pass, shots=[(50, "home")], d=lambda n: (92.0, 34.0), **there), []) == 0


def _series(shift: float) -> dict:
    m = {"passes arrivées": 1, "dont collés (m)": 1.0, "sans arrivée (m)": 1.0, "seuls en jeu": 0, "attaquants en jeu": 0,
         "seuls": 1, "attaquants": 0, "réception libre puis tir": 1}
    return {"moteur": "x", "matchs": [{**m, "match": i, "course inutile (m)": 100.0 + i + shift * (1 + i % 2)} for i in range(10)]}


def test_comparison_uses_the_paired_band_and_the_bad_direction():
    worse, same, better = (t.compare(_series(0.0), _series(s))[0]["verdict"] for s in (20.0, 1.0, -20.0))
    assert (worse, same, better) == ("dégradé", "dans la bande", "amélioré")
    noisy = _series(0.0)
    for m in noisy["matchs"]:
        m["course inutile (m)"] += 40.0 if m["match"] % 2 else -20.0
    row = t.compare(_series(0.0), noisy)[0]  # + 10 m en moyenne, plus de 5 %, mais noyés dans le bruit
    assert row["écart"] > 0.05 * row["avant"] and row["bande"] == pytest.approx(row["demi-intervalle"])
    assert row["verdict"] == "dans la bande"
    assert all(r["verdict"] in ("information", "non lu") for r in t.compare(_series(0.0), _series(20.0))[1:])
    rows = t.compare(_series(0.0), _series(20.0))
    assert next(r for r in rows if r["nom"].startswith("3."))["verdict"] == "non lu"
    assert "dégradé" in t.render(rows)
    with pytest.raises(ValueError):
        t.compare(_series(0.0), {"moteur": "x", "matchs": _series(0.0)["matchs"][:5]})


def test_each_counter_reaches_its_own_line(monkeypatch):
    monkeypatch.setattr(t, "useless_runs", lambda f, cases: (11.0, 7.0, 5.0))
    monkeypatch.setattr(t, "alone_near_goal", lambda f, cases: (30, 90, 16, 80))
    monkeypatch.setattr(t, "free_then_shot", lambda f, cases: 4)
    m = {"match": 0, **t.read(film(40, a_pass, shots=[(35, "home"), (38, "away")]))}
    assert m["tirs"] == 2
    got = {name: extract(m) for name, extract, _ in t.ROWS}
    assert got == {
        "1. Course inutile après une passe (m par match)": 11.0,
        "3. Attaquant seul à 25 m du but ou moins (part, %)": pytest.approx(100 * 30 / 90),
        "info. Course inutile partie à 2 m ou moins du ballon (m par match)": 7.0,
        "info. Course inutile sans arrivée au ballon en 2 s (m par match)": 5.0,
        "info. Attaquant seul, hors-jeu exclus (part, %)": pytest.approx(20.0),
        "info. Réception libre puis tir en 5 s (par match)": 4.0,
        "info. Passes arrivées": 1.0}


def _shares(alone: int) -> dict:
    s = _series(0.0)
    for m in s["matchs"]:
        m.update({"seuls": alone, "attaquants": 100 + 100 * (m["match"] == 0), "seuls en jeu": alone, "attaquants en jeu": 50})
    return s


def test_attackers_left_alone_are_judged_per_match_up_to_the_table(tmp_path, capsys):
    import json
    verdicts = [{r["nom"][:2]: r["verdict"] for r in t.compare(_shares(20), _shares(n))}["3."] for n in (30, 20, 10)]
    assert verdicts == ["dégradé", "dans la bande", "amélioré"]
    row = next(r for r in t.compare(_shares(20), _shares(30)) if r["nom"].startswith("3."))
    assert (row["avant"], row["après"], row["n"]) == (pytest.approx(19.0), pytest.approx(28.5), 10)  # moyenne des parts, pas des sommes
    paths = []
    for name, s in (("avant", _shares(20)), ("apres", _shares(30))):
        (tmp_path / name).write_text(json.dumps(s), encoding="utf-8")
        paths.append(str(tmp_path / name))
    t.main(["comparer", *paths])
    table = capsys.readouterr().out
    assert "| 3. Attaquant seul à 25 m du but ou moins (part, %) | 19.00 | 28.50 | +9.50 [+8.52 ; +10.48] | ± 0.98 | 10 | dégradé |" in table
    assert "| info. Attaquant seul, hors-jeu exclus (part, %) | 40.00 | 60.00 | +20.00 [+20.00 ; +20.00] | ± 2.00 | 10 | information |" in table
    t.main(["lire", paths[0]])
    assert "3. Attaquant seul à 25 m du but ou moins (part, %) : 19.00 ± 1.96" in capsys.readouterr().out


def test_series_in_several_files_are_joined_only_without_overlap(tmp_path):
    import json
    whole = _series(0.0)["matchs"]
    paths = []
    for name, part in (("a", whole[:4]), ("b", whole[4:]), ("c", whole[3:])):
        (tmp_path / name).write_text(json.dumps({"moteur": "x", "matchs": part}), encoding="utf-8")
        paths.append(str(tmp_path / name))
    assert t._load(",".join(paths[:2]))["matchs"] == whole
    with pytest.raises(ValueError):
        t._load(f"{paths[0]},{paths[2]}")
    (tmp_path / "autre").write_text(json.dumps({"moteur": "y", "matchs": whole[4:]}), encoding="utf-8")
    with pytest.raises(ValueError):
        t._load(f"{paths[0]},{tmp_path / 'autre'}")


def test_a_real_match_keeps_its_score_and_marks_the_break():
    """Sonde neutre : même score avec et sans elle ; la reprise de la seconde période compte comme un ballon mort."""
    import random

    from ligue1sim.clubs import load_clubs
    from ligue1sim.season import CLUBS_PATH
    from v2engine.match import simulate_match
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    for i in range(8):  # six minutes peuvent se passer sans tir : premier match de la sonde qui en a un (format-court/03a)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        random.seed(t.AUDIT_SEED + i)
        plain = simulate_match(home, away, tick_seconds=t.STEP_S, duration_minutes=6.0)
        if plain.shots:
            break
    films = []
    real_read, t.read = t.read, lambda f: films.append(f) or real_read(f)
    try:
        played = t.play(i, duration_minutes=6.0)
    finally:
        t.read = real_read
    assert played["score"] == [plain.home_goals, plain.away_goals]
    f = films[0]
    assert plain.shots and [team for _, team in f.shots] == [s.team for s in plain.shots] and played["tirs"] == len(f.shots)
    assert played["passes arrivées"] > 0 and sum(f.keepers) == 2
    moved = {n: sum(t.gap(p, q) > 5.0 for p, q in zip(f.pos[n - 1], f.pos[n])) for n in range(1, len(f.pos))}
    # seule exception, D-185 : le tireur d'une remise, placé au ballon à l'instant où il la joue
    played_at = {round((r.minute * 60.0 + r.dead_s) / t.STEP_S) + k for r in plain.restarts for k in (-1, 0, 1)}
    jumps = [n for n, count in moved.items() if count and not (count == 1 and not f.dead[n] and n in played_at)]
    assert plain.second_half_start_minute is not None and jumps  # la pause replace bien les joueurs d'un coup
    assert all(f.dead[n] for n in jumps)
