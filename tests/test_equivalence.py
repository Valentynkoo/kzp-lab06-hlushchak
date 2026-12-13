from pathlib import Path

from kzp_lab06.analysis import make_summary
from kzp_lab06.cli import main
from kzp_lab06.loader import load_movies
from kzp_lab06.reporting import format_report

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "movies.csv"
FIXTURES = ROOT / "tests" / "fixtures"


def test_report_matches_lab06_report_byte_for_byte() -> None:
    text = format_report(make_summary(load_movies(DATA)))

    assert text == (FIXTURES / "report-lab06.txt").read_text(encoding="utf-8")


def test_report_with_custom_threshold_matches_lab06_report() -> None:
    text = format_report(make_summary(load_movies(DATA), minimum_rating=9.0))

    assert text == (FIXTURES / "report-lab06-min9.txt").read_text(encoding="utf-8")


def test_cli_output_file_matches_lab06_report(tmp_path: Path) -> None:
    output = tmp_path / "summary.txt"

    assert main([str(DATA), str(output)]) == 0

    # read_text зводить CRLF до LF, тож Git із autocrlf на Windows не ламає порівняння.
    expected = (FIXTURES / "report-lab06.txt").read_text(encoding="utf-8")
    assert output.read_bytes() == expected.encode("utf-8")


def test_mixed_subtypes_do_not_change_report_format(tmp_path: Path) -> None:
    output = tmp_path / "mixed.txt"

    assert main([str(ROOT / "data" / "movies-mixed.csv"), str(output)]) == 0

    lines = output.read_text(encoding="utf-8").splitlines()
    assert lines[0] == "Поріг рейтингу: 8.0"
    assert "Рекомендації:" not in lines
