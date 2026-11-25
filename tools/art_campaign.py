"""Paired inspection plates for the extended coat-check schedule."""

from art_objects import stitches
from art_inspection import counter, stage, stroke, wash
from art_primitives import *


def key(im, x, y, color, highlight, reverse=False):
    tip = 1 if not reverse else -1
    outline = [(0, 0), (4, -5), (12, -5), (17, 0), (17, 7), (12, 12),
               (11, 12), (11, 30), (8, 34), (6, 33), (6, 29), (3, 29),
               (3, 26), (6, 24), (3, 23), (3, 20), (7, 18), (7, 13), (1, 11)]
    im.poly([(x + tip * dx, y + dy) for dx, dy in outline], color, INK)
    im.ellipse(x + tip * 8, y + 2, 3, 3, INK)
    im.line(x + tip * 4, y - 4, x + tip * 12, y - 4, highlight)
    im.line(x + tip * 6, y + 11, x + tip * 6, y + 29, highlight)


def heart_keys(view):
    im = stage(PINK_DARK, {PINK_DARK: "30232c", PINK_LOW: "7d3454", PINK: "c56987", PINK_LIGHT: "f0b7b7", BRASS: "c3a05f"})
    im.ellipse(80, 36, 19, 18, BRASS_DARK)
    im.ellipse(80, 35, 17, 16, BRASS)
    im.ellipse(80, 35, 14, 13, PINK_DARK)
    im.line(65, 29, 74, 22, IVORY)
    if view:
        key(im, 81, 43, GLASS, IVORY, True)
        key(im, 90, 41, BRASS, IVORY)
        x, y = 60, 16
    else:
        key(im, 88, 42, GLASS, IVORY)
        key(im, 66, 46, BRASS, IVORY, True)
        x, y = 81, 13
    points = [(-23, 7), (-21, 1), (-15, -4), (-7, -4), (0, 1), (7, -4),
              (15, -4), (22, 1), (24, 8), (22, 15), (16, 23), (0, 34),
              (-16, 24), (-22, 15)]
    im.poly([(x + px, y + py) for px, py in points], PINK_LOW, PINK_LIGHT)
    im.poly([(x - 20, y + 7), (x - 13, y), (x - 7, y), (x, y + 5),
             (x + 10, y), (x + 18, y + 5), (x + 20, y + 10),
             (x + 13, y + 17), (x + 1, y + 20), (x - 10, y + 14)], PINK)
    im.line(x - 18, y + 6, x - 13, y + 2, PINK_LIGHT)
    im.line(x - 14, y + 2, x - 9, y + 2, PINK_LIGHT)
    im.line(x - 13, y + 18, x, y + 30, PINK)
    im.line(x + 1, y + 30, x + 14, y + 21, PINK_LIGHT)
    im.ellipse(x + 12, y + 9, 2, 2, PINK_LOW)
    if view:
        im.label(x - 2, y + 9, "7", PINK_LIGHT, 2)
        im.line(96, 61, 97, 64, BRASS_DARK)
        im.line(74, 58, 74, 65, BLUE)
    else:
        im.ellipse(x - 9, y + 11, 2, 2, PINK)
        im.put(x - 10, y + 10, PINK_LIGHT)
    # Edge lamination catches pink while the blade has two distinct wards.
    stroke(im,[(x-18,y+17),(x-14,y+23),(x-2,y+31)],PINK)
    stroke(im,[(x+7,y+23),(x+15,y+18),(x+20,y+10)],PINK_LOW)
    im.ellipse(x+11,y+7,3,2,PINK_LOW)
    im.line(x+9,y+8,x+11,y+9,PINK_LIGHT)
    if view:
        im.line(x-11,y+17,x-4,y+12,PINK)
        im.line(95,66,98,65,BRASS_DARK)
    else:
        im.line(92,52,98,50,NAVY)
        im.line(60,63,62,62,BRASS_DARK)
    return counter(im)


