from pathlib import Path

import pytest

from kzp_lab06.errors import DataError
from kzp_lab06.loader import load_movies
from kzp_lab06.models import Documentary, FeatureFilm

HEADER = "title,director,year,duration,rating\n"
DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "movies.csv"


def write_csv(tmp_path: Path, text: str) -> Path:
    """Записує тестовий CSV у тимчасовий каталог."""
    path = tmp_path / "movies.csv"
    path.write_text(text, encoding="utf-8", newline="")
    return path


def test_loads_sample_file_with_typed_values() -> None:
    movies = load_movies(DATA_FILE)

    assert len(movies) == 10
    first = movies[0]
    assert isinstance(first, FeatureFilm)
    assert first == FeatureFilm("The Shawshank Redemption", "Frank Darabont", 1994, 142, 9.3)
    assert isinstance(first.year, int)
    assert isinstance(first.rating, float)


def test_title_with_comma_stays_one_field() -> None:
    movies = load_movies(DATA_FILE)

    titles = [movie.title for movie in movies]
    assert "Hello, Dolly!" in titles
    assert any(title.startswith("Dr. Strangelove, or") for title in titles)


def test_header_only_file_gives_empty_list(tmp_path: Path) -> None:
    assert load_movies(write_csv(tmp_path, HEADER)) == []


def test_completely_empty_file_is_header_error(tmp_path: Path) -> None:
    with pytest.raises(DataError, match="заголовок"):
        load_movies(write_csv(tmp_path, ""))


def test_missing_column_is_header_error(tmp_path: Path) -> None:
    text = "title,director,year,duration\nHeat,Michael Mann,1995,170\n"

    with pytest.raises(DataError, match="заголовок"):
        load_movies(write_csv(tmp_path, text))


def test_extra_column_is_header_error(tmp_path: Path) -> None:
    text = "title,director,year,duration,rating,genre\nHeat,Michael Mann,1995,170,8.0,crime\n"

    with pytest.raises(DataError, match="заголовок"):
        load_movies(write_csv(tmp_path, text))


def test_column_order_does_not_matter(tmp_path: Path) -> None:
    text = "rating,duration,year,director,title\n8.0,170,1995,Michael Mann,Heat\n"

    movies = load_movies(write_csv(tmp_path, text))

    assert movies[0].title == "Heat"
    assert movies[0].rating == 8.0


def test_missing_value_in_row_names_row_and_field(tmp_path: Path) -> None:
    text = HEADER + "Heat,Michael Mann,1995,170\n"

    with pytest.raises(DataError, match=r"Рядок 2.*rating"):
        load_movies(write_csv(tmp_path, text))


def test_extra_value_in_row_is_error(tmp_path: Path) -> None:
    text = HEADER + "Heat,Michael Mann,1995,170,8.0,extra\n"

    with pytest.raises(DataError, match="Рядок 2"):
        load_movies(write_csv(tmp_path, text))


def test_invalid_number_names_row_and_field(tmp_path: Path) -> None:
    text = HEADER + "Heat,Michael Mann,1995,170,8.0\nBad,Someone,abc,100,7.0\n"

    with pytest.raises(DataError, match=r"Рядок 3.*year") as info:
        load_movies(write_csv(tmp_path, text))

    assert isinstance(info.value.__cause__, ValueError)


@pytest.mark.parametrize(
    ("row", "field"),
    [
        ("Bad,Someone,2000,-5,7.0", "duration"),
        ("Bad,Someone,2000,0,7.0", "duration"),
        ("Bad,Someone,-1,100,7.0", "year"),
        ("Bad,Someone,2000,100,-0.1", "rating"),
        ("Bad,Someone,2000,100,10.5", "rating"),
        ("Bad,Someone,2000,100,nan", "rating"),
        ("Bad,Someone,2000,100,inf", "rating"),
        ("Bad,Someone,2000,100,high", "rating"),
        ("Bad,Someone,2000,1.5,7.0", "duration"),
    ],
)
def test_invalid_numeric_values_are_rejected(tmp_path: Path, row: str, field: str) -> None:
    with pytest.raises(DataError, match=rf"Рядок 2.*{field}"):
        load_movies(write_csv(tmp_path, HEADER + row + "\n"))


@pytest.mark.parametrize("row", [",Someone,2000,100,7.0", "Bad,   ,2000,100,7.0"])
def test_empty_text_field_is_rejected(tmp_path: Path, row: str) -> None:
    with pytest.raises(DataError, match="Рядок 2"):
        load_movies(write_csv(tmp_path, HEADER + row + "\n"))


def test_boundary_values_are_accepted(tmp_path: Path) -> None:
    text = HEADER + "Low,Someone,1,1,0\nHigh,Someone,2000,100,10\n"

    movies = load_movies(write_csv(tmp_path, text))

    assert [movie.rating for movie in movies] == [0.0, 10.0]


def test_duplicate_rows_are_kept(tmp_path: Path) -> None:
    text = HEADER + "Heat,Michael Mann,1995,170,8.0\nHeat,Michael Mann,1995,170,8.0\n"

    assert len(load_movies(write_csv(tmp_path, text))) == 2


def test_missing_file_is_data_error_with_cause(tmp_path: Path) -> None:
    with pytest.raises(DataError, match="Не вдалося прочитати") as info:
        load_movies(tmp_path / "absent.csv")

    assert isinstance(info.value.__cause__, FileNotFoundError)


def test_directory_instead_of_file_is_data_error(tmp_path: Path) -> None:
    with pytest.raises(DataError):
        load_movies(tmp_path)


def test_non_utf8_file_is_data_error(tmp_path: Path) -> None:
    path = tmp_path / "cp1251.csv"
    path.write_bytes(HEADER.encode("utf-8") + "Фільм,Режисер,2000,100,7.0\n".encode("cp1251"))

    with pytest.raises(DataError) as info:
        load_movies(path)

    assert isinstance(info.value.__cause__, UnicodeDecodeError)


def test_input_file_is_not_modified() -> None:
    before = DATA_FILE.read_bytes()

    load_movies(DATA_FILE)

    assert DATA_FILE.read_bytes() == before


def test_file_without_kind_column_gives_feature_films() -> None:
    assert all(type(movie) is FeatureFilm for movie in load_movies(DATA_FILE))


def test_kind_column_selects_subtype(tmp_path: Path) -> None:
    text = (
        "title,director,year,duration,rating,kind\n"
        "A,X,2000,100,8,feature\n"
        "B,Y,2001,60,9,Documentary\n"
    )

    movies = load_movies(write_csv(tmp_path, text))

    assert [type(movie) for movie in movies] == [FeatureFilm, Documentary]


def test_unknown_kind_names_row_and_value(tmp_path: Path) -> None:
    text = "title,director,year,duration,rating,kind\nA,X,2000,100,8,cartoon\n"

    with pytest.raises(DataError, match=r"Рядок 2.*cartoon"):
        load_movies(write_csv(tmp_path, text))


def test_empty_kind_value_is_rejected(tmp_path: Path) -> None:
    text = "title,director,year,duration,rating,kind\nA,X,2000,100,8,\n"

    with pytest.raises(DataError, match=r"Рядок 2.*kind"):
        load_movies(write_csv(tmp_path, text))


def test_setter_error_becomes_data_error_with_cause(tmp_path: Path) -> None:
    with pytest.raises(DataError, match=r"Рядок 2.*rating") as info:
        load_movies(write_csv(tmp_path, HEADER + "A,X,2000,100,11\n"))

    assert isinstance(info.value.__cause__, ValueError)
