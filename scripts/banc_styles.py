"""Banc des styles de joueurs (chantier `v2-styles-joueurs`, ticket 01) : style calculé de chaque joueur de la base, à
son poste principal ; répartition par famille de postes ; accord avec la colonne « Catégorie » saisie à la main (jeu
de contrôle, décision du propriétaire du 05/12/2026) ; joueurs les plus typés de chaque style, pour relecture.

Accord : sur les joueurs dont la catégorie donne un rôle dédié à leur poste (`roles.role_of` différent du rôle par
défaut), traduit en style par `EQUIVALENCES` (rôle du moteur -> style du catalogue du 05/12/2026). Les étiquettes qui
décrivent une consigne plutôt qu'un profil (récupérateur, milieu relayeur, second attaquant ailier) n'ont pas
d'équivalent et sortent de l'accord, comme une étiquette qui n'est pas un style du poste. Intensité : quartiles par famille.

Usage : .venv\\Scripts\\python.exe -m scripts.banc_styles [--json sortie.json] [--top 10]
"""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

from scripts.reference_styles import BASE, all_players
from v2engine.roles import DEFAULT_ROLE, role_of
from v2engine.style_joueur import CATALOGUE, FAMILLE, INTENSITE_MAX, INTENSITE_MIN, player_style

# (famille, rôle du moteur tiré de la catégorie) -> style équivalent ; absent : même nom ; None : hors accord
EQUIVALENCES: dict[tuple[str, str], str | None] = {
    ("ailiers", "ailier de couloir"): "ailier classique",
    ("ailiers", "piston"): "ailier classique",
    ("ailiers", "ailier intérieur"): "ailier inversé",
    ("ailiers", "second attaquant"): None,
    ("attaquants", "buteur axial"): "renard des surfaces",
    ("attaquants", "second attaquant"): "faux neuf",
    ("milieux défensifs", "récupérateur"): None,
    ("milieux centraux", "récupérateur"): None,
    ("milieux offensifs", "récupérateur"): None,
    ("milieux défensifs", "meneur"): "meneur de jeu",
    ("milieux centraux", "meneur"): "meneur de jeu",
    ("milieux offensifs", "meneur"): "meneur de jeu",
}


def _quartiles(v: list[float]) -> list[float]:
    v = sorted(v)
    return [round(v[int(q * (len(v) - 1))], 2) for q in (0.0, 0.25, 0.5, 0.75, 1.0)]


def player_label(p) -> str:
    return f"{p.prenom} {p.nom}".strip() + f" ({p.club})"


def run(players: list, top: int = 10) -> dict:
    repartition: dict[str, Counter] = defaultdict(Counter)
    typés: dict[str, list[tuple[float, str]]] = defaultdict(list)
    accord: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    confusion: Counter = Counter()
    scores: dict[str, list[float]] = defaultdict(list)
    intensites: dict[str, list[float]] = defaultdict(list)
    for p in players:
        famille = FAMILLE.get(p.poste)
        if famille is None:
            continue
        r = player_style(p)
        repartition[famille][r.style] += 1
        typés[f"{famille} / {r.style}"].append((r.score, player_label(p)))
        scores[famille].append(r.score)
        intensites[famille].append(r.intensite)
        attendu = role_of(p.poste, p.categorie)
        if p.categorie and attendu != DEFAULT_ROLE.get(p.poste):
            attendu = EQUIVALENCES.get((famille, attendu), attendu)
            if attendu not in {s.nom for s in CATALOGUE[famille]}:  # consigne ou étiquette d'un autre poste
                continue
            accord[attendu][1] += 1
            accord[attendu][0] += int(r.style == attendu)
            confusion[f"{attendu} -> {r.style}"] += 1
    total_ok = sum(a for a, _ in accord.values())
    total = sum(n for _, n in accord.values())
    return {
        "joueurs": len(players),
        "repartition": {f: {s: round(n / sum(c.values()), 3) for s, n in c.most_common()}
                        for f, c in repartition.items()},
        "accord": {"exact": total_ok, "total": total, "part": round(total_ok / total, 3) if total else None,
                   "par_style": {s: f"{a}/{n}" for s, (a, n) in sorted(accord.items())}},
        "confusion": dict(confusion.most_common()),
        "score_quartiles": {f: _quartiles(v) for f, v in scores.items()},
        "score_reperes": {f: [round(sorted(v)[int(q * (len(v) - 1))], 3) for q in (0.1, 0.5, 0.9)]
                          for f, v in scores.items() if f != "gardiens"},
        "a_la_borne_basse": {f: round(sum(i <= INTENSITE_MIN for i in v) / len(v), 3) for f, v in intensites.items()
                             if f != "gardiens"},
        "a_la_borne_haute": {f: round(sum(i >= INTENSITE_MAX for i in v) / len(v), 3) for f, v in intensites.items()
                             if f != "gardiens"},
        "intensite_quartiles": {f: _quartiles(v) for f, v in intensites.items()},
        "plus_typés": {k: [f"{nom} {score:.2f}" for score, nom in sorted(v, key=lambda t: (-t[0], t[1]))[:top]]
                       for k, v in sorted(typés.items())},
    }


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base", type=Path, default=BASE)
    parser.add_argument("--json", type=Path)
    parser.add_argument("--top", type=int, default=10)
    args = parser.parse_args(argv)
    result = run(all_players(args.base), args.top)
    for famille, rep in result["repartition"].items():
        print(famille, " ; ".join(f"{s} {v:.0%}" for s, v in rep.items()))
    a = result["accord"]
    print(f"accord {a['exact']}/{a['total']} = {a['part']:.1%}", a["par_style"])
    if args.json:
        args.json.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
