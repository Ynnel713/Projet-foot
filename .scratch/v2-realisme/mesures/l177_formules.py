"""L177 (DEC-150), point 2 et cibles calculables sans match (avis de Fred, niveau 1) : moteur inchangé, lecture seule.

1. Decisions, seule formule convexe au-dessus de 75 (`decision._ERROR_POINTS`) : table de faisabilité refaite dans
   l'espace de l'effet (part de la meilleure valeur perdue par l'erreur de jugement) : E(T(n)) contre E(n), garde du haut
   |E(T(95)) - E(T(80))| >= 0,95 |E(95) - E(80)| ; variante avec garde du bas |E(T(65)) - E(T(1))| >= 0,95 |E(65) - E(1)|.
2. Anticipation : délai de réaction (`anticipation.reaction_delay_s`) à 65 et 80.
3. Pace : vitesse moyenne sur 30 m départ arrêté (`movement.max_speed_mps`, `accel_tau_s`, `distance_covered_m`),
   Acceleration tenue à 65 (médiane de la base), à Pace 65 et 80.
Lancement : .venv\\Scripts\\python.exe .scratch\\v2-realisme\\mesures\\l177_formules.py
"""
import json
import sys

sys.path.insert(0, ".")
from v2engine import anticipation, decision, movement  # noqa: E402
sys.path.insert(0, ".scratch/v2-realisme/mesures")
from l177_percentiles import transform  # noqa: E402

P = json.load(open(".scratch/v2-realisme/mesures/L177-percentiles.json", encoding="utf-8"))["attributs"]


def lin(n, pts):
    n = min(max(n, pts[0][0]), pts[-1][0])
    for (n0, v0), (n1, v1) in zip(pts, pts[1:]):
        if n <= n1:
            return v0 + (n - n0) / (n1 - n0) * (v1 - v0)
    return pts[-1][1]


def E(n):
    return lin(n, decision._ERROR_POINTS)


print("== Decisions : erreur de jugement E(n) =", decision._ERROR_POINTS)
for n in (20, 50, 65, 75, 80, 95, 99):
    print(f"   E({n}) = {E(n):.4f}")
pr = P["Decisions"]["percentiles"]
p65, p80, p95 = pr["65"], pr["80"], pr["95"]
# T(n) donne une note transformée ; l'effet E s'applique à la note transformée
cur_g, cur_h, cur_b = abs(E(80) - E(65)), abs(E(95) - E(80)), abs(E(65) - E(1))
print(f"   droite actuelle : 65->80 {cur_g:.4f} ; 80->95 {cur_h:.4f} ; 1->65 {cur_b:.4f}")
KS = [0.05 * i for i in range(1, 1201)]
for label, c in (("0,5", 0.5), ("p(72,5)", pr["72.5"])):
    best, best_b = None, None
    for k in KS:
        t65, t80, t95 = transform(p65, k, c), transform(p80, k, c), transform(p95, k, c)
        g, h, b = abs(E(t80) - E(t65)), abs(E(t95) - E(t80)), abs(E(t65) - E(1))
        if h >= 0.95 * cur_h:
            if best is None or g > best[1]:
                best = (k, g, h, b, t65, t80)
            if b >= 0.95 * cur_b and (best_b is None or g > best_b[1]):
                best_b = (k, g, h, b, t65, t80)
    for name, r in (("garde du haut seule", best), ("gardes du haut et du bas", best_b)):
        if r is None:
            print(f"   c = {label}, {name} : aucune courbe admissible")
        else:
            print(f"   c = {label}, {name} : k {r[0]:.2f} ; 65->80 {r[1]:.4f} ({r[1] / cur_g - 1:+.0%}) ; 80->95 {r[2]:.4f} ; "
                  f"1->65 {r[3]:.4f} ; T(65) {r[4]:.1f}, T(80) {r[5]:.1f}")

print("== Anticipation : délai de réaction (s)")


for n in (50, 65, 80, 95):
    low, high = anticipation._REACTION_S[2], anticipation._REACTION_S[3]  # même calcul que `reaction_delay_s`
    print(f"   {n} : {low + high - anticipation._curve(n, anticipation._REACTION_S):.3f}")

print("== Pace : vitesse moyenne sur 30 m, départ arrêté, Acceleration 65")
tau = movement.accel_tau_s(65)
for n in (50, 65, 80, 95):
    vmax = movement.max_speed_mps(n)
    lo, hi = 0.0, 20.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if movement.distance_covered_m(0.0, vmax, tau, mid) < 30.0:
            lo = mid
        else:
            hi = mid
    print(f"   {n} : vitesse de pointe {vmax:.2f} m/s ; 30 m en {hi:.3f} s ; vitesse moyenne {30 / hi:.3f} m/s")