def concert_stub(view):
    im = stage(BLUE_DARK, {BLUE_DARK: "273e54", BLUE: "618fa6", GLASS: "b5c9c1", IVORY: "e5d0a9"})
    corners = [(25, 30), (122, 19), (125, 27), (128, 31), (127, 36), (131, 40),
               (130, 44), (134, 48), (132, 52), (135, 57), (134, 62),
               (36, 74), (31, 62), (33, 58), (28, 54)]
    im.poly(corners, IVORY if view else GLASS, NAVY)
    if view:
        im.line(41, 59, 111, 26, BRASS)
        im.line(42, 63, 116, 28, BRASS)
        im.line(40, 66, 116, 57, BRASS)
        im.label(47, 40, "SIDE", BRASS_DARK, 2)
        im.label(79, 39, "DOOR", BRASS_DARK, 2)
        im.line(51, 53, 108, 51, WOOD)
        im.line(110, 53, 117, 48, BRASS_DARK)
    else:
        im.poly([(27, 31), (121, 21), (125, 35), (30, 45)], BLUE_DARK)
        im.line(33, 47, 127, 37, BLUE)
        im.label(40, 33, "VESPER", GLASS)
        im.label(43, 50, "SECOND SET", NAVY)
        im.label(97, 45, "04", BLUE_DARK, 2)
        im.line(39, 64, 110, 56, BLUE)
        for y in range(43, 65, 4):
            im.put(119 + (y - 43) // 9, y, BLUE_DARK)
    if view:
        # The instruction wraps around a thumb-sized grease mark and faded ink.
        stroke(im,[(43,52),(45,56),(51,59)],BRASS)
        # Graphite catches the ridges of a ticket folded into quarters.
        # SIDE DOOR is underlined twice, as the inspection describes.
        stroke(im,[(49,56),(63,55),(79,54),(95,54),(111,52)],WOOD)
        stroke(im,[(75,25),(77,33),(79,35)],BRASS)
        stroke(im,[(82,58),(84,64),(88,65)],BRASS)
        im.label(86,59,"04",BRASS)
        im.line(112,32,118,29,BRASS)
    else:
        # A tiny cut-paper stage curtain; its eight parallel cords bow down.
        for x in range(78,105,4):
            im.line(x,27,x+1,30+(x%3),BLUE)
        stroke(im,[(75,28),(81,32),(86,31)],GLASS)
        im.label(39,57,"ADMIT",BLUE_DARK)
        im.line(99,58,109,57,NAVY)
    # Only half the second serial number remains on the perforated edge.
    for x,y in ((125,40),(126,44),(127,49),(129,54),(130,59)):
        im.line(x,y,x+1,y+1,BRASS_DARK if view else BLUE_DARK)
    if not view:
        im.label(115,56,"4",BLUE_DARK)
    im.line(34,60,37,62,IVORY)
    return counter(im)


def drop_earring(im, x, y, chipped=False):
    im.ellipse(x, y, 13, 14, INK)
    im.ellipse(x, y, 12, 13, BRASS)
    im.ellipse(x + 2, y - 1, 8, 10, BRASS_DARK)
    im.ellipse(x + 1, y - 2, 7, 8, BRASS)
    im.ellipse(x, y - 4, 4, 4, IVORY)
    im.put(x + 1, y + 2, IVORY)
    if chipped:
        im.poly([(x + 8, y - 3), (x + 13, y - 3), (x + 13, y + 5),
                 (x + 9, y + 3)], WALL, BRASS_DARK)


def earrings(view):
    im = stage(WALL, {WALL: "322736", BRASS_DARK: "80513d", BRASS: "ca984a", IVORY: "f6dcb0"})
    if view:
        for x, y in ((57, 56), (101, 53)):
            drop_earring(im, x, y, x == 57)
            im.line(x, y - 10, x - 4, y - 32, BRASS, 2)
            im.put(x - 4, y - 32, IVORY)
        im.ellipse(53, 30, 9, 6, BRASS_DARK)
        im.ellipse(53, 30, 7, 5, IVORY)
        im.ellipse(53, 30, 3, 2, BRASS)
        im.ellipse(97, 24, 11, 6, PIPE)
        im.ellipse(97, 24, 9, 5, GLASS)
        im.ellipse(97, 24, 3, 3, BLUE_DARK)
        im.line(89, 24, 93, 21, IVORY)
    else:
        for x, y, tip in ((61, 49, -5), (99, 54, 7)):
            im.ellipse(x, y - 25, 10, 12, BRASS)
            im.ellipse(x, y - 25, 8, 10, WALL)
            im.line(x + 8, y - 30, x + tip, y - 40, INK, 3)
            im.line(x + 7, y - 31, x + tip, y - 40, IVORY)
            # Cut away the open end of the shepherd's hook. Its tail projects
            # past the eye instead of leaving a round hole above the bead.
            im.poly([(x+4,y-34),(x+12,y-36),(x+13,y-22),(x+6,y-25)],WALL)
            stroke(im,[(x+8,y-22),(x+10,y-28),(x+13,y-27),(x+14,y-23)],BRASS)
            im.line(x, y - 15, x, y - 10, BRASS, 2)
            drop_earring(im, x, y, x == 99)
    # Fracture planes belong to the two separate resin beads; their mica flecks
    # catch different sides of the lamp. The chipped edge stays open.
    for x,y in ((57,56),(101,53)) if view else ((61,49),(99,54)):
        im.poly([(x-9,y+1),(x-4,y-6),(x+1,y-8),(x-3,y+3),(x-7,y+6)],IVORY)
        stroke(im,[(x+2,y+8),(x+7,y+6),(x+8,y+4)],BRASS_DARK)
        im.put(x+4,y-2,PEARL)
        im.put(x-3,y+9,BRASS_DARK)
    if view:
        # A butterfly clutch has two sprung wings. The other earring uses
        # the squat cone of a translucent rubber back.
        for x,y,side in ((47,30,-1),(58,29,1)):
            im.ellipse(x,y,5,4,BRASS_DARK)
            im.ellipse(x,y-1,4,3,BRASS)
            im.ellipse(x+side,y-1,2,1,WALL)
            im.put(x-1,y-3,IVORY)
        im.poly([(92,22),(95,17),(99,16),(103,21),(101,24),(96,26)],GLASS,PIPE)
        im.line(97,18,99,18,IVORY)
        im.line(48,29,50,27,BRASS_DARK)
        stroke(im,[(93,25),(96,27),(100,26)],BLUE)
    return counter(im)


def long_coat(view):
    im = stage(WALL, {WALL: "332d3a", BLUE_DARK: "304258", BLUE: "5e7788", GLASS: "b1c1bc"})
    body = [(65, 8), (96, 8), (114, 18), (134, 53), (121, 60), (109, 42),
            (120, 80), (41, 80), (49, 43), (39, 60), (25, 53), (45, 18)]
    im.poly(body, BLUE_DARK, INK)
    im.poly([(65, 11), (75, 28), (74, 70), (68, 78), (43, 78),
             (51, 44), (49, 32), (48, 20)], BLUE)
    im.poly([(96, 13), (113, 20), (131, 51), (123, 54), (109, 40),
             (106, 29)], BLUE)
    im.poly([(61, 13), (73, 25), (79, 38), (67, 35), (52, 24)], GLASS, BLUE_DARK)
    im.poly([(99, 12), (108, 22), (94, 36), (84, 39), (91, 24)], BLUE, INK)
    im.line(80, 38, 82, 78, INK, 2)
    im.line(56, 48, 67, 49, INK, 2)
    im.line(96, 49, 104, 47, INK, 2)
    im.line(32, 52, 41, 55, GLASS)
    im.line(122, 54, 128, 50, GLASS)
    if view:
        im.poly([(41, 76), (50, 49), (63, 54), (75, 66), (100, 66), (120, 79),
                 (97, 83), (66, 77), (51, 82)], IVORY, BRASS_DARK)
        im.line(50, 69, 60, 57, BRASS)
        im.line(54, 75, 67, 64, BRASS)
        im.line(61, 78, 74, 71, BRASS)
        im.line(79, 75, 96, 77, BRASS)
        stitches(im, [(73 + i * 3, 72 + i // 3) for i in range(12)], BRASS_DARK)
    else:
        for y in (45, 52, 59):
            im.ellipse(85, y, 2, 2, INK)
            im.put(84, y - 1, GLASS)
        im.line(83, 67, 86, 65, GLASS)
        im.line(84, 68, 87, 67, GLASS)
        im.line(48, 77, 74, 76, GLASS)
    # A long skirt has weight at its kick pleat. Old button marks remain in
    # exposed cloth while the reverse catches the sheen of slippery lining.
    wash(im,[(54,38),(66,35),(62,45),(58,65),(48,74),(52,54)],BLUE,GLASS)
    wash(im,[(86,40),(99,39),(96,52),(91,65),(85,76)],BLUE_DARK,BLUE)
    stroke(im,[(112,43),(119,44),(125,48)],BLUE_DARK)
    if view:
        stroke(im,[(52,67),(57,63),(64,62)],BRASS_DARK)
        im.line(93,72,106,76,BRASS)
        # Half-hidden hem weights are stitched into pockets. The pull of
        # one weight puckers the pale lining and dips its edge.
        im.poly([(78,67),(87,64),(93,67),(95,74),(90,76),(82,74)],BRASS,BRASS_DARK)
        stroke(im,[(80,68),(87,66),(91,68)],IVORY)
        im.line(81,73,92,74,BRASS_DARK)
        for x,y in ((57,62),(60,64),(63,66),(66,67)):
            im.line(x,y,x+2,y-1,BRASS_DARK)
    else:
        stroke(im,[(98,60),(100,69),(107,75)],BLUE)
        im.line(70,70,67,77,BLUE_DARK)
        im.put(82,64,IVORY)
        # Old thread hangs free where the fourth button used to pull the skirt.
        stroke(im,[(85,65),(89,67),(88,71),(85,72),(85,69)],GLASS)
        im.poly([(51,47),(57,46),(68,48),(66,52),(55,51)],BLUE_DARK,INK)
        im.line(53,48,63,49,GLASS)
    return counter(im)


def tin(view):
    im = stage(BRUISE, {BRUISE: "443644", BRASS_DARK: "72503c", BRASS: "b49860", IVORY: "ecdbb0"})
    if view:
        im.ellipse(80, 44, 49, 29, INK)
        im.ellipse(80, 43, 47, 27, BRASS_DARK)
        im.ellipse(80, 43, 43, 23, BRASS)
        im.ellipse(80, 43, 39, 20, BRASS_DARK)
        im.ellipse(79, 42, 34, 16, BRASS)
        im.ellipse(79, 42, 27, 12, IVORY)
        im.ellipse(79, 43, 23, 10, BRASS)
        im.line(53, 34, 77, 26, IVORY)
        im.line(88, 57, 106, 49, BRASS_DARK)
        im.line(100, 62, 112, 58, IVORY)
        im.line(112, 58, 117, 47, BRASS_DARK)
        im.rect(106, 45, 7, 6, BRASS_DARK)
    else:
        im.poly([(35, 29), (44, 23), (114, 24), (124, 32), (123, 61),
                 (113, 69), (48, 71), (34, 63)], BRASS, INK)
        im.poly([(103, 34), (122, 34), (123, 60), (113, 68), (104, 66)], BRASS_DARK, INK)
        im.ellipse(80, 28, 45, 13, BRASS_DARK)
        im.ellipse(79, 26, 44, 11, IVORY)
        im.ellipse(79, 25, 39, 7, BRASS)
        im.line(38, 35, 118, 35, IVORY)
        im.line(39, 37, 120, 37, BRASS_DARK)
        im.line(38, 64, 112, 65, BRASS_DARK)
        im.rect(45, 43, 55, 18, IVORY)
        im.label(49, 49, "SEA SALT", BRASS_DARK)
        im.rect(106, 49, 14, 10, INK)
        im.rect(108, 50, 12, 8, BRASS_DARK)
        im.line(107, 50, 107, 59, IVORY)
        im.line(109, 59, 119, 59, BRASS)
    if view:
        # A maker's die bit into the base. Salt collects in the dented recess.
        im.label(62,38,"TIDAL",BRASS_DARK)
        # One half of the foot polished clean; the far inner arc is oxidized.
        stroke(im,[(47,41),(50,35),(58,30),(72,27),(85,27)],IVORY,2)
        stroke(im,[(86,59),(95,56),(104,52),(109,46)],BRASS_DARK,2)
        for x,y in ((54,51),(57,53),(60,54)):
            im.line(x,y,x+4,y+1,IVORY)
        stroke(im,[(84,49),(94,47),(100,43)],BRASS_DARK)
        for x,y in ((104,46),(107,48),(106,51),(111,49),(108,53)):
            im.put(x,y,IVORY)
    else:
        # A little printed lighthouse, missing label fibres and a rolled seam.
        im.poly([(84,56),(86,47),(89,46),(93,56)],BRASS_DARK)
        im.line(85,46,92,45,BRASS_DARK)
        im.line(87,50,89,50,IVORY)
        stroke(im,[(78,57),(83,56),(87,58),(94,56)],BRASS)
        im.line(46,45,52,44,BRASS)
        im.line(41,61,57,63,BRASS_DARK)
        im.line(105,32,117,30,BRASS_DARK)
        # The pressed panel buckles into two planes, keeping the rim straight.
        im.poly([(106,48),(119,45),(116,53),(110,56),(106,57)],BRASS_DARK)
        im.poly([(119,45),(121,47),(119,59),(109,61),(110,57),(117,54)],BRASS)
        stroke(im,[(106,47),(112,48),(116,46)],IVORY)
    return counter(im)


def glove(im, x, y, flip, back):
    points = [(-13, 28), (-16, 14), (-25, 4), (-27, -3), (-24, -6),
              (-17, -2), (-12, 4), (-16, -15), (-13, -18), (-9, -15),
              (-6, -5), (-8, -21), (-4, -24), (0, -20), (1, -9), (3, -23),
              (7, -24), (10, -20), (9, -8), (12, -18), (16, -18),
              (18, -15), (16, 0), (19, 15), (13, 26)]
    im.poly([(x + flip * px, y + py) for px, py in points], WOOD, INK)
    im.poly([(x + flip * px, y + py) for px, py in
             [(-11, 8), (-8, -1), (-4, 1), (1, -5), (8, -1), (13, 8),
              (15, 18), (11, 24), (-10, 25)]], SKIN if back else BRASS_DARK)
    im.line(x - flip * 12, y + 22, x + flip * 15, y + 20, INK, 2)
    im.line(x - flip * 11, y + 25, x + flip * 14, y + 23, SKIN)
    im.line(x - flip * 11, y - 1, x - flip * 14, y - 14, SKIN)
    if back:
        im.line(x - flip * 8, y + 12, x - flip * 4, y + 7, PEARL)
        im.line(x - flip * 4, y + 7, x + flip * 6, y + 10, PEARL)
        im.line(x + flip * 8, y + 12, x + flip * 10, y + 16, BRASS_DARK)
        im.line(x - flip * 3, y + 17, x + flip * 4, y + 17, BRASS)
    else:
        for offset in (-6, 0, 6):
            im.line(x + flip * offset, y + 4, x + flip * offset, y + 14, SKIN)
        if flip == 1:
            stitches(im, [(x - 17 + i * 2, y + 3 + i) for i in range(5)], GLASS)


def gloves(view):
    im = stage(WALL, {WALL: "362d39", WOOD: "604636", BRASS_DARK: "855e43", SKIN: "bd906d", PEARL: "ddc3a7"})
    glove(im, 102, 43, -1, view)
    glove(im, 53, 48, 1, view)
    for x,y,flip in ((102,43,-1),(53,48,1)):
        for dx,dy in ((-9,-11),(-2,-15),(6,-16),(12,-12)):
            im.line(x+flip*dx,y+dy,x+flip*(dx+2),y+dy-1,SKIN)
        # The fingertips turn into the palm at different heights and leave dark
        # slits between the fingers. A groove separates thumb pad and palm heel.
        for dx,dy in ((-11,-14),(-4,-20),(5,-21),(13,-15)):
            stroke(im,[(x+flip*dx,y+dy),(x+flip*(dx+2),y+dy+2),
                       (x+flip*(dx+2),y+dy+6)],BRASS_DARK)
        if view:
            im.poly([(x-flip*12,y+5),(x-flip*8,y+2),(x-flip*2,y+5),
                     (x-flip*6,y+10),(x-flip*11,y+13)],BRASS_DARK)
            stroke(im,[(x-7,y+6),(x-3,y+3),(x+5,y+5)],BRASS)
            im.line(x-1,y+15,x+5,y+13,WOOD)
        else:
            stroke(im,[(x-7,y+19),(x,y+17),(x+8,y+17)],WOOD)
            im.put(x,y+9,PEARL)
        for i in range(4):
            im.put(x-9+i*5,y+24-(i>1),BRASS)
    return counter(im)


def book(view):
    im = stage(PIPE, {PIPE: "34493e", GREEN: "729079", TUBE: "cdcc99", BLUE_DARK: "3f474b"})
    if view:
        im.poly([(30, 21), (68, 19), (80, 27), (99, 21), (126, 26), (136, 72),
                 (89, 70), (76, 78), (26, 67)], BLUE_DARK, INK)
        im.poly([(32, 22), (68, 20), (80, 28), (88, 69), (76, 75), (29, 65)], IVORY, BRASS_DARK)
        im.poly([(80, 28), (101, 23), (123, 28), (133, 68), (106, 68),
                 (88, 70)], IVORY, BRASS_DARK)
        im.line(79, 28, 87, 68, BRASS)
        for y in range(34, 62, 4):
            im.line(94 + (y - 34) // 6, y, 119 + (y - 34) // 6, y + 1, BRASS)
        im.poly([(35, 35), (65, 31), (73, 54), (72, 68), (39, 63)], PEARL, WOOD)
        im.label(40, 38, "RETURN", WOOD)
        im.label(42, 50, "THU", WOOD)
        im.line(42, 58, 64, 55, SKIN)
        im.line(117, 63, 128, 63, BRASS_DARK)
    else:
        im.poly([(46, 20), (108, 13), (124, 23), (126, 71), (52, 80), (40, 70)], BLUE_DARK, INK)
        im.poly([(46, 22), (108, 15), (121, 23), (120, 66), (52, 74)], GREEN, INK)
        im.poly([(55, 24), (110, 18), (118, 24), (117, 63), (57, 70)], PIPE)
        im.line(53, 25, 53, 69, TUBE)
        im.line(56, 75, 121, 68, GLASS, 2)
        im.label(65, 27, "HARBOR", TUBE)
        im.label(78, 35, "BIRDS", TUBE)
        im.poly([(69, 52), (83, 46), (90, 50), (101, 44), (109, 46),
                 (98, 51), (95, 56), (86, 54), (74, 57)], TUBE)
        im.line(64, 63, 103, 59, GREEN)
    if view:
        # A tucked form has two different stamp dates and thumb-darkened edges.
        im.label(43,58,"7",BRASS_DARK)
        stroke(im,[(56,60),(61,62),(65,59)],SKIN)
        im.line(91,65,99,64,BRASS)
        im.line(91,67,104,66,BRASS)
        # A thumb notch and cloth wings hold the old circulation card.
        im.poly([(35,52),(42,56),(47,58),(55,55),(71,52),(72,65),
                 (56,68),(38,65)],BRASS,BRASS_DARK)
        stroke(im,[(38,54),(45,58),(50,59),(55,57),(69,54)],IVORY)
        im.line(42,62,64,59,BRASS_DARK)
    else:
        # Engraved plumage, salt-spattered buckram and a repaired spine corner.
        stroke(im,[(71,53),(80,50),(86,51),(83,54)],GREEN)
        stroke(im,[(93,51),(99,48),(106,46)],PIPE)
        im.line(89,51,93,50,IVORY)
        im.put(93,50,INK)
        im.poly([(42,65),(49,69),(52,75),(49,77),(42,71)],BRASS_DARK)
        im.line(55,70,65,69,IVORY)
        # Printed in two inks from a tiny woodcut. The gull flies above a
        # breakwater and two low lines of swell on the buckram cover.
        im.poly([(63,61),(69,58),(75,59),(82,61),(74,61),(69,60)],GREEN)
        stroke(im,[(91,58),(98,56),(103,57),(110,54)],GREEN)
        for x,y in ((69,53),(73,51),(77,50)):
            im.line(x,y,x+4,y-1,IVORY)
        im.poly([(107,48),(110,44),(114,44),(116,45),(111,46)],TUBE)
        im.line(54,34,54,45,BRASS_DARK)
    return counter(im)


def brooch(view):
    im = stage(BRUISE, {BRUISE: "42323c", IVORY: "e9d7b1", GLASS: "a8c8c0", BLUE: "5e91a3", BRASS: "c99f62"})
    gull = [(27, 45), (44, 37), (55, 30), (67, 31), (80, 43), (91, 41),
            (107, 29), (118, 29), (132, 34), (119, 44), (101, 49),
            (88, 61), (76, 64), (66, 52), (49, 48), (29, 52)]
    # A separate tail, bent primaries and a pointed bill give the gull
    # a direction of flight even when its enamel face is against the desk.
    gilding = BRASS if view else IVORY
    im.poly([(72,48),(79,52),(89,58),(84,61),(81,60),(83,65),(76,64),
             (70,58),(66,53)],gilding,BRASS_DARK)
    im.poly(gull, gilding, BRASS_DARK)
    im.poly([(82,49),(86,41),(91,38),(96,39),(98,42),(107,42),
             (103,45),(96,46),(89,53)],gilding,BRASS_DARK)
    if not view:
        im.put(94,41,INK)
        im.line(98,43,103,43,BRASS)
        stroke(im,[(50,43),(55,41),(62,42)],BLUE)
    im.line(30, 46, 55, 34, IVORY)
    im.line(57, 32, 66, 34, IVORY)
    im.line(92, 42, 108, 31, IVORY)
    im.line(109, 31, 118, 31, IVORY)
    if view:
        im.ellipse(56, 43, 6, 6, DARK)
        im.ellipse(56, 43, 4, 4, BRASS_DARK)
        im.line(53, 40, 60, 44, IVORY, 2)
        im.line(59, 44, 111, 42, INK, 3)
        im.line(60, 43, 112, 41, IVORY)
        im.ellipse(111, 43, 5, 5, BRASS_DARK)
        im.line(109, 41, 114, 42, IVORY)
        im.line(108, 45, 113, 46, BRASS)
        im.put(114, 43, IVORY)
    else:
        im.poly([(35, 45), (56, 34), (66, 35), (77, 47), (67, 49), (56, 44)], GLASS)
        im.poly([(91, 44), (109, 33), (121, 34), (113, 40), (98, 45)], BLUE)
        im.line(76, 55, 86, 59, BRASS)
        im.put(89, 51, DARK)
        im.rect(62, 38, 4, 3, BRASS_DARK)
    if view:
        # Hand-soldered hinge and a catch bent back with small pliers.
        stroke(im,[(50,42),(53,47),(59,48),(62,45)],BRASS_DARK)
        im.line(64,42,100,40,BRASS)
        im.line(108,44,112,46,IVORY)
        im.line(78,53,85,56,BRASS_DARK)
    else:
        for pts in ([(39,45),(51,41),(58,40)],[(47,44),(58,41),(65,43)],
                    [(97,45),(109,38),(116,36)]):
            stroke(im,pts,BLUE)
        im.line(78,50,83,54,IVORY)
        im.put(90,50,BRASS)
        im.put(63,39,WOOD)
    return counter(im)


def binoculars(view):
    im = stage(BLUE_DARK, {BLUE_DARK: "2e3c4a", PIPE: "3f514a", GREEN: "7c927c", BLUE: "6894a7", GLASS: "c0d0c2"})
    if view:
        # Reverse shot, looking into the rubber eyecups. The distant bells
        # recede behind the bridge. The torn right cup exposes its metal lip.
        for x,y in ((53,31),(107,26)):
            im.ellipse(x,y,24,15,NAVY)
            im.ellipse(x,y-2,22,13,GREEN)
            im.ellipse(x,y-2,17,10,PIPE)
            im.poly([(x-20,y),(x-10,y+1),(x+15,y-1),(x+21,y-6),
                     (x+13,y+25),(x-12,y+30),(x-17,y+21)],PIPE,INK)
            stroke(im,[(x-17,y+3),(x-13,y+8),(x-10,y+18)],GREEN,2)
        im.poly([(57,42),(101,35),(108,47),(95,55),(72,57),(59,53)],BLUE_DARK,NAVY)
        im.ellipse(80,43,11,9,NAVY)
        im.ellipse(80,41,10,8,BLUE)
        for i in range(4):
            im.line(72+i*4,39,74+i*4,44,BLUE_DARK)
        for x,y in ((59,58),(108,57)):
            im.ellipse(x,y+3,19,13,NAVY)
            im.ellipse(x,y,18,12,BLUE_DARK)
            im.ellipse(x,y-1,15,10,INK)
            im.ellipse(x,y-1,10,6,PIPE)
            stroke(im,[(x-7,y),(x-5,y-3),(x+1,y-4)],BLUE)
            im.put(x+3,y-3,GLASS)
        im.poly([(121,49),(124,50),(122,54),(125,57),(123,61),
                 (119,55)],NAVY)
        stroke(im,[(123,50),(121,54),(124,58),(123,60)],GLASS)
        stroke(im,[(123,55),(126,53),(127,54)],GREEN)
        return counter(im)
    im.poly([(63, 36), (96, 32), (105, 58), (88, 66), (70, 59)], INK, NAVY)
    im.line(74, 39, 94, 37, GLASS)
    im.ellipse(80, 35, 12, 10, NAVY)
    im.ellipse(80, 35, 10, 8, BLUE)
    for y in (30, 33, 36, 39):
        im.line(73, y, 87, y - 1, BLUE_DARK)
    for side, x in ((0, 55), (1, 108)):
        top = 19 - side * 3
        im.poly([(x - 13, top), (x + 10, top), (x + 13, 38), (x + 22, 58),
                 (x + 20, 65), (x - 20, 65), (x - 21, 52), (x - 14, 32)],
                PIPE, INK)
        im.poly([(x - 12, top + 2), (x - 6, top + 2), (x - 7, 39),
                 (x - 15, 57), (x - 19, 53), (x - 12, 31)], GREEN)
        im.line(x + 8, 24, x + 8, 37, GREEN)
        im.line(x - 15, 44, x + 15, 45, INK, 2)
        im.line(x - 15, 46, x + 15, 47, GREEN)
        im.ellipse(x, 59, 20, 14, NAVY)
        im.ellipse(x, 60, 17, 12, BLUE_DARK)
        im.ellipse(x, 60, 13, 9, INK)
        im.ellipse(x, 60, 9, 6, GLASS if side else BLUE)
        im.line(x - 7, 58, x + 2, 55, GLASS)
        im.put(x + 3, 64, GREEN)
        # Rolled eyecup behind each barrel, pleated rubber and the thin
        # knurled focus ring beside the top of the leather covering.
        im.ellipse(x-1,top,13,4,NAVY)
        im.ellipse(x-1,top-1,11,2,PIPE)
        im.line(x-9,top-2,x-3,top-3,GREEN)
    im.label(50,31,"8X",TUBE)
    im.rect(53,32,2,2,PIPE)
    # Glass reflects the same window twice, each through a different barrel.
    for x in (55,108):
        stroke(im,[(x-6,62),(x-2,57),(x+3,56)],BLUE)
        im.line(x+2,61,x+5,59,GLASS)
        for k in range(3):
            im.line(x-9+k*5,38,x-6+k*5,41,GREEN)
    im.line(73,40,82,39,BLUE)
    return counter(im)


def camera(view):
    im = stage(WALL, {WALL: "332d39", BLUE_DARK: "394052", BLUE: "6e8693", GLASS: "c7d3c5"})
    body = [(34, 30), (47, 21), (114, 20), (128, 27), (132, 60), (118, 70),
            (44, 73), (33, 66)]
    if view:
        im.line(112, 54, 137, 56, INK, 3)
        im.line(137, 56, 147, 70, BLUE)
        im.line(147, 70, 141, 78, BLUE_DARK, 2)
        im.line(141, 78, 119, 63, BLUE_DARK, 2)
        im.ellipse(130, 58, 4, 3, GLASS)
        im.put(132, 57, BLUE)
    im.poly(body, BLUE, NAVY)
    im.poly([(34, 31), (47, 22), (113, 21), (125, 27), (116, 36), (42, 39)], GLASS, BLUE_DARK)
    im.poly([(117, 36), (127, 29), (131, 60), (118, 68)], BLUE_DARK, NAVY)
    im.line(44, 70, 117, 66, GLASS)
    im.rect(50, 18, 14, 6, BLUE_DARK)
    im.line(51, 18, 63, 18, GLASS)
    im.rect(90, 23, 14, 7, NAVY)
    im.label(93, 24, "11", GLASS)
    if view:
        im.poly([(42, 43), (113, 40), (113, 63), (43, 67)], BLUE_DARK, NAVY)
        im.rect(44, 43, 7, 19, NAVY)
        im.line(74, 43, 74, 63, BLUE)
        im.line(85, 57, 94, 55, NAVY, 2)
        im.rect(101, 45, 7, 5, GLASS)
        im.line(100, 50, 108, 50, NAVY)
    else:
        im.ellipse(82, 51, 20, 19, NAVY)
        im.ellipse(82, 51, 17, 16, BLUE_DARK)
        im.ellipse(82, 49, 14, 13, GLASS)
        im.ellipse(82, 50, 12, 11, NAVY)
        im.ellipse(81, 50, 9, 8, BLUE_DARK)
        im.line(76, 46, 83, 43, BLUE)
        im.put(87, 53, GLASS)
        im.rect(101, 37, 14, 7, IVORY)
        im.line(103, 39, 112, 39, BRASS)
        im.rect(45, 43, 14, 10, NAVY)
        im.rect(47, 45, 8, 5, BLUE_DARK)
        im.put(48, 45, GLASS)
    # Pebbled body covering runs no further than the top plate. A bent thumb
    # lever and striped rewind wheel are identifiable even from the back.
    for x,y in ((45,56),(47,59),(51,57),(56,60),(106,58),(103,61),(109,61)):
        im.line(x,y,x+1,y-1,BLUE_DARK)
    for x in (52,55,58,61):
        im.put(x,21,GLASS)
    im.line(111,25,121,24,BLUE)
    if view:
        im.poly([(46,45),(53,43),(56,47),(55,56),(48,58),(45,54)],BRASS,BRASS_DARK)
        stroke(im,[(47,49),(51,48),(54,48)],IVORY)
        stroke(im,[(117,60),(126,61),(131,65),(136,67),(140,65)],BLUE,3)
        im.poly([(127,61),(130,57),(136,59),(133,63),(137,69),(132,67)],BLUE_DARK,NAVY)
        im.poly([(55,45),(67,44),(67,49),(57,50)],IVORY)
        im.label(56,44,"2",BRASS_DARK)
        stroke(im,[(87,60),(94,58),(98,59)],BLUE)
    else:
        for x,y in ((74,43),(80,40),(88,41),(93,46),(93,53),(88,58),(80,59),(73,55)):
            im.line(x,y,x+1,y+2,BLUE)
        im.poly([(74,50),(77,44),(83,42),(80,46)],BLUE)
        im.put(80,44,GLASS)
        for x,y in ((66,51),(68,59),(95,49)):
            im.put(x,y,GLASS)
    return counter(im)


def bell(view):
    im = stage(BRASS_DARK, {BRASS_DARK: "64513e", BRASS: "c1a260", IVORY: "f4dcab", GREEN: "7c9a80"})
    # Empty clamp beneath the dome, with a visible seat for the handlebar.
    im.ellipse(80,69,17,13,NAVY)
    im.ellipse(80,69,14,10,GREEN)
    im.ellipse(80,69,11,8,BRASS_DARK)
    im.poly([(89,72),(99,70),(104,72),(99,77),(91,78)],PIPE,NAVY)
    im.line(96,73,101,73,TUBE)
    im.ellipse(81, 66, 37, 9, INK)
    im.ellipse(81, 65, 35, 9, PIPE)
    im.ellipse(81, 65, 28, 5, BRASS_DARK)
    im.line(110, 57, 122, 57 + view * 8, INK, 6)
    im.line(114, 56, 126, 54 + view * 9, GREEN, 4)
    im.ellipse(127, 53 + view * 9, 7, 4, PIPE)
    im.line(123, 51 + view * 9, 131, 52 + view * 9, TUBE)
    im.poly([(42, 59), (46, 41), (57, 23), (73, 17), (91, 17), (108, 25),
             (119, 44), (120, 59), (107, 66), (58, 68)], BRASS, INK)
    im.poly([(50, 41), (61, 26), (76, 21), (96, 22), (106, 28), (94, 30),
             (82, 31), (71, 35), (60, 44)], IVORY)
    im.poly([(77, 48), (88, 41), (112, 42), (118, 57), (106, 64), (90, 62),
             (79, 57)], BRASS_DARK)
    im.ellipse(82, 26, 5, 3, BRASS_DARK)
    im.line(79, 25, 86, 26, IVORY)
    im.line(42, 60, 58, 64, GREEN, 2)
    im.line(60, 65, 99, 65, GREEN, 2)
    im.line(105, 65, 118, 60, GREEN, 2)
    im.line(76, 64, 87, 65, IVORY, 2)
    im.put(86, 64, BRASS_DARK)
    if view:
        im.line(125, 39, 131, 34, IVORY)
        im.line(131, 43, 139, 41, IVORY)
    # Pressed brass reflects a row of landing windows; the blackened shoulder
    # sweeps below them. The relaxed and compressed spring really move.
    for x,y in ((54,39),(61,33),(68,29)):
        im.poly([(x,y),(x+4,y-3),(x+5,y-1),(x+1,y+3)],BRASS)
    stroke(im,[(76,50),(87,45),(98,44),(108,46)],BRASS_DARK)
    stroke(im,[(98,59),(108,58),(114,54)],BRASS)
    for i in range(3):
        im.line(114+i*3,56+view*3,116+i*3,58+view*3,GREEN)
    im.put(83,25,INK)
    return counter(im)


def transit_map(view):
    im = stage(PIPE, {PIPE: "364943", GREEN: "648571", IVORY: "e8d9ad", BLUE: "76a3a5", BLUE_DARK: "34495e"})
    if view:
        im.poly([(23, 28), (47, 15), (69, 22), (94, 15), (134, 22), (143, 64),
                 (111, 72), (82, 68), (53, 78), (25, 66)], IVORY, BRASS_DARK)
        im.line(47, 16, 53, 77, BRASS)
        im.line(69, 24, 80, 66, BRASS, 2)
        im.line(95, 16, 111, 71, BRASS)
        im.line(33, 51, 130, 39, BRASS)
        im.line(42, 70, 134, 57, BRASS)
        for pts, color in (
            ([(30, 42), (46, 34), (59, 36), (70, 47), (83, 50), (118, 44), (133, 46)], NAVY),
            ([(43, 65), (56, 59), (72, 60), (92, 37), (107, 31), (130, 26)], GREEN),
            ([(32, 48), (43, 46), (54, 50), (62, 57), (99, 57), (128, 51)], BRASS_DARK),
        ):
            for (x, y), (x2, y2) in zip(pts, pts[1:]):
                im.line(x, y, x2, y2, color, 2)
                im.put(x, y, IVORY)
        im.label(87, 57, "BATHS", BRASS_DARK)
        im.ellipse(85, 50, 7, 5, BLUE)
        im.ellipse(85, 50, 6, 4, IVORY)
        im.rect(82, 49, 6, 2, NAVY)
    else:
        # A folded accordion sheet stands open by a finger's width.
        im.poly([(36,23),(54,18),(61,22),(87,15),(99,20),(104,26),
                 (116,66),(98,70),(89,67),(59,76),(40,71)],IVORY,BRASS_DARK)
        stroke(im,[(38,25),(52,21),(59,24),(85,18),(95,21)],BRASS)
        im.poly([(41, 22), (103, 17), (118, 24), (120, 67), (108, 74), (44, 76)],
                BLUE, NAVY)
        im.poly([(43, 23), (101, 19), (114, 25), (114, 66), (44, 71)], IVORY, BLUE_DARK)
        im.rect(48, 29, 60, 16, BLUE_DARK)
        im.label(53, 34, "VESPER", GLASS)
        im.label(56, 50, "TRANSIT", NAVY)
        im.ellipse(98, 56, 10, 7, BLUE)
        im.ellipse(98, 56, 9, 6, IVORY)
        im.label(95, 54, "3", NAVY)
        im.line(49, 66, 111, 62, BRASS)
        im.line(46, 72, 111, 68, BLUE_DARK)
    if view:
        # Small landings interrupt the colored routes, a basin widens by Pier 2.
        # A coastline follows the changing angle of the four paper panels.
        # Wharf fingers point into the vacant cream space above the blue route.
        stroke(im,[(28,36),(33,32),(40,32),(45,27),(48,29),(55,29),
                   (60,27),(64,31)],BLUE)
        for x,y in ((32,32),(37,32),(44,29)):
            im.line(x,y-1,x-2,y-4,BLUE)
        im.poly([(103,21),(109,23),(114,23),(120,27),(115,29),(110,27)],
                GREEN)
        im.poly([(30,53),(40,51),(44,53),(48,52),(46,57),(39,57),(34,60)],BLUE)
        im.label(32,61,"P2",BLUE_DARK)
        stroke(im,[(102,36),(110,32),(122,34)],BRASS)
        for x,y in ((46,34),(55,58),(91,37),(118,44)):
            im.ellipse(x,y,2,2,NAVY)
            im.put(x,y,IVORY)
    else:
        im.poly([(85,42),(91,34),(96,37),(105,31),(106,35),(97,42)],BLUE)
        im.line(51,61,78,59,BRASS)
        im.line(52,63,63,62,BRASS)
        im.line(113,43,117,46,GLASS)
    return counter(im)


CAMPAIGN_OBJECTS = (
    ("heart-keys", heart_keys, ("heart", "scratched-back")),
    ("concert-stub", concert_stub, ("print", "pencil-note")),
    ("earrings", earrings, ("beads", "stoppers")),
    ("long-coat", long_coat, ("buttons", "lining")),
    ("tin", tin, ("dent", "base")),
    ("gloves", gloves, ("stitching", "palms")),
    ("harbor-birds", book, ("cover", "return-slip")),
    ("gull-brooch", brooch, ("enamel", "pin")),
    ("binoculars", binoculars, ("stamp", "eyecups")),
    ("camera", camera, ("counter", "film-door")),
    ("bicycle-bell", bell, ("rest", "pressed")),
    ("transit-map", transit_map, ("folded", "unfolded")),
)
