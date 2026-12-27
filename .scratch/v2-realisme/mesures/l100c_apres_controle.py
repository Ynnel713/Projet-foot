"""Contrôles de `l100c_apres.py`, sans match. `scenes` (moteur courant) : cas vérifiés à la main. `base RELEVE_DIAG.json RELEVE_APRES.json` :
mêmes matchs de l'ancien moteur lus par la sonde du diagnostic et par celle-ci, tir par tir."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2]), str(HERE.parents[2] / "src"), str(HERE)]
import l100c_apres as a  # noqa: E402
from tests.scenes import player  # noqa: E402
from v2engine import gardien, shooting  # noqa: E402
from v2engine.flux import seed_streams  # noqa: E402
from v2engine.geometry import Vec2  # noqa: E402

GOAL = Vec2(105.0, 34.0)


def scenes() -> None:
    shooter = player("A", "home", 94.0, 34.0, "BU", Finishing=75, Decisions=70, Composure=60, Long_Shots=60)
    error = Vec2(0.0, -0.8)
    keeper = player("G", "away", 103.0, 33.2, "GK", Positioning=40, Reflexes=70, One_on_Ones=70)
    seed_streams(1)
    sides, gone = [], []
    for age in (0.0, 1.0):
        probe = a.Probe()
        probe.players, probe.now, probe.error = [shooter, keeper], 10.0, {"G": (10.0 - age, error)}
        relay = probe.shot(shooting.draw_shot_error)
        for _ in range(400):
            relay(shooter, GOAL, [keeper], keeper, [])
        s = probe.all[0]
        print(f"gardien 0,8 m à côté : chances par côté {s['v'][0]:.3f} et {s['v'][1]:.3f}, part prévue du côté 1 {1 - s['p']:.3f}")
        assert s["v"][1] > s["v"][0] and 0.5 < 1.0 - s["p"] < 1.0
        sides, gone = [x["côté"] for x in probe.all], [x["parti"] for x in probe.all if x["parti"] is not None]
        print(f"  400 tirs : visés du côté 1 {sum(sides) / 400:.3f}, partis de ce côté {sum(gone) / len(gone):.3f}")
        assert abs(sum(sides) / 400 - (1.0 - s["p"])) < 0.06
        if age:
            assert "Positioning" not in s  # erreur d'un autre instant : non lue
        else:
            m = gardien.positioning_error_m
            at = [33.2 + 0.8 - 0.8 * m(a.c.with_note(keeper, Positioning=n)) / m(keeper) for n in a.NOTES]
            print(f"  Positioning 60 puis 85 : gardien à y {at[0]:.2f} et {at[1]:.2f}, chance {s['Positioning'][0]:.3f} et {s['Positioning'][1]:.3f}")
            assert at[0] < at[1] < 34.0 and s["Positioning"][0] > s["Positioning"][1]
        assert s["Finishing par le côté"][1] > s["Finishing par le côté"][0] and s["Finishing par la précision"][1] > s["Finishing par la précision"][0]
    far = a.replace(shooter, position=Vec2(80.0, 34.0))
    probe = a.Probe()
    probe.players, probe.header = [shooter, keeper], None
    probe.shot(shooting.draw_shot_error)(far, GOAL, [keeper], keeper, [])
    assert "Finishing par le côté" not in probe.all[0] and not probe.all[0]["surface"]
    probe.header = "A"
    probe.shot(shooting.draw_shot_error)(shooter, GOAL, [keeper], keeper, [])
    assert "Finishing par le côté" not in probe.all[1] and probe.all[1]["tête"]
    bad = {"v": [0.4, 0.1], "côté": 1, "parti": 0}
    assert not a.good(bad, 1) and a.good(bad, 0) and a.uneven({"tous": [bad, {"v": [0.3, 0.2]}]}) == [bad]
    # coéquipier en écran qui bouge entre deux pas : la sonde lit sa place à l'instant du geste, pas celle du relais précédent
    for y in (33.9, 34.6):
        mate, probe = player("M", "home", 98.0, y, "MC"), a.Probe()
        probe.players = [shooter, keeper, player("M", "home", 98.0, 40.0, "MC")]
        strike = probe.shot(shooting.draw_shot_error)
        probe.execute(lambda ball, holder, action, players: strike(shooter, GOAL, [keeper], keeper, [mate]))(None, shooter, None, [shooter, keeper, mate])
        s = probe.all[0]
        print(f"  écran à y {y} : chances {s['v'][0]:.3f} et {s['v'][1]:.3f}")
        assert abs(a.value(s["v"], s["p"]) - shooting.occasion_quality(shooter, GOAL, keeper, [keeper], [mate])) < 1e-12
    print("de loin, de la tête, erreur périmée, bon et mauvais côté : justes")


def base(diag: str, again: str) -> None:
    old = {r["graine"]: r for r in json.load(open(diag, encoding="utf-8"))}
    new, shots, refused = json.load(open(again, encoding="utf-8")), 0, 0
    assert new["moteur"].startswith(a.BEFORE)
    for r in new["matchs"]:
        o = old[r["graine"]]
        assert (r["empreinte"], r["tirs"], r["buts"]) == (o["empreinte"], o["tirs"], o["buts"])
        for s, t in zip(r["tous"], o["tirs lus"], strict=True):
            assert (s["joueur"], s["côté"], s["parti"], s["face"], s["tête"]) == (t["joueur"], t["côté"], t["parti"], t["face"], t["tête"])
            assert max(abs(x - y) for x, y in zip(s["v"], t["v"])) < 5.1e-6  # relevé du diagnostic arrondi à 5 décimales
        mine = sum(d["face"] and not d["tir"] and d["gain"] >= a.OPEN for d in o["décisions"])
        assert r["refus"] == mine, (r["graine"], r["refus"], mine)
        shots, refused = shots + r["tirs"], refused + mine
    print(f"ancien moteur, {len(new['matchs'])} matchs : {shots} tirs et {refused} tirs ignorés seul face au gardien, identiques dans les deux sondes")


if __name__ == "__main__":
    scenes() if sys.argv[1] == "scenes" else base(*sys.argv[2:4])
