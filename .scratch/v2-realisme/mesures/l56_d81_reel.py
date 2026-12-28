"""`v2-realisme/L56`, D-81, première étape sans série : au réel, le duel aérien explique-t-il les remises de la tête manquées ?
StatsBomb, Ligue 1 2015/16, 377 matchs. Règle figée avant toute lecture (Fred, 28/12/2026, DEC-317) :
- passes de la tête, jeu courant ; disputée = `aerial_won`, sinon `body_part` = Head (StatsBomb laisse la partie du corps vide sur toutes les
  passes gagnées en l'air : corrigé après un premier essai qui n'en trouvait aucune ; même compte que le L57c) ; réussite = premier toucher suivant par son équipe
  (`l57_reel.following`, mesure du L57c) ; longueur : du passeur au lieu de ce toucher ;
- tranches 5-10, 10-15, 15-25 m, pondérées par les longueurs des disputées ; intervalle à 95 % par tirage des matchs ;
- D = non disputées - disputées. Positive : D >= 0,20 et borne basse > 0,10. Négative : D <= 0,10 et borne haute < 0,20. Ambiguë : le reste.
  python l56_d81_reel.py"""
import json
import math
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import l57_reel as reel  # noqa: E402

BANDS = ((5, 10), (10, 15), (15, 25))
STOPPED = ("Throw-in", "Corner", "Free Kick", "Goal Kick", "Kick Off")


def one(path):
    ev = sorted(json.loads(Path(path).read_text(encoding="utf-8")), key=lambda e: e["index"])
    out = []
    for i, e in enumerate(ev):
        if e["type"]["name"] != "Pass" or not (e["pass"].get("aerial_won") or e["pass"].get("body_part", {}).get("name") == "Head"):
            continue
        n = reel.following(ev, i)
        if n is None or n.get("pass", {}).get("type", {}).get("name") in STOPPED:
            continue
        team = e["team"]["id"]
        out.append((bool(e["pass"].get("aerial_won")), math.dist(reel.xy(e, team), reel.xy(n, team)), n["team"]["id"] == team,
                    bool(e.get("under_pressure")), "outcome" not in e["pass"]))
    return out


def gap(games, win=2):
    share, weight = {}, {}
    for band in BANDS:
        for won in (True, False):
            rows = [r[win] for g in games for r in g if r[0] == won and band[0] <= r[1] < band[1]]
            if not rows:
                return None
            share[band, won] = sum(rows) / len(rows)
            if won:
                weight[band] = len(rows)
    total = sum(weight.values())
    return tuple(sum(weight[b] * share[b, won] for b in BANDS) / total for won in (False, True))


def boot(games, win=2):
    rng, vals = random.Random(20261228), []
    for _ in range(2000):
        got = gap([games[rng.randrange(len(games))] for _ in games], win)
        vals.append(got[0] - got[1])
    vals.sort()
    a, b = gap(games, win)
    return a, b, a - b, vals[50], vals[1949]


if __name__ == "__main__":
    with ProcessPoolExecutor(1) as pool:
        games = list(pool.map(one, sorted(str(p) for p in reel.ROOT.glob("*.json"))))
    rows = [r for g in games for r in g]
    print(f"{len(games)} matchs, {len(rows)} passes de la tête en jeu courant ({len(rows) / len(games):.1f} par match), "
          f"dont disputées {sum(r[0] for r in rows)}")
    for lo, hi in ((0, 5), *BANDS, (25, 200)):
        for won, name in ((False, "non disputées"), (True, "disputées")):
            k = [r for r in rows if r[0] == won and lo <= r[1] < hi]
            print(f"  {lo}-{hi} m, {name:<14} n {len(k):5d}  à son équipe {sum(r[2] for r in k) / max(1, len(k)):.3f}  "
                  f"(sous pression {sum(r[3] for r in k) / max(1, len(k)):.2f} ; passe notée réussie {sum(r[4] for r in k) / max(1, len(k)):.3f})")
    a, b, d, low, high = boot(games)
    verdict = "POSITIVE" if d >= 0.20 and low > 0.10 else "NÉGATIVE" if d <= 0.10 and high < 0.20 else "AMBIGUË"
    print(f"D, à longueurs égales : non disputées {a:.3f}, disputées {b:.3f}, D {d:+.3f} [{low:+.3f} ; {high:+.3f}]  => {verdict}")
    a, b, d, low, high = boot(games, 4)
    print(f"  pour information, passe notée réussie par StatsBomb : {a:.3f}, {b:.3f}, {d:+.3f} [{low:+.3f} ; {high:+.3f}]")
