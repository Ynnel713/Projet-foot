"""Contrôle de forme d'une clôture (`.claude/skills/valider-ticket-simulafoot/forme.py`, DEC-260)."""

from __future__ import annotations

import importlib.util
import subprocess
from pathlib import Path

import pytest

_SPEC = importlib.util.spec_from_file_location(
    "forme", Path(__file__).parents[1] / ".claude/skills/valider-ticket-simulafoot/forme.py")
forme = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(forme)

CONNUES = {"100", "260"}
INCONNUE = "DEC-" + "999"  # écrit en deux morceaux : ce fichier passe lui-même au contrôle


def _code(avant: str, apres: str, registre: str = "", chemin: str = "v2engine/x.py"):
    return forme.controler_code(chemin, avant, apres, registre, CONNUES)


def test_new_engine_constant_must_be_registered():
    defauts, _ = _code("", "SEUIL_M = 3.0\n")
    assert len(defauts) == 1 and "SEUIL_M" in defauts[0]
    assert _code("", "SEUIL_M = 3.0\n", registre="| `x.SEUIL_M` | 3 m |") == ([], [])
    assert _code("", "SEUIL_M = 3.0\n", registre="| `x.SEUIL_MAX` |")[0]  # un nom voisin ne suffit pas
    assert _code("", "SEUIL_M = 3.0\n", registre="| `match.SEUIL_M` |")[0]  # l'homonyme d'un autre module non plus
    defauts, a_verifier = _code("", "SEUIL_M = 3.0\n", registre="| `SEUIL_M` 3 m |")  # module non dit : à lire
    assert defauts == [] and "homonyme" in a_verifier[0]


def test_constants_assigned_together_are_seen():
    assert forme.constantes("PRESSED_M, FREE_M = 3.0, 9.0\n") == {"PRESSED_M": "3.0", "FREE_M": "9.0"}
    assert forme.constantes("A, (B, C) = 1, (2, 3)\n") == {"A": "1", "B": "2", "C": "3"}
    assert set(forme.constantes("A, B = bornes(3)\nC, *D = 1, 2, 3\nE = F = 4\n")) == set("ABCDEF")
    assert forme.constantes('A, B = Contexte("a", 0.7), "b"\n') == {}
    assert len(_code("", "PRESSED_M, FREE_M = 3.0, 9.0\n")[0]) == 2
    defauts, a_verifier = _code("P_M, F_M = 3.0, 9.0\n", "P_M, F_M = 4.0, 9.0\n")
    assert defauts == [] and len(a_verifier) == 1 and "P_M" in a_verifier[0]


@pytest.mark.parametrize("ligne", [
    'NOMS = ("a", "b")', 'REMISE = Contexte("remise", 0.7)', "def f():\n    LOCALE = 3", "AUTRE = SEUIL_2", "x = 3.0"])
def test_lines_that_are_not_numeric_constants(ligne):
    assert _code("", ligne + "\n") == ([], [])


def test_annotated_private_and_nested_constants_are_seen():
    source = "_A_M: float = 2.0  # note\nPOINTS: tuple[tuple[float, float], ...] = ((11.0, 0.15), (99.0, 0.03))\n"
    assert set(forme.constantes(source)) == {"_A_M", "POINTS"}


def test_multiline_tables_and_single_letters_are_read():
    table = 'PLACES: dict[str, float] = {\n    "AD": 12.0,  # piston\n    "MC": 4.0,\n}\n'
    assert "PLACES" in _code("", table)[0][0]
    defauts, a_verifier = _code(table, table.replace("12.0", "20.0"))
    assert defauts == [] and "PLACES" in a_verifier[0]
    assert _code(table, table.replace("# piston", "# ailier")) == ([], [])
    assert "G" in forme.constantes("G = 9.81\n")


def test_changed_constant_is_reported_without_blocking():
    defauts, a_verifier = _code("A_M = 2.0\n", "A_M = 2.5\n")
    assert defauts == [] and "2.0" in a_verifier[0] and "2.5" in a_verifier[0]
    assert _code("A_M = 2.0  # avant\n", "A_M = 2.0  # après\n") == ([], [])


def test_constants_outside_the_engine_are_free():
    assert _code("", "TAILLE = 12\n", chemin="scripts/x.py") == ([], [])


def test_authored_label_needs_a_decision():
    assert _code("", "# AUTHORED: relance rapide\npass\n")[0]
    assert _code("", "# AUTHORED: relance rapide\n# (DEC-100)\npass\n") == ([], [])


