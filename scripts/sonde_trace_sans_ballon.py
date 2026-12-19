r"""Trace du déplacement sans ballon, couche par couche (V2, ticket v2-realisme/L112, audit), moteur inchangé.

Lecture seule, à chaque pas de jeu, pour les joueurs de champ de l'équipe sans ballon (situation perçue sans
ballon) : intention (rôle, action, cible, allure, vitesse de cible) par les enveloppes de `scripts.sonde_bloc.Probe`,
attributions de l'équipe (`DefensiveRoles.update`), erreur de Positioning et point tenu du bloc (`Bloc.errors`,
`Bloc.holds`), phase du ballon (tenu, passe en vol, libre, arrêté). Chaque événement est rapporté à la couche qui l'a
précédé dans le même pas :
- changement de rôle : situation perçue changée ; phase du ballon changée ; attribution de l'équipe changée (rôle
  attribué gagné, perdu ou changé : marquage, presseur, couverture, compensation, zone, suiveur), avec, pour le
  marquage, l'attaquant entré ou sorti des 25 m du but (`DANGER_M`), ou resté dans les 25 m mais marqué ou non par
  l'équipe (candidats, couverture), ou repris par un autre marqueur ; tête tournée
  (intention gardée) ; sinon règle locale du cerveau (rayon de chasse, sortie du bloc, lecture de passe) ;
  allers-retours (rôle quitté repris en 2 s ou moins) par cause ;
- saut de cible d'un pas (plus de 1 m, même rôle) : nouveau tirage de l'erreur de Positioning, point tenu ré-ancré,
  situation changée, cible attribuée déplacée (marquage, couverture, presseur), sinon autre ;
- arrêt (vitesse sous 0,5 m/s, puis départ au-dessus de 1 m/s) : rôle et action, et ce qui le précède : arrivé à sa
  cible (à 1 m), « tenir sa place », changement de rôle ou saut de cible dans la dernière demi-seconde, sinon autre ;
- écart cible-place (rôle replacement, « se replacer ») : distance cible-place, part due à l'erreur de Positioning
  (sa norme) et au point tenu ;
- placement effectif (ticket v2-realisme/L116) : à chaque pas, pour chaque joueur de champ au rôle replacement (se
  replacer ou tenir sa place) en situation sans ballon, distance entre sa position réelle et sa référence de bloc
  sans erreur (`Bloc.reference`), moyenne par tranche de Positioning effectif (moins de 50, 50 à 69, 70 et plus).
Une trace détaillée (chaque pas) est gardée pour quelques joueurs sur quelques minutes, pour lecture : rôle, action,
situation, cible, allure, position, vitesse, place de référence, norme de l'erreur de Positioning, point tenu, cible
après évitement, vitesse de cible, discontinuité de la cible.

Ajouts du ticket v2-realisme/L112b (réserves A1 à A3 de l'expert au L112) :
- A1 : pour chaque attaquant à 25 m ou moins du but (`DANGER_M`, hors attaquant qui recule après un hors-jeu) laissé
  sans marqueur par `DefensiveRoles.update`, la raison exacte, lue pendant l'attribution elle-même : plus aucun joueur
  libre, tous les libres réservés à une couverture (`_reserve_coverer`), tous écartés par la règle du central qui ne
  sort pas sans couverture (`_leaves_uncovered` ; couvreur qui refuse, tirage de Teamwork, ou aucun couvreur à temps),
  ou pas d'attribution à ce pas ; bascules marqué / non marqué, rôle pris par l'ancien marqueur, durée des périodes
  sans marqueur, par poste de l'attaquant et par phase du ballon ;
- A3 : causes « phase du ballon » et « place déplacée par le ballon » lues sur l'état qu'a lu l'intention (le pas
  précédent de l'observateur, qui passe après le ballon) ; invariants par rôle, pour les deux équipes (équipe en
  possession hors porteur comprise) : changements de rôle, allers-retours, arrêts par minute, et discontinuité de la
  cible en m/s, hors mouvement légitime (déplacement de l'adversaire visé pour un rôle attribué, de la place due au
  ballon pour le replacement, du ballon sinon).

Usage (PC) :
  relevé : .venv\Scripts\python.exe -m scripts.sonde_trace_sans_ballon 100 --processus 19 --json f.json
  analyse : .venv\Scripts\python.exe -m scripts.sonde_trace_sans_ballon --analyse f.json
  trace : .venv\Scripts\python.exe -m scripts.sonde_trace_sans_ballon --trace f.json"""

from __future__ import annotations

import argparse
import json
import random
import statistics
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)
from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts.graines_validation import check_series
from scripts.mesure_conduite_surface import _print
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint
from scripts.sonde_bloc import Probe as BlocProbe
from v2engine import bloc as bloc_module
from v2engine import defense as defense_module
from v2engine import match
from v2engine.anticipation import receiving_point
from v2engine.condition import effective_rating
from v2engine.geometry import clamp_to_pitch
from v2engine.movement import max_speed_mps
from v2engine.situation import (DEFENSE_PLACEE, DERNIER_TIERS, POSSESSION_INSTALLEE, TRANSITION_DEFENSIVE,
                                TRANSITION_OFFENSIVE)

WITHOUT_BALL = (DEFENSE_PLACEE, TRANSITION_DEFENSIVE)
WITH_BALL = (POSSESSION_INSTALLEE, TRANSITION_OFFENSIVE, DERNIER_TIERS)
DISCONTINUITY_MPS = (2.0, 5.0, 10.0)  # paliers de discontinuité de la cible (m/s), hors mouvement légitime
ATTRIBUTED = (defense_module.MARQUAGE, defense_module.COUVERTURE, defense_module.PRESSEUR,
              defense_module.COMPENSATION)
PLACE_ROLES = ("replacement", "tenir sa place", "repli", "garde derrière le ballon")  # cible sur la place du bloc
SAME_POINT_M = 1e-6  # cible confondue avec la position lue du joueur (ticket v2-realisme/L130) : il vise sa position
MARKED, NO_UPDATE = "marqué", "pas d'attribution à ce pas (ballon libre ou passe adverse)"
NO_FREE, ALL_RESERVED = "plus aucun joueur libre", "libres tous réservés à une couverture"
CENTRAL_REFUSED = "écartés par la règle du central : couvreur qui refuse (tirage de Teamwork)"
CENTRAL_LATE = "écartés par la règle du central : aucun couvreur à temps"
REVERSAL_S = 2.0
TRANSITION_S = 5.0  # L118a : changement de rôle « à la perte » s'il suit de 5 s au plus le changement d'équipe en possession
POSITIONING_BANDS = ("moins de 50", "50 à 69", "70 et plus")  # tranches de lecture du placement effectif (L116)
JUMP_M = 1.0
ARRIVED_M = 1.0
STOP_MPS, START_MPS = 0.5, 1.0
RECENT_S = 0.5
TRACE_PLAYERS = 4  # joueurs tracés pas à pas (match 0 seulement)
TRACE_FROM_S, TRACE_TO_S = 600.0, 780.0  # trois minutes de jeu
SECONDS_PER_MATCH = 145.0  # mesuré au L112b : 100 matchs en 20 min sur 19 processus
PARALLEL_EFFICIENCY = 0.65


