import numpy as np
import pytest

from ttak_pul.overlap import _row_similarity


def _text_rows(height=4, width=20, seed=0):
    """글자처럼 밝기가 섞인 행들을 만듭니다."""
    return np.random.default_rng(seed).integers(0, 256, size=(height, width))


def test_same_rows_score_one():
    rows = _text_rows()
    assert _row_similarity(rows, rows.copy()) == pytest.approx(1.0)


def test_inverted_rows_score_zero():
    black = np.zeros((2, 20))
    black[:, ::2] = 255  # 줄무늬라서 빈 행이 아닙니다.
    assert _row_similarity(black, 255 - black) == pytest.approx(0.0)


def test_only_blank_rows_return_none():
    white = np.full((5, 20), 255)
    assert _row_similarity(white, white.copy()) is None


def test_text_on_one_side_counts_as_difference():
    white = np.full((4, 20), 255)
    score = _row_similarity(white, _text_rows())
    assert score is not None and score < 0.9


def test_blank_rows_do_not_raise_score():
    upper = np.full((10, 20), 255)
    lower = upper.copy()
    upper[0] = _text_rows(height=1, seed=1)[0]
    lower[0] = _text_rows(height=1, seed=2)[0]

    only_text = _row_similarity(upper[:1], lower[:1])
    assert _row_similarity(upper, lower) == pytest.approx(only_text)


def test_score_is_between_zero_and_one():
    for seed in range(5):
        score = _row_similarity(_text_rows(seed=seed), _text_rows(seed=seed + 10))
        assert 0.0 <= score <= 1.0


def test_different_sparse_text_on_white_scores_low():
    """흰 배경이 대부분인 넓은 행에서 다른 글자는 배경 때문에 점수가 높아지면 안 됩니다."""
    rng = np.random.default_rng(3)
    upper, lower = np.full((4, 1080), 255), np.full((4, 1080), 255)
    upper[rng.random(upper.shape) < 0.05] = 0
    lower[rng.random(lower.shape) < 0.05] = 0
    assert _row_similarity(upper, lower) < 0.5


def test_solid_bands_of_different_colors_score_zero():
    assert _row_similarity(np.zeros((5, 20)), np.full((5, 20), 255)) == pytest.approx(0.0)


def test_different_shapes_raise_value_error():
    with pytest.raises(ValueError):
        _row_similarity(_text_rows(height=4), _text_rows(height=1))
