import numpy as np
import pytest
from PIL import Image, ImageDraw

from ttak_pul.pipeline import merge_screenshots

WIDTH, VIEW, HEADER = 400, 600, 60
BODY = VIEW - HEADER


def _page(height, seed=0):
    rng = np.random.default_rng(seed)
    page = Image.new("RGB", (WIDTH, height), "white")
    draw = ImageDraw.Draw(page)
    for y in range(20, height - 30, 40):
        x = 20
        while x < WIDTH - 80:
            w = int(rng.integers(20, 70))
            draw.rectangle([x, y, x + w, y + 14], fill=(30, 30, 30))
            x += w + 12
    return page


def _shots(tmp_path, page, tops, name="shot"):
    """상단 메뉴(로고와 구분선이 있는 HEADER px) 아래에 페이지의 tops 위치부터 BODY px를 담은 스크린샷."""
    paths = []
    for i, top in enumerate(tops):
        shot = Image.new("RGB", (WIDTH, VIEW), (20, 90, 200))
        draw = ImageDraw.Draw(shot)
        draw.rectangle([20, 20, 120, 40], fill="white")
        draw.rectangle([0, HEADER - 2, WIDTH, HEADER - 1], fill=(10, 40, 100))
        shot.paste(page.crop((0, top, WIDTH, top + BODY)), (0, HEADER))
        path = tmp_path / f"{name}-{i}.png"
        shot.save(path)
        paths.append(path)
    return paths


def _body(result):
    return np.asarray(result.image.convert("RGB"))[HEADER:]


def test_merges_screenshots_into_original_page(tmp_path):
    page = _page(1500)
    paths = _shots(tmp_path, page, [0, 390, 780])
    out = tmp_path / "merged.png"

    result = merge_screenshots(paths, out)

    assert result.fixed.top == HEADER
    assert result.uncertain == []
    assert out.exists()
    assert np.array_equal(_body(result), np.asarray(page.crop((0, 0, WIDTH, 780 + BODY))))


def test_does_not_stitch_when_overlap_is_uncertain(tmp_path):
    first = _shots(tmp_path, _page(1200, seed=1), [0])
    other = _shots(tmp_path, _page(1200, seed=2), [0], name="other")
    out = tmp_path / "merged.png"

    result = merge_screenshots(first + other, out)

    assert result.image is None
    assert [pair.index for pair in result.uncertain] == [0]
    assert not out.exists()


def test_overrides_set_overlap_height(tmp_path):
    page = _page(1200, seed=3)
    paths = _shots(tmp_path, page, [0, 300])

    result = merge_screenshots(paths, overrides={0: BODY - 300})

    assert result.fixed.top == HEADER
    assert result.uncertain == []
    assert np.array_equal(_body(result), np.asarray(page.crop((0, 0, WIDTH, 300 + BODY))))


@pytest.mark.parametrize("index", [1, -1])
def test_rejects_unknown_pair_index(tmp_path, index):
    paths = _shots(tmp_path, _page(1200, seed=4), [0, 300])

    with pytest.raises(ValueError, match="쌍 번호"):
        merge_screenshots(paths, overrides={index: 10})


@pytest.mark.parametrize("height", [-5, BODY + 1])
def test_rejects_out_of_range_height_even_if_other_pair_is_uncertain(tmp_path, height):
    paths = _shots(tmp_path, _page(1200, seed=5), [0, 300])
    paths += _shots(tmp_path, _page(1200, seed=6), [0], name="other")  # 1번 쌍은 겹치지 않아 미확정

    with pytest.raises(ValueError, match="본문 범위"):
        merge_screenshots(paths, overrides={0: height})
