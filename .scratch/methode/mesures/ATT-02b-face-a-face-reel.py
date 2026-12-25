"""Face-à-face : la règle du moteur (`shooting.one_on_one`) appliquée aux vrais tirs, défenseurs lus sur l'image StatsBomb du
tir. Lecture seule ; penaltys et coups francs directs exclus. Usage : python -m ... <archive ou dossier d'événements>"""
import glob, json, math, sys, zipfile
sys.path.insert(0, "C:/simulafoot")
from tests.scenes import player
from v2engine import shooting
from v2engine.geometry import Vec2
SRC = sys.argv[1]
SEASON = "2015/2016"
def matches():
    if SRC.endswith(".zip"):
        z = zipfile.ZipFile(SRC); R = "open-data-master/data/"; J = lambda p: json.loads(z.read(R + p))
        for c in J("competitions.json"):
            if c["season_name"] == SEASON and c["competition_name"] in ("Ligue 1", "Premier League", "La Liga", "Serie A"):
                for m in J(f"matches/{c['competition_id']}/{c['season_id']}.json"):
                    yield c["competition_name"], J(f"events/{m['match_id']}.json")
    else:
        for p in sorted(glob.glob(SRC + "/*.json")):
            yield "dossier", json.load(open(p, encoding="utf-8"))
XY = lambda p: (p[0] * 105 / 120, p[1] * 68 / 80)
tot = {}
for name, events in matches():
    c = tot.setdefault(name, dict.fromkeys(("matchs", "tirs", "cadrés", "étiquette", "étiquette cadrés", "règle", "règle cadrés", "les deux", "sans image"), 0))
    c["matchs"] += 1
    for e in events:
        if e["type"]["name"] != "Shot" or e["period"] > 2 or e["shot"]["type"]["name"] in ("Penalty", "Free Kick"):
            continue
        s = e["shot"]; x, y = XY(e["location"]); on = s["outcome"]["name"] in ("Goal", "Saved")
        c["tirs"] += 1; c["cadrés"] += on
        tag = bool(s.get("one_on_one")); c["étiquette"] += tag; c["étiquette cadrés"] += tag and on
        if "freeze_frame" not in s:
            c["sans image"] += 1; continue
        men = [player(f"d{k}", "away", *XY(f["location"]), poste="GK" if f["position"]["name"] == "Goalkeeper" else "DC")
               for k, f in enumerate(s["freeze_frame"]) if not f["teammate"]]
        shooter = player("s", "home", x, y)
        rule = shooting.one_on_one(shooter, Vec2(105.0, 34.0), men)
        c["règle"] += rule; c["règle cadrés"] += rule and on; c["les deux"] += rule and tag
for name, c in [*tot.items(), ("TOTAL", {k: sum(c[k] for c in tot.values()) for k in next(iter(tot.values()))})]:
    n = c["matchs"]
    print(f"{name} : {n} matchs ; par match : " + " ; ".join(f"{k} {v / n:.2f}" for k, v in c.items() if k != "matchs"), flush=True)
