"""Réel (StatsBomb, Ligue 1 2015/16) : ballon reçu avant un tir de la tête (passe clé) : longueur, durée, vitesse horizontale moyenne ;
issue du tir selon cette vitesse. Description, après l'arrêt de la scène du L56a (28/12/2026) ; aucun critère."""
import glob
import json
import math

rows, n = [], 0
for path in sorted(glob.glob("data/externe/statsbomb/events/**/*.json", recursive=True)):
    with open(path, encoding="utf-8") as f:
        events = json.load(f)
    n += 1
    by = {e["id"]: e for e in events}
    for e in events:
        if e["type"]["name"] == "Shot" and e["shot"]["body_part"]["name"] == "Head" and e["shot"].get("key_pass_id") in by:
            p = by[e["shot"]["key_pass_id"]]
            (x, y), (X, Y) = p["location"][:2], p["pass"]["end_location"][:2]
            if p.get("duration"):
                d = math.hypot((X - x) * 105 / 120, (Y - y) * 68 / 80)
                rows.append((d / p["duration"], d, p["duration"], p["pass"]["height"]["name"], bool(p["pass"].get("cross")),
                             p["pass"].get("type", {}).get("name", "jeu"), e["shot"]["outcome"]["name"]))


def q(values):
    v = sorted(values)
    return [round(v[int(len(v) * k)], 1) for k in (0.1, 0.25, 0.5, 0.75, 0.9)]


print(n, "matchs ;", len(rows), "tirs de la tête avec passe clé ; déciles 10, 25, 50, 75, 90")
for name, keep in (("toutes", lambda r: True), ("en l'air", lambda r: r[3] == "High Pass"), ("centres en jeu", lambda r: r[4] and r[5] == "jeu"),
                   ("corners", lambda r: r[5] == "Corner"), ("coups francs", lambda r: r[5] == "Free Kick")):
    k = [r for r in rows if keep(r)]
    print(f"{name:16s} {len(k):5d} : vitesse moyenne {q(r[0] for r in k)} m/s, longueur {q(r[1] for r in k)} m, durée {q(r[2] for r in k)} s")
v = sorted(rows)
for k in range(4):
    part = v[k * len(v) // 4:(k + 1) * len(v) // 4]
    print(f"quart {k + 1} ({part[0][0]:.1f} à {part[-1][0]:.1f} m/s) : buts {sum(r[6] == 'Goal' for r in part) / len(part):.1%}, "
          f"cadrés {sum(r[6] in ('Goal', 'Saved', 'Saved to Post') for r in part) / len(part):.1%}")
