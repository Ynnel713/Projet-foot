r"""Tableau d'une porte du chantier v2-realisme (ticket v2-realisme/L121a ; contrat et seuils : docs/agents/portes.md).

Lit les relevés JSON du banc (`bench_series --json`) et des sondes (`sonde_trace_sans_ballon`, `sonde_suivi_place`,
`sonde_bloc`), apparie chaque ligne par graine (écart candidat - référence, approximation normale :
`bench_series.summary` et `p_value`), applique la correction de Holm à 0,05 dans la famille des lignes testées, puis la
bande (5 % de la référence par défaut) ou le seuil absolu de la ligne. Hors moteur : lecture des relevés seulement.

Verdicts : rouge = significatif après Holm et hors de la bande dans le mauvais sens ; alerte = significatif à 95 %
sans correction et hors de la bande, mais pas après Holm ; vert sinon. Une ligne « info » est rapportée sans verdict ni
place dans la famille (dette acceptée lue contre la référence par défaut). Généralise `L119b-appariement.py`.

Usage (racine du dépôt) :
  .venv\Scripts\python.exe -m scripts.porte A banc-ref=REF.json banc-cand=CAND.json trace-ref=... trace-cand=...
      suivi-ref=... suivi-cand=... bloc-ref=... bloc-cand=... banc-l117=...
  porte 0 (ticket v2-realisme/L141) : mêmes rôles, plus banc-l140b=... banc-l140c=...
  porte 1 (ticket v2-realisme/L142) : banc, trace, suivi, bloc (réf. et cand.), ligne-ref=... ligne-cand=...
      banc-l53b=... banc-l117=... banc-l133=...
  porte 2 (ticket v2-realisme/L54a) : banc, trace, suivi, bloc, ligne (réf. et cand.), banc-l188=...
      alignement-ref=... alignement-cand=...
  témoins de la règle 4 à la porte 2 : temoins ref1=REF.json cand1=CAND.json ref2=... cand2=... (deux séries réunies)
  porte 3 (ticket v2-realisme/L106) : trace, ligne, alignement (réf. et cand.)
  dérive cumulée de la porte 3 : derive [--sans-ligne-4] banc-ref=... banc-l188=... banc-cand=... banc-ref-rejeu=...
      banc-l188-rejeu=... banc-cand-rejeu=...
  batterie de non-dégradation (DEC-155, ticket v2-realisme/L173) : batterie banc-ref=REF.json banc-cand=CAND.json
"""

from __future__ import annotations

import json
import statistics
import sys
from dataclasses import dataclass, replace
from typing import Callable

from scripts.bench_series import p_value, summary

ALPHA, BAND = 0.05, 0.05
HAUSSE, BAISSE, DEUX = "hausse", "baisse", "deux sens"


@dataclass(frozen=True)
class Ligne:
    """Une ligne de porte : `extract` lit la valeur d'un match (relevé de sonde) ou une clé de `par match` (banc)."""
    nom: str
    ref: str  # rôle du relevé de référence (argument « rôle=chemin »)
    cand: str  # rôle du relevé candidat
    extract: str | Callable[[dict], float | None]
    sens: str  # HAUSSE, BAISSE ou DEUX : le mauvais sens
    bande: float = BAND  # part de la référence
    absolu: float | None = None  # seuil absolu dans le mauvais sens, à la place de la bande
    info: bool = False  # rapportée sans verdict, hors de la famille


def _rate(counter: dict, key: str, time_s: dict) -> float | None:
    seconds = time_s.get(key, 0.0)
    return counter.get(key, 0) / (seconds / 60.0) if seconds else None


def _discontinuities(m: dict, level: str) -> float:
    """Camp défense seulement : `secondes` ne compte que le temps sans ballon (A1 de l'expert, L121a)."""
    return sum(v for k, v in m["inv discontinuités"].items()
               if k.startswith("défense|") and k.endswith(f"|{level}")) / (m["secondes"] / 60.0)


def _sliding(m: dict) -> float | None:
    rows = m["coulissement"]["5"]
    return statistics.fmean(r[1] for r in rows) if rows else None


