"""Обчислення над об'єктами фільмів: відбір, агрегування, множина режисерів, підсумок.

Модуль не відкриває файлів, не форматує текст і не перевіряє конкретний підтип фільму.
"""

from collections.abc import Iterable

from .models import Movie, MovieSummary

NUMERIC_FIELDS = ("year", "duration", "rating")
DEFAULT_MINIMUM_RATING = 8.0


def select_top_rated(
    movies: Iterable[Movie], minimum_rating: float = DEFAULT_MINIMUM_RATING
) -> list[Movie]:
    """Відбирає фільми з оцінкою не нижчою за поріг (rating >= minimum_rating)."""
    return [movie for movie in movies if movie.rating >= minimum_rating]


def unique_directors(movies: Iterable[Movie]) -> set[str]:
    """Повертає множину унікальних режисерів."""
    return {movie.director for movie in movies}


def count_by_director(movies: list[Movie]) -> dict[str, int]:
    """Рахує фільми за режисерами; ключі йдуть у алфавітному порядку."""
    directors = unique_directors(movies)
    # sorted() робить порядок ключів незалежним від порядку рядків у файлі.
    return {
        director: sum(1 for movie in movies if movie.director == director)
        for director in sorted(directors)
    }


def average_rating(movies: list[Movie]) -> float | None:
    """Середня оцінка; для порожнього списку — None (даних для середнього немає)."""
    if not movies:
        return None
    return sum(movie.rating for movie in movies) / len(movies)


def longest_movie(movies: list[Movie]) -> Movie | None:
    """Найдовший фільм; за однакової тривалості обирається менша назва за алфавітом."""
    if not movies:
        return None
    return min(movies, key=lambda movie: (-movie.duration, movie.title))


def rank_by_recommendation(movies: Iterable[Movie]) -> list[Movie]:
    """Впорядковує фільми за спаданням оцінки рекомендації; за рівності — за sort_key."""
    return sorted(movies, key=lambda movie: (-movie.recommendation_score(), *movie.sort_key()))


def make_summary(
    movies: list[Movie],
    *metrics: str,
    minimum_rating: float = DEFAULT_MINIMUM_RATING,
    **labels: str,
) -> MovieSummary:
    """Будує незмінний підсумок для відібраних фільмів.

    metrics — назви числових полів, суму яких треба додати до підсумку;
    minimum_rating — поріг відбору; labels — підписи метрик (ключ = назва метрики).
    Невідома метрика або підпис для нерозпізнаної метрики дають ValueError.
    """
    unknown = [metric for metric in metrics if metric not in NUMERIC_FIELDS]
    if unknown:
        raise ValueError(f"Невідома метрика: {', '.join(unknown)}")
    stray = [name for name in labels if name not in metrics]
    if stray:
        raise ValueError(f"Підпис для метрики, якої немає серед аргументів: {', '.join(stray)}")
    selected = select_top_rated(movies, minimum_rating)
    # Для порожнього відбору сума дорівнює 0.0 — це не помилка.
    totals = tuple(
        (labels.get(metric, metric), sum(float(getattr(movie, metric)) for movie in selected))
        for metric in metrics
    )
    return MovieSummary(
        minimum_rating=minimum_rating,
        count=len(selected),
        directors=frozenset(unique_directors(selected)),
        director_counts=tuple(count_by_director(selected).items()),
        average_rating=average_rating(selected),
        longest=longest_movie(selected),
        totals=totals,
    )
