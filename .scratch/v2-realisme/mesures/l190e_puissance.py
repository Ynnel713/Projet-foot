import sys, time, numpy as np
sys.path[:0] = ['.', 'tests']
import scripts.processus
from concurrent.futures import ProcessPoolExecutor
from scripts import sonde_offre_choix as oc, sonde_choix_passeur as cp
from test_sonde_offre_choix import invented, NARROW
def side(taste, lanes, matches, passes, seed, sd):
    """Goût et places propres à chaque match."""
    rng = np.random.default_rng(seed); out = []
    for m in range(matches):
        p = np.array(lanes) * np.exp(rng.normal(0, sd / 2, 5)); p /= p.sum()
        out += invented(taste + rng.normal(0, sd), p, matches=1, passes=passes, seed=1000 * seed + m)
    return oc.Side(oc.pick(out))
def one(job):
    sd, taste, lanes, seed = job
    cp.DRAWS = 40; oc.cp.DRAWS = 40
    r = oc.reading(oc.shared(side(0., NARROW, 36, 300, 2 * seed, sd), side(taste, lanes, 20, 510, 2 * seed + 1, sd)))
    return sd, taste, r["écart"][0], r["offre"][0], r["choix"][0], r["choix − offre"], oc.verdict([r])
if __name__ == "__main__":
    mid = (.13, .235, .27, .235, .13)
    jobs = [(sd, taste, lanes, seed) for sd in (.2, .4) for taste, lanes in ((.6, NARROW), (.45, (.11, .245, .29, .245, .11)), (.1, mid)) for seed in range(1, 5)]
    t = time.time()
    with ProcessPoolExecutor(4) as pool:
        for x in pool.map(one, jobs): print(x[0], x[1], *(round(v, 3) for v in x[2:5]), [round(v, 3) for v in x[5]], x[6], flush=True)
    print(round(time.time() - t), "s")
