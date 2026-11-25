"""Native inspection plates for the belongings which pass through Ren's year."""

from art_inspection import counter, stage, stroke, wash
from art_primitives import (
    NAVY, BLUE_DARK, BLUE, GLASS, IVORY, BRASS, BRASS_DARK, INK, WALL,
    BRUISE, CLOTH, ROSE, GREEN, PIPE, TUBE, WOOD, SKIN, PINK_LIGHT, PEARL,
)


def folded_coat(shadow, wool, light, detail):
    im = stage(WALL, {WALL: "322d37", BLUE_DARK: "334958", BLUE: "7492a0", PIPE: "435249", GREEN: "788a72", CLOTH: "9d697a", ROSE: "d496a0"})
    # A folded back and second layer of hem carry the weight of the bundle.
    im.poly([(26, 56), (39, 39), (61, 26), (94, 17), (114, 28),
             (133, 48), (131, 64), (114, 70), (62, 77), (31, 72),
             (24, 66)], shadow, INK)
    im.line(33, 68, 62, 73, wool)
    im.line(62, 74, 92, 70, wool)
    im.poly([(26, 60), (31, 48), (42, 36), (64, 24), (72, 20),
             (86, 14), (96, 16), (100, 22), (109, 26), (118, 39),
             (114, 56), (83, 65), (54, 66), (33, 64)], wool, shadow)
    im.poly([(33, 47), (43, 39), (53, 33), (58, 34), (48, 40),
             (42, 46), (33, 50)], light)
    im.line(32, 52, 37, 49, shadow)
    im.poly([(72, 22), (82, 16), (92, 17), (97, 22), (91, 30),
             (79, 35), (67, 32)], shadow, INK)
    im.poly([(56, 30), (67, 23), (76, 21), (84, 19), (79, 27),
             (73, 30), (76, 33), (62, 41), (63, 34)], light, shadow)
    im.poly([(89, 19), (96, 18), (104, 24), (107, 31), (101, 30),
             (102, 35), (80, 43), (86, 32)], wool, shadow)
    im.line(91, 20, 97, 21, light)
    im.line(77, 34, 62, 56, shadow)
    im.ellipse(69, 46, 2, 2, shadow)
    im.put(69, 45, light)
    im.ellipse(63, 54, 2, 2, shadow)
    im.put(63, 53, light)
    im.poly([(36, 51), (52, 47), (53, 50), (37, 54)], shadow)
    im.line(38, 51, 49, 48, light)
    # One sleeve crosses the front; its cuff points into the foreground.
    im.poly([(110, 35), (118, 37), (130, 47), (135, 55), (133, 61),
             (124, 66), (92, 70), (73, 73), (60, 70), (57, 58),
             (66, 55), (84, 56), (103, 50)], shadow, INK)
    im.poly([(114, 38), (121, 42), (130, 51), (130, 56), (119, 61),
             (94, 64), (78, 67), (75, 58), (89, 58), (105, 51)], wool)
    im.poly([(88, 59), (106, 55), (120, 47), (116, 53),
             (106, 58), (97, 60)], light)
    im.line(112, 61, 125, 58, shadow)
    im.poly([(58, 58), (71, 55), (77, 58), (80, 68),
             (73, 72), (61, 70)], wool, shadow)
    im.line(61, 59, 71, 57, light)
    im.line(74, 60, 77, 67, shadow)
    if detail == "tag":
        im.poly([(75, 22), (88, 18), (93, 23), (80, 29)], IVORY, BRASS_DARK)
        im.line(79, 23, 86, 21, BRASS_DARK)
        im.line(81, 25, 88, 23, BRASS_DARK)
        im.put(70, 66, light)
    elif detail == "loop":
        # Its shadow falls behind the neckline. The opening is genuine.
        im.ellipse(86, 18, 10, 7, INK)
        im.ellipse(85, 17, 9, 6, BRASS)
        im.ellipse(85, 17, 6, 4, shadow)
        im.line(79, 14, 84, 12, IVORY)
        im.line(79, 21, 81, 24, BRASS_DARK, 2)
        im.line(90, 21, 91, 24, BRASS_DARK, 2)
    else:
        im.poly([(60, 66), (63, 61), (70, 60), (74, 65),
                 (73, 68), (64, 68)], shadow)
        for x, y in [(62,66), (65,65), (68,64), (71,63)]:
            im.line(x, y - 2, x + 3, y + 1, ROSE)
            im.put(x + 1, y + 2, light)
    if detail == "tag":
        # The lining is printed with the bus map. A former stop has been
        # crossed away. The outside still looks like an ordinary garment.
        im.poly([(76,29),(87,24),(94,23),(92,35),(80,40),(68,47)],GLASS,BLUE_DARK)
        stroke(im,[(75,39),(79,33),(86,34),(90,27)],BLUE_DARK)
        for x,y in ((79,33),(86,34),(90,27)):
            im.put(x,y,IVORY)
        im.line(84,32,87,35,BRASS_DARK)
        stroke(im,[(77,59),(89,60),(105,56)],BLUE)
        im.line(81,23,87,22,IVORY)
        im.line(59,68,69,70,BLUE)
        # Blue wool turns back to expose a wider patch of Ren's printed lining.
        im.poly([(32,56),(43,52),(54,50),(68,44),(61,55),(48,63),
                 (36,65)],GLASS,BLUE_DARK)
        stroke(im,[(36,60),(42,56),(47,57),(56,52),(60,49)],BLUE)
        stroke(im,[(40,61),(48,60),(50,55),(57,54)],BRASS_DARK)
        for x,y in ((42,56),(47,57),(50,55),(56,52)):
            im.put(x,y,IVORY)
    elif detail == "loop":
        # A duffel toggle and doubled loop set this coat apart at a distance.
        im.poly([(44,56),(47,52),(62,49),(66,51),(65,54),(48,59)],BRASS,WOOD)
        im.line(47,55,56,52,IVORY)
        stroke(im,[(52,50),(54,55),(59,56)],PIPE)
        for x,y in ((79,16),(81,14),(85,13),(89,15),(92,18)):
            im.line(x,y,x+2,y-1,IVORY)
        for x,y in ((43,42),(49,37),(110,42),(115,46)):
            im.line(x,y,x+8,y+2,TUBE)
        im.line(64,63,73,66,PIPE)
        # Second horn toggle hangs at a different angle below the cuff.
        stroke(im,[(35,58),(37,64),(42,65),(46,62)],PIPE,2)
        im.poly([(40,63),(46,60),(54,61),(54,64),(44,66),(40,65)],BRASS_DARK,WOOD)
        im.line(42,64,50,62,BRASS)
        stroke(im,[(93,20),(98,17),(101,18),(101,21),(98,22)],BRASS)
    else:
        # Her cuff faces the opposite shoulder. The last darn reverses across
        # the warp, with a snag and two fine pink loops beyond the cuff.
        im.poly([(59,61),(66,57),(75,59),(79,68),(71,72),(61,69)],BRUISE)
        for x,y in ((61,62),(64,61),(67,60),(70,60)):
            im.line(x,y,x+4,y+5,ROSE)
        for x,y in ((64,68),(67,68),(70,68),(73,67)):
            im.line(x,y,x+3,y-4,PINK_LIGHT)
        stroke(im,[(74,68),(78,71),(81,70),(80,68)],ROSE)
        wash(im,[(39,41),(57,29),(68,26),(57,35),(48,45)],CLOTH,ROSE)
        # The old wool is herringbone. The twill turns at the shoulder,
        # while the new patch at the cuff has a square, cross-woven surface.
        for x,y in ((42,44),(48,40),(54,36),(91,54),(98,51),(105,47)):
            stroke(im,[(x-2,y),(x,y+2),(x+5,y-1)],BRUISE)
            im.line(x+1,y+3,x+4,y+1,ROSE)
        for y in range(im.height):
            start = y * im.width
            im.pixels[start:start + im.width] = im.pixels[start:start + im.width][::-1]
    return counter(im)


