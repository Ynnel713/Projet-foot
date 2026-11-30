"""Qui attaque un ballon aérien (ticket v2-realisme/15a2, règles du 15a validées par le propriétaire le 27/11/2026 ;
report `fusion-sur-main/04a2`, décision du propriétaire du 29/11/2026 : « Règle de main »).

Au lancement d'un ballon en l'air (passe lobée, centre, remise en jeu en l'air), chaque équipe retient au plus
`AERIAL_ATTACKERS` joueurs de champ **éligibles** au point d'attaque du 15a1 (`anticipation.aerial_attack`, sous leur
tête en saut) : éligible s'il peut y être, à sa vitesse de pointe, au plus tard quand le bas du ballon y passe sous son
plafond (marge 0 s, critère strict comme `pass_readers`, à `anticipation.ARRIVAL_EPSILON_S` près). Classement par
marge, départage déterministe par le nom à marge égale à l'epsilon près (jamais `hash()`). Équipe qui passe : le
receveur visé éligible est toujours retenu, la seconde place va au coéquipier éligible de meilleure marge ; receveur non
éligible : il ne prend pas de place (il reste la cible de la passe), les deux meilleurs coéquipiers éligibles sont
retenus. Équipe qui défend : les deux meilleurs éligibles. Gardien exclu (ses sorties restent les siennes) ; le passeur
aussi (au départ le ballon est à ses pieds : « à temps » à marge nulle, il se figerait sur place pendant le vol ; même
défaut trouvé et corrigé sur la branche au 15a, réserve A1 de l'expert au 04a2). La sélection
est faite une fois, au lancement, et tenue jusqu'au premier contact (sol ou joueur) ; aucun tirage."""

from __future__ import annotations

import functools
from dataclasses import dataclass

from v2engine.anticipation import ARRIVAL_EPSILON_S, aerial_attack
from v2engine.ball_state import BallState
from v2engine.movement import PlayerState

AERIAL_ATTACKERS = 2  # joueurs retenus par équipe au plus (constante validée le 27/11/2026)

BALLON_AERIEN = "ballon aérien"  # rôle du coéquipier du passeur retenu qui n'est pas le receveur visé


@dataclass(frozen=True)
class AerialAttacker:
    """Joueur retenu sur un ballon aérien : son équipe, son point d'attaque, l'instant où le ballon y passe sous son
    plafond (s, depuis le lancement), sa marge (s) et son rang dans son équipe (0 : le premier)."""

    team: str
    point: object
    contact_s: float
    margin_s: float
    rank: int


def _ranking(a: tuple[str, float], b: tuple[str, float]) -> int:
    """Meilleure marge d'abord ; à marge égale à l'epsilon près, ordre des noms."""
    if abs(a[1] - b[1]) > ARRIVAL_EPSILON_S:
        return -1 if a[1] > b[1] else 1
    return -1 if a[0] < b[0] else (1 if a[0] > b[0] else 0)


def select_attackers(ball: BallState, players: list[PlayerState], passing_team: str, receiver: str | None,
                     passer: str | None = None) -> dict[str, AerialAttacker]:
    """Joueurs retenus sur le ballon aérien `ball` qui vient d'être lancé par `passer`, de l'équipe `passing_team`, vers
    `receiver` ; le passeur n'est jamais retenu."""
    reaches = {p.name: (p, aerial_attack(p, ball.position, ball.velocity, ball.z, ball.vz))
               for p in players if p.poste != "GK" and p.name != passer}
    chosen: dict[str, AerialAttacker] = {}
    for team in ("home", "away"):
        eligible = sorted(((name, reach.margin_s) for name, (p, reach) in reaches.items()
                           if p.team == team and reach.on_time), key=functools.cmp_to_key(_ranking))
        names = [name for name, _ in eligible]
        if team == passing_team and receiver in names:
            names = [receiver] + [n for n in names if n != receiver]
        elif team == passing_team:
            names = [n for n in names if n != receiver]
        for rank, name in enumerate(names[:AERIAL_ATTACKERS]):
            reach = reaches[name][1]
            chosen[name] = AerialAttacker(team, reach.point, reach.contact_s, reach.margin_s, rank)
    return chosen


def contested(attackers: dict[str, AerialAttacker], passing_team: str | None) -> bool:
    """Ballon disputé : au moins un adversaire de l'équipe qui passe est retenu."""
    return any(a.team != passing_team for a in attackers.values())
