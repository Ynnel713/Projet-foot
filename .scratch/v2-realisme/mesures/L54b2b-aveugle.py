r"""D-84 (b), validation (ii) : 20 demi-tours relevés et 20 moments non retenus, mêlés, dessinés sans étiquette. La clé est écrite à part.
Usage (racine) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L54b2b-aveugle.py planche.png cle.json"""
import json
import os
import random
import sys

sys.path[:0] = [os.getcwd()]
from PIL import Image, ImageDraw  # noqa: E402

from scripts import suivi_lateral as sl  # noqa: E402

paths: dict = {}


class Observer(sl.Observer):
    def __call__(self, now_s, players, ball, scoring_team):
        if self not in box:
            box.append(self)
        for p in players:
            if p.poste != "GK":
                paths.setdefault((len(box), p.name), {})[round(now_s, 1)] = (p.position.x, p.position.y)
        super().__call__(now_s, players, ball, scoring_team)


box: list = []
sl.Observer = Observer
cases, others = [], []
for seed in (100, 101, 102):
    sl.play(seed, 12.0)
    k, tracker = len(box), box[-1].trackers[sl.SMOOTH]
    turns = [(k, c[1], round(c[0], 1)) for c in tracker.cases]
    cases += turns
    rng = random.Random(seed)
    for _ in range(400):  # moments du même genre (au moins 1 m avant et après), loin de tout demi-tour relevé
        name = rng.choice([n for i, n in paths if i == k])
        t, path = round(rng.uniform(5.0, 700.0), 1), paths[(k, name)]
        points = [path.get(round(t + d, 1)) for d in (-2.0, -1.0, 0.0, 1.0, 2.0)]
        if None in points or min(abs(t - c[2]) for c in turns if c[1] == name) < 3.0 if any(c[1] == name for c in turns) else None in points:
            continue
        if all(1.0 <= sl.math.dist(a, b) <= 9.0 for a, b in zip(points, points[1:])):
            others.append((k, name, t))
rng = random.Random(54)
picked = [(c, True) for c in rng.sample(cases, 20)] + [(c, False) for c in rng.sample(others, 20)]
rng.shuffle(picked)
CELL, SCALE = 220, 13  # pixels, pixels par mètre
sheet = Image.new("RGB", (8 * CELL, 5 * CELL), "white")
draw = ImageDraw.Draw(sheet)
for n, ((k, name, t), _) in enumerate(picked):
    ox, oy = n % 8 * CELL, n // 8 * CELL
    steps = [round(t - 2.0 + 0.1 * i, 1) for i in range(41)]
    pts = [paths[(k, name)][s] for s in steps if s in paths[(k, name)]]
    cx, cy = (sum((min(v), max(v))) / 2.0 for v in zip(*pts))
    xy = [(ox + CELL / 2 + (x - cx) * SCALE, oy + CELL / 2 + (y - cy) * SCALE) for x, y in pts]
    draw.rectangle((ox, oy, ox + CELL - 1, oy + CELL - 1), outline="grey")
    draw.text((ox + 5, oy + 4), str(n + 1), fill="black")
    draw.line((ox + CELL - 5 * SCALE - 8, oy + CELL - 8, ox + CELL - 8, oy + CELL - 8), fill="grey", width=2)  # 5 m
    for i, (a, b) in enumerate(zip(xy, xy[1:])):
        shade = i / 40.0
        draw.line((*a, *b), fill=(int(255 * shade), 0, int(255 * (1 - shade))), width=3)
    for i in range(0, len(xy), 5):  # une image affichée toutes les 0,5 s
        x, y = xy[i]
        draw.ellipse((x - 3, y - 3, x + 3, y + 3), fill="black")
sheet.save(sys.argv[1])
json.dump([hit for _, hit in picked], open(sys.argv[2], "w", encoding="utf-8"))
print(len(cases), "demi-tours,", len(others), "moments non retenus ; planche écrite")
