"""Horloge du match (chantier `format-court/01`, demande du propriétaire du 31/12/2026) : deux périodes de 12 minutes
à l'écran, affichées sur 90 minutes.

- `PLAYBACK_SPEED` : l'écran déroule le match 20 % plus vite que la réalité, ballon et joueurs ensemble (propriétaire,
  31/12/2026 : 10 %, « extrêmement légère à l'œil », pas « de l'arcade » ; puis « Accélére encore un peu le jeu de 10% », `format-court/03i`). Le moteur, lui, reste en temps réel :
  aucune course ni aucun ballon ne dépasse ce que donnent les attributs. Même valeur dans `ui/src/hooks/useMatchPlayback.js`.
- `HALF_S` : temps de jeu simulé d'une période, 12 minutes d'écran à cette vitesse.
- L'horloge s'arrête pendant l'attente que l'écran saute déjà : un ballon mort compte `SHOWN_DEAD_S` secondes (la sortie du
  ballon, puis la reprise), `SHOWN_GOAL_S` après un but (la célébration), mêmes durées que `ui/src/utils/v2DeadBall.js`
  (`PAUSE_S`, `CELEBRATION_S`, `LEAD_S`). Le moteur garde le vrai temps de replacement des joueurs (`restart.DEAD_S`)."""

from __future__ import annotations

from dataclasses import dataclass

PLAYBACK_SPEED = 1.2
HALF_S = 12 * 60.0 * PLAYBACK_SPEED
MATCH_MINUTES = round(2.0 * HALF_S / 60.0, 6)  # 28,8
SHOWN_HALF_S = 45 * 60.0
SHOWN_DEAD_S = 3.0
SHOWN_GOAL_S = 6.0
_EPS_S = 1e-6


@dataclass
class MatchClock:
    """Horloge d'une période de `half_s` secondes jouées."""
    half_s: float = HALF_S
    played_s: float = 0.0
    dead_s: float = 0.0  # durée de l'arrêt en cours
    after_goal: bool = False

    @property
    def shown_s(self) -> float:
        """Secondes affichées depuis le début de la période (45 min affichées pour `half_s` jouées)."""
        return self.played_s * SHOWN_HALF_S / self.half_s

    def reached(self, added_shown_minutes: float = 0.0) -> bool:
        """La période a-t-elle joué son temps réglementaire, plus `added_shown_minutes` minutes affichées ?"""
        return self.shown_s >= SHOWN_HALF_S + 60.0 * added_shown_minutes - _EPS_S

    def advance(self, dt: float, dead: bool, scored: bool) -> None:
        if not dead:
            self.dead_s, self.after_goal = 0.0, False
        else:
            self.dead_s += dt
            self.after_goal = self.after_goal or scored
        if self.dead_s <= (SHOWN_GOAL_S if self.after_goal else SHOWN_DEAD_S) + _EPS_S:
            self.played_s += dt
