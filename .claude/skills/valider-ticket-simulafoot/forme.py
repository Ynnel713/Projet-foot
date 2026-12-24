"""Contrôle de forme d'un ticket Simulafoot (DEC-260, 24/12/2026). Bibliothèque standard seule, n'écrit rien.

  python -I forme.py --ticket ID --base REV FICHIER...

Remplace la partie mécanique du contrôle qualité. Deux listes en sortie :
  DEFAUT      règle écrite violée, constatée dans le diff ou le ticket : la clôture est BLOQUÉ (`cloture.py decision`) ;
  A_VERIFIER  indice que le script ne sait pas trancher : l'expert le lit, rien n'est bloqué.

Ce que le script ne voit pas : la qualité du test de légitimité, le sens d'une constante, la justesse d'un test, un chiffre exact mais mal interprété."""

from __future__ import annotations

import argparse
import ast
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

REGISTRE = "docs/REGISTRE_CONSTANTES.md"
JOURNAL_DEC = "docs/DECISION_LOG.md"
MOTEUR = "v2engine/"
# Fichiers protégés de CLAUDE.md (« Règles de modification ») ; simulation.py = moteur Poisson.
PROTEGES = ("render/canvas.html", "engine/narrative.py", "engine/narrative_player.py", "engine/ball_events.py",
            "src/ligue1sim/simulation.py", *(f"src/ligue1sim/animation/{m}.py" for m in (
                "types", "serialize", "motion", "sequence_generator", "ball", "templates")))
_NOM_CONSTANTE = re.compile(r"^_?[A-Z][A-Z0-9_]*$")
_DEC = re.compile(r"\bDEC-(\d{3})\b")
_INTERDIT = ((re.compile(r"(?<![\w.])hash\("), "hash()"),
             (re.compile(r"\btime\.(?:time|perf_counter|monotonic)\b|\bdatetime\.(?:now|utcnow|today)\b"), "horloge"))
_RELEVE = re.compile(r"`([A-Za-z0-9][\w./-]*\.(?:log|txt|jsonl|json))`")
_EXCEPTION_NIEE = re.compile(r"\b(?:aucune|sans|pas d.|ni)\s*(?:\w+\s+)?exception|exception\w*\s+(?:non|refus)", re.I)
_DECIMAL = re.compile(r"(?<![\w,.])(\d+),(\d+)(?![\w,])")


def _git(*args: str) -> str:
    r = subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.stdout if r.returncode == 0 else ""


def _arbre(source: str) -> ast.Module:
    try:
        return ast.parse(source)
    except SyntaxError:
        return ast.Module(body=[], type_ignores=[])


def _noms_et_valeurs(cible: ast.expr, valeur: ast.expr) -> list[tuple[str, ast.expr]]:
    """`A, B = 1.0, 2.0` donne chaque nom avec sa valeur ; si les deux côtés ne se répondent pas, la valeur entière."""
    if isinstance(cible, ast.Name):
        return [(cible.id, valeur)]
    if not isinstance(cible, (ast.Tuple, ast.List)):
        return []
    apparies = isinstance(valeur, (ast.Tuple, ast.List)) and len(valeur.elts) == len(cible.elts) and not any(
        isinstance(e, ast.Starred) for e in (*cible.elts, *valeur.elts))
    valeurs = valeur.elts if apparies else [valeur] * len(cible.elts)
    return [p for c, v in zip(cible.elts, valeurs) for p in _noms_et_valeurs(c.value if isinstance(c, ast.Starred) else c, v)]


def constantes(source: str) -> dict[str, str]:
    """Constantes de module qui contiennent un nombre, tables sur plusieurs lignes et affectations à plusieurs noms
    comprises (nom → valeur, sans mise en forme ni commentaire). Les contextes d'attributs (`Contexte(...)`) relèvent de la carte des attributs."""
    trouvees = {}
    for noeud in _arbre(source).body:
        cibles = noeud.targets if isinstance(noeud, ast.Assign) else [noeud.target] if isinstance(noeud, ast.AnnAssign) else []
        valeur = getattr(noeud, "value", None)
        for nom, v in (p for c in cibles if valeur is not None for p in _noms_et_valeurs(c, valeur)):
            contexte = isinstance(v, ast.Call) and getattr(v.func, "id", "") == "Contexte"
            nombre = any(isinstance(n, ast.Constant) and type(n.value) in (int, float) for n in ast.walk(v))
            if nombre and not contexte and _NOM_CONSTANTE.match(nom):
                trouvees[nom] = ast.unparse(v)
    return trouvees


