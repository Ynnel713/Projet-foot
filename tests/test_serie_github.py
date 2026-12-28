"""Séries sur GitHub Actions (`scripts/serie_github.py`) : découpage, lancement d'un lot, retour par le journal."""
import hashlib
import json
import os

import pytest

from scripts import serie_github as g


def sha(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def series(name="a", ref="", start=0, number=10, command="", gather=""):
    return {"nom": name, "ref": ref, "debut": start, "n": number, "commande": command, "reunir": gather}


def test_lots_cover_each_match_once() -> None:
    lots = g.lots(g.check({"par_machine": 4, "series": [series(start=100), series("b", "abc", number=4)]}))
    assert [(x["nom"], x["ref"], x["debut"], x["n"]) for x in lots] == [("a", "", 100, 4), ("a", "", 104, 4), ("a", "", 108, 2), ("b", "abc", 0, 4)]


@pytest.mark.parametrize("plan", [
    {"par_machine": 4, "series": [series(), series()]},  # même nom : les fichiers se mélangeraient
    {"par_machine": 4, "series": [series("a.b")]},  # le point sépare le nom du premier match
    {"par_machine": 4, "series": [series(number=0)]},
    {"par_machine": 1, "series": [series(number=257)]},  # limite de GitHub
])
def test_bad_plan_is_refused(plan) -> None:
    with pytest.raises(AssertionError):
        g.check(plan)


@pytest.mark.parametrize("ref, folder", [("", "outils"), ("abc", "moteur")])
def test_lot_runs_in_the_engine_folder(tmp_path, monkeypatch, ref, folder) -> None:
    (tmp_path / "outils").mkdir()
    (tmp_path / "moteur").mkdir()
    (tmp_path / "outils" / "s.py").write_text("import os, sys\nopen(sys.argv[3] + '/r.txt', 'w').write(' '.join([os.path.basename(os.getcwd()), *sys.argv[1:3]]))")
    monkeypatch.chdir(tmp_path)
    g.play({"nom": "a", "ref": ref, "debut": 8, "n": 4, "commande": "{outils}/s.py {debut} {n} {sortie}"})
    assert (tmp_path / "sortie" / "r.txt").read_text() == f"{folder} 8 4"
    assert json.loads((tmp_path / "sortie" / "lot-8.liste").read_text()) == {"r.txt": sha(f"{folder} 8 4")}


@pytest.mark.parametrize("lists, files, message", [
    ([{"a": "1"}, {"b": "2"}], {"a": "1", "b": "2"}, None),
    ([{"a": "1", "moteur": "m"}, {"b": "2", "moteur": "m"}], {"a": "1", "b": "2", "moteur": "m"}, None),  # même contenu
    ([{"a": "1"}, {"a": "2"}], {"a": "2"}, "même nom"),
    ([{"a": "1"}, {"b": "2"}], {"a": "1"}, "manquants"),
    ([{"a": "1"}], {"a": "autre"}, "abîmés"),
    ([], {"a": "1"}, "manquants"),
])
def test_gathered_files_are_all_there_and_none_overwritten(tmp_path, lists, files, message) -> None:
    for k, written in enumerate(lists):
        (tmp_path / f"lot-{k}.liste").write_text(json.dumps({name: sha(text) for name, text in written.items()}))
    for name, text in files.items():
        (tmp_path / name).write_text(text)
    if message is None:
        g.lot_files(str(tmp_path))
        assert sorted(os.listdir(tmp_path)) == sorted(files)  # les listes ne passent pas à la commande de réunion
    else:
        with pytest.raises(AssertionError, match=message):
            g.lot_files(str(tmp_path))


def through_the_log(tmp_path, monkeypatch, capfd, data: bytes) -> str:
    (tmp_path / "entree").mkdir()
    (tmp_path / "entree" / "f.bin").write_bytes(data)
    (tmp_path / "entree" / "lot-0.liste").write_text(json.dumps({"f.bin": hashlib.sha256(data).hexdigest()}))
    monkeypatch.chdir(tmp_path)
    g.gather(series())
    return "\n".join("2026-12-27T08:00:00Z " + line for line in ["autre ligne", *capfd.readouterr().out.splitlines()])


def test_files_come_back_unchanged_through_the_log(tmp_path, monkeypatch, capfd) -> None:
    data = os.urandom(50_000)  # plusieurs lignes « suite »
    log = through_the_log(tmp_path, monkeypatch, capfd, data)
    assert log.count(" suite ") > 1
    assert list(g.read_log(log)) == [("a", "f.bin", data)]


def test_damaged_log_is_refused(tmp_path, monkeypatch, capfd) -> None:
    log = through_the_log(tmp_path, monkeypatch, capfd, b"x" * 100)
    head = log.index("fichier a f.bin ") + len("fichier a f.bin ")
    broken = log[:head] + ("0" if log[head] != "0" else "1") + log[head + 1:]
    with pytest.raises(AssertionError, match="abîmé"):
        list(g.read_log(broken))


@pytest.mark.parametrize("end", [" fin", " total", " fichier"])
def test_cut_log_is_refused(tmp_path, monkeypatch, capfd, end) -> None:
    log = through_the_log(tmp_path, monkeypatch, capfd, b"x" * 100)
    with pytest.raises(AssertionError, match="incomplet"):
        list(g.read_log(log[:log.index(end)]))


def test_log_missing_one_file_is_refused(tmp_path, monkeypatch, capfd) -> None:
    log = through_the_log(tmp_path, monkeypatch, capfd, b"x" * 100)
    with pytest.raises(AssertionError, match="incomplet : 1 fichiers sur 2"):
        list(g.read_log(log.replace("total 1", "total 2")))


def test_jobs_are_read_page_by_page_and_counted(monkeypatch) -> None:
    jobs = [{"id": i} for i in range(70)]

    def api(path):
        assert "per_page=30" in path
        page = int(path.split("&page=")[1])
        return json.dumps({"total_count": 70, "jobs": jobs[30 * (page - 1):30 * page]})
    monkeypatch.setattr(g, "api", api)
    assert g.jobs_of({"id": 1}) == jobs
    monkeypatch.setattr(g, "api", lambda path: json.dumps({"total_count": 70, "jobs": jobs[:30] if path.endswith("=1") else []}))
    with pytest.raises(AssertionError, match="30 tâches lues sur 70"):
        g.jobs_of({"id": 1})
