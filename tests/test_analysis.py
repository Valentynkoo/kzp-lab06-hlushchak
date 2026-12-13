import pytest

from kzp_lab06.analysis import (
    average_rating,
    count_by_director,
    longest_movie,
    make_summary,
    rank_by_recommendation,
    select_top_rated,
    unique_directors,
)
from kzp_lab06.models import Documentary, FeatureFilm, Movie, MovieSummary


def movie(title: str, director: str, duration: int, rating: float, year: int = 2000) -> Movie:
    return FeatureFilm(title, director, year, duration, rating)


@pytest.fixture
def movies() -> list[Movie]:
    return [
        movie("A", "Nolan", 148, 8.8),
        movie("B", "Nolan", 169, 8.7),
        movie("C", "Kubrick", 95, 8.4),
        movie("D", "Mann", 170, 8.0),
        movie("E", "Kelly", 146, 7.1),
        movie("F", "Hooper", 110, 2.8),
    ]


def test_select_includes_boundary_and_excludes_lower(movies: list[Movie]) -> None:
    selected = select_top_rated(movies)

    assert [item.title for item in selected] == ["A", "B", "C", "D"]


def test_select_just_below_threshold_is_excluded() -> None:
    assert select_top_rated([movie("X", "Y", 100, 7.99)]) == []


def test_select_with_custom_threshold(movies: list[Movie]) -> None:
    assert [item.title for item in select_top_rated(movies, 8.7)] == ["A", "B"]


def test_select_from_empty_input() -> None:
    assert select_top_rated([]) == []


def test_select_when_nothing_matches(movies: list[Movie]) -> None:
    assert select_top_rated(movies, 9.9) == []


def test_unique_directors_removes_duplicates(movies: list[Movie]) -> None:
    assert unique_directors(movies) == {"Nolan", "Kubrick", "Mann", "Kelly", "Hooper"}


def test_unique_directors_of_empty_input_is_empty_set() -> None:
    assert unique_directors([]) == set()


def test_count_by_director_is_sorted_and_correct(movies: list[Movie]) -> None:
    counts = count_by_director(movies)

    assert counts == {"Hooper": 1, "Kelly": 1, "Kubrick": 1, "Mann": 1, "Nolan": 2}
    assert list(counts) == sorted(counts)


def test_count_by_director_does_not_depend_on_input_order(movies: list[Movie]) -> None:
    assert list(count_by_director(list(reversed(movies)))) == list(count_by_director(movies))


def test_count_by_director_of_empty_input_is_empty_dict() -> None:
    assert count_by_director([]) == {}


def test_longest_movie(movies: list[Movie]) -> None:
    assert longest_movie(movies).title == "D"


def test_longest_movie_tie_is_resolved_by_title() -> None:
    tied = [movie("Zeta", "A", 120, 8.0), movie("Alpha", "B", 120, 8.0)]

    assert longest_movie(tied).title == "Alpha"
    assert longest_movie(list(reversed(tied))).title == "Alpha"


def test_longest_movie_of_empty_input_is_none() -> None:
    assert longest_movie([]) is None


def test_average_rating(movies: list[Movie]) -> None:
    assert average_rating(select_top_rated(movies)) == pytest.approx((8.8 + 8.7 + 8.4 + 8.0) / 4)


def test_average_rating_of_empty_input_is_none() -> None:
    assert average_rating([]) is None


def test_make_summary_without_extra_arguments(movies: list[Movie]) -> None:
    summary = make_summary(movies)

    assert summary.minimum_rating == 8.0
    assert summary.count == 4
    assert summary.directors == {"Nolan", "Kubrick", "Mann"}
    assert dict(summary.director_counts) == {"Kubrick": 1, "Mann": 1, "Nolan": 2}
    assert summary.longest.title == "D"


def test_make_summary_accepts_args_default_and_kwargs(movies: list[Movie]) -> None:
    summary = make_summary(
        movies,
        "duration",
        "year",
        minimum_rating=8.5,
        duration="Тривалість",
    )

    assert summary.count == 2
    assert dict(summary.totals)["Тривалість"] == 148 + 169
    assert dict(summary.totals)["year"] == 2000 + 2000


def test_make_summary_rejects_unknown_metric(movies: list[Movie]) -> None:
    with pytest.raises(ValueError, match="Невідома метрика"):
        make_summary(movies, "budget")


def test_make_summary_rejects_unknown_metric_even_for_empty_input() -> None:
    with pytest.raises(ValueError, match="Невідома метрика"):
        make_summary([], "budget")


def test_make_summary_rejects_label_without_metric(movies: list[Movie]) -> None:
    with pytest.raises(ValueError, match="Підпис"):
        make_summary(movies, "duration", rating="Оцінка")


def test_make_summary_for_empty_selection_gives_zero_sum(movies: list[Movie]) -> None:
    summary = make_summary(movies, "duration", minimum_rating=9.9)

    assert summary.count == 0
    assert dict(summary.totals)["duration"] == 0.0
    assert summary.average_rating is None
    assert summary.longest is None
    assert summary.director_counts == ()


def test_default_threshold_is_not_shared_between_calls(movies: list[Movie]) -> None:
    make_summary(movies, minimum_rating=9.9)

    assert make_summary(movies).count == 4


def test_make_summary_does_not_change_input(movies: list[Movie]) -> None:
    before = [repr(item) for item in movies]

    make_summary(movies, "duration")

    assert [repr(item) for item in movies] == before


def test_make_summary_returns_frozen_dataclass(movies: list[Movie]) -> None:
    assert isinstance(make_summary(movies), MovieSummary)


def test_analysis_works_with_both_subtypes_without_type_checks() -> None:
    mixed = [
        FeatureFilm("A", "X", 2000, 120, 8.5),
        Documentary("B", "Y", 2001, 60, 9.0),
    ]

    summary = make_summary(mixed)

    assert summary.count == 2
    assert summary.longest.title == "A"


def test_rank_by_recommendation_uses_polymorphic_score() -> None:
    mixed = [
        FeatureFilm("A", "X", 2000, 120, 8.5),
        Documentary("B", "Y", 2001, 60, 9.0),
    ]

    assert [item.title for item in rank_by_recommendation(mixed)] == ["A", "B"]
    assert [item.title for item in rank_by_recommendation(reversed(mixed))] == ["A", "B"]


def test_rank_ties_are_resolved_by_rating_then_title() -> None:
    tied = [FeatureFilm("Zeta", "X", 2000, 100, 8.0), FeatureFilm("Alpha", "Y", 2000, 100, 8.0)]

    assert [item.title for item in rank_by_recommendation(tied)] == ["Alpha", "Zeta"]


def test_rank_of_empty_input_is_empty() -> None:
    assert rank_by_recommendation([]) == []
