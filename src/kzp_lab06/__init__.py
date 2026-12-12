"""Каталог фільмів: обробка CSV засобами Python (лабораторна робота 6, варіант 8)."""

from .analysis import (
    average_rating,
    count_by_director,
    longest_movie,
    make_summary,
    select_top_rated,
    unique_directors,
)
from .errors import DataError
from .loader import load_movies
from .reporting import format_report, write_report

__version__ = "0.1.0"

__all__ = [
    "DataError",
    "__version__",
    "average_rating",
    "count_by_director",
    "format_report",
    "load_movies",
    "longest_movie",
    "make_summary",
    "select_top_rated",
    "unique_directors",
    "write_report",
]
