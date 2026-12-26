r"""`L187b`, gardes G2 (relais du presseur) et G3 (grappes) : séries appariées par graine, bande DEC-155 = max(± 5 % de la base,
± 1,96·SE de l'écart apparié), hausse seulement. Aucun match joué.
  ...python.exe l187b_gardes.py RELAIS-AVANT.pkl.gz RELAIS-APRES.pkl.gz GRAPPES-AVANT.json GRAPPES-APRES.json EMPREINTES.json"""
import json
import os
import statistics
import sys

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src"), os.path.dirname(os.path.abspath(__file__))]

import l164d_essai as relays  # noqa: E402


def judge(label: str, old: dict, new: dict, digits: int = 2) -> None:
    games = sorted(set(old) & set(new))
    gaps, base = [new[g] - old[g] for g in games], statistics.mean(old[g] for g in games)
    mean, half = statistics.mean(gaps), 1.96 * statistics.stdev(gaps) / len(games) ** 0.5
    band = max(0.05 * base, half)
    print(f"{label} : {base:.{digits}f} -> {base + mean:.{digits}f} ({mean:+.{digits}f} ± {half:.{digits}f}, {100 * mean / base:+.1f} %), bande ± "
          f"{band:.{digits}f}, {len(games)} matchs : {'HAUSSE HORS BANDE' if mean > band else 'TENU'}")


def main() -> None:
    old, new = ({m["match"]: m for m in relays.probe.load(p)} for p in sys.argv[1:3])
    before, after = ({m["match"]: m for m in json.load(open(p, encoding="utf-8"))} for p in sys.argv[3:5])
    known = {m["match"]: m["empreinte"] for m in json.load(open(sys.argv[5], encoding="utf-8"))}
    for name, games in (("relais", new), ("grappes", after)):
        print(f"{name}, moteur modifié : empreintes identiques à la sonde du L187b {sum(known.get(i) == m['empreinte'] for i, m in games.items())} sur {len(games)}")
    a, b = ({i: relays.summary(m) for i, m in games.items()} for games in (old, new))
    for label, key in (("G2 relais au contact", relays.CONTACT), ("G2 reprises en 2 s ou moins", "reprises en 2 s ou moins")):
        judge(label, {i: v[key] for i, v in a.items()}, {i: v[key] for i, v in b.items()})
    share = [{i: 100.0 * m["pas en mêlée"]["2.0"] / m["pas en jeu"] for i, m in games.items()} for games in (before, after)]
    judge("G3 temps en grappe à 2 m, moyenne des parts par match (%)", *share)
    for key in ("relais du presseur", "relais hors contact (information)", "relais du couvreur", relays.BEHIND, "course rapide des centraux (m)"):
        judge("  information, " + key.strip(), {i: v[key] for i, v in a.items()}, {i: v[key] for i, v in b.items()})


if __name__ == "__main__":
    main()
