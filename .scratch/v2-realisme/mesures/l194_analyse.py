"""L194 : lecture du diagnostic de D-77 selon le contrat de la fiche (DEC-246, écrit avant la série).

  python l194_analyse.py <moteur.json>   (réel : L194-reel.json)"""
import json
import math
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
import l194_partage as P  # noqa: E402


def charge(path):
    with open(path, encoding="utf-8") as f:
        return [r["possessions"] for r in json.load(f)]


def dmin(h, opp):
    return min(math.dist(h, o[:2]) for o in opp)


# --- moteur : (D0, T, D1, relevés, passe au sol ?, une touche ?, possession) -----------------------------------------

def moteur(eng, sigma=0.0):
    rng, out = random.Random(20261223), []
    g = (lambda p: [p[0] + rng.gauss(0, sigma), p[1] + rng.gauss(0, sigma)]) if sigma else (lambda p: p)
    for m in eng:
        row = []
        for e in m:
            if e["mains"] or e["cpa"] and e["fin"] != "passe au sol":
                continue
            d0, d1 = dmin(g(e["h0"]), [g(o) for o in e["o0"]]), dmin(g(e["h1"]), [g(o) for o in e["o1"]])
            tr = [abs(x + rng.gauss(0, sigma * math.sqrt(2))) for x in e["trace"]] if sigma else e["trace"]
            row.append((d0, e["T"], d1, tr, e["fin"] == "passe au sol", e["une_touche"], e))
        out.append(row)
    return out


def reel(rel, s0=0, s1=0, detectes=False, sans_arret=False):
    out = []
    for m in rel:
        row = []
        for e in m:
            a, b = e["début"][str(s0)], e["fin_"][str(s1)]
            if e["tête"] or e["mains"] or a is None or b is None or (sans_arret and e["arrêt_avant"]):
                continue
            if detectes and not all(min(s[1].values(), key=lambda o: math.dist(s[0], o[:2]))[2] for s in (a, b)):
                continue
            sol = e["fin"] == "pass" and e["zmax"] is not None and e["zmax"] < 1.0
            row.append((dmin(a[0], a[1].values()), max(0.0, e["T"] + (s1 - s0) / 10), dmin(b[0], b[1].values()),
                        e["trace"][5 + s0:], sol, e["une_touche"], e))
        out.append(row)
    return out


CTRL = lambda x: x[4] and not x[5]  # noqa: E731  passe au sol après un contrôle
SOL = lambda x: x[4]  # noqa: E731
TOUT = lambda x: not x[5]  # noqa: E731  toute possession contrôlée


def tab(side, garde=CTRL, valeur=P.proche):
    cours = TOUT if garde is not SOL else (lambda x: True)
    return P.tables([[x[:3] for x in m if garde(x)] for m in side], [[(x[0], x[3]) for x in m if cours(x)] for m in side],
                    valeur)


def cas(args):
    nom, path, kw_e, kw_r, garde, valeur = args
    garde, valeur = {"ctrl": CTRL, "sol": SOL, "tout": TOUT}[garde], {"proche": P.proche, "plafond": P.plafond}[valeur]
    return nom, P.etude(tab(moteur(charge(path), **kw_e), garde, valeur),
                        tab(reel(charge(os.path.join(HERE, "L194-reel.json")), **kw_r), garde, valeur))


def montre(nom, c, detail=False):
    print(f"\n=== {nom} : moteur {c['moteur']:.4f}, réel {c['réel']:.4f} ; E {c['écart']:+.4f} [{c['ic'][0]:+.4f} ; "
          f"{c['ic'][1]:+.4f}] ; reste {c['reste']:+.5f} ; passes {c['se'][..., 0].sum():.0f} / {c['sr'][..., 0].sum():.0f} ; "
          f"passes réelles en case remplacée du moteur {c['remplacées']:.3f}")
    for k, cause in enumerate(P.CAUSES):
        print(f"  {cause:16} {c['effets'][k]:+.4f} ; part {c['parts'][k]:+.2f} [{c['lo'][k]:+.2f} ; {c['hi'][k]:+.2f}] ; "
              f"six ordres {c['ordres'][0][k]:+.2f} à {c['ordres'][1][k]:+.2f} ; taux de la ligne {c['ligne'][k]:+.2f}")
    if detail:
        for lab, s in (("moteur", c["se"]), ("réel", c["sr"])):
            print(f"  {lab} : passes par D0 (lignes) et T (colonnes), puis part à 3 m ou moins")
            for i in range(len(s)):
                print("   ", " ".join(f"{int(n):6}" for n in s[i, :, 0]), " | ",
                      " ".join(f"{h / n:5.2f}" if n else "    -" for n, h in s[i, :, :2]))


