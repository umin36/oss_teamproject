"""고정 영역 탐지: 모든 스크린샷에 반복되는 상단 메뉴와 하단 버튼을 찾습니다."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from PIL import Image


@dataclass(frozen=True)
class FixedRegions:
    """모든 스크린샷의 같은 위치에 반복되는 상단과 하단 고정 영역의 높이입니다.

    고정 영역을 뺀 나머지가 본문입니다.

    Attributes:
        top: 상단 고정 영역(메뉴 등)의 높이(px). 없으면 0.
        bottom: 하단 고정 영역(버튼 등)의 높이(px). 없으면 0.
    """

    top: int = 0
    bottom: int = 0


def detect_fixed_regions(images: Sequence[Image.Image]) -> FixedRegions:
    """여러 스크린샷에 반복되는 상단과 하단 고정 영역의 높이를 찾습니다.

    Args:
        images: `validate_images()`를 통과한 이미지 목록. 2장 이상이고 너비가 모두 같습니다.

    Returns:
        찾은 고정 영역. 고정 영역이 없으면 `FixedRegions(top=0, bottom=0)`.
        `top + bottom`은 가장 짧은 이미지의 높이보다 작습니다.

    Examples:
        >>> detect_fixed_regions(images)
        FixedRegions(top=120, bottom=0)
    """
    raise NotImplementedError