def enamel(chipped):
    im = stage(BLUE_DARK, {BLUE_DARK: "304754", BLUE: "6295a6", GREEN: "85a591", GLASS: "b9d4ca", IVORY: "f0deba"})
    # Two different blanks: a squat green cup and a taller, straight-sided one.
    left, right = (42, 99) if chipped else (52, 98)
    top = 33 if chipped else 21
    bottom = 69
    body, shade = (GREEN, PIPE) if chipped else (BLUE, BLUE_DARK)
    cx = (left + right) // 2
    im.ellipse(cx + 8, 72, 37, 6, NAVY)
    im.ellipse(right + 8, top + 17, 17, 15, NAVY)
    im.ellipse(right + 8, top + 16, 15, 13, GLASS)
    im.ellipse(right + 8, top + 16, 10, 9, BLUE_DARK)
    im.line(right + 17, top + 7, right + 20, top + 10, IVORY)
    im.poly([(left, top), (right, top), (right, bottom - 10),
             (right - 3, bottom - 3), (right - 12, bottom), (left + 15, bottom + 1),
             (left + 6, bottom - 2), (left + 2, bottom - 7)], body, NAVY)
    im.poly([(right - 10, top + 6), (right - 1, top + 3),
             (right - 1, bottom - 10), (right - 5, bottom - 4),
             (right - 15, bottom - 2), (right - 12, bottom - 11)], shade)
    im.poly([(left + 5, top + 6), (left + 10, top + 7), (left + 12, top + 11),
             (left + 11, bottom - 11), (left + 8, bottom - 8)], GLASS)
    im.line(left + 6,top + 9,left + 7,top + 18,IVORY)
    im.line(left + 14,bottom - 2,right - 12,bottom - 2,shade)
    rim = (right - left) // 2
    im.ellipse(cx, top, rim, 7, NAVY)
    im.ellipse(cx, top - 1, rim - 1, 6, IVORY)
    im.ellipse(cx, top - 1, rim - 5, 4, BRASS_DARK)
    im.line(cx - 13, top - 2, cx - 4, top - 4, BRASS)
    if chipped:
        im.poly([(right - 16, top - 5), (right - 9, top - 4),
                 (right - 10, top + 1), (right - 15, top + 3)], INK)
        im.line(right - 10, top + 2, right - 13, top + 4, GLASS)
        im.line(right - 15, 53, right - 11, 57, PIPE)
        im.line(right - 11, 57, right - 17, 64, NAVY)
        im.ellipse(right + 2, 71, 7, 2, GLASS)
        im.put(right + 4, 70, IVORY)
        stroke(im,[(82,59),(89,61),(93,59)],GLASS)
        im.line(91,69,96,69,IVORY)
        im.line(51,65,62,67,TUBE)
        stroke(im,[(88,37),(84,42),(86,48),(82,53),(86,58),(83,64)],PIPE)
        im.line(82,53,79,51,PIPE)
        im.ellipse(88,68,2,3,GLASS)
        stroke(im,[(88,65),(87,69),(89,70)],IVORY)
    else:
        # The blue maker's tick sits at the handle, as felt in the inspection.
        im.poly([(83,40),(92,38),(96,42),(95,50),(87,53),(83,49)],GLASS)
        im.line(80,48,86,51,BLUE_DARK,2)
        im.line(86,51,94,41,BLUE_DARK,2)
        stroke(im,[(64,65),(69,67),(80,67)],GLASS)
        im.line(83,27,91,26,BLUE_DARK)
        # The folded rim and pressed base make the tall, intact mug look
        # thin-walled. A scraped crescent above the foot catches warm light.
        stroke(im,[(53,23),(60,27),(73,29),(84,28)],GLASS)
        stroke(im,[(60,62),(63,65),(71,66),(75,65)],IVORY)
        im.poly([(96,32),(101,33),(104,36),(102,38),(96,37)],BLUE_DARK)
        im.line(98,33,102,35,GLASS)
    for x,y in ((left+3,bottom-9),(left+5,bottom-6),(right-6,bottom-4)):
        im.put(x,y,IVORY)
    return counter(im)


