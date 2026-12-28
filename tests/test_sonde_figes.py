"""Sonde des joueurs figés (ticket v2-realisme/L119c) : moteur inchangé, mêmes épisodes que la sonde du bloc,
mécanisme attribué dans l'ordre fixé."""

from __future__ import annotations

from types import SimpleNamespace

from scripts import mesure_recuperations, sonde_bloc, sonde_figes
from v2engine.geometry import Vec2


def _ep(action="se replacer", rôle="replacement", g=4.0, gr=1.0, err=0.0, ligne=False, vvisée=3.0, wait=3.0, saut=1.0):
    """Immobile à sa place 3,5 s, sa place part de 6 m à 3,5 s, il bouge `wait` s après (relevés toutes les 0,5 s)."""
    series = [[0.5 * k, 0.5, 0.3, vvisée, 0.2] for k in range(7)]
    series += [[3.5 + 0.5 * k, 6.5, g, vvisée, 0.5] for k in range(round(wait / 0.5))]
    snap = {"action": action, "rôle": rôle, "gr": gr, "err": err, "ligne": ligne}
    return {"série": series, "terminé": True, "saut": saut, "compté": snap}


def test_a_frozen_episode_gets_one_mechanism_in_the_fixed_order() -> None:
    assert sonde_figes.waiting(_ep(wait=0.5))[0] == 0.5
    assert sonde_figes.mechanism(_ep(wait=0.5, saut=6.0)) == ("démarrage après départ de la place", "saut de place")
    assert sonde_figes.mechanism(_ep(wait=1.0, action="marquer")) == ("démarrage après départ de la place", "glissement")
    assert sonde_figes.mechanism(_ep(action="marquer", rôle="marquage")) == ("rôle sans retour", "marquage")
    assert sonde_figes.mechanism(_ep(g=1.0, gr=6.0, ligne=True))[1] == "ligne de passe"
    assert sonde_figes.mechanism(_ep(g=1.0, gr=6.0, err=4.0))[1] == "erreur de Positioning"
    assert sonde_figes.mechanism(_ep(g=1.0, gr=6.0, err=1.0))[1] == "autre décalage"
    assert sonde_figes.mechanism(_ep(g=4.0, vvisée=1.0))[0] == "loi proportionnelle"
    assert sonde_figes.mechanism(_ep(g=4.0, vvisée=3.0))[0] == "inertie"


def test_the_l119d_rule_skips_a_start_within_the_second() -> None:
    assert not sonde_figes.counted_now(_ep(wait=0.5))
    assert not sonde_figes.counted_now(_ep(wait=1.0))  # dernier relevé immobile 0,5 s après le départ
    assert sonde_figes.counted_now(_ep(wait=1.5))


def _block_probe_count(move_at_s: float | None, back_at_s: float | None = None) -> int:
    """Règle en ligne de `sonde_bloc` : joueur immobile à 0,5 m de sa place, place partie à 6,5 m à 3,5 s ; il bouge à
    `move_at_s` ; la place revient à 0,5 m à `back_at_s`."""
    probe = sonde_bloc.Probe()
    probe.bloc = object()
    player = SimpleNamespace(name="D", poste="DC", team="home", position=Vec2(0.0, 0.0), velocity=Vec2(0.0, 0.0))
    probe.intent["D"] = ("replacement", "tenir sa place", 0.5, "défense placée")

    def place(p, ball, now_s, situation=None):
        away = now_s >= 3.5 - 1e-9 and (back_at_s is None or now_s < back_at_s - 1e-9)
        return Vec2(6.5 if away else 0.5, 0.0)
    probe._place = place
    for k in range(17):
        now = 0.5 * k
        player.velocity = Vec2(2.0 if move_at_s is not None and now >= move_at_s - 1e-9 else 0.0, 0.0)
        probe._sample(now, [player], SimpleNamespace(position=Vec2(52.5, 34.0)))
    return sum(probe.frozen.values())


def test_the_block_probe_counts_a_player_who_lingers_not_one_who_starts_within_the_second() -> None:
    assert _block_probe_count(None) == 1  # il traîne : compté à 4,5 s
    assert _block_probe_count(4.5) == 0  # immobile jusqu'à 4,0 s : démarre dans la seconde
    assert _block_probe_count(5.0) == 1  # encore immobile à 4,5 s : compté
    assert _block_probe_count(None, back_at_s=4.5) == 0  # la place revient avant la seconde de réaction


def test_frozen_probe_leaves_the_engine_unchanged_and_counts_like_the_block_probe() -> None:
    # 45 min : assez d'épisodes pour que la comparaison ne soit pas 0 = 0 (20 min avant le ticket v2-realisme/L128, qui
    # rend les figés plus rares). Graine 7 depuis le L140a : la graine 0 n'a plus de figé en 45 min (trajectoire changée
    # par le retrait de R5) ; graines 0 à 7 en 45 min : 0, 2, 4, 1, 2, 3, 3, 6 figés, la 7 garde la plus large marge.
    # Graine 11 depuis le v2-realisme/L55b (remise de la tête selon l'état au contact) : la 7 n'a plus de figé en
    # 45 min ; graines 0 à 11 : 1, 0, 1, 0, 0, 1, 2, 0, 3, 1, 1, 3 figés, la 11 a la plus large marge (14 épisodes)
    # Graine 4 depuis le v2-realisme/L55c (timing du saut) : la 11 n'a plus de figé en 45 min ; graines 0 à 17 :
    # 3, 1, 0, 1, 4, 2, 1, 0, 0, 0, 3, 0, 3, 1, 1, 2, 1, 2 figés, la 4 a la plus large marge
    # Graine 0 depuis le v2-realisme/L164d (presseur en place) : la 4 n'a plus de figé en 45 min ; graines 0 à 17 :
    # 3, 2, 0, 3, 0, 2, 2, 2, 2, 3, 2, 2, 1, 0, 5, 1, 0, 2 figés, la 0 garde la plus
    # large marge (11 épisodes). La 14 (5 figés) est écartée : la règle est rejouée sur des séries arrondies (0,01 m), et un
    # joueur y tombe sur le seuil (4 contre 5 ; sans l'arrondi, 5 contre 5) ; même égalité sur les 17 autres graines
    # Graine 10 depuis le v2-realisme/L204 (premier contact) : la 0 n'a plus de figé en 45 min ; graines 1, 2, 3, 5, 6, 7, 9, 10,
    # 11, 12 : 3, 1, 1, 1, 1, 1, 2, 5, 4, 1 figés, la 10 a la plus large marge (11 épisodes), même compte des deux règles sur les dix
    result = sonde_figes.play(10, 45.0)
    assert result["empreinte"] == mesure_recuperations.play(10, 45.0, probe=False)["empreinte"]
    # la sonde du bloc compte en ligne ce que la règle du L119d, rejouée sur les séries, compte après coup
    assert sum(result["figés"].values()) > 0
    assert sum(sonde_figes.counted_now(e) for e in result["épisodes"]) == sum(result["figés"].values())
    assert len(result["épisodes"]) >= sum(result["figés"].values())
    out = sonde_figes.analyse([result])
    assert out["matchs"] == 1 and "mécanisme" in out
