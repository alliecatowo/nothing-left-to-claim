"""Held belongings from the late bus depot and repair stall."""

from art_objects import stitches
from art_inspection import counter, stage, stroke, wash
from art_primitives import *


def ticket_punch(view):
    im = stage(BRUISE, {BRUISE: "3d343e", PIPE: "40534f", GREEN: "879c8d", BLUE: "788c96", GLASS: "c7d5c6"})
    if view:
        im.poly([(28, 49), (45, 34), (74, 29), (109, 31), (123, 42),
                 (124, 60), (104, 70), (72, 67), (33, 58)], PIPE, INK)
        im.poly([(38, 49), (50, 37), (78, 33), (106, 35), (120, 44),
                 (111, 57), (80, 58), (50, 59)], GREEN, PIPE)
        im.poly([(85, 37), (106, 35), (117, 44), (113, 50), (99, 48),
                 (86, 51), (81, 47)], NAVY)
        im.line(44, 48, 71, 42, GLASS)
        im.line(45, 50, 73, 44, PIPE)
        # The chisel and anvil sit either side of an open throat. A chamfer
        # pulls the light away from the polished crescent inside.
        im.poly([(92,35),(100,34),(110,38),(116,42),(111,46),(105,42),
                 (97,42)],BLUE,PIPE)
        stroke(im,[(94,36),(101,35),(108,38)],GLASS)
        im.ellipse(98, 45, 10, 6, INK)
        im.ellipse(101, 42, 7, 5, GREEN)
        im.line(93, 49, 102, 50, GLASS)
        im.ellipse(72, 49, 5, 4, BLUE_DARK)
        im.ellipse(72, 49, 3, 3, GLASS)
        im.line(95, 62, 108, 59, GLASS)
        im.line(108, 59, 115, 55, GLASS)
    else:
        im.poly([(24, 29), (41, 20), (58, 24), (81, 35), (98, 35), (107, 26),
                 (121, 25), (131, 33), (127, 42), (113, 45), (103, 54), (95, 54),
                 (81, 49), (54, 42), (37, 39), (26, 37)], BLUE, NAVY)
        im.poly([(27, 29), (42, 23), (58, 26), (81, 38), (88, 41), (56, 37),
                 (37, 36), (26, 34)], BLUE_DARK)
        im.line(34, 30, 54, 30, GLASS)
        im.line(39, 32, 60, 34, BLUE)
        im.poly([(87, 45), (98, 44), (108, 51), (125, 49), (135, 55), (126, 65),
                 (115, 66), (103, 61), (90, 62), (67, 73), (48, 74), (47, 65),
                 (65, 58)], GREEN, INK)
        im.line(50, 67, 67, 63, TUBE)
        im.line(68, 63, 87, 53, GLASS)
        im.ellipse(93, 48, 9, 8, NAVY)
        im.ellipse(93, 48, 6, 6, BLUE)
        im.ellipse(93, 48, 3, 3, GLASS)
        im.line(108, 39, 125, 35, TUBE)
        im.line(111, 54, 129, 53, TUBE)
    if view:
        # The mouth cuts a half moon out of the ticket. A single chad lies
        # below the jaw and its notch matches the one that went through it.
        im.poly([(105,58),(135,54),(139,60),(111,67)],IVORY,BRASS_DARK)
        im.ellipse(119,57,4,4,PIPE)
        im.line(126,57,133,56,BRASS_DARK)
        im.ellipse(126,69,4,3,IVORY)
        im.ellipse(128,67,4,3,BRUISE)
        stroke(im,[(43,53),(56,55),(75,50)],PIPE)
    else:
        # Ribbed grip, thumb-polished jaw and a flattened leaf spring.
        for x,y in ((38,25),(44,26),(50,27),(56,28),(62,31)):
            im.line(x,y,x-3,y+6,BLUE)
        stroke(im,[(61,47),(70,48),(79,53),(88,54)],GLASS)
        stroke(im,[(111,35),(118,30),(124,30)],GLASS)
        im.line(90,51,94,45,NAVY)
        im.line(53,69,67,65,GLASS)
        im.poly([(105,40),(114,36),(123,33),(122,38),(115,41),(108,44)],GLASS,PIPE)
        im.poly([(112,51),(119,48),(128,49),(130,51),(125,53),(114,54)],BLUE,NAVY)
        stroke(im,[(82,43),(78,44),(76,47),(79,49),(84,48)],BLUE_DARK)
    return counter(im)


