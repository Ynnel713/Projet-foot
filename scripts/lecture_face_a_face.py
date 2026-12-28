"""Lecture du relevé des face-à-face de la porte 3 (lot v2-realisme/L106, contrat dans `docs/agents/portes.md`) : lignes G1 et G3,
D-113 et D-116, puis les lectures sans verdict. Entrée : `{"moteur", "matchs"}`, un `scripts.diagnostic_face_a_face.play` par match.
Intervalles à 95 % : tirage des matchs (4 000 tirages, graine 1). Définitions écrites avant la série :
- face-à-face : possession d'un porteur vu seul face au gardien (`gardien.face_to_face`), à 25 m ou moins du but ;
- issues (une seule par face-à-face) : but ; capté ; repoussé ou relâché, dans l'axe ou de côté (vitesse du ballon juste après) ; dévié en
  corner (corner suivant l'arrêt) ; faute du gardien ; tir à côté, contré ou sur le montant ; passe ; ballon perdu sur un défenseur, faute
  d'un défenseur ou autre. « Plongeon raté, gardien au sol » recoupe les autres : compté à part ;
- situations du tir en face-à-face : gardien dépassé (pas plus de 1 m plus près du but que le tireur, comme au `L100b`) ; au contact (4 m ou
  moins du tireur) ; sur sa ligne (2 m ou moins devant elle) ; avancé, à distance (le reste) ;
- D-113 : gardien traversé à moins de 3 m avant la ligne de but, sans plongeon, geste ni gardien au sol (`L100a1`) ;
- D-116 : arrêt en plongeon, bas du ballon au-dessus de l'épaule (`L100b`).

  python -m scripts.lecture_face_a_face RELEVE.json [--cas 5]
"""

from __future__ import annotations

import argparse
import json
import math
import random
from collections import Counter

from v2engine import shooting

SAVED = ("capté", "repoussé", "claqué")
CONTACT_M, LINE_M, D113_M, D113_MAX = 4.0, 2.0, 3.0, 0.25
G1_MIN = 0.5
BANDS = ((0.0, 6.0), (6.0, 11.0), (11.0, 16.0), (16.0, 25.0), (25.0, 200.0))
OTHER_ISSUES = ("tir à côté, contré ou montant", "passe", "ballon perdu, faute d'un défenseur ou autre", "faute du gardien")


def outcome(match_row: dict, p: dict) -> str:
    """Issue d'un face-à-face, parmi celles de la définition."""
    issue = p["issue"]
    if issue == "tir : but":
        return "but"
    if issue == "tir : sans but":
        shot = match_row["tirs"][p["tir"]] if p.get("tir") is not None else None
        save = shot["arret"] if shot else None
        if shot is None or shot["issue"] not in SAVED or save is None:
            return "tir à côté, contré ou montant"
        return saved_as(save)
    if issue == "ballon pris par le gardien":
        dive = next((d for d in match_row["plongeons"] if d["porteur"] == p["porteur"] and abs(d["s"] - p["fin_s"]) <= 0.25 and "suite" in d), None)
        return "capté" if dive is None else saved_as(dive)
    if issue == "faute du gardien":
        return "faute du gardien"
    return "passe" if issue == "passe" else "ballon perdu, faute d'un défenseur ou autre"


def saved_as(save: dict) -> str:
    if save["suite"] == "corner":
        return "dévié en corner"
    return "capté" if save["issue"] == "capté" else "repoussé dans l'axe" if save["cote"] == "axe" else "repoussé de côté"


def situation(shot: dict) -> str:
    if shot["depasse"]:
        return "gardien dépassé"
    if shot["gardien_m"] <= CONTACT_M:
        return "gardien avancé au contact"
    return "gardien sur sa ligne" if shot["profondeur_m"] <= LINE_M else "gardien avancé, à distance"


def unpunished(p: dict) -> bool:
    """D-113 : gardien battu de près sans rien tenter."""
    return (p["traverse_m"] is not None and p["traverse_m"] < D113_M and not p["sur_ligne"] and not p["gestes_gardien"]
            and not p["plonge"] and not p["au_sol"])


def high_dive(save: dict, shot: dict) -> bool:
    return shot["reaction"] == shooting.KEEPER_DIVE and save["z"] is not None and save["z"] > save["epaule"]


