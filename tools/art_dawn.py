"""Palette keyframes and a single drifting dust pixel for the apartment window."""

from art_primitives import PALETTES

DAWN_STEPS = 16
BLUE_PALETTE = 3
PINK_PALETTE = 5

# One pattern unique to the projection, in scene-art tile coordinates (no HUD).
DUST_POSITION = (13, 5)
DUST_PATH = (None, (6, 4), (5, 4), (4, 3), (3, 2), (2, 2), (1, 1), None)


def palette_rows(index, keyframes):
    rows = []
    for (start, a), (end, b) in zip(keyframes, keyframes[1:]):
        origin = [tuple(bytes.fromhex(word)) for word in a]
        target = [tuple(bytes.fromhex(word)) for word in b]
        for step in range(start, end + 1):
            if step < len(rows):
                continue
            colors = [
                tuple(round(c1 + (c2 - c1) * (step - start) / (end - start))
                      for c1, c2 in zip(rgb1, rgb2))
                for rgb1, rgb2 in zip(origin, target)
            ]
            rows.append((PALETTES[index][0], *colors))
    assert len(rows) == DAWN_STEPS
    return rows


def colors():
    blue = palette_rows(BLUE_PALETTE, (
        (0, ("33495e", "647e96", "a5b4bd")),
        (5, ("3d506a", "728ba1", "bdc9c9")),
        (10, ("535973", "8f95a8", "d9c6b3")),
        (15, ("5b596e", "aa9c9e", "ecd2ad")),
    ))
    pink = palette_rows(PINK_PALETTE, (
        (0, ("562949", "a95a7f", "e1a2bd")),
        (5, ("632f57", "bb6689", "efadc5")),
        (10, ("703c58", "c47d91", "f4bbad")),
        (15, ("654052", "bb8288", "edc1a7")),
    ))
    return blue, pink


def dust_patterns(tiles, mapping, attrs):
    x, y = DUST_POSITION
    index = y * 20 + x
    ident = mapping[index]
    if mapping.count(ident) != 1 or attrs[index] != PINK_PALETTE:
        raise ValueError("The animated dust requires an unmapped duplicate-free pink tile.")
    base = tiles[ident]
    frames = []
    for point in DUST_PATH:
        pattern = bytearray(base)
        if point is not None:
            px, py = point
            bit = 1 << (7 - px)
            pattern[py * 2] |= bit
            pattern[py * 2 + 1] |= bit
        frames.append(pattern)
    return ident, frames
