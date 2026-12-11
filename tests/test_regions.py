import pytest
from PIL import Image

from ttak_pul.regions import FixedRegions, detect_fixed_regions


@pytest.mark.parametrize(
    "top,bottom,style,expected",
    [
        pytest.param(4, 0, "pattern", (4, 0), id="top-only"),
        pytest.param(0, 3, "pattern", (0, 3), id="bottom-only"),
        pytest.param(4, 3, "pattern", (4, 3), id="both"),
        pytest.param(0, 0, "pattern", (0, 0), id="none"),
        pytest.param(4, 3, "plain", (0, 0), id="plain-margins"),
        pytest.param(4, 3, "divider", (4, 3), id="solid-bars-with-dividers"),
        pytest.param(0, 0, "identical", (0, 0), id="all-rows-match"),
    ],
)
def test_detect_fixed_regions(top, bottom, style, expected):
    if style == "identical":
        # Every row matches, but the image is not a single solid color.
        image = Image.new("RGB", (12, 20), "white")
        image.paste("black", (0, 0, 6, 20))
        images = [image, image.copy()]
    else:
        images = []
        for height, color in [(20, "red"), (20, "red"), (26, "blue")]:
            image = Image.new("RGB", (12, height), color)
            for start, end in [(0, top), (height - bottom, height)]:
                if start == end:
                    continue
                image.paste("white", (0, start, 12, end))
                if style == "pattern":
                    image.paste("black", (0, start, 6, end))
                elif style == "divider":
                    y = end - 1 if start == 0 else start
                    image.paste("black", (0, y, 12, y + 1))
            images.append(image)

    assert detect_fixed_regions(images) == FixedRegions(*expected)


@pytest.mark.parametrize("bar,expected", [("red", 31), ("white", 0)], ids=["app-bar", "plain-margin"])
def test_status_bar_clock_change_keeps_bar_below_fixed(bar, expected):
    # 맨 위 3~6행(시계)만 사진마다 다르고, 7~30행은 모든 사진에서 같으며, 31행부터 본문이 다릅니다.
    images = []
    for clock, body in [("black", "blue"), ("gray", "green"), ("white", "yellow")]:
        image = Image.new("RGB", (40, 200), body)
        image.paste("silver", (0, 0, 40, 7))
        image.paste(clock, (30, 3, 38, 7))
        image.paste(bar, (0, 7, 40, 31))
        if bar != "white":
            image.paste("white", (5, 15, 25, 22))
        images.append(image)

    assert detect_fixed_regions(images) == FixedRegions(top=expected, bottom=0)
