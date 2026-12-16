r"""Diagnostic du ticket v2-realisme/L51a, Q2, contrôle de l'effet de seuil (contrat DEC-060) : parmi les retournements
de la dernière ligne comptés par `scripts/sonde_hauteur_ligne.py` (vitesse en longueur au-dessus de 1 m/s, sens opposé
en 1 s ou moins), part de ceux qui s'accompagnent d'un changement de sens de la place du joueur (cible de son intention,
`match.think`, comme `L135-termes-de-la-place.py` ; `home_target` est la position de formation, fixe), en longueur, dans les 1,5 s qui précèdent (fenêtre du retournement, 1 s, plus 0,5 s de retard de réaction ; mouvements de
place de moins de 0,02 m par pas ignorés). Un retournement sans changement de sens de la place est un retournement que la
place n'explique pas (le joueur dépasse sa place, ou ralentit et repart autour du seuil de 1 m/s). Même probe, mêmes
graines, même comptage que la sonde ; seule la classification s'ajoute. Mesure seule, moteur inchangé.

  relevé  (racine d'une copie de travail) : python <ce fichier> 20 --processus 12 --json f.json
  lecture : python <ce fichier> --comparer avant.json apres.json
"""
from __future__ import annotations

import argparse
import json
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.getcwd())

PLACE_EPS_M, PLACE_WINDOW_S = 0.02, 1.5


def play(i: int) -> dict:
    from ligue1sim.clubs import load_clubs
    from ligue1sim.season import CLUBS_PATH
    from scripts import sonde_hauteur_ligne as s
    from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint
    from v2engine import bloc as bloc_module
    from v2engine import match

    class Probe(s.Probe):
        def __init__(self):
            super().__init__()
            self.intentions = {}
            self.place = {}  # joueur -> (dernière avancée de la place, sens, instant du dernier changement de sens)
            self.with_turn = 0
            self.without_turn = 0

        def __call__(self, now_s, players, ball, scoring_team):
            if self.bloc is not None:
                for p in players:
                    if p.poste == "GK":
                        continue
                    it = self.intentions.get(p.name)
                    if it is None:
                        continue
                    x = bloc_module._progress(p.team, it.target.x)
                    last = self.place.get(p.name)
                    if last is None:
                        self.place[p.name] = (x, 0, -1e9)
                        continue
                    d = x - last[0]
                    if abs(d) < PLACE_EPS_M:
                        continue
                    sign = 1 if d > 0 else -1
                    turned = last[2] if last[1] in (0, sign) else now_s
                    self.place[p.name] = (x, sign, turned)
            before = self.reversals
            seen = {}
            if self.bloc is not None:
                seen = {k: v for k, v in self.longitudinal.items()}
            super().__call__(now_s, players, ball, scoring_team)
            if self.reversals > before:
                for name, (sign, t) in self.longitudinal.items():
                    old = seen.get(name)
                    if old is not None and old[0] != sign and t == now_s and now_s - old[1] <= s.REVERSAL_S:
                        pl = self.place.get(name)
                        if pl is not None and now_s - pl[2] <= PLACE_WINDOW_S:
                            self.with_turn += 1
                        else:
                            self.without_turn += 1

    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    real = bloc_module.Bloc.update
    bloc_module.Bloc.update = probe.bloc_update(real)
    real_think = match.think

    def think(player, *args, **kwargs):
        out = real_think(player, *args, **kwargs)
        probe.intentions[player.name] = out
        return out
    match.think = think
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        tr = match.simulate_match(home, away, duration_minutes=90.0, observer=probe)
    finally:
        bloc_module.Bloc.update = real
        match.think = real_think
    return {"match": i, "empreinte": fingerprint(tr), "retournements": probe.reversals,
            "avec changement de sens de la place": probe.with_turn, "sans": probe.without_turn,
            "temps dernière ligne (s)": probe.last_line_s}


def compare(a_path: str, b_path: str) -> None:
    from scripts.porte import p_value, paired
    a = {m["match"]: m for m in json.load(open(a_path, encoding="utf-8"))["matchs"]}
    b = {m["match"]: m for m in json.load(open(b_path, encoding="utf-8"))["matchs"]}
    for key in ("retournements", "avec changement de sens de la place", "sans"):
        r, c, st = paired({g: 60 * m[key] / m["temps dernière ligne (s)"] for g, m in a.items()},
                          {g: 60 * m[key] / m["temps dernière ligne (s)"] for g, m in b.items()})
        print(f"{key} (par joueur et par minute) : {r:.3f} -> {c:.3f} ; écart {st['moyenne']:+.3f} "
              f"[{st['ic95'][0]:+.3f} ; {st['ic95'][1]:+.3f}] ; p = {p_value(st):.3g}")
    tot = lambda d, k: sum(60 * m[k] / m["temps dernière ligne (s)"] for m in d.values()) / len(d)  # noqa: E731
    added = tot(b, "retournements") - tot(a, "retournements")
    added_without = tot(b, "sans") - tot(a, "sans")
    share = added_without / added if added else float("nan")
    print(f"part des retournements ajoutés sans changement de sens de la place : {share:.1%} "
          f"(seuil du contrat 50 % : {'effet de seuil de la sonde' if share > 0.5 else 'défaut de comportement'})")
    for d, lab in ((a, "avant"), (b, "après")):
        print(f"  {lab} : part sans changement de sens de la place {tot(d, 'sans') / tot(d, 'retournements'):.1%}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("matchs", type=int, nargs="?", default=20)
    ap.add_argument("--processus", type=int, default=1)
    ap.add_argument("--json")
    ap.add_argument("--comparer", nargs=2)
    args = ap.parse_args()
    if args.comparer:
        compare(*args.comparer)
        return
    with ProcessPoolExecutor(max_workers=min(args.processus, args.matchs)) as pool:
        ms = sorted(pool.map(play, range(args.matchs)), key=lambda m: m["match"])
    for m in ms:
        print(m["match"], m["empreinte"], m["retournements"], m["avec changement de sens de la place"], m["sans"])
    with open(args.json, "w", encoding="utf-8") as h:
        json.dump({"matchs": ms}, h, ensure_ascii=False)


if __name__ == "__main__":
    main()