def thermos(view):
    im = stage(BLUE_DARK, {BLUE_DARK: "2b4054", BLUE: "477a9d", GLASS: "adc8cd", BRASS: "bc9565"})
    if view:
        # The woven carrying loop lies loose behind the uncapped flask.
        stroke(im,[(50,40),(36,33),(25,34),(20,39),(21,46),(28,48),
                   (41,45)],NAVY,4)
        stroke(im,[(44,37),(35,34),(27,35),(22,39)],BLUE)
        im.ellipse(98, 64, 35, 13, NAVY)
        im.poly([(88, 39), (123, 43), (119, 61), (111, 67), (93, 63),
                 (88, 57)], BLUE, NAVY)
        im.ellipse(105, 43, 18, 9, NAVY)
        im.ellipse(106, 43, 16, 7, GLASS)
        im.ellipse(106, 43, 13, 5, BRASS_DARK)
        im.ellipse(106, 42, 9, 3, IVORY)
        im.ellipse(109, 43, 6, 2, BRASS)
        im.line(95, 53, 106, 57, NAVY)
        im.line(99, 56, 117, 55, GLASS)
        im.poly([(37, 41), (50, 30), (63, 31), (90, 43), (87, 66),
                 (55, 73), (36, 63)], BLUE, NAVY)
        im.line(46, 40, 80, 46, GLASS)
        im.ellipse(80, 50, 12, 12, NAVY)
        im.ellipse(80, 50, 10, 10, GLASS)
        im.ellipse(80, 50, 7, 7, BLUE_DARK)
        im.line(72, 47, 87, 47, NAVY)
        im.line(71, 52, 87, 52, NAVY)
    else:
        stroke(im,[(98,33),(109,32),(117,39),(117,54),(112,64),
                   (103,66)],NAVY,5)
        stroke(im,[(102,33),(110,35),(114,40),(114,52),(111,59)],BLUE)
        im.poly([(57, 32), (65, 23), (97, 23), (104, 30), (106, 65),
                 (101, 73), (89, 78), (66, 77), (57, 72), (54, 61)], NAVY, INK)
        im.poly([(62, 35), (69, 28), (96, 27), (100, 34), (101, 67),
                 (97, 73), (66, 74), (59, 70)], BLUE_DARK)
        im.poly([(65, 34), (74, 31), (77, 35), (74, 61), (68, 69),
                 (62, 65)], BLUE)
        im.line(68, 38, 66, 56, GLASS)
        im.line(64, 66, 67, 69, GLASS)
        im.poly([(61, 18), (65, 12), (94, 11), (103, 17), (103, 29),
                 (96, 33), (66, 32), (60, 28)], BLUE, NAVY)
        im.ellipse(81, 16, 19, 6, GLASS)
        im.ellipse(81, 16, 15, 3, BLUE)
        im.line(65, 26, 100, 26, BLUE_DARK)
        im.line(65, 29, 98, 30, GLASS)
        im.poly([(90, 63), (102, 60), (100, 71), (92, 73)], NAVY)
        im.line(90, 64, 96, 62, BLUE)
        im.line(92, 73, 99, 70, GLASS)
    if view:
        # The lip has a dark tide mark with one clean sip-sized gap.
        stroke(im,[(94,44),(99,47),(108,48),(114,47)],WOOD)
        im.line(113,40,119,42,IVORY)
        im.line(43,60,49,64,GLASS)
        for x,y in ((47,49),(49,52),(54,55)):
            im.line(x,y,x+3,y+1,BLUE_DARK)
    else:
        for y in (22,25):
            stroke(im,[(64,y),(73,y+2),(85,y+2),(95,y+1)],BLUE_DARK)
        stroke(im,[(80,34),(85,38),(83,46)],BLUE)
        for y in (62,65,68):
            im.line(79,y,89,y-1,BLUE)
        im.line(93,69,98,65,GLASS)
        im.line(74,72,89,72,BLUE_DARK)
        im.poly([(95,35),(103,33),(105,36),(102,40),(96,40)],BLUE_DARK,NAVY)
        im.put(101,36,IVORY)
        stroke(im,[(56,64),(62,69),(73,71),(86,70)],BLUE)
    return counter(im)


