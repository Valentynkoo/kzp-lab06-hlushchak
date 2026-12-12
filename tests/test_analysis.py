import copy

import pytest

from kzp_lab06.analysis import (
    average_rating,
    count_by_director,
    longest_movie,
    make_summary,
    select_top_rated,
    unique_directors,
)


def movie(title: str, director: str, duration: int, rating: float, year: int = 2000) -> dict:
    return {
        "title": title,
        "director": director,
        "year": year,
        "duration": duration,
        "rating": rating,
    }


@pytest.fixture
def movies() -> list[dict]:
    return [
        movie("A", "Nolan", 148, 8.8),
        movie("B", "Nolan", 169, 8.7),
        movie("C", "Kubrick", 95, 8.4),
        movie("D", "Mann", 170, 8.0),
        movie("E", "Kelly", 146, 7.1),
        movie("F", "Hooper", 110, 2.8),
    ]


def test_select_includes_boundary_and_excludes_lower(movies: list[dict]) -> None:
    selected = select_top_rated(movies)

    assert [item["title"] for item in selected] == ["A", "B", "C", "D"]


def test_select_just_below_threshold_is_excluded() -> None:
    assert select_top_rated([movie("X", "Y", 100, 7.99)]) == []


def test_select_with_custom_threshold(movies: list[dict]) -> None:
    assert [item["title"] for item in select_top_rated(movies, 8.7)] == ["A", "B"]


def test_select_from_empty_input() -> None:
    assert select_top_rated([]) == []


def test_select_when_nothing_matches(movies: list[dict]) -> None:
    assert select_top_rated(movies, 9.9) == []


def test_unique_directors_removes_duplicates(movies: list[dict]) -> None:
    assert unique_directors(movies) == {"Nolan", "Kubrick", "Mann", "Kelly", "Hooper"}


def test_unique_directors_of_empty_input_is_empty_set() -> None:
    assert unique_directors([]) == set()


def test_count_by_director_is_sorted_and_correct(movies: list[dict]) -> None:
    counts = count_by_director(movies)

    assert counts == {"Hooper": 1, "Kelly": 1, "Kubrick": 1, "Mann": 1, "Nolan": 2}
    assert list(counts) == sorted(counts)


def test_count_by_director_does_not_depend_on_input_order(movies: list[dict]) -> None:
    assert list(count_by_director(list(reversed(movies)))) == list(count_by_director(movies))


def test_count_by_director_of_empty_input_is_empty_dict() -> None:
    assert count_by_director([]) == {}


def test_longest_movie(movies: list[dict]) -> None:
    assert longest_movie(movies)["title"] == "D"


def test_longest_movie_tie_is_resolved_by_title() -> None:
    tied = [movie("Zeta", "A", 120, 8.0), movie("Alpha", "B", 120, 8.0)]

    assert longest_movie(tied)["title"] == "Alpha"
    assert longest_movie(list(reversed(tied)))["title"] == "Alpha"


def test_longest_movie_of_empty_input_is_none() -> None:
    assert longest_movie([]) is None


def test_average_rating(movies: list[dict]) -> None:
    assert average_rating(select_top_rated(movies)) == pytest.approx((8.8 + 8.7 + 8.4 + 8.0) / 4)


def test_average_rating_of_empty_input_is_none() -> None:
    assert average_rating([]) is None


def test_make_summary_without_extra_arguments(movies: list[dict]) -> None:
    summary = make_summary(movies)

    assert summary["minimum_rating"] == 8.0
    assert summary["count"] == 4
    assert summary["directors"] == {"Nolan", "Kubrick", "Mann"}
    assert summary["director_counts"] == {"Kubrick": 1, "Mann": 1, "Nolan": 2}
    assert summary["longest"]["title"] == "D"


def test_make_summary_accepts_args_default_and_kwargs(movies: list[dict]) -> None:
    summary = make_summary(
        movies,
        "duration",
        "year",
        minimum_rating=8.5,
        duration="Тривалість",
    )

    assert summary["count"] == 2
    assert summary["Тривалість"] == 148 + 169
    assert summary["year"] == 2000 + 2000


def test_make_summary_rejects_unknown_metric(movies: list[dict]) -> None:
    with pytest.raises(ValueError, match="Невідома метрика"):
        make_summary(movies, "budget")


def test_make_summary_rejects_unknown_metric_even_for_empty_input() -> None:
    with pytest.raises(ValueError, match="Невідома метрика"):
        make_summary([], "budget")


def test_make_summary_rejects_label_without_metric(movies: list[dict]) -> None:
    with pytest.raises(ValueError, match="Підпис"):
        make_summary(movies, "duration", rating="Оцінка")


def test_make_summary_rejects_label_that_shadows_reserved_key(movies: list[dict]) -> None:
    with pytest.raises(ValueError, match="службовим"):
        make_summary(movies, "duration", duration="count")


def test_make_summary_for_empty_selection_gives_zero_sum(movies: list[dict]) -> None:
    summary = make_summary(movies, "duration", minimum_rating=9.9)

    assert summary["count"] == 0
    assert summary["duration"] == 0.0
    assert summary["average_rating"] is None
    assert summary["longest"] is None
    assert summary["director_counts"] == {}


def test_default_threshold_is_not_shared_between_calls(movies: list[dict]) -> None:
    make_summary(movies, minimum_rating=9.9)

    assert make_summary(movies)["count"] == 4


def test_make_summary_does_not_change_input(movies: list[dict]) -> None:
    before = copy.deepcopy(movies)

    make_summary(movies, "duration")

    assert movies == before
