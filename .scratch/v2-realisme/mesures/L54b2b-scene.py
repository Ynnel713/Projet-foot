r"""D-84 (b), validation (i) : demi-tours de Denis Zakaria, match 0, moteur a8f0f345, 9:20-9:55 (scène du L131). Le match de 90 min est arrêté à 10 min.
Usage, à la racine de la copie de travail de a8f0f345 : C:\simulafoot\.venv\Scripts\python.exe C:\simulafoot\.scratch\v2-realisme\mesures\L54b2b-scene.py"""
import importlib.util
import os
import sys

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src")]
spec = importlib.util.spec_from_file_location("suivi_lateral", os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../scripts/suivi_lateral.py"))
sl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sl)
KNOWN = (565.0, 568.5, 571.6, 574.5, 584.0, 587.5, 589.5, 592.0)  # datés sur la trajectoire (extrêmes de x cités au L131)


class Stop(Exception):
    pass


class Observer(sl.Observer):
    def __call__(self, now_s, *args):
        box.append(self)
        super().__call__(now_s, *args)
        if now_s >= 600.0:
            raise Stop


box: list = []
sl.Observer = Observer
try:
    sl.play(0, 90.0, "Zakaria")
except Stop:
    pass
probe = box[-1]
probe.turns()
sys.stdout.reconfigure(encoding="utf-8")
print("moteur :", os.getcwd(), "; trajet (x, une fois par seconde) :", [p[1] for p in probe.path if 560.0 <= p[0] <= 595.05][::10])
for name, tracker in probe.trackers.items():
    found = [c[0] for c in tracker.cases if "Zakaria" in c[1] and 560.0 <= c[0] <= 595.0]
    hits = [k for k in KNOWN if any(abs(k - f) <= 1.0 for f in found)]
    extra = [f for f in found if all(abs(k - f) > 1.0 for k in KNOWN)]
    print(f"{name} : relevés {found} ; retrouvés {len(hits)} sur {len(KNOWN)} (6 exigés), en trop {len(extra)} (2 au plus) : {'TENU' if len(hits) >= 6 and len(extra) <= 2 else 'MANQUÉ'}")
