r"""Mesure du ticket v2-realisme/L138a (mesure seule) : rejeu contrefactuel des cas « Teamwork + Work Rate » sur
l'allure (DEC-034, critère d'arrêt (a)). Pour chaque cas relevé par `L138a-saturation.py` (un exemple par graine et
par couple), la décision `think` du joueur est rejouée (fonction `replay` du test, inchangée) sur les 8 réglages
Work Rate x Teamwork lu dans le contexte « repli après la perte » (`defense.contextual_rating`) x Teamwork lu partout
ailleurs, chacun à 11 ou à 99. Lecture : Teamwork agit-il sur l'allure hors du contexte déclaré, et comment
(allure seule, ou en changeant la cible / l'action) ?

  relevé : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L138a-contrefactuel.py L138a-main-32.json --processus 16 --json f.json
  lecture : ... L138a-contrefactuel.py --analyse f.json
"""

from __future__ import annotations

import argparse
import json
import os
import pickle
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, os.getcwd())
os.environ.setdefault("PYTHONHASHSEED", "0")

PAIR = "Teamwork + Work Rate"
LEVELS = (False, True)  # 11, 99


def cases_of(path: str) -> dict[int, list]:
    out = defaultdict(list)
    for run in json.load(open(path, encoding="utf-8"))["graines"]:
        for couple, entry in run["décision"].items():
            if couple.startswith(PAIR + " |"):
                out[run["graine"]].append((couple, entry["exemple"]))
    return out


def one(job) -> list:
    seed, cases = job
    import tests.test_attribut_99_contre_11 as t
    from v2engine import defense
    from v2engine.contextes import REPLI_APRES_LA_PERTE
    frozen = t.instants((seed,))  # instants de la seule graine `seed` (API du test depuis le L138a)
    real = defense.contextual_rating
    out = []
    for couple, (index, name, action, field) in cases:
        rows = {}
        for wr in LEVELS:
            for t_ctx in LEVELS:
                for t_out in LEVELS:
                    ctx_value = t._value("Teamwork", t_ctx)

                    def patched(player, contexte, _v=ctx_value):
                        if contexte is REPLI_APRES_LA_PERTE:
                            player = t._with([player], player.name, "Teamwork", _v)[0]
                        return real(player, contexte)
                    defense.contextual_rating = patched
                    try:
                        it = t.replay(frozen[index], name, (("Work Rate", t._value("Work Rate", wr)),
                                                            ("Teamwork", t._value("Teamwork", t_out))))
                    finally:
                        defense.contextual_rating = real
                    rows[f"WR{99 if wr else 11} Tctx{99 if t_ctx else 11} Tout{99 if t_out else 11}"] = (
                        it.action, round(it.intensity, 6), round(it.target.x, 3), round(it.target.y, 3))
        out.append({"graine": seed, "couple": couple, "instant": index, "joueur": name, "action": action, "réglages": rows})
    return out


def analyse(path: str) -> None:
    rows = json.load(open(path, encoding="utf-8"))["cas"]
    print(f"{len(rows)} cas « {PAIR} » rejoués (un par graine et par couple)")
    verdicts = Counter()
    for r in rows:
        g = r["réglages"]
        base = g["WR11 Tctx11 Tout11"]
        ctx_only = g["WR11 Tctx99 Tout11"]
        out_only = g["WR11 Tctx11 Tout99"]
        wr_only = g["WR99 Tctx11 Tout11"]
        same_action = len({v[0] for v in g.values()}) == 1
        out_target = (out_only[2], out_only[3]) != (base[2], base[3])
        out_pace = out_only[1] != base[1]
        ctx_pace = ctx_only[1] != base[1]
        if out_pace and out_only[0] != base[0]:
            how = "hors contexte : change l'action"
        elif out_pace and out_target:
            how = "hors contexte : allure changée avec la cible"
        elif out_pace:
            how = "hors contexte : ALLURE SEULE (cible inchangée)"
        else:
            how = "hors contexte : aucun effet sur l'allure"
        key = (r["couple"].split(" | ")[1], f"contexte {'agit' if ctx_pace else 'sans effet'}", how,
               f"WR {'agit' if wr_only[1] != base[1] else 'sans effet'}")
        verdicts[key] += 1
        if "ALLURE SEULE" in how or "avec la cible" in how:
            print(f"  graine {r['graine']}, instant {r['instant']}, {r['joueur']} ({r['action']}) : base {base} ; "
                  f"Teamwork hors contexte {out_only} ; contexte seul {ctx_only} ; actions identiques : {same_action}")
    print("\nRépartition (grandeur ; Teamwork dans le contexte ; Teamwork hors contexte ; Work Rate) :")
    for k, n in sorted(verdicts.items()):
        print(f"  {' ; '.join(k)} : {n}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", nargs="?")
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--json")
    parser.add_argument("--analyse")
    args = parser.parse_args()
    if args.analyse:
        analyse(args.analyse)
        return
    jobs = sorted(cases_of(args.source).items())
    with ProcessPoolExecutor(args.processus) as pool:
        results = [c for part in pool.map(one, jobs) for c in part]
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump({"cas": results}, f, ensure_ascii=False)
    print(f"{len(results)} cas")


if __name__ == "__main__":
    main()