CHARGE = "distance au-dessus de 19,8 km/h par joueur (m) : "
POSTES = ("AD", "AG", "BU", "DC", "LB", "MC", "MDC", "MOC", "RB")
L117_EXCEPTION = ("MC", "MDC")  # réserve du L117 acceptée : lues contre la base d'après le L117 (portes.md)

PORTE_A: tuple[Ligne, ...] = (
    Ligne("1. Changements de rôle par match", "trace-ref", "trace-cand",
          lambda m: sum(m["rôles par cause"].values()), HAUSSE),
    Ligne("2. Allers-retours en 2 s, défense replacement, par minute", "trace-ref", "trace-cand",
          lambda m: _rate(m["inv allers-retours"], "défense|replacement", m["inv temps"]), HAUSSE),
    Ligne("3a. Arrêts, défense replacement, par minute", "trace-ref", "trace-cand",
          lambda m: _rate(m["inv arrêts"], "défense|replacement", m["inv temps"]), HAUSSE),
    Ligne("3b. Arrêts, possession tenir sa place, par minute", "trace-ref", "trace-cand",
          lambda m: _rate(m["inv arrêts"], "possession|tenir sa place", m["inv temps"]), HAUSSE),
    Ligne("4. Cibles à 10 m/s ou plus, camp défense, par joueur et par minute sans ballon", "trace-ref", "trace-cand",
          lambda m: _discontinuities(m, "10"), HAUSSE),
    Ligne("5. Joueurs figés par match (référence : L119d)", "bloc-ref", "bloc-cand",
          lambda m: sum(m["figés"].values()), HAUSSE),
    Ligne("6. Coulissement sur 5 s (part suivie par le joueur)", "suivi-ref", "suivi-cand", _sliding, BAISSE),
    Ligne("7. Compacité autour du ballon (m)", "banc-ref", "banc-cand", "compacité autour du ballon (m)", DEUX),
    Ligne("8a. Distance défense-milieu sans ballon (m)", "banc-ref", "banc-cand",
          "distance défense-milieu sans ballon (m)", DEUX),
    Ligne("8b. Distance milieu-attaque sans ballon (m)", "banc-ref", "banc-cand",
          "distance milieu-attaque sans ballon (m)", DEUX),
    Ligne("9. Pressings suivis d'une récupération en 5 s (part)", "banc-ref", "banc-cand",
          "pressings suivis d'une récupération en 5 s (part)", BAISSE),
    Ligne("10. Couverture du presseur (part)", "banc-ref", "banc-cand", "couverture du presseur (part)", BAISSE),
    Ligne("11. Buts en transition par match", "banc-ref", "banc-cand",
          "buts en transition (15 s ou moins après la récupération), par match", HAUSSE),
    Ligne("12. Buts sur second ballon par match (seuil absolu 0,05)", "banc-ref", "banc-cand",
          "garde-fous : buts sur second ballon par match", HAUSSE, absolu=0.05),
    Ligne("13. Ballons libres disputés par match", "banc-ref", "banc-cand",
          "ballon libre : épisodes disputés par match", DEUX),
    Ligne("14. Hors-jeu par match", "banc-ref", "banc-cand", "hors-jeu par match", DEUX),
    *(Ligne(f"15. Course au-dessus de 19,8 km/h, {p} (m par joueur)"
            + (" (référence : L117)" if p in L117_EXCEPTION else ""),
            "banc-l117" if p in L117_EXCEPTION else "banc-ref", "banc-cand", CHARGE + p, DEUX) for p in POSTES),
    *(Ligne(f"15 (info, dette du L117). Course au-dessus de 19,8 km/h, {p}, contre la référence par défaut",
            "banc-ref", "banc-cand", CHARGE + p, DEUX, info=True) for p in L117_EXCEPTION),
)
# Porte 0, moteur sain (ticket v2-realisme/L141, contrat validé le 15/12/2026, DEC-054) : porte A rejouée ; dettes
# acceptées pendant la phase 0 lues contre la base d'après le ticket qui les a créées (ligne 13 : `L140b`, dette 18 ;
# ligne 15, six postes : `L140c`, dette 17) ; l'exception MC et MDC du L117 ne s'applique pas ; écarts contre la
# référence par défaut et contre le L117 rapportés en information
L140C_DEBT = ("AD", "AG", "MOC", "MC", "MDC", "LB")


