r"""Courses des suiveurs du pressing d'équipe (V2, ticket v2-realisme/L08c, sonde d'entrée, DEC-074), moteur inchangé.

Lecture seule. Enveloppes qui rendent le résultat du moteur tel quel : `DefensiveRoles.update` (garde l'instance du
match), `DefensiveRoles._counter_press` et `DefensiveRoles.start_team_press` (nature de l'épisode). Aucun tirage.

À chaque changement de porteur (joueur de champ ou gardien, ballon tenu) pendant un pressing d'équipe actif de l'équipe
qui défend (`trigger_until` dans le futur), pour chaque suiveur engagé (`follows` vrai, joueur de champ) : receveurs
proches = adversaires de champ, porteur exclu, à `FOLLOW_M` ou moins du nouveau porteur. Course de la règle de DEC-074 :
temps d'arrivée du suiveur (`defense.arrival_time_s`, énergie incluse) à son point de marquage côté ballon (à
`marking_distance_m` du receveur, vers le porteur), contre temps de vol de la passe du porteur au receveur
(`freinage.travel_time_s` à `possession.launch_speed_mps` ; `None` : le ballon s'arrête avant, course gagnée). Le
receveur retenu est celui que le suiveur suivait (`followed`) s'il est encore proche, sinon celui où sa marge est la
meilleure. Relevés : marge (vol moins arrivée), famille de poste, fatigue (vitesse atteignable rapportée à la pointe de
Pace), minute, nature de l'épisode (contre-pressing ou déclencheur).

Critère (b) du `L163` (DEC-076) : à chaque pas, ballon tenu par un adversaire, presseur attribué (rôle `PRESSEUR` de
`DefensiveRoles.assignments`) : temps de pressing et changements de presseur pour un même porteur, par minute de
pressing ; taille du groupe de candidats au pressing (`DefensiveRoles._press_pool`, témoin).

Fin d'épisode simulée par la règle : premier changement de porteur de l'épisode où aucun suiveur engagé ne gagne sa
course (durée depuis le début de l'épisode), ou récupération, sinon fin du pressing actuel (5 s).

Moteur qui porte une sortie par condition (`DefensiveRoles.pressing_since` : règle DEC-074 essayée au `L08c`, retirée
par DEC-079 ; gardé pour la mesure d'une règle future) : plus de simulation ;
la durée est celle du moteur (fin lue quand l'équipe quitte `pressing_since` : récupération si elle tient le ballon,
sinon course perdue par tous ; épisodes ouverts au coup de sifflet : « fin du match »). Critère C2 : juste après chaque
`update` où l'équipe qui presse joue ses courses sur un nouveau porteur, chaque suiveur à qui le moteur attribue un
marquage d'un receveur proche du porteur est recompté par la course de cette sonde (marge non positive : violation).
Analyse : médiane, quartiles, 95e centile des durées, part au-delà de 10 s (seuil de C3, DEC-078).

Mode contrefactuel (`--contrefactuel`, ticket v2-realisme/L169, DEC-121) : la sonde ne se contente plus de lire, elle
rejoue dans son propre processus la règle de sortie DEC-074 du `L08c` (retirée par DEC-079, jamais commitée), texte repris
tel quel de la transcription de session du 17/12/2026 et substitué à `DefensiveRoles.update` et `start_team_press` ;
`v2engine/` n'est pas modifié et n'importe jamais ce module. Ce mode n'est pas une référence du moteur : une reprise de
la règle repart de la proposition validée, pas d'ici. Il relève en plus la chronologie de chaque épisode (temps ballon
tenu, libre, jeu arrêté ; plus longue possession ; changements de porteur sans receveur proche, sans suiveur engagé,
avec une course gagnée, perdus par tous ; temps de marquage réel) et classe chaque épisode de plus de 10 s par sa
cause dominante (`cause`, règle du ticket `L169`, écrite avant la série).

Option `--arret-de-jeu` (avec `--contrefactuel`, palier d'entrée du ticket v2-realisme/L170, DEC-122, partie (a)) : la
règle rejouée est complétée par la fin de l'épisode de pressing d'équipe dès que le ballon est mort (`ball.restart` non
nul) ; le reste du texte du `L08c` est inchangé. Fin d'épisode relevée « arrêt de jeu ».

Usage (PC) :
  relevé : .venv\Scripts\python.exe -m scripts.sonde_courses_pressing 10 --processus 10 --json f.json
  contrefactuel : ... -m scripts.sonde_courses_pressing 100 --processus 18 --contrefactuel --json f.json
  règle (a) du L170 : ... -m scripts.sonde_courses_pressing 100 --processus 18 --contrefactuel --arret-de-jeu --json f.json
  analyse : .venv\Scripts\python.exe -m scripts.sonde_courses_pressing --analyse f.json"""