class Table:
    """Valeurs et intervalles sur les mêmes tirages de matchs."""

    def __init__(self, rows: list[dict], draws: int = 4000) -> None:
        rng = random.Random(1)
        self.rows, self.samples = rows, [[rng.randrange(len(rows)) for _ in rows] for _ in range(draws)]

    def value(self, top, under=None) -> tuple[float, float, float, float, float]:
        """(valeur, bas, haut, numérateur, dénominateur) de somme(top) / somme(under) ; sans `under`, par match."""
        a = [top(r) for r in self.rows]
        b = [1 if under is None else under(r) for r in self.rows]
        total, base = sum(a), sum(b)
        if not base:
            return math.nan, math.nan, math.nan, total, base
        drawn = sorted(sum(a[i] for i in s) / d for s in self.samples if (d := sum(b[i] for i in s)))
        return total / base, drawn[int(0.025 * len(drawn))], drawn[max(0, int(0.975 * len(drawn)) - 1)], total, base

    def show(self, label: str, top, under=None, percent: bool = False, verdict=None) -> tuple:
        out = self.value(top, under)
        scale, unit = (100.0, " %") if percent else (1.0, "")
        print(f"  {label:<74}{scale * out[0]:8.2f}{unit} [{scale * out[1]:.2f} ; {scale * out[2]:.2f}]"
              + (f"  ({out[3]:.0f} sur {out[4]:.0f})" if under is not None and percent else "") + (f"  => {verdict(*out[:3])}" if verdict else ""))
        return out


