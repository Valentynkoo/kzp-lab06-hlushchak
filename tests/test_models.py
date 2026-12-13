import dataclasses
import math

import pytest

from kzp_lab06.models import Documentary, FeatureFilm, Movie, MovieSummary, best_movie


def feature(**changes: object) -> FeatureFilm:
    values = {"title": "Heat", "director": "Mann", "year": 1995, "duration": 170, "rating": 8.0}
    return FeatureFilm(**{**values, **changes})


def test_properties_return_values_and_normalise_text() -> None:
    film = feature(title="  Heat  ", director=" Mann ")

    assert (film.title, film.director, film.year, film.duration, film.rating) == (
        "Heat",
        "Mann",
        1995,
        170,
        8.0,
    )


@pytest.mark.parametrize("rating", [0, 0.0, 5, 10, 10.0])
def test_rating_accepts_boundaries_and_inner_values(rating: float) -> None:
    assert feature(rating=rating).rating == float(rating)


@pytest.mark.parametrize("rating", [-0.01, 10.01, math.nan, math.inf, -math.inf])
def test_rating_setter_rejects_out_of_range_and_non_finite(rating: float) -> None:
    film = feature()

    with pytest.raises(ValueError, match="rating"):
        film.rating = rating

    assert film.rating == 8.0


@pytest.mark.parametrize("field", ["year", "duration"])
@pytest.mark.parametrize("value", [0, -1])
def test_year_and_duration_must_be_positive(field: str, value: int) -> None:
    with pytest.raises(ValueError, match=field):
        feature(**{field: value})


@pytest.mark.parametrize("field", ["title", "director"])
@pytest.mark.parametrize("value", ["", "   "])
def test_text_fields_must_not_be_blank(field: str, value: str) -> None:
    with pytest.raises(ValueError, match=field):
        feature(**{field: value})


def test_setter_changes_value_after_creation() -> None:
    film = feature()

    film.duration = 90

    assert film.duration == 90


def test_failed_setter_keeps_previous_value() -> None:
    film = feature()

    with pytest.raises(ValueError):
        film.duration = 0

    assert film.duration == 170


def test_str_is_short_and_repr_is_diagnostic() -> None:
    film = feature()

    assert str(film) == "Heat (Mann, 1995, 170 хв)"
    assert repr(film) == (
        "FeatureFilm(title='Heat', director='Mann', year=1995, duration=170, rating=8.0)"
    )


def test_equal_objects_have_equal_state() -> None:
    assert feature() == feature()
    assert feature() != feature(rating=8.1)


def test_equality_distinguishes_subtypes_with_same_state() -> None:
    assert FeatureFilm("A", "X", 2000, 100, 8.0) != Documentary("A", "X", 2000, 100, 8.0)


def test_equality_with_foreign_type_is_not_implemented() -> None:
    assert feature().__eq__("Heat") is NotImplemented
    assert feature() != "Heat"


def test_movies_are_not_hashable() -> None:
    with pytest.raises(TypeError):
        hash(feature())


def test_sort_key_orders_by_rating_then_title() -> None:
    films = [feature(title="B", rating=8.0), feature(title="A", rating=8.0), feature(rating=9.0)]

    assert [film.title for film in sorted(films, key=Movie.sort_key)] == ["Heat", "A", "B"]


def test_subtypes_have_different_scores_for_same_state() -> None:
    values = ("A", "X", 2000, 100, 8.0)

    assert FeatureFilm(*values).recommendation_score() == pytest.approx(85.0)
    assert Documentary(*values).recommendation_score() == pytest.approx(75.0)


def test_base_class_does_not_define_score() -> None:
    with pytest.raises(NotImplementedError):
        Movie("A", "X", 2000, 100, 8.0).recommendation_score()


def test_best_movie_works_through_protocol_for_both_subtypes() -> None:
    films = [FeatureFilm("A", "X", 2000, 100, 8.0), Documentary("B", "Y", 2000, 60, 9.0)]

    assert best_movie(films).title == "B"


def test_best_movie_of_empty_input_is_none() -> None:
    assert best_movie([]) is None


def test_best_movie_accepts_any_object_with_score_method() -> None:
    class Stub:
        def recommendation_score(self) -> float:
            return 1.0

    stub = Stub()

    assert best_movie([stub]) is stub


def test_summary_is_frozen_and_comparable() -> None:
    summary = MovieSummary(0.0, 0, frozenset(), (), None, None)

    with pytest.raises(dataclasses.FrozenInstanceError):
        summary.count = 1

    assert summary == MovieSummary(0.0, 0, frozenset(), (), None, None)
    assert summary.totals == ()
