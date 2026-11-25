"""Integer-pixel drawing and Game Boy Color background conversion."""

import struct
import zlib

WIDTH, HEIGHT = 160, 88
X_FLIP, Y_FLIP = 0x20, 0x40
REVERSED_BITS = bytes(int(f"{value:08b}"[::-1], 2) for value in range(256))
COLORS = [
    ["17141f", "32283c", "57445f", "82718c"],  # Night violet
    ["17141f", "3d3344", "8b5c75", "c1879c"],  # Ash rose
    ["17141f", "40545d", "748984", "bcb994"],  # Industrial green
    ["17141f", "33495e", "647e96", "a5b4bd"],  # Coastal blue
    ["17141f", "665042", "ad865f", "e5d2ad"],  # Lamplight
    ["221825", "632f57", "bb6689", "efadc5"],  # Acrylic pink
    ["17141f", "543e37", "ad806c", "e8c9b5"],  # Flesh and wood
]
PALETTES = [tuple(tuple(bytes.fromhex(color)) for color in p) for p in COLORS]
PALETTE_RGB = [color for p in PALETTES for color in p]
INK, WALL, VIOLET, MIST = range(4)
BROWN, BRUISE, CLOTH, ROSE = range(4, 8)
BLACK, PIPE, GREEN, TUBE = range(8, 12)
NAVY, BLUE_DARK, BLUE, GLASS = range(12, 16)
DARK, BRASS_DARK, BRASS, IVORY = range(16, 20)
PINK_DARK, PINK_LOW, PINK, PINK_LIGHT = range(20, 24)
DEEP, WOOD, SKIN, PEARL = range(24, 28)

GLYPHS = {
    "A": (2, 5, 7, 5, 5), "B": (6, 5, 6, 5, 6), "C": (3, 4, 4, 4, 3),
    "D": (6, 5, 5, 5, 6), "E": (7, 4, 6, 4, 7), "F": (7, 4, 6, 4, 4),
    "G": (3, 4, 5, 5, 3), "H": (5, 5, 7, 5, 5), "I": (7, 2, 2, 2, 7),
    "J": (1, 1, 1, 5, 2), "K": (5, 5, 6, 5, 5), "L": (4, 4, 4, 4, 7),
    "M": (5, 7, 7, 5, 5), "N": (5, 7, 7, 7, 5), "O": (2, 5, 5, 5, 2),
    "P": (6, 5, 6, 4, 4), "Q": (2, 5, 5, 7, 3), "R": (6, 5, 6, 5, 5),
    "S": (3, 4, 2, 1, 6), "T": (7, 2, 2, 2, 2), "U": (5, 5, 5, 5, 7),
    "V": (5, 5, 5, 5, 2), "W": (5, 5, 7, 7, 5), "X": (5, 5, 2, 5, 5),
    "Y": (5, 5, 2, 2, 2), "Z": (7, 1, 2, 4, 7), "0": (7, 5, 5, 5, 7),
    "1": (2, 6, 2, 2, 7), "2": (6, 1, 7, 4, 7), "3": (6, 1, 3, 1, 6),
    "4": (5, 5, 7, 1, 1), "5": (7, 4, 7, 1, 7), "6": (3, 4, 7, 5, 7),
    "7": (7, 1, 2, 2, 2), "8": (7, 5, 7, 5, 7), "9": (7, 5, 7, 1, 6),
    ".": (0, 0, 0, 0, 2), ",": (0, 0, 0, 2, 4), ":": (0, 2, 0, 2, 0),
    "-": (0, 0, 7, 0, 0), "/": (1, 1, 2, 4, 4), "!": (2, 2, 2, 0, 2),
}


