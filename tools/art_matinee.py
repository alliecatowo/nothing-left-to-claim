"""The final song in Vesper's old baths, from above and below the stairs."""

from art_people_workers import cleaner
from art_portraits import portrait_inks
from art_primitives import (
    BLUE, BLUE_DARK, BRASS, BRASS_DARK, BRUISE, CLOTH, GLASS, GREEN, INK,
    IVORY, MIST, NAVY, PEARL, PIPE, ROSE, SKIN, TUBE, VIOLET,
    WALL, WOOD, Image,
)


def ren_back(im, x, y, close=False):
    """Ren's turned head, rust neckerchief and rolled green work shirt."""
    scale = 2 if close else 1

    def cut(points, color, edge=None):
        im.poly([(x + dx * scale, y + dy * scale) for dx, dy in points], color, edge)

    cut([(-8, 12), (-4, 8), (2, 7), (7, 10), (9, 15), (6, 25),
         (7, 28), (-6, 29), (-9, 22)], PIPE, INK)
    cut([(-8, 13), (-5, 10), (0, 10), (-3, 13), (-5, 22), (-8, 23)], GREEN)
    cut([(-5, 24), (2, 26), (6, 24), (6, 27), (-5, 28)], NAVY)
    inks = portrait_inks(im, {
        "hair": (45, 34, 45), "wave": (84, 62, 73), "edge": (146, 108, 100),
        "shadow": (111, 75, 67), "skin": (179, 125, 98), "light": (229, 176, 140),
        "scarf": (149, 67, 58), "hem": (213, 130, 91),
    })
    cut([(-9, 12), (-5, 8), (2, 7), (6, 10), (3, 13), (-2, 14),
         (-5, 20), (-5, 14), (-8, 16)], inks["scarf"], WOOD)
    cut([(-5, 10), (0, 11), (4, 9), (2, 12), (-3, 13)], inks["hem"])

    # A profile at the desk, with the far cheek hidden. The cropped nape
    # meets the kerchief, while the fringe, ear and cheek catch the window.
    head = Image(255, 32, 30)
    head.poly([(4, 15), (6, 7), (15, 3), (22, 5), (25, 10), (26, 14),
               (30, 17), (30, 18), (27, 19), (27, 22), (25, 24), (21, 25),
               (19, 29), (13, 29), (9, 26), (8, 21)], inks["shadow"], INK)
    head.poly([(14, 8), (20, 7), (24, 10), (25, 15), (29, 17),
               (26, 19), (26, 21), (23, 23), (19, 23), (15, 20)], inks["skin"])
    head.poly([(19, 10), (23, 9), (25, 12), (24, 14), (22, 14),
               (20, 13)], inks["light"])
    head.line(22, 13, 25, 13, inks["shadow"])
    head.line(23, 15, 25, 15, INK)
    head.line(26, 16, 28, 17, inks["light"])
    head.line(25, 20, 27, 20, inks["shadow"])
    head.line(22, 22, 25, 22, inks["light"])
    head.line(17, 24, 20, 25, inks["skin"])
    head.poly([(0, 12), (2, 7), (5, 6), (4, 4), (10, 3), (13, 0),
               (19, 1), (23, 4), (25, 4), (25, 7), (22, 10), (20, 10),
               (21, 7), (17, 9), (16, 14), (12, 17), (11, 21), (9, 23),
               (6, 22), (6, 24), (3, 21), (3, 18), (1, 19)], inks["hair"], INK)
    head.poly([(2, 12), (6, 6), (11, 4), (14, 2), (18, 3),
               (13, 4), (10, 7), (6, 8)], inks["wave"])
    head.poly([(6, 14), (9, 9), (14, 6), (18, 4), (21, 5),
               (17, 6), (14, 9), (10, 10)], inks["wave"])
    head.line(12, 4, 15, 2, inks["edge"])
    head.line(3, 16, 5, 12, inks["wave"])
    head.poly([(11, 15), (13, 13), (16, 14), (16, 17),
               (13, 20), (11, 19)], inks["skin"], inks["shadow"])
    head.line(12, 15, 15, 14, inks["light"])
    head.line(14, 16, 13, 17, inks["shadow"])
    head.put(12, 19, inks["light"])
    # The dance-floor profile is optically reduced by half at native size.
    size = 1 if close else 2
    left, top = x - 8 * scale, y - 6 * scale
    for dy in range(head.height // size):
        for dx in range(head.width // size):
            pigment = head.pixels[(dy * size + size // 2) * head.width + dx * size + size // 2]
            if pigment != 255:
                im.put(left + dx, top + dy, pigment)
    im.focal_areas = getattr(im, "focal_areas", []) + [
        (left, top, left + 30 // size, top + 28 // size, 9),
        (left + 12 // size, top + 11 // size, left + 28 // size, top + 23 // size, 15),
    ]


def high_windows(im):
    # The sun is still low enough to sit in the lowest row of panes.
    im.rect(0, 0, 160, 34, PIPE)
    # Narrow voussoirs crown the old pool windows. The glass on the
    # east wall is peach at eye level and biscuit-pale near the sill.
    for x in (4, 36, 68, 100, 132):
        im.ellipse(x + 12, 15, 13, 13, NAVY)
        im.rect(x - 1, 15, 27, 15, NAVY)
        im.ellipse(x + 12, 15, 10, 10, CLOTH)
        im.rect(x + 2, 15, 21, 12, IVORY)
        im.line(x + 4, 13, x + 20, 13, ROSE, 2)
        im.line(x + 12, 6, x + 12, 26, PIPE, 2)
        im.line(x + 3, 15, x + 21, 15, PIPE)
        im.line(x + 5, 10, x + 10, 14, PIPE)
        im.line(x + 19, 10, x + 14, 14, PIPE)
        im.line(x - 1, 29, x + 25, 29, GREEN)
    im.rect(0, 0, 160, 2, NAVY)
    im.rect(0, 32, 160, 3, GREEN)


def band(im):
    # The drummer, a brass cymbal, and the singer at a bent microphone.
    im.rect(2, 29, 56, 22, WALL)
    im.rect(4, 31, 7, 14, INK)
    im.ellipse(7, 40, 2, 3, VIOLET)
    im.line(5, 33, 8, 33, MIST)
    im.ellipse(20, 31, 3, 4, WOOD)
    im.rect(17, 27, 6, 3, VIOLET)
    im.poly([(17, 35), (22, 34), (26, 39), (24, 44), (14, 44)], BLUE_DARK)
    im.line(25, 37, 31, 31, IVORY)
    im.line(16, 38, 9, 33, BRASS)
    im.ellipse(15, 45, 6, 5, BRASS_DARK)
    im.ellipse(15, 45, 4, 3, IVORY)
    im.line(13, 46, 14, 47, BRASS)
    im.ellipse(23, 40, 4, 2, BLUE)
    im.line(20, 39, 25, 39, GLASS)
    im.ellipse(26, 43, 4, 3, BLUE)
    im.line(30, 32, 30, 48, GREEN)
    im.ellipse(30, 32, 6, 1, BRASS)
    im.ellipse(43, 25, 3, 4, SKIN)
    im.line(41, 22, 45, 22, NAVY, 2)
    im.poly([(40, 29), (44, 29), (47, 35), (46, 40),
             (39, 40), (38, 35)], BLUE_DARK)
    im.line(40, 40, 38, 48, INK, 3)
    im.line(45, 40, 47, 48, INK, 3)
    im.line(45, 32, 48, 29, SKIN, 2)
    im.line(51, 28, 51, 47, GREEN)
    im.line(48, 47, 54, 47, BRASS)
    im.line(48, 27, 52, 28, GLASS)
    im.rect(0, 49, 61, 4, WOOD)
    im.line(0, 49, 60, 49, BRASS)
    im.line(51, 48, 54, 50, INK)
    im.line(54, 50, 60, 51, INK)


def floor():
    im = Image(BRASS_DARK)
    high_windows(im)
    im.rect(0, 35, 160, 11, BLUE_DARK)
    im.line(0, 43, 159, 43, TUBE)
    im.rect(0, 46, 160, 42, WOOD)
    im.poly([(74, 46), (120, 46), (98, 87), (19, 87)], BRASS_DARK)
    im.poly([(111, 46), (129, 46), (120, 79), (85, 79)], BRASS)
    im.poly([(42, 53), (54, 53), (28, 82), (8, 82)], BRASS_DARK)
    for left, right, y in [(3, 39, 60), (120, 151, 61), (15, 42, 75),
                           (104, 132, 79), (35, 55, 85), (104, 123, 56)]:
        im.line(left, y, right, y, BRASS)
    im.line(8, 87, 29, 72, WOOD)
    im.line(89, 82, 116, 51, WOOD)
    im.line(20, 82, 98, 82, WOOD)
    # The old floor is sprung parquet. Small broken glints, all in the
    # same diagonal as the windows, land to either side of the dancers.
    for x, y in ((4, 56), (20, 59), (15, 75), (128, 66), (138, 61),
                 (119, 83), (143, 78)):
        im.line(x, y, x + 5, y - 1, BRASS_DARK)
    im.line(106, 83, 117, 72, BRASS)
    im.line(13, 83, 27, 69, BRASS)
    band(im)
    # Two night-shift workers clapping at the wall.
    for x, hair, shirt in [(134, VIOLET, BLUE), (149, INK, GREEN)]:
        im.ellipse(x, 32, 4, 5, NAVY)
        im.ellipse(x, 32, 3, 4, SKIN)
        im.rect(x - 3, 28, 6, 3, hair)
        im.line(x - 3, 32, x - 3, 34, PEARL)
        im.put(x - 1, 32, INK)
        im.poly([(x - 4, 36), (x + 3, 36), (x + 5, 43), (x + 3, 51),
                 (x - 4, 51), (x - 6, 45)], shirt)
        im.line(x - 4, 37, x - 2, 36, GLASS)
        im.line(x + 2, 46, x, 47, BLUE_DARK)
        im.line(x - 4, 40, x - 9, 35, SKIN, 2)
        im.line(x - 2, 43, x - 8, 37, SKIN, 2)
        im.line(x - 3, 51, x - 4, 58, NAVY, 3)
        im.line(x + 2, 51, x + 4, 58, NAVY, 3)
    im.ellipse(84, 76, 32, 3, BRASS_DARK)
    # Ella's skipped step. Her scarf swings away from her shoulder.
    im.poly([(91, 48), (99, 50), (101, 61), (112, 66), (111, 69),
             (97, 64), (94, 57), (88, 66), (85, 73), (81, 72), (83, 64)], WOOD, INK)
    im.poly([(83, 70), (86, 72), (86, 75), (77, 75), (77, 73)], NAVY)
    im.poly([(111, 64), (115, 65), (115, 69), (111, 70), (109, 69)], NAVY)
    im.poly([(87, 33), (95, 31), (101, 36), (98, 44), (99, 48),
             (105, 55), (97, 58), (85, 54), (87, 43)], CLOTH, INK)
    im.poly([(91, 33), (96, 32), (99, 36), (94, 39), (89, 40)], ROSE)
    im.ellipse(93, 27, 5, 7, SKIN)
    im.poly([(87, 27), (88, 21), (93, 19), (99, 21), (100, 26),
             (99, 29), (103, 32), (99, 33), (95, 29), (95, 24),
             (90, 25), (88, 28)], WOOD)
    im.line(91, 22, 96, 21, BRASS)
    im.line(89, 24, 91, 23, PEARL)
    im.put(89, 27, INK)
    im.line(88, 29, 90, 30, WOOD)
    im.line(88, 35, 84, 38, CLOTH, 4)
    im.line(84, 39, 78, 34, SKIN, 3)
    im.line(99, 36, 106, 39, ROSE, 3)
    im.line(106, 39, 112, 32, SKIN, 3)
    im.line(112, 32, 114, 30, PEARL)
    im.poly([(94, 33), (101, 34), (109, 31), (116, 32), (122, 29),
             (119, 34), (110, 35), (102, 38)], BRUISE)
    # Ren's knee is turned toward Ella, with the other heel coming off the floor.
    im.poly([(57, 58), (69, 56), (70, 63), (62, 72), (63, 78), (58, 79),
             (56, 70), (61, 62), (54, 65), (50, 71), (45, 69), (49, 60)], NAVY)
    im.poly([(45, 67), (51, 70), (49, 73), (43, 71), (41, 68)], BLUE_DARK)
    im.poly([(57, 77), (62, 76), (67, 78), (67, 80), (57, 81)], NAVY)
    ren_back(im, 63, 31)
    im.line(56, 44, 50, 47, GREEN, 4)
    im.line(51, 47, 48, 44, TUBE, 3)
    im.line(48, 44, 44, 38, SKIN, 3)
    im.line(69, 44, 74, 41, GREEN, 4)
    im.line(74, 41, 78, 36, SKIN, 3)
    im.rect(76, 33, 4, 4, PEARL)
    im.ellipse(58, 56, 2, 2, BRASS)
    im.put(58, 56, PIPE)
    im.line(58, 58, 57, 61, IVORY)
    return im


def desk():
    im = Image(PIPE)
    # Reverse view from the hooks. Dawn comes down the two flights of stairs.
    im.rect(4, 3, 150, 51, INK)
    im.rect(8, 7, 97, 42, BLUE_DARK)
    im.rect(10, 9, 91, 19, BLUE)
    im.rect(13, 10, 86, 11, SKIN)
    im.rect(13, 18, 86, 4, IVORY)
    for x in (18, 42, 66, 90):
        im.rect(x, 8, 3, 17, PIPE)
    im.line(10, 15, 100, 15, PIPE, 2)
    for y, right in [(29, 90), (33, 85), (37, 79), (41, 73), (45, 67)]:
        im.line(12, y, right, y, GREEN, 2)
    im.line(64, 47, 94, 26, NAVY, 3)
    im.line(91, 27, 94, 26, GREEN)
    im.rect(108, 7, 42, 42, WALL)
    for x in (115, 129, 143):
        im.line(x, 11, x, 24, VIOLET)
        im.line(x - 5, 24, x, 20, MIST)
        im.line(x, 20, x + 5, 24, MIST)
    im.rect(4, 50, 152, 7, GREEN)
    # Condensation is wiped in one broad pass, with beads still in the frame.
    im.line(14, 11, 22, 10, IVORY)
    im.line(25, 10, 33, 9, IVORY)
    for x, y in ((15, 17), (28, 12), (34, 16), (73, 11), (85, 15)):
        im.put(x, y, GLASS)
    im.line(8, 51, 34, 51, TUBE)
    # Ren is nearer the viewer; the cleaner has stepped around to the staff side.
    layer = Image(255)
    cleaner(layer, 48, 2)
    im.source_colors = dict(getattr(layer, "source_colors", {}))
    for cy in range(13, 63):
        for cx in range(14, 80):
            c = layer.pixels[cy * 160 + cx]
            if c != 255:
                im.put(113 - (cx - 48), cy - 3, c)
    # Preserve the staffer's crow's feet and the eye behind the glasses when
    # the layered scene is fitted to seven hardware palettes.
    im.focal_areas = [(161 - right, top - 3, 161 - left, bottom - 3, weight)
                      for left, top, right, bottom, weight in layer.focal_areas]
    ren_back(im, 56, 24, close=True)
    im.poly([(44, 46), (49, 45), (54, 51), (56, 58), (53, 64),
             (45, 66), (38, 62), (37, 55)], GREEN, NAVY)
    # A straight fell seam from the yoke runs down the bent near sleeve.
    im.line(40, 54, 44, 50, TUBE)
    im.line(39, 58, 39, 61, PIPE)
    im.line(47, 61, 53, 58, PIPE)
    im.poly([(52, 56), (57, 56), (58, 62), (51, 65), (48, 64)], TUBE, PIPE)
    # The open book sits between both people. The pen crosses the gutter.
    im.poly([(0, 75), (49, 66), (157, 54), (160, 85), (13, 88), (0, 86)], WOOD, INK)
    im.line(1, 76, 156, 56, BRASS)
    # A cup has already been lifted once, leaving a broken tea ring.
    im.ellipse(126, 78, 9, 3, BRASS_DARK)
    im.ellipse(126, 77, 8, 2, WOOD)
    im.line(120, 78, 124, 79, SKIN)
    im.put(134, 77, SKIN)

    im.poly([(60, 69), (80, 62), (99, 61), (111, 72),
             (89, 79), (67, 81)], INK)
    im.poly([(60, 68), (81, 62), (89, 76), (67, 78)], IVORY)
    im.poly([(81, 62), (99, 60), (109, 70), (89, 76)], TUBE)
    for dx, dy in [(0, 0), (2, 3), (4, 6)]:
        im.line(65 + dx, 68 + dy, 77 + dx, 65 + dy, BRASS)
        im.line(88 + dx, 64 + dy, 98 + dx, 62 + dy, GREEN)
    im.poly([(51, 63), (55, 57), (59, 58), (63, 62), (70, 65),
             (74, 68), (70, 70), (62, 67), (59, 66)], SKIN, WOOD)
    im.line(64, 64, 71, 67, PEARL)
    im.poly([(108, 48), (116, 50), (113, 56), (104, 61),
             (96, 61), (96, 56)], BLUE, NAVY)
    im.poly([(98, 55), (100, 59), (96, 62), (88, 64),
             (84, 62), (87, 58), (92, 57)], SKIN, WOOD)
    im.line(87, 61, 94, 58, PEARL)
    im.line(77, 67, 93, 59, NAVY, 2)
    im.put(77, 67, GLASS)
    # Two chipped staff mugs, well away from the ledger.
    for x, y, mid, light in [(128, 64, GREEN, TUBE), (144, 60, BLUE, GLASS)]:
        im.ellipse(x + 5, y + 4, 3, 3, mid)
        im.ellipse(x + 5, y + 4, 1, 1, WOOD)
        im.rect(x - 4, y, 8, 9, mid)
        im.ellipse(x, y, 4, 2, light)
        im.line(x - 2, y, x + 2, y, WOOD)
        im.line(x - 3, y + 2, x - 3, y + 6, light)
    return im
