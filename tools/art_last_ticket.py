"""Ticket 83, seen from Ren's side of the hatch the Friday after the year."""

from art_inspection import stroke
from art_primitives import Image

# Printing ink and a loose end of the darn share an oxblood pigment. Skin is
# from Ren's outstretched hand on the work plate. Glass takes the winter sky.
DARK, WOOL, TWILL, NAP, LINING, LINE, MAP, ROUGE, OXBLOOD, STOCK, TEA, FADE, OAK, GRAIN, WAX, AIR, GLINT, SKIN, KNUCKLE, NAIL = range(28, 48)
INKS = (
    "211d27", "28313f", "3f5363", "758c98", "a5b1a7", "516e78", "798e8a",
    "b97869", "7c4749", "eed9ae", "c7ab84", "b58e67", "503a35", "76564a",
    "987461", "58656a", "b3c8c0", "b47357", "744839", "da9a72",
)


def canvas(ground):
    im = Image(ground)
    im.source_colors = {28 + i: tuple(bytes.fromhex(rgb)) for i, rgb in enumerate(INKS)}
    return im


def ticket(im, x, y):
    """One ticket in all three shots. Its thumb crease, punch and torn toe match."""
    def pts(coords):
        return [(x + dx, y + dy) for dx, dy in coords]

    im.poly(pts([(1, 2), (40, 0), (43, 2), (43, 10), (41, 12), (44, 14),
                 (45, 27), (43, 28), (42, 31), (38, 30), (36, 32), (33, 31),
                 (3, 33), (1, 30), (0, 22), (3, 19), (0, 17)]), STOCK, OAK)
    im.line(x + 3, y + 4, x + 40, y + 2, TEA)
    im.line(x + 3, y + 9, x + 40, y + 7, OXBLOOD)
    im.label(x + 9, y + 3, "COAT", OXBLOOD)
    im.line(x + 5, y + 26, x + 39, y + 24, OXBLOOD)
    for dx in (7, 11, 15, 19, 23, 27, 31, 35):
        im.line(x + dx, y + 28 - dx // 23, x + dx + 1, y + 28 - dx // 23, FADE)
    im.ellipse(x + 6, y + 18, 2, 2, OAK)
    im.line(x + 4, y + 20, x + 6, y + 21, TEA)
    # The hand stamper's two numerals print slightly out of register.
    digits = (("01110", "11011", "11011", "01110", "11011", "11011", "01110"),
              ("11110", "00011", "00011", "01110", "00011", "00011", "11110"))
    for i, rows in enumerate(digits):
        for j, row in enumerate(rows):
            for k, bit in enumerate(row):
                if bit == "1":
                    im.rect(x + 12 + 12 * i + k * 2, y + 11 - i + j * 2, 2, 2, OXBLOOD)
    im.line(x + 39, y + 17, x + 41, y + 22, TEA)
    im.line(x + 34, y + 30, x + 38, y + 28, TEA)


def map_lining(im, x, y):
    """The discontinued bus stop printed inside Ren's original blue coat."""
    def p(coords):
        return [(x + dx, y + dy) for dx, dy in coords]

    im.poly(p([(0, 19), (11, 7), (26, 2), (39, 0), (49, 6), (52, 18),
               (46, 34), (22, 42), (10, 39), (2, 32)]), LINING, WOOL)
    stroke(im, p([(3, 24), (12, 21), (18, 12), (31, 12), (43, 5)]), MAP, 2)
    stroke(im, p([(9, 36), (17, 32), (23, 21), (32, 19), (42, 22), (50, 17)]), LINE)
    for dx, dy in ((12, 21), (18, 12), (31, 12), (23, 21), (42, 22)):
        im.ellipse(x + dx, y + dy, 2, 2, LINE)
        im.put(x + dx, y + dy, LINING)
    im.line(x + 28, y + 9, x + 34, y + 15, OXBLOOD)
    im.line(x + 33, y + 9, x + 29, y + 15, OXBLOOD)


def held():
    im = canvas(OAK)
    # Back of the counter catches the two panes of the hatch. An outline in
    # the less-faded wood marks where a single ticket once kept the sun off.
    im.rect(0, 0, 160, 12, DARK)
    im.rect(0, 10, 160, 4, GRAIN)
    im.line(7, 14, 136, 14, WAX)
    im.poly([(96, 17), (155, 15), (148, 48), (82, 52)], GRAIN)
    im.poly([(109, 24), (141, 22), (135, 41), (101, 43)], WAX)
    im.line(117, 17, 105, 28, AIR)
    im.line(123, 16, 112, 26, AIR)
    im.line(132, 46, 148, 45, AIR)
    im.line(32, 33, 58, 29, GRAIN)
    # Blue coat left of the stub. A little opening of the actual map lining.
    im.poly([(0, 28), (10, 26), (24, 31), (37, 38), (43, 44), (53, 51),
             (63, 63), (72, 66), (80, 79), (82, 87), (0, 87)], WOOL, DARK)
    im.poly([(0, 31), (9, 28), (24, 33), (40, 41), (35, 45), (18, 38),
             (2, 36)], TWILL)
    map_lining(im, 2, 41)
    im.poly([(0, 37), (12, 39), (25, 49), (29, 57), (26, 61), (12, 49),
             (0, 48)], TWILL, WOOL)
    im.line(1, 38, 12, 41, NAP)
    im.poly([(0, 81), (18, 78), (32, 71), (42, 65), (46, 56), (51, 52),
             (65, 64), (72, 67), (80, 81), (77, 87), (0, 87)], TWILL, WOOL)
    stroke(im, [(9, 82), (28, 77), (43, 66), (49, 56)], NAP)
    stroke(im, [(16, 85), (30, 79), (42, 71)], WOOL)
    for x, y in ((31, 79), (35, 77), (39, 75), (43, 73)):
        im.line(x, y - 1, x + 3, y + 2, ROUGE)

    # Three curled fingers disappear into the heel of the palm behind the
    # ticket. The lit thumb rests on its lower right perforation.
    im.poly([(79, 61), (83, 52), (89, 47), (95, 44), (100, 45), (104, 40),
             (111, 39), (117, 43), (121, 48), (128, 50), (132, 56),
             (140, 61), (150, 68), (160, 72), (160, 87), (110, 87),
             (103, 79), (94, 76), (86, 70)], SKIN, KNUCKLE)
    im.poly([(91, 65), (100, 61), (110, 59), (112, 54), (106, 49),
             (105, 45), (108, 42), (113, 42), (119, 48), (119, 57),
             (112, 63), (104, 67)], KNUCKLE)
    stroke(im, [(104, 43), (109, 41), (114, 44)], NAIL, 2)
    ticket(im, 62, 28)
    im.poly([(85, 62), (88, 59), (92, 55), (94, 52), (98, 50), (103, 50),
             (107, 52), (110, 57), (115, 62), (124, 66), (126, 72),
             (120, 76), (108, 74), (99, 69), (91, 68)], SKIN, KNUCKLE)
    im.poly([(90, 60), (94, 54), (99, 51), (103, 51), (106, 54), (104, 58),
             (99, 62), (96, 63)], NAIL)
    im.line(92, 62, 96, 63, KNUCKLE)
    stroke(im, [(109, 59), (109, 63), (113, 66)], KNUCKLE)
    stroke(im, [(118, 57), (124, 54), (129, 57)], NAIL)
    stroke(im, [(115, 51), (119, 50), (123, 51), (124, 53)], KNUCKLE)
    stroke(im, [(116, 65), (119, 68), (124, 69)], NAIL)
    # Ren's work shirt is the same green as in the daytime matinee.
    im.poly([(120, 86), (126, 78), (130, 70), (134, 59), (145, 59),
             (160, 67), (160, 88)], LINE, WOOL)
    im.poly([(124, 87), (129, 80), (136, 62), (141, 61), (145, 63),
             (137, 78), (132, 87)], MAP)
    im.line(136, 65, 130, 80, LINING)
    im.hardware_palettes = [(KNUCKLE, SKIN, NAIL, OAK),
                            (OAK, GRAIN, AIR, LINING)]
    im.focal_areas = [(60, 26, 108, 64, 4), (87, 49, 111, 68, 3)]
    return im


def pocket():
    im = canvas(WOOL)
    # Tight against Ren's chest: bus-map satin in the centre, wool at the
    # outside edges. The paper's bottom actually disappears into the pocket.
    im.poly([(0, 0), (54, 0), (44, 8), (26, 17), (12, 33), (0, 40)], TWILL)
    stroke(im, [(0, 43), (11, 36), (26, 20), (46, 9)], NAP)
    im.poly([(19, 62), (27, 44), (42, 28), (57, 21), (63, 12),
             (89, 4), (121, 3), (147, 11), (160, 24), (160, 60),
             (122, 72), (75, 82)], MAP, DARK)
    im.poly([(37, 48), (55, 29), (75, 19), (79, 12), (118, 6),
             (137, 12), (134, 26), (101, 53), (51, 66)], LINING)
    map_lining(im, 41, 22)
    stroke(im, [(100, 23), (114, 20), (125, 11), (133, 12)], LINE)
    im.ellipse(115, 20, 2, 2, LINE)
    im.put(115, 20, LINING)
    im.poly([(108, 0), (153, 0), (159, 5), (145, 9), (134, 15), (121, 14),
             (130, 6)], TWILL)
    stroke(im, [(128, 11), (140, 8), (152, 3)], NAP)
    im.poly([(10, 85), (26, 65), (44, 60), (71, 55), (111, 44),
             (141, 29), (160, 28), (156, 40), (129, 53), (72, 71)], DARK)
    ticket(im, 73, 20)
    # Dense blue pocket welt, pulled slightly off-grain at its repaired end.
    im.poly([(0, 82), (18, 70), (38, 64), (62, 59), (76, 54), (95, 51),
             (114, 44), (135, 37), (151, 29), (160, 28), (160, 88), (0, 88)], TWILL, WOOL)
    stroke(im, [(0, 83), (19, 71), (40, 65), (63, 60), (78, 55), (97, 52),
                (119, 44), (136, 38), (152, 30), (159, 29)], NAP, 2)
    stroke(im, [(3, 85), (24, 75), (40, 71), (62, 66), (79, 61),
                (98, 58), (119, 50), (138, 43), (156, 34)], WOOL)
    im.poly([(58, 69), (77, 64), (84, 66), (87, 71), (76, 76),
             (62, 79), (53, 76)], WOOL)
    for x, y in ((57, 73), (62, 72), (67, 70), (72, 69), (77, 67)):
        im.line(x, y, x + 5, y + 5, ROUGE, 2)
        im.line(x + 1, y + 6, x + 4, y - 1, NAP)
    stroke(im, [(80, 69), (86, 65), (88, 66), (87, 68)], ROUGE)
    im.poly([(97, 87), (117, 74), (128, 63), (150, 50), (160, 49),
             (137, 62), (128, 74), (112, 87)], WOOL)
    im.focal_areas = [(71, 18, 121, 55, 4), (53, 60, 89, 79, 3)]
    return im


def glass():
    im = canvas(GRAIN)
    # Window and empty rail reflected in the cold pane. The hanging hook
    # and the lower screw fix the scale even with Ren's hand out of frame.
    im.rect(0, 0, 160, 12, OAK)
    im.rect(0, 9, 160, 2, DARK)
    im.poly([(11, 15), (146, 9), (149, 12), (128, 67), (0, 73), (0, 43)], AIR, OAK)
    im.poly([(12, 17), (141, 11), (125, 63), (0, 70), (0, 44)], WAX)
    im.poly([(19, 18), (65, 16), (55, 33), (48, 45), (0, 48)], GRAIN)
    im.poly([(69, 16), (115, 13), (105, 29), (61, 32)], GRAIN)
    im.poly([(20, 19), (60, 17), (55, 26), (16, 29)], AIR)
    im.poly([(70, 17), (104, 15), (100, 23), (66, 25)], AIR)
    stroke(im, [(18, 24), (52, 22)], MAP)
    stroke(im, [(34, 24), (38, 24), (38, 31), (29, 37),
                (47, 36), (38, 31)], LINING)
    # Quiet outline of a square of less faded timber. The stub is at rest
    # inside this shape; the old pencil mark almost touches its punch.
    im.poly([(58, 25), (111, 22), (117, 57), (62, 62)], TEA, GRAIN)
    ticket(im, 64, 25)
    # A small, continuous reflection runs from the wood across the bottom
    # right corner of the paper: proof it lies *beneath* the cover glass.
    stroke(im, [(88, 61), (96, 56), (110, 47), (116, 43)], LINING)
    im.line(97, 56, 110, 48, GLINT)
    im.line(118, 41, 127, 35, LINING)
    im.line(119, 47, 126, 42, LINING)
    # Ground edge of the pane catches a hairline of sky above its shadow.
    stroke(im, [(0, 72), (37, 70), (78, 69), (127, 66), (146, 13)], DARK, 2)
    stroke(im, [(0, 70), (37, 68), (78, 67), (126, 64), (144, 14)], LINING)
    im.line(4, 70, 33, 68, GLINT)
    im.line(89, 66, 115, 65, GLINT)
    stroke(im, [(15, 58), (24, 56), (31, 56)], GRAIN)
    im.line(14, 60, 20, 59, LINING)
    im.rect(0, 78, 160, 10, OAK)
    im.line(4, 79, 130, 76, WAX)
    im.line(31, 84, 96, 82, GRAIN)
    im.ellipse(141, 73, 4, 3, DARK)
    im.ellipse(141, 72, 3, 2, FADE)
    im.line(139, 73, 143, 71, OAK)
    im.hardware_palettes = [(GRAIN, WAX, AIR, LINING), (GRAIN, AIR, MAP, LINING),
                            (TEA, STOCK, OXBLOOD, GLINT)]
    im.focal_areas = [(60, 22, 115, 61, 4), (86, 46, 117, 61, 2)]
    return im


def last_ticket_scenes():
    yield "year-ticket-held", held()
    yield "year-ticket-pocket", pocket()
    yield "year-ticket-glass", glass()
