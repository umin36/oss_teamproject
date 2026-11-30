"""입력 검사: 이어 붙일 스크린샷이 조건을 만족하는지 확인합니다."""

from __future__ import annotations

from collections.abc import Sequence
from os import PathLike

from PIL import Image


def validate_images(paths: Sequence[str | PathLike[str]]) -> list[Image.Image]:
    """이어 붙일 스크린샷을 열고 입력 조건을 확인합니다.

    조건: 이미지가 2장 이상이고, 모두 PNG이며, 너비가 모두 같아야 합니다.
    입력 순서는 바꾸지 않습니다.

    Args:
        paths: 위에서 아래로 찍은 순서대로 정렬한 이미지 파일 경로.

    Returns:
        입력 순서 그대로 연 이미지 목록.

    Raises:
        FileNotFoundError: 경로에 파일이 없는 경우.
        ValueError: 이미지가 2장보다 적거나, PNG가 아니거나, 너비가 서로 다른 경우.
            메시지에 문제가 된 파일과 이유를 담습니다.

    Examples:
        >>> images = validate_images(["notice-01.png", "notice-02.png"])
        >>> len(images)
        2
    """
    raise NotImplementedError
