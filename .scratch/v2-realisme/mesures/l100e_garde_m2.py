"""L100e, garde « seul à 8 m », M2 : près du but, à quelle fréquence va-t-il au duel ? DESCRIPTION SANS VERDICT (fiche L100e, second contrôle de
sonde) : 28 tirs réels seulement au dénominateur, et StatsBomb ne dit pas si un duel était seul ; selon le dénominateur, un refus serait
impossible ou acquis d'avance. Elle ne peut ni garder ni retirer la loi. À 10 m du but ou moins, même chose des deux côtés :
- numérateur, TOUS les duels ou contacts balle au pied, seul ou non (StatsBomb ne photographie pas les joueurs sur ces événements) ;
- dénominateur, tirs seul face au gardien, au pied, après contrôle, quand une conduite aurait pu mener au contact (le relevé du moteur ne garde
  que ces décisions ; au réel, photo du tir, joueurs immobiles, notes neutres).
Moteur : `L100e-diag.json`, 300 matchs de l'ANCIEN moteur, graines 6 500 à 6 799 ; la loi 2 y est une ombre, le jeu ne réagit pas à ses choix.

  python l100e_garde_m2.py L100e-diag.json
"""
import json
import math
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src"), os.path.dirname(os.path.abspath(__file__))]
import l100e_sonde as s  # noqa: E402
import l100e_statsbomb as b  # noqa: E402

NEAR, WIDE = 10.0, 13.0  # WIDE : sensibilité, le réel mesure le lieu du duel et le moteur celui de la décision


def goal_m(at, theirs: bool) -> float:
    """Distance au but attaqué (m). StatsBomb place chaque événement dans le sens de l'équipe qui le fait : celui du gardien est retourné."""
    x, y = (120.0 - at[0], 80.0 - at[1]) if theirs else at
    return math.hypot((120.0 - x) * 105.0 / 120.0, (40.0 - y) * 68.0 / 80.0)


def could_meet(shot: dict) -> bool:
    """Une des cinq conduites depuis la photo du tir passe à portée du gardien, sous l'une des trois lois."""
    holder, rivals = b.someone("A", "home", "BU", shot["location"]), [p for p in shot["shot"].get("freeze_frame", []) if not p["teammate"]]
    keeper = next((b.someone("G", "away", "GK", p["location"]) for p in rivals if p["position"]["name"] == "Goalkeeper"), None)
    field = [b.someone(f"D{k}", "away", "DC", p["location"]) for k, p in enumerate(rivals) if p["position"]["name"] != "Goalkeeper"]
    return keeper is not None and any(r[1] is not None for law in (0, 1, 2) for r in s.carry(holder, field, keeper, None, s.pressure(holder, field + [keeper]), 1.0, law))


def real(mid: int) -> dict:
    events = json.loads((b.ROOT / f"events/{mid}.json").read_text(encoding="utf-8"))
    near, wide = set(), set()
    for e in events:
        kind, keeper = e["type"]["name"], e.get("position", {}).get("name") == "Goalkeeper"
        smother = kind == "Goal Keeper" and e["goalkeeper"].get("type", {}).get("name") == "Smother"
        if smother or (kind == "Dribbled Past" and keeper):
            for limit, found in ((NEAR, near), (WIDE, wide)):
                if goal_m(e["location"], True) <= limit:
                    found.add((e["possession"], e["team"]["id"]))
    foot = [e for e in events if e["type"]["name"] == "Shot" and e["shot"]["type"]["name"] not in ("Penalty", "Free Kick") and goal_m(e["location"], False) <= NEAR
            and not e["shot"].get("first_time") and e["shot"]["body_part"]["name"] != "Head" and b.alone(e)]
    return {"duels": len(near), "à 13 m": len(wide), "tirs": sum(map(could_meet, foot)), "tous": len(foot)}


