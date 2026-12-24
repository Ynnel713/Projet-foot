"""Lectures demandées en revue du L54a (réserves A2 et A3), aucune série : empreintes de la sonde du risque de passe contre
celles des séries existantes du même moteur, et plus petit écart détectable par ligne du tableau de la porte 2 (puissance
0,80, test bilatéral à 0,05 : 2,80 / 1,96 fois la demi-largeur de l'intervalle à 95 % ; optimiste, Holm non compté)."""
import json
import re
from pathlib import Path

HERE = Path(__file__).parent


def prints(name: str) -> dict:
    return {m["match"]: m["empreinte"] for m in json.loads((HERE / name).read_text(encoding="utf-8"))["matchs"]}


for probe, references in (("L54a-l99-100.json", ("L54a-cand-alignement-100.json", "L57c-sonde-100.json")),
                          ("L54a-l99-g100-199.json", ("L57b-apres-sonde-g100-199.json", "L57b-base-g100-199.json"))):
    got = prints(probe)
    for name in references:
        ref = prints(name)
        print(f"{probe} contre {name} : {sum(ref.get(k) == v for k, v in got.items())} sur {len(got)}")

lines = (HERE / "L54a-porte-2.log").read_text(encoding="utf-8").splitlines()
print("\nligne | référence | demi-largeur | détectable à 80 % | en % de la référence")
for title, row in zip(lines, lines[1:]):
    found = re.match(r"  référence ([\d.]+) ; candidat [\d.]+ ; écart \S+ ± ([\d.]+)", row)
    if found and "(info" not in title:
        reference, half = map(float, found.groups())
        seen = half * 2.80 / 1.96
        print(f"{title[:88]} | {reference:g} | {half:g} | {seen:.3g} | {100 * seen / reference:.1f} %")
