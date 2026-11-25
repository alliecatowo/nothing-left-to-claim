"""Paint the native, one-character-per-pixel XPM2 portrait cels onto a plate."""

from functools import lru_cache
from pathlib import Path

from art_primitives import PALETTE_RGB

PORTRAITS = Path(__file__).resolve().parent.parent / "art" / "portraits"


@lru_cache(maxsize=None)
def load_portrait(name):
    lines = (PORTRAITS / f"{name}.xpm").read_text().splitlines()
    width, height, count, chars = map(int, lines[1].split())
    if chars != 1:
        raise ValueError(f"{name}: expected a single character per pixel")
    swatches = {}
    symbols = set()
    for entry in lines[2:2 + count]:
        symbol, _, color = entry.split()
        symbols.add(symbol)
        if color != "None":
            swatches[symbol] = tuple(bytes.fromhex(color[1:]))
    rows = lines[2 + count:]
    if len(rows) != height or any(len(row) != width for row in rows):
        raise ValueError(f"{name}: invalid pixel dimensions")
    if any(set(row) - symbols for row in rows):
        raise ValueError(f"{name}: undeclared pixel color")
    return swatches, rows


def portrait_inks(im, swatches):
    custom = getattr(im, "source_colors", {})
    pigments = {rgb: index for index, rgb in enumerate(PALETTE_RGB)}
    pigments.update({rgb: index for index, rgb in custom.items()})
    colors = {}
    for symbol, rgb in swatches.items():
        if rgb not in pigments:
            index = len(PALETTE_RGB) + len(custom)
            custom[index] = rgb
            pigments[rgb] = index
        colors[symbol] = pigments[rgb]
    im.source_colors = custom
    return colors


def paint_portrait(im, name, left, top, *, width=None, height=None, flip=False):
    swatches, rows = load_portrait(name)
    colors = portrait_inks(im, swatches)
    source_width, source_height = len(rows[0]), len(rows)
    width = source_width if width is None else width
    height = source_height if height is None else height
    for dy in range(max(0, -top), min(height, im.height - top)):
        row = rows[(2 * dy + 1) * source_height // (2 * height)]
        for dx in range(max(0, -left), min(width, im.width - left)):
            source_x = (2 * dx + 1) * source_width // (2 * width)
            symbol = row[source_width - 1 - source_x if flip else source_x]
            if symbol in colors:
                im.put(left + dx, top + dy, colors[symbol])
    return colors