def _porte_0() -> tuple[Ligne, ...]:
    lignes = []
    for ligne in PORTE_A:
        if ligne.info:
            continue
        if ligne.nom.startswith("13."):
            lignes.append(replace(ligne, nom=ligne.nom + " (référence : L140b)", ref="banc-l140b"))
            lignes.append(replace(ligne, nom="13 (info, dette du L140b). Ballons libres disputés par match, contre la "
                                         "référence par défaut", info=True))
        elif ligne.nom.startswith("15."):
            poste = ligne.nom.split(", ")[1].split(" ")[0]
            nom = f"15. Course au-dessus de 19,8 km/h, {poste} (m par joueur)"
            if poste in L140C_DEBT:
                lignes.append(replace(ligne, nom=nom + " (référence : L140c)", ref="banc-l140c"))
                lignes.append(replace(ligne, nom=f"15 (info, dette du L140c). Course au-dessus de 19,8 km/h, {poste}, "
                                                 "contre la référence par défaut", ref="banc-ref", info=True))
            else:
                lignes.append(replace(ligne, nom=nom, ref="banc-ref"))
            if poste in L117_EXCEPTION:
                lignes.append(replace(ligne, nom=f"15 (info, dette du L117). Course au-dessus de 19,8 km/h, {poste}, "
                                                 "contre le L117", ref="banc-l117", info=True))
        else:
            lignes.append(ligne)
    return tuple(lignes)


PORTE_0 = _porte_0()


# Porte 1, structure d'équipe (ticket v2-realisme/L142, contrat validé par le propriétaire le 19/12/2026, DEC-153) :
# lignes 1 à 15 de la porte A contre la référence par défaut (`df572f6`, dettes de la phase 0 déjà comprises), sans
# l'exception MC et MDC du L117 ; ligne 14 contre la base d'après le `L53b` (hausse acceptée comme dette, rattachée à
# D-08), écart contre la référence par défaut en information ; lignes 16 et 17 lues par `sonde_hauteur_ligne` (relevé
# par match : retournements sur le temps des joueurs de la dernière ligne ; sauts de plus de 0,5 m sur les minutes
# d'équipe sans ballon de la sonde, pas de 0,1 s) ; informations : dette n° 4 (MC, MDC contre le L117) et n° 17 (six
# postes contre le `L133`)
def _flips(m: dict) -> float | None:
    seconds = m["temps dernière ligne (s)"]
    return 60.0 * m["retournements"] / seconds if seconds else None


def _line_jumps(m: dict) -> float | None:
    minutes = m["pas"] * 0.1 / 60.0
    return sum(m["sauts"].values()) / minutes if minutes else None


def _porte_1() -> tuple[Ligne, ...]:
    lignes = []
    for ligne in PORTE_A:
        if ligne.info:
            continue
        if ligne.nom.startswith("5."):
            lignes.append(replace(ligne, nom="5. Joueurs figés par match"))
        elif ligne.nom.startswith("14."):
            lignes.append(replace(ligne, nom=ligne.nom + " (référence : L53b)", ref="banc-l53b"))
            lignes.append(replace(ligne, nom="14 (info, dette du L53b). Hors-jeu par match, contre la référence par "
                                             "défaut", info=True))
        elif ligne.nom.startswith("15."):
            poste = ligne.nom.split(", ")[1].split(" ")[0]
            lignes.append(replace(ligne, nom=f"15. Course au-dessus de 19,8 km/h, {poste} (m par joueur)",
                                  ref="banc-ref"))
        else:
            lignes.append(ligne)
    lignes.append(Ligne("16. Retournements en profondeur de la dernière ligne, par joueur et par minute",
                        "ligne-ref", "ligne-cand", _flips, HAUSSE))
    lignes.append(Ligne("17. Sauts de la ligne sans ballon (plus de 0,5 m en un pas), par minute d'équipe sans ballon",
                        "ligne-ref", "ligne-cand", _line_jumps, HAUSSE))
    for poste in L117_EXCEPTION:
        lignes.append(Ligne(f"15 (info, dette n° 4). Course au-dessus de 19,8 km/h, {poste}, contre le L117",
                            "banc-l117", "banc-cand", CHARGE + poste, DEUX, info=True))
    for poste in L140C_DEBT:
        lignes.append(Ligne(f"15 (info, dette n° 17). Course au-dessus de 19,8 km/h, {poste}, contre le L133",
                            "banc-l133", "banc-cand", CHARGE + poste, DEUX, info=True))
    return tuple(lignes)