@pytest.mark.parametrize("ligne", ["k = hash(nom)", "t = time.time()", "d = datetime.now()"])
def test_nondeterministic_calls_are_refused_in_the_engine(ligne):
    assert len(_code("", ligne + "\n")[0]) == 1
    assert _code("", f"# {ligne}\n")[0] == []  # en commentaire
    assert _code(ligne + "\n", ligne + "\n")[0] == []  # déjà là avant le ticket
    assert _code(ligne + "\n", f"{ligne}\nx = 1\n{ligne}\n")[0][0].startswith("v2engine/x.py:3")  # second exemplaire
    assert _code("", "k = player.rehash(1)\n")[0] == []


def test_unreadable_file_is_reported():
    assert "illisible" in _code("", "def (\n")[1][0]


def test_private_import_blocks_product_code_only():
    ligne = "from v2engine.possession import _speed_cap_mps, pressure\n"
    assert "_speed_cap_mps" in _code("", ligne)[0][0]
    defauts, a_verifier = _code("", ligne, chemin="scripts/sonde.py")
    assert defauts == [] and len(a_verifier) == 1
    assert _code("", "from __future__ import annotations\nfrom .match import step\n") == ([], [])


def test_private_import_on_several_lines_and_private_alias():
    assert len(_code("", "from v2engine.match import (\n    step,\n    _launch,\n)\n")[0]) == 1
    assert _code("", "from math import sqrt as _sqrt\n") == ([], [])


def test_new_constant_needs_a_legitimacy_test_in_the_ticket():
    md = "Classification, critère d'arrêt\n## Estimation\n"
    assert "légitimité" in forme.controler_ticket(md, True, CONNUES, set(), constante_nouvelle=True)[0][0]
    assert forme.controler_ticket(md + "Test de légitimité : loi.\n", True, CONNUES, set(), constante_nouvelle=True) == ([], [])


def test_unknown_decision_is_refused():
    assert _code("", f"# voir {INCONNUE}\n")[0]
    assert _code("", "# voir DEC-100\n") == ([], [])


def test_engine_ticket_needs_its_contract_lines():
    complet = "**Classification :** local. **Critère d'arrêt :** C1.\n\n## Estimation\n\n2 h\n"
    assert forme.controler_ticket(complet, True, CONNUES, set()) == ([], [])
    defauts, _ = forme.controler_ticket("**Classification :** local.\n", True, CONNUES, set())
    assert "critère d'arrêt" in defauts[0] and "estimation" in defauts[0]
    defauts, a_verifier = forme.controler_ticket("rien\n", False, CONNUES, set())
    assert defauts == [] and a_verifier


def test_ticket_unknown_decision_blocks_and_missing_record_is_reported():
    md = f"Classification, critère d'arrêt\n## Estimation\n{INCONNUE}, `a-100.log`, `mesures/b.json`, suite `-g100.log`\n"
    defauts, a_verifier = forme.controler_ticket(md, True, CONNUES, {"b.json"})
    assert INCONNUE in defauts[0]
    assert "a-100.log" in a_verifier[0] and "b.json" not in a_verifier[0] and "g100" not in a_verifier[0]


def test_figures_are_searched_in_the_records_with_rounding():
    absents, total = forme.chiffres_absents("2,55 puis 26,7 % et 9,9 ; répété 2,55", ["x 2.5512 y 0.2671"])
    assert (absents, total) == (["9,9"], 3)


def test_protected_files_exist_where_the_rule_says():
    racine = Path(__file__).parents[1]
    assert [f for f in forme.PROTEGES if not (racine / f).is_file()] == []


@pytest.mark.parametrize("ligne, citee", [
    ("Exception accordée par le propriétaire le 24/12/2026 : `ball.py`.", True),
    ("`ball.py` : exception du propriétaire (« oui »).", True),
    ("Aucune exception accordée, `ball.py` non touché.", False),
    ("Sans exception : `ball.py`.", False),
    ("Exception refusée pour `ball.py`.", False),
    ("Exception accordée pour `motion.py`.", False)])
def test_protected_file_exception_must_be_granted(ligne, citee):
    assert forme.exception_citee(ligne, "ball.py") is citee


# --- `controler`, de bout en bout, sur un petit dépôt

CONTRAT = "**Classification :** local. **Critère d'arrêt :** C1. Test de légitimité : loi.\n\n## Estimation\n\n2 h\n"
BALL = "src/ligue1sim/animation/ball.py"


