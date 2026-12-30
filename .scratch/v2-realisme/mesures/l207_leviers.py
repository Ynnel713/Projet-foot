"""Leviers du `L207` (essais exploratoires, jamais une règle proposée) : comment la dernière ligne lit la distance du défenseur le plus proche du porteur,
changée dans le seul processus de mesure, par remplacement dans le texte de `bloc.Bloc.update` (les seuils eux-mêmes ne bougent pas : d'autres modules lisent
`bloc.FREE_M`).
  aucun         moteur tel quel : ligne au plus haut jusqu'à 3 m, au plus bas à 9 m ; couverture de la profondeur au-delà de 3 m
  rampe         ligne continue du contact (0 m) à 9 m ; couverture inchangée
  rampe_couvre  la même, et la couverture dès que le porteur n'est pas au contact
  cote          le premier défenseur qui garde ses distances se place entre le porteur et son but (il ferme toujours la passe, d'un arc de `SHADOW_M` au plus)
  derriere      il ne garde ses distances que s'il est déjà côté but ; sinon il vient à sa distance d'arrêt
  bas           borne : la ligne lit toujours un porteur libre (dit seulement ce que la hauteur peut apporter au plus)

`cote` et `derriere` demandent le moteur du `L206` (`0232d07`) ou le correctif archivé `L207-correctif-retire.patch`.

  python l207_leviers.py LEVIER jouer|reunir ...        (suite : arguments de `l106_releves.py`)"""
import inspect
import os
import runpy
import sys
import textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src")]
RAMPE = ("(gap - PRESSED_M) / (FREE_M - PRESSED_M)", "gap / FREE_M")
LEVIERS = {"aucun": [], "rampe": [RAMPE], "rampe_couvre": [RAMPE, ("gap > PRESSED_M and space", "gap > 0.0 and space")],
           "bas": [("free = min(max(", "free = 1.0 or min(max(")]}


def presseur(nom):
    """Remplace `defense.press_point`, sans changer un porteur que le presseur vient chercher au plus près (marge nulle)."""
    from v2engine import defense as d
    vrai = d.press_point

    def point(presser, holder, receiver, aim=None, margin_m=0.0):
        goal = d.own_goal(presser.team)
        way, approach = goal - holder.position, presser.position - holder.position
        inside = approach.x * way.x + approach.y * way.y > 0.0
        if nom == "derriere" and not inside:
            return vrai(presser, holder, receiver, aim=aim)
        if nom == "cote" and margin_m > 0.0 and way.length() > 1.0:
            held = d.replace(presser, position=holder.position + way.normalized() * max(approach.length(), 0.1))
            return vrai(held, holder, receiver, aim=aim, margin_m=margin_m)
        return vrai(presser, holder, receiver, aim=aim, margin_m=margin_m)
    d.press_point = point


def poser(nom):
    if nom in ("cote", "derriere"):
        return presseur(nom)
    from v2engine import bloc
    text = textwrap.dedent(inspect.getsource(bloc.Bloc.update))
    for old, new in LEVIERS[nom]:
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    if LEVIERS[nom]:
        exec("from __future__ import annotations\n" + text, bloc.__dict__, space := {})
        bloc.Bloc.update = space["update"]


if __name__ == "__main__" or os.environ.get("L207_LEVIER"):
    os.environ.setdefault("L207_LEVIER", sys.argv[1] if len(sys.argv) > 1 else "aucun")  # gardé pour les processus fils
    poser(os.environ["L207_LEVIER"])
if __name__ == "__main__":
    del sys.argv[1]
    sys.argv[0] = os.path.join(HERE, "l106_releves.py")
    runpy.run_path(sys.argv[0], run_name="__main__")