# L118a : regroupement des événements du ballon en trois sous-causes (plus l'arrêt de jeu)
EVENT_GROUPS = {"début de passe": "début de passe", "fin de passe (réception)": "fin de passe",
                "porteur changé, même équipe": "fin de passe"}


def _event_group(event: str) -> str:
    if event in EVENT_GROUPS:
        return EVENT_GROUPS[event]
    if event.startswith("arrêt") or event == "aucun événement":
        return event
    return "changement de porteur"


def _ball_event(a, b) -> str | None:
    """L118a : événement du ballon entre deux observations (phase, porteur, équipe en possession)."""
    (pa, ha, posa), (pb, hb, posb) = a, b
    if pa == pb and ha == hb:
        return None
    if "arrêté" in (pa, pb):
        return "arrêt de jeu"
    if pa == "tenu" and pb == "passe":
        return "début de passe"
    if pb == "tenu":
        if posb == posa:
            return {"passe": "fin de passe (réception)", "libre": "ballon libre repris par l'équipe"}.get(
                pa, "porteur changé, même équipe")
        return {"passe": "interception", "libre": "ballon libre repris par l'adversaire"}.get(pa, "tacle ou duel")
    if pb == "libre":
        return "ballon devenu libre (passe manquée)" if pa == "passe" else "ballon devenu libre (porteur dépossédé)"
    return "autre"


def _phase(ball) -> str:
    if ball.restart is not None:
        return "arrêté"
    if ball.holder is not None:
        return "tenu"
    return "passe" if ball.receiver is not None else "libre"


