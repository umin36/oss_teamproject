import numpy as np
from PIL import Image, ImageDraw

from ttak_pul.pipeline import merge_screenshots

WIDTH, VIEW, HEADER = 400, 600, 60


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


def _shots(tmp_path, page, tops):
    paths = []
    for i, top in enumerate(tops):
        shot = Image.new("RGB", (WIDTH, VIEW), (20, 90, 200))
        shot.paste(page.crop((0, top, WIDTH, top + VIEW - HEADER)), (0, HEADER))
        path = tmp_path / f"shot-{i}.png"
        shot.save(path)
        paths.append(path)
    return paths


def test_merges_screenshots_into_original_page(tmp_path):
    page = _page(1500)
    paths = _shots(tmp_path, page, [0, 400, 800])
    out = tmp_path / "merged.png"

    result = merge_screenshots(paths, out)

    assert result.uncertain == []
    assert out.exists()
    body = np.asarray(result.image.convert("RGB"))[HEADER:]
    assert np.array_equal(body, np.asarray(page.crop((0, 0, WIDTH, 800 + VIEW - HEADER))))


def test_does_not_stitch_when_overlap_is_uncertain(tmp_path):
    paths = _shots(tmp_path, _page(1200, seed=1), [0])
    other = Image.new("RGB", (WIDTH, VIEW), (20, 90, 200))
    other.paste(_page(VIEW, seed=2).crop((0, 0, WIDTH, VIEW - HEADER)), (0, HEADER))
    other.save(tmp_path / "other.png")
    out = tmp_path / "merged.png"

    result = merge_screenshots([paths[0], tmp_path / "other.png"], out)

    assert result.image is None
    assert [pair.index for pair in result.uncertain] == [0]
    assert not out.exists()


def test_overrides_set_overlap_height(tmp_path):
    paths = _shots(tmp_path, _page(1200, seed=3), [0, 300])

    result = merge_screenshots(paths, overrides={0: 240})

    fixed = result.fixed
    assert result.uncertain == []
    assert result.image.height == 2 * VIEW - fixed.top - fixed.bottom - 240
