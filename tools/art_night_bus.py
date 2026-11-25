"""From the front upstairs seat on Kit's first night driving over the bridge."""

from art_primitives import (
    BLUE, BLUE_DARK, BRASS, BRASS_DARK, BRUISE, CLOTH, GLASS, GREEN,
    INK, IVORY, MIST, NAVY, PIPE, ROSE, TUBE, VIOLET, WALL, WOOD, Image,
)


def fox(im):
    russet, deep_russet = 28, 29
    im.source_colors = {russet: (188, 103, 61), deep_russet: (126, 71, 55)}
    # In mid-stride the close hind foot crosses the far foot, below the brush.
    im.ellipse(96, 56, 17, 2, WOOD)
    im.poly([(85, 47), (91, 48), (88, 52), (81, 55), (77, 55),
             (81, 52)], WOOD)
    im.poly([(100, 46), (103, 46), (104, 50), (111, 51), (112, 54),
             (108, 53), (101, 52)], INK)
    im.poly([(59, 42), (65, 43), (71, 42), (76, 43), (81, 45),
             (85, 44), (89, 40), (100, 40), (104, 38), (105, 33),
             (109, 36), (113, 33), (113, 39), (115, 41), (122, 43),
             (121, 45), (113, 46), (107, 50), (106, 54), (109, 56),
             (105, 56), (102, 53), (102, 49), (94, 48), (90, 48),
             (93, 50), (91, 53), (88, 54), (87, 57), (83, 57),
             (84, 55), (88, 51), (83, 48), (80, 47), (74, 50),
             (68, 50), (62, 47)], russet, INK)
    im.poly([(59, 42), (65, 43), (70, 43), (67, 45),
             (68, 47), (64, 46), (65, 48), (61, 45)], IVORY)
    im.poly([(70, 47), (78, 46), (82, 45), (79, 48), (73, 50),
             (66, 49)], deep_russet)
    im.poly([(86, 46), (94, 44), (101, 44), (105, 41), (106, 44),
             (103, 48), (94, 47), (90, 48)], deep_russet)
    im.poly([(106, 45), (111, 42), (115, 43), (119, 44),
             (113, 45), (107, 49), (106, 47)], IVORY)
    im.poly([(88, 42), (92, 40), (100, 40), (105, 38), (105, 39),
             (100, 42), (93, 41)], BRASS)
    im.line(106, 35, 108, 38, WOOD)
    im.line(112, 35, 111, 38, WOOD)
    im.line(112, 41, 113, 41, INK)
    im.put(113, 40, IVORY)
    im.put(120, 43, INK)
    im.line(84, 56, 87, 55, INK)
    im.line(104, 54, 106, 56, INK)


