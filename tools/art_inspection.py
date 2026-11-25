"""The inspection counter and a few hand-drawing operations at cartridge scale."""

from collections import deque

from art_primitives import Image, PALETTE_RGB, WALL, INK, WIDTH, HEIGHT


def stroke(im, points, pigment, width=1):
    for start, end in zip(points, points[1:]):
        im.line(*start, *end, pigment, width)


def wash(im, points, ground, pigment):
    """Lay a plane of light into one material, preserving its seams and facets."""
    mask = Image()
    mask.poly(points, 1)
    for y in range(max(0, min(p[1] for p in points)), min(HEIGHT, max(p[1] for p in points) + 1)):
        for x in range(max(0, min(p[0] for p in points)), min(WIDTH, max(p[0] for p in points) + 1)):
            pos = y * WIDTH + x
            if mask.pixels[pos] and im.pixels[pos] == ground:
                im.pixels[pos] = pigment


def stage(color=WALL, pigments=None):
    im = Image(color)
    im.counter_color = color
    # Object-specific inks are applied after drawing: artists can use familiar
    # ramp roles while two different leathers still have different local dyes.
    im.local_inks = {key: bytes.fromhex(value) for key, value in (pigments or {}).items()}
    rgb = im.local_inks.get(color, PALETTE_RGB[color])
    im.source_colors = {
        28: tuple(max(0, int(n * .73)) for n in rgb),
        29: tuple(min(255, n + d) for n, d in zip(rgb, (10, 6, 5))),
        30: tuple(int((n + dark) * .45) for n, dark in zip(rgb, PALETTE_RGB[INK])),
    }
    return im


def counter(im):
    """Cast a shallow contact shadow from the actual silhouette onto the desk."""
    ground = im.counter_color
    front = bytes(im.pixels)
    # The table and an object's own deepest fold can share a pigment. Flood
    # from outside its outline so that the cast shadow never enters the fold.
    exterior = bytearray(WIDTH * HEIGHT)
    pending = deque([0])
    while pending:
        pos = pending.popleft()
        if exterior[pos] or front[pos] != ground:
            continue
        exterior[pos] = 1
        x = pos % WIDTH
        if x: pending.append(pos - 1)
        if x + 1 < WIDTH: pending.append(pos + 1)
        if pos >= WIDTH: pending.append(pos - WIDTH)
        if pos + WIDTH < len(front): pending.append(pos + WIDTH)
    for y in range(HEIGHT):
        for x in range(WIDTH):
            pos = y * WIDTH + x
            if not exterior[pos]:
                continue
            # A strong contact a pixel away, a softer edge further downstage.
            if y >= 2 and x >= 2 and front[pos - WIDTH * 2 - 2] != ground:
                im.pixels[pos] = 30
            elif y >= 5 and x >= 5 and front[pos - WIDTH * 5 - 5] != ground:
                im.pixels[pos] = 28
    # The inspection surface is a desk blotter. Its curved pool of lamplight
    # stops at the rolled lip. Paint only exposed desk, even inside handles.
    desk = Image(ground)
    desk.ellipse(54, 12, 100, 60, 29)
    desk.poly([(0, 80), (78, 84), (159, 77), (159, 88), (0, 88)], 28)
    stroke(desk, [(0, 79), (47, 82), (77, 82), (126, 79), (159, 76)], 29)
    # A mug once stood at the edge. Two broken arcs read as a cup ring
    # without a complete circle competing with the object under inspection.
    stroke(desk, [(0, 54), (4, 55), (10, 55), (16, 53), (19, 50)], 28)
    stroke(desk, [(18, 46), (14, 44), (8, 43)], 28)
    stroke(desk, [(1, 56), (8, 56), (12, 55)], 29)
    for x, y, length in ((0, 15, 16), (3, 17, 5), (137, 72, 19), (147, 70, 5)):
        desk.line(x, y, x + length, y - 1, 29)
    for pos, pigment in enumerate(desk.pixels):
        if exterior[pos] and im.pixels[pos] == ground:
            im.pixels[pos] = pigment
    table = bytearray(range(256))
    for old, rgb in im.local_inks.items():
        new = 31 + old
        im.source_colors[new] = tuple(rgb)
        table[old] = new
    im.pixels = im.pixels.translate(table)
    return im
