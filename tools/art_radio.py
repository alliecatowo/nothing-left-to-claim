"""The apartment radio, framed from the chair by the window."""

from art_primitives import (
    BLUE, BLUE_DARK, BRASS, BRASS_DARK, CLOTH, GLASS, INK, IVORY, MIST,
    NAVY, PEARL, PIPE, SKIN, VIOLET, WALL, WOOD, Image,
)


def radio():
    im = Image(WALL)
    im.rect(0, 0, 160, 8, INK)
    im.poly([(0, 7), (32, 7), (54, 35), (42, 62), (0, 62)], VIOLET)
    im.rect(106, 8, 54, 40, BLUE_DARK)
    im.rect(111, 10, 49, 34, NAVY)
    im.line(110, 8, 110, 48, BLUE)
    im.line(119, 10, 119, 42, BLUE_DARK)
    im.line(138, 10, 138, 44, BLUE_DARK)
    im.line(111, 40, 159, 40, BLUE)
    im.poly([(111, 34), (122, 29), (135, 33), (148, 27), (160, 29),
             (160, 44), (111, 44)], BLUE_DARK)
    im.line(123, 15, 121, 20, BLUE)
    im.line(132, 17, 130, 24, BLUE)
    im.line(152, 15, 150, 21, BLUE)
    im.put(144, 28, GLASS)

    # Worn window ledge, pencil, and the radio's slack power cord.
    im.poly([(0, 59), (160, 46), (160, 88), (0, 88)], WOOD)
    im.poly([(0, 65), (160, 52), (160, 63), (0, 79)], BRASS_DARK)
    im.line(0, 64, 159, 50, BRASS, 2)
    im.line(1, 78, 81, 71, SKIN)
    im.line(105, 74, 159, 69, BRASS)
    im.poly([(0, 78), (160, 65), (160, 88), (0, 88)], BLUE_DARK)
    im.line(0, 83, 159, 70, BLUE)
    im.line(0, 75, 108, 68, VIOLET)
    im.ellipse(100, 65, 53, 5, INK)
    im.line(133, 56, 142, 60, INK, 2)
    im.line(142, 60, 152, 63, INK, 2)
    im.line(152, 63, 159, 62, INK, 2)
    im.line(13, 73, 36, 71, BRASS)
    im.put(12, 73, IVORY)
    im.put(37, 71, INK)

    # Someone hung a narrow strip of tape under the cord where its cloth
    # insulation frays. A little afternoon light reaches the thread.
    im.poly([(138, 55), (143, 58), (142, 62), (137, 59)], SKIN, WOOD)
    im.line(139, 57, 141, 58, IVORY)
    # The telescoping aerial is bent at the thinnest joint.
    im.line(98, 24, 128, 5, INK, 3)
    im.line(99, 23, 123, 8, BLUE, 2)
    im.line(123, 8, 138, 10, GLASS)
    im.put(137, 9, IVORY)

    # Molded blue enamel case and the light caught on its bevel.
    im.poly([(24, 26), (37, 20), (125, 19), (139, 26), (140, 56),
             (132, 65), (27, 68), (17, 60), (17, 33)], NAVY, INK)
    im.poly([(24, 27), (38, 22), (125, 21), (136, 26), (124, 29),
             (28, 33), (20, 36)], BLUE)
    im.line(39, 23, 122, 22, GLASS)
    im.line(23, 32, 39, 25, BLUE_DARK)
    im.poly([(130, 29), (137, 27), (138, 55), (132, 62), (127, 62)], PIPE)
    im.line(136, 30, 137, 52, BLUE)
    im.poly([(20, 35), (31, 31), (131, 29), (131, 61), (124, 64),
             (25, 67), (20, 62)], BLUE_DARK)
    im.line(22, 36, 29, 33, BLUE)
    im.line(25, 65, 125, 62, BLUE)
    im.line(25, 67, 25, 69, INK, 4)
    im.line(121, 65, 121, 67, INK, 4)

    # The speaker cloth has two worn spots and a repaired corner.
    im.poly([(29, 37), (67, 36), (73, 41), (72, 57), (66, 62),
             (28, 63), (24, 59), (24, 41)], INK)
    im.poly([(29, 39), (65, 38), (70, 42), (69, 56), (65, 59),
             (29, 61), (27, 58), (27, 43)], VIOLET)
    for y in range(42, 59, 2):
        im.line(29, y, 68 - (y == 58) * 4, y - 1, WALL)
        im.line(30, y, 42, y, MIST if y < 48 else VIOLET)
    im.line(61, 41, 62, 55, WALL)
    # A cross-stitch darn pulls one corner of the speaker cloth off-grain.
    for x, y in ((52, 50), (55, 51), (58, 52), (61, 53)):
        im.line(x, y, x + 1, y + 2, CLOTH)
        im.put(x + 1, y, MIST)
    im.line(32, 59, 37, 58, CLOTH)
    im.put(36, 57, MIST)

    # Amber scale behind scratched glass, and a knurled tuning knob.
    im.poly([(77, 35), (122, 34), (126, 38), (126, 47), (123, 51),
             (77, 53), (75, 49), (75, 39)], INK)
    im.poly([(79, 37), (121, 36), (123, 39), (123, 46), (121, 48),
             (78, 50), (77, 47), (77, 40)], BRASS_DARK)
    im.line(79, 38, 120, 37, BRASS)
    im.line(80, 46, 120, 44, BRASS)
    for x in range(82, 121, 4):
        y = 43 - (x - 82) // 16
        im.line(x, y, x, y + (2 if x % 8 == 2 else 1), IVORY)
    # The moving brass needle falls on these three grease-pencil ticks.
    # A gap each side leaves the needle legible against the printed scale.
    for station_x in (87, 100, 113):
        im.rect(station_x - 2, 39, 5, 6, BRASS_DARK)
        im.line(station_x - 2, 46, station_x + 1, 46, IVORY)
        im.put(station_x - 1, 47, BRASS)
    im.line(110, 38, 115, 39, BRASS)
    im.line(80, 39, 91, 38, IVORY)
    im.line(95, 38, 98, 38, IVORY)
    im.line(106, 47, 117, 46, BRASS)
    im.put(115, 42, PEARL)
    im.rect(77, 54, 28, 7, NAVY)
    im.line(78, 55, 103, 55, BLUE)
    im.rect(81, 57, 19, 2, INK)
    im.put(86, 57, BRASS_DARK)
    im.put(97, 57, BRASS_DARK)
    im.ellipse(118, 55, 7, 6, INK)
    im.ellipse(117, 54, 5, 5, BLUE)
    im.line(114, 51, 117, 50, GLASS)
    im.line(119, 54, 119, 57, BLUE_DARK)
    im.put(115, 53, IVORY)
    # A latch on the cassette door distinguishes it from the tuning window.
    im.line(80,56,85,56,GLASS)
    im.line(80,58,84,58,BLUE)
    im.line(100,57,102,57,BRASS)
    im.focal_areas = [(77,35,125,51,8),(78,54,106,62,4)]
    return im
