"""Формування детермінованого текстового звіту та його запис у файл."""

from pathlib import Path


def format_report(summary: dict[str, object]) -> str:
    """Форматує підсумок у текст зі стабільним порядком рядків і двома знаками після коми."""
    lines = [
        f"Поріг рейтингу: {float(summary['minimum_rating']):.1f}",
        f"Фільмів у вибірці: {summary['count']}",
        f"Режисерів: {len(summary['directors'])}",
        "Фільмів за режисерами:",
    ]
    counts = summary["director_counts"]
    if counts:
        # Сортування ключів не дає звіту залежати від порядку рядків у CSV.
        lines.extend(f"  {director}: {number}" for director, number in sorted(counts.items()))
    else:
        lines.append("  немає")

    average = summary["average_rating"]
    lines.append("Середня оцінка: " + ("немає даних" if average is None else f"{average:.2f}"))

    longest = summary["longest"]
    if longest is None:
        lines.append("Найдовший фільм: немає даних")
    else:
        lines.append(
            f"Найдовший фільм: {longest['title']} ({longest['director']}, {longest['duration']} хв)"
        )
    return "\n".join(lines) + "\n"


def write_report(path: Path, text: str) -> None:
    """Створює каталог і записує звіт у файл UTF-8 з роздільником рядків \\n."""
    path.parent.mkdir(parents=True, exist_ok=True)
    # with гарантує закриття файла навіть тоді, коли під час запису виникне виняток.
    with path.open("w", encoding="utf-8", newline="\n") as target:
        target.write(text)
