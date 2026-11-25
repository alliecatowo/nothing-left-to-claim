"""Five things found in coat pockets, painted at the cartridge's native resolution."""

from art_inspection import counter, stage, stroke
from art_primitives import (
    INK, WALL, VIOLET, BRUISE, CLOTH, ROSE, PIPE, GREEN, TUBE, BLUE_DARK,
    BLUE, GLASS, WOOD, BRASS_DARK, BRASS, IVORY, PINK_LOW, PINK, PINK_LIGHT,
)


def electrician_lining(im):
    # Turned-out jacket. The stranded reflector yarn and facing are also in
    # the walking portrait. Leave a quiet area behind the printed paper.
    im.poly([(0, 18), (20, 16), (42, 20), (57, 17), (71, 24), (87, 19),
             (105, 24), (136, 23), (159, 32), (159, 79), (101, 85),
             (54, 82), (0, 87)], PIPE, INK)
    im.poly([(0, 23), (17, 17), (42, 22), (55, 19), (32, 30), (10, 32)], GREEN)
    im.poly([(0, 48), (25, 37), (35, 38), (13, 47), (0, 61)], BLUE_DARK)
    im.poly([(118, 73), (159, 51), (159, 66), (134, 73), (116, 81)], BLUE_DARK)
    stroke(im, [(2, 79), (26, 70), (42, 68)], BLUE_DARK)
    stroke(im, [(2, 81), (26, 72), (42, 70)], GREEN)
    for x, y in ((6, 79), (13, 76), (20, 74), (28, 72)):
        im.line(x, y, x + 2, y - 1, TUBE)
    im.poly([(130, 79), (138, 74), (155, 68), (159, 69), (156, 72),
             (137, 79)], GREEN)
    im.line(138, 76, 155, 70, TUBE)


def lighthouse():
    im = stage(WALL, {WALL: "322d39", PIPE: "485461", GREEN: "748882",
                      PINK_LOW: "71383d", PINK: "ac4948", PINK_LIGHT: "dc8273",
                      BRASS: "af9680", IVORY: "ecd9b7"})
    electrician_lining(im)
    # The rota has been folded into the pocket three times. One shift is
    # circled in pencil; another still has the wet blue tick by it.
    im.poly([(78, 14), (126, 9), (132, 24), (138, 58), (103, 66), (86, 60)],
            IVORY, WOOD)
    im.poly([(84, 20), (111, 17), (115, 54), (91, 59)], BRASS)
    stroke(im, [(111, 14), (117, 36), (120, 59)], TUBE)
    im.label(102, 21, "ROTA", WOOD)
    for y in (32, 40, 48):
        im.line(100, y, 129, y - 3, BRASS_DARK)
    im.line(119, 29, 123, 51, BRASS_DARK)
    im.ellipse(114, 42, 5, 3, WOOD)
    im.ellipse(114, 42, 4, 2, IVORY)
    im.line(112, 43, 115, 40, BRASS_DARK)
    stroke(im, [(125, 34), (127, 36), (131, 31)], BLUE_DARK)
    # An unopened soft pack. A folded foil top is wholly under the paper seal.
    im.poly([(33, 21), (41, 15), (90, 10), (96, 14), (103, 67),
             (96, 73), (45, 78), (37, 72)], PINK_LOW, INK)
    im.poly([(34, 22), (86, 17), (95, 71), (46, 76), (40, 71)], PINK)
    im.poly([(86, 17), (95, 14), (102, 66), (96, 71)], PINK_LOW)
    im.poly([(35, 20), (42, 15), (88, 11), (94, 14), (87, 18), (41, 23)],
            IVORY, BRASS_DARK)
    stroke(im, [(38, 20), (54, 19), (47, 16)], BRASS)
    stroke(im, [(76, 13), (83, 16), (91, 14)], BRASS)
    im.poly([(58, 14), (67, 13), (70, 18), (70, 25), (61, 26)], BLUE_DARK)
    im.line(61, 16, 66, 15, GLASS)
    im.line(63, 22, 68, 21, BLUE)
    # A squat paper label carries a lighthouse at night: sea, tower, and a
    # beam cut out of the ink. The horizontal band buckles at its left corner.
    im.ellipse(65, 39, 14, 10, PINK_LOW)
    im.poly([(52, 33), (61, 36), (61, 37), (52, 39)], PINK_LIGHT)
    im.poly([(66, 38), (69, 38), (71, 45), (64, 45)], IVORY)
    im.line(65, 42, 69, 41, PINK)
    im.rect(64, 34, 6, 4, IVORY)
    im.rect(66, 35, 2, 2, PINK_LOW)
    im.line(63, 34, 70, 34, PINK_LIGHT)
    im.poly([(63, 33), (66, 30), (68, 30), (71, 33)], IVORY)
    im.line(61, 46, 72, 45, IVORY)
    im.line(55, 46, 59, 46, PINK_LIGHT)
    im.poly([(40, 51), (90, 47), (92, 58), (43, 63), (40, 61)], IVORY)
    im.label(46, 52, "LIGHTHOUSE", PINK_LOW)
    stroke(im, [(43, 67), (48, 70), (69, 68)], PINK_LIGHT)
    stroke(im, [(86, 63), (90, 65), (93, 70)], PINK_LOW)
    im.line(97, 51, 99, 65, PINK_LIGHT)
    # The side gusset presses into two smaller folds. Its lower tip is crushed.
    stroke(im, [(92, 20), (90, 29), (93, 37)], PINK)
    stroke(im, [(100, 58), (97, 64), (98, 68), (94, 71)], PINK)
    im.line(44, 73, 50, 74, PINK_LIGHT)
    im.focal_areas = [(39, 29, 94, 62, 5), (99, 19, 135, 49, 2)]
    return counter(im)