def cassette(view):
    im = stage(BRUISE, {BRUISE: "483743", BLUE_DARK: "3b4958", BLUE: "7a939a", GLASS: "c5d3c8", IVORY: "e0d1b4"})
    im.poly([(30, 28), (118, 19), (130, 27), (136, 64), (128, 72),
             (43, 78), (27, 65)], GLASS, NAVY)
    im.poly([(32, 32), (119, 24), (126, 29), (132, 63), (125, 68),
             (45, 74), (31, 64)], BLUE_DARK, GLASS)
    im.line(33, 30, 117, 22, GLASS)
    im.line(127, 30, 132, 62, BLUE)
    im.line(39, 72, 122, 66, GLASS)
    # Both reels sit behind a clear moulded cover.
    im.rect(47, 42, 68, 19, NAVY)
    im.rect(49, 43, 64, 16, BLUE)
    for x, y in ((61, 51), (102, 49)):
        im.ellipse(x, y, 9, 8, BLUE_DARK)
        im.ellipse(x, y, 6, 6, GLASS)
        im.ellipse(x, y, 4, 4, NAVY)
        im.line(x - 2, y, x + 2, y, GLASS)
        im.line(x, y - 2, x, y + 2, GLASS)
    im.line(67, 57, 98, 55, INK)
    im.rect(38, 31, 2, 2, NAVY)
    im.rect(120, 29, 2, 2, NAVY)
    im.rect(38, 65, 2, 2, NAVY)
    im.rect(124, 61, 2, 2, NAVY)
    if view:
        im.label(43, 34, "B", GLASS)
        im.line(67, 54, 78, 50, INK)
        im.line(78, 50, 92, 53, INK)
        im.line(91, 53, 97, 52, INK)
        im.poly([(101, 49), (140, 26), (144, 30), (107, 53)], BRASS, BRASS_DARK)
        im.line(107, 50, 140, 29, IVORY)
        im.line(140, 27, 144, 31, ROSE)
    else:
        im.poly([(39, 32), (106, 27), (116, 29), (117, 41), (41, 46)], IVORY, BLUE_DARK)
        im.label(46, 35, "A", BRASS_DARK)
        im.label(58, 34, "LOW WATER", WOOD)
        im.poly([(107, 28), (117, 29), (115, 34), (109, 32)], BRASS, BRASS_DARK)
        im.line(47, 43, 104, 38, BRASS)
    # Two uneven tape packs and visible heads make the reversed side legible
    # without a second caption. The pencil disappears inside the actual hub.
    for x,y,r in ((61,51,8),(102,49,7)):
        stroke(im,[(x-r,y),(x-r+2,y-4),(x-3,y-6)],INK)
        im.put(x+4,y+4,GLASS)
    im.poly([(55,65),(62,61),(109,58),(119,62),(113,66),(58,70)],BLUE,NAVY)
    for x,y in ((67,65),(105,63)):
        im.rect(x,y,4,2,NAVY)
    im.line(76,64,94,62,GLASS)
    # The strip between the spools is a clear window. The edge of the
    # tape pack is visible through it. On B the slack bows away from the head.
    im.poly([(72,46),(91,44),(91,54),(72,56)],GLASS,NAVY)
    im.poly([(73,48),(78,47),(81,51),(81,53),(73,54)],BRASS_DARK)
    im.poly([(87,46),(90,46),(90,52),(86,53),(85,51)],WOOD)
    if view:
        stroke(im,[(74,49),(77,53),(82,54),(85,50),(89,49)],INK)
        im.line(105,49,130,33,BRASS_DARK)
        im.rect(103,48,2,2,IVORY)
    else:
        im.line(74,51,89,49,WOOD)
        im.line(45,40,53,39,BRASS)
        im.line(41,65,45,69,GLASS)
    return counter(im)


def button(im, x, y, rx, ry, color, highlight):
    im.ellipse(x, y, rx, ry, INK)
    im.ellipse(x, y - 1, rx - 1, ry - 1, color)
    im.put(x - 1, y - 1, INK)
    im.put(x + 1, y, INK)
    im.line(x - 2, y - 3, x + 1, y - 4, highlight)


