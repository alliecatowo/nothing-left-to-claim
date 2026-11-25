"""Ren's post, drawn at the cartridge's 160 by 88 pixel plate size."""

from art_primitives import (
    Image, INK, WALL, VIOLET, WOOD, BRASS_DARK, BRASS,
    IVORY, BLUE_DARK, BLUE, GLASS, PIPE, GREEN, TUBE,
)


def table():
    varnish, light = 28, 29
    im = Image(varnish)
    im.source_colors = {varnish: (57, 40, 49), light: (89, 60, 65)}
    # Same side of the kitchen table each time. A chipped mug has left an
    # unfinished ring in the varnish, with blue light on its far lip.
    im.poly([(0, 0), (74, 0), (68, 6), (47, 6), (43, 11), (48, 15),
             (36, 24), (32, 21), (25, 23), (28, 28), (0, 56)], light)
    im.poly([(0, 5), (26, 4), (36, 1), (56, 1), (50, 5),
             (28, 7), (0, 9)], PIPE)
    im.ellipse(13, 76, 13, 4, BRASS_DARK)
    im.ellipse(13, 75, 11, 3, varnish)
    im.line(4, 77, 10, 78, BRASS)
    im.put(19, 76, BRASS_DARK)
    for x, y, end, y2 in ((0, 20, 159, 17), (0, 61, 159, 59), (83, 85, 159, 84)):
        im.line(x, y, end, y2, INK)
    for x, y, length in ((4, 23, 17), (119, 17, 20), (125, 77, 18), (142, 74, 15)):
        im.line(x, y, x + length, y - 1, light)
    return im


