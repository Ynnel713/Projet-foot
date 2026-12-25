"""Comptage de la dette D-85 (ticket methode/ATT-02d) : quelles lignes de la table « Paires déclarées » ne tiennent que par
des sondes sans conclusion ? Lecture seule, aucun match joué hors des scènes du contrôle « attribut 99 contre 11 ».

Mêmes fonctions que `tests/test_attribut_99_contre_11.py` (importé tel quel), graines de scène réparties sur plusieurs
processus : la partie « décision » se calcule instant par instant, le découpage ne change donc rien au résultat.
Pour chaque cas candidat : verdict du rejeu brut, verdict du contrôle, sonde conclusive ou non, et pourquoi.
Partie « résolution » : aucune sonde ; on vérifie que les fonctions appelées ne tirent rien au hasard.

Contrôle indépendant de la sonde du test (méthode de `L54a2-pace-tirages.py`, complétée) : chaque tirage ne dépend que de
(sel, flux, fonction, joueur, rang), `gauss` compris ; les notes des contextes communs valent, pour le joueur suivi, celles
du profil 11/11. `SELS` jeux de tirages par cas : combien de fois chaque attribut, seul à 99, déplace la grandeur.

Usage : python .scratch/methode/mesures/ATT-02d-comptage.py SORTIE.json [--graines 0-31] [--processus 18]
        [--revision HEAD] : sonde du test à une révision de Git (« avant »), au lieu du fichier de travail
        [--candidats AVANT.json] : rejuge les cas candidats d'un relevé, sans refaire les effets (la sonde ne les change pas)
"""
import argparse
import collections
import hashlib
import json
import multiprocessing
import os
import pathlib
import pickle
import random
import subprocess
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
import scripts.processus  # noqa: F401,E402
import tests.test_attribut_99_contre_11 as t  # noqa: E402
import v2engine.contextes as contextes  # noqa: E402
from v2engine import flux  # noqa: E402

TEST = "tests/test_attribut_99_contre_11.py"
if os.environ.get("ATT02D_REVISION"):  # posée par `--revision`, héritée par les processus de calcul
    _source = subprocess.run(["git", "show", f"{os.environ['ATT02D_REVISION']}:{TEST}"], capture_output=True, check=True)
    for _nom in [n for n in vars(t) if not n.startswith("__")]:
        delattr(t, _nom)  # rien de la sonde du fichier de travail ne reste
    exec(compile(_source.stdout.decode("utf-8"), t.__file__, "exec"), t.__dict__)
SELS = 40
MORCEAUX = 4  # tranches d'instants par graine (équilibre des processus)

RAISONS: list = []


class _Relevee(t._Inconclusive):
    """La même exception, qui note pourquoi la sonde ne conclut pas."""

    def __init__(self, cle):
        super().__init__(cle)
        RAISONS.append("tirage sans joueur" if cle[-1] == "tirage sans joueur" else
                       "note de contexte en plus" if cle[0] == "contexte" else "tirage en plus")


def juger(blob, paire, nom, champ):
    """Verdict brut, verdict du contrôle, raison de l'absence de conclusion ou None, jeux joués et retenus, voisin."""
    a, b = sorted(paire)
    RAISONS.clear()
    if hasattr(t, "probed_games"):  # sonde corrigée
        jeux = t.probed_games(blob, nom, a, b, champ)
        effet, sonde = t._probed(blob, nom, a, b, champ)
        bruts = t.cumulated(blob, nom, a, b, champ)
        brut = t.classify(bruts, False)
        verdict = max(jeux, key=t.SEVERITY.index) if jeux else brut
        return {"brut": brut, "verdict": verdict, "raison": None if jeux else RAISONS[-1], "jeux": len(jeux),
                "retenus": sum(j == verdict for j in jeux), "voisin": sonde.neighbours,
                "base_identique": effet is None or effet[(False, False)] == bruts[(False, False)]}
    effet = t.probed_cumulated(blob, nom, a, b, champ)
    raison = RAISONS[-1] if effet is None and RAISONS else None
    brut = t.classify(t.cumulated(blob, nom, a, b, champ), False)
    return {"brut": brut, "verdict": brut if effet is None else t.classify(effet, True), "raison": raison}


