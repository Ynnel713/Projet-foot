"""Sonde des joueurs figés (ticket v2-realisme/L119c) : moteur inchangé, mêmes épisodes que la sonde du bloc,
mécanisme attribué dans l'ordre fixé."""

from __future__ import annotations

from scripts import mesure_recuperations, sonde_figes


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


def test_frozen_probe_leaves_the_engine_unchanged_and_counts_like_the_block_probe() -> None:
    result = sonde_figes.play(0, 8.0)
    assert result["empreinte"] == mesure_recuperations.play(0, 8.0, probe=False)["empreinte"]
    assert len(result["épisodes"]) == sum(result["figés"].values())
    out = sonde_figes.analyse([result])
    assert out["matchs"] == 1 and "mécanisme" in out
