"""Формування детермінованого текстового звіту та його запис у файл."""

from pathlib import Path

from .models import Movie, MovieSummary


def format_report(summary: MovieSummary) -> str:
    """Форматує підсумок у текст зі стабільним порядком рядків і двома знаками після коми."""
    lines = [
        f"Поріг рейтингу: {summary.minimum_rating:.1f}",
        f"Фільмів у вибірці: {summary.count}",
        f"Режисерів: {len(summary.directors)}",
        "Фільмів за режисерами:",
    ]
    counts = summary.director_counts
    if counts:
        # Сортування ключів не дає звіту залежати від порядку рядків у CSV.
        lines.extend(f"  {director}: {number}" for director, number in sorted(counts))
    else:
        lines.append("  немає")

    average = summary.average_rating
    lines.append("Середня оцінка: " + ("немає даних" if average is None else f"{average:.2f}"))

    longest = summary.longest
    if longest is None:
        lines.append("Найдовший фільм: немає даних")
    else:
        lines.append(
            f"Найдовший фільм: {longest.title} ({longest.director}, {longest.duration} хв)"
        )
    return "\n".join(lines) + "\n"


def format_recommendations(ranked: list[Movie], limit: int = 3) -> str:
    """Форматує перші limit фільмів зі списку, впорядкованого за оцінкою рекомендації."""
    lines = ["Рекомендації:"]
    if not ranked:
        lines.append("  немає")
    for movie in ranked[:limit]:
        lines.append(f"  {movie.title} [{movie.kind}]: {movie.recommendation_score():.2f}")
    return "\n".join(lines) + "\n"


def write_report(path: Path, text: str) -> None:
    """Створює каталог і записує звіт у файл UTF-8 з роздільником рядків \\n."""
    path.parent.mkdir(parents=True, exist_ok=True)
    # with гарантує закриття файла навіть тоді, коли під час запису виникне виняток.
    with path.open("w", encoding="utf-8", newline="\n") as target:
        target.write(text)
