"""Rejeu de la porte 2 (v2-realisme/L54a) : la paire Off the Ball + Pace (« se démarquer », cible) vient-elle d'un
mécanisme ou d'un décalage de tirages ? Aux trois cas connus, la paire est rejouée (1) telle quelle, (2) sous la sonde du
contrôle (DEC-067), (3) tirages attribués par consommateur : la valeur ne dépend que de (sel, flux, fonction, joueur,
rang), jamais du nombre de tirages pris par les autres ; `SELS` sels, donc autant de jeux de tirages. Témoin positif :
la scène dédiée Anticipation + Pace, où Pace agit par un vrai mécanisme (hauteur de la ligne). Lecture seule.
Limite (contrôle qualité) : `gauss` garde une seconde valeur dans le générateur partagé ; l'attribution n'est donc pas parfaite
pour les flux qui l'emploient (pas le flux « placement », en cause ici). À traiter si la méthode est reprise pour D-85.
Usage : python L54a2-pace-tirages.py [instant-26-19-du-moteur-de-la-porte-1.pkl]
Ce fichier (hors dépôt) est `scene_instants(26)[19]` de `tests/test_attribut_99_contre_11.py`, écrit depuis une copie de
`236986c` ; les deux autres cas se rejouent sans lui.
"""
import hashlib
import os
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
import scripts.processus  # noqa: F401,E402
import tests.test_attribut_99_contre_11 as t  # noqa: E402
from v2engine import flux  # noqa: E402

SELS = 200
PAIRE = ("Off the Ball", "Pace")


class Attribues:
    """Remplace `random` et `getrandbits` des flux : valeur fixée par le consommateur et son rang."""

    def __init__(self, sel):
        self.sel, self.rangs, self.gardes, self.sans_joueur = sel, {}, [], 0

    def __enter__(self):
        for nom, rng in flux.STREAMS.items():
            for methode in ("random", "getrandbits"):
                setattr(rng, methode, self._servi(nom, methode))
                self.gardes.append((rng, methode))
        return self

    def __exit__(self, *_):
        for rng, methode in self.gardes:
            delattr(rng, methode)

    def _servi(self, nom, methode):
        def servi(*args):
            qui = t._draw_owner()
            if qui is None:
                self.sans_joueur += 1
            cle = (self.sel, nom, methode, args, (qui[2], qui[3]) if qui else None)
            rang = self.rangs[cle] = self.rangs.get(cle, 0) + 1
            propre = random.Random(int.from_bytes(hashlib.sha256(repr((cle, rang)).encode()).digest()[:8], "big"))
            return getattr(propre, methode)(*args)
        return servi


def cible(blob, nom, otb, pace, sel):
    with Attribues(sel) as a:
        rendu = t.replay(blob, nom, (("Off the Ball", otb), ("Pace", pace)))
    return rendu.target, rendu.intensity, a.sans_joueur


def court(effet):
    return "sans conclusion" if effet is None else [(round(v.x, 2), round(v.y, 2)) for _, v in sorted(effet.items())]


CAS = [("graine 272, instant 14", lambda: t.scene_instants(272)[14], "Danny Namaso"),
       ("graine 626, instant 18", lambda: t.scene_instants(626)[18], "Cameron Archer")]
if len(sys.argv) > 1:
    CAS.insert(0, ("graine 26, instant 19 (cas du L163)", lambda: pathlib.Path(sys.argv[1]).read_bytes(), "Matthis Abline"))
CAS.append(("témoin positif, scène Anticipation + Pace (« se replacer »)", t._depth_cover_in_a_slow_line, "R"))
for titre, construit, nom in CAS:
    blob = construit()
    print(f"{titre}, {nom} ; ordre des profils (OtB, Pace) : 11/11, 11/99, 99/11, 99/99")
    print("  tel quel        ", court(t.cumulated(blob, nom, *PAIRE, "target")))
    print("  sonde DEC-067   ", court(t.probed_cumulated(blob, nom, *PAIRE, "target")))
    pace_change = otb_change = sans_joueur = 0
    for sel in range(SELS):
        r = {(o, p): cible(blob, nom, o, p, sel) for o in (t.LOW, t.HIGH) for p in (t.LOW, t.HIGH)}
        pace_change += any(r[(o, t.LOW)][0] != r[(o, t.HIGH)][0] for o in (t.LOW, t.HIGH))
        otb_change += any(r[(t.LOW, p)][0] != r[(t.HIGH, p)][0] for p in (t.LOW, t.HIGH))
        sans_joueur += sum(v[2] for v in r.values())
    print(f"  tirages attribués, {SELS} jeux : Pace change la cible {pace_change} fois, Off the Ball {otb_change} fois ; "
          f"tirages sans joueur {sans_joueur}")
