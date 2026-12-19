r"""Diagnostic du ticket v2-realisme/L53b1 (mesure seule), suite de `L53b1-tirages.py` : rejeu identique à `replay` du
test, scène gardée ; relevés par profil : lectures directes de l'attribut (joueur, fichier:ligne), lectures par contexte
(joueur, contexte, note), tirages avec le joueur concerné, état du bloc et des rôles défensifs pour le joueur suivi.
Usage (racine) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L53b1-lectures.py <instants.pkl>"""
import os
import pickle
import random
import sys

sys.path.insert(0, os.getcwd())
from v2engine import condition, contextes, flux  # noqa: E402
from v2engine.attaque_surface import select_box_attackers, select_box_guard  # noqa: E402
from v2engine.cerveau import think  # noqa: E402
from tests import test_attribut_99_contre_11 as T  # noqa: E402

CASES = [(479, "Fredrik Oppegård", ("Anticipation", "Positioning")),
         (110, "Takumi Minamino", ("Acceleration", "Positioning")),
         (110, "Mathys Detourbet", ("Acceleration", "Pace", "Teamwork"))]
DRAWS, READS = [], []
WATCH = {"attribute": None}


def _site(depth=2):
    f = sys._getframe(depth)
    who, where = None, None
    while f is not None:
        fn = f.f_code.co_filename.replace("\\", "/")
        if "/v2engine/" in fn and not fn.endswith(("flux.py", "condition.py")):
            if where is None and not fn.endswith("contextes.py"):
                where = f"{fn.split('/v2engine/')[1]}:{f.f_lineno} {f.f_code.co_name}"
            for var in ("player", "candidate", "defender", "far", "p"):
                v = f.f_locals.get(var)
                if who is None and hasattr(v, "name") and hasattr(v, "poste"):
                    who = v.name
        f = f.f_back
    return who, where


def install():
    for name, rng in flux.STREAMS.items():
        for meth in ("random", "getrandbits"):
            original = getattr(type(rng), meth).__get__(rng)

            def wrapped(*a, _o=original, _n=name):
                v = _o(*a)
                DRAWS.append((_n, round(v, 6) if isinstance(v, float) else v) + _site())
                return v
            setattr(rng, meth, wrapped)
    original = condition.effective_rating

    def direct(player, attribute, context=None):
        if attribute == WATCH["attribute"]:
            READS.append(("direct", player.name) + _site())
        return original(player, attribute, context)

    original_ctx = contextes.contextual_rating

    def ctx(player, context, *a, **k):
        v = original_ctx(player, context, *a, **k)
        names = {n for n, _ in getattr(context, "poids", ())}
        if WATCH["attribute"] in names:
            READS.append(("contexte", player.name, getattr(context, "nom", str(context)), round(v, 2)) + _site()[1:])
        return v
    for module in T._engine_modules():
        if getattr(module, "effective_rating", None) is original and module is not contextes:
            module.effective_rating = direct
        if getattr(module, "contextual_rating", None) is original_ctx:
            module.contextual_rating = ctx


def replay(blob, name, attribute, high):
    DRAWS.clear()
    READS.clear()
    WATCH["attribute"] = attribute
    scene, state, streams = pickle.loads(blob)
    random.setstate(state)
    for key, saved in streams.items():
        flux.STREAMS[key].setstate(saved)
    scene.players = T._with(scene.players, name, attribute, T._value(attribute, high))
    now = scene.now_s
    scene.situations.update(now, scene.ball, scene.players, scene.scored)
    scene.transition.update(scene.situations, scene.ball, scene.players, now)
    scene.bloc.update(scene.players, scene.ball, now)
    scene.defense.update(scene.players, scene.ball, scene.bloc, now, scene.situations.current)
    scene.ball.box_attack = select_box_attackers(scene.ball, scene.players, now)
    scene.ball.box_guard = select_box_guard(scene.ball, scene.players, now)
    player = scene.get(name)
    it = think(player, scene.ball, scene.players, now / 60.0, scene.runs, scene.situations.perceived(player, now),
               scene.bloc, scene.defense, scene.transition, scene.intentions.get(name), False)
    return it, scene, list(DRAWS), list(READS)


def state(scene, name):
    b, d = scene.bloc, scene.defense
    keys = lambda dct: {k: v for k, v in dct.items() if name in (k if isinstance(k, tuple) else (k,))}  # noqa: E731
    return {"lane_reads": keys(getattr(b, "lane_reads", {})), "depth_reads": keys(getattr(b, "depth_reads", {})),
            "depth_cover": dict(getattr(b, "depth_cover", {})),
            "rôle défensif": getattr(d.assignments.get(name), "role", None),
            "chasseurs": getattr(scene.ball, "chasers", None)}


def main():
    install()
    blobs = pickle.load(open(sys.argv[1], "rb"))
    for index, name, attributes in CASES:
        print(f"=== instant {index}, {name}")
        for attribute in attributes:
            print(f"--- {attribute}")
            for high in (False, True):
                it, scene, draws, reads = replay(blobs[index], name, attribute, high)
                print(f"  {T._value(attribute, high)} : {it.role} / {it.action} / cible ({it.target.x:.3f}, {it.target.y:.3f})")
                print(f"    état : {state(scene, name)}")
                print("    tirages :", [d for d in draws])
                own = [r for r in reads if r[1] == name]
                print("    lectures de l'attribut du joueur :", own)


main()
