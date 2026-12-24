"""L20b3, réserve A4 (b) : neutralité des graines 100 à 199, buts par match de la sonde contre `L188-apres-rejeu-100-199.json`."""
import json
import sys

ref = json.load(open(sys.argv[1], encoding="utf-8"))
res = {m["match"]: m for m in json.load(open(sys.argv[2], encoding="utf-8"))}
buts = ref["par match"]["buts par match"]
ok = sum(1 for k, i in enumerate(ref["matchs"]) if abs(sum(res[i]["buts"]) - buts[k]) < 1e-9)
print(f"buts par match identiques à {sys.argv[1]} : {ok} / {len(ref['matchs'])}")
