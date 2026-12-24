"""Vérifications V1 et V2 demandées par l'expert (methode/ECRAN-01). Charge tableau_ecran.py sans le modifier, rejoue `play`
et ajoute des compteurs. À lancer à la racine du moteur mesuré.
  python ecran01_verif_expert.py jouer SORTIE.json N PROCESSUS ; python ecran01_verif_expert.py lire DOSSIER"""
import importlib.util
import json
import os
import statistics as st
import sys
from concurrent.futures import ProcessPoolExecutor

for v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
TOL = 0.3  # tolérance du hors-jeu, celle de v2engine/offside.py
SUITE = 20  # pas après la réception (2 s)


def charge():
    s = importlib.util.spec_from_file_location("te", r"C:\simulafoot\scripts\tableau_ecran.py")
    t = importlib.util.module_from_spec(s); s.loader.exec_module(t)
    return t


def v1(t, f):
    r = dict.fromkeys(("attaquants", "attaquants hors-jeu", "seuls", "seuls hors-jeu"), 0)
    team = None
    for n in range(0, len(f.pos), t.SHOWN):  # même parcours que alone_near_goal
        h = f.holder[n]
        team = None if f.dead[n] else f.teams[h] if h is not None else team
        if team is None:
            continue
        goal, rivals = f.goal(team), f.field(team, same=False)
        loin = lambda x: abs(goal[0] - x)  # distance à la ligne de but adverse  # noqa: E731
        avant_dernier = sorted(loin(f.pos[n][k][0]) for k, e in enumerate(f.teams) if e != team)[1]  # gardien compris
        for k in f.field(team, same=True):
            p = f.pos[n][k]
            if k == h or t.gap(p, goal) > t.BOX_M:
                continue
            d = loin(p[0])
            hj = d < t.LENGTH_M / 2 and d < loin(f.ball[n][0]) - TOL and d < avant_dernier - TOL
            seul = min(t.gap(p, f.pos[n][x]) for x in rivals) >= t.FREE_M
            r["attaquants"] += 1; r["attaquants hors-jeu"] += hj; r["seuls"] += seul; r["seuls hors-jeu"] += seul and hj
    return r


def v2(t, f):
    r = dict.fromkeys(("mètres", "mètres arrivée", "collés", "collés arrivée"), 0.0)
    for start, end, _, receiver in f.passes():  # même parcours que useless_runs
        there = f.pos[end][receiver]
        def arrive(k):
            for m in range(end, min(end + SUITE, len(f.pos) - 1) + 1):
                if f.dead[m]:
                    return False
                if t.gap(f.pos[m][k], f.ball[m]) <= t.TIGHT_M:
                    return True
            return False
        for k in f.field(f.teams[receiver], same=False):
            if t.gap(f.pos[end][k], there) <= t.ARRIVED_M:
                continue
            m = 0.0
            for n in range(-(-start // t.SHOWN) * t.SHOWN, end - t.SHOWN + 1, t.SHOWN):
                b0, b1, p, q = f.ball[n], f.ball[n + t.SHOWN], f.pos[n][k], f.pos[n + t.SHOWN][k]
                run = t.sub(q, p); d = t.math.hypot(*run)
                if d >= t.RUN_MPS * t.IMAGE_S and t.gap(q, b1) > t.gap(p, b0) and t.angle(run, t.sub(b0, p)) <= t.CHASE_DEG:
                    m += d
            if m:
                colle, arr = t.gap(f.pos[start][k], f.ball[start]) <= t.TIGHT_M, arrive(k)
                r["mètres"] += m; r["mètres arrivée"] += m * arr; r["collés"] += m * colle; r["collés arrivée"] += m * (colle and arr)
    return r


def un(i):
    t = charge(); lire = t.read
    t.read = lambda f: {**lire(f), "V1": v1(t, f), "V2": v2(t, f)}  # remplacé dans chaque processus de travail
    m = t.play(i); m.pop("cas"); return m


PAIRES = {"V1": ("fc8b8e7c", "3eefd3f3"), "V2": ("fee27bc2", "fb274824")}


def lire(dossier):
    L = {n: {m["match"]: m for m in json.load(open(f"{dossier}/verif-{n}.json", encoding="utf-8"))} for n in ("fc8b8e7c", "3eefd3f3", "fee27bc2", "fb274824", "depot")}
    moy = lambda n, f: st.fmean(f(m) for m in L[n].values())  # noqa: E731
    print("Contrôle, valeurs sans correction (compteurs de la vérification ; compteurs du tableau) :")
    for n in L:
        print(f"  {n} : indicateur 3 {moy(n, lambda m: 100 * m['V1']['seuls'] / m['V1']['attaquants']):.2f} % ; {moy(n, lambda m: 100 * m['seuls'] / m['attaquants']):.2f} % | "
              f"indicateur 1 {moy(n, lambda m: m['V2']['mètres']):.2f} m dont collés {moy(n, lambda m: m['V2']['collés']):.2f} ; {moy(n, lambda m: m['course inutile (m)']):.2f} dont {moy(n, lambda m: m['dont collés (m)']):.2f}")
    s = lambda n, v, k: sum(m[v][k] for m in L[n].values())  # noqa: E731
    print("(a) parts, tous matchs réunis :")
    for n in L:
        print(f"  {n} : seuls hors-jeu {100 * s(n, 'V1', 'seuls hors-jeu') / s(n, 'V1', 'seuls'):.1f} % des seuls ; attaquants hors-jeu {100 * s(n, 'V1', 'attaquants hors-jeu') / s(n, 'V1', 'attaquants'):.1f} % | "
              f"arrivée {100 * s(n, 'V2', 'mètres arrivée') / s(n, 'V2', 'mètres'):.1f} % des mètres, {100 * s(n, 'V2', 'collés arrivée') / s(n, 'V2', 'collés'):.1f} % des collés")
    for nom, (a, b), f in (("V1 (b) attaquants seuls sans hors-jeu (%)", PAIRES["V1"], lambda m: 100 * (m["V1"]["seuls"] - m["V1"]["seuls hors-jeu"]) / (m["V1"]["attaquants"] - m["V1"]["attaquants hors-jeu"])),
                           ("V2 (b) mètres sans arrivée", PAIRES["V2"], lambda m: m["V2"]["mètres"] - m["V2"]["mètres arrivée"]),
                           ("V2 (c) mètres collés sans arrivée", PAIRES["V2"], lambda m: m["V2"]["collés"] - m["V2"]["collés arrivée"])):
        d = [f(L[b][i]) - f(L[a][i]) for i in sorted(L[a])]; ref, e, h = moy(a, f), st.fmean(d), 1.96 * st.stdev(d) / len(d) ** .5
        bande = max(.05 * ref, h)
        print(f"{nom} : {ref:.2f} -> {ref + e:.2f}, écart {e:+.2f} [{e - h:+.2f} ; {e + h:+.2f}], bande ± {bande:.2f}, {len(d)} matchs : "
              f"{'hors de la bande, ' + ('baisse' if e < 0 else 'hausse') if abs(e) > bande else 'dans la bande'} ; aujourd'hui {moy('depot', f):.2f}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1] == "lire":
        lire(sys.argv[2])
    else:
        n = int(sys.argv[3])
        with ProcessPoolExecutor(int(sys.argv[4])) as p:
            r = list(p.map(un, range(n)))
        json.dump(r, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False)
        print(os.getcwd(), len(r), "matchs")
