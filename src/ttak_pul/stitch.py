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
        원본 너비와 색을 유지한 긴 이미지. 입력 모드와 관계없이 색과 투명도를 보존하도록
        `RGBA` 모드로 돌려줍니다.

    Raises:
        ValueError: 이미지가 2장보다 적거나, `heights`의 길이가 맞지 않거나, 겹침 높이가
            음수이거나 인접 이미지의 본문 높이보다 큰 경우.
    """
    if len(images) < 2:
        raise ValueError("이미지가 2장 이상이어야 합니다.")
    if len(heights) != len(images) - 1:
        raise ValueError("겹침 높이의 개수는 이미지 개수보다 하나 적어야 합니다.")

    width = images[0].width
    body_heights = [image.height - fixed.top - fixed.bottom for image in images]
    if any(height < 0 for height in body_heights):
        raise ValueError("고정 영역 높이가 이미지 높이보다 큽니다.")
    for index, overlap in enumerate(heights):
        if overlap < 0 or overlap > min(body_heights[index], body_heights[index + 1]):
            raise ValueError(f"{index}번 이미지 쌍의 겹침 높이가 본문 범위를 벗어났습니다.")

    # 팔레트(P) 모드나 서로 다른 모드가 섞여도 색과 투명도가 유지되도록 RGBA로 맞춥니다.
    images = [image.convert("RGBA") for image in images]
    result_height = fixed.top + sum(body_heights) - sum(heights) + fixed.bottom
    result = Image.new("RGBA", (width, result_height))
    y = 0
    if fixed.top:
        result.paste(images[0].crop((0, 0, width, fixed.top)), (0, y))
        y += fixed.top

    for index, image in enumerate(images):
        overlap = heights[index - 1] if index else 0
        body = image.crop((0, fixed.top + overlap, width, image.height - fixed.bottom))
        result.paste(body, (0, y))
        y += body.height

    if fixed.bottom:
        last = images[-1]
        result.paste(last.crop((0, last.height - fixed.bottom, width, last.height)), (0, y))

    return result