def read(rows: list[dict], cases: int = 5) -> dict[str, tuple]:
    t, kept = Table(rows), {}
    faces = lambda r: [p for p in r["possessions"] if p["face"]]  # noqa: E731
    shots = lambda r: [s for s in r["tirs"] if s["face"]]  # noqa: E731
    saves = lambda r: [(s["arret"], s) for s in r["tirs"] if s["arret"] is not None]  # noqa: E731
    count = lambda items, test=lambda x: True: lambda r: sum(bool(test(x)) for x in items(r))  # noqa: E731
    mean = lambda items, key: ((lambda r: sum(x[key] for x in items(r) if x.get(key) is not None)),  # noqa: E731
                               (lambda r: sum(x.get(key) is not None for x in items(r))))
    print(f"{len(rows)} matchs ; {sum(len(faces(r)) for r in rows)} face-à-face, {sum(len(r['tirs']) for r in rows)} tirs hors penalty, "
          f"dont {sum(len(shots(r)) for r in rows)} en face-à-face")

    print("EN TÊTE, D-116")
    kept["D-116"] = t.show("arrêts en plongeon au-dessus de l'épaule, par match", lambda r: sum(high_dive(a, s) for a, s in saves(r)))

    print("LIGNES À VERDICT")
    kept["G1"] = t.show("G1. gardien arrêté au moment du tir, en face-à-face", count(shots, lambda s: s["arrete"]), count(shots), True,
                        lambda v, low, high: "AUCUN TIR LU" if math.isnan(v) else "TENU" if low > G1_MIN else "MANQUÉ")
    t.show("    dont hors gardiens au sol", count(shots, lambda s: s["arrete"] and not s["au_sol"]), count(shots, lambda s: not s["au_sol"]), True)
    issues = [Counter(outcome(r, p) for p in faces(r)) for r in rows]
    names = ["but", "capté", "repoussé dans l'axe", "repoussé de côté", "dévié en corner", *OTHER_ISSUES]
    by_row = {id(r): c for r, c in zip(rows, issues)}
    print("  G3. issues des face-à-face")
    for name in names:
        kept[name] = t.show(f"    {name}", lambda r, name=name: by_row[id(r)][name], count(faces), True)
    others = [n for n in OTHER_ISSUES if kept[n][1] > 0.0]
    print(f"  G3 => {'AUCUN FACE-À-FACE LU' if not any(issues) else 'TENU' if others else 'REFUS DU LOT'} : issues autres qu'arrêt ou but dont l'intervalle exclut 0 : {', '.join(others) or 'aucune'}")
    t.show("    à part : plongeon raté pendant le face-à-face, gardien au sol", count(faces, lambda p: p["plongeon_rate"]), count(faces), True)

    print("D-113")
    kept["D-113"] = t.show("gardien battu de près sans rien tenter, par match", lambda r: sum(map(unpunished, r["possessions"])), None, False,
                           lambda v, low, high: "QUESTION AU PROPRIÉTAIRE" if low > D113_MAX else "pas de question")

    print("LECTURES, SANS VERDICT")
    t.show("face-à-face par match", count(faces))
    t.show("penaltys par match", lambda r: r["penaltys"])
    print("  passes en face-à-face, par direction")
    for name in ("en avant", "latérale", "en retrait", None):
        t.show(f"    {name or 'non lue'}", count(faces, lambda p, name=name: p["issue"] == "passe" and p["direction"] == name), count(faces), True)
    t.show("gestes contre le gardien, par match (0 par construction)", lambda r: sum(p["gestes_gardien"] for p in faces(r)))
    t.show("gestes contre un défenseur, une fois en face-à-face, par match", lambda r: sum(p["gestes_defenseur"] for p in faces(r)))
    t.show("    dont réussis (gestes contre le gardien compris, s'il y en a)", lambda r: sum(p["gestes_reussis"] for p in faces(r)), lambda r: sum(p["gestes_defenseur"] + p["gestes_gardien"] for p in faces(r)), True)
    print("  réussite des tirs en face-à-face, par situation [repères indirects : 45 à 50 % au contact, 30 à 40 % sur sa ligne]")
    for name in ("gardien avancé au contact", "gardien sur sa ligne", "gardien avancé, à distance", "gardien dépassé"):
        here = lambda s, name=name: situation(s) == name  # noqa: E731
        t.show(f"    {name}", count(shots, lambda s, here=here: here(s) and s["issue"] == "but"), count(shots, here), True)
    print("  géométrie à la frappe, en face-à-face (moyennes)")
    for label, key in (("tireur au but (m)", "but_m"), ("tireur au gardien (m)", "gardien_m"), ("gardien à sa ligne (m)", "profondeur_m"),
                       ("gardien à la bissectrice (m)", "bissectrice_m"), ("angle du but vu par le tireur (degrés)", "angle_but"),
                       ("angle laissé libre par le gardien (degrés)", "angle_libre")):
        t.show(f"    {label}", *mean(shots, key))
    t.show("    écart à la profondeur visée (m)", lambda r: sum(abs(s["profondeur_m"] - s["visee_m"]) for s in shots(r)), count(shots))
    dives = lambda r: r["plongeons"]  # noqa: E731
    t.show("plongeons dans les pieds, par match", count(dives))
    t.show("    distance du porteur au plongeon (m)", *mean(dives, "gardien_m"))
    t.show("    ballon tenu 0,5 s ou moins (D-118, tous plongeons), par match", count(dives, lambda d: d["tenu_s"] <= 0.5))
    for name in ("capté", "repoussé", "relâché", "raté"):
        t.show(f"    {name}", count(dives, lambda d, name=name: d["issue"] == name), count(dives), True)

    print("  sorties inattendues du gardien (Eccentricity au-dessus de 40 ; ballon libre que sa course lui refuse de peu ; réponse tirée par le moteur)")
    whims = lambda r: r["sorties"]  # noqa: E731
    out_for = lambda r: [w for w in r["sorties"] if w["sort"]]  # noqa: E731
    t.show("    occasions, par match", count(whims))
    t.show("    il tente sa chance, par match", count(out_for))
    for name in ("gardien", "défense", "attaque"):
        t.show(f"    joué ensuite par : {name}", count(out_for, lambda w, name=name: w["suite"] == name), count(out_for), True)
    t.show("    arrêt de jeu ou fin du match d'abord", count(out_for, lambda w: w["suite"] not in ("gardien", "défense", "attaque")), count(out_for), True)
    t.show("    tir de l'attaque dans les 5 s", count(out_for, lambda w: w["tir_apres"]), count(out_for), True)

    print("  arrêts sur tir")
    touched = lambda r: [a for a, _ in saves(r)] + [d for d in r["plongeons"] if "suite" in d]  # noqa: E731
    for name in ("capté", "repoussé", "claqué", "relâché"):
        t.show(f"    {name}, tous tirs", count(saves, lambda x, name=name: x[0]["issue"] == name), count(saves), True)
    for low, high in BANDS:
        near = lambda x, low=low, high=high: low <= x[1]["but_m"] < high  # noqa: E731
        t.show(f"    capté, tir de {low:.0f} à {high:.0f} m", count(saves, lambda x, near=near: near(x) and x[0]["issue"] == "capté"), count(saves, near), True)
    for label, test in (("sous le genou (0,5 m)", lambda z, e: z < 0.5), ("du genou à l'épaule", lambda z, e: 0.5 <= z <= e), ("au-dessus de l'épaule", lambda z, e: z > e)):
        at = lambda x, test=test: x[0]["z"] is not None and test(x[0]["z"], x[0]["epaule"])  # noqa: E731
        t.show(f"    capté, ballon {label}", count(saves, lambda x, at=at: at(x) and x[0]["issue"] == "capté"), count(saves, at), True)
    t.show("    arrêts du pied, par match (0 par construction, incomplet)", lambda r: 0)
    t.show("    arrêts d'un gardien déjà dépassé (D-115), par match", count(saves, lambda x: x[1].get("depasse")))
    print("  ballon non capté par le gardien (tirs et plongeons, D-111) : qui le joue ensuite ?")
    loose = lambda r: [a for a in touched(r) if a["issue"] != "capté"]  # noqa: E731
    for name in ("attaque", "défense", "gardien", "corner"):
        t.show(f"    {name}", count(loose, lambda a, name=name: a["suite"] == name), count(loose), True)
    t.show("    tir de l'attaque dans les 5 s, par match", count(loose, lambda a: a["tir_apres"]))

    print("  réussite des tirs, hors penalty")
    everything = lambda r: r["tirs"]  # noqa: E731
    for low, high in BANDS:
        near = lambda s, low=low, high=high: low <= s["but_m"] < high  # noqa: E731
        t.show(f"    de {low:.0f} à {high:.0f} m", count(everything, lambda s, near=near: near(s) and s["issue"] == "but"), count(everything, near), True)
    t.show("    tous", count(everything, lambda s: s["issue"] == "but"), count(everything), True)
    print("  montants, par tir non contré")
    for label, test in (("pied", lambda s: not s["tete"]), ("tête", lambda s: s["tete"])):
        free = lambda s, test=test: test(s) and s["issue"] != "contré"  # noqa: E731
        t.show(f"    {label}, tous", count(everything, lambda s, free=free: free(s) and s["montant"]), count(everything, free), True)
        t.show(f"    {label}, non rentrés", count(everything, lambda s, free=free: free(s) and s["montant"] and s["montant_suite"] != "rentré"), count(everything, free), True)
    print("  réussite des tirs en face-à-face selon les notes (tiers bas, tiers haut des tirs)")
    for note in ("One on Ones", "Positioning", "Finishing", "Composure"):
        values = sorted(s["notes"][note] for r in rows for s in shots(r))
        if len(values) >= 3:
            low, high = values[len(values) // 3], values[2 * len(values) // 3]
            for label, test in ((f"{note}, {low:.0f} ou moins", lambda s, low=low, note=note: s["notes"][note] <= low),
                                (f"{note}, {high:.0f} ou plus", lambda s, high=high, note=note: s["notes"][note] >= high)):
                t.show(f"    {label}", count(shots, lambda s, test=test: test(s) and s["issue"] == "but"), count(shots, test), True)
    extremes(rows, faces, shots, cases)
    return kept


def extremes(rows, faces, shots, cases: int) -> None:
    """Cas à regarder à l'écran : graine, minute, joueurs."""
    print("CAS EXTRÊMES (graine, minute, attaquant contre gardien)")
    lists = (("gardien battu de près sans rien tenter, au plus près", [(p["traverse_m"], r, p["traverse_s"] / 60.0, p["porteur"], p["gardien"]) for r in rows for p in r["possessions"] if unpunished(p)], False, "m du gardien"),
             ("face-à-face les plus longs", [(p["fin_s"] - p["face_s"], r, p["face_s"] / 60.0, p["porteur"], p["gardien"]) for r in rows for p in faces(r)], True, "s"),
             ("gardien le plus loin de la bissectrice au tir", [(s["bissectrice_m"], r, s["minute"], s["joueur"], s["gardien"]) for r in rows for s in shots(r) if not s["depasse"]], True, "m"),
             ("angle laissé libre le plus grand, tir sans but", [(s["angle_libre"], r, s["minute"], s["joueur"], s["gardien"]) for r in rows for s in shots(r) if s["issue"] != "but"], True, "degrés"),
             ("arrêts en plongeon les plus hauts", [(s["arret"]["z"], r, s["minute"], s["joueur"], s["gardien"]) for r in rows for s in r["tirs"] if s["arret"] and high_dive(s["arret"], s)], True, "m de haut"))
    for title, found, down, unit in lists:
        print(f"  {title}")
        for value, r, minute, who, keeper in sorted(found, key=lambda x: (-x[0] if down else x[0], x[1]["graine"], x[2]))[:cases]:
            print(f"    graine {r['graine']}, {minute:.1f} min, {who} contre {keeper} : {value:.1f} {unit}")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("releve")
    parser.add_argument("--cas", type=int, default=5)
    args = parser.parse_args(argv)
    with open(args.releve, encoding="utf-8") as f:
        data = json.load(f)
    print("moteur", data["moteur"])
    read(data["matchs"], args.cas)


if __name__ == "__main__":
    main()
