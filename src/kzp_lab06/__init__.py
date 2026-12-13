"""Каталог фільмів: обробка CSV засобами Python (лабораторні роботи 6–7, варіант 8)."""

from .analysis import (
    average_rating,
    count_by_director,
    longest_movie,
    make_summary,
    rank_by_recommendation,
    select_top_rated,
    unique_directors,
)
from .errors import DataError
from .loader import load_movies
from .models import Documentary, FeatureFilm, Movie, MovieSummary, Scored, best_movie
from .reporting import format_recommendations, format_report, write_report

__version__ = "0.2.0"

__all__ = [
    "DataError",
    "Documentary",
    "FeatureFilm",
    "Movie",
    "MovieSummary",
    "Scored",
    "__version__",
    "average_rating",
    "best_movie",
    "count_by_director",
    "format_recommendations",
    "format_report",
    "load_movies",
    "longest_movie",
    "make_summary",
    "rank_by_recommendation",
    "select_top_rated",
    "unique_directors",
    "write_report",
]