class Probe(BlocProbe):
    def __init__(self) -> None:
        super().__init__()
        self.intentions: dict = {}
        self.scan_kept: set[str] = set()
        self.defense = None
        self.assigned: dict[str, tuple[str, str]] = {}  # joueur -> (rôle attribué, attaquant ou porteur)
        self.prev_assigned: dict[str, tuple[str, str]] = {}
        self.dangerous: set[str] = set()
        self.marked: set[str] = set()
        self.prev_marked: set[str] = set()
        self.prev_dangerous: set[str] = set()
        self.last: dict[str, dict] = {}  # joueur -> état du pas précédent
        self.left: dict[str, tuple[str, float]] = {}
        self.role_causes: Counter = Counter()
        self.reversal_causes: Counter = Counter()
        self.role_pairs_by_cause: Counter = Counter()
        self.jump_causes: Counter = Counter()
        # D-12 (porte 1, ticket v2-realisme/L142) : sauts de cible par poste et temps sans ballon par poste, ajout pur
        self.jump_poste: Counter = Counter()
        self.poste_s: Counter = Counter()
        self.stop_causes: Counter = Counter()
        self.stop_roles: Counter = Counter()
        self.gaps: list[tuple[float, float, int]] = []  # (cible-place, erreur de Positioning, point tenu)
        self.player_s = 0.0
        self.placement: dict[str, list[float]] = {}  # tranche de Positioning -> [pas, somme des distances] (L116)
        self.prev_phase: str | None = None
        self.phase_changed = False
        self.last_t: float | None = None
        self.trace: list = []
        self.traced: list[str] = []
        self.next_gap = 0.0
        self.prev_ball = None
        self.prev_ball2 = None  # position du ballon deux observations avant (l'intention a lu `prev_ball`)
        self.phases: list[str] = []
        self.changed_from: str | None = None
        # L118a : événement du ballon vu par l'intention, changements de rôle et va-et-vient par événement
        self.ball_states: list = []
        self.poss_team: str | None = None
        self.switch_t = -1e9
        self.event = "aucun événement"
        self.ev_count: Counter = Counter()
        self.ev_changes: Counter = Counter()
        self.ev_undone: Counter = Counter()  # départs repris dans le délai de réaction du joueur
        self.ev_returns: Counter = Counter()  # retours dans ce délai
        self.ev_undone2: Counter = Counter()  # mêmes lectures à 2 s
        self.ev_returns2: Counter = Counter()
        self.ev_delays: Counter = Counter()  # somme des délais de réaction, en centièmes de seconde
        self.depart: dict = {}
        self.ev_pairs: Counter = Counter()  # (sous-cause, va-et-vient, rôle quitté, rôle pris)
        self.positions: dict = {}  # joueur -> position à l'observation précédente
        self.positions2: dict = {}  # deux observations avant
        # A1 : attribution du marquage, relevée pendant `DefensiveRoles.update`
        self.collecting = False
        self.marking_done = False
        self.free_after: set[str] = set()
        self.calls: dict[str, list[tuple[str, bool, bool]]] = {}  # attaquant -> (central, écarté, couvreur refusant)
        self.follow_calls: dict[str, list[bool]] = {}  # receveur -> écartés par la règle du central, au suivi
        self.followed: set[str] = set()
        self.prev_followed: set[str] = set()
        self.follow_flips: Counter = Counter()
        self.center = None
        self.prev_center_seen = None
        self.players_by_name: dict = {}
        self.radius_causes: Counter = Counter()
        self.radius_excess: Counter = Counter()
        self.follow_phase: Counter = Counter()  # (phase du ballon, raison du lâcher) : pendant une passe, le moteur
        # mesure `FOLLOW_M` depuis le point de réception, la sonde depuis la vraie position (réserve A2 au L112b)
        self.follow_old_role: Counter = Counter()
        self.follow_spells: dict[str, int] = {}
        self.follow_lengths: Counter = Counter()
        self.follow_steps = 0
        self.refused = False
        self.reasons: dict[str, str] = {}
        self.prev_reasons: dict[str, str] = {}
        self.unmarked: Counter = Counter()  # raison -> pas-attaquant sans marqueur
        self.unmarked_poste: Counter = Counter()
        self.unmarked_phase: Counter = Counter()
        self.flips: Counter = Counter()
        self.old_marker_role: Counter = Counter()
        self.spells: dict[str, list] = {}  # attaquant -> [raison du premier pas, pas]
        self.spell_lengths: Counter = Counter()
        self.dangerous_steps = 0
        # A3 : invariants par rôle, deux équipes
        self.inv_last: dict = {}
        self.inv_left: dict = {}
        self.inv_time: Counter = Counter()
        self.inv_changes: Counter = Counter()
        self.inv_reversals: Counter = Counter()
        self.inv_stops: Counter = Counter()
        self.inv_steps: Counter = Counter()
        self.inv_disc: Counter = Counter()
        self.inv_pairs: Counter = Counter()
        self.avoided: dict = {}

    def think(self, real):
        probe = self

        def keep(player, ball, players, minute, runs, situation=None, bloc=None, defense=None, transition=None,
                 previous=None, scanning=False):
            intention = real(player, ball, players, minute, runs, situation, bloc, defense, transition, previous,
                             scanning)
            probe.intentions[player.name] = intention
            if scanning and previous is not None and intention is previous:
                probe.scan_kept.add(player.name)
            else:
                probe.scan_kept.discard(player.name)
            return intention
        return super().think(keep)

    def defense_update(self, real):
        probe = self

        def wrapped(self, players, ball, *args, **kwargs):
            now_s = args[1] if len(args) > 1 else kwargs.get("now_s", 0.0)
            probe.collecting, probe.marking_done, probe.calls, probe.free_after = True, False, {}, set()
            probe.players_by_name = {p.name: p for p in players}
            probe.follow_calls = {}
            try:
                out = real(self, players, ball, *args, **kwargs)
            finally:
                probe.collecting = False
            probe.defense = self
            probe.prev_assigned, probe.assigned = probe.assigned, {
                name: (a.role, a.mate) for name, a in self.assignments.items()}
            probe.prev_dangerous = probe.dangerous
            probe.prev_marked = probe.marked
            probe.marked = {a.mate for a in self.assignments.values() if a.role == defense_module.MARQUAGE}
            # dangereux au sens de `DefensiveRoles.update` : à `DANGER_M` ou moins du but de l'équipe sans ballon
            carrier = ball.holder or ball.receiver
            owner = next((p for p in players if p.name == carrier), None)
            if owner is None:
                probe.dangerous = set()
            else:
                goal = defense_module.own_goal("away" if owner.team == "home" else "home")
                probe.dangerous = {p.name for p in players if p.team == owner.team and p.name != owner.name
                                   and p.poste != "GK" and p.position.distance_to(goal) <= defense_module.DANGER_M
                                   and ball.offside_out_until.get(p.name, 0.0) <= now_s}
            probe._marking(players)
            center = None  # centre du rayon de suivi, comme le moteur : porteur, ou point de réception de la passe
            if owner is not None:
                if ball.holder is not None:
                    center = owner.position
                elif ball.last_pass_team == owner.team:
                    center = clamp_to_pitch(receiving_point(owner, ball))
            probe._following(self, players, owner, now_s, center)
            return out
        return wrapped

    def leaves_uncovered(self, real):
        probe = self

        def wrapped(self, player, target, mate, *args, **kwargs):
            if not probe.collecting:
                return real(self, player, target, mate, *args, **kwargs)
            if probe.marking_done:  # après les compensations : suivi du pressing d'équipe
                out = real(self, player, target, mate, *args, **kwargs)
                probe.follow_calls.setdefault(mate, []).append(out)
                return out
            probe.refused = False
            out = real(self, player, target, mate, *args, **kwargs)
            probe.calls.setdefault(mate, []).append((player.name, out, probe.refused))
            return out
        return wrapped

    def covers(self, real):
        probe = self

        def wrapped(self, *args, **kwargs):
            out = real(self, *args, **kwargs)
            if not out:
                probe.refused = True
            return out
        return wrapped

    def compensate(self, real):
        probe = self

        def wrapped(self, players, ball, holder, team, goal, free, *args, **kwargs):
            if probe.collecting:  # fin de la boucle du marquage : libres restants
                probe.marking_done = True
                probe.free_after = {p.name for p in free}
            return real(self, players, ball, holder, team, goal, free, *args, **kwargs)
        return wrapped

    def avoid(self, real):
        probe = self

        def wrapped(player, *args, **kwargs):
            out = real(player, *args, **kwargs)
            probe.avoided[player.name] = out.target
            return out
        return wrapped

    def _radius(self, name, position, center, roles) -> None:
        """Ticket v2-realisme/L113, diagnostic : lâcher au rayon de suivi, mesuré depuis le centre du moteur (porteur, ou
        point de réception pendant une passe). Le centre a-t-il sauté (le receveur était encore à `FOLLOW_M` du centre
        précédent) ou le receveur est-il sorti ? De combien dépasse-t-il le rayon, comparé à la marge du titulaire
        (distance que son ancien suiveur parcourt pendant son délai de réaction, règle du L117) ?"""
        prev_center = self.prev_center_seen
        moved = prev_center is not None and position.distance_to(prev_center) <= defense_module.FOLLOW_M
        cause = "centre du rayon déplacé (passe, nouveau porteur)" if moved else "receveur sorti du rayon"
        excess = position.distance_to(center) - defense_module.FOLLOW_M
        old = next((k for k, v in self.prev_assigned.items() if v == (defense_module.MARQUAGE, name)), None)
        follower = self.players_by_name.get(old) if old else None
        margin = (defense_module.reaction_delay_s(follower) * max_speed_mps(effective_rating(follower, "Pace"))
            if follower is not None else None)
        within = "?" if margin is None else "dans la marge du titulaire" if excess <= margin else "au-delà de la marge"
        bucket = ("≤ 1 m" if excess <= 1.0 else "1 à 2,5 m" if excess <= 2.5 else "2,5 à 5 m" if excess <= 5.0
                  else "plus de 5 m")
        self.radius_causes[(cause, within)] += 1
        self.radius_excess[(cause, bucket)] += 1

    def _following(self, roles, players, owner, now_s, center=None) -> None:
        """A1 : suivi du pressing d'équipe (marquage attribué à un receveur hors des 25 m) : pourquoi un receveur suivi
        au pas précédent ne l'est plus, et rôle pris par son ancien suiveur."""
        self.prev_followed, self.followed = self.followed, self.marked - self.dangerous
        prev_center, self.center = self.center, center
        self.prev_center_seen = prev_center
        self.follow_steps += len(self.followed)
        positions = {p.name: p.position for p in players}
        for name in self.prev_followed - self.followed:
            if owner is None:
                reason = "pas d'attribution à ce pas (ballon libre ou passe adverse)"
            elif name == owner.name:
                reason = "devenu porteur ou receveur"
            elif name in self.dangerous:
                reason = "entré dans les 25 m (marquage)"
            else:
                team = "away" if owner.team == "home" else "home"
                if roles.trigger_until.get(team, 0.0) <= now_s:
                    reason = "pressing d'équipe terminé"
                elif (name in positions and center is not None
                      and positions[name].distance_to(center) > defense_module.FOLLOW_M):
                    reason = "receveur sorti du rayon de suivi (FOLLOW_M)"
                    self._radius(name, positions[name], center, roles)
                elif self.follow_calls.get(name) and all(self.follow_calls[name]):
                    reason = "suiveurs écartés par la règle du central"
                else:
                    reason = "aucun suiveur disponible (autre rôle, réservé, pas de suiveur)"
            self.follow_flips[("lâché", reason)] += 1
            self.follow_phase[(self.phases[-1] if self.phases else "?", reason)] += 1
            old = next((k for k, v in self.prev_assigned.items() if v == (defense_module.MARQUAGE, name)), None)
            new = self.assigned.get(old) if old else None
            self.follow_old_role[(reason, new[0] if new else "aucun rôle attribué")] += 1
            self.follow_spells[name] = 0
        for name in self.followed - self.prev_followed:
            self.follow_flips[("repris", "nouveau" if name not in self.follow_spells else "après lâcher")] += 1
            steps = self.follow_spells.pop(name, None)
            if steps is not None:
                bucket = "1 pas" if steps <= 1 else "2 à 3 pas" if steps <= 3 else "4 à 10 pas" if steps <= 10 \
                    else "plus de 10 pas"
                self.follow_lengths[bucket] += 1
        for name in list(self.follow_spells):
            if name not in self.followed:
                self.follow_spells[name] += 1
                if self.follow_spells[name] > 50:  # plus de 5 s : lâché pour de bon
                    del self.follow_spells[name]

    def _marking(self, players) -> None:
        """A1 : raison pour laquelle chaque attaquant dangereux est (ou n'est pas) marqué à ce pas."""
        self.prev_reasons, self.reasons = self.reasons, {}
        postes = {p.name: p.poste for p in players}
        phase = self.phases[-1] if self.phases else "?"
        for name in self.dangerous:
            self.dangerous_steps += 1
            if name in self.marked:
                reason = MARKED
            elif not self.marking_done:
                reason = NO_UPDATE
            elif self.calls.get(name):
                reason = CENTRAL_REFUSED if any(c[2] for c in self.calls[name]) else CENTRAL_LATE
            elif not self.free_after:
                reason = NO_FREE
            else:
                reason = ALL_RESERVED
            self.reasons[name] = reason
            if reason != MARKED:
                self.unmarked[reason] += 1
                self.unmarked_poste[(postes.get(name, "?"), reason)] += 1
                self.unmarked_phase[(phase, reason)] += 1
                spell = self.spells.setdefault(name, [reason, 0])
                spell[1] += 1
            elif name in self.spells:
                first, steps = self.spells.pop(name)
                bucket = "1 pas" if steps == 1 else "2 à 3 pas" if steps <= 3 else "4 à 10 pas" if steps <= 10 \
                    else "plus de 10 pas"
                self.spell_lengths[(first, bucket)] += 1
        for name in list(self.spells):
            if name not in self.dangerous:
                del self.spells[name]  # sorti des 25 m : période non comptée
        for name in self.dangerous & self.prev_dangerous:
            was, now = name in self.prev_marked, name in self.marked
            if was and not now:
                self.flips[("lâché", self.reasons[name])] += 1
                old = next((k for k, v in self.prev_assigned.items()
                            if v == (defense_module.MARQUAGE, name)), None)
                new = self.assigned.get(old) if old else None
                self.old_marker_role[(self.reasons[name], new[0] if new else "aucun rôle attribué")] += 1
            elif now and not was:
                self.flips[("repris", self.prev_reasons.get(name, "?"))] += 1

    def __call__(self, now_s: float, players, ball, scoring_team) -> None:
        super().__call__(now_s, players, ball, scoring_team)
        if self.bloc is None:
            return
        dt = 0.0 if self.last_t is None else now_s - self.last_t
        self.last_t = now_s
        phase = _phase(ball)
        # A3 : l'intention de ce pas a lu l'état de l'observation précédente ; elle a vu la phase changer si les deux
        # observations précédentes diffèrent
        self.phase_changed = len(self.phases) >= 2 and self.phases[-1] != self.phases[-2]
        self.changed_from = self.phases[-2] if self.phase_changed else None
        event = _ball_event(*self.ball_states) if len(self.ball_states) == 2 else None
        if event is not None:
            self.ev_count[event] += 1
            if self.ball_states[0][2] != self.ball_states[1][2]:
                self.switch_t = now_s
        self.event = event or "aucun événement"
        self.prev_phase = phase
        field = [p for p in players if p.poste != "GK"]
        if not self.traced and now_s >= TRACE_FROM_S:
            self.traced = sorted(p.name for p in field)[::5][:TRACE_PLAYERS]
        for p in field:
            intention = self.intentions.get(p.name)
            camp = None if intention is None else "défense" if intention.situation in WITHOUT_BALL else \
                "possession" if intention.situation in WITH_BALL and p.name != ball.holder else None
            if camp is not None:
                self._invariants(p, intention, camp, now_s, dt)
            else:
                self.inv_last.pop(p.name, None)
            if camp != "défense":
                self.last.pop(p.name, None)
                self.depart.pop(p.name, None)
                continue
            self.player_s += dt
            self.poste_s[p.poste] += dt
            self._player(p, intention, now_s, ball)
        self.phases = (self.phases + [phase])[-2:]
        if ball.holder is not None:
            self.poss_team = next((q.team for q in players if q.name == ball.holder), self.poss_team)
        self.ball_states = (self.ball_states + [(phase, ball.holder, self.poss_team)])[-2:]
        self.prev_ball2 = self.prev_ball
        self.prev_ball = (ball.position, now_s)
        self.positions2, self.positions = self.positions, {p.name: p.position for p in players}
        self.avoided = {}
        if now_s + 1e-9 >= self.next_gap:
            self.next_gap = now_s + 0.5
            self._gaps(field, ball, now_s)

    def _player(self, p, intention, now_s, ball) -> None:
        errors = self.bloc.errors.get(p.name)
        hold = getattr(self.bloc, "holds", {}).get(p.name)  # point tenu retiré au L119
        speed = p.velocity.length()
        state = {"role": intention.role, "action": intention.action, "situation": intention.situation,
                 "target": intention.target, "error": errors[2] if errors else None,  # instant du tirage (L116)
                 "hold": hold[1] if hold else None, "moving": None, "role_t": now_s, "jump_t": -1e9}
        before = self.last.get(p.name)
        if before is None:
            state["moving"] = speed >= START_MPS
            self.last[p.name] = state
            return
        cause_role = None
        if intention.role != before["role"]:
            cause_role = self._role_cause(p.name, intention, before)
            self.role_causes[cause_role] += 1
            self.role_pairs_by_cause[(cause_role, before["role"], intention.role)] += 1
            back = self.left.get(p.name)
            if back is not None and back[0] == intention.role and now_s - back[1] <= REVERSAL_S + 1e-9:
                self.reversal_causes[cause_role] += 1
            self.left[p.name] = (before["role"], now_s)
            state["role_t"] = now_s
            self._engagement(p, intention, before, cause_role, now_s)
        else:
            state["role_t"] = before["role_t"]
            jump = intention.target.distance_to(before["target"])
            if jump > JUMP_M:
                self.jump_causes[self._jump_cause(p, intention, before, state, ball, now_s)] += 1
                self.jump_poste[p.poste] += 1
                state["jump_t"] = now_s
        if state["jump_t"] < 0.0:
            state["jump_t"] = before["jump_t"]
        moving = before["moving"]
        if moving and speed < STOP_MPS:
            moving = False
            self.stop_roles[(intention.role, intention.action)] += 1
            self.stop_causes[self._stop_cause(p, intention, state, now_s)] += 1
        elif not moving and speed > START_MPS:
            moving = True
        state["moving"] = moving
        self.last[p.name] = state
        if cause_role and self.trace and self.trace[-1][1] == p.name and self.trace[-1][0] == round(now_s, 1):
            self.trace[-1] = self.trace[-1][:-1] + (cause_role,)

    def _engagement(self, p, intention, before, cause_role, now_s) -> None:
        """L118a : changement de rôle rangé par événement du ballon vu par l'intention, cause de la sonde (ballon ou
        autre) et moment (à la perte : 5 s au plus après le changement d'équipe en possession) ; va-et-vient : départ
        repris dans le délai de réaction du joueur (`reaction_delay_s`, Anticipation), et retour lui-même."""
        key = (self.event, "ballon" if cause_role.startswith("ballon :") else "autre cause",
               "à la perte" if now_s - self.switch_t <= TRANSITION_S + 1e-9 else "jeu installé")
        self.ev_changes[key] += 1
        dep = self.depart.get(p.name)
        undone = dep is not None and dep[0] == intention.role and now_s - dep[1] <= dep[3] + 1e-9
        if cause_role.startswith("ballon :"):
            self.ev_pairs[(_event_group(self.event), "retour" if undone else "départ", before["role"],
                           intention.role)] += 1
        if dep is not None and dep[0] == intention.role:
            back = now_s - dep[1]
            if back <= dep[3] + 1e-9:
                self.ev_undone[dep[2]] += 1
                self.ev_returns[key] += 1
            if back <= REVERSAL_S + 1e-9:
                self.ev_undone2[dep[2]] += 1
                self.ev_returns2[key] += 1
        delay = defense_module.reaction_delay_s(p)
        self.ev_delays[key] += round(delay * 100)
        self.depart[p.name] = (before["role"], now_s, key, delay)

    def _legit(self, p, intention, now_s):
        """Déplacement légitime de la cible sur un pas (A3, corrigé après la réserve A1 de l'expert au L112b), sur les
        positions qu'a lues l'intention : une cible égale à la position du joueur vise son propre déplacement ; un
        rôle attribué ou une couverture, l'adversaire visé (son déplacement) ; une cible sur la place du bloc
        (replacement, tenir sa place, repli, garde), la part de la place due au ballon (différence de
        `Bloc.reference`, qui ne suit qu'une part du ballon). Les autres (appel, attaque de la surface, lecture de passe,
        receveur, ballon libre, ballon aérien) visent un espace ou un point d'interception, décision et non défaut :
        hors invariants (None).
        Ticket v2-realisme/L130 : le choix se fait sur le rôle et la cible réelle, jamais sur l'étiquette « tenir sa
        place » / « se replacer » (`holds_place`, qui lit la tolérance de Teamwork) ; depuis le L119, la cible des deux
        étiquettes est la place (`Bloc.replacement`), jamais la position du joueur."""
        if self.prev_ball2 is None:
            return None
        read = self.positions.get(p.name)
        if read is not None and intention.target.distance_to(read) <= SAME_POINT_M:
            if p.name in self.positions2:
                return self.positions[p.name] - self.positions2[p.name]
            return None
        mate = intention.mate
        if (intention.role in ATTRIBUTED or intention.action == "couvrir") and mate in self.positions \
                and mate in self.positions2:
            return self.positions[mate] - self.positions2[mate]
        if intention.role in PLACE_ROLES and self.bloc is not None and intention.situation is not None:
            return self.bloc.reference(p, self.prev_ball[0], intention.situation, now_s) - \
                self.bloc.reference(p, self.prev_ball2[0], intention.situation, now_s)
        return None

    def _invariants(self, p, intention, camp, now_s, dt) -> None:
        key = (camp, intention.role)
        before = self.inv_last.get(p.name)
        speed = p.velocity.length()
        disc = None
        if before is not None and before["camp"] != camp:
            before = None
        if before is None:
            state = {"camp": camp, "role": intention.role, "target": intention.target, "moving": speed >= START_MPS}
            self.inv_last[p.name] = state
            return
        self.inv_time[key] += dt
        state = {"camp": camp, "role": intention.role, "target": intention.target, "moving": before["moving"]}
        if intention.role != before["role"]:
            self.inv_changes[(camp, before["role"])] += 1
            self.inv_pairs[(camp, before["role"], intention.role)] += 1
            back = self.inv_left.get(p.name)
            if back is not None and back[0] == (camp, intention.role) and now_s - back[1] <= REVERSAL_S + 1e-9:
                self.inv_reversals[key] += 1
            self.inv_left[p.name] = ((camp, before["role"]), now_s)
        elif dt > 0.0:
            legit = self._legit(p, intention, now_s)
            if legit is not None:
                disc = (intention.target - before["target"] - legit).length() / dt
                self.inv_steps[key] += 1
                for level in DISCONTINUITY_MPS:
                    if disc >= level:
                        self.inv_disc[(camp, intention.role, level)] += 1
        if state["moving"] and speed < STOP_MPS:
            state["moving"] = False
            self.inv_stops[key] += 1
        elif not state["moving"] and speed > START_MPS:
            state["moving"] = True
        self.inv_last[p.name] = state
        if p.name in self.traced and TRACE_FROM_S <= now_s <= TRACE_TO_S:
            error_now = self.bloc.error_at(p, now_s) if self.bloc is not None else None
            hold = getattr(self.bloc, "holds", {}).get(p.name) if self.bloc is not None else None
            place = self.bloc.reference(p, self.prev_ball[0], intention.situation, now_s) \
                if self.bloc is not None and self.prev_ball is not None else None
            avoided = self.avoided.get(p.name)
            self.trace.append((round(now_s, 1), p.name, camp, intention.role, intention.action, intention.situation,
                               round(intention.target.x, 1), round(intention.target.y, 1),
                               round(intention.intensity, 2), round(p.position.x, 1), round(p.position.y, 1),
                               round(speed, 2),
                               round(place.x, 1) if place else "", round(place.y, 1) if place else "",
                               round(error_now.length(), 1) if error_now else "",
                               "tenu" if hold else "",
                               round(avoided.x, 1) if avoided else "", round(avoided.y, 1) if avoided else "",
                               round(intention.target_velocity.length(), 2),
                               round(disc, 1) if disc is not None else "", ""))

    def _role_cause(self, name, intention, before) -> str:
        if name in self.scan_kept:
            return "tête tournée (intention gardée)"
        if intention.situation != before["situation"]:
            return "situation perçue changée"
        if self.phase_changed:
            return f"ballon : {self.changed_from}"
        now, was = self.assigned.get(name), self.prev_assigned.get(name)
        if now != was:
            if now is not None and was is not None and now[0] == was[0]:
                return f"attribution : {now[0]}, autre adversaire"
            for role, mate in (x for x in (now, was) if x is not None):
                if role == defense_module.MARQUAGE and ((mate in self.dangerous) != (mate in self.prev_dangerous)):
                    return "attribution : marquage, attaquant entré ou sorti des 25 m"
            for role, mate in (x for x in (now, was) if x is not None):
                if role == defense_module.MARQUAGE and ((mate in self.marked) != (mate in self.prev_marked)):
                    if mate in self.dangerous:  # resté dans les 25 m (cas précédent écarté)
                        return "attribution : marquage, attaquant (non) marqué par l'équipe, dans les 25 m"
                    return "attribution : suivi du pressing d'équipe, receveur (non) suivi par l'équipe, hors des 25 m"
            if now is not None and now[0] == defense_module.MARQUAGE:
                return "attribution : marquage gagné"
            if was is not None and was[0] == defense_module.MARQUAGE:
                return "attribution : marquage perdu"
            return f"attribution : {(now or was)[0]} {'gagné' if now else 'perdu'}"
        return f"règle locale : {before['role']} → {intention.role}"

    def _jump_cause(self, p, intention, before, state, ball, now_s) -> str:
        if intention.situation != before["situation"]:
            return "situation perçue changée"
        if state["error"] is not None and before["error"] is not None and state["error"] != before["error"]:
            return "nouveau tirage de l'erreur de Positioning"
        if intention.role in (defense_module.MARQUAGE, defense_module.COUVERTURE, defense_module.PRESSEUR):
            return f"cible attribuée déplacée ({intention.role})"
        if state["hold"] is not None and before["hold"] is not None and state["hold"].distance_to(before["hold"]) > 1e-6:
            return "point tenu ré-ancré"
        if intention.action != before["action"]:
            return f"action : {before['action']} → {intention.action}"
        if self.phase_changed:
            return f"ballon : {self.changed_from}"
        if self.prev_ball2 is not None:  # la place elle-même a sauté : ballon déplacé, ou hauteur de ligne
            # A3 : ballon tel que l'a lu l'intention (observation précédente) contre celui du pas d'avant
            jump = intention.target.distance_to(before["target"])
            here = self.bloc.reference(p, self.prev_ball[0], intention.situation, now_s)
            same_line = self.bloc.reference(p, self.prev_ball2[0], intention.situation, now_s)
            before_line = self.bloc.reference(p, self.prev_ball2[0], intention.situation, self.prev_ball[1])
            if here.distance_to(same_line) >= 0.5 * jump:
                return f"place déplacée par le ballon ({intention.action})"
            if same_line.distance_to(before_line) >= 0.5 * jump:
                return f"place : hauteur de ligne ({intention.action})"
        return f"autre ({intention.action})"

    def _stop_cause(self, p, intention, state, now_s) -> str:
        if intention.action == "tenir sa place":
            return "tenir sa place"
        if now_s - state["role_t"] <= RECENT_S + 1e-9:
            return "changement de rôle récent"
        if now_s - state["jump_t"] <= RECENT_S + 1e-9:
            return "saut de cible récent"
        if p.position.distance_to(intention.target) <= ARRIVED_M:
            return "arrivé à sa cible"
        return "autre"

    def _gaps(self, field, ball, now_s) -> None:
        for p in field:
            intention = self.intentions.get(p.name)
            if intention is None or intention.role != "replacement" or intention.situation not in WITHOUT_BALL:
                continue
            place = self.bloc.reference(p, ball.position, intention.situation, now_s)
            rating = effective_rating(p, "Positioning")
            band = self.placement.setdefault(_positioning_band(rating), [0, 0.0])
            band[0] += 1
            band[1] += p.position.distance_to(place)
            if intention.action != "se replacer":
                continue
            error = self.bloc.error_at(p, now_s)
            self.gaps.append((round(intention.target.distance_to(place), 2),
                              round(error.length(), 2) if error else 0.0, int(p.name in getattr(self.bloc, "holds", {}))))

    def result(self) -> dict:
        return {"secondes": round(self.player_s, 1),
                "rôles par cause": dict(self.role_causes),
                "allers-retours par cause": dict(self.reversal_causes),
                "paires par cause": {"|".join(k): v for k, v in self.role_pairs_by_cause.items()},
                "sauts de cible par cause": dict(self.jump_causes),
                "sauts de cible par poste": dict(self.jump_poste),
                "secondes par poste": {k: round(v, 1) for k, v in self.poste_s.items()},
                "arrêts par cause": dict(self.stop_causes),
                "arrêts par rôle": {"|".join(k): v for k, v in self.stop_roles.items()},
                "écarts": self.gaps, "trace": self.trace, "placement effectif": self.placement,
                "A1 pas-attaquant dangereux": self.dangerous_steps,
                "A1 sans marqueur": dict(self.unmarked),
                "A1 sans marqueur par poste": {"|".join(k): v for k, v in self.unmarked_poste.items()},
                "A1 sans marqueur par phase": {"|".join(k): v for k, v in self.unmarked_phase.items()},
                "A1 bascules": {"|".join(k): v for k, v in self.flips.items()},
                "A1 rôle de l'ancien marqueur": {"|".join(k): v for k, v in self.old_marker_role.items()},
                "A1 périodes": {"|".join(k): v for k, v in self.spell_lengths.items()},
                "A1 suivi pas-receveur": self.follow_steps,
                "A1 suivi bascules": {"|".join(k): v for k, v in self.follow_flips.items()},
                "A1 suivi rôle de l'ancien suiveur": {"|".join(k): v for k, v in self.follow_old_role.items()},
                "A1 suivi reprise après": dict(self.follow_lengths),
                "A1 suivi lâché par phase": {"|".join(k): v for k, v in self.follow_phase.items()},
                "L113 rayon, cause et marge": {"|".join(k): v for k, v in self.radius_causes.items()},
                "L113 rayon, cause et dépassement": {"|".join(k): v for k, v in self.radius_excess.items()},
                "inv temps": {"|".join(k): v for k, v in self.inv_time.items()},
                "inv changements": {"|".join(k): v for k, v in self.inv_changes.items()},
                "inv allers-retours": {"|".join(k): v for k, v in self.inv_reversals.items()},
                "inv arrêts": {"|".join(k): v for k, v in self.inv_stops.items()},
                "inv pas": {"|".join(k): v for k, v in self.inv_steps.items()},
                "inv discontinuités": {f"{k[0]}|{k[1]}|{k[2]:g}": v for k, v in self.inv_disc.items()},
                "inv paires": {"|".join(k): v for k, v in self.inv_pairs.items()},
                "L118a événements": dict(self.ev_count),
                **{f"L118a {name}": {"|".join(k): v for k, v in counter.items()}
                   for name, counter in (("changements", self.ev_changes), ("départs repris", self.ev_undone),
                                         ("retours", self.ev_returns), ("départs repris 2 s", self.ev_undone2),
                                         ("retours 2 s", self.ev_returns2), ("délais", self.ev_delays),
                                         ("paires", self.ev_pairs))}}