def button_tin(view):
    im = stage(BRUISE, {BRUISE: "503746", CLOTH: "986377", ROSE: "d393a0", BRASS: "c49b66"})
    if view:
        im.ellipse(101, 36, 34, 22, BRASS_DARK)
        im.ellipse(101, 35, 32, 20, BRASS)
        im.ellipse(101, 36, 28, 17, BRASS_DARK)
        im.line(83, 25, 111, 22, IVORY)
        im.line(114, 23, 126, 30, BRASS)
        im.ellipse(70, 59, 47, 20, INK)
        im.ellipse(68, 54, 46, 18, PINK_LOW)
        im.ellipse(68, 53, 43, 16, ROSE)
        im.ellipse(68, 55, 39, 14, BRUISE)
        for x, y, rx, ry, color, highlight in (
            (39, 54, 6, 5, BRASS, IVORY), (48, 59, 6, 5, BRASS, IVORY),
            (63, 52, 8, 6, ROSE, PINK_LIGHT), (75, 48, 8, 6, ROSE, PINK_LIGHT),
            (60, 61, 6, 5, BLUE, GLASS), (90, 59, 7, 5, GREEN, TUBE),
            (88, 51, 7, 5, GREEN, TUBE), (78, 60, 5, 4, SKIN, PEARL),
            (100, 54, 4, 4, PINK, PINK_LIGHT),
        ):
            button(im, x, y, rx, ry, color, highlight)
        im.line(34, 66, 59, 71, PINK_LIGHT)
        im.line(73, 72, 101, 67, ROSE)
    else:
        im.poly([(33, 39), (41, 28), (78, 22), (110, 25), (126, 36),
                 (128, 61), (112, 71), (49, 70), (33, 58)], CLOTH, INK)
        im.ellipse(80, 38, 47, 18, BRUISE)
        im.ellipse(80, 36, 44, 17, ROSE)
        im.ellipse(80, 36, 39, 14, CLOTH)
        for x, y in ((53, 34), (67, 29), (82, 32), (97, 29), (111, 34),
                     (62, 40), (76, 42), (91, 39), (103, 40)):
            im.ellipse(x, y, 5, 3, BRUISE)
            im.line(x - 2, y + 1, x + 1, y - 1, ROSE)
            im.put(x, y, PINK_LIGHT)
        im.line(41, 44, 54, 49, PINK_LIGHT)
        im.line(54, 49, 104, 51, ROSE)
        im.line(108, 48, 123, 42, PINK_LIGHT)
        im.line(106, 49, 126, 44, BRUISE, 2)
        im.line(107, 51, 125, 46, ROSE)
        im.line(43, 60, 63, 64, ROSE)
        im.line(63, 63, 98, 63, BRUISE)
        im.line(108, 35, 115, 38, PINK_LIGHT)
        im.line(111, 34, 118, 35, BRUISE)
    if view:
        # A few buttons are still threaded together. One mother-of-pearl
        # button catches the light in opposing quadrants.
        stroke(im,[(39,53),(43,49),(47,50),(50,57)],IVORY)
        stroke(im,[(88,50),(91,54),(93,58)],TUBE)
        im.line(59,52,62,49,PEARL)
        im.line(65,54,67,53,PINK_LIGHT)
        # The pin from a card of buttons is parked in the upturned lid;
        # its long shadow and oval eye separate it from the lacquer.
        stroke(im,[(86,41),(101,36),(116,29)],BRASS_DARK,2)
        im.line(85,39,116,28,IVORY)
        im.ellipse(116,28,3,1,IVORY)
        im.put(116,28,BRASS_DARK)
        stroke(im,[(118,28),(125,27),(127,30),(124,33),(119,33)],CLOTH)
        im.line(78,31,91,26,BRASS)
        im.line(101,43,119,39,BRASS_DARK)
    else:
        # The pressed biscuit-tin floral motif lost its ink on one edge.
        for x,y in ((59,35),(71,32),(85,34),(98,33)):
            stroke(im,[(x-2,y+4),(x,y+1),(x+4,y+1)],ROSE)
            im.put(x+1,y+3,BRUISE)
        im.poly([(64,55),(80,55),(81,60),(66,61)],IVORY,BRASS_DARK)
        im.line(68,58,76,57,BRASS_DARK)
        im.line(45,64,60,67,BRUISE)
        # Two pressed leaves and a curved branch make the round stamps flowers.
        stroke(im,[(47,41),(59,38),(71,38),(86,34),(103,35),(115,32)],BRUISE)
        for x,y,dy in ((54,39,-1),(66,38,1),(82,35,-1),(99,35,1)):
            im.poly([(x,y),(x+1,y+dy*4),(x+7,y+dy*4),(x+4,y+dy)],BRUISE)
            im.line(x+2,y+dy*2,x+5,y+dy*3,ROSE)
    return counter(im)


