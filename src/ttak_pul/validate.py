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
        ValueError: 이미지가 2장보다 적거나, 이미지 파일을 열 수 없거나, PNG가 아니거나,
            너비가 서로 다른 경우. 메시지에 문제가 된 파일과 이유를 담습니다.

    Examples:
        >>> images = validate_images(["notice-01.png", "notice-02.png"])
        >>> len(images)
        2
    """
    if len(paths) < 2:
        raise ValueError("이미지 경로가 2개 이상이어야 합니다.")

    images: list[Image.Image] = []
    first_path: str | PathLike[str] | None = None
    first_width: int | None = None

    for path in paths:
        try:
            with Image.open(path) as image:
                if image.format != "PNG":
                    raise ValueError(f"{path}: PNG 파일이 아닙니다.")
                image.load()
                if first_width is not None and image.width != first_width:
                    raise ValueError(
                        f"{path}: 너비가 {image.width}px로, {first_path}의 "
                        f"너비 {first_width}px와 다릅니다."
                    )
                if first_width is None:
                    first_path = path
                    first_width = image.width
                images.append(image.copy())
        except FileNotFoundError:
            raise
        except (OSError, Image.DecompressionBombError) as error:
            raise ValueError(f"{path}: 이미지를 열 수 없습니다: {error}") from error

    return images
