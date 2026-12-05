"""Table de référence des styles de joueurs (chantier `v2-styles-joueurs`, ticket 01) : moyenne et écart-type (de
population) de chaque attribut lu par les styles, par famille de postes, sur tous les joueurs de la base tels que le
moteur les charge (`clubs.load_all_clubs` : attributs recalés sur la note, `players.weighted_attributes`). Écrit
`v2engine/style_reference.py`, table figée : ajouter un joueur à la base ne change le style de personne tant que la
table n'est pas régénérée, sur décision du propriétaire.

Usage : .venv\\Scripts\\python.exe -m scripts.reference_styles [--base data/joueurs.xlsx] [--sortie v2engine/style_reference.py]
"""

from __future__ import annotations

import argparse
import statistics
from collections.abc import Iterable
from pathlib import Path

from ligue1sim.clubs import load_all_clubs
from v2engine.style_joueur import CATALOGUE, FAMILLE, attributs_de_famille, player_notes

BASE = Path("data/joueurs.xlsx")
SORTIE = Path("v2engine/style_reference.py")


def all_players(base: Path) -> list:
    """Tous les joueurs de la base, dans l'ordre du chargeur."""
    return [p for club in load_all_clubs(base) for p in club.players]


def reference(players: Iterable) -> dict[str, dict[str, tuple[float, float]]]:
    """{famille: {attribut: (moyenne, écart-type)}}, notes présentes seulement, arrondies à 1e-3."""
    values: dict[str, dict[str, list[float]]] = {f: {a: [] for a in attributs_de_famille(f)} for f in CATALOGUE}
    for p in players:
        famille = FAMILLE.get(p.poste)
        if famille is None:
            continue
        for a, v in player_notes(p, famille).items():
            values[famille][a].append(v)
    return {f: {a: (round(statistics.fmean(v), 3), round(statistics.pstdev(v), 3)) for a, v in sorted(attrs.items())
                if len(v) >= 2}
            for f, attrs in values.items()}


def render(table: dict[str, dict[str, tuple[float, float]]], count: int) -> str:
    lines = ['"""Table de référence des styles de joueurs (chantier `v2-styles-joueurs`, ticket 01), GÉNÉRÉE par',
             f"`scripts/reference_styles.py` sur {count} joueurs de `data/joueurs.xlsx` : ne pas modifier à la main.",
             'Famille de postes -> attribut -> (moyenne, écart-type de population) des notes chargées par le moteur."""',
             "", "REFERENCE: dict[str, dict[str, tuple[float, float]]] = {"]
    for famille, attrs in table.items():
        lines.append(f'    "{famille}": {{')
        lines += [f'        "{a}": ({m!r}, {s!r}),' for a, (m, s) in attrs.items()]
        lines.append("    },")
    lines.append("}")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base", type=Path, default=BASE)
    parser.add_argument("--sortie", type=Path, default=SORTIE)
    args = parser.parse_args(argv)
    players = all_players(args.base)
    args.sortie.write_text(render(reference(players), len(players)), encoding="utf-8", newline="\n")
    print(f"{args.sortie} : {len(players)} joueurs")


if __name__ == "__main__":
    main()