def imports_prives(source: str) -> dict[tuple[str, str], int]:
    """Noms privés importés d'un autre module ((module, nom) → ligne) ; un simple alias privé n'en est pas un."""
    return {("." * n.level + (n.module or ""), a.name): n.lineno for n in ast.walk(_arbre(source))
            if isinstance(n, ast.ImportFrom) for a in n.names if a.name.startswith("_") and not a.name.startswith("__")}


def lignes_ajoutees(avant: str, apres: str) -> list[tuple[int, str]]:
    """Lignes de `apres` en plus de celles de `avant` (numéro, texte) : une ligne déplacée n'est pas nouvelle, un second
    exemplaire l'est."""
    restantes, ajoutees = Counter(avant.splitlines()), []
    for n, ligne in enumerate(apres.splitlines(), 1):
        if restantes[ligne] > 0:
            restantes[ligne] -= 1
        elif ligne.strip():
            ajoutees.append((n, ligne))
    return ajoutees


def inscrite(registre: str, module: str, nom: str) -> str:
    """« oui » : `module.NOM` au registre ; « nom seul » : NOM sans module ; « non » : absente, ou d'un autre module."""
    if re.search(rf"\b{re.escape(module)}\.{re.escape(nom)}\b", registre):
        return "oui"
    return "nom seul" if re.search(rf"(?<![\w.]){re.escape(nom)}\b", registre) else "non"


def exception_citee(ticket_md: str, nom_fichier: str) -> bool:
    """Une ligne du ticket cite l'exception et le fichier, sans la nier."""
    return any(re.search("exception", l, re.I) and nom_fichier in l and not _EXCEPTION_NIEE.search(l)
               for l in ticket_md.splitlines())


def controler_code(chemin: str, avant: str, apres: str, registre: str, connues: set[str]) -> tuple[list[str], list[str]]:
    """Défauts et points à vérifier d'un fichier Python modifié."""
    defauts, a_verifier = [], []
    ajoutees = lignes_ajoutees(avant, apres)
    moteur = chemin.startswith(MOTEUR)
    produit = moteur or chemin.startswith(("api/", "src/"))
    try:
        ast.parse(apres)
    except SyntaxError as e:
        a_verifier.append(f"{chemin}:{e.lineno} : fichier illisible par Python, constantes et imports non contrôlés")
    if moteur:
        anciennes = constantes(avant)
        for nom, valeur in constantes(apres).items():
            if nom not in anciennes:
                etat = inscrite(registre, Path(chemin).stem, nom)
                if etat == "non":
                    defauts.append(f"{chemin} : constante nouvelle {nom} = {valeur[:40]} absente de {REGISTRE}")
                elif etat == "nom seul":
                    a_verifier.append(f"{chemin} : {nom} est au registre sans son module, homonyme possible")
            elif anciennes[nom] != valeur:
                a_verifier.append(f"{chemin} : {nom} passe de {anciennes[nom][:40]} à {valeur[:40]}, décision à citer")
        toutes = apres.splitlines()
        for n, ligne in ajoutees:
            if "AUTHORED:" in ligne and not _DEC.search(" ".join(toutes[n - 1:n + 2])):
                defauts.append(f"{chemin}:{n} : étiquette AUTHORED: sans référence DEC")
            code = ligne.split("#")[0]
            for motif, nom in _INTERDIT:
                if motif.search(code):
                    defauts.append(f"{chemin}:{n} : {nom} interdit dans le moteur (déterminisme)")
    anciens = imports_prives(avant)
    for (module, nom), n in imports_prives(apres).items():
        if (module, nom) not in anciens:
            texte = f"{chemin}:{n} : import privé {nom} depuis {module} (ticket 19)"
            (defauts if produit else a_verifier).append(texte)
    for n, ligne in ajoutees:
        for dec in _DEC.findall(ligne):
            if dec not in connues:
                defauts.append(f"{chemin}:{n} : DEC-{dec} absente de {JOURNAL_DEC}")
    return defauts, a_verifier


def releves_cites(ticket_md: str) -> list[str]:
    return sorted({Path(c).name for c in _RELEVE.findall(ticket_md)})


def chiffres_absents(ticket_md: str, textes: list[str]) -> tuple[list[str], int]:
    """Décimaux du ticket sans équivalent (à l'arrondi près, en valeur ou en %) dans les relevés texte cités."""
    valeurs = [float(v.replace(",", ".")) for t in textes for v in re.findall(r"\d+[.,]\d+", t)]
    absents, total, arrondis = [], 0, {}
    for entier, dec in dict.fromkeys(_DECIMAL.findall(ticket_md)):
        total += 1
        d = len(dec)
        if d not in arrondis:
            arrondis[d] = {round(v, d) for v in valeurs} | {round(100 * v, d) for v in valeurs}
        if round(float(f"{entier}.{dec}"), d) not in arrondis[d]:
            absents.append(f"{entier},{dec}")
    return absents, total