def ic(pairs, boot=1000):
    a = np.array(pairs, float)
    rng = np.random.default_rng(1)
    v = [np.divide(*a[rng.integers(0, len(a), len(a))].sum(0)) for _ in range(boot)]
    return a[:, 0].sum() / a[:, 1].sum(), *np.percentile(v, (2.5, 97.5))


def part(side, f, garde):
    return ic([(sum(f(x) for x in m if garde(x)), sum(garde(x) for x in m)) for m in side])


def fmt(t):
    return f"{t[0]:.3f} [{t[1]:.3f} ; {t[2]:.3f}]"


def quart(v):
    return " ; ".join(f"{q:.2f}" for q in np.percentile(v, (25, 50, 75)))


def rapproche(x, cote):
    """(classe de D0, classe de T, part du défenseur, part du porteur) sur l'adversaire le plus proche à la fin."""
    e = x[6]
    if cote == "moteur":
        k = min(range(len(e["o1"])), key=lambda i: math.dist(e["h1"], e["o1"][i]))
        if len(e["o0"]) != len(e["o1"]):
            return None
        d = P.deplacements(e["h0"], e["o0"][k], e["h1"], e["o1"][k])
    else:
        a, b = e["début"]["0"], e["fin_"]["0"]
        k = min(b[1], key=lambda i: math.dist(b[0], b[1][i][:2]))
        if k not in a[1]:
            return None
        d = P.deplacements(a[0], a[1][k][:2], b[0], b[1][k][:2])
    return P.classe_d(x[0]), P.classe_t(x[1]), *d


