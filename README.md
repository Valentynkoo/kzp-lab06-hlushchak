# kzp-lab06 — Каталог фільмів (лабораторні роботи № 6–7, варіант 8)

Невеликий Python-застосунок: читає CSV-каталог фільмів, перетворює кожен рядок на об'єкт
(`FeatureFilm` або `Documentary`), відбирає фільми з оцінкою не нижчою за поріг, рахує
статистику та записує детермінований текстовий звіт.

Студент: Глущак Валентин Володимирович, група КІ-302, Львівська політехніка.
Дисципліна: «Кросплатформні засоби програмування». Викладач: Олексів М. В.

## Варіант 8

| Параметр | Значення |
| --- | --- |
| Поля CSV | `title,director,year,duration,rating` |
| Відбір | `rating >= 8` (поріг `8.0`, можна змінити через `--min-rating`) |
| Словник | кількість фільмів за `director` |
| Множина | унікальні режисери |
| Звіт | середня оцінка й найдовший фільм |

## Структура

```text
src/kzp_lab06/
├── __init__.py    # публічний мінімальний API
├── analysis.py    # відбір, словник, множина, середнє, найдовший фільм, make_summary, рейтинг
├── cli.py         # аргументи командного рядка й межа обробки помилок
├── errors.py      # DataError
├── loader.py      # CSV → об'єкти через csv.DictReader, вибір підтипу за kind
├── models.py      # Movie, FeatureFilm, Documentary, MovieSummary, Scored
└── reporting.py   # форматування й запис звіту
tests/             # pytest
data/movies.csv   # приклад вхідних даних (10 записів)
data/movies-mixed.csv  # приклад зі стовпцем kind (ігрові й документальні)
data/broken.csv   # приклад пошкодженого CSV для помилкового сценарію
data/broken-kind.csv  # приклад із невідомим kind
docs/REPORT-lab06.md  # звіт лабораторної № 6
reports/           # сюди CLI пише звіти (вміст не додається до репозиторію)
```

## Формат CSV

Файл у UTF-8 з рядком-заголовком `title,director,year,duration,rating`
(порядок стовпців довільний, але набір точний).

| Поле | Тип | Правило |
| --- | --- | --- |
| `title` | текст | непорожній; може містити кому (тоді береться в лапки) |
| `director` | текст | непорожній |
| `year` | ціле | більше нуля |
| `duration` | ціле, хвилини | більше нуля |
| `rating` | число | від 0 до 10 включно; `nan` та `inf` відхиляються |

Необов'язковий стовпець `kind` (`feature` або `documentary`, регістр не важливий) вибирає
підтип фільму; без нього кожен рядок стає `FeatureFilm`. Невідоме значення — `DataError`
із номером рядка.

Приклад рядка з комою в назві:

```csv
"Hello, Dolly!",Gene Kelly,1969,146,7.1
```

Правило порожнього входу: файл лише із заголовком дає порожній результат
(у звіті «немає даних»), а файл без заголовка — `DataError`.

## Встановлення

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install -e ".[dev]"
```

macOS та Ubuntu:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
```

Якщо PowerShell забороняє активацію, можна викликати `.venv\Scripts\python.exe`
і `.venv\Scripts\ruff.exe` напряму.

## Запуск

```text
python -m kzp_lab06.cli data/movies.csv reports/summary.txt
kzp-lab06 data/movies.csv reports/summary.txt
kzp-lab06 data/movies.csv reports/strict.txt --min-rating 9
kzp-lab06 data/movies-mixed.csv reports/mixed.txt --recommend
```

Коди завершення: `0` — успіх; `2` — помилка даних або вхідного файла (повідомлення
в `stderr`, без traceback) чи неправильні аргументи командного рядка.

## Приклад звіту

```text
Поріг рейтингу: 8.0
Фільмів у вибірці: 8
Режисерів: 6
Фільмів за режисерами:
  Christopher Nolan: 2
  Francis Ford Coppola: 2
  Frank Darabont: 1
  Michael Mann: 1
  Quentin Tarantino: 1
  Stanley Kubrick: 1
Середня оцінка: 8.79
Найдовший фільм: The Godfather Part II (Francis Ford Coppola, 202 хв)
```

## Об'єктна модель

| Елемент | Опис |
| --- | --- |
| `Movie` | базовий клас; `@property` із setter-перевіркою для всіх п'яти полів |
| `FeatureFilm` | `recommendation_score() = rating * 10 + duration / 20` |
| `Documentary` | `recommendation_score() = rating * 10 - duration / 20` |
| `MovieSummary` | `@dataclass(frozen=True)` — підсумок відбору |
| `Scored` | `Protocol` для функцій, яким потрібна лише `recommendation_score()` |

`--recommend` дописує до звіту три фільми з найвищою оцінкою рекомендації; без нього
звіт збігається з лабораторною № 6 байт у байт.

## Перевірки

```text
python -m pytest
ruff check .
ruff format --check .
python -m build
```

## Wheel

```powershell
python -m build
python -m venv .venv-wheel
.venv-wheel\Scripts\python -m pip install --no-deps dist\kzp_lab06-0.2.0-py3-none-any.whl
.venv-wheel\Scripts\python -m kzp_lab06.cli data\movies.csv reports\wheel-summary.txt
```

У macOS та Ubuntu замість `.venv-wheel\Scripts\python` використовується `.venv-wheel/bin/python`.

## CI

GitHub Actions (`.github/workflows/python.yml`) на Ubuntu, Windows і macOS запускає
`pytest`, `ruff check`, `ruff format --check`, збирає wheel, встановлює його в
окреме чисте середовище, перевіряє успішний і помилковий запуск CLI та публікує
wheel як артефакт.
