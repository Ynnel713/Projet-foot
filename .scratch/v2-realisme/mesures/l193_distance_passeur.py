"""L193, lecture APRÈS COUP (dette D-77) : adversaire le plus proche du passeur au départ du ballon.

Même population des deux côtés : passes au pied au sol, sans tête ni relance à la main (réel : `touche_reelle`, ballon
sous 1 m). Recoupement : la même distance déduite de la gêne calculée par le moteur (`possession.pressure`)."""
import json
import math
import os
import sys

HERE = os.path.join(os.getcwd(), ".scratch", "v2-realisme", "mesures")
sys.path[:0] = [HERE, os.getcwd()]
import l193_analyse as A  # noqa: E402
from l93b_statsbomb import ids  # noqa: E402
from v2engine.possession import PRESSURE_RADIUS_M  # noqa: E402


def proche(p):
    return min(math.hypot(*o) for o in p["opp"])


def ligne(nom, matches):
    """Quartiles, et part à 3 m ou moins avec son intervalle (rééchantillonnage des matchs)."""
    d = sorted(proche(p) for m in matches for p in m)
    n = len(d)
    t = A.taux_ic([(sum(proche(p) <= 3.0 for p in m), len(m)) for m in matches if m], 1000)
    print(f"{nom:46} n {n:6} quartiles {d[n // 4]:.2f} ; {d[n // 2]:.2f} ; {d[3 * n // 4]:.2f} m ; à 3 m ou moins "
          f"{t[0]:.3f} [{t[1]:.3f} ; {t[2]:.3f}]")


def main():
    with open(os.path.join(HERE, "L193-base-100.json"), encoding="utf-8") as f:
        eng = [[p for p in r["passes"] if not p["mains"]] for r in json.load(f)]
    with open(os.path.join(HERE, "L193-reel.json"), encoding="utf-8") as f:
        tout = [[p for p in r["passes"] if not p["tête"] and not p["mains"]] for r in json.load(f)]
    sol = [[p for p in m if A.touche_reelle(p, 1.0)[0]] for m in tout]
    print("Lecture après coup, sans valeur de verdict ; passes au pied au sol, sans tête ni relance à la main")
    for nom, f in (("toutes", lambda p: True), ("en une touche", lambda p: p["une_touche"]),
                   ("après un contrôle", lambda p: not p["une_touche"])):
        ligne(f"moteur, {nom}", [[p for p in m if f(p)] for m in eng])
        ligne(f"réel, {nom}", [[p for p in m if f(p)] for m in sol])
    ctrl = [[p for p in m if not p["une_touche"]] for m in sol]
    ligne("réel, après un contrôle, réussies", [[p for p in m if p["résultat"] == "successful"] for m in ctrl])
    ligne("réel, après un contrôle, 3 non détectés au plus", [[p for p in m if p["non_détectés"] <= 3] for m in ctrl])
    ligne("réel, après un contrôle, passes en l'air comprises", [[p for p in m if not p["une_touche"]] for m in tout])
    for nom, lo, hi in (("35 m propres", 0, 35), ("milieu", 35, 70), ("35 m adverses", 70, 106)):
        ligne(f"moteur, {nom}", [[p for p in m if lo <= p["x"] < hi] for m in eng])
    ecart = max(abs((1 - p["pression"]) * PRESSURE_RADIUS_M - proche(p)) for m in eng for p in m if p["pression"] > 0)
    print(f"recoupement : distance déduite de la gêne du moteur (passes à moins de 5 m), écart maximal {ecart:.3f} m")
    for k in ("sol, à moins de 3 m", "sol + mi-hauteur, à moins de 3 m"):
        t = A.taux_ic([A.statsbomb(m)[k] for m in ids()])
        print(f"StatsBomb, contacts : {k} du passeur {t[0]:.4f} [{t[1]:.4f} ; {t[2]:.4f}]")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
