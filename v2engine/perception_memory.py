"""Mémoire de perception (ticket v2-realisme/08b) : chaque joueur garde, pour chacun des autres, la dernière position et
la dernière vitesse VUES (dans son cône, `vision.seen_by`, 08a) avec l'instant ; la position qu'il en perçoit est
extrapolée de cette observation. Calculée et tracée au 08b, sans effet sur le jeu ; depuis le 08d elle nourrit la
décision du porteur (`perceived_opponents`, 08d) et, au 08e, le marquage et la ligne défensive ; les tours de tête (scan,
08c) la rafraîchissent.

Constantes validées par le propriétaire (13/11/2026, « ok constantes ») :
- Extrapolation : dernière position vue + part × dernière vitesse vue × âge. La part est celle de l'Anticipation déjà
  branchée au ticket v2-collectif/33 (`decision.anticipation_share` : 99 -> 100 %, 55 -> 65 %, 11 -> 30 %) : même effet
  (prolonger l'élan des adversaires), aucune courbe nouvelle (R1).
- `EXTRAPOLATION_HORIZON_S` : l'extrapolation s'arrête à 2 s ; au-delà, le joueur reste figé au point extrapolé. Le
  déplacement extrapolé est donc borné (au plus l'horizon × sa vitesse d'alors) ; l'erreur contre la position réelle, elle,
  continue de croître tant qu'il n'est pas revu (correction de l'énoncé validé, constatée à la mesure).
- Aucun bruit ajouté : l'erreur croissante est celle du jeu (l'adversaire change de direction, de vitesse). Elle croît
  vite puis plafonne avec l'horizon (non linéaire).
- Initialisation : au coup d'envoi (et à la reprise de la 2e période), chacun connaît la position réelle de tous ; un
  joueur absent de la mémoire (arrivé après) est connu à sa première apparition.
- Mise à jour à chaque tick, pour les 22 joueurs.
Chiffres réels (durée de la mémoire visuelle d'un footballeur pour des positions mobiles) : non trouvés ; ce sont des choix
de modèle, à recaler avec la calibration provisoire (18d).
"""

from __future__ import annotations

import math
from collections.abc import Collection
from dataclasses import dataclass, replace

from v2engine.decision import anticipation_share
from v2engine.geometry import Vec2, clamp_to_pitch
from v2engine.movement import PlayerState
from v2engine.vision import seen_by

EXTRAPOLATION_HORIZON_S = 2.0
_NOW_S = 1e-9  # une observation de cet instant est une vue : âge nul
# Adversaire senti (ticket v2-realisme/48, R1 et C1, validés par le propriétaire le 03/12/2026) : à la décision, le porteur
# perçoit à sa vraie place tout adversaire à `SENSED_RADIUS_M` ou moins de lui, même hors de son champ de vision (contact,
# bruit des appuis, voix : environ un pas et un bras tendu). Chiffre réel : non trouvé ; choisi sur le relevé du ticket 47
# (adversaire qui contre une passe sans être vu : 1,6 m du porteur en médiane, 68 % à 2 m ou moins). Le porteur et, depuis
# le ticket v2-realisme/L20a1, le receveur d'une passe en profitent (`perceived_opponents`) ; la mémoire, le marquage et la
# ligne défensive restent sur la vue.
SENSED_RADIUS_M = 2.0
# Seuils de MESURE seulement (ticket v2-realisme/08d), aucun effet : une position perçue vieille et très fausse (le « fantôme »
# du 08b, réserve A2 de l'expert) ; ni constante produit ni plafond de confiance.
STALE_AGE_S = 4.0
STALE_ERROR_M = 10.0


@dataclass(frozen=True)
class MemoryReading:
    """Ce que la mémoire d'un joueur vaut sur les joueurs qu'il ne voit pas à cet instant : âge moyen de leur dernière
    vue (s), erreur moyenne et maximale entre leur position perçue et leur position réelle (m). Zéros s'il les voit tous."""
    unseen: int = 0
    age_mean_s: float = 0.0
    error_mean_m: float = 0.0
    error_max_m: float = 0.0
    stale: int = 0  # parmi eux, ceux perçus avec plus de `STALE_AGE_S` de retard et plus de `STALE_ERROR_M` d'erreur