PORTE_1 = _porte_1()


# Porte 2, défense (ticket v2-realisme/L54a, DEC-253) : lignes de la porte 1 contre son candidat (`236986c`). Exceptions
# écrites avant la série : lignes 9 et 15 (baisses du `L164b` et du `L188`, acceptées en dettes par le propriétaire le
# 23/12/2026) et ligne 13 (contenu changé au `L188`, DEC-215) contre `L188-apres-100.json` ; écart contre la porte 1 en
# information, sauf la ligne 13 (plus comparable). Ligne 18 : alignement de la dernière ligne (`sonde_alignement_ligne`).
# Ligne 6 en lecture seule au rejeu (DEC-264, propriétaire, 24/12/2026) : famille de 27 tests
def _porte_2() -> tuple[Ligne, ...]:
    lignes = []
    for ligne in PORTE_1:
        if ligne.info:
            continue
        if ligne.nom.startswith("14."):
            lignes.append(replace(ligne, nom="14. Hors-jeu par match", ref="banc-ref"))
        elif ligne.nom.startswith("6."):
            lignes.append(replace(ligne, nom="6 (info, DEC-264, dette D-09)." + ligne.nom[2:], info=True))
        elif ligne.nom.startswith(("9.", "13.", "15.")):
            lignes.append(replace(ligne, nom=ligne.nom + " (référence : L188)", ref="banc-l188"))
            if not ligne.nom.startswith("13."):
                numero, reste = ligne.nom.split(".", 1)
                lignes.append(replace(ligne, nom=f"{numero} (info, cumul depuis la porte 1).{reste}", info=True))
        else:
            lignes.append(ligne)
    lignes.append(Ligne("18. Alignement de la dernière ligne : médiane des défenseurs moins le plus reculé (m)",
                        "alignement-ref", "alignement-cand", "écart d'alignement (m)", HAUSSE))
    lignes.append(Ligne("18 (info). Alignement, ballon à 25 m ou moins du but (m)", "alignement-ref", "alignement-cand",
                        "écart d'alignement, ballon à 25 m ou moins (m)", HAUSSE, info=True))
    lignes.append(Ligne("18 (info). Passes avec un attaquant gardé en jeu par le plus reculé seul (part)",
                        "alignement-ref", "alignement-cand", _kept_onside, HAUSSE, info=True))
    return tuple(lignes)


def _kept_onside(m: dict) -> float | None:
    return m["passes avec attaquant gardé en jeu par le plus reculé seul"] / m["passes"] if m["passes"] else None


PORTE_2 = _porte_2()
# Porte 3, gardien (ticket v2-realisme/L106, DEC-323), partie A : huit lignes de défense contre le moteur d'avant la phase
# (`d26dc1aa`), définitions de la porte 2 ; les autres lignes sont lues par la dérive (partie B) ou par les gardes (partie D)
PORTE_3 = tuple(ligne for ligne in PORTE_2 if not ligne.info
                and ligne.nom.startswith(("1.", "2.", "3a.", "3b.", "4.", "16.", "17.", "18.")))
PORTES = {"A": PORTE_A, "0": PORTE_0, "1": PORTE_1, "2": PORTE_2, "3": PORTE_3}

# Règle 4 du `L136` à la porte 2 (décision du propriétaire du 23/12/2026 : « Preuve pour tirs et face-à-face ») : deux
# séries réunies, chacune appariée par graine à sa référence. Baisse démontrée = intervalle à 95 % entièrement sous 0 ;
# exigée pour les tirs et les deux mesures de face-à-face ; buts : écart moyen sous 0
TEMOINS_PORTE_2 = (("buts par match", False), ("tirs par équipe", True), ("face-à-face : tirs par match", True),
                   ("gardien : face-à-face par match", True))