def play(i: int, duration_minutes: float = 90.0) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    real_think, real_update = match.think, bloc_module.Bloc.update
    real_defense = defense_module.DefensiveRoles.update
    roles = defense_module.DefensiveRoles
    real_lu, real_covers, real_comp = roles._leaves_uncovered, roles._covers, roles._compensate
    real_avoid = match.avoid_teammates
    match.think = probe.think(real_think)
    bloc_module.Bloc.update = probe.bloc_update(real_update)
    defense_module.DefensiveRoles.update = probe.defense_update(real_defense)
    roles._leaves_uncovered, roles._covers = probe.leaves_uncovered(real_lu), probe.covers(real_covers)
    roles._compensate = probe.compensate(real_comp)
    match.avoid_teammates = probe.avoid(real_avoid)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes, observer=probe)
    finally:
        match.think, bloc_module.Bloc.update = real_think, real_update
        defense_module.DefensiveRoles.update = real_defense
        roles._leaves_uncovered, roles._covers, roles._compensate = real_lu, real_covers, real_comp
        match.avoid_teammates = real_avoid
    out = {"match": i, "affiche": f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}",
           "empreinte": fingerprint(trace), **probe.result()}
    if i != 0:
        out["trace"] = []
    del trace
    return out


def _share(counter: Counter, minutes: float) -> dict:
    total = sum(counter.values()) or 1
    return {k: f"{v / total:.1%} ({v / minutes:.2f}/min)" for k, v in counter.most_common()}


