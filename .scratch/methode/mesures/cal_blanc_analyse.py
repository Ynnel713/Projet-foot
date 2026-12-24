r"""Lecture de la calibration à blanc (methode/CAL-BLANC, DEC-261). Aucun match joué ici.

Usage (racine du dépôt) :
  python .scratch/methode/mesures/cal_blanc_analyse.py volumes SERIE.jsonl DEBUT FIN   (contre la base existante, même graine)
  python .scratch/methode/mesures/cal_blanc_analyse.py attributs SERIE.jsonl [DERNIER INDICE]   (équipe à 85 contre équipe à 60)
  python .scratch/methode/mesures/cal_blanc_analyse.py prix SERIE.jsonl DEBUT FIN VARIANTE   (écarts appariés, tableau du prix payé)"""
import importlib.util
import json
import pathlib
import statistics
import sys

ICI = pathlib.Path(__file__).parent
BASE = ICI.parents[1] / "v2-realisme/mesures/L57b-apres2-100.json"
CIBLES = (4.5, 2.7)
T95 = {4: 2.776, 9: 2.262, 19: 2.093, 78: 1.991}
VOLUMES = (("tirs par équipe", "tirs par équipe", 1), ("cadrés", "tirs cadrés (part)", 2), ("xG", "xG neutre par match", 2),
           ("passes", "passes par match", 0), ("réussies", "passes réussies (part)", 3), ("centres par équipe", "centres par équipe", 1),
           ("corners", "corners par match", 1), ("face-à-face", "gardien : face-à-face par match", 1),
           ("fautes", "fautes par match", 1), ("tacles", "tacles par match", 1),
           ("hors-jeu", "hors-jeu par match", 1))  # parts : moyenne des parts match par match


def moyenne_ic(v):
    n = len(v)
    return statistics.fmean(v), T95[n - 1] * statistics.stdev(v) / n ** 0.5


def lire(chemin):
    return [json.loads(l) for l in open(chemin, encoding="utf-8")]


def volumes(chemin, debut, fin, noms):
    base = json.load(open(BASE, encoding="utf-8"))
    rang = {m: k for k, m in enumerate(base["matchs"])}
    b = lambda cle, i: base["par match"][cle][rang[i]]  # noqa: E731
    lignes = {}
    for r in lire(chemin):
        if r["attribut"] is None and debut <= r["match"] <= fin:
            assert r["match"] not in lignes.setdefault(r["variante"], {}), "match en double"
            lignes[r["variante"]][r["match"]] = r["r"]
    graines = list(range(debut, fin + 1))
    ref = [b("buts par match", i) for i in graines]
    print(f"base : {statistics.fmean(ref):.2f} buts, " + ", ".join(
        f"{n} {statistics.fmean(b(k, i) for i in graines):.{p}f}" for n, k, p in noms))
    for nom, par in sorted(lignes.items(), key=lambda x: statistics.fmean(m["buts par match"] for m in x[1].values())):
        assert sorted(par) == graines, (nom, "graines manquantes")
        v = [par[i]["buts par match"] for i in graines]
        m, h = moyenne_ic(v)
        d, dh = moyenne_ic([x - y for x, y in zip(v, ref)])
        etat = " ; ".join(f"{c} : " + ("établie" if d + dh < 0 and m + h <= c else "atteinte" if d + dh < 0 and m <= c else "non atteinte")
                          for c in CIBLES)
        print(f"{nom} : {m:.2f} buts [{m - h:.2f} ; {m + h:.2f}], écart {d:+.2f} [{d - dh:+.2f} ; {d + dh:+.2f}] | {etat} | "
              + ", ".join(f"{n} {statistics.fmean(par[i][k] for i in graines):.{p}f}" for n, k, p in noms))


PRIX = ("buts par match", "passes par match", "xG neutre par match", "tirs par équipe", "tirs cadrés (part)", "conversion des tirs (part)", "arrêts par match",
        "part des tirs de près (16 m)", "gardien : face-à-face par match", "centres par équipe", "corners par match",
        "passes réussies (part)", "fautes par match", "tacles par match", "hors-jeu par match", "penaltys par match")


