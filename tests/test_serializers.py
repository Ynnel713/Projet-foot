"""Tests des ajouts à api/serializers.py pour l'écran équipe de la PWA
(player_out/roster_out, 26/09/2026) -- le reste du fichier (match_out,
standings, pitch_view...) n'a pas de couverture existante, pas dans le
périmètre de cette tâche (voir le rapport de tâche)."""

from ligue1sim import faces
from ligue1sim.clubs import Club
from ligue1sim.players import Player

from api.serializers import player_out, roster_out


def _player(**overrides) -> Player:
    defaults = dict(
        prenom="Joueur",
        nom="Test",
        nationalite="France",
        age=25,
        poste="MC",
        note=70.0,
        club="Club Test",
        championnat="Ligue 1",
    )
    defaults.update(overrides)
    return Player(**defaults)


def test_player_out_photo_url_none_when_no_face(tmp_path, monkeypatch):
    monkeypatch.setattr(faces, "FACES_DIR", tmp_path)
    player = _player(id=1)

    out = player_out(player)

    assert out.photo_url is None
    assert out.name == "Joueur Test"


def test_player_out_exposes_poste_secondaire_as_a_list(tmp_path, monkeypatch):
    monkeypatch.setattr(faces, "FACES_DIR", tmp_path)
    player = _player(id=1, poste_secondaire=("MDC", "MC"))

    out = player_out(player)

    assert out.poste_secondaire == ["MDC", "MC"]


def test_player_out_photo_url_points_at_media_faces_when_present(tmp_path, monkeypatch):
    monkeypatch.setattr(faces, "FACES_DIR", tmp_path)
    (tmp_path / "7.png").write_bytes(b"\x89PNG\r\n\x1a\n")
    player = _player(id=7)

    out = player_out(player)

    assert out.photo_url == "/media/faces/7.png"


def test_roster_out_aggregates_note_age_and_valeur(tmp_path, monkeypatch):
    monkeypatch.setattr(faces, "FACES_DIR", tmp_path)
    club = Club(
        name="Club Test",
        players=[
            _player(id=1, note=80.0, age=20, valeur_marchande=10.0),
            _player(id=2, note=60.0, age=30, valeur_marchande=None),
        ],
    )

    out = roster_out(club)

    assert out.club == "Club Test"
    assert out.championnat == "Ligue 1"
    assert out.note == 70.0  # (80 + 60) / 2
    assert out.age_moyen == 25.0  # (20 + 30) / 2
    assert out.valeur_totale == 10.0  # seul le joueur avec une valeur connue compte
    assert len(out.players) == 2
    assert out.color  # une couleur (hex) est toujours renvoyée, même pour un club inconnu de kits.CLUB_KIT


def test_roster_out_valeur_totale_none_when_no_player_has_a_value(tmp_path, monkeypatch):
    monkeypatch.setattr(faces, "FACES_DIR", tmp_path)
    club = Club(name="Club Test", players=[_player(id=1, valeur_marchande=None)])

    out = roster_out(club)

    assert out.valeur_totale is None


def test_roster_out_empty_club_does_not_crash():
    club = Club(name="Club Vide", players=[])

    out = roster_out(club)

    assert out.note == 0.0
    assert out.age_moyen == 0.0
    assert out.valeur_totale is None
    assert out.championnat == ""
    assert out.players == []


def test_player_out_exposes_the_style_the_v2_engine_plays(tmp_path, monkeypatch):
    # Chantier v2-styles-joueurs, ticket 03 : style, deuxième style et raisons lus dans `v2engine.style_joueur`, au
    # poste principal (celui que joue le moteur) ; la catégorie reste exposée pour la comparaison.
    from v2engine.style_joueur import player_style

    monkeypatch.setattr(faces, "FACES_DIR", tmp_path)
    attributes = {a: 60 for a in ("Acceleration", "Pace", "Finishing", "Off the Ball", "Dribbling", "Technique",
                                  "Composure", "Anticipation", "Passing", "Vision", "Work Rate", "Stamina")}
    attributes.update({"Strength": 85, "Heading": 85, "Jumping Reach": 80})
    player = _player(id=1, poste="BU", attributes=attributes, taille_fm=194, categorie="buteur_axial")

    out = player_out(player)
    attendu = player_style(player, "BU")

    assert out.style == attendu.style and out.style
    assert out.style_secondaire == (attendu.second or None)
    assert out.style_raisons == list(attendu.raisons) and 1 <= len(out.style_raisons) <= 3
    assert out.categorie == "buteur_axial"


def test_player_out_style_is_none_for_an_unknown_poste(tmp_path, monkeypatch):
    monkeypatch.setattr(faces, "FACES_DIR", tmp_path)

    out = player_out(_player(id=1, poste="??"))

    assert (out.style, out.style_secondaire, out.style_raisons) == (None, None, [])
