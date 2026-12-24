"""Contrôle technique : dans le dossier courant, un match de 15 minutes avec et sans la sonde (score, tirs, moteur importé)."""
import os, random, sys
sys.path.insert(0, os.getcwd()); sys.path.insert(1, os.path.join(os.getcwd(), "src")); sys.path.append(r"C:\simulafoot")
import importlib.util
s = importlib.util.spec_from_file_location("te", r"C:\simulafoot\.scratch\methode\mesures\ecran01_sonde_complete.py"); t = importlib.util.module_from_spec(s); s.loader.exec_module(t)
from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from v2engine import match
import ligue1sim
c = load_clubs(CLUBS_PATH, "Ligue 1"); random.seed(t.AUDIT_SEED + 3)
p = match.simulate_match(c[6], c[7], tick_seconds=.1, duration_minutes=15.0)
r = t.play(3, 15.0)
ici = os.getcwd().lower()
ok = [p.home_goals, p.away_goals] == r["score"] and len(p.shots) == r["tirs"] and match.__file__.lower().startswith(ici) and ligue1sim.__file__.lower().startswith(ici)
print("OK " if ok else "ÉCHEC", os.path.basename(os.getcwd()), r["score"], len(p.shots), r["tirs"], r["passes arrivées"], round(r["course inutile (m)"]), r["porteur"], r["allers-retours"])