def brass_thimble(view):
    im = stage(PIPE, {PIPE: "40514e", BRASS_DARK: "785735", BRASS: "c29b5a", IVORY: "f4dba6"})
    if view:
        im.poly([(38, 46), (48, 29), (86, 22), (121, 29), (129, 48),
                 (121, 62), (106, 74), (61, 74), (47, 62)], BRASS, INK)
        im.ellipse(82, 45, 44, 22, BRASS_DARK)
        im.ellipse(82, 43, 42, 20, IVORY)
        im.ellipse(82, 43, 36, 15, INK)
        im.ellipse(82, 44, 29, 11, BRASS_DARK)
        im.line(49, 40, 59, 33, BRASS)
        im.line(61, 31, 81, 29, BRASS)
        im.line(108, 57, 121, 52, BRASS)
        im.line(62, 66, 85, 68, IVORY)
        im.line(89, 65, 104, 62, BRASS_DARK)
        stitches(im, [(x, 64 + (x - 83) // 5) for x in range(84, 101, 3)], BRASS_DARK)
    else:
        im.poly([(54, 62), (60, 27), (70, 16), (91, 16), (102, 23),
                 (111, 61), (103, 69), (67, 73), (53, 68)], BRASS, INK)
        im.poly([(85, 18), (99, 23), (109, 59), (102, 66), (87, 69),
                 (90, 58)], BRASS_DARK)
        im.ellipse(81, 25, 21, 11, IVORY)
        im.ellipse(80, 25, 17, 8, BRASS)
        im.line(61, 29, 72, 21, IVORY, 2)
        im.line(59, 48, 62, 36, IVORY)
        for row in range(5):
            for column in range(6):
                x, y = 64 + column * 6 + row % 2 * 2, 30 + row * 6
                im.ellipse(x, y, 2, 2, BRASS_DARK)
                im.put(x - 1, y - 1, IVORY)
        im.line(55, 63, 67, 68, IVORY, 2)
        im.line(69, 68, 103, 66, IVORY, 2)
        im.line(102, 64, 107, 61, IVORY)
    if view:
        # The seam was rolled over a mandrel. It runs across the lip, down
        # the skirt and under the scrap of thread caught on its nick.
        stroke(im,[(94,57),(98,58),(100,64),(104,65)],BRASS_DARK)
        stroke(im,[(101,63),(108,65),(112,63),(115,65)],ROSE)
        stroke(im,[(56,55),(69,59),(83,59)],BRASS)
        # Elliptical return inside the cavity. Remaining facets curve over
        # the outside foot and disappear as it rolls past the work light.
        stroke(im,[(56,46),(61,40),(73,36),(88,35),(98,37)],WOOD,2)
        stroke(im,[(62,54),(75,56),(88,55),(99,51)],BRASS)
        for x,y in ((53,58),(59,61),(66,62),(75,64),(83,64)):
            im.ellipse(x,y,2,1,BRASS_DARK)
            im.put(x-1,y-1,IVORY)
    else:
        # Sewing pressure polished a flat facet down one side of the dimples.
        wash(im,[(68,26),(74,23),(75,30),(68,45),(65,58),(61,59)],BRASS,IVORY)
        for x,y in ((94,45),(97,51),(100,57)):
            im.line(x,y,x+2,y-1,BRASS)
        stroke(im,[(58,62),(71,65),(88,64)],BRASS_DARK)
        im.line(75,19,84,18,IVORY)
        for x,y in ((70,24),(77,22),(85,22),(92,23),(74,27),(81,26),(88,26)):
            im.ellipse(x,y,2,1,BRASS_DARK)
            im.put(x-1,y-1,IVORY)
    return counter(im)


SUPPORT_OBJECTS = (
    ("ticket-punch", ticket_punch, ("grip", "crescent-jaw")),
    ("blue-thermos", thermos, ("closed", "stained-lid")),
    ("cassette", cassette, ("curling-label", "side-b")),
    ("button-tin", button_tin, ("loose-lid", "open")),
    ("brass-thimble", brass_thimble, ("tip", "rim")),
)
