"""Garde G2 de la porte 3 (`L106`) : ballons en profondeur du `L101`, sur le candidat seul, avec le lecteur `l101_sonde.compare` (même
relevé des deux côtés : colonne « après » et son intervalle). Règle : K1, borne basse au-dessus de 17 % ; K3, borne basse au-dessus de 50 %.
Manqué : cent matchs de plus sur des graines neuves, puis propriétaire.

  python l106_g2.py L106-cand-0-99-l101.json
"""
import contextlib
import io
import json
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src"), HERE]
RULES = {"K1, B gardé par le gardien (%)": 17.0, "K3, B, parti, il garde le ballon (%)": 50.0}


def verdicts(text: str) -> list[str]:
    out = []
    for name, floor in RULES.items():
        found = re.search(re.escape(name) + r"\s+([\d.]+) ->\s+([\d.]+) \[([\d.]+) ; ([\d.]+)\]", text)
        assert found and found[1] == found[2], f"{name} : ligne absente, ou deux relevés différents"
        out.append(f"G2, {name} : {found[2]} [{found[3]} ; {found[4]}] ; borne basse exigée au-dessus de {floor:g} : {'TENU' if float(found[3]) > floor else 'MANQUÉ'}")
    return out


if __name__ == "__main__":
    import l101_sonde
    with open(sys.argv[1], encoding="utf-8") as f:
        data = json.load(f)
    with tempfile.TemporaryDirectory() as folder:
        path, seen = os.path.join(folder, "liste.json"), io.StringIO()
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data["matchs"], f)
        with contextlib.redirect_stdout(seen):
            l101_sonde.compare(path, path)
    print("moteur", data["moteur"])
    print("\n".join(verdicts(seen.getvalue())))
    print("\nLecture complète (même relevé des deux côtés) :\n" + seen.getvalue())
