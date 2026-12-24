"""Relecture à la main : joue un match dans le moteur du dossier courant et garde le film entier (positions, porteur, ballon mort)."""
import os, sys, json, importlib.util
sys.path.insert(0, os.getcwd()); sys.path.insert(1, os.path.join(os.getcwd(), "src"))
s = importlib.util.spec_from_file_location("te", r"C:\simulafoot\scripts\tableau_ecran.py"); t = importlib.util.module_from_spec(s); s.loader.exec_module(t)
box = []; lire = t.read
def garde(f):
    box.append(f); return lire(f)
t.read = garde
i = int(sys.argv[1]); r = t.play(i); f = box[0]
json.dump({"noms": f.names, "équipes": f.teams, "gardiens": f.keepers, "pos": [[[round(x, 2), round(y, 2)] for x, y in p] for p in f.pos],
           "ballon": [[round(x, 2), round(y, 2)] for x, y in f.ball], "porteur": f.holder, "mort": f.dead, "tirs": f.shots, "cas": r["cas"]},
          open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False)
