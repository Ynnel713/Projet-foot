"""Séries de matchs sur GitHub Actions (dépôt public, machines gratuites ; workflow `.github/workflows/series.yml`).

  python scripts/serie_github.py preparer NOM serie.json [--avec CHEMIN ...]   (affiche la commande d'envoi à lancer)
  python scripts/serie_github.py etat NOM
  python scripts/serie_github.py recuperer NOM DOSSIER                         (DOSSIER/<série>/ : les fichiers réunis)

`serie.json` : {"par_machine": 4, "series": [{"nom", "ref", "debut", "n", "commande", "reunir"}]}. `ref` vide : le code présent ; sinon
une ancienne révision déjà publiée, jouée avec les outils présents. `commande` : arguments de Python, lancés depuis le dossier du
moteur ; `{debut}`, `{n}`, `{sortie}` et `{outils}` y sont remplacés. `reunir` : même
principe, une fois tous les lots joués et rangés dans `{entree}` ; vide : les fichiers des lots reviennent tels quels.
Le résultat revient compressé dans le journal du travail « reunir » (les fichiers rangés par GitHub sont chez un hébergeur que
le réseau du poste cloud n'autorise pas) : quelques Mo au plus par série, jamais les relevés match par match du banc.

`preparer` photographie le dossier de travail (`PARTS`, plus `--avec`) dans un commit à part, sur l'index temporaire d'un fichier
à lui : ni la branche en cours, ni son index ne changent. L'envoi reste une commande visible, que le verrou contrôle : seules
les branches `mesure/…` y passent sans clôture. Ce code est PUBLIC dès l'envoi.
"""
import base64
import hashlib
import json
import lzma
import os
import re
import shlex
import subprocess
import sys
import tempfile
from collections.abc import Iterator

REPO = "Ynnel713/Projet-foot"
MARK = "@@serie-github"
LISTE = ".liste"  # fichiers rendus par un lot, contrôlés à la réunion
PARTS = ["v2engine", "scripts", "src", "tests", ".github/workflows/series.yml"]


def git(*args: str, env: dict | None = None) -> str:
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True, env={**os.environ, **(env or {})}).stdout.strip()


def api(path: str, *args: str) -> bytes:
    return subprocess.run(["gh", "api", f"repos/{REPO}/{path}", *args], capture_output=True, check=True).stdout


def check(plan: dict) -> dict:
    names = [s["nom"] for s in plan["series"]]
    assert len(set(names)) == len(names) and all(re.fullmatch(r"[A-Za-z0-9_-]+", n) for n in names), "noms de séries"
    assert plan["par_machine"] > 0 and all(s["n"] > 0 for s in plan["series"])
    assert len(lots(plan)) <= 256, "au plus 256 lots par envoi"
    return plan


def lots(plan: dict) -> list[dict]:
    size = plan["par_machine"]
    return [{"nom": s["nom"], "ref": s["ref"], "debut": k, "n": min(size, s["debut"] + s["n"] - k), "commande": s["commande"]}
            for s in plan["series"] for k in range(s["debut"], s["debut"] + s["n"], size)]


def play(lot: dict) -> None:
    """Un lot, sur une machine de GitHub : `outils` et `moteur` côte à côte, fichiers rendus dans `sortie`."""
    root = os.getcwd()
    out, tools = os.path.join(root, "sortie"), os.path.join(root, "outils")
    os.makedirs(out, exist_ok=True)
    values = {"debut": lot["debut"], "n": lot["n"], "sortie": out, "outils": tools}
    run_there(lot["commande"], values, lot["ref"], root)
    written = {name: digest(os.path.join(out, name)) for name in sorted(os.listdir(out))}
    with open(os.path.join(out, f"lot-{lot['debut']}{LISTE}"), "w", encoding="utf-8") as f:
        json.dump(written, f)


def digest(path: str) -> str:
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def lot_files(folder: str) -> None:
    """Fichiers des lots réunis dans un même dossier : tous là et intacts ; un nom rendu par deux lots n'est admis
    qu'à contenu égal (révision du moteur), sinon l'un écraserait l'autre."""
    lists, written = [n for n in os.listdir(folder) if n.endswith(LISTE)], {}
    for name in lists:
        path = os.path.join(folder, name)
        with open(path, encoding="utf-8") as f:
            for file, value in json.load(f).items():
                assert written.setdefault(file, value) == value, f"deux lots rendent des fichiers différents du même nom : {file}"
        os.remove(path)
    assert lists and written == {n: digest(os.path.join(folder, n)) for n in os.listdir(folder)}, "fichiers de lots manquants, en trop ou abîmés"


def run_there(command: str, values: dict, ref: str, root: str) -> None:
    args = [a.format(**values) for a in shlex.split(command)]
    subprocess.run([sys.executable, *args], cwd=os.path.join(root, "moteur" if ref else "outils"), check=True)


def gather(series: dict) -> None:
    """Sur GitHub : fichiers d'une série réunis, puis écrits dans le journal, compressés, chacun avec son empreinte."""
    root = os.getcwd()
    folder = os.path.join(root, "entree")
    lot_files(folder)
    if series["reunir"]:
        out = os.path.join(root, "reunis")
        os.makedirs(out)
        run_there(series["reunir"], {"debut": series["debut"], "n": series["n"], "entree": folder, "sortie": out,
                                     "outils": os.path.join(root, "outils")}, series["ref"], root)
        folder = out
    names = sorted(os.listdir(folder))
    for name in names:
        with open(os.path.join(folder, name), "rb") as f:
            data = f.read()
        text = base64.b64encode(lzma.compress(data)).decode()
        print(MARK, "fichier", series["nom"], name, hashlib.sha256(data).hexdigest())
        for k in range(0, len(text), 8000):
            print(MARK, "suite", text[k:k + 8000])
        print(MARK, "fin")
    print(MARK, "total", len(names), flush=True)