def boot(rows: list, top, bottom=lambda r: 1.0) -> tuple[float, float, float]:
    rng, n = random.Random(1), len(rows)
    up, down = [top(r) for r in rows], [bottom(r) for r in rows]
    value = lambda ix: sum(up[i] for i in ix) / d if (d := sum(down[i] for i in ix)) else math.nan  # noqa: E731
    boots = sorted(value([rng.randrange(n) for _ in range(n)]) for _ in range(4000))
    return value(range(n)), boots[100], boots[-101]


def only(row: dict, face: bool = False) -> dict:
    return {**row, "décisions": [c for c in row["décisions"] if c["but_m"] <= NEAR and (c["face"] or not face)]}


def converted(row: dict) -> tuple[int, int]:
    """Possessions avec un contact choisi et joué (loi 0), et celles dont un tel choix est suivi d'un plongeon en 2 s."""
    chosen: dict = {}
    for c in only(row)["décisions"]:
        if c["contact joué"] is not None:
            chosen[c["possession"]] = chosen.get(c["possession"], False) or s.followed(row, c, 2.0)
    return sum(chosen.values()), len(chosen)


if __name__ == "__main__":
    rows = json.load(open(sys.argv[1], encoding="utf-8"))
    show = lambda label, v: print(f"  {label:<100}{v[0]:7.3f} [{v[1]:.3f} ; {v[2]:.3f}]")  # noqa: E731
    with ProcessPoolExecutor(int(os.environ.get("L100E_PROCESSUS", "4"))) as pool:
        truth = list(pool.map(real, b.ids(), chunksize=8))
    print(f"RÉEL, {len(truth)} matchs : {sum(r['duels'] for r in truth)} duels à 10 m ou moins, {sum(r['à 13 m'] for r in truth)} à 13 m ou moins ; "
          f"{sum(r['tirs'] for r in truth)} tirs seul avec contact possible, {sum(r['tous'] for r in truth)} en tout")
    ratio = boot(truth, lambda r: r["duels"], lambda r: r["tirs"])
    show("duels pour un tir", ratio)
    show("    sensibilité : duels à 13 m ou moins", boot(truth, lambda r: r["à 13 m"], lambda r: r["tirs"]))
    show("    sensibilité : tous les tirs seul, contact possible ou non", boot(truth, lambda r: r["duels"], lambda r: r["tous"]))
    print("    compte large des duels, toutes distances (information, `l100e_statsbomb_sensibilite.py`) : 0,252 par match contre 0,186")
    rate = boot(rows, lambda r: converted(r)[0], lambda r: converted(r)[1])
    print(f"MOTEUR ANCIEN {rows[0]['moteur'][:16]}, {len(rows)} matchs, loi 2 en ombre")
    show("contact choisi (loi 0) suivi d'un plongeon en 2 s, part des possessions", rate)
    for name, f in (("compte haut", s.once), ("compte bas", s.most)):
        shots = lambda r, law=2: f(only(r, True), "tir", law)  # noqa: E731
        for law in (0, 2):
            show(f"possessions au contact par match, loi {law}, {name}", boot(rows, lambda r, law=law: f(only(r), "contact", law)))
            show(f"    dont seul face au gardien, loi {law}, {name}", boot(rows, lambda r, law=law: f(only(r, True), "contact", law)))
            show(f"possessions avec un tir seul, par match, loi {law}, {name}", boot(rows, lambda r, law=law: shots(r, law)))
        ratio = boot(rows, lambda r: f(only(r), "contact", 2), shots)
        show(f"CONTACTS POUR UN TIR SEUL, loi 2, {name}", ratio)
        show(f"    sensibilité : contacts ramenés aux duels joués (x {rate[0]:.2f})", tuple(rate[0] * v for v in ratio))
        show("    information : contacts seul face au gardien pour un tir seul", boot(rows, lambda r: f(only(r, True), "contact", 2), shots))
        show(f"contacts seul face au gardien, loi 2 moins loi 0, {name}", boot(rows, lambda r: f(only(r, True), "contact", 2) - f(only(r, True), "contact", 0)))
    print("M2 : description, sans verdict")