def analyse(results: list[dict]) -> dict:
    out: dict = {"matchs": len(results)}
    minutes = sum(m["secondes"] for m in results) / 60.0 or 1.0
    out["minutes-joueur sans ballon"] = round(minutes)
    for key, label in (("rôles par cause", "changements de rôle, par cause (part, par joueur et par minute)"),
                       ("allers-retours par cause", "allers-retours en 2 s, par cause"),
                       ("sauts de cible par cause", "sauts de cible de plus de 1 m en un pas, même rôle, par cause"),
                       ("arrêts par cause", "arrêts, par ce qui les précède"),
                       ("arrêts par rôle", "arrêts, par rôle et action")):
        total = Counter()
        for m in results:
            total.update(m[key])
        out[label] = _share(total, minutes)
    pairs = Counter()
    for m in results:
        pairs.update(m["paires par cause"])
    out["changements de rôle les plus fréquents (cause | rôle quitté | rôle pris)"] = {
        k: v for k, v in pairs.most_common(15)}
    out.update(_analyse_a1(results))
    out.update(_analyse_invariants(results))
    out.update(_analyse_l118a(results, minutes))
    bands: dict[str, list[float]] = {}
    for m in results:
        for band, (steps, total) in m.get("placement effectif", {}).items():
            acc = bands.setdefault(band, [0, 0.0])
            acc[0] += steps
            acc[1] += total
    if bands:
        steps = sum(b[0] for b in bands.values())
        out["placement effectif : distance joueur - référence du bloc, rôle replacement (m)"] = {
            "relevés": steps, "moyenne": round(sum(b[1] for b in bands.values()) / steps, 3),
            **{f"Positioning {k}": round(bands[k][1] / bands[k][0], 3) for k in POSITIONING_BANDS if k in bands}}
    gaps = [g for m in results for g in m["écarts"]]
    if gaps:
        out["écart cible-place en replacement (m)"] = {
            "relevés": len(gaps), "moyenne": round(statistics.fmean(g[0] for g in gaps), 2),
            "erreur de Positioning (norme moyenne)": round(statistics.fmean(g[1] for g in gaps), 2),
            "part avec point tenu": f"{sum(g[2] for g in gaps) / len(gaps):.1%}",
            "moyenne sans point tenu": round(statistics.fmean([g[0] for g in gaps if not g[2]] or [0.0]), 2),
            "moyenne avec point tenu": round(statistics.fmean([g[0] for g in gaps if g[2]] or [0.0]), 2)}
    return out


