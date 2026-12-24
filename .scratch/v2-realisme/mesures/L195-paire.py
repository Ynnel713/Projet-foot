r"""`v2-realisme/L195` : cas Anticipation + Teamwork sur la cible de « se replacer » signalé par le test « attribut 99
contre 11 » (graines 0 à 3, instant 41, Mohammed Salisu). Quel mécanisme porte chaque attribut ? Rejeu d'un pas, aucune série.
Usage (racine) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L195-paire.py"""
import os
import pickle
import sys

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src"), os.path.join(os.getcwd(), "tests")]
import tests.test_attribut_99_contre_11 as t  # noqa: E402
from v2engine import bloc  # noqa: E402

I, NAME = 41, "Mohammed Salisu"
blob = t.instants()[I]
scene = pickle.loads(blob)[0]
p = scene.get(NAME)
print("instant", I, NAME, p.poste, "position", p.position, "ballon", scene.ball.position, "porteur", scene.ball.holder,
      "receveur", scene.ball.receiver)
kept = []
update = bloc.Bloc.update


def keep(self, *a, **k):
    kept[:] = [self]
    return update(self, *a, **k)


bloc.Bloc.update = keep


def grid(label):
    print(label)
    for a in (t.LOW, t.HIGH):
        for w in (t.LOW, t.HIGH):
            i = t.replay(blob, NAME, (("Anticipation", a), ("Teamwork", w)))
            print(f"  Anticipation {a} Teamwork {w} : {i.action} cible ({i.target.x:.3f}, {i.target.y:.3f}) ; ligne lue",
                  kept[0].lanes.get(NAME), "; profondeur", getattr(kept[0], "depth_cover", None))


grid("moteur")
lane = bloc.lane_read_probability
bloc.lane_read_probability = lambda q: 0.0
grid("lecture de la ligne de passe coupée")
bloc.lane_read_probability = lane
if hasattr(bloc, "depth_read_probability"):
    depth = bloc.depth_read_probability
    bloc.depth_read_probability = lambda q: 0.0
    grid("lecture de la profondeur coupée")
    bloc.depth_read_probability = depth
lag = bloc.line_lag_s
bloc.line_lag_s = lambda *a, **k: 0.0
grid("retard de Teamwork coupé")
bloc.line_lag_s = lag
