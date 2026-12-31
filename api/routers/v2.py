"""Route API de la V2 (docs/TRD_V2.md, D-V01) : lance un match isolé et renvoie sa trace
complète (positions à chaque instant échantillonné + buts horodatés) au frontend, qui la rejoue.
Entièrement séparée des routes V1 (`leagues.py`, `competitions.py`) -- réutilise seulement, en
lecture seule, le chargement des clubs déjà exposé par `/api/clubs` côté frontend (pas besoin
d'une route de listing dédiée ici)."""

from __future__ import annotations

import math
import threading
import unicodedata
import uuid
from dataclasses import dataclass
from functools import lru_cache
from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ligue1sim.clubs import list_perso_clubs, load_all_clubs
from ligue1sim.nations import confederation, load_national_teams
from ligue1sim.coaches import coach_name, preferred_formations
from ligue1sim.kits import CLUB_KIT, kit_for
from ligue1sim.lineup import bench, pick_best_formation
from ligue1sim.players import ATTACKER, DEFENDER, GOALKEEPER, MIDFIELDER, position_group
from ligue1sim.season import CLUBS_PATH

from v2engine.match import TICK_SECONDS, simulate_match
from v2engine.style_joueur import player_style
from v2engine.trace import MatchTrace

router = APIRouter(prefix="/v2", tags=["v2"])

# Granularité du calcul physique et sous-échantillonnage de la trace enregistrée : le pas du produit, le même que
# celui du banc de mesure (ticket v2-collectif/25, validé le 29/10/2026), et deux images par seconde pour les joueurs
# (ticket v2-correctifs-ecran/04a, validé le 16/11/2026 ; 5 im/s pèserait 86 Mo brut par match). Le ballon, lui, est
# envoyé à chaque pas (`ball_track`).
# ponytail : pas optimisé (collision O(n²), voir v2engine/match.py) -- à revoir si ça devient gênant à l'usage.
_TICK_SECONDS = TICK_SECONDS
_RECORD_EVERY = 5


class SimulateV2Request(BaseModel):
    home: str
    away: str


class PlayerSnapshotOut(BaseModel):
    name: str
    team: str
    poste: str
    x: float
    y: float
    facing: float = 0.0  # cap du corps en degrés (atan2(y, x) dans les axes du terrain ; ticket v2-realisme/07a)


class BallSnapshotOut(BaseModel):
    x: float
    y: float
    holder: str | None = None  # porteur du ballon : son nom s'affiche sous son rond
    mode: str = "sol"  # "sol" ou "aérien" (ticket v2-collectif/29) : l'écran dessine un ballon aérien plus gros, avec son ombre
    dead: bool = False  # ballon mort, en attente d'une remise en jeu : l'écran l'atténue
    z: float = 0.0  # hauteur du bas du ballon (m, au centimètre ; ticket v2-hauteur-ballon/02b1) : taille et ombre à l'écran


class BallPointOut(BaseModel):
    """Point de la piste du ballon, un par pas du moteur (0,1 s ; ticket v2-correctifs-ecran/04a). Arrondis pour le poids
    de la réponse : minute à 1e-5 (moins d'un millième de seconde), position au centimètre."""
    minute: float
    x: float
    y: float
    mode: str = "sol"
    holder: str | None = None
    dead: bool = False  # ballon mort : l'écran ne lisse pas la piste à travers une remise en jeu (ticket v2-correctifs-ecran/04b)
    z: float = 0.0  # hauteur du bas du ballon (m, au centimètre ; ticket v2-hauteur-ballon/02b1)
    # ballon tenu : écart à son porteur (m, au centimètre ; lot v2-realisme/L17), dessiné devant le joueur affiché
    lx: float = 0.0
    ly: float = 0.0


class TickOut(BaseModel):
    minute: float
    players: list[PlayerSnapshotOut]
    ball: BallSnapshotOut
    clock: float | None = None  # secondes affichées depuis le début de la période (chrono sur 90 min, format-court/01)


class GoalEventOut(BaseModel):
    minute: float
    team: str
    scorer: str | None = None  # buteur = dernier toucheur (ticket v2-realisme/19b)
    last_toucher: str | None = None
    own_goal: bool = False


class TraceEventOut(BaseModel):
    """Événement du journal (ticket v2-realisme/19b) : `cause` est l'identifiant de l'événement qui le précède."""
    id: int
    minute: float
    kind: str
    team: str | None
    player: str | None
    cause: int | None
    detail: str | None = None
    other: str | None = None


