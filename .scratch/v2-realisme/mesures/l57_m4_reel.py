"""L57b, mesure M4 (Fred, 23/12/2026) : pourquoi un dégagement réel s'écarte-t-il de l'axe ? StatsBomb local, 60 matchs.

Règle écrite avant lecture. Population : dégagements hors gardien dans ses 35 m, arrivée (premier événement suivant avec
ballon) à 8 m ou plus, corners exclus.
a. Départ hors de l'axe (plus de 9,16 m), angle de plus de 30° : part vers l'extérieur. 60 % ou plus : choix ; 45 à 55 % :
   dispersion ; 55 à 60 % : ambigu ; sous 45 % : vers l'intérieur (non prévu par la règle, dit tel quel).
b. Tête, angle de plus de 30°, ballon venu d'une passe adverse dont l'origine est à 5 m ou plus de côté : part repartant
   vers ce côté. 60 % ou plus : renvoi ; 40 % ou moins : déviation ; entre les deux : ambigu.
c. Dégagement perdu (premier toucher adverse, ou touche) : tir adverse et xG dans les 10 s, par distance au but du lieu
   perdu et couloir ; comptes affichés. Puissance : case de moins de 30 pertes non lue.
Limite : lieu du toucher suivant, pas de la retombée ; directions déjà choisies (sélection).
"""
import json
import math
from concurrent.futures import ProcessPoolExecutor

from l57_reel import ROOT, ci, following, secs, side, xy


def one(path):
    with open(path, encoding="utf-8") as f:
        ev = sorted(json.load(f), key=lambda e: e["index"])
    out = []
    for i, e in enumerate(ev):
        if e["type"]["name"] != "Clearance" or e.get("position", {}).get("name") == "Goalkeeper":
            continue
        team = e["team"]["id"]
        x, y = xy(e, team)
        n = following(ev, i)
        if x > 35 or n is None:
            continue
        nx, ny = xy(n, team)
        sub = n.get("pass", {}).get("type", {}).get("name")
        prev = next((p for p in reversed(ev[max(0, i - 8):i]) if p["type"]["name"] == "Pass"
                     and p["period"] == e["period"] and secs(e) - secs(p) <= 5), None)
        py = xy(prev, team)[1] if prev is not None and prev["team"]["id"] != team else None
        shots = [s for s in ev[i + 1:i + 60] if s["type"]["name"] == "Shot" and s["team"]["id"] != team
                 and s["period"] == e["period"] and 0 <= secs(s) - secs(e) <= 10]
        out.append({"tete": e.get("clearance", {}).get("body_part", {}).get("name") == "Head", "x": x, "y": y, "nx": nx,
                    "ny": ny, "py": py, "corner": sub == "Corner", "touche": sub == "Throw-in",
                    "perdu": n["team"]["id"] != team, "tir": bool(shots),
                    "xg": sum(s["shot"]["statsbomb_xg"] for s in shots)})
    return {"clear": out}


if __name__ == "__main__":
    with ProcessPoolExecutor(10) as pool:
        ms = list(pool.map(one, sorted(str(p) for p in ROOT.glob("*.json"))))
    far = lambda r: not r["corner"] and math.dist((r["x"], r["y"]), (r["nx"], r["ny"])) >= 8  # noqa: E731
    wide = lambda r: far(r) and abs(side(r)) > 30  # noqa: E731
    for name, head in (("tête", True), ("pied", False)):
        k = lambda r, h=head: r["tete"] == h  # noqa: E731
        out = lambda r: wide(r) and abs(r["y"] - 34) > 9.16  # noqa: E731
        print(name, ": angle de plus de 30°", ci(ms, wide, lambda r: k(r) and far(r)))
        print("  a. vers l'extérieur, départ hors axe", ci(ms, lambda r: side(r) > 0, lambda r: k(r) and out(r)),
              "; touches exclues", ci(ms, lambda r: side(r) > 0, lambda r: k(r) and out(r) and not r["touche"]))
        b = lambda r: k(r) and wide(r) and r["py"] is not None and abs(r["py"] - r["y"]) >= 5  # noqa: E731
        print("  b. repart du côté d'où vient le ballon", ci(ms, lambda r: (r["ny"] - r["y"]) * (r["py"] - r["y"]) > 0, b))
        dep = lambda r: b(r) and abs(r["y"] - 34) <= 9.16  # noqa: E731
        print("     départ dans l'axe seulement", ci(ms, lambda r: (r["ny"] - r["y"]) * (r["py"] - r["y"]) > 0, dep))
    print("c. ballon perdu : part suivie d'un tir adverse en 10 s ; xG moyen")
    for lo, hi in ((0, 16.5), (16.5, 25), (25, 35), (35, 50), (50, 105)):
        for lab, a, z in (("axe", 0, 9.16), ("demi-couloir", 9.16, 20.16), ("côté", 20.16, 35)):
            k = lambda r: r["perdu"] and not r["corner"] and not r["touche"] and lo <= r["nx"] < hi and a <= abs(r["ny"] - 34) < z  # noqa: E731,B023
            print(f"  {lo}-{hi} m, {lab} : tir", ci(ms, lambda r: r["tir"], k), "; xG", ci(ms, lambda r: r["xg"], k))
    t = lambda r: r["perdu"] and r["touche"]  # noqa: E731
    print("  touche : tir", ci(ms, lambda r: r["tir"], t), "; xG", ci(ms, lambda r: r["xg"], t))
