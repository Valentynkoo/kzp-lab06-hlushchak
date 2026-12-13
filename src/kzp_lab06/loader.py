"""Читання CSV-каталогу фільмів і перетворення рядків на об'єкти-фільми.

Модуль не друкує звіт і не виконує аналіз: він лише читає файл і створює об'єкти.
Стовпець kind необов'язковий: без нього кожен рядок стає ігровим фільмом (FeatureFilm).
"""

import csv
from pathlib import Path

from .errors import DataError
from .models import KIND_DOCUMENTARY, KIND_FEATURE, Documentary, FeatureFilm, Movie

REQUIRED_FIELDS = ("title", "director", "year", "duration", "rating")
KIND_FIELD = "kind"
KINDS: dict[str, type[Movie]] = {KIND_FEATURE: FeatureFilm, KIND_DOCUMENTARY: Documentary}


def _text(row: dict, row_number: int, field: str) -> str:
    """Повертає непорожнє текстове значення поля або кидає DataError."""
    value = row.get(field)
    if value is None:
        # DictReader підставляє None, якщо в рядку менше значень, ніж у заголовку.
        raise DataError(f"Рядок {row_number}: відсутнє значення поля {field}")
    value = value.strip()
    if not value:
        raise DataError(f"Рядок {row_number}: поле {field} порожнє")
    return value


def _integer(row: dict, row_number: int, field: str) -> int:
    """Перетворює поле на ціле число; помилка містить номер рядка й назву поля."""
    text = _text(row, row_number, field)
    try:
        return int(text)
    except ValueError as error:
        raise DataError(f"Рядок {row_number}: поле {field} має бути цілим числом") from error


def _number(row: dict, row_number: int, field: str) -> float:
    """Перетворює поле на число; діапазон перевіряє setter моделі."""
    text = _text(row, row_number, field)
    try:
        return float(text)
    except ValueError as error:
        raise DataError(f"Рядок {row_number}: поле {field} має бути числом") from error


def _movie_class(row: dict, row_number: int) -> type[Movie]:
    """Обирає підтип фільму за полем kind; без поля kind це FeatureFilm."""
    if KIND_FIELD not in row:
        return FeatureFilm
    kind = _text(row, row_number, KIND_FIELD).lower()
    try:
        return KINDS[kind]
    except KeyError:
        known = ", ".join(sorted(KINDS))
        message = f"Рядок {row_number}: невідомий kind {kind!r} (очікується {known})"
        raise DataError(message) from None


def parse_movie(row: dict, row_number: int) -> Movie:
    """Перетворює один рядок CSV на об'єкт відповідного підтипу."""
    if None in row:
        raise DataError(f"Рядок {row_number}: кількість значень більша за кількість стовпців")
    movie_class = _movie_class(row, row_number)
    try:
        # Тут рядок стає об'єктом: інваріанти перевіряються в setter-ах моделі.
        return movie_class(
            title=_text(row, row_number, "title"),
            director=_text(row, row_number, "director"),
            year=_integer(row, row_number, "year"),
            duration=_integer(row, row_number, "duration"),
            rating=_number(row, row_number, "rating"),
        )
    except ValueError as error:
        if isinstance(error, DataError):
            raise
        raise DataError(f"Рядок {row_number}: {error}") from error


def load_movies(path: Path) -> list[Movie]:
    """Читає CSV-файл і повертає список об'єктів-фільмів.

    Правила: файл без заголовка або з неправильним заголовком — DataError;
    файл лише із заголовком дає порожній список; перший рядок даних має номер 2.
    """
    try:
        # newline="" передає керування роздільниками рядків модулю csv.
        with path.open("r", encoding="utf-8", newline="") as source:
            reader = csv.DictReader(source)
            header = reader.fieldnames
            allowed = (sorted(REQUIRED_FIELDS), sorted((*REQUIRED_FIELDS, KIND_FIELD)))
            if header is None or sorted(header) not in allowed:
                expected = ",".join(REQUIRED_FIELDS)
                raise DataError(
                    f"Некоректний заголовок CSV: очікується {expected} (необов'язково {KIND_FIELD})"
                )
            return [parse_movie(row, number) for number, row in enumerate(reader, start=2)]
    except (OSError, UnicodeDecodeError, csv.Error) as error:
        raise DataError(f"Не вдалося прочитати файл {path}: {error}") from error
