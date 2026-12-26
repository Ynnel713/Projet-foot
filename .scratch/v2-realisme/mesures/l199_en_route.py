"""`L199` : coupes à plus de 1 m du départ rapportées aux passes encore en jeu à 1 m (DEC-294, condition qui rouvrirait la règle bornée).
Seuil écrit avant la lecture : hausse établie d'au moins 20 par match, à nombre de passes en jeu égal. Lancer : l199_en_route.py AVANT.json APRES.json"""
import json
import random
import sys

a, b = (json.load(open(path, encoding="utf-8")) for path in sys.argv[1:3])
assert [m["match"] for m in a] == [m["match"] for m in b]


def parts(m):
    near = sum(c < 1.0 for c in m["coupes"])
    return len(m["coupes"]) - near, m["passes au sol"] - near


def read(pick):
    (x, u), (y, v) = ([sum(parts(g[i])[k] for i in pick) for k in (0, 1)] for g in (a, b))
    return 100.0 * x / u, 100.0 * y / v, (y / v - x / u) * u / len(pick)


rng, n = random.Random(199), len(a)
before, after, gain = read(range(n))
draws = sorted(read(rng.choices(range(n), k=n))[2] for _ in range(2000))
print(f"{n} matchs ; coupées à plus de 1 m, sur les passes encore en jeu à 1 m : {before:.2f} % -> {after:.2f} %")
print(f"à nombre de passes égal : {gain:+.1f} par match [{draws[50]:+.1f} ; {draws[1949]:+.1f}] ; seuil + 20 : {'ATTEINT' if draws[50] >= 20.0 else 'NON ATTEINT'}")