def witnesses(series: list[tuple[dict, dict]]) -> list[dict]:
    rows = []
    for cle, exigee in TEMOINS_PORTE_2:
        diffs, refs = [], []
        for ref, cand in series:
            same_matches(ref, cand)
            a, b = values(ref, cle), values(cand, cle)
            for g in sorted(set(a) & set(b)):
                diffs.append(b[g] - a[g])
                refs.append(a[g])
        s = summary(diffs)
        low, high = s["ic95"]
        tenue = high < 0.0 if exigee else s["moyenne"] < 0.0
        rows.append({"clé": cle, "référence": statistics.fmean(refs), "écart": s["moyenne"], "ic95": (low, high),
                     "n": s["n"], "règle": "baisse démontrée" if exigee else "écart moyen sous 0",
                     "verdict": "tenue" if tenue else "DIAGNOSTIC"})
    return rows


def render_witnesses(rows: list[dict]) -> str:
    out = ["Témoins de la règle 4 (porte 2) ; un seul « DIAGNOSTIC » suffit à l'ouvrir avant la phase 3.", ""]
    for r in rows:
        ref, (low, high) = r["référence"], r["ic95"]
        out.append(f"{r['clé']}\n  référence {ref:.4g} ; écart {r['écart']:+.4g} [{low:+.3g} ; {high:+.3g}] "
                   f"({r['écart'] / ref:+.1%}) ; n = {r['n']} ; exigé : {r['règle']} ; {r['verdict']}")
    return "\n".join(out)


# Batterie de non-dégradation (DEC-155, 19/12/2026, ticket v2-realisme/L173 ; contrat : docs/agents/portes.md, section
# « Batterie de non-dégradation et gardes des dettes ») : 12 clés du banc figées, rapportées dans toute série d'un lot
# systémique contre la référence du moteur d'aujourd'hui ; bande = max(5 %, 1,96·SE de la différence appariée par
# graine, en part de la référence) ; une sortie de bande dans le mauvais sens est une alerte (rejeu sur les graines
# 100 à 199, puis le propriétaire), jamais un verdict ; témoins (10 à 12) : baisse rapportée sans alerte
Z_95 = 1.96
BATTERIE: tuple[Ligne, ...] = tuple(Ligne(nom, "banc-ref", "banc-cand", cle, sens) for nom, cle, sens in (
    ("1. Compacité autour du ballon (m)", "compacité autour du ballon (m)", DEUX),
    ("2. Distance défense-milieu sans ballon (m)", "distance défense-milieu sans ballon (m)", DEUX),
    ("3. Hauteur du bloc sans ballon (m)", "hauteur du bloc sans ballon (m)", DEUX),
    ("4. Pressings suivis d'une récupération en 5 s (part)", "pressings suivis d'une récupération en 5 s (part)",
     BAISSE),
    ("5. Couverture du presseur (part)", "couverture du presseur (part)", BAISSE),
    ("6. Défense préventive, possession installée (part)",
     "défense préventive, possession installée : un de plus que les attaquants restés haut (part)", BAISSE),
    ("7. Tirs de l'adversaire dans les 15 s d'une perte, par match",
     "tirs de l'adversaire dans les 15 s d'une perte, par match", HAUSSE),
    ("8. Hors-jeu par match", "hors-jeu par match", DEUX),
    ("9. Distance au-dessus de 19,8 km/h (part)", "distance au-dessus de 19,8 km/h (part)", DEUX),
    ("10. Buts par match (témoin)", "buts par match", HAUSSE),
    ("11. Tirs par équipe (témoin)", "tirs par équipe", HAUSSE),
    ("12. Gardien : face-à-face par match (témoin)", "gardien : face-à-face par match", HAUSSE),
))
TEMOINS = ("10.", "11.", "12.")


def same_matches(ref: dict, cand: dict) -> None:
    """Séries non appariées refusées : mêmes graines des deux côtés (la machine se vérifie au registre)."""
    if sorted(ref["matchs"]) != sorted(cand["matchs"]):
        raise ValueError("séries non appariées : graines différentes")