from __future__ import annotations

import __future__
import argparse
import inspect
import json
import math
import textwrap
import random
import statistics
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)
from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts.graines_validation import check_series
from scripts.mesure_conduite_surface import _print
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint
from v2engine import defense as defense_module
from v2engine import match
from v2engine.defense import FOLLOW_M, MARQUAGE, PRESSEUR, arrival_time_s, marking_distance_m
from v2engine.freinage import travel_time_s
from v2engine.geometry import clamp_to_pitch
from v2engine.movement import max_speed_mps, reachable_speed_mps
from v2engine.possession import launch_speed_mps

SECONDS_PER_MATCH = 125.0  # PC, L159
PARALLEL_EFFICIENCY = 0.9
DEFENDERS = frozenset({"DC", "LB", "RB", "LWB", "RWB"})
MIDFIELDERS = frozenset({"MDC", "MC", "MOC", "MG", "MD"})
FATIGUE_BANDS = (0.90, 0.95, 0.98)  # vitesse atteignable / pointe : < 0,90, 0,90-0,95, 0,95-0,98, >= 0,98
LONG_S = 10.0  # épisode long : seuil de C3 (DEC-078), pas un paramètre du moteur
BOOTSTRAP_DRAWS = 2000
BOOTSTRAP_SEED = 20261218
CAUSES = ("2 ballon mort ou libre", "3 porteur qui garde", "1a aucun receveur proche", "4 pressing tenu", "5 autre")

# --- Règle DEC-074 du `L08c`, rejouée (mode contrefactuel, L169, DEC-121) : texte des modifications du 17/12/2026 ---
_L08C_FUNCTIONS = '''
def wins_follow_race(follower, receiver, holder):
    pass_m = holder.position.distance_to(receiver.position)
    flight = travel_time_s(pass_m, launch_speed_mps(pass_m))
    if flight is None:
        return True
    spot = _goal_side(receiver.position, holder.position, marking_distance_m(follower))
    return arrival_time_s(follower, spot) < flight


def start_team_press(self, team, players, now_s, excluded=frozenset()):
    self.pressing_since[team] = now_s
    self.press_carrier.pop(team, None)
    self.followed = {}
    for p in players:
        if p.team == team:
            self.follows[p.name] = p.name not in excluded and DEFENSE.random() < follow_probability(p)
            self.reach.pop(p.name, None)


def _end_team_press(self, team, players):
    del self.pressing_since[team]
    self.press_carrier.pop(team, None)
    for p in players:
        if p.team == team:
            self.reach.pop(p.name, None)
            self.followed.pop(p.name, None)


def _play_races(self, team, holder, players):
    self.press_carrier[team] = holder.name
    receivers = [p for p in players if p.team == holder.team and p.name != holder.name and p.poste != "GK"
                 and p.position.distance_to(holder.position) <= FOLLOW_M]
    followers = [p for p in players if p.team == team and p.poste != "GK" and self.follows.get(p.name)]
    names = {r.name for r in receivers}
    for f in followers:
        won = frozenset(r.name for r in receivers if wins_follow_race(f, r, holder))
        kept = self.followed.get(f.name)
        if kept in names:
            won = won & {kept}
        self.reach[f.name] = won
        if not won:
            self.followed.pop(f.name, None)
    if receivers and not any(self.reach[f.name] for f in followers):
        self._end_team_press(team, players)
'''