def pilgrim():
    im = stage(WALL, {WALL: "363039", PIPE: "495360", GREEN: "758781",
                      BLUE_DARK: "303f56", BLUE: "66778a", GLASS: "b1bfc0",
                      IVORY: "eddbb8", BRASS: "c39a6d", PINK: "b3544d"})
    electrician_lining(im)
    # Stiff lid, folded back on its scored hinge. The lining is the dull
    # brown of boxboard; no cigarettes share the space behind the two tickets.
    im.poly([(30, 32), (30, 15), (34, 11), (94, 6), (103, 12),
             (104, 39), (92, 45), (39, 46)], BLUE_DARK, INK)
    im.poly([(35, 15), (93, 10), (99, 13), (99, 34), (40, 39)], BRASS_DARK)
    im.line(36, 15, 92, 10, GLASS)
    im.line(40, 35, 96, 29, BRASS)
    # Mouth and foil shoulders of a hinged pack. A wide interior stays
    # visible down the left side of the two tickets.
    im.poly([(32, 38), (43, 32), (109, 27), (123, 36), (122, 65),
             (108, 76), (44, 80)], BLUE_DARK, INK)
    im.poly([(36, 38), (44, 33), (108, 29), (119, 35), (108, 45),
             (44, 48)], GLASS, INK)
    im.poly([(40, 39), (48, 35), (109, 32), (115, 35), (106, 42),
             (47, 45)], INK)
    # Unmatched tickets have different coloured stock; both are clipped at
    # the same pier. The second stays slipped inside the first.
    im.poly([(60, 41), (55, 18), (57, 16), (95, 10), (97, 13),
             (95, 15), (98, 17), (97, 19), (102, 38)], BRASS, WOOD)
    im.label(60, 18, "FERRY", WOOD)
    im.line(61, 26, 93, 21, BRASS_DARK)
    im.ellipse(91, 17, 2, 2, WOOD)
    im.poly([(52, 49), (47, 28), (50, 25), (87, 20), (89, 23),
             (87, 25), (91, 27), (90, 30), (94, 43)], TUBE, PIPE)
    im.label(54, 29, "FERRY", BLUE_DARK)
    im.line(53, 37, 84, 32, GREEN)
    im.ellipse(83, 27, 2, 2, INK)
    # One cigarette, unlit. The red L on the white stock is from the
    # former soft pack, separate from the plain navy printing on this box.
    im.poly([(96, 43), (102, 12), (106, 8), (112, 9), (114, 12),
             (108, 43)], IVORY, WOOD)
    im.poly([(103, 14), (106, 10), (112, 10), (113, 12), (110, 17)], BRASS)
    im.line(105, 20, 103, 30, PINK, 2)
    im.line(103, 30, 108, 30, PINK, 2)
    im.line(110, 33, 108, 39, BRASS)
    im.poly([(36, 39), (46, 42), (54, 41), (58, 46), (97, 42), (100, 36),
             (119, 33), (119, 65), (108, 74), (45, 78)], BLUE_DARK, INK)
    im.poly([(105, 40), (120, 34), (120, 64), (109, 72)], PIPE)
    im.line(108, 44, 110, 67, BLUE)
    im.line(45, 73, 99, 68, BLUE)
    im.label(49, 54, "PILGRIM", IVORY, 2)
    im.line(49, 68, 103, 63, GLASS)
    im.focal_areas = [(46, 15, 95, 40, 5), (100, 18, 110, 32, 12),
                      (46, 50, 107, 66, 4)]
    return counter(im)