def guard_band(ref_mean: float, s: dict, floor: float = BAND) -> float:
    """Bande de garde en part de la référence : max(5 %, 1,96·SE de la différence appariée) (DEC-155)."""
    se = s["écart-type"] / s["n"] ** 0.5
    return max(floor, Z_95 * se / abs(ref_mean)) if ref_mean else float("inf")


def out_of_band(sens: str, ref_mean: float, diff: float, band: float) -> bool:
    """Hors de la bande dans le sens `sens` (HAUSSE, BAISSE ou DEUX)."""
    if not ref_mean:
        return False
    rel = diff / abs(ref_mean)
    return {HAUSSE: rel > band, BAISSE: rel < -band, DEUX: abs(rel) > band}[sens]


def battery(ref: dict, cand: dict) -> list[dict]:
    same_matches(ref, cand)
    rows = []
    for ligne in BATTERIE:
        ref_v, cand_v, s = paired(values(ref, ligne.extract), values(cand, ligne.extract))
        band = guard_band(ref_v, s)
        temoin = ligne.nom.startswith(TEMOINS)
        verdict = "vert"
        if out_of_band(ligne.sens, ref_v, s["moyenne"], band):
            verdict = "alerte"
        elif temoin and out_of_band(BAISSE, ref_v, s["moyenne"], band):
            verdict = "baisse rapportée"
        rows.append({"ligne": ligne, "référence": ref_v, "candidat": cand_v, "écart": s["moyenne"], "bande": band,
                     "n": s["n"], "verdict": verdict})
    return rows


def render_battery(rows: list[dict]) -> str:
    out = ["Batterie de non-dégradation (DEC-155) : 12 clés, appariées par graine ; bande = max(± 5 %, ± 1,96·SE) ; "
           "une sortie de bande dans le mauvais sens est une alerte (rejeu sur les graines 100 à 199).", ""]
    for r in rows:
        rel = r["écart"] / r["référence"] if r["référence"] else float("nan")
        out.append(f"{r['ligne'].nom}\n  référence {r['référence']:.4g} ; candidat {r['candidat']:.4g} ; écart "
                   f"{r['écart']:+.4g} ({rel:+.1%}) ; bande ± {r['bande']:.1%} ; n = {r['n']} ; "
                   f"alerte si {r['ligne'].sens} ; {r['verdict']}")
    out += ["", f"Alertes : {sum(r['verdict'] == 'alerte' for r in rows)}"]
    return "\n".join(out)


# Dérive cumulée de la porte 3 (DEC-256 ; contrat du `L106`, partie B) : la batterie contre la porte 1, ligne 9 contre le
# `L188` (DEC-322) ; rouge seulement si la même ligne sort de sa bande, du même côté, sur les deux séries de graines.
# Ligne 4 (D-82) cachée tant que le propriétaire n'a pas tranché sa référence : `--sans-ligne-4`
def cumulative(ref: dict, l188: dict, cand: dict, hidden: tuple[str, ...] = ()) -> list[dict]:
    late = {r["ligne"].nom: r for r in battery(l188, cand)}
    rows = []
    for r in battery(ref, cand):
        if r["ligne"].nom.startswith(hidden):
            continue
        if r["ligne"].nom.startswith("9."):
            rows += [{**r, "verdict": "info, contre la porte 1"}, {**late[r["ligne"].nom], "verdict": late[r["ligne"].nom]["verdict"]}]
        else:
            rows.append(r)
    return rows


def confirmed(first: list[dict], second: list[dict]) -> list[str]:
    """Lignes sorties de leur bande du même côté sur les deux séries."""
    return [a["ligne"].nom for a, b in zip(first, second, strict=True)
            if a["verdict"] == b["verdict"] == "alerte" and a["écart"] * b["écart"] > 0]


def drift(docs: dict[str, dict], hidden: tuple[str, ...] = ()) -> str:
    series = [cumulative(docs[f"banc-ref{k}"], docs[f"banc-l188{k}"], docs[f"banc-cand{k}"], hidden) for k in ("", "-rejeu")]
    if set(docs["banc-cand"]["matchs"]) & set(docs["banc-cand-rejeu"]["matchs"]):
        raise ValueError("le rejeu reprend des graines de la série")
    reds = confirmed(*series)
    out = [f"{name}\n{render_battery(rows)}" for name, rows in zip(("SÉRIE", "REJEU"), series)]
    if hidden:
        out.append(f"Lignes non lues : {', '.join(hidden)}")
    return "\n\n".join([*out, f"Dérive confirmée sur les deux séries (rouge) : {' ; '.join(reds) or 'aucune'}"])