_L08C_UPDATE_EDITS = (
    ("""        self._watch_triggers(players, ball, holder, now_s, situations)  # le vrai porteur, même pendant une passe
        previous = self.holders""",
     """        self._watch_triggers(players, ball, holder, now_s, situations)  # le vrai porteur, même pendant une passe
        if holder is not None:  # sortie du pressing d'équipe par condition (L08c) : récupération, ou courses jouées
            for pressing in list(self.pressing_since):
                if holder.team == pressing:
                    self._end_team_press(pressing, players)
                elif self.press_carrier.get(pressing) != holder.name:
                    self._play_races(pressing, holder, players)
        previous = self.holders"""),
    ("""        if self.trigger_until.get(team, 0.0) > now_s:  # pressing d'équipe : les partenaires proches suivent (Teamwork)""",
     """        if team in self.pressing_since:  # pressing d'équipe : les partenaires proches suivent (Teamwork)"""),
    ("""                followers = [p for p in free if self.follows.get(p.name)]
                if not followers:
                    break
""",
     """                followers = [p for p in free if self.follows.get(p.name)]
                if not followers:
                    break
                # seulement les receveurs qu'il gagne à la course depuis le porteur (L08c, DEC-074)
                followers = [p for p in followers if p.name not in self.reach or receiver.name in self.reach[p.name]]
"""),
)

# Partie (a) de DEC-122 (palier d'entrée du `L170`) : l'épisode se termine dès que le ballon est mort.
_L170_EDIT = (
    """        if holder is not None:  # sortie du pressing d'équipe par condition (L08c) : récupération, ou courses jouées
""",
    """        if ball.restart is not None:  # arrêt de jeu : fin de l'épisode de pressing d'équipe (L170, DEC-122, partie (a))
            for pressing in list(self.pressing_since):
                self._end_team_press(pressing, players)
        if holder is not None:  # sortie du pressing d'équipe par condition (L08c) : récupération, ou courses jouées
""")


def install_dec074(arret_de_jeu: bool = False) -> dict:
    """Substitue la règle du `L08c` dans ce processus (mode contrefactuel) ; rend ce qu'il faut pour la retirer.
    `arret_de_jeu` : la complète par la partie (a) de DEC-122 (fin de l'épisode au ballon mort, palier du `L170`)."""
    cls = defense_module.DefensiveRoles
    saved = {"update": cls.update, "start_team_press": cls.start_team_press, "__init__": cls.__init__}
    source = inspect.getsource(saved["update"])
    for old, new in _L08C_UPDATE_EDITS:
        if source.count(old) != 1:
            raise RuntimeError("moteur différent de celui du L08c : substitution impossible")
        source = source.replace(old, new)
    if arret_de_jeu:
        old, new = _L170_EDIT
        if source.count(old) != 1:
            raise RuntimeError("règle du L08c introuvable : partie (a) du L170 impossible à ajouter")
        source = source.replace(old, new)
    source = textwrap.dedent(source)
    namespace = vars(defense_module)
    namespace.setdefault("travel_time_s", travel_time_s)
    namespace.setdefault("launch_speed_mps", launch_speed_mps)
    flags = __future__.annotations.compiler_flag
    local: dict = {}
    exec(compile(_L08C_FUNCTIONS + "\n" + source, "<regle L08c>", "exec", flags=flags, dont_inherit=True), namespace,
         local)
    namespace["wins_follow_race"] = local["wins_follow_race"]
    real_init = saved["__init__"]

    def init(self, *args, **kwargs):
        real_init(self, *args, **kwargs)
        self.pressing_since, self.press_carrier, self.reach = {}, {}, {}
    cls.__init__ = init
    cls.update = local["update"]
    cls.start_team_press = local["start_team_press"]
    cls._end_team_press = local["_end_team_press"]
    cls._play_races = local["_play_races"]
    return saved


def remove_dec074(saved: dict) -> None:
    cls = defense_module.DefensiveRoles
    for name, value in saved.items():
        setattr(cls, name, value)
    for name in ("_end_team_press", "_play_races"):
        if name in vars(cls):
            delattr(cls, name)
    vars(defense_module).pop("wins_follow_race", None)


def cause(ep: dict) -> str:
    """Cause dominante d'un épisode long (ticket L169, règle écrite avant la série), dans cet ordre."""
    duration = ep["duration"]
    if duration <= 0.0:
        return CAUSES[4]
    if ep["dead_s"] + ep["loose_s"] >= 0.5 * duration:
        return CAUSES[0]
    if ep["changes"] == 0 or ep["longest_s"] >= 0.5 * duration:
        return CAUSES[1]
    if ep["races_none"] + ep["races_won"] + ep["races_lost"] + ep["races_nofollower"] == 0:
        return CAUSES[4]
    if ep["races_none"] >= ep["races_won"]:
        return CAUSES[2]
    return CAUSES[3]


def _family(poste: str) -> str:
    return "défenseur" if poste in DEFENDERS else "milieu" if poste in MIDFIELDERS else "attaquant"


