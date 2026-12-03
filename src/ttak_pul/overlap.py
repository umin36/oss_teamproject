"""겹침 탐색과 판단: 이웃한 두 스크린샷이 겹치는 높이를 찾고 확정할 수 있는지 판단합니다."""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np
from PIL import Image

from .regions import FixedRegions

# 픽셀의 밝기가 그 행의 배경(중앙값)이나 상대 픽셀과 이 값보다 많이 다르면 비교할 픽셀로 봅니다.
_INK_THRESHOLD = 16.0
# 점수가 이 값보다 낮은 겹침 높이는 후보로 돌려주지 않습니다. assess_overlap()의 min_score(0.95)보다 낮게 둡니다.
_MIN_CANDIDATE_SCORE = 0.9
# 이보다 낮은 겹침은 몇 줄만 우연히 같아도 점수가 높게 나오므로 비교하지 않습니다.
_MIN_OVERLAP_HEIGHT = 10
# 비교 속도를 위해 이보다 넓은 이미지는 가로만 이 너비로 줄여서 비교합니다.
_COMPARE_WIDTH = 256


@dataclass(frozen=True)
class OverlapCandidate:
    """두 이미지가 겹치는 높이의 후보입니다.

    Attributes:
        height: 앞 이미지 본문의 아래쪽과 뒤 이미지 본문의 위쪽이 겹치는 높이(px). 1 이상.
        score: 겹치는 구간의 유사도. 0.0(전혀 다름)부터 1.0(완전히 같음)까지.
    """

    height: int
    score: float


@dataclass(frozen=True)
class OverlapDecision:
    """겹침 높이를 확정할 수 있는지 판단한 결과입니다.

    Attributes:
        height: 확정한 겹침 높이(px). 확정할 수 없으면 None.
        reason: 확정하지 못한 이유. 확정했으면 None.
    """

    height: int | None
    reason: str | None = None


def _row_similarity(
    upper_rows: np.ndarray,
    lower_rows: np.ndarray,
    upper_ink: np.ndarray | None = None,
    lower_ink: np.ndarray | None = None,
) -> float | None:
    """같은 크기의 두 흑백 구간이 얼마나 비슷한지 0.0~1.0으로 계산합니다.

    배경 픽셀은 어느 높이에서나 같아 보여 점수를 부풀리므로 비교에서 뺍니다.
    행마다 중앙값을 배경색으로 보고, 어느 한쪽에서 배경과 다른 픽셀(글자, 경계)이나
    두 구간끼리 밝기가 다른 픽셀(색만 다른 단색 띠 등)만 비교합니다.

    Args:
        upper_rows: 앞 이미지 본문의 아래쪽 구간. 모양은 (높이, 너비), 값은 0~255.
        lower_rows: 뒤 이미지 본문의 위쪽 구간. `upper_rows`와 모양이 같습니다.
        upper_ink: `upper_rows`에서 배경과 다른 픽셀의 위치(bool). 없으면 여기서 계산합니다.
            같은 행을 여러 번 비교할 때 미리 계산해 넘기면 빨라집니다.
        lower_ink: `lower_rows`에서 배경과 다른 픽셀의 위치(bool). 없으면 여기서 계산합니다.

    Returns:
        1.0이면 완전히 같고 0.0이면 전혀 다릅니다. 비교할 픽셀이 없으면 None.

    Raises:
        ValueError: 두 구간의 모양이 다를 때.
    """
    upper_rows = np.asarray(upper_rows, dtype=np.float32)
    lower_rows = np.asarray(lower_rows, dtype=np.float32)
    if upper_rows.shape != lower_rows.shape:
        raise ValueError(f"두 구간의 모양이 다릅니다: {upper_rows.shape} != {lower_rows.shape}")

    diff = np.abs(upper_rows - lower_rows)
    if upper_ink is None:
        upper_ink = np.abs(upper_rows - np.median(upper_rows, axis=1, keepdims=True)) > _INK_THRESHOLD
    if lower_ink is None:
        lower_ink = np.abs(lower_rows - np.median(lower_rows, axis=1, keepdims=True)) > _INK_THRESHOLD
    compared = upper_ink | lower_ink | (diff > _INK_THRESHOLD)
    if not compared.any():
        return None
    return float(np.clip(1.0 - diff[compared].mean() / 255.0, 0.0, 1.0))


