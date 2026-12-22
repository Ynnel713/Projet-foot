"""Vérification à la main du ticket v2-realisme/L93a, hors de la sonde : recalcule, depuis les seules valeurs brutes
imprimées par `l93a_sonde.py --exemples`, la vitesse du ballon, l'angle, la course, le rapport écart / portée et le
groupe (H1) ; la distance à sa ligne, la pression (adversaire à 5 m ou moins) et la distance à la touche (H2).
Aucun import du moteur : géométrie seule (terrain 105 x 68, `home` défend x = 0).

Lancement : .venv\\Scripts\\python.exe .scratch\\v2-realisme\\mesures\\l93a_verif_main.py <journal des exemples>
"""
import json
import math
import sys

LENGTH, WIDTH = 105.0, 68.0


def group(v, ratio, run, angle):
    if v >= 14.0 and (ratio >= 0.7 or run >= 19.8 / 3.6 or angle > 45.0):
        return "Sd"
    if v < 8.0 and angle <= 45.0 and ratio < 0.5 and run < 19.8 / 3.6:
        return "Sf"
    return "autre"


def main(path):
    ok = bad = 0
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.startswith('{"cat"'):
                continue
            x = json.loads(line)
            if "brut" in x:
                b = x["brut"]
                bvx, bvy = b["ballon_v"]
                v = math.hypot(bvx, bvy)
                cx, cy = b["cap"]
                cf = (-bvx, -bvy)
                cos = (cx * cf[0] + cy * cf[1]) / (math.hypot(*cf) * max(1e-9, math.hypot(cx, cy)))
                angle = math.degrees(math.acos(max(-1.0, min(1.0, cos))))
                run = math.hypot(*b["vitesse_joueur"])
                ratio = b["écart"] / b["portée"]
                g = group(v, ratio, run, angle)
                same = (abs(v - x["v"]) < 0.01 and abs(angle - x["angle"]) < 0.5 and abs(run - x["course"]) < 0.01
                        and abs(ratio - x["ratio"]) < 0.001 and g == x["groupe"])
            else:
                me = next(p for p in x["joueurs"] if p[0] == x["joueur"])
                line_d = me[3] if x["équipe"] == "home" else LENGTH - me[3]
                near = min(math.hypot(p[3] - me[3], p[4] - me[4]) for p in x["joueurs"] if p[1] != x["équipe"])
                lateral = min(me[4], WIDTH - me[4])
                same = (abs(line_d - x["ligne"]) < 0.015 and line_d < 35.0 and near < 5.0 + 0.015
                        and abs(lateral - x["latéral"]) < 0.015
                        and (("S2s" in x["cat"]) == (x["sûre"] < 0.7)))
            ok += same
            bad += not same
            if not same:
                print("écart :", x["cat"], x["match"], x["t"])
    print(f"cas vérifiés : {ok + bad}, identiques : {ok}, écarts : {bad}")


if __name__ == "__main__":
    main(sys.argv[1])