# Gardes exécutables des dettes acceptées (DEC-155) : registre versionné `docs/agents/gardes-dettes.json`, lu par
# `tests/test_gardes_dettes.py` dans la suite par défaut ; série périmée (empreinte de `v2engine/` changée) = échec
REGISTRE_GARDES = "docs/agents/gardes-dettes.json"


def engine_fingerprint(root: str = ".") -> str:
    """sha256 des fichiers `.py` de `v2engine/` (chemin et contenu, fins de ligne ramenées à LF : Windows et Linux)."""
    import hashlib
    from pathlib import Path
    h = hashlib.sha256()
    base = Path(root) / "v2engine"
    for path in sorted(base.rglob("*.py")):
        h.update(path.relative_to(base).as_posix().encode("utf-8") + b"\0")
        h.update(path.read_bytes().replace(b"\r\n", b"\n") + b"\0")
    return h.hexdigest()


def debt_guards(registre: dict, docs: dict[str, dict]) -> list[dict]:
    """Une ligne par dette : série courante contre sa référence, bande de garde dans les deux sens."""
    cand = docs[registre["série courante"]["fichier"]]
    rows = []
    for d in registre["dettes"]:
        ref = docs[d["référence"]]
        same_matches(ref, cand)
        ref_v, cand_v, s = paired(values(ref, d["clé"]), values(cand, d["clé"]))
        band = guard_band(ref_v, s)
        rows.append({"dette": d["dette"], "clé": d["clé"], "référence": ref_v, "candidat": cand_v,
                     "écart": s["moyenne"], "bande": band, "n": s["n"],
                     "hors bande": out_of_band(DEUX, ref_v, s["moyenne"], band)})
    return rows