class PerceptionMemory:
    """Dernière observation (x, y, vx, vy, instant) de chaque joueur par chaque observateur. Lecture pure pour le jeu."""

    def __init__(self, players: list[PlayerState], now_s: float) -> None:
        self._seen: dict[str, dict[str, tuple[float, float, float, float, float]]] = {}
        for observer in players:
            self._seen[observer.name] = {p.name: self._observation(p, now_s) for p in players if p is not observer}

    @staticmethod
    def _observation(p: PlayerState, now_s: float) -> tuple[float, float, float, float, float]:
        return (p.position.x, p.position.y, p.velocity.x, p.velocity.y, now_s)

    def update(self, players: list[PlayerState], now_s: float, scanning: Collection[str] = ()) -> None:
        """Rafraîchit ce que chacun voit à cet instant ; un joueur jamais observé l'est à sa première apparition. Un
        joueur de `scanning` tourne la tête (ticket v2-realisme/08c) : il voit tous les autres, dans son dos aussi."""
        for observer in players:
            memory = self._seen.get(observer.name)
            if memory is None:
                memory = self._seen[observer.name] = {}
            # observation construite sur place (même tuple que `_observation`, ticket acceleration-v2/01b : 22 × 21 par pas)
            for p in (players if observer.name in scanning else seen_by(observer, players)):
                if p is not observer:
                    position, velocity = p.position, p.velocity
                    memory[p.name] = (position.x, position.y, velocity.x, velocity.y, now_s)
            if len(memory) < len(players) - 1:
                for p in players:
                    if p is not observer and p.name not in memory:
                        memory[p.name] = self._observation(p, now_s)

    def age_s(self, observer: str, observed: str, now_s: float) -> float:
        """Âge de la dernière vue de `observed` par `observer` (0 : il le voit maintenant)."""
        return max(0.0, now_s - self._seen[observer][observed][4])

    def is_seen(self, observer: str, observed: str, now_s: float) -> bool:
        """Vrai si `observer` voit `observed` à cet instant (cône ou scan) : sa dernière vue date de cet instant
        (ticket v2-realisme/08f, mesure)."""
        return self.age_s(observer, observed, now_s) <= _NOW_S

    def perceived_position(self, observer: PlayerState, observed: str, now_s: float, share: float | None = None) -> Vec2:
        """Position de `observed` telle que `observer` la perçoit : dernière vue, prolongée de sa vitesse d'alors pendant
        l'âge de la vue (au plus `EXTRAPOLATION_HORIZON_S`), pour la part que son Anticipation prolonge."""
        x, y, vx, vy, seen_s = self._seen[observer.name][observed]
        age = min(now_s - seen_s, EXTRAPOLATION_HORIZON_S)
        if age <= _NOW_S:
            return Vec2(x, y)
        reach = (anticipation_share(observer) if share is None else share) * age
        return clamp_to_pitch(Vec2(x + vx * reach, y + vy * reach))

    def perceived_velocity(self, observer: PlayerState, observed: str) -> Vec2:
        """Dernière vitesse vue de `observed` par `observer` (ticket v2-realisme/08e) : sa vraie vitesse s'il le voit."""
        _, _, vx, vy, _ = self._seen[observer.name][observed]
        return Vec2(vx, vy)

    def perceived_opponents(self, observer: PlayerState, opponents: list[PlayerState], now_s: float,
                            real: str | None = None) -> list[PlayerState]:
        """Les `opponents` tels que `observer` les perçoit (ticket v2-realisme/08d) : ceux qu'il voit à cet instant tels
        quels, les autres à leur position perçue (`perceived_position`) avec la dernière vitesse vue. `real` : nom d'un
        joueur gardé à sa vraie place (le gardien, que le tireur a devant lui). Un adversaire à `SENSED_RADIUS_M` ou moins
        est senti : à sa vraie place, même hors du champ de vision (ticket v2-realisme/48)."""
        share = anticipation_share(observer)
        seen = []
        ox, oy, hypot = observer.position.x, observer.position.y, math.hypot
        for other in opponents:
            _, _, vx, vy, seen_s = self._seen[observer.name][other.name]
            sensed = hypot(other.position.x - ox, other.position.y - oy) <= SENSED_RADIUS_M
            if other.name == real or now_s - seen_s <= _NOW_S or sensed:
                seen.append(other)
            else:
                seen.append(replace(other, position=self.perceived_position(observer, other.name, now_s, share),
                                    velocity=Vec2(vx, vy)))
        return seen

    def error_m(self, observer: PlayerState, observed: PlayerState, now_s: float) -> float:
        """Écart entre la position perçue de `observed` et sa position réelle."""
        return self.perceived_position(observer, observed.name, now_s).distance_to(observed.position)

    def reading(self, observer: PlayerState, others: list[PlayerState], now_s: float) -> MemoryReading:
        """Mémoire de `observer` sur ceux de `others` qu'il ne voit pas à cet instant."""
        share = anticipation_share(observer)
        ages, errors = [], []
        for other in others:
            age = self.age_s(observer.name, other.name, now_s)
            if age > _NOW_S:
                ages.append(age)
                errors.append(self.perceived_position(observer, other.name, now_s, share).distance_to(other.position))
        if not ages:
            return MemoryReading()
        stale = sum(age > STALE_AGE_S and error > STALE_ERROR_M for age, error in zip(ages, errors))
        return MemoryReading(len(ages), sum(ages) / len(ages), sum(errors) / len(errors), max(errors), stale)
