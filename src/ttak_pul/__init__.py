"""ttak-pul: 세로로 스크롤하며 찍은 스크린샷을 긴 이미지 한 장으로 이어 붙입니다."""

from .overlap import OverlapCandidate, OverlapDecision, assess_overlap, find_overlap_candidates
from .pipeline import MergeResult, PairReport, merge_screenshots
from .regions import FixedRegions, detect_fixed_regions
from .stitch import stitch_images
from .validate import validate_images

__all__ = [
    "merge_screenshots",
    "MergeResult",
    "PairReport",
    "validate_images",
    "detect_fixed_regions",
    "FixedRegions",
    "find_overlap_candidates",
    "assess_overlap",
    "OverlapCandidate",
    "OverlapDecision",
    "stitch_images",
]
