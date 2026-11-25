"""Close portrait from Ren's side of the counter at the jacket handover."""

from art_portraits import paint_portrait
from art_primitives import (
    BLUE, BLUE_DARK, BRASS, BRUISE, CLOTH, GLASS, INK, NAVY, PEARL, ROSE,
    SKIN, VIOLET, WALL, WOOD, Image,
)


def handoff():
    im = Image(WALL)
    # The empty hooks stay out of focus; a slit of stair light fixes the room.
    im.rect(0, 6, 123, 3, VIOLET)
    im.rect(0, 12, 122, 2, INK)
    im.rect(0, 43, 122, 2, VIOLET)
    for x in (9, 32, 105):
        im.line(x, 16, x + 4, 16, VIOLET)
        im.line(x + 4, 16, x + 4, 25, VIOLET)
        im.line(x + 4, 25, x - 2, 30, VIOLET)
        im.line(x + 4, 25, x + 9, 30, VIOLET)
        im.line(x - 2, 30, x + 9, 30, VIOLET)
    im.rect(124, 0, 5, 72, INK)
    im.rect(130, 0, 30, 63, BRUISE)
    im.poly([(138, 0), (156, 0), (156, 22), (133, 38), (133, 27)], CLOTH)
    im.poly([(153, 0), (156, 0), (156, 9), (149, 14)], ROSE)
    im.line(132, 39, 159, 20, INK, 3)
    im.line(132, 49, 159, 30, WALL, 3)

    # He looks along the stitches, just below the counter light. His left
    # cuff reaches out from the near shoulder, on the same line as the gaze.
    color = paint_portrait(im, "regular", 16, -3)
    im.focal_areas = [(40, 13, 86, 60, 4), (59, 25, 85, 35, 12),
                      (66, 44, 84, 50, 5), (38, 10, 53, 31, 3)]
    im.poly([(86, 58), (92, 56), (97, 58), (104, 63), (109, 69),
             (105, 74), (97, 73), (86, 69)], color["r"], color["v"])
    im.line(92, 59, 99, 63, color["p"])

    # The leather is on the counter already. A blue herringbone repair
    # crosses its turned cuff; the fingers wait at its edge.
    im.poly([(0, 80), (159, 61), (159, 87), (0, 87)], WOOD, INK)
    im.line(1, 81, 156, 63, BRASS)
    im.poly([(32, 87), (45, 79), (63, 76), (78, 77), (90, 73),
             (107, 75), (121, 70), (142, 72), (159, 70), (159, 87)], NAVY)
    im.poly([(39, 87), (47, 81), (64, 77), (82, 79), (67, 81),
             (53, 81), (47, 86)], BLUE_DARK)
    im.line(49, 81, 62, 78, BLUE)
    im.poly([(73, 87), (84, 80), (102, 74), (123, 71), (139, 72),
             (149, 78), (144, 86), (128, 87)], BLUE_DARK, INK)
    im.poly([(88, 82), (103, 76), (115, 74), (107, 77), (95, 80)], BLUE)
    im.poly([(105, 87), (111, 78), (123, 71), (136, 70), (146, 73),
             (150, 77), (145, 84), (133, 87)], NAVY, INK)
    im.poly([(110, 86), (116, 79), (125, 74), (137, 73), (146, 76),
             (142, 82), (131, 86)], BLUE_DARK)
    im.line(112, 84, 121, 77, BLUE)
    im.line(137, 73, 145, 75, BLUE)
    im.line(145, 79, 140, 84, BLUE)
    # A worn brass snap sets the size of the repair. Slipped herringbone
    # stitches cross the split, with a short buried tail at the closed end.
    im.ellipse(98, 81, 4, 3, NAVY)
    im.ellipse(98, 80, 3, 2, BRASS)
    im.line(96, 80, 97, 79, PEARL)
    im.line(99, 80, 100, 80, WOOD)
    # The turned-back lip reveals a narrow triangle of green lining. The
    # brighter thread actually draws a pleat into the leather below his finger.
    thread = len(im.source_colors) + 28
    im.source_colors[thread] = (101, 163, 183)
    im.source_colors[thread + 1] = (58, 85, 79)
    im.source_colors[thread + 2] = (125, 151, 133)
    im.poly([(98, 87), (108, 80), (118, 76), (115, 80), (106, 86)],
            thread + 1, INK)
    im.line(103, 85, 111, 80, thread + 2)
    im.poly([(103, 86), (114, 83), (129, 81), (141, 74), (146, 75),
             (139, 82), (127, 85), (118, 87)], NAVY)
    im.line(109, 86, 142, 76, NAVY, 2)
    for sx, sy in ((114,84),(120,82),(126,80),(132,78),(138,76)):
        im.line(sx - 2, sy - 1, sx, sy + 1, thread)
        im.line(sx, sy + 1, sx + 4, sy - 3, thread, 2)
        im.line(sx + 1, sy, sx + 3, sy - 2, GLASS)
        im.put(sx - 1, sy + 2, NAVY)
    im.line(111, 85, 113, 85, GLASS)
    im.focal_areas += [(110, 74, 147, 87, 8), (96, 66, 141, 77, 2)]
    im.poly([(89, 60), (97, 61), (103, 64), (108, 69), (104, 74),
             (96, 72), (90, 67)], color["r"], color["v"])
    im.line(100, 66, 104, 70, color["p"])
    # The fingertips flatten on the leather. Each shadow shows where one
    # finger overlaps the next; the index pad rests over the final stitch.
    im.poly([(102, 69), (108, 65), (113, 65), (120, 68), (125, 67),
             (131, 69), (138, 72), (141, 73), (141, 75), (138, 76),
             (132, 74), (136, 76), (135, 78), (132, 78), (126, 75),
             (130, 78), (129, 80), (125, 79), (120, 76), (119, 78),
             (115, 77), (110, 75), (105, 74)], WOOD, INK)
    im.poly([(103, 70), (109, 66), (113, 66), (119, 69), (125, 68),
             (130, 70), (139, 73), (140, 74), (137, 74), (130, 72),
             (124, 71), (119, 72), (115, 75), (110, 74), (106, 73)], SKIN)
    im.line(108, 68, 112, 67, PEARL)
    im.line(116, 68, 119, 69, PEARL)
    im.line(124, 69, 128, 70, PEARL)
    im.line(133, 72, 137, 73, PEARL)
    im.line(121, 72, 127, 73, SKIN, 2)
    im.line(127, 73, 134, 76, SKIN, 2)
    im.line(131, 75, 134, 76, PEARL)
    im.line(117, 74, 121, 74, SKIN)
    im.line(121, 74, 128, 78, SKIN, 2)
    im.put(128, 78, PEARL)
    # Warm knuckles and a short thumbnail belong to the same complexion
    # as his cheek. Two tension lines trail back toward the turned wrist.
    im.poly([(109, 68), (112, 67), (117, 69), (114, 70), (110, 71)],
            color["t"])
    im.line(119, 70, 123, 71, color["l"])
    im.line(127, 70, 130, 71, color["t"])
    im.line(135, 73, 138, 74, color["g"])
    im.line(121, 75, 125, 77, color["t"])
    im.focal_areas.append((111, 78, 138, 87, 11))
    return im
