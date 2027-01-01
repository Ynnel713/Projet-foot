"""Comment un porteur se retrouve serré, et comment il perd le ballon (`format-court/1.04`). Mêmes règles pour le moteur et le réel, sur les images de `serre.py`.
python serre_voies.py jouer DEBUT N DOSSIER [réglages de serre.py] | reel DOSSIER | lire DOSSIER [DOSSIER…]
Prise de balle par classe de distance du plus proche adversaire à la première image (0-2, 2-4, 4-7, 7 m et plus) : part devenue serrée (2 m) ensuite, part perdue en 5 s
et par quelle voie : « lui-même » (l'adversaire suivant prend le ballon à 4 m ou moins de sa dernière place), « sa passe » (plus loin, aucun partenaire entre-temps), « ensuite » (un
partenaire l'a touché), « arrêt » (remise adverse). Temps de garde et distance du plus proche adversaire au lâcher."""
import glob, json, math, os, statistics as st, sys
from collections import Counter
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.getcwd(), os.path.join(os.getcwd(), "src")]
import serre
def classe(d): return "0-2 m" if d <= 2 else "2-4 m" if d <= 4 else "4-7 m" if d <= 7 else "7 m +"
CLASSES = ("0-2 m", "2-4 m", "4-7 m", "7 m +")
def voies(L, tirs=()):
    R = Counter(); L = list(L); i = 0
    while i < len(L):
        t, e, h, p, d, mort, _ = L[i]
        if mort or h is None or not d or (i and not L[i - 1][5] and L[i - 1][2] == h): i += 1; continue
        z = serre.zone(*p); k = f"{z} | {classe(d[0])}"; R[k + " | prises"] += 1; j = i; proche = d[0]; fin = i
        while j < len(L) and not L[j][5] and L[j][2] in (h, None) and L[j][0] - L[fin][0] < 1.0:
            if L[j][2] == h and L[j][4]: fin = j; proche = min(proche, L[j][4][0])
            j += 1
        R[k + " | serré"] += proche <= 2; R[k + " | garde (s)"] += L[fin][0] - t + serre.PAS_S; R[k + " | au lâcher (m)"] += min(15, L[fin][4][0]); a = L[fin][3]; R[k + " | avance (m)"] += a[0] - p[0]
        tir = min((u - t for u, f in tirs if f == e and 0 <= u - t <= 5), default=math.inf); voie, touche = None, False
        for u, f, g, q, _, m, r in L[fin + 1:]:
            if u - t > 5 or u - t >= tir: break
            if m: voie = "arrêt" if r is not None and r != e else None; break
            if g is None: continue
            if f == e: touche = touche or g != h; continue
            voie = "ensuite" if touche else "lui-même" if math.dist((105 - q[0], 68 - q[1]), a) <= 4 else "sa passe"; break
        if tir < math.inf and voie is None: R[k + " | tir"] += 1
        R[k + f" | {voie or 'gardé'}"] += 1; i = max(i + 1, fin + 1)
    return dict(R)
def brancher():
    """Le relevé de `serre.py` passe ses images à `voies` au lieu de `lire_images`."""
    serre.lire_images = voies
def un(a): brancher(); return serre.un(a)
def reel(m): brancher(); return serre.reel(m)
def lire(dossiers):
    for d in dossiers:
        R = [r for f in sorted(glob.glob(os.path.join(d, "**", "voies-*.json"), recursive=True)) for r in json.load(open(f, encoding="utf-8"))]; T = sum((Counter(r["serre"]) for r in R), Counter()); print(f"\n== {os.path.basename(d.rstrip('/'))} : {len(R)} matchs")
        if "buts" in R[0]:
            ic = lambda v: f"{st.fmean(v):.2f}" + (f" ± {1.96 * st.stdev(v) / len(v) ** .5:.2f}" if len(v) > 1 else ""); X = {q: [r[q] for r in R] for q in ("buts", "tirs", "fautes", "pertes")} | {"tacles tentés": [r["tacles"].get("tentés", 0) for r in R], "pris ou contrés au tacle": [sum(v for k, v in r["evenements"].items() if k in ("perte tacle", "tacle contré debout", "tacle contré glissé")) for r in R]}
            print("  " + " ; ".join(f"{q} {ic(v)}" for q, v in X.items()))
        if "orientation" in R[0]:
            O = sum((Counter(r["orientation"]) for r in R), Counter()); print("  reçu à 2-4 m d'un adversaire :", " ; ".join(f"{q} {O[q] / len(R):.1f} par match, garde {O[q + ' s'] / O[q]:.1f} s, pris {O[q + ' pris'] / O[q]:.0%}" for q in ("de première", "orienté", "non orienté") if O[q]))
        for z in (*serre.ZONES, "partout"):
            S = lambda k, c: sum(T.get(f"{y} | {k} | {c}", 0) for y in (serre.ZONES if z == "partout" else (z,))); tout = sum(S(k, "prises") for k in CLASSES)
            for k in CLASSES:
                n = S(k, "prises") or 1
                print(f"  {z:14} {k:6} {n / tout:4.0%} des prises ; serré ensuite {S(k, 'serré') / n:4.0%} ; garde {S(k, 'garde (s)') / n:.1f} s, avance {S(k, 'avance (m)') / n:+.1f} m, adversaire au lâcher {S(k, 'au lâcher (m)') / n:.1f} m ; perdu {sum(S(k, v) for v in ('lui-même', 'sa passe', 'ensuite', 'arrêt')) / n:5.1%} = lui-même {S(k, 'lui-même') / n:.1%} + sa passe {S(k, 'sa passe') / n:.1%} + ensuite {S(k, 'ensuite') / n:.1%} + arrêt {S(k, 'arrêt') / n:.1%}")
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    quoi, *a = sys.argv[1:]
    if quoi == "lire": lire(a)
    else:
        F = [(k, *a[3:]) for k in range(int(a[0]), int(a[0]) + int(a[1]))] if quoi == "jouer" else sorted(os.path.basename(os.path.dirname(f)) for f in glob.glob("data/externe/skillcorner/*/*_match.json"))
        with ProcessPoolExecutor(4, max_tasks_per_child=1) as ex: rs = list(ex.map(un if quoi == "jouer" else reel, F))
        d = a[2] if quoi == "jouer" else a[0]; os.makedirs(d, exist_ok=True); json.dump(rs, open(os.path.join(d, f"voies-{a[0] if quoi == 'jouer' else 'reel'}.json"), "w", encoding="utf-8"), ensure_ascii=False)