def boots():
    im = stage(BRUISE, {BRUISE: "47383e", WOOD: "604438", BRASS_DARK: "876644", BRASS: "bc9668", IVORY: "ecd9ae"})
    # The left boot lies on its outer edge, sole facing us. Three heel nails
    # on its heel match the two showing under the upright right boot.
    im.poly([(15,48),(16,33),(25,19),(38,13),(48,15),(55,23),(62,32),
             (70,38),(74,49),(68,61),(57,66),(45,61),(37,54),(25,58)],WOOD,INK)
    im.poly([(17,38),(22,26),(33,19),(44,18),(49,23),(54,32),(62,39),
             (70,43),(70,52),(63,60),(56,60),(47,51),(37,48),(28,51),
             (22,49)],BRASS_DARK,INK)
    stroke(im,[(18,37),(25,26),(34,21),(44,20)],BRASS,2)
    stroke(im,[(23,47),(26,49),(38,46),(48,49),(57,58)],BRASS)
    for x,y in ((22,37),(26,30),(34,25),(35,36),(40,31),(44,39)):
        stroke(im,[(x,y),(x+4,y+2),(x+8,y-1)],WOOD,2)
    im.poly([(52,43),(58,40),(67,45),(67,52),(61,57),(56,56),(50,49)],WOOD,INK)
    for x,y in ((55,46),(63,46),(60,53)):
        im.ellipse(x,y,1,1,IVORY)
    x, y = 83, 16
    im.poly([(x+1,y+13),(x+25,y+9),(x+29,y+14),(x+27,y+27),
             (x+32,y+34),(x+43,y+39),(x+53,y+39),(x+60,y+44),
             (x+62,y+51),(x+54,y+56),(x+14,y+57),(x+2,y+54),
             (x-2,y+49)], BRASS_DARK, INK)
    im.poly([(x+1,y+16),(x+7,y+16),(x+9,y+34),(x+4,y+41),
             (x+1,y+36)], WOOD)
    im.poly([(x+13,y+15),(x+23,y+12),(x+24,y+27),(x+33,y+37),
             (x+25,y+39),(x+16,y+29)], WOOD, INK)
    im.ellipse(x+13,y+12,13,4,BRASS)
    im.ellipse(x+13,y+11,10,2,INK)
    im.poly([(x-1,y+17),(x-4,y+9),(x-2,y+6),(x+1,y+6),
             (x+3,y+16)], WOOD, INK)
    im.line(x-1,y+8,x,y+12,BRASS)
    for i in range(3):
        lx, ly = x+16+i*2, y+21+i*5
        im.ellipse(lx,ly,2,2,INK)
        im.ellipse(lx+9,ly-1,2,2,INK)
        im.line(lx,ly,lx+9,ly-2,IVORY)
        im.line(lx+2,ly-1,lx+9,ly+3,BRASS)
    im.poly([(x+33,y+41),(x+43,y+40),(x+55,y+43),(x+58,y+47),
             (x+51,y+47),(x+45,y+45),(x+37,y+45)], BRASS)
    im.line(x+34,y+43,x+37,y+41,WOOD)
    im.line(x+45,y+42,x+49,y+42,SKIN)
    im.line(x+3,y+42,x+12,y+38,WOOD,2)
    im.line(x+3,y+46,x+9,y+44,BRASS)
    im.line(x+2,y+50,x+52,y+51,INK,3)
    im.line(x+52,y+51,x+59,y+48,INK,3)
    for dx in (4,12,23,33,43,51):
        im.rect(x+dx,y+54,5,3,INK)
        im.put(x+dx+1,y+53,BRASS)
    # The welt lifts off the stepped heel. Six short stitches follow its
    # curve and the little tab thrown by the tongue sits free of the collar.
    stroke(im,[(87,63),(97,64),(109,64),(124,63),(137,61)],BRASS)
    for dx in (4,11,18,25,32,39):
        im.line(85+dx,65-dx//25,87+dx,65-dx//25,WOOD)
    stroke(im,[(102,36),(108,32),(118,31),(122,33),(120,36),(114,36),
               (109,34)],BRASS_DARK)
    im.line(119,33,121,33,BRASS)
    for x,y in ((89,68),(96,68)):
        im.line(x,y,x+1,y,IVORY)
    return counter(im)


def scenes():
    yield "ren-coat", folded_coat(NAVY, BLUE_DARK, BLUE, "tag")
    yield "kit-enamel-mug", enamel(False)
    yield "kit-chipped-mug", enamel(True)
    yield "val-work-boots", boots()
    yield "sal-loop-coat", folded_coat(PIPE, GREEN, TUBE, "loop")
    yield "min-darned-coat", folded_coat(BRUISE, CLOTH, ROSE, "cuff")
