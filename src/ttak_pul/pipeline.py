"""전체 흐름: 스크린샷 파일들을 검사하고, 겹침을 찾아 긴 이미지 한 장으로 합칩니다."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from os import PathLike

from PIL import Image

from .overlap import OverlapCandidate, OverlapDecision, assess_overlap, find_overlap_candidates
from .regions import FixedRegions, detect_fixed_regions
from .stitch import stitch_images
from .validate import validate_images


@dataclass(frozen=True)
class PairReport:
    """이웃한 두 이미지(`index`번과 `index + 1`번)의 겹침 판단 결과입니다.

    Attributes:
        index: 앞 이미지의 번호(0부터).
        candidates: 찾은 겹침 높이 후보. 사용자가 높이를 지정했으면 빈 목록.
        decision: 판단 결과. 확정하지 못했으면 `decision.height`가 None.
    """

    index: int
    candidates: list[OverlapCandidate]
    decision: OverlapDecision


@dataclass(frozen=True)
class MergeResult:
    """`merge_screenshots()`의 결과입니다.

    Attributes:
        image: 합친 긴 이미지. 확정하지 못한 쌍이 하나라도 있으면 None.
        fixed: 찾은 상단과 하단 고정 영역.
        pairs: 이웃한 이미지 쌍마다의 판단 결과.
    """

    image: Image.Image | None
    fixed: FixedRegions
    pairs: list[PairReport]

    @property
    def uncertain(self) -> list[PairReport]:
        """겹침 높이를 확정하지 못해 확인이 필요한 쌍의 목록."""
        return [pair for pair in self.pairs if pair.decision.height is None]


def merge_screenshots(
    paths: Sequence[str | PathLike[str]],
    out: str | PathLike[str] | None = None,
    overrides: Mapping[int, int] | None = None,
) -> MergeResult:
    """세로로 스크롤하며 찍은 스크린샷을 긴 이미지 한 장으로 합칩니다.

    입력 검사, 고정 영역 탐지, 겹침 탐색과 판단, 합성을 차례로 실행합니다. 확정하지 못한 쌍이
    있으면 이어 붙이지 않고 결과만 돌려주며, 그 쌍의 높이를 `overrides`로 지정해 다시 부르면 됩니다.

    Args:
        paths: 위에서 아래로 찍은 순서대로 정렬한 PNG 파일 경로. 2개 이상.
        out: 합친 이미지를 저장할 PNG 경로. None이면 저장하지 않습니다.
        overrides: 쌍 번호(앞 이미지의 번호)별로 직접 지정할 겹침 높이(px, 본문 기준).

    Returns:
        합친 이미지와 쌍마다의 판단 결과. 확인이 필요한 쌍은 `uncertain`에 있습니다.

    Raises:
        FileNotFoundError: 경로에 파일이 없는 경우.
        ValueError: 입력 조건이 맞지 않거나, `overrides`의 쌍 번호가 없거나 높이가 0부터
            두 이미지의 본문 높이 중 작은 값 사이가 아닌 경우(겹침 탐색 전에 검사).
    """
    overrides = overrides or {}
    images = validate_images(paths)
    fixed = detect_fixed_regions(images)
    bodies = [image.height - fixed.top - fixed.bottom for image in images]
    for index, height in overrides.items():
        if not 0 <= index < len(images) - 1:
            raise ValueError(f"overrides에 없는 쌍 번호입니다: {index} (0부터 {len(images) - 2}까지 쓸 수 있습니다)")
        if not 0 <= height <= min(bodies[index], bodies[index + 1]):
            raise ValueError(f"{index}번 쌍의 지정 높이가 본문 범위를 벗어났습니다: {height}px")

    pairs = []
    for index, (upper, lower) in enumerate(zip(images, images[1:])):
        if index in overrides:
            pairs.append(PairReport(index, [], OverlapDecision(height=overrides[index])))
            continue
        candidates = find_overlap_candidates(upper, lower, fixed)
        pairs.append(PairReport(index, candidates, assess_overlap(candidates)))

    heights = [pair.decision.height for pair in pairs]
    if None in heights:
        return MergeResult(image=None, fixed=fixed, pairs=pairs)

    image = stitch_images(images, heights, fixed)
    if out is not None:
        image.save(out, format="PNG")
    return MergeResult(image=image, fixed=fixed, pairs=pairs)