def _band(ratio: float) -> str:
    labels = ("< 0,90", "0,90-0,95", "0,95-0,98", ">= 0,98")
    for limit, label in zip(FATIGUE_BANDS, labels):
        if ratio < limit:
            return label
    return labels[-1]


def _marking_spot(receiver, holder, distance: float):
    """Point de marquage côté ballon : à `distance` du receveur, vers le porteur (même construction que le moteur)."""
    to_holder = holder.position - receiver.position
    if to_holder.length() < 1e-9:
        return receiver.position
    return clamp_to_pitch(receiver.position + to_holder.normalized() * min(distance, to_holder.length()))


class Probe:
    def __init__(self) -> None:
        self.defense = None
        self.kind_next = "déclencheur"
        self.last_holder: str | None = None
        self.episodes: dict[str, dict] = {}  # équipe qui presse -> épisode ouvert
        # (minute, famille, fatigue, marge, nature, suivait déjà, ballon s'arrête avant, distance au point, vol)
        self.races: list[tuple] = []
        self.closed: list[tuple] = []  # (nature, durée simulée, fin, changements de porteur, durée actuelle)
        self.no_receiver = 0
        self.press_s = 0.0  # temps de pressing (porteur adverse, presseur attribué)
        self.press_changes = 0  # changements de presseur, même porteur
        self.last_press: tuple[str, str] | None = None  # (porteur, presseur) au pas précédent
        self.last_t: float | None = None
        self.pools: list[int] = []  # taille du groupe de candidats au pressing
        self.c2_checked = 0  # C2 (L08c) : marquages de suiveurs vérifiés au changement de porteur
        self.c2_violations = 0
        self.now_s = 0.0
        self.long_episodes: list[dict] = []  # chronologie des épisodes de plus de LONG_S (mode contrefactuel)
        self.holder_since: float | None = None

    def defense_update(self, real):
        probe = self

        def wrapped(self, players, ball, *args, **kwargs):
            probe.defense = self
            before = dict(getattr(self, "press_carrier", {}))
            pressing_before = set(getattr(self, "pressing_since", ()))
            out = real(self, players, ball, *args, **kwargs)
            if hasattr(self, "pressing_since"):
                probe._check_c2(self, players, ball, before)
                probe._races_played(self, players, ball, before, pressing_before)
            return out
        return wrapped

    def _check_c2(self, d, players, ball, before: dict) -> None:
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        if holder is None:
            return
        team = "away" if holder.team == "home" else "home"
        if team not in d.pressing_since or d.press_carrier.get(team) != holder.name \
                or before.get(team) == holder.name:
            return
        by_name = {p.name: p for p in players}
        for name, a in d.assignments.items():
            f, r = by_name.get(name), by_name.get(a.mate)
            if a.role != MARQUAGE or not d.follows.get(name) or d.followed.get(name) != a.mate or f is None \
                    or r is None or r.poste == "GK" or r.position.distance_to(holder.position) > FOLLOW_M:
                continue
            pass_m = holder.position.distance_to(r.position)
            flight = travel_time_s(pass_m, launch_speed_mps(pass_m))
            self.c2_checked += 1
            if flight is not None and flight - arrival_time_s(f, _marking_spot(r, holder, marking_distance_m(f))) <= 0.0:
                self.c2_violations += 1

    def _races_played(self, d, players, ball, before: dict, pressing_before: set) -> None:
        """Chronologie (L169) : pour chaque équipe dont le moteur vient de jouer les courses sur un nouveau porteur."""
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        if holder is None:
            return
        team = "away" if holder.team == "home" else "home"
        ep = self.episodes.get(team)
        if ep is None or team not in pressing_before or before.get(team) == holder.name:
            return
        receivers = [p for p in players if p.team == holder.team and p.name != holder.name and p.poste != "GK"
                     and p.position.distance_to(holder.position) <= FOLLOW_M]
        followers = [p for p in players if p.team == team and p.poste != "GK" and d.follows.get(p.name)]
        if not receivers:
            ep["races_none"] += 1
        elif not followers:
            ep["races_nofollower"] += 1
        elif any(d.reach.get(f.name) for f in followers):
            ep["races_won"] += 1
        else:
            ep["races_lost"] += 1

    def counter_press(self, real):
        probe = self

        def wrapped(self, *args, **kwargs):
            probe.kind_next = "contre-pressing"
            try:
                return real(self, *args, **kwargs)
            finally:
                probe.kind_next = "déclencheur"
        return wrapped

    def press_pool(self, real):
        probe = self

        def wrapped(*args, **kwargs):
            out = real(*args, **kwargs)
            probe.pools.append(len(out))
            return out
        return wrapped

    def start_team_press(self, real):
        probe = self

        def wrapped(self, team, players, now_s, *args, **kwargs):
            out = real(self, team, players, now_s, *args, **kwargs)
            probe._open(team, now_s, math.inf if hasattr(self, "pressing_since") else self.trigger_until[team])
            return out
        return wrapped

    def _open(self, team: str, now_s: float, until: float) -> None:
        old = self.episodes.get(team)
        if old is not None:
            self._close(team, now_s, "relancé")
        self.episodes[team] = {"kind": self.kind_next, "t0": now_s, "until": until, "end": None, "changes": 0,
                               "dead_s": 0.0, "loose_s": 0.0, "held_s": 0.0, "longest_s": 0.0, "marking_s": 0.0,
                               "races_none": 0, "races_nofollower": 0, "races_won": 0, "races_lost": 0}

    def _close(self, team: str, now_s: float, why: str) -> None:
        ep = self.episodes.pop(team)
        actual = min(now_s, ep["until"]) - ep["t0"]
        simulated, reason = (ep["end"], "course perdue par tous") if ep["end"] is not None else (actual, why)
        self.closed.append((ep["kind"], simulated, reason, ep["changes"], actual))
        if actual > LONG_S and self.defense is not None and hasattr(self.defense, "pressing_since"):
            held = self.holder_since
            if held is not None:  # possession encore en cours à la fin de l'épisode
                ep["longest_s"] = max(ep["longest_s"], now_s - max(held, ep["t0"]))
            record = {k: ep[k] for k in ("kind", "changes", "dead_s", "loose_s", "held_s", "longest_s", "marking_s",
                                         "races_none", "races_nofollower", "races_won", "races_lost")}
            record.update(duration=actual, end=reason)
            record["cause"] = cause(record)
            self.long_episodes.append(record)

    def __call__(self, now_s: float, players, ball, scoring_team) -> None:
        d = self.defense
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        dt = 0.0 if self.last_t is None else now_s - self.last_t
        self.last_t = now_s
        presser = None
        if d is not None and holder is not None:
            presser = next((n for n, a in d.assignments.items() if a.role == PRESSEUR and a.mate == holder.name), None)
        if presser is not None:
            self.press_s += dt
            if self.last_press is not None and self.last_press[0] == holder.name and self.last_press[1] != presser:
                self.press_changes += 1
            self.last_press = (holder.name, presser)
        else:
            self.last_press = None
        self.now_s = now_s
        conditional = d is not None and hasattr(d, "pressing_since")
        if conditional:
            self._chronology(d, players, ball, holder, now_s, dt)
        for team in list(self.episodes):
            ep = self.episodes[team]
            if holder is not None and holder.team == team:
                self._close(team, now_s, "récupération")
            elif conditional and team not in d.pressing_since:
                self._close(team, now_s, "arrêt de jeu" if ball.restart is not None else "course perdue par tous")
            elif now_s >= ep["until"]:
                self._close(team, ep["until"], "fin des 5 s")
        if holder is None or holder.name == self.last_holder:
            return
        self.last_holder = holder.name
        team = "away" if holder.team == "home" else "home"
        ep = self.episodes.get(team)
        if d is None or ep is None or ep["end"] is not None:
            return
        ep["changes"] += 1
        receivers = [p for p in players if p.team == holder.team and p.name != holder.name and p.poste != "GK"
                     and p.position.distance_to(holder.position) <= FOLLOW_M]
        followers = [p for p in players if p.team == team and p.poste != "GK" and d.follows.get(p.name)]
        if not receivers:
            self.no_receiver += 1
            return
        any_win = False
        for f in followers:
            distance = marking_distance_m(f)
            best = None
            for r in receivers:
                pass_m = holder.position.distance_to(r.position)
                flight = travel_time_s(pass_m, launch_speed_mps(pass_m))
                spot = _marking_spot(r, holder, distance)
                arrive = arrival_time_s(f, spot)
                margin = math.inf if flight is None else flight - arrive
                was = d.followed.get(f.name) == r.name
                key = (was, margin)
                if best is None or key > best[0]:
                    best = (key, margin, was, flight is None, f.position.distance_to(spot), flight)
            _, margin, was, stops, gap, flight = best
            any_win |= margin > 0.0
            ratio = reachable_speed_mps(f) / max_speed_mps(f.pace)
            self.races.append((now_s / 60.0, _family(f.poste), ratio, None if math.isinf(margin) else margin,
                               ep["kind"], was, stops, gap, flight))
        if followers and not any_win and not conditional:
            ep["end"] = now_s - ep["t0"]

    def _chronology(self, d, players, ball, holder, now_s: float, dt: float) -> None:
        """Temps ballon tenu, libre, jeu arrêté ; plus longue possession ; temps de marquage réel (L169)."""
        name = holder.name if holder is not None else None
        if name != getattr(self, "_holder_name", None):
            if self.holder_since is not None:
                for ep in self.episodes.values():
                    ep["longest_s"] = max(ep["longest_s"], now_s - max(self.holder_since, ep["t0"]))
            self.holder_since = now_s if name is not None else None
            self._holder_name = name
        for team, ep in self.episodes.items():
            if ball.restart is not None:
                ep["dead_s"] += dt
            elif holder is None:
                ep["loose_s"] += dt
            else:
                ep["held_s"] += dt
            if any(a.role == MARQUAGE and d.follows.get(n) for n, a in d.assignments.items()
                   if any(p.name == n and p.team == team for p in players)):
                ep["marking_s"] += dt

    def result(self) -> dict:
        for team in list(self.episodes):
            self._close(team, self.now_s, "fin du match")
        return {"courses": self.races, "épisodes": self.closed, "sans receveur proche": self.no_receiver,
                "pressing (s)": self.press_s, "changements de presseur": self.press_changes,
                "groupe de presseurs": [sum(self.pools), len(self.pools)],
                "C2 vérifiés": self.c2_checked, "C2 violations": self.c2_violations,
                "épisodes longs": self.long_episodes}