def _positioning_band(rating: float) -> str:
    return POSITIONING_BANDS[0] if rating < 50.0 else POSITIONING_BANDS[1] if rating < 70.0 else POSITIONING_BANDS[2]


def _sum(results: list[dict], key: str) -> Counter:
    total = Counter()
    for m in results:
        total.update(m.get(key, {}))
    return total


def _analyse_a1(results: list[dict]) -> dict:
    steps = sum(m.get("A1 pas-attaquant dangereux", 0) for m in results)
    unmarked = _sum(results, "A1 sans marqueur")
    if not steps:
        return {}
    out = {"A1 : pas-attaquant dans les 25 m": steps,
           "A1 : pas-receveur suivi (pressing d'équipe, hors des 25 m)":
               sum(m.get("A1 suivi pas-receveur", 0) for m in results),
           "A1 : sans marqueur, par raison (part des pas-attaquant dans les 25 m)": {
               k: f"{v / steps:.1%}" for k, v in unmarked.most_common()}}
    for key, label in (("A1 bascules", "A1 : bascules marqué / non marqué (attaquant resté dans les 25 m), par raison"),
                       ("A1 rôle de l'ancien marqueur", "A1 : attaquant lâché, raison | rôle pris par l'ancien marqueur"),
                       ("A1 périodes", "A1 : périodes sans marqueur (raison du premier pas | durée)"),
                       ("A1 sans marqueur par poste", "A1 : sans marqueur, poste de l'attaquant | raison"),
                       ("A1 sans marqueur par phase", "A1 : sans marqueur, phase du ballon | raison"),
                       ("A1 suivi bascules", "A1 : suivi du pressing d'équipe, receveur lâché ou repris, par raison"),
                       ("A1 suivi rôle de l'ancien suiveur",
                        "A1 : suivi lâché, raison | rôle pris par l'ancien suiveur"),
                       ("A1 suivi reprise après", "A1 : suivi repris après un lâcher, durée du lâcher"),
                       ("A1 suivi lâché par phase", "A1 : suivi lâché, phase du ballon | raison"),
                       ("L113 rayon, cause et marge",
                        "L113 : lâcher au rayon (centre du moteur), cause | dépassement comparé à la marge du titulaire"),
                       ("L113 rayon, cause et dépassement", "L113 : lâcher au rayon, cause | dépassement du rayon")):
        total = _sum(results, key)
        n = sum(total.values()) or 1
        out[label] = {k: f"{v / n:.1%} ({v})" for k, v in total.most_common(16)}
    return out