class OffsideEventOut(BaseModel):
    """Hors-jeu sifflé (ticket v2-collectif/23) : `team` est l'équipe qui le commet."""
    minute: float
    team: str
    player: str
    x: float
    y: float


class IntentionSegmentOut(BaseModel):
    """Intention d'un joueur à partir de `minute`, jusqu'au segment suivant (ADR 0001). Un segment ne commence
    que quand le rôle, l'action ou le joueur visé change, pour garder la réponse légère ; la raison n'a donc pas
    de chiffre (la distance varie à chaque instant)."""
    minute: float
    role: str
    action: str
    mate: str | None
    reason: str


class PlayerIntentionsOut(BaseModel):
    player: str
    segments: list[IntentionSegmentOut]
    # délai avant de percevoir un changement de situation de son équipe (Anticipation, ticket v2-collectif/03) :
    # la situation perçue se déduit de celle de l'équipe, sans alourdir les segments
    reaction_delay_s: float | None = None


class DecisionOut(BaseModel):
    minute: float
    player: str
    team: str
    action: str
    target: str | None
    considered: int
    best: bool
    best_kind: str | None = None  # meilleur choix factuel (ticket v2-collectif/33)
    gap: float = 0.0  # valeur perdue par rapport au meilleur choix factuel, en part de celui-ci


class SituationOut(BaseModel):
    """Changement de situation de jeu d'une équipe, valable jusqu'au changement suivant (ticket v2-collectif/03)."""
    minute: float
    team: str
    situation: str


class MatchTraceOut(BaseModel):
    home: str
    away: str
    tick_seconds: float
    home_goals: int
    away_goals: int
    goals: list[GoalEventOut]
    ticks: list[TickOut]
    intentions: list[PlayerIntentionsOut] = []
    decisions: list[DecisionOut] = []
    situations: list[SituationOut] = []
    offsides: list[OffsideEventOut] = []
    second_half_start_minute: float | None = None  # coup d'envoi de la 2e période (ticket v2-coach-et-gestion-de-match/07)
    added_minutes: list[int] = []  # temps additionnel annoncé par période (ticket v2-coach-et-gestion-de-match/03)
    events: list[TraceEventOut] = []  # journal des événements avec leurs causes (ticket v2-realisme/19b)
    ball_track: list[BallPointOut] = []  # ballon à chaque pas du moteur (ticket v2-correctifs-ecran/04a)


class MatchProgressOut(BaseModel):
    """État d'un match en cours de calcul (rejeu en direct) : seulement les images à partir de `first_tick`, les
    points du ballon à partir de `first_ball` (curseur distinct : un point par pas du moteur) et les événements du
    journal à partir de `first_event` (ticket v2-ecran-match/18), pour que chaque lecture reste légère. Intentions et
    décisions, lourdes, n'arrivent qu'une fois le match fini."""
    done: bool
    error: str | None = None
    home: str
    away: str
    tick_seconds: float
    home_goals: int
    away_goals: int
    goals: list[GoalEventOut]
    situations: list[SituationOut]
    offsides: list[OffsideEventOut]
    second_half_start_minute: float | None = None  # coup d'envoi de la 2e période (ticket v2-coach-et-gestion-de-match/07)
    added_minutes: list[int] = []  # temps additionnel annoncé par période (ticket v2-coach-et-gestion-de-match/03)
    first_tick: int
    ticks: list[TickOut]
    intentions: list[PlayerIntentionsOut] = []
    decisions: list[DecisionOut] = []
    # journal des événements (ticket v2-realisme/19b), par tranches pendant le calcul à partir de `first_event` (ticket
    # v2-ecran-match/18 : tirs, fautes, corners pour les statistiques de l'écran en direct)
    first_event: int = 0
    events: list[TraceEventOut] = []
    first_ball: int = 0
    ball_track: list[BallPointOut] = []  # piste du ballon (ticket v2-correctifs-ecran/04a)


