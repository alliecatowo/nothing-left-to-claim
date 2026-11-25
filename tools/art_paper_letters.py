"""Three keepsakes from the flat, drawn at the cartridge's native resolution."""

from art_primitives import (
    Image, INK, WALL, VIOLET, MIST, BRASS_DARK, BRASS, IVORY,
    WOOD, PIPE, GREEN, TUBE, BLUE_DARK, BLUE, GLASS, ROSE,
)


def ferry_stencil():
    # Warm oilboard against the faded blue sleeve of Ren's old deck coat.
    im = Image(BLUE_DARK)
    im.poly([(0, 0), (56, 0), (42, 14), (0, 24)], PIPE)
    im.poly([(0, 69), (44, 75), (75, 87), (0, 87)], INK)
    im.line(0, 64, 60, 79, BLUE)
    for x in range(0, 26, 5):
        im.line(x, 67 + x // 4, x + 2, 67 + x // 4, TUBE)
    # A dried red ferry stripe lies beneath the stencil. The view through the
    # O matches the exposed stripe at either side of the card.
    red, pale = 28, 29
    im.source_colors = {red: (139, 61, 63), pale: (210, 120, 102)}
    im.poly([(0, 53), (159, 23), (159, 43), (0, 74)], red)
    im.line(0, 54, 159, 24, pale)
    card = [(24, 17), (125, 9), (141, 59), (137, 64), (127, 65), (126, 68),
            (60, 78), (35, 78), (22, 23)]
    im.poly([(x + 3, y + 4) for x, y in card], INK)
    im.poly(card, BRASS, WOOD)
    im.line(25, 18, 123, 10, IVORY)
    im.line(36, 75, 57, 73, IVORY)
    im.poly([(35, 23), (55, 21), (51, 25), (38, 26)], BRASS_DARK)
    im.label(33, 32, 'NORTH', WOOD)
    im.label(37, 41, 'LOFT', WOOD)
    # Two separate openings leave top and bottom bridges holding the centre.
    left = [(85, 21), (80, 21), (69, 26), (61, 37), (60, 48), (66, 58), (76, 64),
            (83, 65), (83, 58), (77, 55), (72, 49), (71, 41), (76, 32), (84, 28)]
    right = [(90, 20), (100, 20), (111, 25), (118, 34), (120, 43), (117, 52),
             (107, 61), (90, 65), (89, 58), (99, 56), (106, 48), (107, 40),
             (103, 33), (97, 29), (89, 28)]
    mask = Image(0)
    for hole in (left, right):
        mask.poly(hole, 1, 1)
    for y in range(20, 66):
        for x in range(60, 121):
            if mask.pixels[y * 160 + x]:
                edge = 53 - (30 * x // 159)
                im.put(x, y, BLUE_DARK if y < edge or y > edge + 20 else pale if y == edge else red)
    for x, y, xx, yy in ((61, 38, 69, 27), (76, 63, 82, 64), (99, 21, 110, 26), (116, 52, 107, 60)):
        im.line(x, y, xx, yy, WOOD)
    # The knife dragged through the bottom bridge twice. Only a narrow
    # sliver of pale fibre is left where the old blue paint has chipped.
    im.line(81, 58, 82, 63, BLUE)
    im.line(89, 60, 90, 65, BRASS_DARK)
    im.line(90, 64, 94, 63, IVORY)
    im.line(86, 59, 87, 68, BRASS_DARK)
    im.line(86, 64, 89, 65, IVORY)
    # Thumb-wide crescents of old paint, caught at the worn edge.
    for x, y, end in ((112, 59, 116), (114, 61, 121), (115, 64, 122), (121, 61, 124)):
        im.line(x, y, end, y - 1, pale)
    im.ellipse(32, 21, 2, 2, WOOD)
    im.put(32, 21, BLUE_DARK)
    im.focal_areas = [(60, 20, 120, 66, 1)]
    return im


def fox_doodle(im, printing, faded):
    # Kit draws the fox with four swift strokes and lets its tail run off the form.
    im.poly([(96, 42), (101, 42), (100, 36), (105, 39), (109, 34), (110, 40),
             (115, 42), (122, 40), (129, 34), (134, 35), (131, 40), (125, 45),
             (115, 49), (106, 48), (102, 46), (98, 46)], printing)
    im.line(108, 47, 104, 53, printing)
    im.line(117, 47, 122, 51, printing)
    im.put(102, 42, faded)


def bus_transfer():
    # A damp transfer left on the top lip of the flat's sash window.
    im = Image(BLUE_DARK)
    im.rect(0, 18, 160, 4, PIPE)
    im.rect(0, 23, 160, 3, INK)
    im.poly([(0, 61), (159, 48), (159, 87), (0, 87)], WALL)
    im.line(0, 62, 159, 49, BLUE)
    im.line(0, 80, 159, 66, PIPE)
    for x, h in ((11, 5), (20, 3), (31, 6), (139, 4), (146, 8)):
        im.rect(x, 16 - h, 2, h, BLUE)
    stock, faded, printing = 28, 29, 30
    im.source_colors = {stock: (167, 193, 166), faded: (202, 210, 175), printing: (52, 74, 70)}
    # A perforated end and its pink duplicate, slipped sideways under the green.
    card = [(15, 26), (129, 13), (133, 16), (130, 19), (135, 22), (132, 26),
            (137, 28), (135, 32), (140, 35), (137, 39), (142, 42), (139, 45),
            (144, 48), (142, 51), (146, 55), (142, 60), (28, 75), (26, 68), (23, 67)]
    im.poly([(x + 3, y + 5) for x, y in card], INK)
    im.poly([(x + 1, y + 2) for x, y in card], ROSE, VIOLET)
    im.poly(card, stock, printing)
    im.line(19, 28, 126, 16, faded)
    im.label(28, 31, 'NIGHT', printing)
    im.label(31, 40, 'TRANSFER', printing)
    im.line(26, 49, 83, 43, printing)
    im.line(27, 51, 83, 45, faded)
    for x, y in ((43, 61), (53, 59), (68, 56), (73, 54)):
        im.ellipse(x, y, 3, 4, printing)
        im.ellipse(x + 1, y, 2, 3, WALL)
        im.put(x + 2, y - 3, IVORY)
    im.put(70, 55, BRASS)
    im.put(72, 54, IVORY)
    im.line(86, 25, 96, 63, printing)
    im.label(94, 25, 'OLD BATHS', printing)
    fox_doodle(im, printing, faded)
    im.line(95, 58, 133, 53, GREEN)
    im.line(104, 59, 126, 56, GREEN)
    return im


def set_list():
    # June's pencilled set on an instrument case. The thumb latch catches the
    # footlight and the last two bars vanish into a real horizontal fold.
    im = Image(WALL)
    im.poly([(0, 9), (159, 0), (159, 69), (0, 82)], PIPE)
    im.poly([(0, 14), (159, 4), (159, 65), (0, 76)], WALL)
    im.line(0, 13, 159, 3, GREEN)
    im.line(0, 81, 159, 68, INK, 2)
    im.rect(139, 39, 15, 20, INK)
    im.rect(140, 39, 12, 17, BRASS_DARK)
    im.rect(142, 40, 8, 4, BRASS)
    im.rect(144, 45, 5, 8, BRASS)
    im.line(143, 41, 148, 41, IVORY)
    page = [(24, 9), (108, 6), (127, 59), (133, 67), (76, 78), (42, 83), (37, 78)]
    im.poly([(x + 3, y + 3) for x, y in page], INK)
    im.poly(page, IVORY, BRASS_DARK)
    im.poly([(33, 41), (119, 34), (122, 43), (35, 50)], BRASS)
    im.line(36, 48, 121, 40, IVORY)
    im.label(39, 16, 'LATE FEES', WOOD)
    im.line(39, 24, 96, 22, BRASS_DARK)
    im.label(40, 29, '1  TIDE', BRASS_DARK)
    im.label(46, 50, '2  LOW WATER', WOOD)
    im.label(48, 60, '3', WOOD)
    # The pencilled fermata tells the whole band to wait for May's breath.
    im.line(71, 65, 75, 60, WOOD)
    im.line(75, 60, 82, 59, WOOD, 2)
    im.line(82, 59, 87, 63, WOOD)
    im.ellipse(79, 64, 2, 2, WOOD)
    # A faded rubber heelprint crosses the edge; the same missing tread repeats.
    for x, y in ((97, 21), (101, 27), (108, 40)):
        im.poly([(x, y), (x + 3, y), (x + 7, y + 3), (x + 5, y + 4),
                 (x, y + 2)], BRASS_DARK)
        im.line(x + 9, y + 2, x + 12, y - 1, BRASS_DARK, 2)
    im.line(111, 34, 113, 32, BRASS)
    im.line(113, 43, 119, 42, BRASS_DARK)
    for x, y in ((46, 10), (48, 9), (52, 11)):
        im.put(x, y, BRASS_DARK)
    return im


def paper_scenes():
    yield 'paper-ferry-stencil', ferry_stencil()
    yield 'paper-bus-transfer', bus_transfer()
    yield 'paper-set-list', set_list()


def thumb_on_stencil():
    # The camera comes level with the edge of the O. The sliver of ferry stripe
    # is visible through the opening all the way to Ren's blue-stained thumb.
    red, stripe, skin_shadow, skin, skin_light = range(28, 33)
    im = Image(BLUE_DARK)
    im.source_colors = {red: (136, 61, 58), stripe: (206, 110, 85),
                        skin_shadow: (122, 75, 66), skin: (184, 129, 103),
                        skin_light: (236, 182, 141)}
    im.poly([(0, 52), (159, 15), (159, 35), (0, 73)], red)
    im.line(0, 53, 159, 16, stripe)
    # At this scale the cardboard curls at both cuts. The two openings leave
    # short bridges at top and bottom, just as in the full stencil.
    card = [(0, 15), (122, 0), (145, 2), (157, 67), (135, 75), (0, 88)]
    im.poly([(x + 2, y + 4) for x, y in card], INK)
    im.poly(card, BRASS, WOOD)
    im.line(2, 16, 111, 2, IVORY)
    openings = [
        [(77, 7), (67, 9), (55, 16), (44, 28), (39, 43), (41, 55), (48, 64),
         (64, 71), (75, 70), (76, 57), (65, 54), (59, 48), (59, 38),
         (63, 29), (69, 23), (78, 20)],
        [(85, 6), (100, 5), (113, 10), (123, 21), (127, 33), (125, 44),
         (118, 55), (105, 64), (86, 69), (82, 57), (93, 54), (103, 46),
         (109, 36), (107, 27), (102, 21), (93, 18), (84, 19)],
    ]
    holes = Image(0)
    for hole in openings:
        holes.poly(hole, 1, 1)
    for y in range(5, 72):
        for x in range(39, 128):
            if holes.pixels[y * 160 + x]:
                edge = 52 - 37 * x // 159
                im.put(x, y, stripe if y == edge else red if edge < y <= edge + 20 else BLUE_DARK)
    for a, b in (((42, 53), (48, 62)), ((49, 63), (66, 69)), ((86, 67), (102, 63)),
                 ((119, 54), (124, 43)), ((56, 18), (66, 11))):
        im.line(*a, *b, BRASS_DARK)
    # The deck painter's ink is uncannily well matched to the old impression.
    for x,y,length in ((64,59,5),(66,61,8),(68,63,7),(71,65,6)):
        im.line(x, y, x + length, y - 1, BLUE)
    im.line(16, 32, 32, 29, BRASS_DARK, 2)
    im.line(16, 35, 29, 33, BRASS_DARK)
    im.poly([(75, 49), (75, 43), (80, 38), (86, 37), (93, 39), (102, 46),
             (114, 51), (128, 55), (143, 62), (159, 65), (159, 87), (116, 87),
             (108, 77), (99, 71), (93, 63), (86, 57), (79, 55)], skin_shadow, INK)
    im.poly([(76, 47), (80, 41), (87, 39), (94, 42), (101, 48), (113, 53),
             (123, 56), (121, 68), (111, 73), (99, 63), (91, 56), (81, 53)], skin)
    im.poly([(77, 47), (80, 42), (86, 40), (91, 42), (94, 46), (89, 50),
             (83, 51)], skin_light, skin_shadow)
    im.line(79, 45, 84, 42, BLUE)
    im.line(79, 48, 83, 49, BLUE_DARK)
    im.line(87, 47, 91, 44, skin)
    im.line(107, 54, 104, 59, skin_shadow)
    im.line(111, 55, 109, 60, skin_shadow)
    im.line(126, 61, 140, 66, skin_light)
    im.poly([(130, 81), (143, 72), (159, 72), (159, 87), (124, 87)], PIPE, INK)
    im.line(132, 81, 143, 75, GREEN)
    im.focal_areas = [(70, 37, 102, 66, 8)]
    return im


def transfer_to_light():
    # The paper lifts from the sill. Two overlapping punches frame the same
    # lit pane. The other punched stops admit the blue of the night sky.
    im = Image(WALL)
    stock, light, printing, orange = range(28, 32)
    im.source_colors = {stock: (184, 169, 119), light: (222, 207, 155),
                        printing: (79, 85, 66), orange: (219, 144, 78)}
    im.rect(0, 4, 160, 52, BLUE_DARK)
    im.poly([(0, 10), (101, 3), (159, 3), (159, 9), (0, 18)], BLUE)
    im.rect(0, 54, 160, 6, PIPE)
    im.rect(15, 3, 4, 82, INK)
    im.line(20, 4, 20, 80, BLUE)
    im.line(67, 62, 67, 87, BRASS_DARK, 3)
    im.ellipse(67, 58, 11, 8, BRASS)
    im.ellipse(67, 58, 8, 6, orange)
    im.ellipse(67, 58, 5, 4, IVORY)
    im.line(67, 53, 67, 63, BRASS)
    outside = bytes(im.pixels)
    ticket = [(3, 22), (137, 7), (143, 10), (141, 15), (147, 17),
              (145, 22), (150, 25), (148, 30), (153, 32), (151, 36), (156, 40),
              (154, 44), (158, 48), (155, 51), (159, 55), (154, 63), (19, 83)]
    im.poly([(x, y + 2) for x, y in ticket], WOOD)
    im.poly(ticket, stock, printing)
    im.line(6, 24, 135, 9, light)
    im.line(19, 80, 153, 60, light)
    im.label(18, 30, 'NIGHT', printing)
    im.label(20, 38, 'TRANSFER', printing)
    im.line(18, 48, 82, 40, printing)
    im.line(20, 50, 80, 43, light)
    im.line(85, 21, 100, 65, printing)
    im.label(95, 24, 'OLD BATHS', printing)
    fox_doodle(im, printing, light)
    # The torn fibers face in opposite directions where the conductor punched twice.
    for x, y, rx, ry in ((38, 64, 4, 5), (50, 62, 4, 5), (64, 59, 5, 6), (71, 56, 5, 6)):
        im.ellipse(x, y, rx + 1, ry + 1, printing)
        cut = Image(0, 2 * rx + 1, 2 * ry + 1)
        cut.ellipse(rx, ry, rx, ry, 1)
        for yy in range(cut.height):
            for xx in range(cut.width):
                if cut.pixels[yy * cut.width + xx]:
                    px, py = x - rx + xx, y - ry + yy
                    im.put(px, py, outside[py * im.width + px])
        im.line(x - 2, y + ry, x, y + ry, light)
    im.focal_areas = [(57, 49, 80, 67, 12)]
    return im


def count_from_case():
    # The paper slips back over the case edge. Three pencilled stems lead
    # into a fermata and the tip of the pencil hovers over the fourth beat.
    im = Image(WALL)
    im.poly([(0, 6), (159, 0), (159, 76), (0, 86)], PIPE)
    im.poly([(0, 11), (159, 3), (159, 69), (0, 80)], WALL)
    im.line(0, 8, 147, 0, GREEN)
    im.line(0, 82, 159, 70, BLUE_DARK, 3)
    im.line(0, 81, 159, 69, GREEN)
    page = [(9, 8), (84, 1), (117, 2), (131, 52), (125, 56),
            (121, 62), (97, 66), (46, 73), (33, 72)]
    im.poly([(x + 2, y + 3) for x, y in page], INK)
    im.poly(page, IVORY, BRASS_DARK)
    im.poly([(16, 23), (123, 16), (125, 23), (19, 30)], BRASS)
    im.line(18, 28, 124, 21, IVORY)
    im.label(27, 14, '2   LOW WATER', WOOD)
    im.label(33, 34, '3', WOOD, 2)
    for x, y in ((49, 46), (58, 44), (67, 42)):
        im.ellipse(x, y, 2, 1, WOOD)
        im.line(x + 2, y, x + 2, y - 8, WOOD)
    im.line(72, 54, 76, 49, WOOD)
    im.line(76, 49, 85, 47, WOOD, 2)
    im.line(85, 47, 91, 51, WOOD)
    im.ellipse(83, 53, 2, 2, WOOD)
    # The drummer's home-made flight case: paint worn from the top, leather
    # beneath it pressed into a little crescent where the pencil taps.
    im.poly([(134, 48), (159, 44), (159, 69), (139, 71)], INK)
    im.line(139, 54, 151, 52, BRASS_DARK, 3)
    im.rect(144, 51, 4, 9, BRASS)
    im.put(146, 52, IVORY)
    for x, y in ((69, 69), (76, 68), (83, 67)):
        im.line(x, y, x + 2, y - 1, BRASS_DARK)
    # The pencil hovers at the next tap. Its separate shadow keeps it above
    # the case and leaves the gap after the third mark conspicuously blank.
    im.poly([(87, 70), (96, 68), (144, 75), (151, 80), (143, 81)], INK)
    im.poly([(83, 64), (94, 62), (147, 65), (154, 69), (148, 74),
             (94, 67)], BRASS_DARK, INK)
    im.line(97, 63, 144, 66, BRASS)
    im.line(97, 65, 147, 70, WOOD)
    im.poly([(84, 64), (95, 62), (95, 66)], BRASS)
    im.line(83, 64, 87, 64, INK)
    im.focal_areas = [(66, 45, 98, 69, 5)]
    return im


def paper_details():
    yield 'paper-ferry-thumb', thumb_on_stencil()
    yield 'paper-transfer-lamplight', transfer_to_light()
    yield 'paper-set-list-count', count_from_case()