def play(i: int, duration_minutes: float = 90.0, contrefactuel: bool = False, arret_de_jeu: bool = False) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    saved = install_dec074(arret_de_jeu) if contrefactuel else None
    probe = Probe()
    cls = defense_module.DefensiveRoles
    real = (cls.update, cls._counter_press, cls.start_team_press, cls._press_pool)
    cls._press_pool = staticmethod(probe.press_pool(real[3]))
    cls.update = probe.defense_update(real[0])
    cls._counter_press = probe.counter_press(real[1])
    cls.start_team_press = probe.start_team_press(real[2])
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes, observer=probe)
    finally:
        cls.update, cls._counter_press, cls.start_team_press = real[:3]
        cls._press_pool = staticmethod(real[3])
        if saved is not None:
            remove_dec074(saved)
    out = {"match": i, "affiche": f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}",
           "empreinte": fingerprint(trace), "buts": trace.home_goals + trace.away_goals, **probe.result()}
    del trace
    return out


def _ci(k: int, n: int) -> str:
    """Part k/n et son intervalle à 95 % (Wilson)."""
    if not n:
        return "n = 0"
    p, z = k / n, 1.96
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return f"{p:.1%} [{centre - half:.1%} ; {centre + half:.1%}] (n = {n})"


def _won(rows) -> str:
    return _ci(sum(1 for r in rows if r[3] is None or r[3] > 0.0), len(rows))


