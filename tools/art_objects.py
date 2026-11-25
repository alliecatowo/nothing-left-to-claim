"""Object-view drawings, aligned to the eight authored hero identities."""

from art_primitives import *


from art_inspection import counter, stage, stroke, wash


def stitches(im, points, color):
    for x, y in points:
        im.line(x, y, x + 1, y - 1, color)


def shoulder(view):
    im = stage(BRUISE, {BRUISE: "422834", CLOTH: "95445c", ROSE: "cd7784", PINK_LIGHT: "e8ad9d"})
    if view == 0:
        im.ellipse(79, 33, 33, 24, INK)
        im.ellipse(79, 33, 29, 21, CLOTH)
        im.ellipse(79, 33, 25, 18, BRUISE)
        im.line(61, 15, 71, 9, ROSE)
        stitches(im, [(58 + i * 2, 18 - i) for i in range(6)], PINK_LIGHT)
        im.poly([(44, 39), (54, 30), (103, 29), (114, 35), (123, 54), (114, 70),
                 (52, 73), (38, 63)], CLOTH, INK)
        im.poly([(103, 33), (116, 40), (123, 54), (114, 69), (103, 65)], BRUISE, INK)
        im.poly([(45, 41), (60, 44), (98, 43), (103, 36), (96, 57), (53, 60)], ROSE, BRUISE)
        im.line(51, 65, 97, 64, BRUISE)
        im.line(64, 53, 89, 52, CLOTH)
        im.rect(75, 55, 10, 7, BRUISE)
        im.rect(77, 55, 6, 3, BRASS)
        im.put(81, 57, IVORY)
        for x in range(52, 94, 5):
            im.put(x, 68, ROSE)
    elif view == 1:
        im.ellipse(79, 40, 44, 27, INK)
        im.ellipse(79, 41, 40, 24, CLOTH)
        im.ellipse(79, 42, 35, 20, BRUISE)
        im.poly([(42, 41), (56, 23), (75, 16), (104, 18), (117, 28),
                 (120, 40), (114, 47), (106, 41), (103, 33), (77, 25),
                 (59, 31), (51, 45)], ROSE, CLOTH)
        im.line(52, 41, 61, 32, PINK_LIGHT)
        im.line(61, 32, 77, 26, PINK_LIGHT)
        im.line(77, 26, 99, 28, PINK_LIGHT)
        stitches(im, [(55 + i * 2, 36 - i) for i in range(6)], BRUISE)
        im.poly([(57, 53), (106, 49), (120, 62), (110, 74), (52, 74),
                 (43, 67)], CLOTH, INK)
        im.line(55, 56, 105, 52, ROSE)
        im.line(57, 58, 104, 54, BRUISE)
        im.rect(97, 53, 12, 4, BRASS_DARK)
        im.rect(104, 55, 6, 1, BRASS)
    else:
        im.ellipse(72, 15, 29, 10, INK)
        im.ellipse(72, 16, 26, 7, CLOTH)
        im.ellipse(72, 17, 22, 5, BRUISE)
        im.poly([(35, 41), (44, 29), (70, 22), (105, 23), (125, 35), (129, 53),
                 (121, 66), (86, 76), (49, 67)], CLOTH, INK)
        im.poly([(43, 40), (52, 31), (75, 27), (105, 28), (119, 38), (110, 47),
                 (80, 51), (55, 47)], INK, ROSE)
        im.poly([(49, 40), (65, 32), (98, 31), (111, 38), (103, 42), (72, 47)], BRUISE)
        im.line(57, 43, 93, 39, MIST)
        im.line(45, 48, 54, 63, ROSE)
        im.line(55, 64, 87, 72, ROSE)
        im.line(89, 71, 119, 63, BRUISE)
        im.line(87, 51, 90, 68, BRUISE)
        im.rect(106, 42, 11, 4, BRASS_DARK)
        im.rect(111, 43, 6, 1, BRASS)
        stitches(im, [(x, 26 + (x > 93)) for x in range(61, 106, 4)], ROSE)
    if view == 0:
        # The flap is soft nap, burnished where it bends over the contents.
        wash(im, [(44,41),(61,43),(85,44),(73,48),(56,51)], ROSE, CLOTH)
        stroke(im, [(49,57),(58,60),(75,59)], BRUISE)
        stroke(im, [(91,46),(86,52),(82,53)], CLOTH)
        im.poly([(100,55),(107,53),(113,46),(110,56),(99,63)], BRUISE)
        for x, y in ((47, 51), (51, 53), (55, 54), (59, 55), (66, 55)):
            im.line(x, y, x + 2, y, ROSE)
        # The strap's two end tabs rotate on D-rings. The right one pulls
        # sideways into the gusset, taking the top lip with it.
        for x,y,dir in ((49,36,-1),(106,32,1)):
            im.ellipse(x,y,4,4,BRASS_DARK)
            im.ellipse(x,y,3,3,BRASS)
            im.ellipse(x,y,2,2,BRUISE)
            im.poly([(x-2,y+2),(x+2,y+1),(x+dir*4+2,y+8),
                     (x+dir*4-2,y+9)],CLOTH,BRUISE)
            im.put(x+dir*3,y+6,PINK_LIGHT)
        im.ellipse(48, 39, 3, 3, BRASS_DARK)
        im.put(47, 38, IVORY)
    elif view == 1:
        # Three lengths of the original yarn stop. Pale repair yarn crosses them.
        stroke(im, [(77,20),(74,23),(77,24),(75,27)], BRUISE)
        for x, y in ((70,20),(73,19),(76,19),(79,20)):
            im.line(x, y, x + 2, y + 5, IVORY)
        stroke(im, [(58,63),(72,61),(83,61),(94,59)], BRUISE)
        im.line(67,66,80,65,ROSE)
        im.poly([(48,36),(55,27),(62,24),(65,22),(66,26),(59,28),
                 (56,32),(51,39)],CLOTH)
        stroke(im,[(53,32),(58,26),(65,23)],PINK_LIGHT)
        stroke(im,[(57,56),(60,54),(69,53),(73,54),(76,57)],ROSE)
    else:
        # The empty lining caves in under the open zip. Its sewn-in tab stays.
        im.poly([(57,37),(68,33),(84,32),(90,34),(72,35)], CLOTH)
        im.poly([(77,44),(91,38),(103,35),(95,40)], WALL)
        im.poly([(94,31),(102,32),(103,36),(96,36)], IVORY, BRASS_DARK)
        for x, y in ((50,45),(54,46),(58,47),(62,47),(66,48),(70,49)):
            im.line(x,y,x+1,y-1,BRASS)
        stroke(im, [(56,56),(61,62),(75,65),(84,68)], BRUISE)
        im.poly([(109,42),(120,39),(123,43),(120,46),(110,48)],BRASS_DARK,INK)
        im.line(112,45,119,42,IVORY)
        stroke(im,[(114,46),(117,51),(115,57),(111,61)],BRUISE,2)
    return counter(im)


