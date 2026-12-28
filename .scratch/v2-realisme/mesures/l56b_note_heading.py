"""Note de Heading des gardiens et des joueurs de champ (18 clubs de Ligue 1, effectifs complets, `data/joueurs.xlsx`) :
combien l'ont dans leur fiche, et la valeur que le moteur leur donne. Ticket v2-realisme/L56b, réserve A1 de l'expert."""
import os
import sys
from types import SimpleNamespace

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src"), os.path.dirname(os.path.abspath(__file__))]
import l56_sonde  # noqa: E402
from v2engine.attributes import player_attribute  # noqa: E402

clubs = l56_sonde.load_clubs(l56_sonde.CLUBS_PATH, "Ligue 1")
players = [p for club in clubs for p in club.players]
for name, group in (("gardiens", [p for p in players if p.poste == "GK"]), ("joueurs de champ", [p for p in players if p.poste != "GK"])):
    notes = [p.attributes["Heading"] for p in group if p.attributes is not None and p.attributes.get("Heading") is not None]
    mean = f", moyenne {sum(notes) / len(notes):.1f}".replace(".", ",") if notes else ""
    print(f"{name} : {len(notes)} sur {len(group)} ont une note de Heading{mean}")
print("sans note, le moteur lit", player_attribute(SimpleNamespace(attributes={}), "Heading"))
