"""Читання CSV-каталогу фільмів і перетворення полів на типізовані значення.

Модуль не друкує звіт і не виконує аналіз: він лише читає файл і перевіряє записи.
"""

import csv
import math
from pathlib import Path

from .errors import DataError

REQUIRED_FIELDS = ("title", "director", "year", "duration", "rating")
MIN_RATING = 0.0
MAX_RATING = 10.0

Movie = dict[str, object]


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


def _rating(row: dict, row_number: int) -> float:
    """Перетворює оцінку на число від 0 до 10."""
    text = _text(row, row_number, "rating")
    try:
        value = float(text)
    except ValueError as error:
        raise DataError(f"Рядок {row_number}: поле rating має бути числом") from error
    # float("nan") і float("inf") успішно розбираються, тому їх відхиляємо явно.
    if not math.isfinite(value) or not MIN_RATING <= value <= MAX_RATING:
        raise DataError(f"Рядок {row_number}: rating має бути від {MIN_RATING:g} до {MAX_RATING:g}")
    return value


def parse_movie(row: dict, row_number: int) -> Movie:
    """Перетворює один рядок CSV на словник із типізованими значеннями."""
    if None in row:
        raise DataError(f"Рядок {row_number}: кількість значень більша за кількість стовпців")
    year = _integer(row, row_number, "year")
    duration = _integer(row, row_number, "duration")
    if year <= 0:
        raise DataError(f"Рядок {row_number}: year має бути додатним")
    if duration <= 0:
        raise DataError(f"Рядок {row_number}: duration має бути додатною")
    return {
        "title": _text(row, row_number, "title"),
        "director": _text(row, row_number, "director"),
        "year": year,
        "duration": duration,
        "rating": _rating(row, row_number),
    }


def load_movies(path: Path) -> list[Movie]:
    """Читає CSV-файл і повертає список фільмів.

    Правила: файл без заголовка або з неправильним заголовком — DataError;
    файл лише із заголовком дає порожній список; перший рядок даних має номер 2.
    """
    try:
        # newline="" передає керування роздільниками рядків модулю csv.
        with path.open("r", encoding="utf-8", newline="") as source:
            reader = csv.DictReader(source)
            header = reader.fieldnames
            if header is None or sorted(header) != sorted(REQUIRED_FIELDS):
                expected = ",".join(REQUIRED_FIELDS)
                raise DataError(f"Некоректний заголовок CSV: очікується {expected}")
            return [parse_movie(row, number) for number, row in enumerate(reader, start=2)]
    except (OSError, UnicodeDecodeError, csv.Error) as error:
        raise DataError(f"Не вдалося прочитати файл {path}: {error}") from error