def night_bus():
    im = Image(NAVY)
    # Low city roofs beyond the bridge. Only a few windows are still lit.
    im.rect(0, 7, 160, 14, WALL)
    im.rect(0, 20, 160, 11, BLUE_DARK)
    for x, y, width in [(2, 24, 12), (17, 21, 15), (34, 25, 10),
                         (43, 22, 13), (61, 25, 12), (76, 23, 7),
                         (95, 24, 15), (110, 19, 11), (123, 22, 13),
                         (142, 20, 15)]:
        im.rect(x, y, width, 32 - y, NAVY)
    for x, y in [(20, 24), (45, 26), (99, 27), (113, 23), (118, 26)]:
        im.rect(x, y, 2, 1, BRASS)
    # Bridge piers and the descending parapet pick out the bend.
    im.poly([(0, 21), (69, 28), (82, 29), (160, 30), (160, 68), (0, 68)], BLUE_DARK)
    im.poly([(0, 32), (68, 29), (82, 29), (110, 32), (133, 37),
             (159, 49), (159, 68), (0, 68)], NAVY)
    for x, y, ht in [(5, 27, 16), (29, 28, 11), (48, 28, 7), (61, 28, 4),
                     (112, 31, 5), (132, 35, 8), (153, 42, 12)]:
        im.line(x, y - ht, x, y, BLUE)
        im.line(x - 3, y - ht, x, y - ht, GLASS)
        im.put(x - 2, y - ht + 1, IVORY)
    im.line(0, 25, 69, 28, BLUE)
    im.line(108, 29, 132, 32, BLUE)
    im.line(132, 32, 159, 37, BLUE)
    im.line(132, 33, 132, 35, PIPE)
    im.line(150, 35, 150, 41, PIPE)
    # A pair of overlapping low beams. The kerb flashes white on the curve.
    im.poly([(14, 64), (49, 47), (76, 37), (101, 33), (123, 37),
             (154, 51), (159, 66)], BLUE_DARK)
    im.poly([(28, 64), (57, 50), (87, 41), (105, 39), (120, 41),
             (146, 51), (159, 59), (159, 66)], BRASS_DARK)
    # A damp road catches the lamps at the outside of the bend. The fox
    # has stepped into two beams, with a length of empty road ahead of its nose.
    for x, y, length, shade in ((42, 56, 9, BLUE), (50, 58, 11, BRASS),
                                (57, 61, 8, WOOD), (118, 53, 11, BRASS),
                                (127, 56, 8, WOOD), (137, 59, 11, BRASS_DARK)):
        im.line(x, y, x + length, y - 1, shade)
    im.line(81, 29, 98, 31, BLUE)
    im.line(98, 31, 114, 34, GLASS)
    im.line(115, 34, 129, 38, IVORY)
    im.line(129, 38, 144, 45, IVORY)
    im.line(144, 45, 159, 54, IVORY, 2)
    im.line(33, 53, 45, 48, BLUE)
    im.line(54, 44, 62, 41, BLUE)
    im.line(70, 38, 74, 36, BLUE)
    fox(im)
    # The upstairs window has deep rubber gaskets and a warm stop rail.
    im.poly([(0, 0), (159, 0), (159, 8), (118, 10),
             (45, 11), (0, 14)], WALL)
    im.line(0, 12, 158, 7, INK, 3)
    im.line(57, 8, 122, 6, VIOLET)
    im.line(12, 6, 39, 5, MIST)
    im.line(8, 11, 25, 58, INK, 5)
    im.line(9, 12, 25, 56, BLUE)
    im.line(154, 8, 148, 55, INK, 4)
    im.line(156, 8, 150, 54, BLUE)
    # A cold reflection in the glass lies above the fox's sightline.
    # The wiper has cleared a crescent on the driver's side. Droplets
    # crowd just outside its sweep. Keep the glass over the fox clean.
    for x, y, end in ((37, 19, 46), (47, 17, 56), (57, 15, 68)):
        im.line(x, y, end, y - 1, VIOLET)
    for x, y in ((35, 18), (47, 14), (60, 12), (116, 17), (131, 14)):
        im.put(x, y, BLUE)
        im.put(x, y + 1, BLUE_DARK)
    # Illuminated stop-request lens inside the upper rail.
    im.rect(84, 1, 20, 5, INK)
    im.rect(86, 2, 16, 2, CLOTH)
    im.line(89, 2, 97, 2, ROSE)
    im.poly([(0, 57), (22, 62), (58, 65), (113, 65), (159, 57),
             (159, 88), (0, 88)], NAVY, INK)
    im.line(25, 61, 61, 64, BLUE)
    im.line(60, 64, 109, 64, GLASS)
    im.line(109, 64, 151, 58, BLUE)
    im.poly([(0, 64), (45, 71), (108, 71), (159, 62), (159, 87),
             (0, 87)], PIPE, INK)
    im.line(46, 73, 108, 73, GREEN)
    # A passenger tips forward on the near side, leaving the road clear.
    im.poly([(0, 41), (5, 33), (11, 29), (20, 30), (25, 34),
             (26, 39), (30, 44), (27, 46), (26, 49), (23, 50),
             (24, 53), (20, 57), (24, 61), (21, 71), (0, 71)], BRUISE, INK)
    im.poly([(0, 42), (4, 34), (11, 30), (19, 31), (24, 35),
             (24, 40), (18, 38), (16, 41), (15, 45), (12, 43),
             (10, 48), (7, 50), (3, 49)], WALL)
    im.line(4, 36, 10, 33, VIOLET)
    im.line(23, 39, 26, 43, CLOTH)
    im.line(25, 46, 27, 45, ROSE)
    im.poly([(5, 53), (12, 50), (16, 53), (21, 56), (24, 61),
             (25, 66), (20, 68), (10, 62), (1, 62)], BLUE_DARK)
    # Bent tubular frames, the handhold cut into the near seat.
    im.poly([(0, 54), (10, 54), (30, 59), (43, 67),
             (51, 88), (0, 88)], VIOLET, INK)
    im.poly([(0, 59), (11, 58), (28, 63), (38, 69),
             (45, 87), (0, 87)], BRUISE)
    im.poly([(2, 58), (9, 58), (24, 63), (27, 66),
             (24, 68), (8, 63), (2, 62)], INK)
    im.line(0, 55, 10, 55, GLASS)
    im.line(10, 55, 30, 61, BLUE)
    im.line(30, 61, 41, 68, GLASS)
    # A single short darn crosses the near seat seam.
    im.line(4, 74, 29, 83, VIOLET)
    for x, y in ((14, 76), (17, 77), (20, 78)):
        im.line(x, y, x - 1, y + 2, CLOTH)
    im.poly([(110, 88), (119, 71), (133, 63), (151, 59), (159, 60),
             (159, 88)], VIOLET, INK)
    im.poly([(116, 88), (123, 74), (134, 68), (153, 63),
             (159, 64), (159, 88)], BRUISE)
    im.poly([(133, 66), (149, 62), (153, 64), (152, 67),
             (137, 71), (133, 70)], INK)
    im.line(119, 72, 133, 64, GLASS)
    im.line(134, 64, 151, 60, BLUE)
    # When Kit eases the brake, one passenger pitches forward and another
    # catches the empty seat. Light picks out only the knuckles on its rail.
    im.poly([(159, 59), (154, 59), (150, 57), (147, 58), (145, 60),
             (142, 60), (139, 63), (138, 66), (140, 67), (144, 64),
             (143, 67), (145, 68), (149, 65), (151, 66), (154, 64),
             (159, 66)], BRUISE, INK)
    im.line(140, 64, 143, 61, MIST)
    im.line(145, 63, 148, 60, CLOTH)
    im.line(149, 60, 152, 60, MIST)
    im.line(149, 65, 152, 63, CLOTH)
    im.poly([(154, 58), (159, 57), (159, 68), (155, 67), (154, 64)],
            BLUE_DARK, NAVY)
    im.line(156, 60, 157, 64, BLUE)
    im.focal_areas = [(59, 35, 122, 54, 3), (103, 34, 121, 49, 5)]
    return im