def _q(values: list[float], unit: str) -> str:
    if len(values) < 4:
        return f"n = {len(values)}"
    q = statistics.quantiles(values, n=4)
    return f"médiane {statistics.median(values):.2f} {unit}, quartiles {q[0]:.2f} / {q[2]:.2f} (n = {len(values)})"


def analyse(results: list[dict]) -> dict:
    races = [tuple(r) for m in results for r in m["courses"]]
    episodes = [tuple(e) for m in results for e in m["épisodes"]]
    out: dict = {"matchs": len(results), "buts par match": round(statistics.fmean(m["buts"] for m in results), 2),
                 "C0 : courses gagnées (suiveurs engagés, changements de porteur)": _won(races),
                 "dont le ballon s'arrête avant le receveur": _ci(sum(r[6] for r in races), len(races)),
                 "changements de porteur sans receveur proche": sum(m["sans receveur proche"] for m in results),
                 "marge vol moins arrivée (finie)": _q([r[3] for r in races if r[3] is not None], "s")}
    for kind in ("contre-pressing", "déclencheur"):
        out[f"courses gagnées, {kind}"] = _won([r for r in races if r[4] == kind])
    for lo, hi in ((0.0, 1.0), (1.0, 3.0), (3.0, 6.0), (6.0, 99.0)):
        out[f"courses gagnées, suiveur à {lo:g}-{hi:g} m de son point"] = _won([r for r in races if lo <= r[7] < hi])
    out["vol de la passe (fini)"] = _q([r[8] for r in races if r[8] is not None], "s")
    out["courses gagnées, receveur déjà suivi"] = _won([r for r in races if r[5]])
    out["courses gagnées, nouveau receveur"] = _won([r for r in races if not r[5]])
    for family in ("attaquant", "milieu", "défenseur"):
        rows = [r for r in races if r[1] == family]
        out[f"{family} : courses gagnées"] = _won(rows)
        for band in ("< 0,90", "0,90-0,95", "0,95-0,98", ">= 0,98"):
            sub = [r for r in rows if _band(r[2]) == band]
            if sub:
                out[f"{family}, fatigue {band}"] = _won(sub)
        for lo, hi in ((0, 15), (75, 95)):
            sub = [r for r in rows if lo <= r[0] < hi]
            out[f"{family}, minutes {lo}-{min(hi, 90)}"] = _won(sub)
    press_min = sum(m["pressing (s)"] for m in results) / 60.0
    changes = [m["changements de presseur"] / (m["pressing (s)"] / 60.0) for m in results if m["pressing (s)"] > 0]
    out["(b) changements de presseur par minute de pressing"] = (
        f"{sum(m['changements de presseur'] for m in results) / press_min:.2f} (moyenne des matchs "
        f"{statistics.fmean(changes):.2f} ± {1.96 * statistics.stdev(changes) / math.sqrt(len(changes)) if len(changes) > 1 else 0:.2f}"
        f" ; {press_min:.0f} min de pressing)")
    checked = sum(m.get("C2 vérifiés", 0) for m in results)
    out["C2 : suiveurs qui gardent un receveur inatteignable"] = (
        f"{sum(m.get('C2 violations', 0) for m in results)} sur {checked} marquages vérifiés au changement de porteur"
        if checked else "C2 non relevé (aucun marquage vérifié : moteur sans sortie par condition)")
    pools = [m["groupe de presseurs"] for m in results]
    out["témoin : taille moyenne du groupe de candidats au pressing"] = round(
        sum(p[0] for p in pools) / max(1, sum(p[1] for p in pools)), 3)
    for kind in ("contre-pressing", "déclencheur"):
        sub = [e for e in episodes if e[0] == kind]
        if not sub:
            continue
        out[f"épisodes {kind}"] = len(sub)
        out[f"{kind} : durée actuelle"] = _q([e[4] for e in sub], "s")
        durations = sorted(e[4] for e in sub)
        if len(durations) >= 20:
            out[f"{kind} : durée actuelle, 95e centile"] = f"{statistics.quantiles(durations, n=20)[-1]:.2f} s"
        out[f"{kind} : C3, part au-delà de 10 s"] = _ci(sum(1 for d in durations if d > 10.0), len(durations))
        out[f"{kind} : durée simulée par la règle"] = _q([e[1] for e in sub], "s")
        reasons: dict[str, int] = {}
        for e in sub:
            reasons[e[2]] = reasons.get(e[2], 0) + 1
        out[f"{kind} : fins simulées"] = {k: f"{v} ({v / len(sub):.1%})" for k, v in sorted(reasons.items())}
        out[f"{kind} : changements de porteur par épisode"] = round(statistics.fmean(e[3] for e in sub), 2)
    if any(m.get("épisodes longs") for m in results):
        out.update(analyse_causes(results))
    return out


