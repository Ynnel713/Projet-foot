"""Suite de tests répartie sur GitHub : tous les fichiers joués une fois, échecs et manques toujours dits."""

from __future__ import annotations

import json

from scripts import suite_github as sg


def _lot(folder, k: int, body: str, files: list[str], total: int = 2) -> None:
    (folder / f"suite-{k:02d}.xml").write_text(f"<testsuites><testsuite>{body}</testsuite></testsuites>", encoding="utf-8")
    (folder / f"suite-{k:02d}.json").write_text(json.dumps({"fichiers": files, "total": total}), encoding="utf-8")


def test_every_test_file_is_played_exactly_once() -> None:
    parts = [sg.files()[k::24] for k in range(24)]
    assert sorted(f for p in parts for f in p) == sg.files() and "tests/test_suite_github.py" in sg.files()


def test_archived_tools_are_left_out_unless_asked_for(monkeypatch) -> None:
    monkeypatch.delenv("OUTILS", raising=False)
    short = set(sg.files())
    monkeypatch.setenv("OUTILS", "1")
    out = set(sg.files()) - short
    assert {"tests/test_sonde_choix.py", "tests/test_mesure_duels.py"} <= out
    assert all("engine" not in f and "99_contre_11" not in f for f in out)  # jamais un test du moteur


def test_the_summary_counts_and_names_failures_and_missing_files(tmp_path) -> None:
    _lot(tmp_path, 0, '<testcase classname="t.a" name="ok"/><testcase classname="t.a" name="ko"><failure message="rouge"/></testcase>', ["a"])
    count, failed, missing = sg.summary(str(tmp_path))
    assert count == {"passés": 1, "échoués": 1, "ignorés": 0} and failed == ["t.a::ko : rouge"]
    assert missing == ["1 fichiers de tests non joués"]
    _lot(tmp_path, 1, '<testcase classname="t.b" name="no"><skipped/></testcase>', ["b"])
    count, _, missing = sg.summary(str(tmp_path))
    assert count["ignorés"] == 1 and missing == []