def _load(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def values(doc: dict, extract: str | Callable[[dict], float | None]) -> dict[int, float]:
    """Valeur par graine : clé du banc (`par match`, alignée sur `matchs`) ou fonction d'un match de sonde."""
    if isinstance(extract, str):
        if "par match" not in doc:  # relevé de sonde : clé de chaque match
            return {m["match"]: m[extract] for m in doc["matchs"] if m[extract] is not None}
        return {g: v for g, v in zip(doc["matchs"], doc["par match"][extract]) if v is not None}
    out = {}
    for m in doc["matchs"]:
        v = extract(m)
        if v is not None:
            out[m["match"]] = v
    return out


def paired(ref: dict[int, float], cand: dict[int, float]) -> tuple[float, float, dict]:
    seeds = sorted(set(ref) & set(cand))
    if len(seeds) < 10:
        raise ValueError(f"moins de 10 graines appariées ({len(seeds)})")
    s = summary([cand[g] - ref[g] for g in seeds])
    return statistics.fmean(ref[g] for g in seeds), statistics.fmean(cand[g] for g in seeds), s


def holm(pvalues: list[float], alpha: float = ALPHA) -> list[bool]:
    """Rejet de Holm (pas à pas descendant) : la i-ème plus petite p est comparée à alpha / (n - i)."""
    order = sorted(range(len(pvalues)), key=lambda i: pvalues[i])
    rejected, stop = [False] * len(pvalues), False
    for rank, i in enumerate(order):
        if not stop and pvalues[i] <= alpha / (len(pvalues) - rank):
            rejected[i] = True
        else:
            stop = True
    return rejected


def wrong_side(ligne: Ligne, ref_mean: float, diff: float) -> bool:
    """Hors de la bande (ou du seuil absolu) dans le mauvais sens."""
    if ligne.absolu is not None:  # seuil atteint compte (« hausse d'au moins 0,05 »)
        size, limit = diff, ligne.absolu
        return {HAUSSE: size >= limit, BAISSE: size <= -limit, DEUX: abs(size) >= limit}[ligne.sens]
    if not ref_mean:
        return diff != 0.0 and (ligne.sens == DEUX or (diff > 0) == (ligne.sens == HAUSSE))
    size, limit = diff / abs(ref_mean), ligne.bande
    return {HAUSSE: size > limit, BAISSE: size < -limit, DEUX: abs(size) > limit}[ligne.sens]


def table(lignes: tuple[Ligne, ...], docs: dict[str, dict]) -> list[dict]:
    rows = []
    for ligne in lignes:
        ref_v, cand_v, s = paired(values(docs[ligne.ref], ligne.extract), values(docs[ligne.cand], ligne.extract))
        rows.append({"ligne": ligne, "référence": ref_v, "candidat": cand_v, "écart": s["moyenne"],
                     "demi-ic": (s["ic95"][1] - s["ic95"][0]) / 2, "p": p_value(s), "n": s["n"]})
    tested = [r for r in rows if not r["ligne"].info]
    for r, rejected in zip(tested, holm([r["p"] for r in tested])):
        wrong = wrong_side(r["ligne"], r["référence"], r["écart"])
        r["holm"] = rejected
        r["verdict"] = "ROUGE" if rejected and wrong else ("alerte" if r["p"] < ALPHA and wrong else "vert")
    for r in rows:
        r.setdefault("verdict", "info")
    return rows


def render(rows: list[dict]) -> str:
    tested = sum(not r["ligne"].info for r in rows)
    out = [f"Famille de {tested} tests appariés par graine, Holm à {ALPHA:g} ; bande de la ligne (5 % par défaut) "
           f"ou seuil absolu ; une ligne « info » est rapportée sans verdict.", ""]
    for r in rows:
        ligne = r["ligne"]
        rel = r["écart"] / r["référence"] if r["référence"] else float("nan")
        rule = (f"seuil absolu {ligne.absolu:g}" if ligne.absolu is not None else f"bande {ligne.bande:.0%}")
        holm_txt = "" if ligne.info else (" ; significatif après Holm" if r["holm"] else " ; non significatif après Holm")
        out.append(f"{ligne.nom}\n  référence {r['référence']:.4g} ; candidat {r['candidat']:.4g} ; écart "
                   f"{r['écart']:+.4g} ± {r['demi-ic']:.2g} ({rel:+.1%}) ; p = {r['p']:.3g}{holm_txt} ; n = {r['n']} ; "
                   f"rouge si {ligne.sens}, {rule} ; {r['verdict']}")
    reds = sum(r["verdict"] == "ROUGE" for r in rows)
    alerts = sum(r["verdict"] == "alerte" for r in rows)
    out += ["", f"Rouges : {reds} ; alertes : {alerts} (rejouées sur les graines 100 à 199 avant le verdict)"]
    return "\n".join(out)


def main(argv: list[str]) -> None:
    hidden = ("4.",) if "--sans-ligne-4" in argv else ()
    porte, *pairs = [a for a in argv if a != "--sans-ligne-4"]
    paths = dict(p.split("=", 1) for p in pairs)
    if porte == "batterie":
        missing = {"banc-ref", "banc-cand"} - set(paths)
        if missing:
            raise SystemExit(f"relevés manquants : {', '.join(sorted(missing))}")
        print(render_battery(battery(_load(paths["banc-ref"]), _load(paths["banc-cand"]))))
        return
    if porte == "temoins":
        numeros = sorted(role[4:] for role in paths if role.startswith("cand"))
        print(render_witnesses(witnesses([(_load(paths[f"ref{n}"]), _load(paths[f"cand{n}"])) for n in numeros])))
        return
    if porte == "derive":
        roles = [f"banc-{who}{k}" for k in ("", "-rejeu") for who in ("ref", "l188", "cand")]
        if missing := sorted(set(roles) - set(paths)):
            raise SystemExit(f"relevés manquants : {', '.join(missing)}")
        print(drift({role: _load(paths[role]) for role in roles}, hidden))
        return
    lignes = PORTES[porte]
    needed = {r for ligne in lignes for r in (ligne.ref, ligne.cand)}
    missing = needed - set(paths)
    if missing:
        raise SystemExit(f"relevés manquants : {', '.join(sorted(missing))}")
    docs = {role: _load(paths[role]) for role in needed}
    print(render(table(lignes, docs)))


if __name__ == "__main__":
    main(sys.argv[1:])