def controler_ticket(ticket_md: str, moteur: bool, connues: set[str], fichiers_connus: set[str],
                     constante_nouvelle: bool = False) -> tuple[list[str], list[str]]:
    defauts, a_verifier = [], []
    if constante_nouvelle and not re.search(r"l[ée]gitimit[ée]", ticket_md, re.I):
        defauts.append("ticket : constante nouvelle sans test de légitimité (docs/AUTHORED_RULES.md, section 2)")
    manques = [nom for nom, motif in (("classification", r"classification"), ("critère d'arrêt", r"crit[èe]res? d.arr[êe]t"),
                                      ("estimation", r"^#+ *Estimation"))
               if not re.search(motif, ticket_md, re.I | re.M)]
    if manques:
        (defauts if moteur else a_verifier).append(f"ticket : {', '.join(manques)} absent(s)")
    inconnues = sorted({d for d in _DEC.findall(ticket_md) if d not in connues})
    if inconnues:
        defauts.append(f"ticket : {', '.join('DEC-' + d for d in inconnues)} absente(s) de {JOURNAL_DEC}")
    perdus = [r for r in releves_cites(ticket_md) if r not in fichiers_connus]
    if perdus:
        a_verifier.append(f"ticket : relevé(s) cité(s) introuvable(s) : {', '.join(perdus)}")
    return defauts, a_verifier


def fichier_ticket(ticket: str) -> Path | None:
    chantier, _, ident = ticket.partition("/")
    candidats = sorted(Path(".scratch", chantier, "issues").glob(f"{ident}-*.md")) if ident else []
    return candidats[0] if len(candidats) == 1 else None


def controler(ticket: str, base: str, fichiers: list[str]) -> tuple[list[str], list[str]]:
    """Contrôle complet, depuis la racine du dépôt."""
    lire = lambda c: Path(c).read_text(encoding="utf-8", errors="replace") if Path(c).is_file() else ""  # noqa: E731
    fichiers = sorted({f.replace("\\", "/") for f in fichiers})
    registre = lire(REGISTRE)
    connues = set(re.findall(r"^### DEC-(\d{3})\b", lire(JOURNAL_DEC), re.M))
    md_chemin = fichier_ticket(ticket)
    md = lire(md_chemin) if md_chemin else ""
    defauts, a_verifier, nouvelle = [], [], False
    for f in fichiers:
        if f in PROTEGES:
            if exception_citee(md, Path(f).name):
                a_verifier.append(f"{f} : fichier protégé, exception citée au ticket, accord du propriétaire à lire")
            else:
                defauts.append(f"{f} : fichier protégé, exception du propriétaire non citée dans le ticket")
        if f.endswith(".py") and Path(f).is_file():
            avant, apres = _git("show", f"{base}:{f}"), lire(f)
            nouvelle |= f.startswith(MOTEUR) and bool(constantes(apres).keys() - constantes(avant).keys())
            d, v = controler_code(f, avant, apres, registre, connues)
            defauts += d
            a_verifier += v
    if md:
        tous = [Path(c) for c in _git("ls-files", "-co", "--exclude-standard", "-z").split("\0") if c]
        d, v = controler_ticket(md, any(f.startswith(MOTEUR) for f in fichiers), connues, {p.name for p in tous},
                                nouvelle)
        defauts += d
        a_verifier += v
        cites = set(releves_cites(md))
        textes = [lire(p) for p in tous if p.name in cites and p.suffix in (".log", ".txt")]
        if textes:
            absents, total = chiffres_absents(md, textes)
            if absents:
                a_verifier.append(f"ticket : {len(absents)} nombre(s) décimal(aux) sur {total} sans équivalent dans les "
                                  f"relevés texte cités : {', '.join(absents[:25])}{'…' if len(absents) > 25 else ''}")
    elif Path(".scratch", ticket.partition("/")[0], "issues").is_dir():
        defauts.append(f"fichier du ticket {ticket} introuvable ou en double")
    return defauts, a_verifier


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    p.add_argument("--ticket", required=True)
    p.add_argument("--base", required=True)
    p.add_argument("fichiers", nargs="+")
    a = p.parse_args()
    if not _git("rev-parse", "--verify", f"{a.base}^{{commit}}"):
        print(f"DEFAUT:révision de base {a.base} introuvable")
        return 1
    defauts, a_verifier = controler(a.ticket, a.base, a.fichiers)
    for d in defauts:
        print(f"DEFAUT:{d}")
    for v in a_verifier:
        print(f"A_VERIFIER:{v}")
    print(f"FORME:{'REFUSÉE' if defauts else 'CONFORME'} ({len(defauts)} défaut(s), {len(a_verifier)} point(s) à vérifier)")
    return 1 if defauts else 0


if __name__ == "__main__":
    sys.exit(main())