def prepare(name: str, plan_path: str, extra: list[str]) -> None:
    assert re.fullmatch(r"[A-Za-z0-9._-]+", name), "nom de branche"
    with open(plan_path, encoding="utf-8") as f:
        plan = check(json.load(f))
    for s in plan["series"]:
        if s["ref"]:  # une révision que GitHub n'a pas ferait échouer tous les lots
            api(f"commits/{s['ref']}")
            s["ref"] = git("rev-parse", s["ref"] + "^{commit}")
    with tempfile.TemporaryDirectory() as folder:
        env = {"GIT_INDEX_FILE": os.path.join(folder, "index")}
        git("read-tree", "HEAD", env=env)
        git("add", "--", *PARTS, *extra, env=env)  # respecte .gitignore : ni données externes ni caches
        blob = subprocess.run(["git", "hash-object", "-w", "--stdin"], input=json.dumps(plan, ensure_ascii=False, indent=1),
                              capture_output=True, text=True, check=True).stdout.strip()
        git("update-index", "--add", "--cacheinfo", f"100644,{blob},serie.json", env=env)
        tree = git("write-tree", env=env)
        commit = git("commit-tree", tree, "-p", "HEAD", "-m", f"mesure/{name} : série de mesure, code non validé, ne pas fusionner")
    print(git("diff", "--stat", "HEAD", commit))
    print(f"\n{len(lots(plan))} lots. Fichiers ci-dessus rendus publics par :\ngit push origin {commit}:refs/heads/mesure/{name}")


def read_log(text: str) -> Iterator[tuple[str, str, bytes]]:
    """Fichiers écrits par `gather` dans un journal de GitHub (une date précède chaque ligne) ; empreinte de
    chacun et nombre de fichiers vérifiés, un journal coupé est refusé."""
    head, parts, count, total = None, [], 0, None
    for line in text.splitlines():
        _, mark, content = line.partition(MARK + " ")
        if not mark:
            continue
        kind, *rest = content.split()
        if kind == "fichier":
            head, parts = rest, []
        elif kind == "suite":
            parts.append(rest[0])
        elif kind == "total":
            total = int(rest[0])
        else:
            series, name, digest = head
            data = lzma.decompress(base64.b64decode("".join(parts)))
            assert hashlib.sha256(data).hexdigest() == digest, f"{series}/{name} abîmé"
            count += 1
            yield series, name, data
    assert count and count == total, f"journal incomplet : {count} fichiers sur {total}"


def last_run(name: str) -> dict:
    runs = json.loads(api(f"actions/runs?branch=mesure/{name}&per_page=1"))["workflow_runs"]
    assert runs, f"aucune série lancée pour mesure/{name}"
    return runs[0]


def jobs_of(run: dict) -> list[dict]:
    """Trente par page : au-delà, une réponse trop longue arrive coupée ; compte vérifié contre le total annoncé."""
    found, page = [], 1
    while (answer := json.loads(api(f"actions/runs/{run['id']}/jobs?per_page=30&page={page}")))["jobs"]:
        found, page = found + answer["jobs"], page + 1
    assert len({j["id"] for j in found}) == answer["total_count"], f"{len(found)} tâches lues sur {answer['total_count']}"
    return found


def fetch(name: str, folder: str) -> None:
    run = last_run(name)
    assert run["status"] == "completed" and run["conclusion"] == "success", f"{run['status']}, {run['conclusion']} : {run['html_url']}"
    plan = json.loads(git("show", f"{run['head_sha']}:serie.json"))
    names, seen = {s["nom"] for s in plan["series"]}, set()
    for job in jobs_of(run):
        if job["name"].startswith("reunir"):
            for series, name, data in read_log(api(f"actions/jobs/{job['id']}/logs").decode("utf-8", "replace")):
                assert os.path.basename(name) == name and series in names, f"fichier inattendu : {series}/{name}"
                os.makedirs(os.path.join(folder, series), exist_ok=True)
                with open(os.path.join(folder, series, name), "wb") as f:
                    f.write(data)
                seen.add(series)
                print(series, name, len(data), "octets, empreinte vérifiée")
    assert seen == names, f"séries sans fichier : {names - seen}"


if __name__ == "__main__":
    action, args = sys.argv[1], sys.argv[2:]
    if action == "lots":
        with open("serie.json", encoding="utf-8") as f:
            plan = check(json.load(f))
        print("lots=" + json.dumps(lots(plan), ensure_ascii=False))
        print("series=" + json.dumps(plan["series"], ensure_ascii=False))
    elif action == "lot":
        play(json.loads(os.environ["LOT"]))
    elif action == "reunir":
        gather(json.loads(os.environ["SERIE"]))
    elif action == "preparer":
        prepare(args[0], args[1], args[args.index("--avec") + 1:] if "--avec" in args else [])
    elif action == "etat":
        run = last_run(args[0])
        jobs = jobs_of(run)
        print(run["status"], run["conclusion"], {k: sum((j["conclusion"] or j["status"]) == k for j in jobs)
                                                 for k in {j["conclusion"] or j["status"] for j in jobs}}, run["html_url"])
    elif action == "recuperer":
        fetch(*args)
    else:
        sys.exit(__doc__)