def intention_segments(trace: MatchTrace) -> list[PlayerIntentionsOut]:
    segments: dict[str, list[IntentionSegmentOut]] = {}
    for tick in trace.ticks:
        for p in tick.players:
            if p.intention is None:
                continue
            seq = segments.setdefault(p.name, [])
            i = p.intention
            if not seq or (seq[-1].role, seq[-1].action, seq[-1].mate) != (i.role, i.action, i.mate):
                seq.append(IntentionSegmentOut(minute=tick.minute, role=i.role, action=i.action, mate=i.mate,
                                               reason=i.reason))
    return [PlayerIntentionsOut(player=name, segments=seq, reaction_delay_s=trace.reaction_delays_s.get(name))
            for name, seq in segments.items()]


def _find_club(name: str):
    """`load_all_clubs` renvoie des `ClubOption` (résumé léger pour un sélecteur) -- `.as_club()`
    donne le `Club` complet (effectif) qu'attend `simulate_match`. Une sélection nationale complète (nom exact, emoji
    drapeau compris : "🇫🇷 France") est aussi acceptée (ticket ecran-avant-match/02) : ses joueurs (18 dans le
    classeur au 02/12/2026), transposés depuis leur club avec leur profil complet, forment un `Club` comme un autre."""
    for option in load_all_clubs(CLUBS_PATH):
        if option.name == name:
            return option.as_club()
    for team in load_national_teams(CLUBS_PATH):
        if team.name == name:
            return team
    raise HTTPException(status_code=404, detail=f"Club introuvable : {name!r}")


_BENCH_SIZE = 9  # remplaçants sur la feuille de match (Ligue 1)
_GROUP_ORDER = {GOALKEEPER: 0, DEFENDER: 1, MIDFIELDER: 2, ATTACKER: 3}


class LineupPlayerOut(BaseModel):
    name: str
    poste: str
    number: int
    # style calculé au poste tenu, celui que joue le moteur (chantier v2-styles-joueurs, ticket 03)
    style: str | None = None
    style_raisons: list[str] = []


class LineupOut(BaseModel):
    """Feuille de match d'un club, telle que `simulate_match` la choisit (`pick_best_formation`, déterministe)."""
    club: str
    formation: str
    coach: str | None
    starters: list[LineupPlayerOut]
    bench: list[LineupPlayerOut]
    # couleurs de maillot (ticket v2-ecran-match/02) : principale et secondaire du kit du club, ou le gris du kit par
    # défaut quand le club n'en a pas (`known_kit` faux)
    color: str
    secondary: str
    known_kit: bool
    # maillot extérieur réel (chantier kits-maillots, KM-02), None si le club n'en a pas
    away_color: str | None = None
    away_secondary: str | None = None


def _lineup_player_out(player, number: int) -> LineupPlayerOut:
    style = player_style(player, player.poste)
    return LineupPlayerOut(name=player.name, poste=player.poste, number=number, style=style.style or None,
                           style_raisons=list(style.raisons))


def numbered_lineup(club) -> LineupOut:
    """Numéros de maillot attribués à l'affichage : gardien 1, puis de la défense à l'attaque (2 à 11), remplaçants
    à partir de 12 -- les données n'ont pas de numéros réels."""
    lineup = pick_best_formation(club)
    starters = sorted(lineup.players, key=lambda p: lineup.bands.get(p.name, _GROUP_ORDER.get(position_group(p.poste), 2)))
    subs = sorted(bench(club, lineup), key=lambda p: -p.note)
    keepers = [p for p in subs if position_group(p.poste) == GOALKEEPER][:1]  # un gardien remplaçant, s'il y en a
    subs = keepers + [p for p in subs if p not in keepers][:_BENCH_SIZE - len(keepers)]
    subs.sort(key=lambda p: _GROUP_ORDER.get(position_group(p.poste), 2))
    kit = kit_for(club.name)
    return LineupOut(
        club=club.name, formation=lineup.formation, coach=coach_name(club.name),
        color=kit.primary, secondary=kit.secondary, known_kit=club.name in CLUB_KIT,
        away_color=kit.away_primary, away_secondary=kit.away_secondary,
        starters=[_lineup_player_out(p, i) for i, p in enumerate(starters, start=1)],
        bench=[_lineup_player_out(p, i) for i, p in enumerate(subs, start=12)],
    )


@router.get("/lineup", response_model=LineupOut)
def club_lineup(club: str) -> LineupOut:  # nom en paramètre de requête : certains noms de club contiennent un « / »
    return numbered_lineup(_find_club(club))


