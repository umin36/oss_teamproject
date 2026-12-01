import pytest
from PIL import Image

from ttak_pul.validate import validate_images


@pytest.mark.parametrize(
    "case",
    ["valid", "empty", "single", "jpeg", "width", "unreadable", "missing"],
)
def test_validate_images(tmp_path, case):
    first = tmp_path / "z-first.png"
    second = tmp_path / "a-second.png"
    Image.new("RGB", (10, 20), "red").save(first)

    if case == "valid":
        Image.new("RGB", (10, 30), "blue").save(second)
        images = validate_images([first, second])

        assert [image.size for image in images] == [(10, 20), (10, 30)]
        assert [image.getpixel((0, 0)) for image in images] == [
            (255, 0, 0),
            (0, 0, 255),
        ]
        return

    if case in ("empty", "single"):
        paths = [] if case == "empty" else [first]
        with pytest.raises(ValueError):
            validate_images(paths)
        return

    if case == "jpeg":
        Image.new("RGB", (10, 20)).save(second, format="JPEG")
    elif case == "width":
        Image.new("RGB", (11, 20)).save(second)
    elif case == "unreadable":
        second.write_bytes(b"not an image")

    expected_error = FileNotFoundError if case == "missing" else ValueError
    with pytest.raises(expected_error) as caught:
        validate_images([first, second])

    assert second.name in str(caught.value)