class Image:
    def __init__(self, color=INK, width=WIDTH, height=HEIGHT):
        self.width, self.height = width, height
        self.pixels = bytearray([color] * width * height)

    def put(self, x, y, color):
        if 0 <= x < self.width and 0 <= y < self.height:
            self.pixels[y * self.width + x] = color

    def rect(self, x, y, w, h, color):
        lx = max(x, 0)
        rx = min(x + w, self.width)
        if lx >= rx:
            return
        fill = bytes([color] * (rx - lx))
        for j in range(max(y, 0), min(y + h, self.height)):
            start = j * self.width + lx
            self.pixels[start:start + len(fill)] = fill

    def line(self, x, y, x1, y1, color, thickness=1):
        dx = abs(x1 - x)
        dy = -abs(y1 - y)
        step_x = 1 if x < x1 else -1
        step_y = 1 if y < y1 else -1
        error = dx + dy
        while True:
            if thickness == 1:
                self.put(x, y, color)
            else:
                self.rect(x - thickness // 2, y - thickness // 2, thickness, thickness, color)
            if (x, y) == (x1, y1):
                break
            doubled = error * 2
            if doubled >= dy:
                error += dy
                x += step_x
            if doubled <= dx:
                error += dx
                y += step_y

    def poly(self, points, color, outline=None):
        edges = list(zip(points, points[1:] + points[:1]))
        for y in range(max(min(p[1] for p in points), 0), min(max(p[1] for p in points) + 1, self.height)):
            xs = sorted(
                x1 + (y + 0.5 - y1) * (x2 - x1) / (y2 - y1)
                for (x1, y1), (x2, y2) in edges
                if min(y1, y2) <= y < max(y1, y2)
            )
            for left, right in zip(xs[::2], xs[1::2]):
                start = int(left + 0.5)
                self.rect(start, y, int(right + 0.5) - start, 1, color)
        if outline is not None:
            for (x, y), (x1, y1) in edges:
                self.line(x, y, x1, y1, outline)

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(cy - ry, cy + ry + 1):
            if rx == 0 or ry == 0:
                self.put(cx, cy, color)
                continue
            residual = max(0, 1 - ((y - cy) / ry) ** 2)
            extent = int(rx * residual ** 0.5)
            self.rect(cx - extent, y, 2 * extent + 1, 1, color)

    def label(self, x, y, text, color, scale=1):
        for index, letter in enumerate(text):
            for row, bits in enumerate(GLYPHS.get(letter, ())):
                for col in range(3):
                    if bits & (4 >> col):
                        self.rect(x + (4 * index + col) * scale, y + row * scale, scale, scale, color)


def rgb555(color):
    red, green, blue = (round(component * 31 / 255) for component in color)
    return red | (green << 5) | (blue << 10)


def source_colors(im):
    colors = list(PALETTE_RGB)
    for index, rgb in getattr(im, "source_colors", {}).items():
        if index < len(PALETTE_RGB) or not 0 <= index <= 255:
            raise ValueError(f"Local pigment {index} overlaps the shared ramps or exceeds 255")
        if index >= len(colors):
            colors.extend([PALETTE_RGB[0]] * (index + 1 - len(colors)))
        colors[index] = tuple(rgb)
    return colors


def color_distance(a, b):
    return 2 * (a[0] - b[0]) ** 2 + 4 * (a[1] - b[1]) ** 2 + 3 * (a[2] - b[2]) ** 2


def pigment_distance(im, source):
    groups = getattr(im, "pigment_substitutes", {})
    if not groups:
        return color_distance
    alternatives = {source[p]: {source[q] for q in choices} | {source[p]}
                    for p, choices in groups.items()}

    def distance(paint, output):
        cost = color_distance(paint, output)
        if paint in alternatives and output not in alternatives[paint]:
            cost += 200000
        return cost

    return distance


def convert(im, palettes=PALETTES, assigned=None):
    source = source_colors(im)
    distance = pigment_distance(im, source)
    choices = []
    for palette in palettes:
        costs = [
            [distance(rgb, c) for c in palette]
            for rgb in source
        ]
        nearest = [min(range(4), key=c.__getitem__) for c in costs]
        choices.append((nearest, [cost[index] for cost, index in zip(costs, nearest)]))

    patterns, orientations, mapping, attributes = [], {}, [], []
    for top in range(0, im.height, 8):
        for left in range(0, im.width, 8):
            tile = [im.pixels[y * im.width + x] for y in range(top, top + 8) for x in range(left, left + 8)]
            pal = assigned[len(mapping)] if assigned is not None else min(
                range(len(choices)), key=lambda index: sum(choices[index][1][p] for p in tile))
            indexes = [choices[pal][0][p] for p in tile]
            encoded = bytearray()
            for row in range(0, 64, 8):
                pixels = indexes[row:row + 8]
                encoded.extend(sum(((p >> plane) & 1) << (7 - x) for x, p in enumerate(pixels)) for plane in range(2))
            pattern = bytes(encoded)
            if pattern not in orientations:
                tile_id = len(patterns)
                patterns.append(pattern)
                flipped_x = pattern.translate(REVERSED_BITS)
                flipped_y = b"".join(pattern[row:row + 2] for row in range(14, -1, -2))
                orientations[pattern] = (tile_id, 0)
                orientations.setdefault(flipped_x, (tile_id, X_FLIP))
                orientations.setdefault(flipped_y, (tile_id, Y_FLIP))
                orientations.setdefault(flipped_y.translate(REVERSED_BITS), (tile_id, X_FLIP | Y_FLIP))
            tile_id, flip = orientations[pattern]
            mapping.append(tile_id)
            attributes.append(pal | flip)
    return patterns, mapping, attributes


def png(path, tiles, mapping, attributes, palettes=PALETTES):
    def chunk(name, data):
        return struct.pack(">I", len(data)) + name + data + struct.pack(">I", zlib.crc32(name + data))

    rows = bytearray()
    for y in range(HEIGHT):
        rows.append(0)
        for tx in range(WIDTH // 8):
            tile = (y // 8) * (WIDTH // 8) + tx
            p = tiles[mapping[tile]]
            attr = attributes[tile]
            row = 7 - (y % 8) if attr & Y_FLIP else y % 8
            lo, hi = p[2 * row:2 * row + 2]
            columns = range(8) if attr & X_FLIP else range(7, -1, -1)
            for x in columns:
                color = (lo >> x & 1) | ((hi >> x & 1) << 1)
                col = rgb555(palettes[attr & 7][color])
                rows.extend(round(((col >> offset) & 31) * 255 / 31) for offset in (0, 5, 10))
    path.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(rows))
        + chunk(b"IEND", b"")
    )
