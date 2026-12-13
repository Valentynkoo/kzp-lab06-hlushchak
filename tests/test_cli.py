import os
import subprocess
import sys
from pathlib import Path

import pytest

from kzp_lab06.cli import main

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "movies.csv"
BROKEN = ROOT / "data" / "broken.csv"


def run_module(*arguments: str) -> subprocess.CompletedProcess:
    """Запускає python -m kzp_lab06.cli так, як це робить користувач."""
    env = {**os.environ, "PYTHONPATH": str(ROOT / "src"), "PYTHONIOENCODING": "utf-8"}
    return subprocess.run(
        [sys.executable, "-m", "kzp_lab06.cli", *arguments],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
        check=False,
    )


def test_main_success_writes_report_and_returns_zero(tmp_path: Path, capsys) -> None:
    output = tmp_path / "out" / "summary.txt"

    code = main([str(DATA), str(output)])

    assert code == 0
    text = output.read_text(encoding="utf-8")
    assert "Фільмів у вибірці: 8" in text
    assert "Режисерів: 6" in text
    assert "Найдовший фільм: The Godfather Part II (Francis Ford Coppola, 202 хв)" in text
    assert "Звіт записано" in capsys.readouterr().out


def test_main_reports_data_error_and_returns_two(tmp_path: Path, capsys) -> None:
    output = tmp_path / "summary.txt"

    code = main([str(BROKEN), str(output)])

    captured = capsys.readouterr()
    assert code == 2
    assert "Рядок 3" in captured.err
    assert "duration" in captured.err
    assert "Traceback" not in captured.err
    assert not output.exists()


def test_main_missing_input_returns_two(tmp_path: Path, capsys) -> None:
    code = main([str(tmp_path / "absent.csv"), str(tmp_path / "out.txt")])

    assert code == 2
    assert "Не вдалося прочитати" in capsys.readouterr().err


def test_main_min_rating_changes_selection(tmp_path: Path) -> None:
    output = tmp_path / "summary.txt"

    assert main([str(DATA), str(output), "--min-rating", "9"]) == 0

    text = output.read_text(encoding="utf-8")
    assert "Поріг рейтингу: 9.0" in text
    assert "Фільмів у вибірці: 3" in text


def test_main_empty_selection_still_succeeds(tmp_path: Path) -> None:
    output = tmp_path / "summary.txt"

    assert main([str(DATA), str(output), "--min-rating", "10"]) == 0

    assert "Фільмів у вибірці: 0" in output.read_text(encoding="utf-8")


def test_main_does_not_change_input_file(tmp_path: Path) -> None:
    before = DATA.read_bytes()

    main([str(DATA), str(tmp_path / "summary.txt")])

    assert DATA.read_bytes() == before


def test_main_without_arguments_exits_with_usage_error() -> None:
    with pytest.raises(SystemExit) as info:
        main([])

    assert info.value.code == 2


def test_module_run_success_exit_code(tmp_path: Path) -> None:
    result = run_module(str(DATA), str(tmp_path / "summary.txt"))

    assert result.returncode == 0
    assert (tmp_path / "summary.txt").is_file()


def test_module_run_error_exit_code_and_message(tmp_path: Path) -> None:
    result = run_module(str(BROKEN), str(tmp_path / "summary.txt"))

    assert result.returncode == 2
    assert "Помилка даних: Рядок 3" in result.stderr
    assert "Traceback" not in result.stderr


MIXED = ROOT / "data" / "movies-mixed.csv"
BROKEN_KIND = ROOT / "data" / "broken-kind.csv"


def test_main_recommend_appends_ranked_section(tmp_path: Path) -> None:
    output = tmp_path / "summary.txt"

    assert main([str(MIXED), str(output), "--recommend"]) == 0

    lines = output.read_text(encoding="utf-8").splitlines()
    assert lines[lines.index("Рекомендації:") + 1] == "  The Godfather [feature]: 100.75"
    assert len(lines) - lines.index("Рекомендації:") == 4


def test_main_without_recommend_has_no_section(tmp_path: Path) -> None:
    output = tmp_path / "summary.txt"

    main([str(MIXED), str(output)])

    assert "Рекомендації" not in output.read_text(encoding="utf-8")


def test_main_unknown_kind_returns_two(tmp_path: Path, capsys) -> None:
    code = main([str(BROKEN_KIND), str(tmp_path / "out.txt")])

    assert code == 2
    assert "Рядок 3" in capsys.readouterr().err
