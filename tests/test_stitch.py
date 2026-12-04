from PIL import Image

from ttak_pul.stitch import stitch_images

RED = (255, 0, 0)
BLUE = (0, 0, 255)


def test_palette_images_keep_original_color():
    red = Image.new("RGB", (4, 4), RED).quantize()

    out = stitch_images([red, red.copy()], [0])

    assert out.convert("RGB").getpixel((0, 0)) == RED
    assert out.convert("RGB").getpixel((0, 7)) == RED


def test_palette_and_rgb_images_keep_original_colors():
    red = Image.new("RGB", (4, 4), RED).quantize()
    blue = Image.new("RGB", (4, 4), BLUE)

    out = stitch_images([red, blue], [0])

    assert out.convert("RGB").getpixel((0, 0)) == RED
    assert out.convert("RGB").getpixel((0, 7)) == BLUE


def test_translucent_rgba_after_rgb_keeps_alpha():
    blue = Image.new("RGB", (4, 4), BLUE)
    translucent_red = Image.new("RGBA", (4, 4), (*RED, 128))

    out = stitch_images([blue, translucent_red], [0])

    assert out.getpixel((0, 0)) == (*BLUE, 255)
    assert out.getpixel((0, 7)) == (*RED, 128)