def prix(chemin, debut, fin, variante):
    base = json.load(open(BASE, encoding="utf-8"))
    rang = {m: k for k, m in enumerate(base["matchs"])}
    par = {r["match"]: r["r"] for r in lire(chemin) if r["variante"] == variante and debut <= r["match"] <= fin}
    assert sorted(par) == list(range(debut, fin + 1)), "graines manquantes"
    b = lambda cle, i: base["par match"][cle][rang[i]]  # noqa: E731
    for cle in PRIX:
        paires = [(b(cle, i), r[cle]) for i, r in par.items() if r[cle] is not None and b(cle, i) is not None]
        ecarts = [y - x for x, y in paires]
        m, h = moyenne_ic(ecarts)
        print(f"{cle} : {statistics.fmean(x for x, _ in paires):.3f} -> {statistics.fmean(y for _, y in paires):.3f}, écart {m:+.3f} "
              f"[{m - h:+.3f} ; {m + h:+.3f}], {len(paires)} matchs")
    tirs = [(2 * b("tirs par équipe", i), 2 * r["tirs par équipe"]) for i, r in par.items()]
    buts = [(b("buts par match", i), r["buts par match"]) for i, r in par.items()]
    print("buts par tir, tous matchs réunis : " + " -> ".join(
        f"{sum(x[k] for x in buts) / sum(x[k] for x in tirs):.3f}" for k in (0, 1)))


def attributs(chemin, dernier=621):
    """Écart haut - bas par affiche (deux matchs, rôles inversés), de 602 à `dernier` (621 : 10 affiches, Student à
    9 degrés de liberté)."""
    spec = importlib.util.spec_from_file_location("att01b", ICI / "att01b_analyse.py")
    a = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(a)
    metriques = {k: a.METRIQUES[k] for k in ("Aggression", "Tackling", "Decisions", "Anticipation")} | {"Finishing": (a.finition, +1)}
    groupes, par_moteur = {}, {}
    for r in lire(chemin):
        if r["attribut"] in metriques:
            groupes.setdefault((r["attribut"], r.get("variante", "att01b")), []).append(r)
    for (attribut, variante), rs in sorted(groupes.items()):
        assert sorted(r["match"] for r in rs) == list(range(602, dernier + 1)), (attribut, variante)
        metrique, sens = metriques[attribut]
        affiches, hauts, bas = {}, [], []
        for r in rs:
            h, b = a.valeur(r, "haut", metrique), a.valeur(r, "bas", metrique)
            if h == h and b == b:
                affiches.setdefault(r["match"] // 2, []).append(h - b); hauts.append(h); bas.append(b)
        if len(affiches) < (dernier - 601) // 2:
            print(f"{attribut}, {variante} : {len(affiches)} affiches lisibles, non lu"); continue
        par_moteur.setdefault(attribut, {})[variante] = {k: statistics.fmean(v) for k, v in affiches.items()}
        m, d = moyenne_ic([statistics.fmean(v) for v in affiches.values()])
        rel = m / ((statistics.fmean(hauts) + statistics.fmean(bas)) / 2)
        etabli = m - d > 0 if sens > 0 else m + d < 0
        print(f"{attribut}, {variante} : 85 {statistics.fmean(hauts):.3g}, 60 {statistics.fmean(bas):.3g}, écart {m:+.3g} "
              f"[{m - d:+.3g} ; {m + d:+.3g}], {rel:+.0%} : {'visible' if etabli and abs(rel) >= 0.15 else 'effet établi' if etabli else 'non établi'}")
    for attribut, v in par_moteur.items():  # l'effet de l'attribut change-t-il d'un moteur à l'autre ? (apparié par affiche)
        if {"base", "A"} <= set(v) and set(v["base"]) == set(v["A"]):
            m, d = moyenne_ic([v["A"][k] - v["base"][k] for k in v["base"]])
            print(f"{attribut}, effet dans A moins effet dans base : {m:+.3g} [{m - d:+.3g} ; {m + d:+.3g}]")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1] == "volumes":
        volumes(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), VOLUMES)
    elif sys.argv[1] == "prix":
        prix(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5])
    else:
        attributs(*sys.argv[2:3], *map(int, sys.argv[3:4]))