def _analyse_l118a(results: list[dict], minutes: float) -> dict:
    """L118a : sous-causes (début de passe, fin de passe, changement de porteur), jeu contre va-et-vient.
    Va-et-vient d'une sous-cause = (départs repris dans le délai de réaction du joueur + retours dans ce délai) / ses
    changements de rôle (critère déclaré avant la série ; déclenchement de `L118b` à 25 % pour la sous-cause dominante)."""
    changes = _sum(results, "L118a changements")
    if not changes:
        return {}
    parts = {name: _sum(results, f"L118a {name}") for name in
             ("départs repris", "retours", "départs repris 2 s", "retours 2 s", "délais")}
    matches = len(results)
    total_all = sum(changes.values())

    def table(select, group_of):
        rows: dict = {}
        for key, n in changes.items():
            event, cause, moment = key.split("|")
            if not select(cause, moment):
                continue
            g = group_of(event, moment)
            acc = rows.setdefault(g, Counter())
            acc["n"] += n
            for name, c in parts.items():
                acc[name] += c.get(key, 0)
        total = sum(acc["n"] for acc in rows.values()) or 1
        out = {}
        for g, acc in sorted(rows.items(), key=lambda kv: -kv[1]["n"]):
            n = acc["n"]
            out[g] = (f"{n / total:.1%} ({n / minutes:.2f}/min ; {n / total_all:.1%} de tous) ; va-et-vient au délai "
                      f"de réaction {(acc['départs repris'] + acc['retours']) / n:.1%} (départs repris "
                      f"{acc['départs repris'] / n:.1%}, retours {acc['retours'] / n:.1%}) ; à 2 s "
                      f"{(acc['départs repris 2 s'] + acc['retours 2 s']) / n:.1%} ; délai moyen "
                      f"{acc['délais'] / n / 100:.2f} s")
        return out

    events = _sum(results, "L118a événements")
    pairs = _sum(results, "L118a paires")
    return {
        "L118a : cause « ballon », paires les plus fréquentes (sous-cause | départ ou retour | rôle quitté | rôle pris)":
            {k: f"{v / minutes:.3f}/min" for k, v in pairs.most_common(30)},
        "L118a : événements du ballon par match": {k: round(v / matches, 1) for k, v in events.most_common()},
        "L118a : changements de rôle de cause « ballon », par sous-cause": table(
            lambda c, m: c == "ballon", lambda e, m: _event_group(e)),
        "L118a : changements de rôle de cause « ballon », par événement": table(
            lambda c, m: c == "ballon", lambda e, m: e),
        "L118a : tous les changements de rôle au pas d'un événement, par sous-cause": table(
            lambda c, m: True, lambda e, m: _event_group(e)),
        "L118a : tous les changements de rôle, à la perte (5 s) ou jeu installé, par sous-cause": table(
            lambda c, m: True, lambda e, m: f"{m} | {_event_group(e)}"),
    }