# Catalogue des équipes de l'écran avant-match (chantier ecran-avant-match, AM-01) : groupes d'affichage dans l'ordre
# de la spec, chacun avec ses sources (championnat pour un club, confédération pour une sélection) ; le sous-groupe est
# la source elle-même (Angleterre : Premier League puis Championship).
_CLUB_GROUPS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("Angleterre", ("Premier League", "Championship")),
    ("France", ("Ligue 1",)),
    ("Belgique", ("Jupiler Pro League",)),
    ("Italie", ("Serie A",)),
    ("Pays-Bas", ("Eredivisie",)),
    ("Espagne", ("LaLiga",)),
    ("Portugal", ("Liga Portugal",)),
    ("Allemagne", ("Bundesliga",)),
    ("Autres clubs", ("Autres clubs",)),
)
_NATION_GROUPS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("Europe", ("UEFA",)),
    ("Amérique du Sud", ("CONMEBOL",)),
    ("Afrique", ("CAF",)),
    ("Asie", ("AFC",)),
    ("Amérique du Nord et centrale", ("CONCACAF",)),
    ("Océanie", ("OFC",)),
)

_REGIONAL_INDICATOR_A = 0x1F1E6  # 🇦
_BLACK_FLAG = 0x1F3F4  # 🏴, préfixe des drapeaux de subdivision (Angleterre, Écosse, Pays de Galles)
_TAG_A, _TAG_Z = 0xE0061, 0xE007A


def _flag_code(emoji: str) -> str | None:
    """Code drapeau (flagcdn) d'un emoji drapeau : "fr" pour 🇫🇷, "gb-eng" pour le drapeau anglais ; None sinon.
    Même décodage que `parseFlaggedName` (ui/src/utils/flags.js)."""
    points = [ord(c) for c in emoji]
    if len(points) == 2 and all(_REGIONAL_INDICATOR_A <= p <= _REGIONAL_INDICATOR_A + 25 for p in points):
        return "".join(chr(ord("a") + p - _REGIONAL_INDICATOR_A) for p in points)
    if points and points[0] == _BLACK_FLAG:
        code = "".join(chr(ord("a") + p - _TAG_A) for p in points[1:] if _TAG_A <= p <= _TAG_Z)
        return f"{code[:2]}-{code[2:]}" if len(code) > 2 else (code or None)
    return None


def split_flag(name: str) -> tuple[str | None, str]:
    """(code drapeau, nom sans l'emoji) : "🇫🇷 France" -> ("fr", "France") ; un nom sans emoji drapeau en tête est
    rendu tel quel, avec None ("Real Madrid" -> (None, "Real Madrid"))."""
    head, sep, rest = name.partition(" ")
    code = _flag_code(head) if sep else None
    return (code, rest) if code else (None, name)


def _sort_key(text: str) -> str:
    """Clé de tri insensible aux accents et à la casse ("Égypte" se range avec les E)."""
    return "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c)).casefold()


class TeamOut(BaseModel):
    """Une équipe proposée par l'écran avant-match. `name` est l'identifiant envoyé au moteur, `display_name` le nom
    affiché (sans emoji drapeau). Pas de force (`strength`) : exclue de l'écran par le propriétaire."""
    kind: Literal["club", "nation"]
    name: str
    display_name: str
    group: str
    subgroup: str
    color: str
    secondary: str
    known_kit: bool
    flag_code: str | None = None


def _team_out(kind: str, name: str, source: str, groups) -> tuple[tuple[int, int, str], TeamOut]:
    group_index, (group, sources) = next(
        ((i, g) for i, g in enumerate(groups) if source in g[1]), (len(groups) - 1, groups[-1]))
    flag, display = split_flag(name) if kind == "nation" else (None, name)
    kit = kit_for(name)
    team = TeamOut(kind=kind, name=name, display_name=display, group=group, subgroup=source, color=kit.primary,
                   secondary=kit.secondary, known_kit=name in CLUB_KIT, flag_code=flag)
    subgroup_index = sources.index(source) if source in sources else len(sources)
    return (group_index, subgroup_index, _sort_key(display)), team


