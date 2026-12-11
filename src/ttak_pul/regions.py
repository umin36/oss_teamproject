"""고정 영역 탐지: 모든 스크린샷에 반복되는 상단 메뉴와 하단 버튼을 찾습니다."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np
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
    # 행 비교 기준. 압축이나 렌더링 때문에 생기는 작은 차이(0~255 중 3 이하)는 같은 것으로 봅니다.
    tolerance = 3.0
    arrays = [np.asarray(image.convert("RGB"), dtype=np.int16) for image in images]
    min_height = min(array.shape[0] for array in arrays)

    # 상단은 위쪽 끝을, 하단은 아래쪽 끝을 맞춰 가장 짧은 이미지 높이까지만 비교합니다.
    # 하단은 이미지를 위아래로 뒤집어 상단과 같은 방법으로 셉니다.
    counts = []
    for aligned in ([a[:min_height] for a in arrays], [a[::-1][:min_height] for a in arrays]):
        # aligned[i][y]는 i번째 이미지의 y번째 행입니다. 첫 이미지와의 평균 차이를 잽니다.
        diffs = [np.abs(a - aligned[0]).mean(axis=(1, 2)) for a in aligned[1:]]
        is_fixed = np.max(diffs, axis=0) <= tolerance
        # 맨 끝부터 이어지는 고정 행의 수. 처음으로 다른 행이 나오는 위치입니다.
        count = min_height if is_fixed.all() else int(np.argmin(is_fixed))
        # 상단 상태 표시줄의 시계처럼 맨 위 5% 안에서만 잠깐 달라지고 다시 같은 행이 이어지면,
        # 그 뒤의 무늬 있는 행(앱 바 등)까지 고정 영역으로 셉니다. 단색 여백은 이어 붙이지 않습니다.
        edge = max(1, min_height // 20)
        if not counts and count < edge and is_fixed[count:edge].any():
            start = count + int(np.argmax(is_fixed[count:]))
            end = min_height if is_fixed[start:].all() else start + int(np.argmin(is_fixed[start:]))
            if np.ptp(aligned[0][start:end], axis=(0, 1)).max() > tolerance:
                count = end
        # 고정 영역 전체(가로와 세로 모두)가 한 가지 색(빈 여백)이면 메뉴가 아니라 본문 여백으로 봅니다.
        # 단색 바 아래 구분선처럼 행마다 색이 다르면 고정 영역으로 셉니다.
        rows = aligned[0][:count]
        has_content = count > 0 and np.ptp(rows, axis=(0, 1)).max() > tolerance
        counts.append(count if has_content else 0)
    top, bottom = counts
    # 모든 행이 같으면(본문이 남지 않으면) 고정 영역을 구분할 수 없으므로 없는 것으로 봅니다.
    if top + bottom >= min_height:
        return FixedRegions()
    return FixedRegions(top=top, bottom=bottom)
