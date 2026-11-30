"""이미지 합성: 겹치는 높이를 반영해 스크린샷을 긴 이미지 한 장으로 합칩니다."""

from __future__ import annotations

from collections.abc import Sequence

from PIL import Image

from .regions import FixedRegions


def stitch_images(
    images: Sequence[Image.Image], heights: Sequence[int], fixed: FixedRegions = FixedRegions()
) -> Image.Image:
    """겹치는 높이를 반영해 스크린샷을 긴 이미지 한 장으로 합칩니다.

    각 이미지의 본문을 순서대로 이어 붙이고, 겹치는 부분은 한 번만 남깁니다.
    상단 고정 영역은 첫 이미지의 것을, 하단 고정 영역은 마지막 이미지의 것을 한 번씩만 남깁니다.

    Args:
        images: 위에서 아래로 찍은 순서대로 정렬한 이미지. 2장 이상이고 너비가 모두 같습니다.
        heights: 이웃한 이미지 쌍마다 겹치는 본문 높이(px). `heights[i]`는 `images[i]`와
            `images[i + 1]` 사이의 값이며, 길이는 `len(images) - 1`입니다.
        fixed: `detect_fixed_regions()`가 찾은 고정 영역. 없으면 기본값을 씁니다.

    Returns:
        원본 너비와 색을 유지한 긴 이미지.

    Raises:
        ValueError: `heights`의 길이가 맞지 않거나, 겹침 높이가 음수이거나 본문 높이보다 큰 경우.
    """
    raise NotImplementedError
