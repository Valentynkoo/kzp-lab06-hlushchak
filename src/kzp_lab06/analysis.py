"""Обчислення над записами: відбір, агрегування, множина режисерів, підсумок.

Модуль не відкриває файлів і не форматує текст — він лише повертає значення.
"""

from collections.abc import Iterable

Movie = dict[str, object]

NUMERIC_FIELDS = ("year", "duration", "rating")
DEFAULT_MINIMUM_RATING = 8.0
RESERVED_KEYS = frozenset(
    {"minimum_rating", "count", "directors", "director_counts", "average_rating", "longest"}
)


def select_top_rated(
    movies: Iterable[Movie], minimum_rating: float = DEFAULT_MINIMUM_RATING
) -> list[Movie]:
    """Відбирає фільми з оцінкою не нижчою за поріг (rating >= minimum_rating)."""
    return [movie for movie in movies if float(movie["rating"]) >= minimum_rating]


def unique_directors(movies: Iterable[Movie]) -> set[str]:
    """Повертає множину унікальних режисерів."""
    return {str(movie["director"]) for movie in movies}


def count_by_director(movies: list[Movie]) -> dict[str, int]:
    """Рахує фільми за режисерами; ключі йдуть у алфавітному порядку."""
    directors = unique_directors(movies)
    # sorted() робить порядок ключів незалежним від порядку рядків у файлі.
    return {
        director: sum(1 for movie in movies if movie["director"] == director)
        for director in sorted(directors)
    }


def average_rating(movies: list[Movie]) -> float | None:
    """Середня оцінка; для порожнього списку — None (даних для середнього немає)."""
    if not movies:
        return None
    return sum(float(movie["rating"]) for movie in movies) / len(movies)


def longest_movie(movies: list[Movie]) -> Movie | None:
    """Найдовший фільм; за однакової тривалості обирається менша назва за алфавітом."""
    if not movies:
        return None
    return min(movies, key=lambda movie: (-int(movie["duration"]), str(movie["title"])))


def make_summary(
    movies: list[Movie],
    *metrics: str,
    minimum_rating: float = DEFAULT_MINIMUM_RATING,
    **labels: str,
) -> dict[str, object]:
    """Будує підсумок для відібраних фільмів.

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
    result: dict[str, object] = {
        "minimum_rating": minimum_rating,
        "count": len(selected),
        "directors": unique_directors(selected),
        "director_counts": count_by_director(selected),
        "average_rating": average_rating(selected),
        "longest": longest_movie(selected),
    }
    for metric in metrics:
        key = labels.get(metric, metric)
        if key in RESERVED_KEYS:
            raise ValueError(f"Підпис {key} збігається зі службовим ключем підсумку")
        # Для порожнього відбору сума дорівнює 0.0 — це не помилка.
        result[key] = sum(float(movie[metric]) for movie in selected)
    return result
