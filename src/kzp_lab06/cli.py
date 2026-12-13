"""Інтерфейс командного рядка: читає CSV, будує підсумок і записує звіт."""

import argparse
import sys
from pathlib import Path

from .analysis import (
    DEFAULT_MINIMUM_RATING,
    make_summary,
    rank_by_recommendation,
    select_top_rated,
)
from .errors import DataError
from .loader import load_movies
from .reporting import format_recommendations, format_report, write_report

EXIT_OK = 0
EXIT_DATA_ERROR = 2


def _use_utf8(stream) -> None:
    """Просить потік працювати в UTF-8, бо консоль Windows може мати іншу кодову сторінку."""
    try:
        stream.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        # Потік без reconfigure (наприклад, підмінений у тесті) лишається як є.
        pass


def build_parser() -> argparse.ArgumentParser:
    """Створює розбирач аргументів командного рядка."""
    parser = argparse.ArgumentParser(
        prog="kzp-lab06",
        description="Будує текстовий звіт за CSV-каталогом фільмів.",
    )
    parser.add_argument("input_csv", type=Path, help="вхідний CSV-файл")
    parser.add_argument("output_report", type=Path, help="файл, у який буде записано звіт")
    parser.add_argument(
        "--min-rating",
        type=float,
        default=DEFAULT_MINIMUM_RATING,
        help=f"мінімальна оцінка для відбору (типово {DEFAULT_MINIMUM_RATING})",
    )
    parser.add_argument(
        "--recommend",
        action="store_true",
        help="дописати до звіту три фільми з найвищою оцінкою рекомендації",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Виконує команду й повертає код завершення: 0 — успіх, 2 — помилка даних."""
    args = build_parser().parse_args(argv)
    _use_utf8(sys.stdout)
    _use_utf8(sys.stderr)
    try:
        movies = load_movies(args.input_csv)
        summary = make_summary(movies, minimum_rating=args.min_rating)
        text = format_report(summary)
        if args.recommend:
            ranked = rank_by_recommendation(select_top_rated(movies, args.min_rating))
            text += format_recommendations(ranked)
        write_report(args.output_report, text)
    except (DataError, OSError) as error:
        # Це межа CLI: тут помилка стає повідомленням для користувача, а не traceback.
        print(f"Помилка даних: {error}", file=sys.stderr)
        return EXIT_DATA_ERROR
    print(f"Звіт записано: {args.output_report}")
    return EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())