def find_overlap_candidates(
    upper: Image.Image, lower: Image.Image, fixed: FixedRegions, max_candidates: int = 5
) -> list[OverlapCandidate]:
    """이웃한 두 이미지가 겹치는 높이의 후보를 찾습니다.

    고정 영역은 비교에서 빼고, 앞 이미지 본문의 아래쪽과 뒤 이미지 본문의 위쪽을 비교합니다.
    점수가 기준보다 낮은 높이와, 바로 옆 높이보다 점수가 낮은 높이는 후보에서 뺍니다.
    그래서 정답 높이 주변(예: 299, 301)이 후보 자리를 차지하지 않습니다.

    Args:
        upper: 앞(위쪽) 이미지.
        lower: 바로 다음(아래쪽) 이미지. 너비는 `upper`와 같습니다.
        fixed: `detect_fixed_regions()`가 찾은 고정 영역.
        max_candidates: 돌려줄 후보의 최대 개수.

    Returns:
        점수가 높은 순으로 정렬한 후보 목록. 겹치는 부분이 없으면 빈 목록.
    """
    if max_candidates <= 0:
        return []

    bodies, inks = [], []
    for image in (upper, lower):
        if image.width > _COMPARE_WIDTH:
            image = image.resize((_COMPARE_WIDTH, image.height), Image.Resampling.BOX)
        gray = np.asarray(image.convert("L"), dtype=np.float32)
        body = gray[fixed.top : gray.shape[0] - fixed.bottom]
        bodies.append(body)
        # 행의 배경은 겹침 높이와 상관없으므로, 배경과 다른 픽셀의 위치를 한 번만 계산해 둡니다.
        inks.append(np.abs(body - np.median(body, axis=1, keepdims=True)) > _INK_THRESHOLD)
    upper_body, lower_body = bodies
    upper_ink, lower_ink = inks

    # 겹침 높이 h마다 앞 본문의 마지막 h행과 뒤 본문의 첫 h행을 비교합니다.
    scores: dict[int, float] = {}
    for height in range(_MIN_OVERLAP_HEIGHT, min(len(upper_body), len(lower_body)) + 1):
        score = _row_similarity(
            upper_body[-height:], lower_body[:height], upper_ink[-height:], lower_ink[:height]
        )
        if score is not None:
            scores[height] = score

    # 점수가 같은 높이가 이어지면 그중 가장 낮은 높이 하나만 남깁니다.
    peaks = [
        OverlapCandidate(height=h, score=s)
        for h, s in scores.items()
        if s >= _MIN_CANDIDATE_SCORE and s > scores.get(h - 1, -1.0) and s >= scores.get(h + 1, -1.0)
    ]
    peaks.sort(key=lambda c: (-c.score, c.height))
    return peaks[:max_candidates]


def assess_overlap(
    candidates: Sequence[OverlapCandidate], min_score: float = 0.95, min_gap: float = 0.02
) -> OverlapDecision:
    """겹침 높이 후보 중 하나를 확정할 수 있는지 판단합니다.

    가장 높은 후보의 점수가 `min_score` 이상이고, 두 번째 후보보다 `min_gap` 이상 높으면 확정합니다.
    후보가 없거나, 점수가 낮거나, 여러 후보의 점수가 비슷하면 확정하지 않고 이유를 남깁니다.
    후보의 순서는 상관없고, 기준값과 같은 점수나 점수 차는 부동소수점 오차를 감안해 통과로 봅니다.
    점수가 NaN인 후보는 무시합니다.

    Args:
        candidates: `find_overlap_candidates()`가 돌려준 후보 목록.
        min_score: 확정에 필요한 최소 점수.
        min_gap: 가장 높은 후보와 두 번째 후보 사이에 필요한 최소 점수 차이.

    Returns:
        판단 결과. 확정했으면 `height`에 높이가, 아니면 `reason`에 이유가 들어갑니다.

    Examples:
        >>> assess_overlap([OverlapCandidate(height=300, score=0.99)])
        OverlapDecision(height=300, reason=None)
    """
    # 점수가 NaN인 후보는 비교할 수 없으므로 제외합니다. 남기면 정렬 결과가 틀어져 NaN 후보를 확정할 수 있습니다.
    valid = [c for c in candidates if not math.isnan(c.score)]
    if not valid:
        return OverlapDecision(height=None, reason="겹침 후보가 없습니다.")

    ranked = sorted(valid, key=lambda c: c.score, reverse=True)
    best = ranked[0]
    if best.score < min_score and not math.isclose(best.score, min_score, abs_tol=1e-9):
        return OverlapDecision(
            height=None, reason=f"최고 점수 {best.score:.3f}가 기준 {min_score}보다 낮습니다."
        )

    if len(ranked) > 1:
        gap = best.score - ranked[1].score
        if gap < min_gap and not math.isclose(gap, min_gap, abs_tol=1e-9):
            return OverlapDecision(
                height=None, reason=f"1위와 2위 후보의 점수 차 {gap:.3f}가 기준 {min_gap}보다 작습니다."
            )

    return OverlapDecision(height=best.height)