class Attribues:
    """Tirages propres à chaque consommateur ; notes des contextes communs du joueur suivi prises à 11/11."""

    def __init__(self, sel, nom, a, b):
        self.sel, self.nom, self.bas, self.rangs, self.poses = sel, nom, (a, b), {}, []
        self.communs = {c.nom for c in contextes.CONTEXTES.values() if {a, b} <= {x for x, _ in c.poids}}

    def __enter__(self):
        for flux_nom, rng in flux.STREAMS.items():
            for methode in ("random", "getrandbits", "gauss"):
                setattr(rng, methode, self._servi(flux_nom, methode))
                self.poses.append((rng, methode, None))
        origine = contextes.contextual_rating

        def note(joueur, contexte, *args, **kwargs):
            if joueur.name == self.nom and (contexte if isinstance(contexte, str) else contexte.nom) in self.communs:
                for attribut in self.bas:
                    joueur = t._with([joueur], self.nom, attribut, t._value(attribut, False))[0]
            return origine(joueur, contexte, *args, **kwargs)
        for module in t._engine_modules():
            if getattr(module, "contextual_rating", None) is origine:
                module.contextual_rating = note
                self.poses.append((module, "contextual_rating", origine))
        return self

    def __exit__(self, *_):
        for objet, champ, origine in self.poses:
            delattr(objet, champ) if origine is None else setattr(objet, champ, origine)

    def _servi(self, flux_nom, methode):
        def servi(*args):
            qui = t._draw_owner()
            cle = (self.sel, flux_nom, methode, qui[2:] if qui else None)
            rang = self.rangs[cle] = self.rangs.get(cle, 0) + 1
            propre = random.Random(int.from_bytes(hashlib.sha256(repr((cle, rang)).encode()).digest()[:8], "big"))
            return getattr(propre, methode)(*args)
        return servi


def independant(blob, paire, nom, champ):
    """Verdict de chaque jeu, compté sur SELS (la règle de la paire vaut dans un même jeu) ; None : tirage sans joueur."""
    a, b = sorted(paire)
    verdicts = collections.Counter()
    for sel in range(SELS):
        effet, rang = {}, t.CONTINUOUS.index(champ)
        for ha in (False, True):
            for hb in (False, True):
                with Attribues(sel, nom, a, b) as tirages:
                    rendu = t.replay(blob, nom, ((a, t._value(a, ha)), (b, t._value(b, hb))))
                effet[(ha, hb)] = t._outcome(rendu, False).values[rang]
                if any(cle[3] is None for cle in tirages.rangs):
                    return None
        verdicts[t.classify(effet, True)] += 1
    return dict(verdicts)


def verdict_independant(comptes):
    return "non jugé" if comptes is None else max(comptes, key=("écarté", "conditionnel", "confirmé").index)


def rejuger(cas):
    t._Inconclusive = _Relevee
    blob, paire = t.scene_instants(cas["graine"])[cas["instant"]], frozenset(cas["paire"].split(" + "))
    return {**cas, "avant": cas["verdict"], "raison_avant": cas["raison"], **juger(blob, paire, cas["joueur"], cas["champ"])}


