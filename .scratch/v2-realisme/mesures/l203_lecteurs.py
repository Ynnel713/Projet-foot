"""Contrôle court de la ligne 2 (`L203`, DEC-325) : la loi du temps d'arrivée d'avant le `L164c2` rendue à UN SEUL groupe de
lecteurs à la fois, par substitution de fonctions, moteur inchangé. Enveloppe de `l106_releves.py` (mêmes commandes, mêmes
relevés), précédée du nom de la variante. À lancer depuis le dossier du moteur `6d52f4a0` :

  python l203_lecteurs.py VARIANTE jouer DEBUT N DOSSIER --sondes trace,point [--processus 4]
  python l203_lecteurs.py VARIANTE reunir DEBUT N DOSSIER PREFIXE --sondes trace,point

Variantes :
- `aucun` : moteur tel quel ; ses matchs sont ceux du `L164c2` déjà joués (contrôle) ;
- `reception` : le point de réception (`anticipation.receiving_point`, au sol et en vol), lu par le receveur, le centre du
  pressing pendant une passe, le bloc de surface et le gardien ;
- `lecteurs` : les défenseurs qui lisent une passe (`anticipation.reading_point`) ;
- `defense` : le temps d'arrivée des rôles de défense et du ballon libre (`defense.arrival_time_s`, sans le gardien) ;
- `reste` (information) : tous les autres lecteurs (gardien, choix des joueurs qui montent sur un ballon en l'air, risque de passe
  de `reception.py`, instrument des grosses occasions) ;
- `tous` : tous les lecteurs ; les matchs doivent redevenir ceux de `d26dc1aa` (contrôle : aucun lecteur oublié)."""
import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
VARIANTES = ("aucun", "reception", "lecteurs", "defense", "reste", "tous")
if __name__ == "__main__":
    os.environ["L203_LECTEUR"] = sys.argv.pop(1)
    sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src"), HERE, os.path.abspath(os.path.join(HERE, "..", "..", ".."))]
    import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, L159)

from v2engine import anticipation, cerveau, defense, gardien, jeu_aerien, occasion, reception  # noqa: E402
from v2engine.movement import accel_tau_s, reachable_speed_mps, time_to_cover_s  # noqa: E402


def former_s(state, point, delay_s: float = 0.0) -> float:
    """`movement.time_to_reach_s` de `d26dc1aa` : l'élan qui l'écarte du point ne coûte rien, ni freinage ni virage."""
    start = state.position + state.velocity * delay_s if delay_s > 0.0 else state.position
    to_point = point - start
    length = to_point.length()
    if length < 1e-9:
        return delay_s
    v0 = max(0.0, (state.velocity.x * to_point.x + state.velocity.y * to_point.y) / length)
    return delay_s + time_to_cover_s(v0, reachable_speed_mps(state), accel_tau_s(state.acceleration), length)


def former_by(state, point, t_s: float) -> bool:
    return former_s(state, point) <= t_s


def rewired(function, **names):
    """La même fonction du moteur, avec ces noms de son module remplacés pour elle seule."""
    assert all(name in function.__globals__ for name in names), names
    copy = types.FunctionType(function.__code__, {**function.__globals__, **names}, function.__name__, function.__defaults__, function.__closure__)
    copy.__kwdefaults__ = function.__kwdefaults__
    return copy


def former_points() -> dict:
    """Fonctions du point de réception, à l'ancienne loi ; construites à la demande (le moteur d'aujourd'hui peut changer)."""
    reach = rewired(anticipation._in_reach_by, reaches_by=former_by)
    meeting, aerial = rewired(anticipation.meeting_point, _in_reach_by=reach), rewired(anticipation.aerial_attack, time_to_reach_s=former_s)
    attack = rewired(anticipation.aerial_attack_point, aerial_attack=aerial)
    return {"meeting_point": meeting, "aerial_attack": aerial, "aerial_attack_point": attack,
            "receiving_point": rewired(anticipation.receiving_point, meeting_point=meeting, aerial_attack_point=attack)}


def substitutions(variante: str) -> list[tuple[object, str, object]]:
    """(module, nom, remplaçant) de la variante."""
    assert variante in VARIANTES, variante
    if variante == "aucun":
        return []
    points = former_points()
    arrival = rewired(defense.arrival_time_s, time_to_reach_s=former_s)
    groups = {
        "reception": [(anticipation, name, points[name]) for name in ("meeting_point", "aerial_attack_point")],
        "lecteurs": [(anticipation, "reading_point", rewired(anticipation.reading_point, time_to_reach_s=former_s))],
        "defense": [(defense, "arrival_time_s", arrival), (cerveau, "arrival_time_s", arrival)],
        "reste": [(gardien, "arrival_time_s", arrival), (jeu_aerien, "aerial_attack", points["aerial_attack"]),
                  (reception, "time_to_reach_s", former_s), (occasion, "time_to_reach_s", former_s), (occasion, "reaches_by", former_by)],
    }
    if variante == "tous":
        return [change for group in groups.values() for change in group]
    return groups[variante]


NEW_POINT = rewired(anticipation.receiving_point)  # prise avant toute substitution : la sonde du point compare toujours les deux lois
VARIANTE = os.environ.get("L203_LECTEUR", "aucun")
# au niveau du module : un processus qui réimporte ce fichier reçoit les mêmes substitutions
for _module, _name, _new in substitutions(VARIANTE):
    assert hasattr(_module, _name), (_module, _name)
    setattr(_module, _name, _new)

if __name__ == "__main__":
    import runpy
    sys.modules["l203_lecteurs"] = sys.modules["__main__"]  # la sonde du point relit ce module, pas une deuxième copie
    sys.argv[0] = os.path.join(HERE, "l106_releves.py")
    runpy.run_path(sys.argv[0], run_name="__main__")