def main(path):
    b = ("ctrl", "proche")
    jobs = [("1. base", path, {}, {}, *b)]
    jobs += [(f"2. réel décalé de {s:+d} images à la réception", path, {}, {"s0": s}, *b) for s in (-2, 2)]
    jobs += [(f"3. réel décalé de {s:+d} images à la passe", path, {}, {"s1": s}, *b) for s in (-2, 2)]
    jobs += [("4. bruit de 1 m sur le moteur", path, {"sigma": 1.0}, {}, *b),
             ("5. réel, plus proche détecté aux deux instants", path, {}, {"detectes": True}, *b),
             ("6. réel sans les suites d'arrêt de jeu", path, {}, {"sans_arret": True}, *b),
             ("T1. passes au sol, une touche comprise", path, {}, {}, "sol", "proche"),
             ("T2. toutes les possessions contrôlées", path, {}, {}, "tout", "proche"),
             ("T3. distance plafonnée à 5 m", path, {}, {}, "ctrl", "plafond")]
    jobs += [(f"information : réel décalé de {s:+d} images à la réception", path, {}, {"s0": s}, *b) for s in (-5, 5)]
    e, r = moteur(charge(path)), reel(charge(os.path.join(HERE, "L194-reel.json")))
    print("Contrôle L193 (attendu 0.912 et 0.368 ; 1,30 et 3,98 m)")
    for nom, s in (("moteur", e), ("réel", r)):
        print(f"  {nom} : à 3 m ou moins {fmt(part(s, lambda x: x[2] <= 3, CTRL))} ; quartiles "
              f"{quart([x[2] for m in s for x in m if CTRL(x)])} m ; passes {sum(CTRL(x) for m in s for x in m)}")
    with ProcessPoolExecutor(6) as pool:
        res = dict(pool.map(cas, jobs))
    for k, (nom, c) in enumerate(res.items()):
        montre(nom, c, k == 0)
    noms = list(res)
    v = P.verdict([res[n] for n in noms[:8]])
    print(f"\nVERDICT sur les huit cas : {v}")
    print("Témoins, cause la plus grande :", " ; ".join(f"{n[:2]} {P.CAUSES[int(np.argmax(res[n]['parts']))]}" for n in noms[8:11]))

    print("\n--- D0 à 3 m ou moins, D0 et T (quartiles)")
    for nom, s in (("moteur", e), ("réel", r)):
        for lab, g in (("passes après contrôle", CTRL), ("toutes les réceptions", lambda x: True), ("en une touche", lambda x: x[5])):
            xs = [x for m in s for x in m if g(x)]
            print(f"  {nom:7} {lab:24} {fmt(part(s, lambda x: x[0] <= 3, g))} ; D0 {quart([x[0] for x in xs])} m ; T "
                  f"{quart([x[1] for x in xs])} s ; n {len(xs)}")
    ex = [part(e, lambda x: x[0] <= 3, g)[0] - part(r, lambda x: x[0] <= 3, g)[0] for g in (lambda x: True, CTRL)]
    print(f"  condition R : excès toutes réceptions {ex[0]:+.3f}, passes après contrôle {ex[1]:+.3f}, rapport {ex[0] / ex[1]:.2f} (0,5 exigé)")
    gagne = {"moteur": lambda x: x[6]["origine"] in ("récupération", "autre"),
             "réel": lambda x: x[6]["origine"] in ("recovery", "pass_interception")}
    recu = {"moteur": lambda x: x[6]["origine"].startswith(("passe", "centre")),
            "réel": lambda x: x[6]["origine"] == "pass_reception"}
    for lab, g in (("reçu d'un coéquipier", recu), ("gagné", gagne)):
        print(f"  {lab} : D0 à 3 m ou moins " + ", ".join(f"{n} {fmt(part(s, lambda x: x[0] <= 3, g[n]))}" for n, s in
                                                        (("moteur", e), ("réel", r))))

    print("\n--- condition A : rapprochement pendant la garde (m), pondéré par les cases du moteur")
    moy = {}
    for nom, s in (("moteur", e), ("réel", r)):
        t = np.zeros((len(P.D_BINS) + 1, len(P.T_BINS) + 1, 3))
        for m in s:
            for x in m:
                q = rapproche(x, nom) if CTRL(x) else None
                if q:
                    t[q[0], q[1]] += (1, q[2], q[3])
        moy[nom] = t
    a, z = moy["moteur"], moy["réel"]
    ok = (a[..., 0] >= P.MIN_CELL) & (z[..., 0] >= P.MIN_CELL)
    w = a[..., 0] * ok / (a[..., 0] * ok).sum()
    dif = [float((w * (np.divide(a[..., k], a[..., 0], out=np.zeros(w.shape), where=ok)
                       - np.divide(z[..., k], z[..., 0], out=np.zeros(w.shape), where=ok))).sum()) for k in (1, 2)]
    print(f"  cases communes : {(a[..., 0] * ok).sum() / a[..., 0].sum():.3f} des passes du moteur ; excès dû au défenseur "
          f"{dif[0]:+.2f} m, au porteur {dif[1]:+.2f} m")
    for nom in moy:
        t = moy[nom].sum((0, 1))
        print(f"  {nom} brut : défenseur {t[1] / t[0]:+.2f} m, porteur {t[2] / t[0]:+.2f} m")

    xs = [x for m in e for x in m if CTRL(x)]
    print("\n--- condition G : moteur, temps de réception " + quart([x[6]["réception_s"] for x in xs]) + " s ; temps après "
          + quart([max(0.0, x[1] - x[6]["réception_s"]) for x in xs]) + " s")

    print("\n--- Courbes : possessions contrôlées encore en cours (perdues comprises)")
    for nom, s in (("moteur", e), ("réel", r)):
        for lim in (2.0, 3.0, 5.0):
            out = []
            for k in (0, 5, 10, 20, 30):
                g = lambda x, k=k: not x[5] and len(x[3]) > k and x[3][k] is not None  # noqa: E731
                out.append(f"{k / 10:.1f} s {fmt(part(s, lambda x, k=k: x[3][k] <= lim, g))}")
            print(f"  {nom:7} à {lim:.0f} m ou moins : " + " ; ".join(out) + f" ; à la passe {fmt(part(s, lambda x: x[2] <= lim, CTRL))}")
    for nom, s in (("moteur", e), ("réel", r)):
        print(f"  {nom}, par classe de D0 (0-2, 2-3, 3-4, 4-6, 6-9, 9+) : part en une touche, puis fins de possession")
        for i in range(len(P.D_BINS) + 1):
            xs = [x for m in s for x in m if P.classe_d(x[0]) == i]
            fins = {}
            for x in xs:
                k = "passe au sol" if x[4] else x[6]["fin"]
                fins[k] = fins.get(k, 0) + 1
            print(f"    {len(xs):6} une touche {sum(x[5] for x in xs) / len(xs):.3f} ; "
                  + ", ".join(f"{k} {v / len(xs):.3f}" for k, v in sorted(fins.items(), key=lambda t: -t[1])))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1])
