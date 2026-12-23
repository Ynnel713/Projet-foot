"""L93b : repère réel des interceptions, StatsBomb (données ouvertes, Ligue 1 2015/16), 60 premiers matchs par identifiant.

`--sensibilite` : lectures après coup et raccord des comptes (`L93b-statsbomb-sensibilite.log`).
`--telecharge` : fichiers vers data/externe/statsbomb (hors git), 8 téléchargements à la fois. Sans option : mesure.
Règle : voir le ticket L93b (« Règle de lecture StatsBomb »), écrite avant le téléchargement des événements."""
import json
import random
import sys
import urllib.request
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

ROOT = Path("data/externe/statsbomb")
URL = "https://raw.githubusercontent.com/statsbomb/open-data/master/data/"
N = 60
SKIP = {"Pressure", "Ball Receipt*", "Duel", "Foul Committed", "Foul Won", "Camera On", "Camera off", "Injury Stoppage",
        "Tactical Shift", "Substitution", "Player Off", "Player On", "Bad Behaviour", "Referee Ball-Drop", "Error",
        "Dribbled Past", "50/50", "Shield", "Offside"}


def get(rel):
    target = ROOT / rel
    if not target.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(URL + rel, timeout=60) as r:
            data = r.read()
        json.loads(data)
        target.write_bytes(data)
    return target


def ids():
    ms = json.loads(get("matches/7/27.json").read_text(encoding="utf-8"))
    return sorted(m["match_id"] for m in ms)[:N]


def one(mid):
    ev = json.loads((ROOT / f"events/{mid}.json").read_text(encoding="utf-8"))
    ev.sort(key=lambda e: e["index"])
    out = []
    for i, e in enumerate(ev):
        if e["type"]["name"] != "Pass" or "type" in e["pass"] or e["pass"]["height"]["name"] != "Ground Pass":
            continue
        nxt = [x for x in ev[i + 1:i + 16] if x["type"]["name"] not in SKIP and x["period"] == e["period"]]
        if not nxt or nxt[0]["team"]["id"] == e["team"]["id"]:
            continue
        a, b = nxt[0], (nxt[1] if len(nxt) > 1 else None)
        t = a["type"]["name"]
        if a.get("position", {}).get("name") == "Goalkeeper":
            continue
        meme = b is not None and b.get("player", {}).get("id") == a.get("player", {}).get("id")
        rate_apres = meme and b["type"]["name"] == "Miscontrol"
        if t == "Interception":
            o = a.get("interception", {}).get("outcome", {}).get("name", "?")
            fam, ok = "interception", (o == "Won" or (o.startswith("Success") and meme)) and not rate_apres
        elif t == "Block":
            o, fam, ok = "", "contre", False
        elif t == "Ball Recovery":
            o = "ratée" if a.get("ball_recovery", {}).get("recovery_failure") else "réussie"
            fam, ok = "récupération", o == "réussie" and not rate_apres
        else:
            o, fam, ok = t, "autre geste", None
        out.append([mid, fam, o, ok, meme])
    return out


def direct(mid):
    """Passes au sol du jeu courant, puis premiers gestes adverses « Pass » par type, et contres à moins de 3 m."""
    ev = json.loads((ROOT / f"events/{mid}.json").read_text(encoding="utf-8"))
    ev.sort(key=lambda e: e["index"])
    c = Counter()
    for i, e in enumerate(ev):
        if e["type"]["name"] != "Pass" or "type" in e["pass"] or e["pass"]["height"]["name"] != "Ground Pass":
            continue
        c["passes"] += 1
        nxt = [x for x in ev[i + 1:i + 16] if x["type"]["name"] not in SKIP and x["period"] == e["period"]]
        if not nxt or nxt[0]["team"]["id"] == e["team"]["id"] or nxt[0].get("position", {}).get("name") == "Goalkeeper":
            continue
        a = nxt[0]
        if a["type"]["name"] == "Pass":
            if a["pass"].get("type", {}).get("name") in ("Recovery", "Interception"):
                c["rejoué raté" if "outcome" in a["pass"] else "rejoué réussi"] += 1
            else:
                c["remise en jeu"] += 1  # touche, coup franc, corner : le ballon était sorti ou arrêté
        elif a["type"]["name"] == "Block":
            dx, dy = 120 - a["location"][0] - e["location"][0], 80 - a["location"][1] - e["location"][1]
            c["contre < 3 m"] += (dx * dx + dy * dy) ** 0.5 * 0.9 < 3
    return c


def sensibilite():
    ms = ids()
    rows, c = [x for m in ms for x in one(m)], Counter()
    for m in ms:
        c.update(direct(m))
    ok, n = sum(x[3] is True for x in rows), sum(x[3] is not None for x in rows)
    bl, clr = sum(x[1] == "contre" for x in rows), sum(x[2] == "Clearance" for x in rows)
    good, bad = c["rejoué réussi"], c["rejoué raté"]
    total = n + good + bad + clr
    print("Lectures après coup (sans valeur de verdict), 60 matchs")
    print(f"rejoués en une touche (Recovery, Interception) : réussis {good}, ratés {bad} ; contres {bl}, dont à moins de "
          f"3 m du passeur {c['contre < 3 m']} ; dégagements directs {clr}")
    print(f"T_tout déclaré {ok / n:.3f} ; avec les rejoués {(ok + good) / (n + good + bad):.3f} ; et sans les contres "
          f"{(ok + good) / (n + good + bad - bl):.3f}")
    print(f"raccord : {len(rows)} premiers gestes adverses = {n} comptés + {good + bad} rejoués + {clr} dégagements + "
          f"{c['remise en jeu']} remises en jeu + {len(rows) - total - c['remise en jeu']} divers (fin de période, autres)")
    print(f"contacts adverses réels : {total / len(ms):.1f} par match, pour {c['passes'] / len(ms):.1f} passes au sol du jeu "
          f"courant : {total / c['passes']:.3f} ; ratés selon T_tout {(n - ok) / len(ms):.1f} par match")


def main():
    if "--sensibilite" in sys.argv:
        sensibilite()
        return
    if "--telecharge" in sys.argv:
        with ThreadPoolExecutor(8) as pool:
            files = list(pool.map(get, [f"events/{m}.json" for m in ids()]))
        print(len(files), "matchs,", round(sum(f.stat().st_size for f in files) / 1e6), "Mo")
        return
    ms = ids()
    with ProcessPoolExecutor(2) as pool:
        rows = [x for r in pool.map(one, ms) for x in r]
    print("matchs", len(ms), "| premiers contacts adverses", len(rows))
    for (f, o, ok, meme), n in Counter((x[1], x[2], x[3], x[4]) for x in rows).most_common():
        print(f"  {f:13} {o:18} propre={ok} même joueur ensuite={meme} : {n}")
    sets = {"T_tout (décisif)": ("interception", "contre", "récupération"), "T interceptions + contres": ("interception", "contre"),
            "T interceptions seules": ("interception",)}
    for name, fams in sets.items():
        by = {m: [x[3] for x in rows if x[0] == m and x[1] in fams] for m in ms}
        rng, v = random.Random(20261223), []
        for _ in range(2000):
            pk = [by[ms[rng.randrange(len(ms))]] for _ in ms]
            v.append(sum(map(sum, pk)) / sum(map(len, pk)))
        v.sort()
        n = sum(map(len, by.values()))
        print(f"{name:28} n={n} ({n / len(ms):.1f} par match) {sum(map(sum, by.values())) / n:.3f} [{v[50]:.3f} ; {v[1949]:.3f}]")


if __name__ == "__main__":
    main()
