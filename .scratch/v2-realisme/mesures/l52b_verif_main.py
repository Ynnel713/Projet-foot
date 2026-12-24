"""Vérification hors sonde (DEC-185) des exemples imprimés par `l52b_sonde_trou.py --exemples` : recalcule, depuis les
positions imprimées seules, le défenseur le plus proche, I1, Zaxe vide, place vide et la cohérence de la strate et de
la clause C4 « place pas plus près du but que le ballon ». Aucun import du moteur ni de la sonde. Tolérance sur la
distance : 0,015 m (deux positions arrondies au centimètre : 2 x racine(2) x 0,005 = 0,0141 m)."""
import ast
import math
import re
import sys

L, W = 105.0, 68.0
cats = {}
cur = None
for line in open(sys.argv[1], encoding="utf-8"):
    if line.startswith("== "):
        cur = line[3:].split(" :")[0]
        cats[cur] = []
    elif line.startswith("match ") and cur:
        m = re.match(r"match (\d+) t=(\S+) receveur .*? \((\w+), (\w+)\) \[([\d.]+), ([\d.]+)\] proche=([\d.]+) \(\w*\) "
                     r"I1=(\w+) Zaxe vide=(\w+) place vide=(\w+) MDC=(\[.*\]) rôle=", line)
        cats[cur].append({"team": m[4], "pos": (float(m[5]), float(m[6])), "near": float(m[7]), "i1": m[8] == "True",
                          "zv": m[9] == "True", "pv": None if m[10] == "None" else m[10] == "True",
                          "mdc": ast.literal_eval(m[11]), "def": [], "cause": None})
    elif line.strip().startswith("cause {") and cur:
        cats[cur][-1]["cause"] = ast.literal_eval(line.strip()[6:])
    elif line.strip().startswith("DEF ") and cur:
        m = re.match(r"\s*DEF (\w+)\s+\(\s*([\d.-]+),\s*([\d.-]+)\)", line)
        cats[cur][-1]["def"].append((float(m[2]), float(m[3])))
total = ok = 0
for cat, rows in cats.items():
    bad = 0
    for r in rows:
        gx = L if r["team"] == "home" else 0.0  # but défendu par l'autre équipe
        near = min(math.dist(r["pos"], d) for d in r["def"])
        zv = not any(16.5 <= abs(d[0] - gx) <= 30.0 and abs(d[1] - W / 2) <= W / 6 for d in r["def"])
        sorti = [m for m in r["mdc"] if m[4]]
        pv = None if not sorti else not any(math.dist((sorti[0][1], sorti[0][2]), d) <= 5.0 for d in r["def"])
        checks = [abs(near - r["near"]) <= 0.015, (near > 5.0) == r["i1"], zv == r["zv"], pv == r["pv"]]
        if cat.startswith("S1"):
            checks.append(bool(sorti) and sorti[0][3] > 10.0)
        if cat == "S0":
            checks.append(all(m[3] <= 5.0 for m in r["mdc"]))
        c = r["cause"]
        if c and c["clause"] == "place pas plus près du but que le ballon":
            checks.append(abs(c["place"][0] - gx) >= abs(r["pos"][0] - gx) - 1.0)  # porteur virtuel ~ point de réception
        total += 1
        ok += all(checks)
        bad += not all(checks)
        if not all(checks):
            print(f"  écart : {cat} {r['pos']} {checks}")
    print(f"{cat} : {len(rows)} vérifiés, {bad} écart(s)")
print(f"total : {ok}/{total} identiques")