def mint_tin():
    im = stage(BRUISE, {BRUISE: "48363d", PIPE: "405e58", GREEN: "79978a",
                         TUBE: "bdc7a3", BRASS_DARK: "796149", BRASS: "b2956f",
                         IVORY: "e7d7b9", GLASS: "b5c4bf"})
    # The wool below the tin is the edge of Min's coat. It catches at the
    # patched elbow but does not continue across the little metal box.
    im.poly([(0, 37), (33, 25), (57, 28), (82, 23), (119, 23), (159, 32),
             (159, 70), (119, 77), (47, 86), (0, 75)], VIOLET, INK)
    im.poly([(0, 40), (25, 33), (49, 34), (33, 41), (9, 42)], CLOTH)
    stroke(im, [(0, 68), (15, 72), (35, 74)], BRUISE, 2)
    for x,y in ((4,68),(9,70),(14,71),(20,73)):
        im.line(x,y,x+2,y-1,CLOTH)
    # Enamel lid knocked inward on the left lip. The raised border, hinge
    # barrels and a spot of exposed steel give it its old biscuit-tin finish.
    im.poly([(21, 38), (16, 33), (19, 31), (17, 28), (17, 18), (23, 14),
             (86, 7), (94, 9), (102, 25), (100, 30), (39, 42)], PIPE, INK)
    im.poly([(21, 30), (21, 20), (26, 16), (86, 10), (91, 12), (97, 25),
             (92, 28), (37, 36), (29, 36), (25, 32)], GREEN)
    stroke(im, [(20, 29), (22, 31), (21, 33), (27, 35), (33, 36)], GLASS)
    stroke(im, [(26, 18), (50, 16), (85, 11)], TUBE)
    im.label(49, 19, "MINTS", IVORY)
    im.poly([(34, 27), (30, 25), (29, 21), (35, 22), (39, 26), (39, 23),
             (42, 19), (46, 18), (45, 22), (42, 25), (38, 28)], PIPE)
    im.line(32, 23, 41, 29, TUBE)
    # A folded grocery list keeps the joint from knocking against the tin;
    # neither end is burnt. The handwriting stays well clear of the rolled paper.
    im.poly([(28, 43), (35, 38), (118, 28), (127, 33), (139, 58), (138, 64),
             (130, 68), (52, 77), (42, 74)], PIPE, INK)
    im.poly([(31, 44), (36, 40), (119, 31), (124, 34), (135, 57),
             (132, 62), (51, 72), (44, 71)], TUBE, PIPE)
    im.poly([(37, 45), (40, 42), (116, 34), (121, 36), (130, 57),
             (126, 59), (51, 68), (46, 66)], PIPE)
    im.poly([(77, 38), (116, 32), (123, 47), (121, 49), (124, 51),
             (102, 56), (84, 56)], IVORY, BRASS_DARK)
    im.label(86, 37, "MILK", WOOD)
    im.label(93, 45, "SOAP", WOOD)
    im.line(112, 34, 117, 44, BRASS)
    # Slightly uneven sides, short twisted end and a translucent overlap
    # distinguish the rolled paper from the Electrician's factory cigarette.
    im.poly([(45, 57), (48, 51), (55, 50), (64, 50), (77, 51),
             (87, 53), (97, 55), (102, 55), (108, 53), (106, 56),
             (110, 58), (102, 59), (96, 58), (84, 59), (66, 58),
             (54, 60), (48, 60)], TUBE, PIPE)
    im.poly([(48, 54), (54, 51), (63, 51), (77, 52), (91, 55), (97, 56),
             (87, 57), (74, 55), (62, 55), (52, 57)], IVORY)
    im.ellipse(49, 56, 3, 4, PIPE)
    im.line(48, 54, 49, 53, BRASS)
    im.line(50, 56, 49, 58, GREEN)
    stroke(im, [(62, 51), (65, 53), (67, 57)], TUBE)
    stroke(im, [(76, 53), (79, 54), (82, 57)], TUBE)
    im.put(49, 55, BRASS_DARK)
    im.put(50, 57, BRASS_DARK)
    im.line(99, 56, 104, 57, IVORY)
    im.line(49, 72, 103, 66, GLASS)
    im.rect(45, 38, 6, 3, BLUE_DARK)
    im.line(46, 38, 50, 38, GLASS)
    im.rect(86, 33, 6, 3, PIPE)
    im.line(87, 33, 91, 33, GLASS)
    im.focal_areas = [(45, 49, 108, 60, 5), (84, 36, 116, 51, 5)]
    return counter(im)