def _analyse_invariants(results: list[dict]) -> dict:
    time_s = _sum(results, "inv temps")
    changes, reversals = _sum(results, "inv changements"), _sum(results, "inv allers-retours")
    stops, steps, disc = _sum(results, "inv arrêts"), _sum(results, "inv pas"), _sum(results, "inv discontinuités")
    rows = {}
    for key, seconds in sorted(time_s.items(), key=lambda kv: -kv[1]):
        minutes = seconds / 60.0
        if minutes < 100.0:
            continue
        n = steps.get(key, 0) or 1
        rows[key] = (f"{minutes:.0f} min-joueur ; par minute : rôle quitté {changes.get(key, 0) / minutes:.2f}, "
                     f"allers-retours {reversals.get(key, 0) / minutes:.2f}, arrêts {stops.get(key, 0) / minutes:.2f}, "
                     + ", ".join(f"cible ≥ {level:g} m/s {disc.get(f'{key}|{level:g}', 0) / minutes:.2f} "
                                 f"({disc.get(f'{key}|{level:g}', 0) / n:.1%} des pas)" for level in DISCONTINUITY_MPS))
    pairs = _sum(results, "inv paires")
    return {"invariants par rôle (équipe | rôle), discontinuité hors mouvement légitime": rows,
            "équipe en possession hors porteur : changements de rôle les plus fréquents": {
                k: v for k, v in pairs.most_common(40) if k.startswith("possession|")}}


def _load(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)["matchs"]


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=10)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--json")
    parser.add_argument("--analyse")
    parser.add_argument("--trace")
    args = parser.parse_args(argv)
    if args.analyse:
        _print(analyse(_load(args.analyse)))
        return
    if args.trace:
        for row in next((m["trace"] for m in _load(args.trace) if m["trace"]), []):
            print(*row, sep="\t")
        return
    check_series(args.debut, args.matchs)
    workers = max(1, min(args.processus, args.matchs))
    expected = args.matchs * SECONDS_PER_MATCH / (1 if workers == 1 else workers * PARALLEL_EFFICIENCY) / 60.0
    print(f"{args.matchs} matchs, {workers} processus : environ {expected:.0f} min", flush=True)
    started = time.perf_counter()
    indices = range(args.debut, args.debut + args.matchs)
    if workers == 1:
        results = [play(i) for i in indices]
    else:
        with ProcessPoolExecutor(workers) as pool:
            results = list(pool.map(play, indices))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump({"matchs": results}, f, ensure_ascii=False)
    out = analyse(results)
    out["durée (min)"] = round((time.perf_counter() - started) / 60.0, 1)
    _print(out)


if __name__ == "__main__":
    main(sys.argv[1:])
