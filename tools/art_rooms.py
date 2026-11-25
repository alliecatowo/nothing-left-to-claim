"""Original room plates for Vesper and the coat check."""

from art_primitives import *


def facade(im, x, y, width, height, style):
    shadow, wall, trim, lights = style
    im.rect(x, y, width, height, shadow)
    im.rect(x + 2, y + 2, width - 4, height - 2, wall)
    im.rect(x + width - 3, y + 3, 2, height - 3, shadow)
    im.line(x, y, x + width - 1, y, trim)
    for j, row in enumerate(range(y + 7, y + height - 3, 7)):
        for i, col in enumerate(range(x + 4, x + width - 4, 6)):
            light = lights if (i * 3 + j * 7 + width) % 9 in (1, 4, 5) else shadow
            im.rect(col, row, 3, 4, shadow)
            im.rect(col + 1, row + 1, 2, 2, light)


def title():
    im = Image(INK)
    # The weather is moving off the harbor. The moon catches a break in one
    # bank of cloud, with the opposite shore still in the rain.
    im.rect(0, 0, 160, 30, WALL)
    im.poly([(0, 7), (34, 7), (42, 10), (61, 10), (63, 12), (32, 13),
             (24, 11), (0, 11)], BRUISE)
    im.poly([(67, 13), (96, 10), (121, 10), (141, 7), (160, 7),
             (160, 24), (0, 34), (0, 23), (48, 23)], VIOLET)
    im.ellipse(133, 11, 6, 6, TUBE)
    im.poly([(111, 11), (129, 11), (132, 13), (146, 13), (149, 15),
             (124, 15), (122, 13), (110, 13)], VIOLET)
    facade(im, 0, 20, 21, 44, (NAVY, BLUE_DARK, BLUE, GLASS))
    facade(im, 15, 29, 20, 34, (INK, WALL, VIOLET, MIST))
    facade(im, 127, 28, 18, 38, (NAVY, BLUE_DARK, BLUE, GLASS))
    facade(im, 140, 23, 20, 49, (INK, WALL, VIOLET, MIST))
    im.rect(0, 61, 160, 27, INK)
    im.poly([(0, 81), (31, 61), (116, 59), (160, 74), (160, 88), (0, 88)], WALL)
    im.poly([(38, 68), (71, 63), (120, 62), (145, 70), (108, 70), (121, 78),
             (94, 83), (45, 78)], BRUISE)
    im.line(3, 80, 38, 61, VIOLET)
    im.line(115, 63, 157, 72, VIOLET)
    # The old civic hall is seen at a slight angle from the road.
    im.poly([(26, 67), (28, 33), (51, 21), (123, 19), (132, 30), (129, 62),
             (114, 68)], PIPE, INK)
    im.poly([(28, 34), (50, 23), (56, 27), (55, 63), (29, 66)], BLUE_DARK, INK)
    # Three courses of glazed brick turn the corner of the municipal canopy.
    im.poly([(48, 22), (122, 18), (129, 21), (133, 28), (129, 31),
             (56, 36), (28, 36)], GREEN, INK)
    im.poly([(50, 23), (122, 19), (127, 21), (56, 26), (39, 32)], TUBE)
    im.poly([(42, 31), (56, 27), (127, 22), (130, 24), (55, 30)], PIPE)
    im.line(54, 31, 130, 26, GREEN)
    im.line(32, 35, 57, 32, PIPE)
    im.line(31, 37, 52, 36, BLUE)
    im.line(31, 47, 52, 44, PIPE)
    im.line(31, 58, 53, 55, BLUE)
    im.line(31, 62, 52, 58, PIPE)
    im.poly([(53, 36), (128, 29), (126, 62), (113, 66), (55, 67)], PIPE, INK)
    im.poly([(58, 42), (125, 36), (124, 60), (113, 64), (58, 64)], INK)
    for x, y in ((58, 40), (70, 39), (110, 37), (120, 36)):
        im.rect(x, y, 5, 22, BLUE_DARK)
        im.line(x + 1, y + 1, x + 1, y + 19, BLUE)
        im.rect(x + 1, y + 10, 3, 2, GREEN)
    im.line(55, 65, 111, 65, GREEN)
    im.line(55, 63, 76, 63, PIPE)
    # A fluorescent sign sits just above the gold square of the doors.
    im.poly([(49, 32), (121, 30), (125, 38), (53, 41)], PINK_DARK, INK)
    im.line(52, 32, 119, 31, PINK_LOW)
    im.label(60, 33, "HERE, FOR NOW", PINK_LIGHT)
    im.poly([(76, 44), (107, 41), (109, 63), (76, 66)], BRASS_DARK, INK)
    im.poly([(78, 45), (91, 43), (91, 62), (78, 63)], BRASS)
    im.poly([(94, 43), (105, 42), (106, 61), (94, 62)], BRASS)
    im.line(79, 46, 89, 45, IVORY)
    im.line(95, 45, 104, 44, IVORY)
    # A shadow behind one pane, the fanlight and paired half-moon handles.
    im.poly([(79, 51), (81, 48), (83, 48), (84, 51), (86, 53),
             (85, 61), (79, 62)], BRASS_DARK)
    im.line(79, 50, 89, 49, IVORY)
    im.line(95, 48, 104, 47, IVORY)
    im.line(86, 55, 89, 55, INK)
    im.line(89, 55, 88, 58, INK)
    im.line(95, 54, 97, 54, INK)
    im.line(95, 54, 96, 57, INK)
    im.line(70, 66, 108, 64, TUBE)
    im.line(66, 69, 114, 66, GREEN)
    im.line(61, 72, 121, 69, PIPE)
    # Broken ribbons from the sign and doors. The road between the ripples
    # stays dark; the streaks taper back to the actual sources of light.
    im.poly([(84, 68), (101, 67), (107, 70), (96, 72), (80, 72)], BRASS_DARK)
    for x, y, length, color in ((83, 70, 14, BRASS), (94, 69, 10, IVORY),
                                 (78, 73, 19, CLOTH), (92, 75, 17, PINK),
                                 (72, 77, 17, PINK_LOW), (89, 79, 11, ROSE),
                                 (56, 82, 24, PINK_LOW), (82, 83, 21, PINK),
                                 (65, 86, 16, CLOTH), (109, 85, 9, PINK_LOW)):
        im.line(x, y, x + length, y, color)
    # Thin streetlamp, half-hidden bicycle rail, and diagonal rain marks.
    im.line(19, 27, 19, 70, INK, 2)
    im.line(12, 27, 19, 27, INK)
    im.line(11, 28, 15, 28, IVORY)
    im.line(128, 67, 159, 72, INK)
    for x in (132, 148):
        im.line(x, 65, x, 74, INK)
    # Someone has just crossed the wet road. The tilted umbrella hides their
    # shoulders, but their shoes break the canopy's reflected arc in the gutter.
    im.ellipse(27, 74, 8, 1, NAVY)
    im.poly([(20, 54), (23, 50), (27, 48), (30, 47), (34, 48),
             (38, 52), (32, 51), (29, 53), (26, 52)], BLUE_DARK, INK)
    im.line(23, 51, 29, 48, BLUE)
    im.line(30, 47, 34, 49, GLASS)
    im.line(30, 51, 29, 60, BLUE)
    im.ellipse(28, 55, 2, 3, INK)
    im.poly([(26, 57), (29, 57), (30, 60), (33, 62), (32, 64), (29, 62),
             (29, 67), (22, 67), (24, 61)], NAVY, INK)
    im.line(25, 59, 23, 64, BLUE)
    im.line(25, 67, 22, 72, INK, 2)
    im.line(28, 67, 30, 72, INK, 2)
    im.line(21, 73, 24, 73, BLUE)
    im.line(29, 73, 32, 73, BLUE_DARK)
    # The tram wire sags once against the sky. The bicycle hoops vanish
    # into the shade before the warm doorway.
    im.line(16, 7, 32, 10, INK)
    im.line(32, 10, 53, 10, INK)
    im.line(53, 10, 69, 7, INK)
    im.focal_areas = [(50, 31, 122, 41, 6), (78, 44, 104, 63, 2),
                      (69, 70, 113, 85, 3)]
    return im