def raincoat(im):
    # The pocket has been turned out just far enough to see the faded wash
    # line. The five neat stitches are lighter than the waterproof shell.
    im.poly([(0, 30), (18, 21), (38, 23), (59, 17), (92, 21), (132, 17),
             (159, 26), (159, 72), (122, 78), (71, 82), (28, 79), (0, 84)],
            GREEN, PIPE)
    im.poly([(0, 34), (19, 23), (38, 25), (21, 30), (9, 39), (0, 43)], TUBE)
    im.poly([(0, 56), (20, 44), (39, 40), (47, 42), (25, 47), (10, 58),
             (0, 64)], PIPE)
    im.poly([(30, 77), (40, 68), (86, 58), (120, 48), (146, 47), (158, 53),
             (131, 52), (91, 65), (51, 72), (42, 78)], PIPE)
    stroke(im, [(15, 60), (45, 66), (78, 60), (107, 53), (139, 50)], BLUE_DARK, 2)
    for x,y in ((18, 60), (24, 61), (30, 63), (36, 64), (42, 65)):
        im.line(x, y, x + 2, y, TUBE)


def seed(im, x, y, size, shadow, body, light):
    # Sweet pea seed has a little pale hilum in a hollow, off-centre.
    im.poly([(x - size, y - 1), (x - size + 1, y - size), (x + 1, y - size),
             (x + size, y - 1), (x + size - 1, y + size - 1),
             (x - 1, y + size)], body, shadow)
    im.put(x - 1, y - 1, light)
    im.put(x, y, shadow)