def rent_stub():
    im = table()
    # Carbon duplicate peeks out at the left; torn paper scallops on the right.
    im.poly([(14, 26), (101, 12), (112, 66), (23, 80)], INK)
    im.poly([(12, 22), (96, 8), (106, 62), (21, 75)], BRASS, BRASS_DARK)
    im.poly([(21, 15), (103, 11), (104, 17), (102, 19), (105, 22),
             (104, 25), (107, 32), (104, 35), (108, 38), (108, 61),
             (25, 66)], IVORY, BRASS_DARK)
    im.label(31, 22, "WEEKLY RENT", BRASS_DARK)
    im.line(29, 31, 93, 28, BRASS)
    # Ren has signed the receipt with the landlord's snagging nib. The
    # downstrokes are heavy and the final N carries a long dry exit stroke.
    for points, width in (
        ([(34, 48), (37, 35), (43, 34), (46, 36), (45, 39), (37, 42)], 2),
        ([(40, 41), (45, 47), (48, 47)], 2),
        ([(57, 33), (51, 34), (48, 46), (55, 45)], 2),
        ([(50, 39), (55, 38)], 1),
        ([(58, 46), (61, 33), (66, 43), (70, 31)], 2),
        ([(66, 43), (72, 44), (80, 41)], 1),
    ):
        stroke(im, points, width, WOOD)
    im.label(68, 50, "ROOM 6", BRASS_DARK)
    im.line(29, 57, 61, 55, BRASS)
    # Carbon bruises under the space where the landlord pressed the sum.
    im.rect(25, 53, 3, 5, BLUE_DARK)
    im.line(27, 59, 33, 58, BRASS)
    im.line(90, 14, 99, 14, BRASS)
    for x in range(34, 92, 6):
        im.put(x, 60 - (x - 34) // 16, BRASS)
    # Key bow, barrel and irregular ward, on its worn split ring.
    im.ellipse(127, 28, 14, 13, INK)
    im.ellipse(126, 26, 14, 13, BRASS)
    im.ellipse(126, 26, 12, 11, WALL)
    im.line(116, 18, 125, 13, IVORY)
    im.poly([(130, 30), (137, 33), (142, 40), (138, 49), (132, 51),
             (124, 65), (120, 66), (120, 70), (114, 69), (111, 73),
             (106, 70), (121, 47), (119, 41), (123, 33)], BRASS, INK)
    im.ellipse(130, 40, 5, 5, BRASS_DARK)
    im.line(128, 34, 134, 34, IVORY)
    im.line(125, 48, 111, 69, IVORY)
    return im


def brush_roll():
    im = table()
    # Part of the sleeve-pattern wrapper is still caught under the roll.
    # A dressmaker's V notch and grain arrow are printed on the thin tissue.
    im.poly([(6, 35), (15, 29), (37, 26), (53, 70), (45, 73), (36, 70),
             (34, 74), (19, 78), (16, 64), (12, 60)], BRASS, BRASS_DARK)
    im.line(10, 36, 16, 59, BRASS_DARK)
    im.line(18, 65, 20, 72, BRASS_DARK)
    im.line(19, 69, 21, 71, BRASS_DARK)
    # Left hem turned up. Four needle holes and puckered seams anchor the twill.
    im.poly([(12, 27), (118, 12), (142, 63), (29, 79), (17, 71)], PIPE, INK)
    im.poly([(12, 27), (24, 31), (40, 73), (28, 77), (17, 69)], GREEN, INK)
    im.line(18, 31, 32, 69, TUBE)
    im.line(36, 72, 136, 59, GREEN)
    # The narrow elastic around the roll has bleached paler at the fold.
    im.poly([(54, 22), (61, 21), (83, 67), (76, 68)], BLUE_DARK, INK)
    im.line(56, 23, 62, 34, GLASS)
    im.line(70, 53, 77, 66, BLUE)
    im.line(92, 21, 97, 25, TUBE)
    im.line(92, 25, 97, 21, TUBE)
    for x, y in ((41, 65), (54, 63), (79, 59), (95, 57)):
        im.line(x, y, x + 6, y - 1, TUBE)
    # A fine round brush and a broad flat one. The blunt shapes belong to the
    # ferrules; the tips narrow to individual pixels just before the paper.
    im.poly([(30, 60), (89, 31), (96, 29), (96, 33), (35, 65), (29, 65)], BRASS_DARK, INK)
    im.line(32, 62, 87, 35, BRASS)
    im.poly([(86, 32), (98, 26), (101, 31), (90, 37)], GLASS, BLUE_DARK)
    im.poly([(98, 26), (105, 24), (117, 22), (108, 29), (101, 31)], BLUE_DARK, INK)
    im.line(102, 27, 116, 22, BLUE)
    im.poly([(51, 61), (101, 43), (109, 43), (107, 47), (53, 65)], BRASS, INK)
    im.poly([(100, 43), (111, 39), (113, 44), (103, 48)], GLASS, BLUE_DARK)
    im.poly([(111, 38), (121, 34), (125, 40), (113, 45)], BRASS_DARK, INK)
    im.line(114, 40, 122, 36, BRASS)
    # Two crimps hold each ferrule. One edge of the flat still carries blue
    # paint, and three separated bristles survive on the narrow rigger.
    for x, y in ((90, 32), (94, 30), (102, 43), (107, 41)):
        im.line(x, y, x + 1, y + 2, BLUE)
    im.line(105, 27, 114, 24, PIPE)
    im.line(110, 24, 117, 21, TUBE)
    im.line(114, 41, 122, 37, BRASS)
    im.line(117, 42, 124, 39, IVORY)
    im.line(121, 35, 123, 38, BLUE)
    im.line(119, 37, 123, 40, BLUE_DARK)
    im.line(54, 62, 65, 58, IVORY)
    # Measuring tape winds out past the sleeve pattern.
    im.poly([(100, 72), (120, 69), (133, 72), (146, 68), (152, 62),
             (156, 64), (149, 73), (134, 77), (118, 74), (102, 78)], IVORY, BRASS_DARK)
    for x, y in ((107, 73), (114, 72), (121, 71), (141, 73), (147, 70)):
        im.line(x, y, x + 1, y + 2, BRASS_DARK)
    return im


def stroke(im, points, width=1, color=IVORY):
    for a, b in zip(points, points[1:]):
        im.line(*a, *b, color, width)


def paint_nell(im):
    # Thin rising strokes and loaded downward strokes. Both Ls lean left.
    for pts, width in (
        ([(35, 23), (31, 37)], 2), ([(35, 23), (40, 35), (45, 22)], 1),
        ([(55, 21), (48, 22), (44, 36), (51, 36)], 2),
        ([(48, 29), (53, 28)], 1), ([(60, 21), (55, 35), (63, 35)], 2),
        ([(72, 20), (66, 34), (76, 33)], 2),
    ):
        stroke(im, pts, width)


def paint_mends(im):
    # Lower-case shop script. Shared hairlines join neighboring letters.
    for pts, width in (
        ([(53, 53), (57, 39), (58, 41), (56, 49), (62, 41), (64, 41),
          (61, 51), (68, 40), (70, 39), (68, 49), (70, 51), (74, 48)], 2),
        ([(73, 47), (79, 44), (81, 41), (79, 40), (75, 42), (73, 48),
          (75, 51), (79, 50), (85, 43)], 1),
        ([(83, 50), (86, 41), (88, 39), (87, 45), (93, 39),
          (95, 40), (92, 47), (94, 49), (99, 45)], 2),
        ([(107, 39), (104, 39), (100, 42), (98, 47), (101, 49),
          (105, 46), (112, 32), (108, 44), (108, 48), (112, 47)], 2),
        ([(112, 46), (119, 38), (118, 35), (115, 37), (116, 42),
          (119, 45), (117, 48), (113, 48), (111, 46), (121, 47), (132, 42)], 1),
    ):
        stroke(im, pts, width)


def board(face=None):
    im = table()
    im.poly([(13, 23), (140, 18), (148, 21), (145, 64), (16, 69), (11, 63)], INK)
    im.poly([(13, 19), (142, 15), (146, 18), (143, 60), (16, 65), (12, 60)], BLUE_DARK, INK)
    # The same scrap of exterior ply ages through each painted version.
    im.poly([(12, 52), (15, 54), (17, 60), (22, 61), (15, 63), (12, 60)], BRASS_DARK)
    im.line(18, 62, 38, 61, BRASS)
    im.line(52, 60, 142, 57, BRASS_DARK)
    # The paint has pulled off around the right fastener. A wedge of pale
    # birch ply shows along the lower corner, independent of the lettering.
    im.poly([(132, 18), (139, 17), (143, 18), (140, 20), (135, 20)], PIPE)
    im.line(128, 19, 135, 18, GREEN)
    im.line(13, 55, 16, 59, BRASS)
    im.line(16, 60, 24, 59, BRASS_DARK)
    im.line(132, 59, 140, 59, BLUE)
    im.line(17, 21, 138, 17, BLUE)
    for x, y in ((19, 24), (138, 21)):
        im.ellipse(x, y, 2, 2, INK)
        im.put(x, y + 2, GLASS)
    im.line(18, 56, 63, 54, BLUE)
    im.line(74, 54, 136, 51, BLUE)
    if face in ("words", "nell"):
        paint_nell(im)
        if face == "words":
            paint_mends(im)
    elif face in ("needle", "bare-needle"):
        # The eye is negative space and a single loop crosses its upper edge.
        im.poly([(45, 55), (96, 27), (101, 27), (103, 29), (100, 32)], IVORY, GLASS)
        im.line(95, 30, 99, 28, BLUE_DARK)
        thread = [(81, 23), (88, 22), (98, 29), (106, 31), (116, 26),
                  (119, 27), (118, 33), (107, 40), (95, 45), (86, 44)]
        if face == "needle":
            stroke(im, thread, color=BRASS)
    elif face == "room":
        im.label(36, 27, "ROOM", IVORY, 3)
        im.label(88, 36, "SIX", IVORY, 3)
    elif face == "hours":
        im.label(29, 24, "MON - SAT", IVORY, 2)
        im.label(68, 40, "9 - 5", IVORY, 2)
    else:
        # The lemon-yellow rule is still on the cork straightedge.
        im.poly([(29, 46), (113, 35), (117, 42), (31, 54)], BRASS, BRASS_DARK)
        for j in range(11):
            x = 34 + 7 * j
            y = 47 - j
            im.line(x, y, x + 1, y + (4 if j % 2 == 0 else 2), BRASS_DARK)
        im.line(28, 32, 118, 28, BLUE)
    return im


def pay_packet():
    im = table()
    im.poly([(13, 28), (91, 12), (106, 56), (24, 74)], BRASS, BRASS_DARK)
    im.poly([(15, 28), (57, 42), (92, 13)], IVORY, BRASS_DARK)
    im.line(25, 70, 55, 44, BRASS_DARK)
    im.label(57, 49, "REN", BRASS_DARK)
    # Bleached contact print: shop front, two trouser legs, a child's mitten.
    im.poly([(75, 25), (137, 23), (140, 60), (79, 69)], IVORY, INK)
    im.poly([(80, 28), (133, 27), (135, 55), (83, 60)], BLUE_DARK)
    im.line(84, 37, 131, 33, GLASS, 2)
    im.rect(88, 38, 10, 18, BLUE)
    im.line(91, 44, 89, 55, GLASS, 2)
    im.line(95, 44, 98, 54, GLASS, 2)
    im.ellipse(115, 40, 3, 3, GLASS)
    im.poly([(112, 44), (118, 43), (121, 53), (111, 54)], BLUE)
    im.line(115, 47, 108, 43, GLASS)
    # The wheel of Nell's treadle shows through the shop window, behind them.
    im.ellipse(126, 40, 4, 4, GLASS)
    im.ellipse(126, 40, 2, 2, BLUE_DARK)
    im.line(122, 46, 131, 45, GLASS)
    # Nell labelled the print as well as the envelope. The name runs along
    # the emulsion margin; a cracked corner is turning silver.
    im.label(100, 58, "REN", WOOD)
    im.line(130, 25, 136, 26, BRASS)
    im.line(134, 26, 136, 29, BRASS_DARK)
    for x, y, r in ((61, 66, 9), (81, 74, 8), (96, 66, 7)):
        im.ellipse(x, y + 2, r, r - 3, INK)
        im.ellipse(x, y, r, r - 3, BRASS)
        im.ellipse(x, y, r - 2, r - 4, BRASS_DARK)
        im.line(x - r + 3, y - 2, x - 2, y - r + 3, IVORY)
        im.line(x, y, x + 2, y - 2, BRASS)
    # A milled rim and a worn crown survive only on the top coin.
    im.line(56, 66, 57, 68, BRASS)
    im.line(57, 68, 63, 68, BRASS)
    im.line(63, 68, 65, 65, BRASS)
    im.put(60, 65, IVORY)
    for x in (77, 80, 83):
        im.put(x, 78, BRASS)
    return im


def back():
    im = table()
    im.poly([(17, 23), (132, 13), (143, 55), (25, 69), (18, 63)], BRASS_DARK, INK)
    im.line(25, 66, 142, 53, BRASS)
    im.line(35, 32, 91, 27, BRASS)
    im.line(51, 47, 124, 40, WOOD)
    im.line(37, 50, 72, 47, WOOD)
    # Reused timber. The knot interrupts its own grain just below the wire.
    im.ellipse(96, 48, 8, 2, WOOD)
    im.ellipse(96, 47, 5, 1, BRASS_DARK)
    im.line(83, 48, 89, 48, WOOD)
    im.line(103, 47, 117, 43, WOOD)
    for x, y in ((25, 28), (127, 20)):
        im.ellipse(x, y, 3, 2, WOOD)
        im.put(x, y, INK)
    # Wire is loose, dropping past its former arch. A rusty nail beside it.
    wire = [(26, 28), (31, 34), (53, 40), (76, 40), (102, 34), (127, 20)]
    for a, b in zip(wire, wire[1:]):
        im.line(*a, *b, INK)
        im.line(a[0], a[1] - 1, b[0], b[1] - 1, BRASS)
    # The hanging wire is twisted through the eyelet, with clipped ends
    # standing up; a patch of wood is still pale under the old fixing.
    im.line(25, 27, 30, 31, BRASS)
    im.line(28, 31, 33, 29, WOOD)
    im.line(120, 24, 125, 21, IVORY)
    im.line(124, 21, 125, 17, BRASS)
    im.line(54, 68, 65, 72, BLUE, 2)
    im.line(65, 72, 84, 66, GLASS)
    im.line(53, 65, 51, 71, GLASS, 2)
    return im


def workbook():
    im = Image(INK)
    # Seen from the counter. The fore-edge stops just above the list below it.
    im.poly([(7, 8), (65, 1), (79, 3), (83, 2), (137, 2), (148, 30),
             (83, 37), (69, 35), (8, 39)], PIPE, INK)
    im.poly([(9, 6), (64, 0), (78, 3), (75, 31), (68, 33), (10, 37)],
            BRASS, BRASS_DARK)
    im.poly([(12, 5), (63, 0), (78, 3), (74, 28), (67, 30), (14, 34)],
            IVORY)
    im.poly([(79, 3), (94, 1), (133, 0), (145, 28), (89, 32), (75, 31)],
            IVORY, BRASS_DARK)
    im.line(17, 35, 63, 32, BRASS_DARK)
    im.line(87, 33, 139, 29, BRASS)
    # A group of leaves has cockled against the spine. The blue blot runs
    # between the paper edges at the very foot of the tally page.
    im.line(56, 31, 64, 30, BRASS)
    im.line(65, 30, 70, 29, BRASS_DARK)
    im.line(68, 31, 73, 29, BLUE)
    im.line(69, 32, 74, 30, BLUE_DARK)
    # A ribbon bookmark is trapped under the tally page. Three sheets lift
    # at one thumb-worn corner; the UI starts below the open book.
    im.poly([(28, 33), (32, 32), (33, 36), (30, 35), (28, 37)], BLUE, BLUE_DARK)
    im.line(125, 26, 136, 25, BRASS)
    im.line(127, 27, 140, 26, BRASS_DARK)
    # Pencil rulings and three counted groups, including the unfinished fourth.
    im.line(20, 12, 65, 8, BRASS)
    im.line(22, 26, 64, 22, BRASS)
    for x, y, count in ((23, 17, 4), (40, 15, 4), (56, 14, 2)):
        for i in range(count):
            im.line(x + i * 3, y + (i == 1), x + i * 3 + 1, y + 6 - (i == 3), INK)
        if count == 4:
            im.line(x - 2, y + 6, x + 11, y, INK)
    # The waxed binding dips across the crease four times; each hole has a lip.
    for x, y in ((74, 6), (73, 15), (72, 24)):
        im.ellipse(x, y + 1, 1, 1, BRASS_DARK)
        im.ellipse(x + 8, y, 1, 1, BRASS_DARK)
        stroke(im, [(x, y), (x + 3, y + 2), (x + 6, y + 2), (x + 8, y)], color=PIPE)
    # A remnant of ticket 14, its perforations caught inside the page fold.
    im.poly([(88, 4), (122, 2), (125, 15), (119, 15), (118, 17),
             (116, 16), (114, 18), (90, 19)], GREEN, PIPE)
    im.label(94, 7, "014", INK)
    im.line(109, 7, 117, 6, PIPE)
    im.line(109, 10, 116, 9, PIPE)
    for x in range(94, 121, 4):
        im.put(x, 15 - (x - 94) // 14, TUBE)
    # Short carpenter's pencil. One flat face has worn to bare wood.
    im.poly([(98, 28), (105, 23), (145, 8), (149, 10), (148, 13),
             (108, 27)], WOOD, INK)
    im.line(109, 24, 145, 10, BRASS)
    im.line(137, 14, 144, 11, IVORY)
    im.poly([(99, 27), (106, 22), (109, 26)], BRASS)
    im.line(98, 28, 101, 26, INK)
    return im


def post_scenes():
    yield "ren-post-rent-stub", rent_stub()
    yield "ren-post-brush-roll", brush_roll()
    yield "ren-post-stall-board", board()
    yield "ren-post-saturday-money", pay_packet()
    yield "ren-post-other-side", back()
    for face in ("words", "needle", "room", "hours", "nell", "bare-needle"):
        yield f"ren-post-sign-{face}", board(face)
    yield "ren-workbook", workbook()