def coat_hanger(im, x, y, color, coat=False):
    im.line(x, y, x + 3, y, GREEN)
    im.line(x + 3, y, x + 3, y + 5, GREEN)
    im.line(x + 3, y + 5, x - 4, y + 10, color)
    im.line(x + 3, y + 5, x + 9, y + 10, color)
    im.line(x - 4, y + 10, x + 9, y + 10, color)
    if coat:
        im.poly([(x, y + 7), (x - 5, y + 10), (x - 7, y + 26),
                 (x - 2, y + 26), (x, y + 23), (x, y + 31), (x + 11, y + 31),
                 (x + 12, y + 23), (x + 15, y + 25), (x + 13, y + 10), (x + 8, y + 7)], color, INK)
        im.line(x + 6, y + 8, x + 5, y + 29, BRUISE)
        im.line(x + 9, y + 13, x + 10, y + 25, BRUISE)


def work(variant=0, guest=None, closing=0, campaign=0, guest_x=84):
    im = Image(INK)
    # Two plaster walls and the recessed equipment cage split the depth.
    im.poly([(4, 9), (26, 8), (26, 59), (0, 65), (0, 11)], BLUE_DARK)
    im.rect(25, 8, 93, 56, WALL)
    im.poly([(48, 9), (94, 9), (113, 21), (110, 44), (32, 44)], VIOLET)
    im.rect(118, 8, 42, 54, BRUISE)
    im.line(26, 8, 116, 8, MIST)
    im.line(118, 8, 159, 8, VIOLET)
    im.poly([(0, 42), (25, 35), (119, 43), (160, 41), (160, 66), (0, 66)], PIPE)
    im.line(0, 42, 25, 35, GREEN)
    im.line(0, 48, 22, 48, NAVY)
    im.line(0, 56, 22, 56, NAVY)
    im.line(23, 10, 23, 61, INK)
    im.line(117, 10, 117, 62, INK)
    im.line(154, 11, 154, 60, WALL)
    im.line(5, 6, 5, 12, GREEN)
    im.line(5, 12, 35, 12, PIPE)
    im.rect(37, 8, 60, 7, INK)
    im.rect(39, 10, 28, 2, TUBE if closing < 2 else PIPE)
    im.rect(69, 10, 25, 2, TUBE if variant == 0 and not closing else PIPE)
    if closing < 2:
        im.line(40, 12, 66, 12, GREEN)
    if variant == 0 and not closing:
        im.line(72, 12, 93, 12, GREEN)
    im.line(95, 9, 108, 9, GREEN)
    im.line(108, 9, 108, 4, GREEN)
    # Vesper's old towel hatch. A curved iron lintel and two exposed rows of
    # ceramic tiles locate the counter in the baths. The shutter rolls into a
    # dark pocket, leaving clear plaster across a visitor's eyes and shoulders.
    brace = BRUISE if guest else PIPE
    frame = PIPE if guest else GREEN
    im.rect(24, 17, 89, 47, INK)
    im.poly([(26, 25), (31, 19), (38, 17), (99, 17), (106, 19),
             (111, 24), (111, 61), (26, 61)], frame)
    im.poly([(29, 25), (34, 21), (40, 20), (98, 20), (104, 22),
             (108, 25), (108, 60), (29, 60)], WALL)
    im.line(29, 24, 35, 20, GREEN)
    im.line(35, 20, 41, 19, GREEN)
    im.rect(29, 49, 79, 11, INK)
    im.rect(29, 48, 79, 1, brace)
    for x in (31, 47, 63, 79, 95):
        im.rect(x, 50, 1, 8, brace)
        im.rect(x + 8, 57, 1, 3, brace)
    im.line(29, 56, 107, 56, brace)
    if not guest:
        # The light shows where the top row of pool tiles was taken away.
        # The working tube grazes half a tile farther along the old mortar.
        end = 93 if variant == 0 and not closing else 66
        im.line(39, 21, end, 21, BRUISE)
        im.line(32, 25, 42, 22, VIOLET)
        im.line(34, 47, 48, 47, VIOLET)
    im.line(30, 30, 107, 30, brace)
    for index, x in enumerate((37, 57, 77, 97)):
        if guest and abs(x - guest_x) <= 30:
            continue
        im.line(x + 2, 28, x + 5, 28, GREEN)
        im.put(x + 5, 29, INK)
        if not guest and index == 0:
            # One old wooden hanger has wide curved shoulders and no crossbar.
            im.line(x + 3, 31, x + 3, 36, GREEN)
            im.poly([(x - 6, 40), (x + 2, 36), (x + 5, 36), (x + 11, 39),
                     (x + 12, 42), (x + 9, 41), (x + 3, 39), (x - 6, 43)],
                    BRASS_DARK, INK)
            im.line(x - 4, 40, x + 2, 37, BRASS)
        else:
            coat_hanger(im, x, 32, brace if guest else GREEN)
    if not guest:
        # One old claim tag still hangs on its string after the coat is gone.
        im.line(64, 42, 65, 46, BRASS_DARK)
        im.rect(64, 46, 4, 4, BRASS)
        im.put(65, 47, INK)
    # The club is above this landing. Light reaches the lowest tread.
    shadow, dim, beam, edge = (NAVY, BLUE_DARK, BLUE, GLASS) if campaign == 3 else (
        PINK_DARK, PINK_LOW, PINK, PINK_LIGHT
    )
    if guest:
        # With the counter occupied, the landing reads as reflected light.
        dim, beam, edge = shadow, dim, beam
    im.rect(120, 13, 31, 53, INK)
    im.rect(122, 15, 27, 49, shadow)
    im.poly([(123, 24), (146, 16), (146, 51), (127, 56)], dim)
    im.poly([(128, 24), (146, 18), (146, 38), (133, 48)], beam)
    im.poly([(139, 22), (146, 19), (146, 31), (141, 37), (138, 32)], edge)
    im.line(128, 21, 145, 16, beam)
    for i in range(6):
        y = 37 + i * 4
        im.line(123 + i // 2, y, 148, y, beam if i < 4 else dim)
        im.line(140 - i, y, 148, y, edge if i < 2 else beam)
        im.rect(122, y + 1, 27, 2, shadow)
    im.line(127, 30, 150, 49, INK, 2)
    im.line(129, 29, 148, 46, beam)
    im.line(139, 40, 139, 49, INK)
    im.line(123, 63, 151, 63, GREEN)
    if closing:
        door, door_edge = (PIPE, GREEN) if closing == 1 else (WALL, VIOLET)
        if campaign == 3:
            door, door_edge = (BLUE_DARK, BLUE) if closing == 1 else (WALL, BLUE_DARK)
        im.rect(122, 15, 27, 48, WALL)
        im.rect(125, 16, 23, 46, door)
        im.line(126, 18, 126, 60, door_edge)
        im.line(128, 17, 146, 17, door_edge)
        im.line(145, 28, 145, 51, WALL if closing == 1 else INK)
        if campaign == 3:
            im.line(127, 61, 143, 61, BLUE if closing == 1 else BLUE_DARK)
        im.rect(136, 38, 5, 2, BRASS)
        im.rect(126, 59, 20, 2, INK)
        if closing == 2:
            for y in (17, 31, 45):
                im.rect(29, y, 78, 1, VIOLET)
    im.rect(8, 18, 12, 17, INK)
    im.rect(10, 20, 8, 13, TUBE if variant == 2 else GREEN)
    for y in (22, 24, 27, 30):
        im.line(12, y, 15, y, PIPE)
    if campaign:
        # Fresh brass hinges stand out from the dark painted jamb.
        for y in (23, 53):
            im.rect(146, y, 5, 7, BRASS_DARK)
            im.rect(147, y + 1, 3, 5, BRASS)
            im.put(147, y + 1, IVORY)
            im.put(149, y + 5, INK)
    if campaign >= 2:
        im.rect(5, 17, 18, 20, INK)
        im.rect(6, 18, 16, 16, IVORY)
        im.label(8, 20, "BUS", BRASS_DARK)
        im.label(12, 27, "3", BRASS_DARK)
        im.line(8, 35, 19, 35, GREEN)
    if campaign == 3 and not closing:
        # The brighter rail strip catches the new blue light at closing.
        im.line(130, 30, 138, 37, BLUE if guest else GLASS)
        im.line(139, 38, 146, 44, BLUE)
    im.ellipse(105, 52, 1, 1, GREEN)
    if guest is not None:
        guest(im, guest_x, variant)
    # Countertop, ledger, numbered ticket dispenser, and a mop handle.
    im.poly([(8, 60), (123, 60), (160, 73), (0, 75)], WOOD, INK)
    im.poly([(33, 61), (114, 61), (131, 70), (20, 72)], BRASS_DARK)
    im.line(9, 60, 123, 60, SKIN)
    # At the left the varnish has been polished through by elbows. To the
    # right one long cut in the laminate shows the pale substrate.
    im.poly([(11, 63), (24, 62), (47, 62), (32, 65), (15, 66)], BRASS_DARK)
    im.line(67, 68, 86, 67, BRASS)
    im.line(89, 66, 102, 65, BRASS)
    im.line(100, 71, 139, 70, SKIN)
    im.poly([(0, 75), (160, 73), (160, 88), (0, 88)], PIPE, INK)
    im.rect(0, 80, 160, 8, BLUE_DARK)
    im.line(0, 75, 158, 73, GREEN, 2)
    im.line(9, 83, 146, 83, WALL)
    im.rect(27, 78, 62, 10, WALL)
    im.rect(29, 80, 58, 8, INK)
    im.label(32, 82, "COAT CHECK", MIST)
    im.poly([(26, 64), (52, 63), (61, 70), (25, 71)], INK)
    im.poly([(27, 64), (51, 63), (57, 69), (28, 70)], IVORY)
    im.line(40, 64, 43, 69, BRASS_DARK)
    im.line(30, 66, 38, 66, BRASS)
    im.line(31, 68, 38, 68, BRASS)
    im.line(44, 65, 50, 65, BRASS)
    im.line(45, 67, 52, 67, BRASS)
    # Coiled two-part ticket stock in the green enamel machine.
    im.rect(108, 63, 15, 7, INK)
    im.poly([(108, 64), (111, 61), (118, 61), (122, 64), (121, 68),
             (109, 68)], GREEN)
    im.line(111, 62, 117, 62, TUBE)
    im.line(110, 65, 120, 65, PIPE)
    im.rect(113, 66, 5, 4, IVORY)
    im.put(115, 68, BRASS_DARK)
    im.line(9, 57, 11, 32, BRASS_DARK)
    im.ellipse(10, 58, 6, 2, GREEN)
    if not guest:
        # A recessed brass pull on the drawer. Once it runs properly, its
        # partly open lip exposes the same pair of bus coins the Cleaner found.
        im.line(102, 78, 132, 77, NAVY)
        if variant == 2 and not closing and not campaign:
            im.poly([(95, 77), (139, 76), (136, 80), (97, 81)], INK)
            im.ellipse(127, 78, 3, 1, BRASS_DARK)
            im.ellipse(132, 77, 2, 1, BRASS)
            im.line(125, 78, 128, 77, TUBE)
            im.line(97, 80, 135, 79, GREEN)
        im.poly([(111, 82), (113, 80), (121, 80), (123, 82), (120, 83),
                 (114, 83)], BRASS_DARK, INK)
        im.line(114, 81, 120, 81, GREEN if closing else BRASS)
        if closing:
            # The closing total is already in. The pencil keeps the place
            # beneath the shut cloth ledger until the morning shift.
            im.poly([(25, 63), (49, 61), (59, 67), (57, 70), (27, 71)], NAVY, WOOD)
            im.poly([(26, 63), (49, 62), (56, 67), (28, 69)], BLUE_DARK)
            im.line(28, 69, 54, 67, TUBE)
            im.line(29, 65, 31, 67, BLUE)
            im.line(47, 66, 61, 61, BRASS)
            im.put(61, 61, IVORY)
    if closing == 2 and not guest:
        # In the last instant the tube has gone out. A little blue light
        # still works in under the fire door and along the enamel counter lip.
        darkened = {TUBE: GREEN, GREEN: PIPE, SKIN: BRASS_DARK, IVORY: BRASS,
                    BRASS: BRASS_DARK, BLUE: BLUE_DARK, MIST: VIOLET}
        im.pixels = bytearray(darkened.get(v, v) for v in im.pixels)
        im.line(127, 61, 145, 61, BLUE)
        im.line(128, 62, 135, 62, BLUE_DARK)
        im.line(128, 65, 141, 66, BLUE_DARK)
    return im


def night_window(im, dawn=False):
    # The water tank, the fire escape and a single occupied kitchen across
    # the court all sit behind the sash. The sill is still a storage anchor.
    im.rect(55, 11, 50, 39, INK)
    im.rect(57, 13, 46, 35, BLUE_DARK)
    im.rect(57, 13, 46, 10, BLUE)
    im.poly([(57, 16), (74, 16), (79, 14), (100, 14), (100, 16),
             (79, 17), (73, 19), (57, 19)], GLASS if dawn else BLUE_DARK)
    im.poly([(57, 31), (67, 26), (72, 25), (76, 28), (78, 28),
             (78, 48), (57, 48)], NAVY)
    im.rect(70, 20, 6, 8, NAVY)
    im.line(69, 20, 73, 18, NAVY)
    im.line(73, 18, 77, 20, NAVY)
    im.line(71, 21, 74, 21, GLASS if dawn else BLUE)
    im.line(66, 31, 72, 28, BLUE)
    im.rect(84, 24, 19, 24, BLUE_DARK)
    im.line(83, 24, 103, 24, NAVY, 2)
    im.rect(87, 28, 7, 7, NAVY)
    im.rect(88, 29, 5, 4, IVORY)
    im.line(90, 29, 91, 32, BRASS_DARK)
    im.rect(96, 30, 4, 4, NAVY)
    im.line(84, 36, 102, 36, BLUE)
    im.line(95, 37, 87, 44, NAVY, 2)
    im.line(87, 44, 99, 44, NAVY)
    im.line(88, 41, 88, 43, BLUE)
    im.line(99, 39, 99, 43, BLUE)
    im.line(56, 48, 104, 48, GLASS)
    im.line(80, 13, 80, 47, INK, 2)


def home(pink=False, dawn=False):
    im = Image(BRUISE)
    im.rect(0, 0, 160, 6, INK)
    # Steam pipe beneath the ceiling, with a sleeve joint over the door.
    im.rect(0, 3, 111, 2, WOOD)
    im.rect(29, 2, 4, 4, BRASS_DARK)
    im.rect(87, 2, 4, 4, BRASS_DARK)
    im.rect(0, 6, 160, 4, WALL)
    im.poly([(34, 11), (52, 11), (52, 56), (34, 61)], WALL)
    im.poly([(52, 11), (101, 11), (103, 32), (103, 43), (94, 58), (51, 57)], BLUE_DARK)
    im.poly([(95, 9), (159, 9), (159, 54), (135, 63), (123, 44)], BRUISE)
    if dawn:
        # The first light clears the window frame and falls past the radio.
        im.poly([(99, 34), (115, 34), (139, 49), (122, 49), (101, 44)], BLUE_DARK)
        im.poly([(103, 38), (112, 38), (127, 46), (119, 46)], BLUE)
    im.line(34, 11, 50, 11, VIOLET)
    im.line(34, 14, 34, 59, VIOLET)
    im.line(108, 11, 123, 26, VIOLET)
    im.rect(0, 61, 160, 27, WOOD)
    im.line(0, 59, 159, 59, WALL, 2)
    im.line(0, 62, 159, 62, CLOTH)
    im.poly([(0, 63), (51, 63), (30, 88), (0, 88)], WALL)
    im.poly([(79, 63), (110, 63), (133, 88), (65, 88)], BRASS_DARK)
    im.poly([(107, 65), (151, 62), (160, 77), (160, 88), (137, 88)], BRASS_DARK)
    if dawn:
        im.poly([(87, 63), (100, 63), (115, 88), (97, 88)], BLUE_DARK)
        im.line(99, 83, 106, 83, BLUE)
    for i in range(8):
        x = i * 21 + 4
        im.line(x, 63, x * 2 - 77, 88, WOOD)
    im.line(43, 87, 71, 87, SKIN)
    im.line(126, 80, 147, 78, BRASS_DARK)
    im.line(80, 85, 100, 85, BRASS)
    # Window, curtain, and the neighboring apartments.
    night_window(im, pink or dawn)
    if dawn:
        im.line(57, 21, 102, 21, GLASS)
        im.rect(82, 34, 3, 2, GLASS)
    im.poly([(52, 11), (58, 11), (60, 39), (65, 47), (51, 50)], WALL)
    im.line(55, 13, 57, 42, VIOLET)
    im.line(56, 44, 61, 46, CLOTH)
    im.line(51, 10, 107, 10, SKIN)
    im.line(54, 11, 54, 47, BLUE_DARK)
    im.line(105, 12, 105, 31, VIOLET)
    im.rect(53, 49, 54, 3, WOOD)
    im.line(53, 49, 106, 49, PEARL)
    if pink:
        im.poly([(95, 46), (102, 35), (126, 36), (126, 43), (117, 49), (111, 51)], PINK_LOW)
        im.poly([(97, 45), (105, 39), (118, 39), (117, 43), (106, 47)], PINK)
        im.ellipse(95, 46, 4, 3, PINK_LIGHT)
        im.put(96, 45, PINK_DARK)
    # Door, bare hook, clip, shallow shelves.
    im.rect(3, 12, 31, 52, INK)
    im.rect(5, 14, 27, 49, WOOD)
    im.line(6, 15, 30, 15, SKIN)
    im.line(7, 17, 7, 62, SKIN)
    im.rect(10, 19, 17, 24, BRASS_DARK)
    im.line(10, 19, 26, 19, SKIN)
    im.line(8, 15, 8, 62, BRASS_DARK)
    im.line(27, 20, 27, 41, INK)
    im.rect(10, 49, 17, 11, BRASS_DARK)
    im.line(11, 49, 26, 49, SKIN)
    im.rect(13, 23, 10, 4, WOOD)
    im.line(17, 24, 20, 24, PEARL)
    im.line(20, 24, 20, 27, PEARL)
    im.rect(26, 44, 4, 2, IVORY)
    im.rect(41, 16, 4, 2, PEARL)
    im.line(42, 18, 43, 21, SKIN)
    for y in (22, 35):
        im.rect(115, y, 38, 3, WALL)
        im.line(115, y, 152, y, SKIN)
        im.line(148, y + 2, 148, y + 6, WOOD)
    # A threadbare rug and folded bedding rest inside the worn boards.
    im.poly([(14, 78), (34, 64), (69, 70), (97, 86), (72, 88), (16, 88)], BRUISE, WALL)
    im.line(48, 87, 94, 85, CLOTH)
    im.line(51, 84, 87, 82, CLOTH)
    im.poly([(8, 72), (26, 53), (65, 57), (78, 81), (39, 87)], WALL, INK)
    im.poly([(13, 70), (28, 54), (62, 58), (73, 79), (39, 85)], VIOLET)
    im.poly([(17, 69), (28, 58), (45, 61), (33, 73)], MIST, WALL)
    im.line(19, 68, 32, 71, VIOLET)
    im.poly([(34, 74), (46, 62), (64, 64), (73, 79), (39, 85)], CLOTH, WALL)
    im.poly([(35, 74), (46, 63), (64, 64), (66, 68), (54, 71), (43, 79)], ROSE)
    # A patch cut from a second blanket, its hem following the pull toward
    # the pillow. The open sill and storage anchors remain empty for belongings.
    im.poly([(49, 69), (56, 67), (62, 73), (54, 76)], CLOTH)
    im.line(49, 69, 51, 70, IVORY)
    im.line(52, 73, 54, 74, ROSE)
    im.line(58, 73, 60, 72, ROSE)
    im.line(38, 78, 46, 77, ROSE)
    im.line(39, 81, 69, 76, BRUISE)
    im.line(41, 82, 70, 77, ROSE)
    im.line(17, 70, 39, 85, MIST)
    # The pillow is creased under one ear; the blanket comes away in one
    # folded corner. Their room looks slept in even before the first keepsake.
    im.line(23, 64, 29, 63, VIOLET)
    im.line(29, 63, 34, 64, VIOLET)
    im.line(24, 68, 30, 65, VIOLET)
    im.poly([(65, 66), (68, 69), (70, 75), (66, 74), (63, 72)], BRUISE)
    im.line(64, 69, 67, 73, MIST)
    im.rect(79, 62, 18, 2, SKIN)
    im.rect(79, 64, 18, 13, WOOD)
    im.line(81, 76, 81, 81, INK)
    im.line(94, 76, 94, 81, INK)
    im.poly([(113, 52), (149, 52), (155, 59), (109, 59)], SKIN, INK)
    im.rect(111, 59, 43, 4, WOOD)
    im.line(113, 59, 151, 59, PEARL)
    im.line(128, 55, 150, 56, PEARL)
    im.line(115, 62, 114, 79, INK, 2)
    im.line(149, 61, 152, 77, INK, 2)
    # Two low work shoes dry under the kitchen table, toes turned away
    # from its drip. They sit clear of all six storage and window anchors.
    im.ellipse(128, 79, 10, 2, WOOD)
    im.poly([(122, 72), (126, 71), (128, 74), (132, 74),
             (134, 76), (132, 77), (121, 77)], BRASS_DARK, INK)
    im.poly([(119, 75), (124, 74), (127, 77), (132, 78), (132, 80),
             (128, 81), (117, 80)], WOOD, INK)
    im.line(120, 76, 123, 76, BRASS)
    im.line(126, 78, 129, 78, BRASS_DARK)
    im.line(118, 80, 128, 81, BRASS_DARK)
    # Enamel kettle with an iron bail, a blue chip, and a cup with visible tea.
    im.ellipse(125, 47, 5, 6, INK)
    im.ellipse(125, 46, 3, 4, BRUISE)
    im.poly([(119, 52), (119, 49), (122, 46), (128, 46), (131, 50),
             (132, 53), (130, 55), (122, 55)], IVORY, WOOD)
    im.line(121, 51, 115, 46, TUBE, 2)
    im.line(120, 53, 123, 54, GREEN)
    im.line(123, 47, 127, 47, BRASS)
    im.rect(139, 48, 7, 6, IVORY)
    im.ellipse(142, 48, 3, 1, WOOD)
    im.line(146, 49, 148, 49, IVORY)
    im.line(148, 49, 148, 52, IVORY)
    im.put(147, 53, IVORY)
    # A cheap radio and a reasonably healthy plant.
    im.rect(121, 27, 16, 8, NAVY)
    im.rect(122, 28, 14, 5, BLUE_DARK)
    im.rect(124, 29, 5, 3, BLUE)
    im.line(132, 30, 134, 30, GLASS)
    im.line(136, 26, 141, 23, BLUE)
    im.rect(143, 13, 7, 9, BRASS_DARK)
    im.rect(142, 14, 9, 2, BRASS)
    im.line(146, 14, 146, 6, GREEN)
    im.ellipse(143, 8, 3, 2, GREEN)
    im.ellipse(149, 5, 3, 2, GREEN)
    im.ellipse(149, 11, 2, 1, TUBE)
    return im


def closing_sheet():
    im = Image(INK)
    im.rect(0, 0, 160, 31, WALL)
    im.poly([(0, 10), (96, 1), (159, 3), (159, 25), (110, 31), (0, 31)], BRUISE)
    im.line(0, 28, 39, 22, VIOLET)
    im.line(118, 28, 159, 23, VIOLET)

    # The blue cloth cover and a sheaf of numbered forms under the lamp.
    im.poly([(16, 7), (126, 3), (137, 25), (29, 31)], NAVY, INK)
    im.poly([(18, 5), (125, 1), (136, 23), (28, 29)], BLUE_DARK)
    im.line(22, 8, 31, 28, BLUE, 2)
    im.poly([(26, 6), (118, 3), (128, 21), (35, 26)], BRASS_DARK, INK)
    im.poly([(27, 4), (117, 2), (125, 19), (34, 24)], BRASS)
    im.line(28, 4, 116, 2, IVORY)
    im.line(34, 23, 124, 18, IVORY)
    im.line(35, 9, 72, 8, BRASS_DARK)
    im.line(37, 13, 117, 10, BRASS_DARK)
    im.line(39, 17, 119, 14, BRASS_DARK)
    im.line(89, 6, 94, 17, BRASS_DARK)
    im.line(101, 6, 108, 5, IVORY)
    im.line(104, 8, 113, 7, IVORY)

    # The marked column has four tallies crossed by a fifth. Two brass
    # eyelets secure a reinforcing strip where the forms tear away.
    for x in (49, 53, 57, 61):
        im.line(x, 15, x + 1, 19, WOOD)
    im.line(48, 19, 62, 14, WOOD)
    for x, y in ((28, 10), (31, 18)):
        im.ellipse(x, y, 2, 1, IVORY)
        im.put(x, y, INK)

    # The blue duplicate is still attached. Its matching punched corner
    # and curling serial stub hang out below the front sheet.
    im.poly([(64, 24), (88, 21), (91, 25), (88, 26), (69, 29)],
            BLUE, BLUE_DARK)
    im.line(68, 25, 84, 23, GLASS)
    for x, y in ((72, 26), (77, 25), (82, 25)):
        im.put(x, y, NAVY)
    # A brass spring clip pins the two forms to the top of a blue board.
    im.poly([(50, 4), (52, 1), (65, 0), (69, 2), (68, 5),
             (53, 7), (50, 6)], BRASS_DARK, WOOD)
    im.line(53, 3, 64, 2, IVORY)
    im.line(54, 6, 66, 4, BRASS)
    # A short pencil, with its graphite tip over the margin.
    im.poly([(106, 21), (144, 6), (147, 8), (109, 23), (103, 23)], INK)
    im.line(109, 21, 144, 7, BRASS, 2)
    im.line(108, 22, 113, 20, IVORY)
    im.line(141, 8, 145, 7, ROSE)
    im.rect(0, 31, 160, 1, INK)
    return im


def flat_notes():
    im = Image(INK)
    im.rect(0, 0, 160, 31, BRUISE)
    im.rect(0, 24, 160, 7, WALL)
    im.line(0, 25, 159, 25, VIOLET)

    # The post comes from a real place; a striped awning and sewing pin
    # share the stamp. Keep its full silhouette in the top two art rows,
    # above the selectors for Ren's post and workbook.
    im.poly([(29, 6), (62, 1), (86, 12), (45, 21)], SKIN, WOOD)
    im.line(33, 7, 56, 10, IVORY)
    im.poly([(54, 5), (120, 1), (126, 13), (59, 17)], IVORY, WOOD)
    im.line(59, 7, 86, 5, BRASS)
    im.line(61, 10, 80, 9, BRASS)
    im.rect(104, 3, 12, 9, BLUE_DARK)
    im.line(105, 5, 114, 5, TUBE)
    for x in (106, 109, 112):
        im.line(x, 6, x - 1, 8, GLASS)
    im.line(109, 10, 114, 7, TUBE)
    im.line(94, 1, 96, 11, BRASS_DARK, 2)
    im.line(95, 2, 96, 8, IVORY)
    # The postmark continues onto the envelope. Its incomplete outer ring and
    # three cancelling strokes leave the little blue awning visible.
    for x,y,x2,y2 in ((97,5,99,3),(99,3,102,3),(103,4,104,6),
                       (104,7,102,10),(98,10,96,8),(101,10,109,9),
                       (104,12,113,10)):
        im.line(x, y, x2, y2, BRASS_DARK)
    return im
