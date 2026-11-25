"""Small off-shift views of Vesper in blue light."""

from art_people import flowers_boy
from art_portraits import paint_portrait
from art_primitives import *
from art_rooms import facade


def leaf(im, x, y, tip_x, tip_y, size, color):
    dx, dy = tip_x - x, tip_y - y
    middle_x, middle_y = x + dx // 2, y + dy // 2
    side = -1 if dx < 0 else 1
    im.poly([
        (x, y), (middle_x - side * size, middle_y - size), (tip_x, tip_y),
        (middle_x + side * size, middle_y + size),
    ], color)


def pot(im, x, y, width, height, blue=False):
    shadow, middle, highlight = (BLUE_DARK, BLUE, GLASS) if blue else (WOOD, SKIN, PEARL)
    im.poly([(x, y), (x + width, y), (x + width - 3, y + height - 2),
             (x + 4, y + height), (x + 2, y + height - 4)], middle, INK)
    im.ellipse(x + width // 2, y, width // 2, max(2, width // 7), shadow)
    im.ellipse(x + width // 2, y, width // 2 - 2, max(1, width // 8 - 1), INK)
    im.line(x + 2, y + 2, x + width - 2, y + 2, highlight)
    im.line(x + width - 3, y + 4, x + width - 5, y + height - 3, shadow)
    im.line(x + 4, y + height - 3, x + width - 5, y + height - 4, shadow)


def mint(im, x, y, large=False):
    rise = 21 if large else 12
    im.line(x, y, x - 5, y - rise, GREEN)
    im.line(x + 3, y, x + 8, y - rise + 2, GREEN)
    im.line(x - 4, y, x - 11, y - rise + 6, GREEN)
    for base_x, base_y, dx, dy in (
        (x - 4, y - rise + 2, -9, -4), (x - 1, y - rise + 7, 7, -7),
        (x - 3, y - rise + 9, -10, -5), (x + 5, y - rise + 9, 10, -7),
        (x + 8, y - rise + 3, 6, -5), (x - 5, y - 4, -10, -5),
    ):
        scale = 1 if large else 2
        tip_x, tip_y = base_x + dx // scale, base_y + dy // scale
        leaf(im, base_x, base_y, tip_x, tip_y, 3 if large else 2, GREEN)
        im.line((base_x + tip_x) // 2, (base_y + tip_y) // 2, tip_x, tip_y, TUBE)


def rooftop():
    im = Image(BLUE_DARK)
    im.rect(0, 0, 160, 13, WALL)
    im.rect(0, 13, 160, 15, BLUE_DARK)
    im.rect(0, 28, 160, 18, BLUE)
    im.rect(0, 31, 160, 2, GLASS)
    # Washing has been left out in the blue hour. The empty bit of clothesline
    # ends just before his face; all four leaves read against plain sky.
    im.line(0, 9, 23, 14, NAVY)
    im.line(23, 14, 49, 15, NAVY)
    im.line(49, 15, 72, 13, NAVY)
    im.poly([(8, 12), (20, 14), (19, 22), (17, 21), (15, 23), (8, 21)],
            GREEN, BLUE_DARK)
    im.line(11, 15, 11, 19, GLASS)
    im.put(9, 11, BRASS)
    im.put(19, 13, BRASS)
    im.poly([(33, 15), (40, 15), (38, 23), (35, 25), (31, 24),
             (32, 22), (35, 21)], BRUISE)
    im.line(111, 16, 149, 16, VIOLET)
    im.put(102, 9, MIST)
    # The far side of the same neighborhood as Ren's window.
    im.poly([(0, 35), (12, 30), (35, 33), (49, 39), (75, 35), (94, 37),
             (112, 32), (135, 31), (160, 36), (160, 49), (0, 49)], BLUE_DARK)
    for x, y, width in ((0, 29, 18), (19, 34, 13), (33, 26, 21), (55, 36, 16),
                         (73, 31, 23), (96, 35, 17), (114, 28, 14), (130, 35, 16),
                         (147, 27, 13)):
        facade(im, x, y, width, 50 - y, (NAVY, BLUE_DARK, BLUE, GLASS))
    im.line(41, 19, 41, 25, NAVY)
    im.line(38, 20, 45, 20, NAVY)
    im.line(40, 22, 47, 22, NAVY)
    im.rect(0, 47, 160, 13, PIPE)
    im.line(0, 47, 159, 47, GREEN, 2)
    im.line(0, 51, 159, 51, INK)
    im.line(0, 56, 159, 56, GREEN)
    for x in (7, 31, 62, 109, 152):
        im.line(x, 48, x, 57, GREEN)
    im.rect(0, 60, 160, 28, WALL)
    im.poly([(13, 60), (123, 60), (160, 80), (160, 88), (0, 88)], PIPE)
    im.line(0, 84, 46, 60, GREEN)
    im.line(62, 87, 72, 60, GREEN)
    im.line(126, 87, 100, 60, GREEN)
    im.line(0, 78, 159, 78, WALL)
    im.line(0, 67, 159, 67, WALL)
    # Rain in the shallow roof gutter, interrupted around a square drain.
    im.poly([(3, 63), (24, 61), (39, 62), (21, 64), (0, 68)], BLUE_DARK)
    im.line(4, 64, 17, 63, GLASS)
    im.line(136, 80, 146, 78, NAVY, 2)
    im.line(141, 80, 146, 79, GREEN)
    # He leans in toward the mint, with one sleeve just above the table.
    flowers_boy(im, 98, 1, bouquet=False)
    im.line(103, 55, 110, 59, SKIN, 3)
    im.line(110, 59, 119, 57, SKIN, 3)
    im.line(130, 59, 108, 64, INK, 4)
    # Near table with a few saved pots, a trowel, and a loose seed tray.
    im.poly([(28, 61), (115, 56), (145, 66), (56, 77)], WOOD, INK)
    im.line(29, 62, 115, 57, SKIN)
    im.line(56, 75, 145, 65, SKIN)
    im.poly([(56, 77), (145, 67), (144, 73), (56, 83)], BRASS_DARK, INK)
    im.line(59, 80, 61, 87, INK, 3)
    im.line(136, 74, 138, 87, INK, 3)
    im.ellipse(74, 69, 23, 4, INK)
    im.ellipse(111, 65, 15, 3, INK)
    pot(im, 58, 57, 25, 15)
    mint(im, 70, 57, True)
    # An ice-lolly stick becomes a plant label. Salt bloom shows on the clay.
    im.line(76, 55, 79, 48, BRASS_DARK, 2)
    im.line(77, 53, 79, 48, IVORY)
    im.line(61, 64, 64, 65, PEARL)
    im.line(65, 66, 68, 66, SKIN)
    pot(im, 103, 56, 16, 9, True)
    mint(im, 111, 54)
    im.ellipse(119, 64, 4, 2, SKIN)
    im.line(117, 63, 122, 62, PEARL)
    im.line(137, 57, 127, 62, SKIN, 2)
    im.rect(133, 57, 6, 2, CLOTH)
    im.poly([(92, 67), (100, 63), (113, 65), (105, 70)], PIPE, INK)
    im.line(100, 65, 109, 66, TUBE)
    im.line(95, 69, 85, 72, BRASS, 2)
    pot(im, 10, 66, 19, 13, True)
    im.line(19, 65, 24, 54, GREEN)
    leaf(im, 22, 59, 30, 52, 2, GREEN)
    leaf(im, 22, 60, 14, 51, 2, GREEN)
    return im


def pier():
    im = Image(BLUE_DARK)
    im.rect(0, 0, 160, 6, VIOLET)
    im.rect(0, 6, 160, 19, BLUE)
    im.rect(0, 25, 160, 13, GLASS)
    im.ellipse(36, 29, 10, 10, IVORY)
    im.rect(16, 31, 44, 2, GLASS)
    im.line(6, 26, 27, 26, GLASS)
    im.line(109, 15, 130, 15, GLASS)
    im.line(111, 16, 122, 16, GLASS)
    im.poly([(0, 37), (14, 35), (32, 37), (60, 33), (72, 36), (92, 34),
             (114, 39), (160, 37), (160, 44), (0, 44)], BLUE_DARK)
    im.rect(0, 40, 160, 48, BLUE)
    im.rect(0, 51, 160, 37, BLUE_DARK)
    # The sun is broken into a path across the tide. Cool wakes stand clear
    # of the warm light; a black cormorant unfolds both wings at the buoy.
    for x, y, length, color in ((28, 41, 12, TUBE), (23, 43, 17, IVORY),
                                (29, 46, 15, TUBE), (20, 49, 15, GLASS),
                                (31, 52, 17, TUBE), (15, 56, 12, BLUE),
                                (27, 59, 11, GLASS), (7, 64, 11, BLUE),
                                (15, 69, 16, GLASS), (4, 75, 12, BLUE),
                                (17, 80, 11, BLUE)):
        im.line(x, y, x + length, y, color)
    im.poly([(4, 51), (8, 48), (11, 48), (14, 51), (14, 52), (3, 52)], BRASS_DARK)
    im.line(8, 48, 8, 43, NAVY)
    im.line(7, 46, 4, 42, NAVY)
    im.line(9, 46, 12, 42, NAVY)
    im.put(10, 42, NAVY)
    # Timbers widen into the foreground. The worn pavement is on the right.
    im.poly([(76, 40), (160, 39), (160, 88), (36, 88)], PIPE, NAVY)
    im.poly([(122, 42), (160, 41), (160, 88), (91, 88)], WALL)
    for y, x in ((46, 69), (53, 60), (61, 54), (74, 46), (84, 39)):
        im.line(x, y, 159, y - 4, NAVY)
        im.line(x + 1, y + 1, 159, y - 3, GREEN)
    im.line(43, 86, 99, 42, GREEN)
    im.line(70, 86, 112, 42, BLUE_DARK)
    im.line(39, 88, 76, 42, NAVY, 3)
    # The blue bus stop and the short railing toward the stairs.
    im.line(147, 22, 147, 55, NAVY, 2)
    im.rect(143, 17, 9, 10, NAVY)
    im.rect(144, 18, 7, 7, GLASS)
    im.label(146, 19, "3", NAVY)
    for x, top, bottom in ((42, 62, 84), (53, 51, 71), (65, 44, 57), (75, 38, 48)):
        im.line(x, top, x, bottom, NAVY, 2)
        im.put(x + 1, top + 1, GLASS)
    im.line(42, 63, 76, 39, NAVY, 3)
    im.line(43, 62, 75, 39, GLASS)
    # Same reflective work jacket as the hatch. One boot rolls forward
    # while the far knee is still bent. The lead slackens from the raised
    # leather loop all the way to the little tag on the dog's collar.
    im.ellipse(87, 79, 23, 2, NAVY)
    c = paint_portrait(im, "electrician-pier", 63, 8)
    # At the horizon, a cheek and a coat cuff must stay distinct from water.
    im.hardware_palettes = ((BLUE, INK, c["m"], c["l"]),
                            (INK, c["a"], c["b"], c["w"]))
    im.pigment_substitutes = {c[key]: (INK,c["d"],c["m"],c["l"],WOOD,BRASS)
                              for key in "hdmslg"}
    im.pigment_substitutes[c["k"]] = (INK,)
    im.put(88,14,c["k"])
    im.line(87,15,88,15,c["l"])
    im.put(89,17,c["d"])
    leash = [(107,42),(108,49),(113,57),(121,62),(130,64),(138,66)]
    for start, end in zip(leash, leash[1:]):
        im.line(*start, *end, WOOD, 2)
        im.line(*start, *end, IVORY)
    im.focal_areas = [(78,8,93,24,28),(69,25,105,58,8),
                      (67,58,108,81,6),(99,36,113,50,5),(108,48,140,68,3)]
    im.ellipse(137, 79, 21, 3, INK)
    # The dog's ears and long muzzle separate from the dock boards.
    im.line(122, 70, 118, 66, INK, 3)
    im.line(118, 66, 119, 61, WOOD, 2)
    im.poly([(119, 70), (125, 67), (134, 67), (137, 62), (142, 61),
             (147, 64), (153, 65), (153, 70), (144, 72), (142, 78),
             (138, 79), (136, 74), (129, 74), (125, 79), (121, 78)],
            WOOD, INK)
    im.poly([(123, 71), (130, 69), (139, 66), (144, 63), (148, 65),
             (144, 68), (138, 71), (129, 71)], SKIN)
    im.poly([(135, 64), (136, 59), (141, 61), (141, 65)], WOOD, INK)
    im.put(146, 65, INK)
    im.put(151, 66, INK)
    im.line(136, 66, 140, 70, CLOTH, 2)
    im.line(146, 69, 151, 68, PEARL)
    im.line(122, 77, 125, 77, IVORY)
    im.line(139, 73, 140, 77, SKIN)
    im.put(139, 70, BRASS)
    im.put(147, 64, PEARL)
    im.focal_areas.append((119, 60, 153, 78, 6))
    return im