def amber_bottle(filled=False):
    im = stage(WALL, {WALL: "37313b", PIPE: "3b5559", GREEN: "718d84",
                      TUBE: "b7bda3", WOOD: "64382d", BRASS_DARK: "8c502e",
                      BRASS: "c2823f", IVORY: "f0d7a8", PINK_LOW: "9c6048",
                      PINK_LIGHT: "e9b569", GLASS: "b4c1b3"})
    raincoat(im)
    # The bottle stands upright. Its detached safety cap lies face down,
    # showing the serrated skirt, two channels and the old blue ink ring.
    im.ellipse(119, 66, 18, 7, PIPE)
    im.poly([(101, 53), (106, 49), (125, 47), (134, 50), (137, 56),
             (136, 63), (129, 66), (108, 66), (101, 62)], TUBE, PIPE)
    im.ellipse(119, 54, 18, 7, GLASS)
    im.ellipse(119, 54, 13, 5, BLUE_DARK)
    im.ellipse(119, 54, 11, 4, TUBE)
    # A tiny pestle and shallow mortar are moulded into the flat of the lid;
    # there is no exposed writing on the old bottle.
    im.poly([(113, 54), (124, 53), (122, 56), (117, 57)], PIPE)
    im.line(114, 54, 122, 53, GREEN)
    im.line(120, 53, 124, 49, PIPE, 2)
    im.line(115, 52, 119, 51, IVORY)
    im.line(118, 57, 122, 57, GREEN)
    for x, y in ((104, 59), (108, 61), (112, 62), (117, 62), (122, 62), (127, 61), (132, 59)):
        im.line(x, y, x, y + 3, GREEN)
    # Three irregular amber ribs and a chipped lower left shoulder identify
    # this particular bottle even after it begins to hold something else.
    body = [(57, 22), (60, 21), (62, 18), (90, 16), (93, 20), (98, 22),
            (101, 28), (102, 62), (101, 67), (97, 71), (85, 74),
            (62, 74), (53, 70), (50, 65), (49, 33), (51, 27)]
    im.poly([(x + 2, y + 3) for x, y in body], PIPE)
    im.poly(body, BRASS_DARK, WOOD)
    im.poly([(54, 28), (62, 23), (91, 22), (97, 27), (98, 63), (94, 68),
             (83, 70), (62, 69), (55, 65)], BRASS)
    im.poly([(61, 27), (67, 24), (82, 24), (82, 66), (63, 67)], PINK_LIGHT)
    im.poly([(84, 24), (91, 23), (96, 27), (96, 63), (90, 67), (85, 67)], BRASS_DARK)
    # The oblique pocket seam is darker and slightly offset behind amber.
    # In the first view it can be followed right through the empty bottom.
    im.poly([(57, 62), (69, 57), (85, 53), (96, 53), (96, 56), (85, 56),
             (71, 60), (57, 66)], BRASS_DARK)
    im.line(60, 64, 74, 59, BRASS)
    if filled:
        # The same seam disappears behind a small handful of irregular seeds.
        for x,y,r in ((61, 61, 4), (67, 57, 4), (74, 61, 4), (80, 56, 4),
                      (88, 60, 4), (93, 55, 3), (66, 65, 4), (82, 64, 4)):
            seed(im, x, y, r, WOOD, BRASS_DARK, PINK_LIGHT)
    for x, end in ((54, 61), (58, 66), (93, 64)):
        im.line(x, 35, x + 1, end, BRASS_DARK)
    im.line(53, 31, 53, 45, PINK_LIGHT)
    im.line(55, 53, 56, 63, IVORY)
    # The raised amber flutes catch three parallel narrow lines, each
    # interrupted by the turn of the label. The central wall stays transparent.
    for x in (88, 92, 96):
        im.line(x, 49, x + 1, 62, BRASS)
        im.line(x, 51, x, 56, PINK_LIGHT)
    stroke(im, [(55, 67), (63, 71), (83, 71), (94, 68)], PINK_LIGHT)
    im.line(56, 68, 58, 67, WOOD)
    # Its blank paper back faces us. The fold hides the written side even
    # where the gum lifts at the corner, leaving a crescent of coloured glue.
    im.poly([(56, 33), (65, 32), (86, 29), (94, 30), (94, 46), (88, 50),
             (70, 53), (56, 51)], TUBE, BRASS_DARK)
    im.poly([(59, 34), (81, 31), (85, 32), (85, 47), (69, 51), (59, 50)], IVORY)
    im.poly([(85, 32), (90, 30), (94, 31), (91, 42), (86, 47)], BRASS)
    im.line(86, 32, 86, 45, BRASS_DARK)
    im.line(67, 48, 76, 47, TUBE)
    # Wide-open throat with a real dark well, a raised thread and an empty
    # transparent neck. Both stills retain this silhouette and the blue cap.
    im.ellipse(76, 19, 17, 6, WOOD)
    im.ellipse(76, 16, 18, 6, BRASS)
    im.ellipse(76, 15, 15, 4, WOOD)
    im.ellipse(76, 15, 11, 2, INK)
    im.line(65, 13, 75, 11, IVORY)
    im.line(78, 19, 89, 17, PINK_LIGHT)
    im.line(63, 23, 86, 20, WOOD)
    im.line(65, 24, 85, 22, PINK_LIGHT)
    if filled:
        # A split pod has opened on the lining and the gardener's new tag
        # is tied over the inward-folded label, clear of the empty cap.
        im.poly([(107, 33), (111, 29), (126, 24), (138, 17), (147, 14),
                 (145, 18), (135, 25), (121, 31), (110, 34)], BRASS_DARK, WOOD)
        im.line(113, 30, 128, 25, IVORY)
        im.line(130, 24, 139, 18, BRASS)
        seed(im, 123, 38, 4, WOOD, BRASS_DARK, IVORY)
        seed(im, 133, 34, 3, WOOD, BRASS, TUBE)
        stroke(im, [(62, 23), (52, 28), (42, 33), (32, 39)], BRASS_DARK)
        im.poly([(13, 40), (33, 36), (43, 41), (47, 56), (19, 62)], IVORY, WOOD)
        im.ellipse(33, 40, 2, 2, BRASS_DARK)
        im.label(17, 43, "SWEET", WOOD)
        im.label(24, 51, "PEA", WOOD)
    im.focal_areas = [(48, 11, 102, 74, 2), (59, 11, 94, 24, 6),
                      (56, 54, 97, 70, 6), (101, 48, 138, 65, 3)]
    return counter(im)


def pocket_scenes():
    yield "pocket-lighthouse", lighthouse()
    yield "pocket-pilgrim", pilgrim()
    yield "pocket-mint-tin", mint_tin()
    yield "pocket-amber-bottle", amber_bottle()
    yield "pocket-sweet-peas", amber_bottle(filled=True)