def _bootstrap(results: list[dict], kind: str, label: str) -> str:
    """Part de `label` parmi les épisodes longs `kind`, IC à 95 % par bootstrap par match (épisodes d'un même match
    non indépendants)."""
    counts = [(sum(1 for e in m["épisodes longs"] if e["kind"] == kind and e["cause"] == label),
               sum(1 for e in m["épisodes longs"] if e["kind"] == kind)) for m in results]
    k, n = sum(c[0] for c in counts), sum(c[1] for c in counts)
    if not n:
        return "n = 0"
    rng = random.Random(BOOTSTRAP_SEED)
    shares = []
    for _ in range(BOOTSTRAP_DRAWS):
        sample = [counts[rng.randrange(len(counts))] for _ in counts]
        total = sum(c[1] for c in sample)
        if total:
            shares.append(sum(c[0] for c in sample) / total)
    shares.sort()
    lo, hi = shares[int(0.025 * len(shares))], shares[int(0.975 * len(shares)) - 1]
    return f"{k / n:.1%} [{lo:.1%} ; {hi:.1%}] ({k} sur {n})"


def analyse_causes(results: list[dict]) -> dict:
    out: dict = {}
    episodes = [e for m in results for e in m["épisodes longs"]]
    for kind in ("contre-pressing", "déclencheur"):
        sub = [e for e in episodes if e["kind"] == kind]
        if not sub:
            continue
        out[f"{kind} : épisodes de plus de {LONG_S:g} s (chronologie)"] = len(sub)
        for label in CAUSES:
            out[f"{kind}, cause {label}"] = _bootstrap(results, kind, label)
        no_race = [label for label in CAUSES[:3]]
        for m in results:
            for e in m["épisodes longs"]:
                e["_h"] = e["cause"] in no_race
        k = sum(1 for e in sub if e["_h"])
        out[f"{kind}, H : 1a + 2 + 3 (aucune course à juger)"] = _bootstrap(
            [{"épisodes longs": [dict(e, cause="H" if e["_h"] else "non") for e in m["épisodes longs"]]}
             for m in results], kind, "H") + f" ; seuil positif : part >= 66,7 % et borne basse > 50 %"
        total = sum(e["duration"] for e in sub)
        out[f"{kind} : part du temps des épisodes longs"] = {
            "jeu arrêté": f"{sum(e['dead_s'] for e in sub) / total:.1%}",
            "ballon libre": f"{sum(e['loose_s'] for e in sub) / total:.1%}",
            "ballon tenu": f"{sum(e['held_s'] for e in sub) / total:.1%}",
            "au moins un suiveur marque": f"{sum(e['marking_s'] for e in sub) / total:.1%}"}
        out[f"{kind} : changements de porteur (épisodes longs)"] = {
            "sans receveur proche (1a)": sum(e["races_none"] for e in sub),
            "sans suiveur engagé (1b, fin)": sum(e["races_nofollower"] for e in sub),
            "une course gagnée au moins": sum(e["races_won"] for e in sub),
            "toutes perdues (fin)": sum(e["races_lost"] for e in sub)}
        out[f"{kind} : plus longue possession / durée (médiane)"] = f"{statistics.median(e['longest_s'] / e['duration'] for e in sub):.2f}"
    for m in results:
        for e in m["épisodes longs"]:
            e.pop("_h", None)
    return out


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
    parser.add_argument("--contrefactuel", action="store_true",
                        help="rejoue la règle DEC-074 du L08c dans ce processus (L169, DEC-121), dépôt inchangé")
    parser.add_argument("--arret-de-jeu", action="store_true",
                        help="avec --contrefactuel : ajoute la fin de l'épisode au ballon mort (L170, DEC-122, partie (a))")
    args = parser.parse_args(argv)
    if args.arret_de_jeu and not args.contrefactuel:
        parser.error("--arret-de-jeu demande --contrefactuel")
    if args.analyse:
        _print(analyse(_load(args.analyse)))
        return
    check_series(args.debut, args.matchs)
    workers = max(1, min(args.processus, args.matchs))
    expected = math.ceil(args.matchs / workers) * SECONDS_PER_MATCH / (1 if workers == 1 else PARALLEL_EFFICIENCY) / 60.0
    print(f"{args.matchs} matchs, {workers} processus : environ {expected:.0f} min", flush=True)
    started = time.perf_counter()
    indices = range(args.debut, args.debut + args.matchs)
    if workers == 1:
        results = [play(i, contrefactuel=args.contrefactuel, arret_de_jeu=args.arret_de_jeu) for i in indices]
    else:
        with ProcessPoolExecutor(workers) as pool:
            results = list(pool.map(play, indices, [90.0] * len(indices), [args.contrefactuel] * len(indices),
                                    [args.arret_de_jeu] * len(indices)))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump({"matchs": results}, f, ensure_ascii=False)
    out = analyse(results)
    out["durée (min)"] = round((time.perf_counter() - started) / 60.0, 1)
    _print(out)


if __name__ == "__main__":
    main(sys.argv[1:])