@pytest.fixture
def depot(tmp_path, monkeypatch):
    """Dépôt de base (un arbre git, sans commit) ; `jouer(fichiers)` écrit l'état du ticket et lance le contrôle."""
    monkeypatch.chdir(tmp_path)

    def ecrire(fichiers):
        for chemin, texte in fichiers.items():
            Path(chemin).parent.mkdir(parents=True, exist_ok=True)
            Path(chemin).write_text(texte, encoding="utf-8")

    git = lambda *a: subprocess.run(["git", *a], check=True, capture_output=True, text=True).stdout.strip()  # noqa: E731
    git("init", "-q")
    ecrire({"docs/REGISTRE_CONSTANTES.md": "| `x.CONNUE_M` |\n", "docs/DECISION_LOG.md": "### DEC-100 — a\nvoir DEC-" + "998\n",
            "v2engine/x.py": "A_M = 1.0\n", BALL: "a = 1\n", ".scratch/ch/issues/01-essai.md": CONTRAT})
    git("add", "-A")
    base = git("write-tree")

    def jouer(fichiers, ticket="ch/01"):
        ecrire(fichiers)
        return forme.controler(ticket, base, [f for f in fichiers if f.endswith(".py")])
    return jouer


def test_whole_check_accepts_a_clean_ticket(depot):
    assert depot({"v2engine/x.py": "A_M = 1.0\nCONNUE_M = 2.0  # DEC-100\n"}) == ([], [])


def test_whole_check_refuses_an_unregistered_constant_and_a_missing_legitimacy_test(depot):
    sans = CONTRAT.replace("légitimité", "rien")
    defauts, _ = depot({"v2engine/x.py": "A_M = 1.0\nN_M, O_M = 2.0, 3.0\n", ".scratch/ch/issues/01-essai.md": sans})
    assert [("N_M" in d, "O_M" in d, "légitimité" in d) for d in defauts] == [
        (True, False, False), (False, True, False), (False, False, True)]
    # aucune constante nouvelle : une valeur changée se signale, le test de légitimité n'est pas exigé
    defauts, a_verifier = depot({"v2engine/x.py": "A_M = 1.5\n", ".scratch/ch/issues/01-essai.md": sans})
    assert defauts == [] and "A_M" in a_verifier[0]


def test_whole_check_reads_decisions_from_their_headings_only(depot):
    defauts, _ = depot({"v2engine/x.py": "A_M = 1.0\n# DEC-100, DEC-" + "998\n"})
    assert len(defauts) == 1 and "998" in defauts[0]


def test_whole_check_requires_the_contract_for_the_engine_only(depot):
    vide = {".scratch/ch/issues/01-essai.md": "rien\n"}
    assert "classification" in depot({"v2engine/x.py": "A_M = 1.0\n", **vide})[0][0]
    defauts, a_verifier = depot({"scripts/y.py": "B = 1\n", **vide})
    assert defauts == [] and "classification" in a_verifier[0]


def test_whole_check_protects_the_listed_files(depot):
    ticket = ".scratch/ch/issues/01-essai.md"
    assert "protégé" in depot({BALL: "a = 2\n"})[0][0]
    assert "protégé" in depot({BALL: "a = 2\n", ticket: CONTRAT + "Aucune exception, ball.py intact.\n"})[0][0]
    defauts, a_verifier = depot({BALL: "a = 2\n", ticket: CONTRAT + "Exception accordée : ball.py.\n"})
    assert defauts == [] and "accord du propriétaire" in a_verifier[0]


def test_whole_check_needs_exactly_one_ticket_file(depot):
    code = {"scripts/y.py": "B = 1\n"}
    assert "introuvable" in depot(code, ticket="ch/02")[0][0]
    assert depot(code, ticket="projet/audit") == ([], [])  # clôture hors chantier : pas de fichier ticket
    assert "en double" in depot({**code, ".scratch/ch/issues/01-autre.md": CONTRAT})[0][0]


def test_whole_check_compares_the_figures_with_the_cited_records(depot):
    _, a_verifier = depot({"scripts/y.py": "B = 1\n", ".scratch/ch/mesures/s.log": "x 2.55\n",
                           ".scratch/ch/issues/01-essai.md": CONTRAT + "`s.log` : 2,55 puis 7,77\n"})
    assert len(a_verifier) == 1 and "7,77" in a_verifier[0] and "2,55" not in a_verifier[0]
