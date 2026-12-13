"""Об'єктна модель каталогу: базовий фільм, два підтипи, протокол і незмінний підсумок.

Модуль не читає файлів і не форматує звіт: він описує лише стан і поведінку об'єктів.
"""

import math
from dataclasses import dataclass
from typing import Protocol

MIN_RATING = 0.0
MAX_RATING = 10.0
KIND_FEATURE = "feature"
KIND_DOCUMENTARY = "documentary"


class Scored(Protocol):
    """Описує протокол об'єктів, що мають оцінку рекомендації."""

    def recommendation_score(self) -> float:
        """Повертає оцінку рекомендації об'єкта."""
        ...


class Movie:
    """Базовий фільм зі спільним станом, перевіреним у властивостях."""

    kind = ""

    def __init__(self, title: str, director: str, year: int, duration: int, rating: float) -> None:
        """Створює фільм; кожне поле проходить перевірку у своєму setter."""
        self.title = title
        self.director = director
        self.year = year
        self.duration = duration
        self.rating = rating

    @property
    def title(self) -> str:
        """Повертає назву фільму."""
        return self._title

    @title.setter
    def title(self, value: str) -> None:
        """Встановлює непорожню назву без крайніх пробілів."""
        text = value.strip()
        if not text:
            raise ValueError("title не може бути порожнім")
        self._title = text

    @property
    def director(self) -> str:
        """Повертає режисера."""
        return self._director

    @director.setter
    def director(self, value: str) -> None:
        """Встановлює непорожнє ім'я режисера без крайніх пробілів."""
        text = value.strip()
        if not text:
            raise ValueError("director не може бути порожнім")
        self._director = text

    @property
    def year(self) -> int:
        """Повертає рік випуску."""
        return self._year

    @year.setter
    def year(self, value: int) -> None:
        """Встановлює додатний рік."""
        if value <= 0:
            raise ValueError("year має бути додатним")
        self._year = value

    @property
    def duration(self) -> int:
        """Повертає тривалість у хвилинах."""
        return self._duration

    @duration.setter
    def duration(self, value: int) -> None:
        """Встановлює додатну тривалість."""
        if value <= 0:
            raise ValueError("duration має бути додатною")
        self._duration = value

    @property
    def rating(self) -> float:
        """Повертає оцінку."""
        return self._rating

    @rating.setter
    def rating(self, value: float) -> None:
        """Встановлює оцінку від 0 до 10 включно; nan і inf відхиляються."""
        # Усередині setter записується _rating: звернення до self.rating дало б рекурсію.
        if not math.isfinite(value) or not MIN_RATING <= value <= MAX_RATING:
            raise ValueError(f"rating має бути від {MIN_RATING:g} до {MAX_RATING:g}")
        self._rating = float(value)

    def recommendation_score(self) -> float:
        """Оголошує операцію оцінювання, яку реалізують підтипи."""
        raise NotImplementedError

    def sort_key(self) -> tuple[float, str]:
        """Ключ впорядкування: вища оцінка першою, за рівності — назва за алфавітом."""
        return (-self.rating, self.title)

    def _state(self) -> tuple:
        """Повертає повний стан фільму для порівняння."""
        return (self.title, self.director, self.year, self.duration, self.rating)

    def __str__(self) -> str:
        """Повертає коротке подання для читача."""
        return f"{self.title} ({self.director}, {self.year}, {self.duration} хв)"

    def __repr__(self) -> str:
        """Повертає діагностичне подання об'єкта."""
        return (
            f"{type(self).__name__}(title={self.title!r}, director={self.director!r}, "
            f"year={self.year!r}, duration={self.duration!r}, rating={self.rating!r})"
        )

    def __eq__(self, other: object) -> bool:
        """Порівнює фільми одного конкретного підтипу за повним станом."""
        if not isinstance(other, Movie):
            return NotImplemented
        return type(self) is type(other) and self._state() == other._state()

    # Об'єкт змінюваний (є setter-и), тому він не хешується: __eq__ вимикає __hash__.
    __hash__ = None  # type: ignore[assignment]


class FeatureFilm(Movie):
    """Ігровий фільм: довша тривалість трохи підвищує оцінку рекомендації."""

    kind = KIND_FEATURE

    def recommendation_score(self) -> float:
        """Обчислює оцінку: rating * 10 + duration / 20."""
        return self.rating * 10 + self.duration / 20


class Documentary(Movie):
    """Документальний фільм: коротша тривалість підвищує оцінку рекомендації."""

    kind = KIND_DOCUMENTARY

    def recommendation_score(self) -> float:
        """Обчислює оцінку: rating * 10 - duration / 20."""
        return self.rating * 10 - self.duration / 20


@dataclass(frozen=True)
class MovieSummary:
    """Незмінний підсумок для відібраних фільмів."""

    minimum_rating: float
    count: int
    directors: frozenset[str]
    director_counts: tuple[tuple[str, int], ...]
    average_rating: float | None
    longest: Movie | None
    totals: tuple[tuple[str, float], ...] = ()


def best_movie(movies: list[Scored]) -> Scored | None:
    """Повертає об'єкт із найбільшою оцінкою рекомендації або None для порожнього входу."""
    # Функція знає лише про recommendation_score, тому новий підтип не потребує змін тут.
    return max(movies, key=lambda movie: movie.recommendation_score(), default=None)