@lru_cache(maxsize=1)
def team_catalog() -> tuple[TeamOut, ...]:
    """Clubs jouables (`list_perso_clubs`) puis sélections complètes (`load_national_teams`), rangés par groupe dans
    l'ordre de la spec, puis par nom d'affichage. Calculé une fois (les deux sources sont déjà en cache)."""
    clubs = [_team_out("club", c.name, c.championnat, _CLUB_GROUPS) for c in list_perso_clubs(CLUBS_PATH)]
    nations = [_team_out("nation", t.name, confederation(CLUBS_PATH, t.name), _NATION_GROUPS)
               for t in load_national_teams(CLUBS_PATH)]
    by_key = lambda pair: pair[0]  # noqa: E731 -- jamais comparer deux TeamOut à clé égale
    return tuple(team for _, team in sorted(clubs, key=by_key) + sorted(nations, key=by_key))


@router.get("/teams", response_model=list[TeamOut])
def list_teams() -> list[TeamOut]:
    return list(team_catalog())


def _tick_out(tick) -> TickOut:
    # positions au centimètre : invisible à l'écran, et la réponse d'un match à 2 images par seconde reste sous 40 Mo
    # (ticket v2-correctifs-ecran/04a)
    return TickOut(
        minute=tick.minute,
        players=[PlayerSnapshotOut(name=p.name, team=p.team, poste=p.poste, x=round(p.position.x, 2),
                                   y=round(p.position.y, 2),
                                   facing=round(math.degrees(math.atan2(p.facing.y, p.facing.x)), 1))
                 for p in tick.players],
        ball=BallSnapshotOut(x=round(tick.ball.position.x, 2), y=round(tick.ball.position.y, 2), holder=tick.ball.holder,
                             mode=tick.ball.mode, dead=tick.ball.dead, z=round(tick.ball.z, 2)),
        clock=None if tick.clock is None else round(tick.clock, 2),
    )


def _ball_track_out(points) -> list[BallPointOut]:
    return [BallPointOut(minute=round(b.minute, 5), x=round(b.position.x, 2), y=round(b.position.y, 2), mode=b.mode,
                         holder=b.holder, dead=b.dead, z=round(b.z, 2),
                         lx=round(b.lead.x, 2) if b.lead is not None else 0.0,
                         ly=round(b.lead.y, 2) if b.lead is not None else 0.0) for b in points]


def _events_out(trace: MatchTrace, first: int = 0) -> list[TraceEventOut]:
    # copie de la liste avant la tranche : le calcul peut continuer d'écrire
    return [TraceEventOut(id=e.id, minute=e.minute, kind=e.kind, team=e.team, player=e.player, cause=e.cause,
                          detail=e.detail, other=e.other) for e in list(trace.events)[first:]]


def _decisions_out(trace: MatchTrace) -> list[DecisionOut]:
    return [DecisionOut(minute=d.minute, player=d.player, team=d.team, action=d.action, target=d.target,
                        considered=d.considered, best=d.best, best_kind=d.best_kind, gap=d.gap)
            for d in trace.decisions]


def _situations_out(trace: MatchTrace) -> list[SituationOut]:
    return [SituationOut(minute=s.minute, team=s.team, situation=s.situation) for s in list(trace.situations)]


def _offsides_out(trace: MatchTrace) -> list[OffsideEventOut]:
    return [OffsideEventOut(minute=o.minute, team=o.team, player=o.player, x=o.x, y=o.y) for o in list(trace.offsides)]


def _goals_out(trace: MatchTrace) -> list[GoalEventOut]:
    return [GoalEventOut(minute=g.minute, team=g.team, scorer=g.scorer, last_toucher=g.last_toucher, own_goal=g.own_goal)
            for g in list(trace.goals)]


@router.post("/matches", response_model=MatchTraceOut)
def create_match(payload: SimulateV2Request) -> MatchTraceOut:
    home_club = _find_club(payload.home)
    away_club = _find_club(payload.away)
    trace = simulate_match(home_club, away_club, tick_seconds=_TICK_SECONDS, record_every=_RECORD_EVERY)

    return MatchTraceOut(
        home=trace.home,
        away=trace.away,
        tick_seconds=trace.tick_seconds,
        home_goals=trace.home_goals,
        away_goals=trace.away_goals,
        goals=_goals_out(trace),
        ticks=[_tick_out(tick) for tick in trace.ticks],
        intentions=intention_segments(trace),
        decisions=_decisions_out(trace),
        situations=_situations_out(trace),
        offsides=_offsides_out(trace),
        second_half_start_minute=trace.second_half_start_minute,
        added_minutes=list(trace.added_minutes),
        events=_events_out(trace),
        ball_track=_ball_track_out(trace.ball_track),
    )