def une_tranche(tache):
    graine, morceau = tache
    t._Inconclusive = _Relevee
    figes = t.scene_instants(graine)
    debut = morceau * len(figes) // MORCEAUX
    figes = figes[debut:(morceau + 1) * len(figes) // MORCEAUX]
    paires = t.double_counts(t.effects(t.attributes_to_test(), figes))
    lignes = []
    for paire, cas in paires.items():
        for index, nom, action, champ in cas:
            lignes.append({"graine": graine, "instant": debut + index, "joueur": nom, "champ": champ,
                           "paire": " + ".join(sorted(paire)), "independant": independant(figes[index], paire, nom, champ),
                           "grandeur": t.think_quantity((index, nom, action, champ)),
                           **juger(figes[index], paire, nom, champ)})
    return lignes


def scene_rare(rang):
    """Preuve de la scène dédiée : verdict et conclusion de la sonde sur la grandeur déclarée."""
    t._Inconclusive = _Relevee
    cle = sorted(t.RARE_SCENES, key=lambda k: (sorted(k[0]), k[1]))[rang]
    figes = (t.RARE_SCENES[cle][0](),)
    paires = t.double_counts(t.effects(sorted(cle[0]), figes))
    return [{"scene": True, "joueur": nom, "paire": " + ".join(sorted(cle[0])), "grandeur": cle[1],
             "independant": independant(figes[0], cle[0], nom, champ),
             **juger(figes[0], cle[0], nom, champ)}
            for i, nom, action, champ in paires.get(cle[0], []) if t.think_quantity((i, nom, action, champ)) == cle[1]]


# Faux effets connus (DEC-266, `L54a2-pace-tirages.log`) : Pace n'y change que le nombre de tirages des défenseurs.
CONNUS = ((272, 14, "Danny Namaso"), (626, 18, "Cameron Archer"))


def cas_connu(cas):
    t._Inconclusive = _Relevee
    graine, instant, nom = cas
    blob, paire = t.scene_instants(graine)[instant], frozenset({"Off the Ball", "Pace"})
    return {"cas": cas, "independant": independant(blob, paire, nom, "target"), **juger(blob, paire, nom, "target")}


def tirages_en_resolution(graine):
    """Fonctions de résolution qui consomment un tirage quand le contrôle les appelle."""
    import importlib
    scene = pickle.loads(t.scene_instants(graine)[0])[0]
    fautives = set()
    for module, fonction, params in t.resolution_functions():
        appelee = getattr(importlib.import_module(f"v2engine.{module}"), fonction)
        for sujet in scene.players:
            arguments = t._arguments(params, sujet, scene.players, scene.ball.position)
            if arguments is None:
                continue
            avant = [s.getstate() for s in flux.STREAMS.values()]
            t._call(appelee, sujet, arguments)
            if [s.getstate() for s in flux.STREAMS.values()] != avant:
                fautives.add(f"{module}.{fonction}")
    return sorted(fautives)


def bilan(cas, scenes):
    """Par ligne de la table (une ligne vaut pour toutes ses actions, comme `unused_declarations`) : cas et scènes qui
    l'emploient, sondes concluantes ou non, et cas que le contrôle indépendant retient aussi."""
    lignes = collections.defaultdict(list)
    for (paire, grandeur), texte in t._declared().items():
        if grandeur.startswith("think."):
            lignes[texte].append((" + ".join(sorted(paire)), grandeur))
    table = {}
    for cles in lignes.values():
        compte = collections.Counter()
        for origine, preuves in (("graines", cas), ("scène", scenes)):
            for c in preuves:
                if (c["paire"], c["grandeur"]) in cles and c["verdict"] != "écarté":
                    compte[f"{origine} {'sans conclusion' if c['raison'] else 'concluant'}"] += 1
                    autre = verdict_independant(c["independant"])
                    compte["non jugés par le contrôle indépendant" if autre == "non jugé" else
                           "écartés par le contrôle indépendant" if autre == "écarté" else
                           "retenus par le contrôle indépendant"] += 1
        table[f"{cles[0][0]} | {cles[0][1].split('@')[0]} | {', '.join(sorted(q.split('@')[1] for _, q in cles))}"] = compte
    return table


def main():
    options = argparse.ArgumentParser()
    options.add_argument("sortie")
    options.add_argument("--graines", default="0-31")
    options.add_argument("--processus", type=int, default=18)
    options.add_argument("--candidats")
    options.add_argument("--revision")
    choix = options.parse_args()
    if choix.revision:
        os.environ["ATT02D_REVISION"] = choix.revision
    debut, fin = (int(v) for v in choix.graines.split("-"))
    graines, depart = range(debut, fin + 1), time.time()
    with multiprocessing.Pool(choix.processus) as groupe:
        scenes = groupe.map_async(scene_rare, range(len(t.RARE_SCENES)), chunksize=1)
        fautives = groupe.map_async(tirages_en_resolution, list(graines)[::8], chunksize=1)
        faux = groupe.map_async(cas_connu, CONNUS, chunksize=1)
        if choix.candidats:
            connus = json.loads(pathlib.Path(choix.candidats).read_text(encoding="utf-8"))["cas"]
            cas = groupe.map(rejuger, connus, chunksize=20)
        else:
            taches = [(g, m) for g in graines for m in range(MORCEAUX)]
            cas = [c for lot in groupe.map(une_tranche, taches, chunksize=1) for c in lot]
        faux = faux.get()
        scenes, fautives = [s for lot in scenes.get() for s in lot], sorted({f for lot in fautives.get() for f in lot})
    table = bilan(cas, scenes)
    pathlib.Path(choix.sortie).write_text(json.dumps(
        {"graines": choix.graines, "cas": cas, "scenes": scenes, "faux_effets_connus": faux, "resolution_qui_tire": fautives, "lignes": table},
        ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"graines {choix.graines} : {len(cas)} cas candidats, {sum(c['raison'] is not None for c in cas)} sans conclusion ; "
          f"raisons {dict(collections.Counter(c['raison'] for c in cas))}")
    print(f"verdicts {dict(collections.Counter(c['verdict'] for c in cas))} ; "
          f"parmi les sans conclusion {dict(collections.Counter(c['verdict'] for c in cas if c['raison']))}")
    print(f"fonctions de résolution qui tirent au hasard : {fautives or 'aucune'}")
    for c in faux:
        print(f"faux effet connu, Off the Ball + Pace {c['cas']} : brut {c['brut']}, contrôle {c['verdict']} "
              f"{c.get('retenus', '-')}/{c.get('jeux', '-')} ({c['raison'] or 'conclut'}), indépendant {c['independant']}")
    etats = collections.Counter()
    for ligne, n in sorted(table.items()):
        etat = "" if n["graines concluant"] + n["scène concluant"] else "SANS CONCLUSION SEULEMENT" if n else "AUCUN CAS"
        etats[etat or "preuve concluante"] += 1
        print(f"{etat:27s}{ligne} : {dict(n)}")
    print(f"lignes de la décision : {len(table)} sur {len(set(t._declared().values()))} de la table ; {dict(etats)}")
    ecarts = collections.Counter((c["paire"], c["grandeur"], "sans conclusion" if c["raison"] else "concluant", c["verdict"],
                                  verdict_independant(c["independant"])) for c in cas + scenes
                                 if verdict_independant(c["independant"]) not in (c["verdict"], "non jugé"))
    print(f"contrôle indépendant, {SELS} jeux : {sum(ecarts.values())} désaccords sur {len(cas) + len(scenes)}")
    for cle, n in sorted(ecarts.items()):
        print(f"  {n:4d}  {' | '.join(cle[:3])} : contrôle {cle[3]}, indépendant {cle[4]}")
    declarees = {(" + ".join(sorted(p)), q) for p, q in t._declared()}
    reste = collections.Counter((c["paire"], c["grandeur"], "sans conclusion" if c["raison"] else "concluant")
                                for c in cas if c["verdict"] == "confirmé" and (c["paire"], c["grandeur"]) not in declarees)
    print(f"paires confirmées non déclarées : {dict(reste) or 'aucune'}")
    print(f"contrôle indépendant non jugé (tirage sans joueur) : {sum(c['independant'] is None for c in cas + scenes)}")
    propres = [c for c in cas + scenes if c.get("jeux", 1) > 1]
    if propres or choix.candidats:
        print(f"valeurs propres : {len(propres)} cas ; voisin en cause {sum(c['voisin'] for c in propres)} ; "
              f"profil 11/11 différent du rejeu brut : {sum(not c['base_identique'] for c in cas + scenes)}")
        for c in propres:
            print(f"  {c['paire']} | {c['grandeur']} | {'scène' if c.get('scene') else (c['graine'], c['instant'])} "
                  f"{c['joueur']} : brut {c['brut']}, sonde {c['verdict']} {c['retenus']}/{c['jeux']}, "
                  f"indépendant {c['independant']}{', voisin' if c['voisin'] else ''}")
    if choix.candidats:
        douteux = [c for c in cas if c["raison_avant"] and c["avant"] != "écarté"]
        faux_effets = collections.Counter((c["paire"], c["grandeur"], c["avant"]) for c in douteux if c["verdict"] == "écarté")
        print(f"faux effets (sans conclusion et retenus avant, écartés après) : {sum(faux_effets.values())} sur {len(douteux)}")
        for cle, n in sorted(faux_effets.items()):
            print(f"  {n:4d}  {cle[0]} | {cle[1]} : {cle[2]} avant")
        changes = [c for c in cas if c["raison_avant"] is None and c["avant"] != c["verdict"]]
        print(f"cas concluants avant qui changent de verdict : {len(changes)}")
        for c in changes:
            print(f"  {c['paire']} | {c['grandeur']} | {(c['graine'], c['instant'])} {c['joueur']} : {c['avant']} -> {c['verdict']}")
    print(f"durée {time.time() - depart:.0f} s")


if __name__ == "__main__":
    main()
