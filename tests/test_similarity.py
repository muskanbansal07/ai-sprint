"""Tests for similarity.py."""
import math

import pytest

from similarity import cosine_similarity


def test_identical_vectors_score_one():
    score = cosine_similarity([1, 2, 3], [1, 2, 3])
    assert score == pytest.approx(1.0)


def test_orthogonal_vectors_score_zero():
    score = cosine_similarity([1, 0], [0, 1])
    assert score == pytest.approx(0.0)


def test_opposite_vectors_score_minus_one():
    score = cosine_similarity([1, 2], [-1, -2])
    assert score == pytest.approx(-1.0)


def test_same_direction_different_length_scores_one():
    score = cosine_similarity([1, 2], [2, 4])
    assert score == pytest.approx(1.0)


def test_matches_hand_worked_value():
    score = cosine_similarity([2, 0, 1], [1, 3, 4])
    expected = 6 / (math.sqrt(5) * math.sqrt(26))
    assert score == pytest.approx(expected)


@pytest.mark.parametrize(
        "a, b",
        [
            ([0, 0], [1, 2]), # first vector zeo
            ([1, 2], [0, 0]), # second vector zero
            ([0, 0], [0, 0]), #both vectors zero
        ],
)

def test_zero_vector_raises(a, b):
    with pytest.raises(ValueError):
        cosine_similarity(a, b)


def test_different_shapes_raise():
    with pytest.raises(ValueError, match="shape"):
        cosine_similarity([1, 2], [1, 2, 4])