# --- Rejeu en direct : le match se calcule en tâche de fond et l'écran le lit par morceaux, pour commencer à le
# rejouer après quelques secondes au lieu d'attendre la fin du calcul (une minute environ). Le calcul va plus vite que
# le rejeu à x8 ; à x16 le rejeu peut rattraper le calcul, l'écran attend alors les images suivantes.
@dataclass
class _Job:
    home: str
    away: str
    trace: MatchTrace | None = None  # créée par `simulate_match` au démarrage, lue ici pendant qu'elle se remplit
    done: bool = False
    error: str | None = None
    cancelled: bool = False  # levé par un nouveau lancement (donc avant toute éviction) : le calcul s'arrête au tick suivant


_MAX_JOBS = 8  # ponytail : en mémoire, un seul processus ; les plus anciens sont oubliés au-delà
_jobs: dict[str, _Job] = {}
_jobs_lock = threading.Lock()


class _Cancelled(Exception):
    pass


def _run_job(job: _Job, home_club, away_club) -> None:
    def stop_if_cancelled(*_):
        if job.cancelled:
            raise _Cancelled
    try:
        simulate_match(home_club, away_club, tick_seconds=_TICK_SECONDS,
                       record_every=_RECORD_EVERY, observer=stop_if_cancelled,
                       on_start=lambda trace: setattr(job, "trace", trace))
    except _Cancelled:
        job.error = "annulé"
    except Exception as exc:  # le calcul tourne hors requête : l'erreur doit remonter à l'écran, pas se perdre
        job.error = f"{type(exc).__name__}: {exc}"
    finally:
        job.done = True


class MatchStartedOut(BaseModel):
    id: str


@router.post("/matches/start", response_model=MatchStartedOut)
def start_match(payload: SimulateV2Request) -> MatchStartedOut:
    home_club = _find_club(payload.home)
    away_club = _find_club(payload.away)
    job = _Job(home=home_club.name, away=away_club.name)
    job_id = uuid.uuid4().hex
    with _jobs_lock:
        for previous in _jobs.values():  # un seul écran : le match précédent n'est plus regardé, son calcul s'arrête
            previous.cancelled = True
        _jobs[job_id] = job
        while len(_jobs) > _MAX_JOBS:
            del _jobs[next(iter(_jobs))]
    threading.Thread(target=_run_job, args=(job, home_club, away_club), daemon=True).start()
    return MatchStartedOut(id=job_id)


@router.get("/matches/{job_id}", response_model=MatchProgressOut)
def match_progress(job_id: str, from_tick: int = 0, from_ball: int = 0, from_event: int = 0) -> MatchProgressOut:
    job = _jobs.get(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Match introuvable (API redémarrée ?)")
    trace = job.trace
    done = job.done  # lu AVANT les images : si le calcul est fini, elles sont toutes là
    if trace is None:
        return MatchProgressOut(done=done, error=job.error, home=job.home, away=job.away,
                                tick_seconds=_TICK_SECONDS * _RECORD_EVERY, home_goals=0, away_goals=0,
                                goals=[], situations=[], offsides=[], first_tick=from_tick, ticks=[],
                                first_ball=from_ball, first_event=max(0, from_event))
    first = max(0, from_tick)
    first_ball = max(0, from_ball)
    first_event = max(0, from_event)
    return MatchProgressOut(
        done=done,
        error=job.error,
        home=trace.home,
        away=trace.away,
        tick_seconds=trace.tick_seconds,
        home_goals=trace.home_goals,
        away_goals=trace.away_goals,
        goals=_goals_out(trace),
        situations=_situations_out(trace),
        offsides=_offsides_out(trace),
        second_half_start_minute=trace.second_half_start_minute,
        added_minutes=list(trace.added_minutes),
        first_tick=first,
        ticks=[_tick_out(tick) for tick in trace.ticks[first:]],
        intentions=intention_segments(trace) if done else [],
        decisions=_decisions_out(trace) if done else [],
        first_event=first_event,
        events=_events_out(trace, first_event),
        first_ball=first_ball,
        ball_track=_ball_track_out(trace.ball_track[first_ball:]),  # copie de la liste : le calcul peut continuer d'écrire
    )


def prewarm() -> None:
    """Charge à froid, au démarrage de l'API, ce qui coûte au premier match (fichier des joueurs ~30 s, entraîneurs ~9 s)."""
    load_all_clubs(CLUBS_PATH)
    preferred_formations()
