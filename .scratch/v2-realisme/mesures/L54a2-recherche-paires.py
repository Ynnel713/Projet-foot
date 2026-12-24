# Rejeu de la porte 2 (v2-realisme/L54a) : graines où une paire donnée se montre. Usage : python <script> début fin processus
# Version de la passe 2 (graines 160 à 999, Off the Ball + Pace) ; passe 1 (0 à 159) : même code, avec aussi ("Decisions", "Work Rate").
import sys, os, json
sys.path.insert(0, os.getcwd())
import scripts.processus  # noqa
from concurrent.futures import ProcessPoolExecutor
def job(seed):
    import tests.test_attribut_99_contre_11 as t
    fr = t.scene_instants(seed); out = []
    for pair in (("Off the Ball","Pace"),):
        kept, cond = t.confirmed(t.double_counts(t.effects(list(pair), fr)), fr)
        for tag, d in (("confirme",kept),("conditionnel",cond)):
            for key, cases in d.items():
                for c in cases: out.append((seed, tag, " + ".join(sorted(key)), *c))
    return out
if __name__ == "__main__":
    a, b = int(sys.argv[1]), int(sys.argv[2])
    with ProcessPoolExecutor(int(sys.argv[3])) as ex:
        for r in ex.map(job, range(a, b)):
            for x in r: print(x, flush=True)
    print("fin")
