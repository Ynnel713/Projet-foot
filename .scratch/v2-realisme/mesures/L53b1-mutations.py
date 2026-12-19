r"""Cas négatifs du ticket v2-realisme/L53b1 (mesure seule), un chemin coupé à la fois :
- tirages du flux placement servis joueur par joueur (chaque joueur reçoit, au profil 99, les valeurs qu'il a reçues au
  profil 11, dans le même ordre) : si la cible revient à celle du profil 11, l'attribut n'agit sur elle que par le
  décalage du flux (tirages consommés par d'autres joueurs) ;
- chance de lecture de la ligne de passe (`bloc.lane_read_probability`) figée à sa valeur du profil 11 : si la cible
  revient, l'attribut n'agit que par le contexte « placement sur une ligne de passe ».
Usage (racine) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L53b1-mutations.py <instants.pkl>"""
import os
import pickle
import sys
from collections import defaultdict

sys.path.insert(0, os.getcwd())
from v2engine import bloc, flux  # noqa: E402
from tests import test_attribut_99_contre_11 as T  # noqa: E402


def _player():
    f = sys._getframe(2)
    while f is not None:
        fn = f.f_code.co_filename.replace("\\", "/")
        if "/v2engine/" in fn:
            for var in ("player", "candidate", "defender", "far", "p"):
                v = f.f_locals.get(var)
                if hasattr(v, "name") and hasattr(v, "poste"):
                    return v.name
        f = f.f_back
    return None


class PinnedPlacement:
    """Flux placement servi par joueur : mode « record » (garde les valeurs par joueur), mode « serve » (les rend)."""

    def __init__(self):
        self.mode, self.values, self.cursor = None, defaultdict(list), defaultdict(int)
        self.original = type(flux.PLACEMENT).random.__get__(flux.PLACEMENT)
        flux.PLACEMENT.random = self.random

    def random(self):
        who = _player()
        if self.mode == "serve" and self.cursor[who] < len(self.values[who]):
            v = self.values[who][self.cursor[who]]
            self.cursor[who] += 1
            self.original()  # consomme quand même le flux, comme le moteur
            return v
        v = self.original()
        if self.mode == "record":
            self.values[who].append(v)
        return v

    def start(self, mode):
        self.mode = mode
        if mode == "record":
            self.values.clear()
        self.cursor.clear()


def target(blob, name, attribute, high):
    it = T.replay(blob, name, ((attribute, T._value(attribute, high)),))
    return round(it.target.x, 3), round(it.target.y, 3), it.action


def pinned_flux(blobs, index, name, attribute, pin):
    pin.start("record")
    low = target(blobs[index], name, attribute, False)
    pin.start(None)
    high = target(blobs[index], name, attribute, True)
    pin.start("serve")
    served = target(blobs[index], name, attribute, True)
    pin.start(None)
    verdict = "revient au profil 11 : effet par le seul décalage du flux" if served == low else \
        "ne revient pas : effet propre"
    print(f"  {index} {name} {attribute} : 11 {low} ; 99 {high} ; 99 flux servi par joueur {served} -> {verdict}")


def pinned_lane(blobs, index, name, attribute):
    original = bloc.lane_read_probability
    seen = {}

    def recording(player):
        p = original(player)
        if player.name == name:
            seen["p"] = p
        return p
    bloc.lane_read_probability = recording
    low = target(blobs[index], name, attribute, False)
    frozen = seen["p"]
    bloc.lane_read_probability = original
    high = target(blobs[index], name, attribute, True)
    bloc.lane_read_probability = lambda player: frozen if player.name == name else original(player)
    served = target(blobs[index], name, attribute, True)
    bloc.lane_read_probability = original
    verdict = "revient au profil 11 : effet par le seul contexte" if served == low else "ne revient pas"
    print(f"  {index} {name} {attribute} : 11 {low} ; 99 {high} ; 99 chance de lecture figée ({frozen:.3f}) {served} "
          f"-> {verdict}")


def main():
    blobs = pickle.load(open(sys.argv[1], "rb"))
    pin = PinnedPlacement()
    print("Flux placement servi par joueur :")
    for index, name, attribute in ((110, "Takumi Minamino", "Acceleration"), (110, "Takumi Minamino", "Positioning"),
                                   (110, "Mathys Detourbet", "Acceleration"), (110, "Mathys Detourbet", "Pace"),
                                   (110, "Mathys Detourbet", "Teamwork"), (479, "Fredrik Oppegård", "Anticipation"),
                                   (479, "Fredrik Oppegård", "Positioning")):
        pinned_flux(blobs, index, name, attribute, pin)
    flux.PLACEMENT.random = pin.original
    print("Chance de lecture de la ligne de passe figée :")
    for attribute in ("Anticipation", "Positioning"):
        pinned_lane(blobs, 479, "Fredrik Oppegård", attribute)


main()