def holdall(view):
    im = stage(BLUE_DARK, {BLUE_DARK: "263a52", BLUE: "557ba1", GLASS: "a9c6ca"})
    if view == 0:
        for x in (60, 86):
            im.ellipse(x, 30, 17, 16, INK)
            im.ellipse(x, 29, 14, 14, BLUE)
            im.ellipse(x, 28, 10, 11, BLUE_DARK)
        im.line(52, 17, 62, 15, GLASS)
        im.poly([(25, 43), (36, 32), (101, 29), (126, 35), (137, 48), (136, 62),
                 (119, 72), (43, 73), (23, 63)], BLUE, INK)
        im.poly([(105, 34), (123, 37), (133, 47), (130, 61), (124, 68),
                 (108, 66), (101, 49)], BLUE_DARK, NAVY)
        im.line(35, 43, 102, 38, GLASS, 2)
        im.line(36, 45, 102, 40, NAVY)
        for x in range(40, 103, 3):
            im.put(x, 45 - (x - 40) // 12, GLASS)
        for x in (55, 88):
            im.poly([(x, 37), (x + 5, 37), (x + 4, 69), (x - 3, 69)], BLUE_DARK)
            im.line(x, 40, x - 2, 66, GLASS)
        im.line(33, 61, 49, 65, BLUE_DARK)
        im.line(63, 63, 80, 66, GLASS)
        im.line(91, 56, 103, 50, BLUE_DARK)
        im.poly([(115, 48), (125, 52), (122, 64), (113, 60)], GLASS, NAVY)
        im.put(119, 52, NAVY)
    else:
        im.poly([(14, 62), (25, 36), (56, 26), (109, 29), (145, 45), (148, 63),
                 (123, 74), (45, 73)], BLUE, NAVY)
        im.line(26, 40, 111, 36, GLASS, 2)
        im.line(22, 56, 142, 61, BLUE_DARK)
        im.line(34, 65, 127, 68, BLUE_DARK)
        im.line(96, 34, 109, 65, BLUE_DARK, 6)
        im.line(99, 36, 110, 65, GLASS)
        im.line(81, 29, 95, 15, NAVY, 5)
        im.line(95, 15, 110, 22, GLASS, 2)
        im.poly([(49, 18), (96, 23), (102, 34), (94, 55), (45, 50), (39, 40), (41, 27)], IVORY, INK)
        im.line(49, 23, 92, 28, BRASS)
        im.line(46, 47, 92, 52, BRASS)
        im.ellipse(93, 35, 3, 3, BRASS_DARK)
        im.line(92, 35, 110, 23, BRASS_DARK, 2)
        im.label(47, 28, "E. VOSS", BRASS_DARK)
        im.line(47, 31, 73, 34, DARK, 2)
        im.label(48, 39, "M. V.", BRASS_DARK)
    if not view:
        # Bias binding and puckered canvas run against the nylon carry tapes.
        wash(im, [(25,49),(46,48),(54,54),(47,58),(31,59)], BLUE, BLUE_DARK)
        wash(im, [(56,51),(76,45),(88,45),(78,56),(61,60)], BLUE, GLASS)
        im.poly([(107,60),(119,60),(129,56),(125,65),(115,68)], NAVY)
        for x in (54, 87):
            stroke(im, [(x-1,60),(x+3,54),(x+2,62),(x,59)], BLUE)
        stroke(im, [(32,65),(42,68),(51,68)], GLASS)
        # A padded handle wrap is folded over only the nearer carry loop.
        im.poly([(43,23),(48,16),(56,12),(65,12),(68,15),(64,18),
                 (56,18),(49,24)],BLUE_DARK,NAVY)
        stroke(im,[(46,20),(53,15),(62,14)],GLASS)
        im.line(54,17,57,19,BLUE)
        for x in (54,87):
            stroke(im,[(x-2,63),(x+2,65),(x-2,68)],BLUE)
    else:
        # Thumb crease across the cancelled address. Metal eyelet has a hole.
        stroke(im, [(40,39),(55,36),(68,37)], BRASS)
        im.ellipse(92,35,3,3,BRASS)
        im.ellipse(92,35,1,1,DARK)
        im.line(93,35,107,26,WOOD)
        im.line(44,46,50,48,IVORY)
        stroke(im, [(31,52),(41,57),(54,59)], GLASS)
        stroke(im, [(115,46),(129,52),(137,58)], NAVY)
        # A brass-edged luggage tag is attached to the handle by a short cord
        # doubled back through itself. Canvas pulls up where the cord tugs.
        stroke(im,[(94,35),(106,25),(110,21),(111,17),(116,18),(116,22),
                   (111,25),(108,23)],WOOD,2)
        im.line(111,18,115,18,IVORY)
        im.poly([(26,57),(35,46),(39,45),(37,51),(31,55),(29,60)],BLUE_DARK)
        im.poly([(111,62),(122,58),(135,58),(130,61),(122,61),
                 (115,65)],BLUE_DARK)
    return counter(im)


def rose_coat(view):
    im = stage(BRUISE, {BRUISE: "503542", CLOTH: "a26378", ROSE: "d2969e", TUBE: "b9c7bc"})
    if view == 0:
        im.poly([(63, 12), (97, 12), (114, 21), (127, 59), (112, 64), (105, 47),
                 (110, 79), (51, 80), (55, 51), (47, 65), (33, 58), (46, 22)], CLOTH, INK)
        im.poly([(64, 13), (75, 22), (78, 68), (71, 77), (53, 78), (57, 44), (50, 26)], ROSE)
        im.poly([(98, 15), (114, 22), (125, 58), (117, 61), (105, 41), (104, 26)], ROSE)
        im.poly([(63, 13), (80, 23), (99, 13), (91, 32), (82, 51), (72, 43)], BRUISE, INK)
        im.poly([(62, 13), (67, 22), (77, 26), (72, 40), (58, 31), (55, 24)], ROSE, CLOTH)
        im.poly([(97, 12), (103, 24), (102, 31), (85, 49), (88, 33), (91, 25)], ROSE, CLOTH)
        im.line(82, 49, 82, 78, BRUISE, 2)
        im.line(61, 47, 71, 48, BRUISE, 2)
        im.ellipse(93, 31, 2, 1, CLOTH)
        im.put(93, 30, PINK_LIGHT)
        im.line(92, 48, 102, 46, BRUISE, 2)
        im.line(35, 56, 48, 60, BRUISE)
        im.line(112, 59, 125, 55, BRUISE)
        for y in (53, 60, 67):
            im.rect(85, y, 2, 2, BRUISE)
        im.line(59, 75, 72, 75, CLOTH)
        im.line(95, 74, 105, 74, ROSE)
    else:
        im.poly([(32, 22), (61, 9), (99, 9), (130, 26), (125, 78), (38, 80)], CLOTH, INK)
        im.poly([(41, 20), (61, 14), (81, 21), (100, 13), (121, 24), (118, 76),
                 (76, 78), (44, 73)], BRUISE, ROSE)
        im.poly([(62, 15), (77, 23), (87, 44), (82, 72), (106, 77), (119, 74),
                 (121, 24), (101, 14)], ROSE, CLOTH)
        im.line(59, 20, 51, 66, CLOTH, 2)
        im.line(72, 25, 73, 72, INK, 2)
        im.line(76, 26, 78, 67, CLOTH)
        im.line(111, 23, 105, 72, CLOTH, 2)
        im.line(91, 21, 98, 26, BRUISE, 2)
        im.line(93, 22, 98, 24, PINK_LIGHT)
        stitches(im, [(70 + (y > 48), y) for y in range(29, 61, 4)], TUBE)
        stitches(im, [(74 + (y > 48), y) for y in range(42, 72, 4)], PINK)
        im.line(48, 70, 69, 74, ROSE)
    if not view:
        # Brushed wool crushes at the elbows; the hand-set sleeve has a roped head.
        wash(im,[(46,24),(52,22),(62,22),(54,26),(45,40)],CLOTH,ROSE)
        wash(im,[(75,47),(69,54),(66,72),(60,76),(70,74)],ROSE,CLOTH)
        wash(im,[(84,56),(91,51),(94,52),(87,73),(83,77)],CLOTH,BRUISE)
        stroke(im,[(41,48),(46,45),(49,45)],ROSE)
        stroke(im,[(113,48),(119,48),(123,51)],CLOTH)
        im.ellipse(58,19,2,1,PINK_LIGHT)
        im.line(54,34,59,38,BRUISE)
        # A small oval bruise in the nap where a brooch used to sit. The
        # pressure mark stays matte inside the brighter rolled lapel.
        im.poly([(88,31),(91,27),(97,26),(99,28),(97,31),
                 (92,34),(89,34)],CLOTH)
        stroke(im,[(89,31),(91,28),(96,27)],BRUISE)
        stroke(im,[(92,33),(96,31),(98,29)],PINK_LIGHT)
        # Laying one sleeve over the skirt breaks the display-dummy symmetry.
        im.poly([(117,46),(124,48),(128,55),(125,61),(109,68),
                 (95,70),(91,61),(102,57)],CLOTH,BRUISE)
        im.poly([(94,61),(100,59),(103,67),(97,70),(93,68)],ROSE,BRUISE)
        stroke(im,[(104,61),(113,57),(120,57)],ROSE)
    else:
        # Satin breaks into long narrow highlights across the taken-in side seam.
        wash(im,[(88,28),(93,23),(105,19),(100,29),(91,43),(86,63)],ROSE,CLOTH)
        stroke(im,[(95,37),(100,27),(105,23)],PINK_LIGHT)
        stroke(im,[(52,51),(57,60),(65,68)],CLOTH)
        # A second folded seam ends in a short loose pink tail.
        stroke(im,[(73,50),(77,53),(80,52),(82,49),(81,47)],PINK)
        im.poly([(44,64),(54,59),(62,59),(71,62),(73,69),(60,71),
                 (48,70)],CLOTH,BRUISE)
        stroke(im,[(48,66),(58,64),(68,64)],ROSE)
        for x,y in ((76,32),(76,37),(77,42),(77,47)):
            im.line(x,y,x+2,y+1,ROSE)
    return counter(im)


def jacket(view, repaired=False):
    im = stage(WALL, {WALL: "302a35", WOOD: "594035", BRASS_DARK: "815b46", SKIN: "c59a76", BLUE: "7095aa"})
    if view < 2:
        im.poly([(65, 12), (96, 12), (115, 21), (132, 63), (115, 70), (107, 48),
                 (109, 77), (51, 77), (54, 49), (43, 70), (28, 64), (43, 22)], WOOD, INK)
        im.poly([(64, 15), (72, 23), (69, 71), (53, 73), (56, 47), (50, 35), (46, 23)], BRASS_DARK, INK)
        im.poly([(96, 16), (114, 22), (128, 60), (119, 64), (108, 46), (102, 31)], BRASS_DARK)
        im.poly([(57, 16), (80, 24), (100, 16), (92, 10), (67, 11)], INK, WOOD)
        im.line(45, 26, 40, 48, SKIN)
        im.line(115, 32, 121, 47, SKIN)
        im.line(50, 73, 108, 73, INK, 2)
        im.line(52, 76, 107, 76, SKIN)
        im.line(28, 62, 45, 67, INK, 2)
        im.line(115, 67, 130, 61, INK, 2)
        im.poly([(34, 55), (42, 56), (45, 61), (40, 63), (32, 61)], INK, BRASS_DARK)
        stitches(im, [(34, 58), (37, 58), (39, 59), (42, 60)], BLUE)
        if repaired:
            im.line(118, 57, 126, 54, INK, 2)
            stitches(im, [(117, 57), (120, 56), (122, 55), (125, 54)], BRASS)
        if view == 0:
            im.line(79, 26, 81, 75, INK, 2)
            im.line(80, 28, 82, 72, BRASS)
            im.rect(82, 36, 3, 6, BRASS)
            im.poly([(59, 25), (72, 33), (75, 44), (63, 39)], BRASS_DARK, INK)
            im.poly([(101, 24), (88, 34), (84, 44), (97, 38)], BRASS_DARK, INK)
            im.line(60, 53, 72, 56, SKIN, 2)
            im.line(89, 56, 100, 52, SKIN, 2)
            im.line(58, 56, 71, 59, INK, 2)
            im.line(89, 59, 101, 55, INK, 2)
        else:
            im.line(55, 30, 104, 30, INK, 2)
            im.line(57, 32, 102, 32, SKIN)
            im.line(60, 34, 59, 72, INK)
            im.line(100, 33, 103, 71, INK)
            im.poly([(92, 39), (103, 38), (105, 48), (96, 51), (91, 48)], BRASS_DARK, INK)
            stitches(im, [(93, 43), (96, 42), (100, 42), (103, 43), (96, 49)], SKIN)
        # Oiled leather catches a sharp band along the bent elbow and eases to
        # a narrow amber rub at the welt. The second cuff closes the torn edge.
        wash(im, [(47,23),(56,19),(52,27),(45,32),(38,49)], BRASS_DARK, SKIN)
        wash(im, [(112,26),(116,27),(126,49),(118,44),(114,36)], BRASS_DARK, WOOD)
        stroke(im, [(37,47),(44,45),(49,46)], WOOD)
        stroke(im, [(113,46),(119,48),(124,47)], INK)
        stroke(im, [(37,52),(43,49),(46,49)], BRASS)
        if view == 0:
            stroke(im,[(66,42),(69,44),(72,44)],BRASS)
            stroke(im,[(85,66),(89,62),(98,60)],BRASS_DARK)
        else:
            wash(im,[(61,35),(86,34),(94,36),(75,37),(64,44)],WOOD,BRASS_DARK)
            stroke(im,[(72,64),(81,67),(88,67)],BRASS_DARK)
        # Worn sleeve grain crosses the tubular shoulder. The waistband is
        # ribbed knit rather than a second strip of leather.
        for x in range(54,106,5):
            im.line(x,74,x-1,76,BRASS_DARK)
        im.poly([(54,19),(59,15),(68,13),(76,19),(70,18),(65,16),
                 (61,20),(57,24)],BRASS_DARK,WOOD)
        if view == 1:
            for x in range(60,102,4):
                im.line(x,31,x+1,31,BRASS)
        if repaired:
            im.poly([(113,56),(122,52),(129,54),(128,59),(117,63)], WOOD, INK)
            for x,y in ((116,57),(119,56),(122,55),(125,55)):
                im.line(x,y,x+2,y+3,IVORY)
        return counter(im)

    im.poly([(19, 78), (32, 17), (59, 6), (119, 9), (137, 23), (141, 80)], WOOD, INK)
    im.poly([(23, 78), (37, 21), (60, 10), (87, 16), (100, 15), (127, 24),
             (134, 78)], BRUISE, INK)
    im.poly([(24, 75), (41, 46), (44, 27), (60, 10), (64, 21), (59, 44),
             (62, 78)], CLOTH, BRUISE)
    im.poly([(121, 21), (132, 32), (135, 75), (124, 78), (116, 65)], CLOTH, INK)
    im.line(38, 27, 28, 66, SKIN, 2)
    im.line(66, 20, 77, 23, ROSE)
    im.line(66, 24, 62, 42, ROSE)
    im.line(64, 69, 74, 74, ROSE)
    im.line(77, 23, 77, 37, WALL, 2)
    im.line(128, 30, 134, 66, SKIN)
    if view == 2:
        im.poly([(74, 40), (115, 37), (115, 71), (73, 75)], CLOTH, INK)
        im.line(75, 41, 114, 39, ROSE)
        im.line(75, 46, 114, 44, BRUISE, 2)
        im.line(110, 46, 110, 69, BRUISE, 2)
        im.line(78, 71, 109, 68, ROSE)
        stitches(im, [(x, 72 - (x - 78) // 8) for x in range(78, 110, 4)], BRUISE)
    else:
        im.poly([(74, 43), (115, 39), (115, 72), (72, 76)], INK, CLOTH)
        if view == 3:
            im.poly([(80, 33), (111, 30), (113, 57), (83, 61)], IVORY, BRASS_DARK)
            im.poly([(83, 36), (108, 33), (110, 53), (86, 56)], BLUE, BLUE_DARK)
            im.rect(83, 43, 25, 3, GLASS)
            for x, y in ((90, 42), (98, 43), (103, 41)):
                im.ellipse(x, y, 2, 2, BRASS)
                im.rect(x - 2, y + 2, 5, 6, BLUE_DARK)
        else:
            im.line(78, 45, 111, 42, BRUISE)
            im.line(80, 48, 107, 47, BRUISE)
        im.poly([(73, 55), (114, 51), (116, 72), (72, 76)], CLOTH, BRUISE)
        im.line(75, 57, 113, 53, ROSE)
        im.line(78, 72, 112, 69, ROSE)
    # Seam allowance and its loose basting remain in every pocket state.
    wash(im,[(45,25),(55,19),(51,40),(49,52),(43,66)],CLOTH,ROSE)
    stroke(im,[(63,71),(66,67),(72,65)],BRUISE)
    # The pocket turns with the lining. Its tight fan of folds points into
    # the lower corner where the photograph rests, even after it is removed.
    im.poly([(118,28),(125,33),(130,58),(123,47),(119,43)],BRUISE)
    stroke(im,[(120,54),(119,61),(117,64)],ROSE)
    im.poly([(34,65),(40,56),(47,54),(45,63),(37,71)],BRUISE)
    if view == 2:
        stroke(im,[(79,54),(90,52),(102,53)],BRUISE)
        im.ellipse(79,45,2,2,BRASS_DARK)
        im.put(78,44,BRASS)
    elif view == 3:
        im.line(88,56,96,55,GLASS)
        im.put(107,32,IVORY)
    else:
        # Pressure left a pale print the exact width of the missing photograph.
        stroke(im,[(80,51),(81,46),(90,45)],CLOTH)
        stroke(im,[(103,45),(110,44),(111,48)],CLOTH)
    return counter(im)


def photograph(view):
    im = stage(BLUE_DARK, {BLUE_DARK: "2b4148", BLUE: "698d91", GLASS: "b2c5b9", IVORY: "eddebc", BRASS: "c79d74"})
    paper = [(23,21),(114,10),(127,12),(135,66),(116,73),(43,82),
             (30,80),(21,66)]
    im.poly(paper,IVORY,INK)
    im.poly([(22,62),(33,66),(39,78),(31,78)],BRASS,BRASS_DARK)
    if not view:
        # The negative is rotated on the enlarger, but the pool edge and the
        # architecture share a vanishing point inside the photograph.
        im.poly([(29,26),(119,15),(129,63),(38,75)],BLUE,BRASS_DARK)
        im.poly([(30,27),(118,16),(122,33),(35,47)],BLUE_DARK)
        for x,y in ((36,29),(55,26),(75,24),(95,21)):
            im.poly([(x,y),(x+15,y-2),(x+16,y+7),(x+3,y+9)],GLASS)
            im.line(x+8,y-1,x+9,y+7,BLUE_DARK)
            im.line(x+1,y+5,x+16,y+3,BLUE)
        stroke(im,[(34,41),(111,32),(122,32)],GLASS)
        im.poly([(35,48),(121,36),(124,46),(38,62)],GREEN)
        im.poly([(37,62),(125,48),(128,61),(39,73)],BLUE_DARK)
        # Five people. A cap comes down over the back man's left ear. A friend
        # bends one knee on the coping, another shields her eyes from the flash.
        im.ellipse(56,41,3,4,BRASS)
        im.line(54,38,58,38,WOOD)
        im.poly([(53,45),(58,45),(62,54),(59,58),(52,58),(49,54)],PIPE)
        stroke(im,[(53,48),(48,50),(47,53)],BRASS,2)
        im.ellipse(73,37,3,4,IVORY)
        im.line(70,34,74,33,NAVY)
        im.poly([(68,41),(74,40),(80,46),(78,52),(69,54),(66,48)],BRASS_DARK)
        stroke(im,[(69,43),(67,47),(59,46)],BRASS,2)
        im.ellipse(99,32,4,5,BRASS)
        im.poly([(94,32),(94,29),(97,26),(102,27),(104,29),(98,29),(96,34)],NAVY)
        im.put(101,32,WOOD)
        im.poly([(94,38),(101,37),(109,44),(108,50),(98,51),(92,46)],PIPE)
        im.line(94,38,91,42,IVORY,2)
        im.ellipse(84,44,4,4,BRASS)
        im.poly([(79,42),(80,39),(85,38),(88,40),(86,41),(82,41),(81,44)],WOOD)
        im.poly([(79,49),(84,47),(90,50),(92,59),(77,61),(75,57)],CLOTH)
        stroke(im,[(87,51),(92,47),(89,44)],IVORY,2)
        im.ellipse(113,42,3,3,IVORY)
        im.line(111,39,115,40,BRASS_DARK)
        im.poly([(110,45),(116,45),(120,54),(111,56),(108,53)],BLUE_DARK)
        stroke(im,[(113,55),(108,57),(106,64)],GLASS,2)
        stroke(im,[(119,53),(121,59),(117,63)],BRASS,2)
        # The closer lane rope goes alternately bright and dark, tapering
        # toward the corner. These interruptions read as water even in print.
        im.line(41,68,121,53,BLUE)
        for x,y in ((43,67),(53,65),(63,63),(73,61),(89,58),(99,56)):
            im.line(x,y,x+4,y-1,GLASS)
        im.line(55,68,63,67,BLUE)
        im.line(86,62,96,60,GLASS)
        # Pool ladder goes under the lane rope with two pale reflected feet.
        stroke(im,[(120,51),(120,45),(122,43),(124,44),(125,50)],GLASS)
        im.line(120,48,124,47,BLUE_DARK)
        im.line(120,52,125,51,IVORY)
        im.line(113,60,118,59,BLUE)
        im.put(119,59,GLASS)
    else:
        im.poly([(32,26),(118,16),(127,63),(113,67),(40,75)],IVORY,BRASS)
        # A black margin on the almost illegible lab stamp shows where an
        # earlier card was glued across the print.
        im.label(56,65,"POOL 03",BRASS)
        stroke(im,[(112,57),(118,58),(121,64),(117,66)],BRASS)
        im.line(44,58,115,49,BRASS)
        im.line(45,61,116,52,BRASS)
        im.label(46,34,"WED,",BRASS_DARK,2)
        im.label(84,30,"NOT",BRASS_DARK)
        im.label(84,40,"THURS",BRASS_DARK)
        stroke(im,[(48,48),(61,47),(76,44)],BRASS_DARK)
        im.line(70,54,110,48,BRASS)
        # The adhesive lines and yellowing corners belong to a pulled-off mount.
        for x,y in ((32,30),(34,35),(114,60),(120,58)):
            im.line(x,y,x+3,y-2,BRASS)
        im.poly([(25,24),(40,22),(35,26),(29,32)],BRASS)
        im.line(28,26,32,25,IVORY)
    stroke(im,[(23,65),(30,67),(36,73)],BRASS_DARK)
    return counter(im)


def lighter(view):
    im = stage(BRASS_DARK, {BRASS_DARK: "614b39", BRASS: "b29959", IVORY: "f1dcb1"})
    if view == 0:
        im.poly([(55, 30), (65, 16), (94, 16), (107, 21), (110, 64), (99, 75),
                 (67, 75), (54, 68)], BRASS, INK)
        im.poly([(95, 17), (106, 21), (109, 65), (99, 74), (94, 68)], BRASS_DARK, INK)
        im.poly([(57, 31), (66, 20), (94, 19), (93, 32), (58, 35)], IVORY, BRASS_DARK)
        im.line(57, 35, 96, 32, INK, 2)
        im.line(57, 37, 94, 35, IVORY)
    elif view == 1:
        im.poly([(49, 20), (118, 24), (128, 52), (120, 68), (60, 74),
                 (34, 58), (35, 38)], BRASS, INK)
        im.poly([(45, 32), (112, 31), (121, 50), (107, 58), (52, 63),
                 (39, 54)], IVORY, BRASS_DARK)
        im.poly([(52, 36), (111, 34), (117, 49), (103, 55), (54, 60),
                 (43, 52)], BRASS, BRASS_DARK)
        im.line(53, 39, 110, 37, IVORY)
        im.line(52, 61, 106, 56, BRASS_DARK)
        im.line(62, 70, 117, 65, BRASS_DARK)
        im.line(34, 50, 47, 60, INK)
        im.label(64, 41, "R.", BRASS_DARK, 2)
        im.line(81, 48, 94, 46, IVORY)
        im.line(84, 45, 100, 43, BRASS_DARK)
        im.line(86, 43, 94, 42, BRASS)
        # A recessed screw angles into the rolled foot beside the stamping.
        im.ellipse(54,48,5,4,BRASS_DARK)
        im.ellipse(54,47,4,3,IVORY)
        im.line(52,49,56,45,BRASS_DARK)
        im.line(56,47,61,45,IVORY)
        im.line(93,48,103,46,BRASS_DARK)
        for x,y in ((57,54),(61,54),(104,40)):
            im.line(x,y,x+3,y-1,BRASS_DARK)
        return counter(im)
    else:
        im.poly([(55, 49), (63, 44), (94, 44), (108, 51), (109, 66), (99, 76),
                 (67, 76), (54, 68)], BRASS, INK)
        im.poly([(57, 21), (46, 14), (27, 22), (22, 34), (43, 46), (57, 42)], BRASS, INK)
        im.poly([(27, 25), (44, 19), (53, 25), (53, 39), (44, 43), (26, 34)], BRASS_DARK, IVORY)
        im.line(51, 39, 61, 48, INK, 3)
        im.poly([(60, 45), (65, 28), (83, 27), (92, 35), (91, 46)], BRASS, INK)
        im.rect(65, 30, 17, 15, IVORY)
        for x, y in ((68, 32), (75, 32), (65, 39), (72, 39), (79, 39)):
            im.ellipse(x, y, 1, 1, BRASS_DARK)
        im.ellipse(89, 39, 5, 6, INK)
        im.line(90, 35, 91, 42, IVORY)
        if view == 3:
            im.poly([(70, 28), (66, 20), (70, 13), (69, 7), (76, 12), (81, 19),
                     (80, 23), (76, 29)], BRASS, IVORY)
            im.poly([(72, 28), (71, 23), (75, 17), (77, 23), (75, 28)], IVORY)
            im.put(85, 18, IVORY)
            im.put(84, 14, BRASS)
        im.line(55, 48, 96, 47, IVORY)
        im.line(99, 48, 102, 69, BRASS_DARK, 2)
    im.line(59, 49, 57, 65, IVORY, 2)
    im.poly([(95, 53), (100, 55), (99, 63), (94, 64), (91, 58)], BRASS_DARK)
    im.line(94, 63, 100, 61, IVORY)
    im.line(66, 69, 91, 69, BRASS_DARK)
    im.line(73, 61, 79, 62, BRASS_DARK)
    im.put(82, 58, IVORY)
    # Fine machining bands reflect on the case; the ding interrupts the stripe.
    wash(im,[(66,38),(77,36),(80,38),(70,65),(65,66)],BRASS,IVORY)
    stroke(im,[(57,66),(62,70),(72,72)],BRASS_DARK)
    # The knuckle sticks out of the silhouette on both sides of the hinge.
    if view == 0:
        im.poly([(53,29),(57,29),(58,40),(56,44),(52,44)],BRASS_DARK,INK)
        for y in (31,35,39):
            im.line(53,y,56,y-1,IVORY)
    if view > 1:
        for x,y in ((50,38),(53,40),(56,42)):
            im.ellipse(x,y,2,2,BRASS_DARK)
            im.put(x-1,y-1,IVORY)
        im.line(67,44,80,44,BRASS_DARK)
        for y in (36,39,42):
            im.line(87,y,91,y-2,BRASS)
        if view == 3:
            im.line(53,40,49,40,IVORY)
            im.line(70,29,76,28,PEARL)
    return counter(im)


def flowers(view):
    im = stage(BRUISE, {BRUISE: "453541", PINK: "c65275", ROSE: "db8695", PINK_LIGHT: "f4b8ae", IVORY: "ddd0aa"})
    if view in (0, 2):
        # Cut stems show through the torn paper; loosened petals break the silhouette.
        for i, (x, y) in enumerate(((56, 24), (67, 15), (79, 28), (87, 15), (105, 24), (112, 32))):
            im.line(x, y, 81, 74, GREEN, 2)
            cx, cy = ((x + 82) // 2, (y + 74) // 2)
            im.poly([(cx, cy), (cx - 9, cy - 6), (cx - 7, cy - 11), (cx + 2, cy - 3)], PIPE)
            colors = (IVORY, BRASS, IVORY, TUBE, IVORY, BRASS) if view == 2 else (ROSE, PINK, PEARL, ROSE, PINK_LIGHT, ROSE)
            petal = colors[i]
            for dx, dy, rx, ry in ((0, -3, 4, 4), (5, 1, 4, 3), (0, 4, 3, 4), (-5, 1, 4, 3)):
                im.ellipse(x + dx, y + dy, rx, ry, petal)
            im.ellipse(x, y + 1, 2, 2, BRASS)
        im.poly([(43, 27), (65, 43), (79, 38), (103, 42), (116, 31), (95, 65),
                 (86, 72), (73, 73), (59, 57)], IVORY, BRASS_DARK)
        im.poly([(43, 27), (62, 43), (77, 67), (84, 71), (70, 67), (59, 57)], BRASS)
        im.poly([(114, 35), (97, 59), (88, 69), (80, 66), (87, 50)], BRASS)
        im.line(62, 47, 72, 51, GREEN)
        im.line(69, 49, 75, 58, GREEN)
        im.line(92, 49, 105, 45, BRUISE)
        im.line(77, 58, 91, 54, GREEN)
        im.line(76, 70, 89, 68, WOOD, 2)
        im.line(79, 71, 74, 77, WOOD)
        im.line(82, 70, 86, 76, WOOD)
    else:
        im.poly([(30, 26), (67, 11), (125, 19), (138, 56), (113, 71), (73, 75),
                 (28, 62)], IVORY, BRASS_DARK)
        im.line(64, 13, 70, 74, BRASS, 2)
        im.line(117, 20, 111, 71, BRASS)
        im.line(31, 43, 130, 34, BRASS)
        im.line(34, 52, 125, 47, BRASS)
        for pts, color in (
            ([(37, 30), (53, 33), (65, 32), (82, 24), (107, 25)], GREEN),
            ([(38, 41), (60, 40), (86, 57), (100, 59)], BRUISE),
            ([(43, 55), (58, 54), (70, 47), (80, 34), (103, 36)], BLUE),
        ):
            for (x, y), (x2, y2) in zip(pts, pts[1:]):
                im.line(x, y, x2, y2, color, 2)
            for x, y in pts:
                im.ellipse(x, y, 2, 2, color)
                im.put(x, y, IVORY)
        im.poly([(91, 41), (125, 35), (128, 59), (103, 66), (94, 59)], PEARL, WOOD)
        im.label(96,43,"EGGS",WOOD)
        im.label(110,48,"SOAP",WOOD)
        im.label(98,53,"PEARS",WOOD)
        im.label(105,59,"PEARS",BRASS_DARK)
        for x, y in ((26, 57), (133, 68), (116, 11)):
            im.ellipse(x, y, 4, 2, ROSE)
            im.put(x + 1, y - 1, PINK_LIGHT)
    if view in (0,2):
        # Tissue is pleated around six separately folded paper heads. Friday's
        # fresh bunch has yellow florets and broad dark leaves.
        for x,y in ((56,24),(67,15),(79,28),(87,15),(105,24),(112,32)):
            stroke(im,[(x-5,y+2),(x-2,y+2),(x,y-1)],CLOTH if view==0 else BRASS_DARK)
            im.line(x+1,y-3,x+3,y-5,PINK_LIGHT if view==0 else IVORY)
        if view == 0:
            # Two hand-folded corollas face the viewer, two show the dark
            # open throat from the side. Their creases meet at a paper knot.
            for x,y in ((56,24),(87,15)):
                im.poly([(x-7,y+2),(x-9,y-3),(x-4,y-5),(x,y-2),
                         (x+4,y-5),(x+8,y-3),(x+5,y+1),(x+2,y+5)],PINK,CLOTH)
                stroke(im,[(x-6,y-3),(x-2,y),(x,y+3),(x+4,y-2)],PINK_LIGHT)
            for x,y in ((67,15),(105,24)):
                im.poly([(x-6,y+1),(x-5,y-5),(x-2,y-6),(x+1,y-2),
                         (x+7,y-4),(x+5,y+2),(x,y+4)],ROSE,CLOTH)
                im.line(x-4,y-3,x+1,y+1,PINK_LIGHT)
        else:
            # The Friday bouquet is fresh: thin ray petals circle dark disks,
            # with a bent blade of grass passing the taller head.
            for x,y in ((57,23),(68,14),(89,14),(104,23)):
                for dx,dy in ((-6,-2),(-3,-5),(1,-6),(4,-4),(6,-1),(4,3),(0,5),(-4,3)):
                    im.line(x+dx//2,y+dy//2,x+dx,y+dy,IVORY,2)
                im.ellipse(x,y,3,2,BRASS_DARK)
                im.line(x-1,y-1,x+1,y-1,BRASS)
            stroke(im,[(84,37),(88,26),(96,14),(103,10)],GREEN)
        stroke(im,[(50,38),(63,48),(68,57)],BRASS_DARK)
        stroke(im,[(92,51),(85,61),(82,66)],BRASS_DARK)
        stroke(im,[(82,72),(91,75),(95,72)],GREEN)
        if view==2:
            im.poly([(61,35),(49,29),(45,20),(55,24)],GREEN,PIPE)
            im.poly([(99,34),(117,16),(117,23),(109,32)],TUBE,PIPE)
    else:
        im.line(36,37,48,34,BRASS)
        stroke(im,[(73,17),(79,21),(84,20)],BRASS)
        im.label(102,25,"4",BRASS_DARK)
        im.line(43,64,54,62,BRASS)
    return counter(im)


def ornament(view):
    im = stage(PINK_DARK, {PINK_DARK: "291d2b", PINK_LOW: "78395c", PINK: "ce638b", PINK_LIGHT: "ffc3ce"})
    if view == 0:
        body = [(48, 43), (53, 25), (68, 13), (88, 11), (106, 22), (114, 40),
                (111, 56), (98, 68), (66, 68), (54, 59)]
        im.poly(body, PINK_LOW, PINK)
        im.poly([(52, 39), (59, 25), (72, 16), (88, 15), (101, 24), (109, 39),
                 (108, 48), (99, 44), (92, 31), (72, 34), (59, 42)], PINK)
        im.poly([(55, 41), (64, 25), (72, 20), (84, 18), (75, 24), (67, 30), (61, 40)], PINK_LIGHT)
        im.poly([(55, 47), (62, 59), (93, 61), (106, 55), (98, 68), (67, 68), (53, 59)], PINK)
        im.line(66, 66, 97, 66, PINK_LIGHT)
        im.rect(56, 58, 8, 7, PINK_DARK)
        im.line(55, 61, 62, 61, PINK_LIGHT)
        im.label(70, 50, "VESPER", PINK)
        for cx, cy, r in ((68, 40, 3), (93, 31, 2), (83, 44, 2), (101, 48, 3)):
            im.ellipse(cx, cy, r, r, PINK_LOW)
            im.put(cx - 1, cy + 1, PINK_LIGHT)
    elif view == 1:
        # The bent caustic breaks at the joint between two boards. Its thin
        # branches leave the ledge visible through the transmitted light.
        im.line(20,72,146,66,BRUISE)
        im.poly([(50,61),(71,53),(88,56),(99,61),(113,62),(129,68),(118,69),
                 (109,66),(102,66),(88,63),(74,62),(57,69),(44,70)],PINK_LOW)
        stroke(im,[(54,65),(66,60),(76,59),(88,61),(97,64),(108,64),(119,67)],PINK)
        stroke(im,[(49,70),(57,69),(61,67)],PINK)
        stroke(im,[(74,65),(84,64),(89,65)],PINK_LIGHT)
        im.poly([(51, 46), (64, 23), (87, 13), (111, 18), (117, 32), (109, 46),
                 (92, 59), (60, 62), (49, 58)], PINK, PINK_DARK)
        im.poly([(52, 46), (64, 23), (87, 13), (109, 18), (95, 21), (80, 25),
                 (69, 39), (62, 53)], PINK_LIGHT)
        im.poly([(64, 53), (76, 38), (97, 31), (112, 29), (106, 43),
                 (92, 57), (63, 60)], PINK_LOW)
        im.line(66, 57, 92, 53, PINK_LIGHT)
        im.line(92, 53, 108, 42, PINK_LIGHT)
        im.line(54, 57, 61, 57, PINK_LIGHT)
        for cx, cy, r in ((81, 35, 3), (94, 48, 2), (103, 35, 3), (70, 49, 2)):
            im.ellipse(cx, cy, r, r, PINK)
            im.put(cx - 1, cy, PINK_LIGHT)
    else:
        im.poly([(27, 36), (47, 20), (107, 16), (130, 26), (139, 44), (131, 61),
                 (107, 72), (45, 75), (33, 66), (23, 54)], PINK, PINK_DARK)
        im.poly([(30, 38), (49, 24), (106, 20), (126, 30), (135, 43), (124, 57),
                 (105, 62), (58, 67), (43, 63), (28, 52)], PINK_LOW, PINK_LIGHT)
        im.line(47, 63, 67, 61, PINK)
        im.line(67, 61, 105, 59, PINK)
        im.line(113, 26, 126, 35, PINK)
        im.line(38, 54, 43, 61, PINK_LIGHT, 2)
        im.line(44, 60, 47, 69, PINK_DARK, 2)
        im.label(52, 33, "VESPER", PINK, 2)
        im.label(66, 50, "SINCE 63", PINK)
        im.rect(68, 39, 5, 3, PINK_LOW)
        im.rect(84, 42, 3, 2, PINK_LOW)
        im.rect(94, 50, 2, 3, PINK_LOW)
        im.put(123, 48, PINK_LIGHT)
        im.put(123, 51, PINK_LIGHT)
    if view == 0:
        # The room is held upside-down in the acrylic. Bubbles have a lit
        # bottom lip and the old casting line stops at the chipped corner.
        stroke(im,[(64,44),(68,42),(76,43),(83,41),(94,41),(100,44)],PINK_LOW)
        stroke(im,[(63,48),(67,46),(79,47)],PINK)
        # A broad trapped air meniscus has a pale lip, a dark floor, and
        # two satellites. It interrupts the reflected room line.
        stroke(im,[(66,43),(70,38),(77,36),(85,37),(90,40)],PINK_LOW)
        stroke(im,[(69,44),(76,46),(83,45)],PINK_LIGHT)
        im.line(74,20,87,17,PINK_LIGHT)
        im.line(98,59,105,55,PINK_LOW)
        # A second refraction immediately below the largest air pocket bends
        # the edge of the reflected counter in the opposite direction.
        stroke(im,[(61,43),(65,42),(71,45),(78,47),(87,46),(96,42)],PINK)
        stroke(im,[(68,41),(73,39),(79,39)],PINK_LIGHT)
        stroke(im,[(94,26),(99,28),(103,32)],ROSE)
    elif view == 1:
        stroke(im,[(59,51),(67,34),(83,21)],PINK)
        stroke(im,[(93,63),(103,65),(110,65)],PINK_LIGHT)
        # A narrow inverted reflection of the coat rack stretches through
        # the angled face, then separates into two streaks on the desk.
        stroke(im,[(74,45),(82,41),(89,39),(98,40),(104,37)],PINK)
        stroke(im,[(82,41),(84,35),(88,31)],PINK)
        stroke(im,[(89,39),(91,34),(94,32)],PINK_LIGHT)
        stroke(im,[(66,68),(73,65),(77,65)],PINK)
        stroke(im,[(99,67),(106,67),(115,70),(123,71)],PINK_LOW)
        im.line(97,62,104,64,PINK_LOW)
    else:
        stroke(im,[(51,27),(70,24),(94,23)],PINK)
        stroke(im,[(75,63),(95,61),(116,52)],PINK)
        im.line(46,63,50,64,PINK_LIGHT)
        # The original wet-grind left a matte foot, interrupted where the chip
        # runs across two facets. One corner of the stamp has rubbed clean.
        im.poly([(33,55),(45,61),(52,65),(49,70),(38,65)],PINK,PINK_LOW)
        im.poly([(36,59),(42,61),(46,65),(43,67),(37,63)],PINK_DARK)
        im.line(37,59,43,62,PINK_LIGHT)
        stroke(im,[(112,62),(122,58),(130,52)],PINK_LIGHT)
        im.line(97,50,99,51,PINK_LOW)
    return counter(im)


def ordinary_coat(view):
    if view == 0:
        # Ella's soft wrap coat. One loose sleeve turns the satin back toward us.
        im = stage(BRUISE, {BRUISE: "493747", CLOTH: "916b85", ROSE: "cba2b5"})
        im.poly([(62,14),(75,10),(92,12),(105,18),(116,21),(122,32),
                 (132,53),(124,61),(111,65),(103,50),(111,75),(84,80),
                 (45,75),(54,49),(44,62),(28,55),(39,33),(47,22)], CLOTH, INK)
        im.poly([(47,25),(60,18),(63,22),(53,37),(44,51),(36,55),(32,52)],
                ROSE)
        im.poly([(62,15),(69,10),(77,16),(87,24),(78,34),(60,52),
                 (51,48),(68,29),(59,25)],ROSE,BRUISE)
        im.poly([(96,16),(104,21),(99,31),(93,34),(81,47),(68,55),
                 (73,41),(90,19)],ROSE,BRUISE)
        im.poly([(58,53),(75,51),(92,53),(90,72),(79,78),(71,70),
                 (63,75),(49,72)],ROSE)
        im.poly([(103,48),(115,48),(121,43),(128,54),(111,63)],BRUISE,INK)
        stroke(im,[(108,52),(116,52),(123,48)],ROSE,2)
        stroke(im,[(33,53),(40,56),(45,54)],PINK_LIGHT)
        im.poly([(54,46),(69,49),(94,46),(101,44),(104,48),(77,54),
                 (59,52)],BRUISE,INK)
        im.poly([(88,47),(95,45),(101,48),(98,51),(92,51),(98,64),
                 (93,66),(87,51),(79,57),(77,55)],CLOTH,BRUISE)
        stroke(im,[(53,70),(64,72),(70,69)],CLOTH)
        stroke(im,[(83,75),(89,67),(91,63)],BRUISE)
        im.line(67,17,73,21,PINK_LIGHT)
        im.poly([(41,50),(51,44),(55,41),(62,43),(60,50),(49,57),
                 (41,57),(35,54)],CLOTH,BRUISE)
        im.line(47,51,55,46,ROSE)
        stroke(im,[(87,50),(91,56),(93,69),(88,72),(85,60)],BRUISE)
        im.line(89,56,91,63,ROSE)
    elif view == 1:
        # Cropped drill jacket, storm placket, high outside pocket and heavy cuff.
        im = stage(PIPE, {PIPE: "334b48", GREEN: "678676", TUBE: "ccca9e"})
        im.poly([(49,20),(68,13),(92,12),(111,18),(117,23),(122,47),
                 (130,57),(124,66),(110,67),(104,51),(105,71),(93,75),
                 (56,72),(48,66),(49,49),(43,61),(26,55),(32,39)],GREEN,INK)
        im.poly([(49,23),(58,18),(66,19),(65,25),(47,29),(38,44),(32,47)],
                TUBE)
        im.poly([(71,13),(84,14),(94,11),(102,18),(90,30),(82,24),(70,30),
                 (59,22)],PIPE,INK)
        im.line(66,20,74,24,TUBE)
        im.poly([(80,26),(86,26),(87,68),(81,69)],PIPE,INK)
        for y in (32,46,58,66):
            im.put(84,y,TUBE)
        im.poly([(54,34),(72,32),(74,46),(68,50),(54,48)],PIPE,INK)
        im.poly([(53,33),(73,31),(74,36),(64,39),(53,38)],GREEN,PIPE)
        im.line(59,31,60,40,BRASS,2)
        im.put(59,30,IVORY)
        im.poly([(90,34),(101,32),(103,39),(93,41)],TUBE,PIPE)
        im.line(94,37,100,35,PIPE)
        im.poly([(105,43),(116,44),(122,57),(114,61),(109,53)],PIPE)
        for pts in ([(30,48),(42,53),(46,52)],[(109,54),(117,54),(123,50)]):
            stroke(im,pts,TUBE,3)
        stroke(im,[(56,68),(79,70),(94,69),(103,66)],PIPE,3)
        stroke(im,[(62,61),(70,58),(76,58)],PIPE)
        im.line(113,60,117,60,TUBE)
        im.poly([(56,54),(65,50),(73,51),(74,58),(69,62),(57,61)],GREEN,PIPE)
        im.line(57,55,70,53,TUBE)
        for x,y in ((51,26),(53,25),(96,45),(100,44)):
            im.line(x,y,x+2,y+2,PIPE)
    else:
        # Rain cape. Deep hood, narrow shoulders, a flared tail and taped seams.
        im = stage(BLUE_DARK, {BLUE_DARK: "344653", BLUE: "6693aa", GLASS: "b1d2d0"})
        im.poly([(64,20),(63,15),(68,7),(82,5),(92,7),(98,16),(96,21),
                 (109,27),(115,37),(123,51),(135,64),(124,70),(111,56),
                 (119,75),(105,79),(87,80),(70,75),(45,78),(48,63),
                 (37,70),(26,62),(40,43),(46,30)],BLUE,NAVY)
        im.poly([(68,18),(69,12),(77,8),(86,9),(94,16),(92,22),(82,28),
                 (72,24)],NAVY,GLASS)
        im.poly([(73,18),(77,13),(83,12),(89,17),(89,21),(83,24),(76,23)],
                BLUE_DARK)
        im.poly([(48,32),(62,24),(72,25),(71,31),(58,34),(50,51),(35,62),
                 (31,61)],GLASS)
        im.poly([(92,27),(104,29),(108,34),(113,50),(103,43),(99,35)],
                GLASS)
        im.poly([(73,33),(81,28),(77,46),(72,70),(58,74),(64,61)],GLASS)
        im.poly([(93,38),(98,44),(100,67),(110,74),(100,76),(95,71)],
                BLUE_DARK)
        stroke(im,[(81,28),(80,43),(83,74)],NAVY)
        stroke(im,[(65,27),(71,31),(73,39)],BRASS)
        stroke(im,[(92,24),(87,29),(91,36)],BRASS)
        for x,y in ((82,37),(82,49),(83,62),(64,39),(91,37)):
            im.put(x,y,IVORY)
        stroke(im,[(48,73),(56,75),(70,72),(83,77),(89,77)],BLUE_DARK)
        stroke(im,[(102,53),(111,61),(118,64)],GLASS)
        im.poly([(51,33),(65,26),(69,27),(64,33),(60,38),(52,40)],BLUE)
        stroke(im,[(43,51),(47,50),(52,47)],BLUE_DARK)
        for x,y in ((56,41),(51,47),(103,42)):
            im.line(x,y,x+1,y-2,GLASS)
    return counter(im)


def umbrella():
    im = stage(WALL, {WALL: "312c38", PIPE: "365953", GREEN: "688e79", TUBE: "cdd7a6", BRASS: "b59c74"})
    # The collapsed ribs gather in an uneven taper below a curved wood handle.
    im.line(79, 41, 111, 23, INK, 6)
    im.line(80, 40, 113, 21, BRASS_DARK, 3)
    im.line(105, 25, 113, 20, BRASS)
    im.poly([(109, 22), (114, 17), (124, 18), (129, 26), (126, 34),
             (120, 34), (118, 30), (122, 25), (119, 22), (114, 25)], WOOD, INK)
    im.line(116, 18, 123, 18, SKIN)
    im.line(123, 19, 127, 25, SKIN)
    im.put(122, 30, PEARL)
    fabric = [(37, 65), (50, 53), (74, 32), (85, 28), (98, 37), (105, 49),
              (97, 53), (83, 56), (60, 65), (40, 71)]
    im.poly(fabric, PIPE, INK)
    im.poly([(39, 66), (62, 47), (78, 35), (85, 31), (92, 36),
             (75, 46), (54, 59)], GREEN)
    im.poly([(48, 64), (65, 56), (89, 47), (98, 46), (101, 49),
             (90, 54), (61, 65), (41, 70)], GREEN)
    im.line(42, 68, 81, 44, INK)
    im.line(54, 61, 85, 47, GREEN)
    im.line(53, 58, 74, 40, TUBE)
    im.line(79, 33, 84, 31, TUBE)
    im.poly([(64, 44), (73, 50), (80, 58), (70, 62), (62, 51), (58, 48)], GREEN, PIPE)
    im.line(64, 46, 78, 58, TUBE)
    im.line(61, 50, 71, 61, INK)
    im.rect(68, 53, 4, 4, PIPE)
    im.put(69, 54, TUBE)
    # Pale tape wraps the tip where it bent. A short metal tip protrudes.
    im.line(36, 67, 30, 72, INK, 3)
    im.line(30, 72, 25, 70, INK, 3)
    im.poly([(34, 66), (38, 67), (40, 70), (34, 74), (29, 71)], BRASS, BRASS_DARK)
    im.line(32, 70, 35, 72, IVORY)
    im.line(35, 68, 38, 70, IVORY)
    im.put(26, 70, GREEN)
    # Four ribs gather into one wet pleat. A bead remains on its taped ferrule.
    for pts in ([(43,63),(57,54),(68,48)],[(78,43),(88,36),(92,37)],
                [(82,53),(93,48),(99,47)]):
        stroke(im,pts,GREEN)
    stroke(im,[(37,74),(38,76),(41,75)],GLASS)
    im.line(116,19,121,20,BRASS)
    im.line(69,55,72,58,BRASS_DARK)
    # A cloth wrist loop hangs clear of the wooden crook.
    stroke(im,[(114,21),(110,16),(103,14),(100,16),(102,20),(112,23)],INK,2)
    stroke(im,[(110,17),(105,15),(101,16)],GREEN)
    # The bent ferrule rests under the inspection marker at the right.
    flat = im.pixels[:]
    im.pixels[:] = bytes([im.counter_color]) * len(flat)
    for x in range(im.width):
        target_x = 142 - x
        if not 0 <= target_x < im.width:
            continue
        for y in range(im.height):
            target_y = 102 - y + (50 - x) // 3
            if 0 <= target_y < im.height:
                im.pixels[target_y * im.width + target_x] = flat[y * im.width + x]
    return counter(im)


def net_tote():
    im = stage(BRUISE, {BRUISE: "3f303c", BRASS_DARK: "66503d", BRASS: "b89457", IVORY: "e8d6a0"})
    # Doubled handle keeps the repaired strap readable against the backdrop.
    im.ellipse(79, 32, 30, 25, INK)
    im.ellipse(79, 32, 28, 24, BRASS)
    im.ellipse(79, 32, 25, 21, BRUISE)
    im.ellipse(83, 32, 25, 24, INK)
    im.ellipse(83, 32, 23, 23, IVORY)
    im.ellipse(83, 32, 20, 20, BRUISE)
    im.poly([(59, 17), (64, 13), (68, 16), (70, 20), (65, 23), (60, 23)], IVORY, BRASS_DARK)
    im.line(61, 19, 67, 17, BRASS)
    im.line(66, 22, 71, 24, BRASS, 2)
    vertices = [(46, 39), (65, 34), (103, 36), (116, 42), (115, 61),
                (101, 75), (60, 75), (46, 60)]
    im.poly(vertices, BRUISE, INK)
    # Square knots and a pulled stitch give the weave an irregular lower edge.
    for row in range(8):
        y = 41 + row * 4
        trim = max(0, y - 58) // 2
        for x in range(50 + trim + 4 * (row % 2), 115 - trim, 8):
            for side in (-1, 1):
                im.line(x, y, x + side * 4, y + 4, BRASS)
            im.put(x, y, IVORY)
    im.line(46, 40, 64, 36, IVORY, 2)
    im.line(64, 36, 103, 37, IVORY, 2)
    im.line(103, 37, 115, 43, BRASS, 2)
    im.line(47, 58, 61, 75, BRASS, 2)
    im.line(61, 75, 100, 75, BRASS, 2)
    im.line(100, 75, 114, 61, BRASS, 2)
    im.line(103, 37, 117, 50, INK)
    im.poly([(110, 47), (121, 45), (125, 54), (122, 60), (114, 58)], BLUE, NAVY)
    im.put(119, 48, GLASS)
    im.line(115, 53, 121, 52, GLASS)
    im.line(116, 56, 119, 55, BLUE_DARK)
    # Twine swells at the bottom eyelets. One coarse knot hangs lower.
    for x,y in ((65,69),(74,70),(81,70),(89,69),(98,67)):
        stroke(im,[(x-2,y),(x,y+3),(x+2,y+1)],IVORY)
    stroke(im,[(83,74),(85,78),(89,78),(88,75)],BRASS)
    im.line(115,49,120,48,GLASS)
    stroke(im,[(73,36),(76,32),(81,31),(84,35),(80,37),(75,35)],IVORY,2)
    im.line(79,36,83,39,BRASS)
    # With the bag empty the middle mesh collapses into three bunched folds.
    for pts in ([(62,45),(70,53),(81,61),(93,65)],[(63,49),(72,56),(83,62),(91,63)],
                [(65,55),(72,58),(78,63),(85,65)]):
        stroke(im,pts,BRASS_DARK,2)
        stroke(im,[(x,y-1) for x,y in pts],BRASS)
    return counter(im)


def knit_scarf():
    im = stage(BLUE_DARK, {BLUE_DARK: "354455", BRUISE: "593742", CLOTH: "a65e70", ROSE: "df9aa0"})
    upper = [(36, 38), (55, 20), (90, 16), (110, 24), (117, 36), (112, 47),
             (80, 55), (63, 52), (69, 39), (91, 38), (94, 32), (84, 28),
             (62, 32), (49, 48)]
    im.poly(upper, CLOTH, INK)
    im.line(40, 38, 57, 23, ROSE, 2)
    im.line(57, 23, 85, 19, ROSE, 2)
    im.line(87, 19, 108, 26, ROSE)
    im.line(108, 26, 114, 32, ROSE)
    im.line(80, 53, 111, 45, BRUISE)
    im.poly([(50, 37), (70, 43), (67, 54), (51, 71), (38, 76),
             (22, 67), (28, 59)], CLOTH, INK)
    im.poly([(98, 40), (111, 42), (126, 56), (137, 65), (130, 75),
             (116, 77), (100, 64), (87, 57)], CLOTH, INK)
    im.line(28, 62, 42, 69, IVORY, 2)
    im.line(42, 69, 51, 64, IVORY, 2)
    im.line(110, 65, 122, 60, IVORY, 2)
    im.line(122, 60, 126, 58, IVORY, 2)
    for x, y in ((33, 56), (38, 51), (43, 47), (47, 57), (54, 53),
                 (104, 50), (110, 53), (115, 57), (117, 68), (124, 66)):
        im.line(x, y, x + 4, y + 2, ROSE)
        im.line(x, y + 2, x + 4, y + 4, BRUISE)
    for x, y, x2, y2 in ((25, 68, 21, 74), (29, 70, 26, 77), (33, 72, 30, 79),
                          (37, 75, 35, 78), (41, 74, 40, 80),
                          (118, 76, 116, 82), (122, 76, 121, 83),
                          (126, 75, 126, 82), (130, 74, 130, 77),
                          (133, 72, 136, 78)):
        im.line(x, y, x2, y2, ROSE)
    # A cable crosses over itself, changing direction as it drapes over the fold.
    for x,y in ((45,35),(51,29),(58,25),(67,23),(76,22),(86,21),(96,24)):
        stroke(im,[(x-2,y+3),(x+1,y),(x+5,y+1)],ROSE)
        im.line(x+1,y+2,x+5,y+3,BRUISE)
    for x,y in ((28,64),(33,66),(39,69),(116,62),(121,60)):
        im.line(x,y,x+1,y+3,BRUISE)
    stroke(im,[(30,77),(28,80),(25,80)],CLOTH)
    stroke(im,[(91,51),(87,53),(86,56),(89,57),(92,55)],ROSE)
    # The left tail rolls onto itself; its dark hollow stays open at the tip.
    im.poly([(23,64),(30,64),(38,68),(43,69),(44,73),(40,76),
             (35,77),(29,72),(22,70)],BRUISE,INK)
    stroke(im,[(23,65),(30,66),(37,70),(40,72),(39,75),(35,74)],ROSE,2)
    im.line(36,72,39,73,CLOTH)
    return counter(im)


def bike_helmet():
    im = stage(WALL, {WALL: "302b38", PIPE: "375451", GREEN: "779c8b", TUBE: "c3d5b4", CLOTH: "a95a79"})
    # Side-on shell with an open chin strap and moulded vent channels.
    im.ellipse(79, 68, 46, 9, INK)
    im.line(62, 51, 66, 73, BLUE_DARK, 3)
    im.line(66, 73, 86, 77, BLUE_DARK, 3)
    im.line(86, 77, 100, 55, BLUE_DARK, 3)
    im.line(72, 74, 82, 77, BLUE)
    im.rect(80, 75, 8, 5, INK)
    im.rect(83, 76, 5, 2, GLASS)
    im.poly([(36, 60), (37, 41), (49, 27), (64, 17), (87, 15), (107, 22),
             (126, 36), (132, 48), (121, 61), (92, 64), (75, 57), (61, 57),
             (50, 63)], PIPE, INK)
    im.poly([(39, 52), (45, 35), (61, 23), (83, 18), (104, 24), (118, 34),
             (123, 43), (112, 47), (90, 43), (70, 42), (54, 50)], GREEN)
    im.line(41, 46, 48, 34, TUBE)
    im.line(48, 34, 63, 24, TUBE)
    im.line(64, 24, 82, 20, TUBE)
    im.line(83, 21, 104, 26, GREEN)
    im.line(40, 57, 55, 55, NAVY, 3)
    im.line(55, 55, 71, 52, NAVY, 3)
    im.line(72, 53, 92, 59, NAVY, 3)
    im.line(92, 60, 123, 55, NAVY, 3)
    for x, y in ((59, 30), (72, 26), (86, 25)):
        im.poly([(x, y), (x + 9, y - 2), (x + 14, y), (x + 10, y + 2),
                 (x + 1, y + 4), (x - 2, y + 3)], INK)
        im.line(x + 1, y + 4, x + 11, y + 2, TUBE)
    im.poly([(94, 44), (111, 40), (122, 43), (119, 49), (98, 52)], CLOTH, BRUISE)
    im.line(101, 45, 113, 43, ROSE)
    im.line(115, 42, 111, 49, PIPE, 2)
    im.line(118, 45, 116, 49, GREEN)
    # Road rash follows the compound curve of the visor, not a frontal stripe.
    for x,y in ((46,46),(49,44),(52,43),(100,30),(104,31)):
        im.line(x,y,x+4,y-2,TUBE)
    stroke(im,[(44,52),(52,48),(64,46)],PIPE)
    im.line(93,56,110,54,BLUE)
    im.line(100,46,104,49,PINK_LIGHT)
    im.poly([(78,68),(86,67),(90,71),(87,78),(80,80),(76,77)],BLUE_DARK,NAVY)
    im.poly([(80,71),(85,70),(87,72),(85,75),(80,76)],GLASS)
    im.line(81,72,85,72,NAVY)
    im.line(82,75,81,78,BLUE)
    return counter(im)


def tool_case():
    im = stage(BLUE_DARK, {BLUE_DARK: "354555", BLUE: "66859a", GLASS: "b3c1bd", WOOD: "664337", SKIN: "c49576"})
    # A mismatched handle and the tape on the latch read from across the counter.
    im.poly([(59, 31), (63, 23), (91, 21), (103, 24), (106, 31), (101, 36),
             (95, 33), (94, 29), (70, 30), (66, 34)], WOOD, INK)
    im.line(66, 24, 92, 23, SKIN)
    im.line(96, 24, 101, 27, SKIN)
    im.poly([(29, 43), (46, 32), (110, 31), (132, 43), (135, 67),
             (126, 75), (39, 75), (27, 66)], BLUE, NAVY)
    im.poly([(30, 43), (46, 34), (110, 33), (130, 43), (120, 50),
             (40, 51)], BLUE_DARK, NAVY)
    im.line(43, 43, 118, 42, BLUE)
    im.line(45, 39, 112, 38, GLASS)
    im.poly([(120, 52), (131, 45), (134, 66), (126, 74), (120, 68)], BLUE_DARK, NAVY)
    im.rect(34, 53, 89, 3, NAVY)
    im.line(40, 58, 116, 58, BLUE_DARK)
    im.line(44, 70, 119, 69, BLUE_DARK)
    for x in (42, 106):
        im.rect(x, 48, 12, 16, NAVY)
        im.rect(x + 2, 49, 8, 12, BRASS_DARK)
        im.line(x + 3, 51, x + 8, 51, BRASS)
    im.poly([(42,51),(54,48),(57,52),(53,58),(43,59)],IVORY,BRASS)
    im.line(44,54,54,51,BRASS_DARK)
    im.line(49,56,54,54,BRASS)
    im.ellipse(65, 35, 3, 2, NAVY)
    im.ellipse(99, 34, 3, 2, NAVY)
    im.put(65, 35, BLUE)
    im.put(99, 34, GLASS)
    im.line(65, 62, 72, 63, GLASS)
    im.line(70, 64, 81, 64, BLUE_DARK)
    im.line(33, 62, 36, 67, GLASS)
    # Riveted corners, shallow ribs and a busted paper seal under the real latch.
    for x,y in ((34,58),(39,69),(119,65),(126,68)):
        im.ellipse(x,y,2,2,BLUE_DARK)
        im.put(x-1,y-1,GLASS)
    stroke(im,[(51,64),(57,67),(78,66)],BLUE_DARK)
    stroke(im,[(91,37),(106,36),(114,39)],BLUE)
    im.poly([(92,58),(101,58),(100,63),(96,65),(94,62)],IVORY,BRASS_DARK)
    im.line(96,60,99,60,BRASS_DARK)
    im.line(71,26,87,24,BRASS)
    # A steel guard folds around the vulnerable bottom corner of the case.
    for points in ([(29,59),(34,62),(36,66),(43,70),(42,73),(34,72),(29,67)],
                   [(118,69),(123,65),(130,63),(133,66),(128,72),(121,74)]):
        im.poly(points,BLUE_DARK,NAVY)
    im.line(31,63,36,67,GLASS)
    im.line(123,69,129,66,GLASS)
    im.put(37,70,IVORY)
    return counter(im)
