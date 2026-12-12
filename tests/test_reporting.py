from pathlib import Path

from kzp_lab06.analysis import make_summary
from kzp_lab06.reporting import format_report, write_report

EXPECTED_REPORT = (
    "Поріг рейтингу: 8.0\n"
    "Фільмів у вибірці: 2\n"
    "Режисерів: 2\n"
    "Фільмів за режисерами:\n"
    "  Kubrick: 1\n"
    "  Nolan: 1\n"
    "Середня оцінка: 8.60\n"
    "Найдовший фільм: Inception (Nolan, 148 хв)\n"
)


def sample_movies() -> list[dict]:
    return [
        {"title": "Inception", "director": "Nolan", "year": 2010, "duration": 148, "rating": 8.8},
        {
            "title": "Strangelove",
            "director": "Kubrick",
            "year": 1964,
            "duration": 95,
            "rating": 8.4,
        },
        {"title": "Cats", "director": "Hooper", "year": 2019, "duration": 110, "rating": 2.8},
    ]


def test_format_report_matches_expected_text() -> None:
    assert format_report(make_summary(sample_movies())) == EXPECTED_REPORT


def test_report_does_not_depend_on_input_order() -> None:
    first = format_report(make_summary(sample_movies()))
    second = format_report(make_summary(list(reversed(sample_movies()))))

    assert first == second


def test_report_for_empty_selection_is_explicit() -> None:
    text = format_report(make_summary(sample_movies(), minimum_rating=9.9))

    assert "Фільмів у вибірці: 0" in text
    assert "  немає" in text
    assert "Середня оцінка: немає даних" in text
    assert "Найдовший фільм: немає даних" in text


def test_report_ends_with_single_newline() -> None:
    text = format_report(make_summary(sample_movies()))

    assert text.endswith("\n")
    assert not text.endswith("\n\n")


def test_write_report_writes_utf8_text(tmp_path: Path) -> None:
    output = tmp_path / "report.txt"

    write_report(output, EXPECTED_REPORT)

    assert output.read_text(encoding="utf-8") == EXPECTED_REPORT


def test_write_report_uses_unix_line_endings(tmp_path: Path) -> None:
    output = tmp_path / "report.txt"

    write_report(output, "a\nb\n")

    assert output.read_bytes() == b"a\nb\n"


def test_write_report_creates_missing_directories(tmp_path: Path) -> None:
    output = tmp_path / "nested" / "dir" / "report.txt"

    write_report(output, "Готово\n")

    assert output.read_text(encoding="utf-8") == "Готово\n"


def test_write_report_overwrites_existing_file(tmp_path: Path) -> None:
    output = tmp_path / "report.txt"
    output.write_text("старий вміст", encoding="utf-8")

    write_report(output, "новий\n")

    assert output.read_text(encoding="utf-8") == "новий\n"
