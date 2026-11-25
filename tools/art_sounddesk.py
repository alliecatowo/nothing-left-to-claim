"""Ren's three instruments on the coat-check counter in the first light."""

from art_primitives import (
    BLUE, BLUE_DARK, BRASS, BRASS_DARK, BRUISE, CLOTH, GLASS, GREEN,
    INK, IVORY, NAVY, PIPE, ROSE, TUBE, WALL, WOOD, Image,
)


def sound_desk():
    im = Image(PIPE)
    # Morning stripes from the landing window cross the tiled back wall.
    im.rect(0, 0, 160, 27, PIPE)
    # Old swimming-pool tiles. Dawn crawls across them in a single slash,
    # leaving the left-hand bell and the purse in their own pools of light.
    im.poly([(40, 0), (109, 0), (82, 27), (18, 27)], GREEN)
    im.poly([(62, 0), (83, 0), (59, 27), (40, 27)], TUBE)
    for x in range(0, 160, 24):
        im.line(x, 0, x, 11, BLUE_DARK)
        im.line(x + 12, 13, x + 12, 26, BLUE_DARK)
    im.line(0, 12, 159, 12, BLUE_DARK)
    for x, y in ((4, 5), (107, 15), (140, 2)):
        im.line(x, y, x + 5, y, GREEN)
    # A hairline crack traces two pieces of glaze by the end of the sill.
    im.line(132, 13, 128, 17, BLUE_DARK)
    im.line(128, 17, 130, 20, BLUE_DARK)
    im.line(130, 20, 127, 23, BLUE_DARK)
    im.rect(0, 27, 160, 5, INK)
    im.rect(0, 28, 160, 2, BRASS)
    im.rect(0, 32, 160, 44, BRASS_DARK)
    im.rect(0, 76, 160, 12, WOOD)
    im.line(0, 73, 159, 73, BRASS)
    im.line(0, 75, 159, 75, INK)

    # A brass bicycle bell, its sprung thumb lever still attached.
    im.ellipse(30, 63, 22, 5, INK)
    im.ellipse(27, 60, 19, 5, PIPE)
    im.line(39, 56, 47, 50, INK, 4)
    im.ellipse(47, 50, 4, 2, GREEN)
    im.line(46, 49, 49, 49, TUBE)
    im.poly([(8, 55), (10, 44), (15, 37), (22, 33), (30, 33), (37, 36),
             (43, 45), (45, 54), (39, 59), (17, 60)], BRASS, INK)
    im.poly([(12, 48), (16, 39), (24, 35), (32, 36), (27, 39), (18, 43)], IVORY)
    im.poly([(29, 52), (35, 44), (41, 45), (43, 53), (37, 57), (30, 57)], BRASS_DARK)
    im.line(11, 54, 18, 57, IVORY)
    im.line(23, 58, 34, 58, BRASS)
    im.line(24, 34, 29, 34, INK)
    # The reflected window is interrupted by its crossbar in the bell dome.
    im.poly([(17, 42), (21, 38), (24, 37), (22, 41)], IVORY)
    im.line(16, 44, 20, 42, BRASS_DARK)
    im.line(19, 43, 18, 47, TUBE)
    im.put(35, 53, BRASS)

    # The crescent jaw of Miri's punch rests over a torn transit ticket.
    im.poly([(74, 38), (94, 34), (104, 49), (83, 53)], IVORY, INK)
    im.line(82, 44, 95, 41, BRASS)
    for x, y in ((80, 41), (84, 40), (88, 39)):
        im.put(x, y, BRASS_DARK)
    im.poly([(53, 62), (54, 57), (76, 47), (82, 46), (90, 48),
             (99, 45), (102, 48), (96, 54), (86, 55), (79, 56),
             (59, 65)], GREEN, INK)
    im.line(57, 59, 75, 51, TUBE)
    im.poly([(52, 36), (55, 32), (62, 32), (83, 42), (89, 40), (93, 35),
             (99, 34), (101, 38), (97, 44), (86, 49), (79, 49),
             (70, 43), (56, 41)], BLUE_DARK, INK)
    im.line(55, 35, 62, 35, GLASS)
    im.line(62, 35, 77, 42, BLUE)
    im.ellipse(81, 48, 5, 5, NAVY)
    im.ellipse(81, 47, 3, 3, BLUE)
    im.line(80, 45, 82, 45, GLASS)
    for x, y in ((88, 64), (94, 62), (98, 65)):
        im.ellipse(x, y, 2, 1, IVORY)
        im.put(x + 1, y - 1, BRASS_DARK)

    # A wine-coloured purse opened a little way. The brass pull is a loop.
    im.poly([(107, 47), (111, 34), (122, 30), (138, 30), (149, 35),
             (156, 49), (155, 61), (149, 66), (117, 68), (106, 61)], BRUISE, INK)
    im.poly([(108, 47), (119, 41), (142, 39), (151, 40), (154, 50),
             (151, 59), (139, 63), (115, 62)], CLOTH)
    im.line(116, 59, 131, 60, ROSE)
    im.line(132, 60, 149, 56, BRUISE)
    for x, y in ((114, 57), (118, 59), (123, 60), (142, 58), (147, 56)):
        im.line(x, y, x + 1, y, ROSE)
    im.line(141, 44, 146, 42, BRUISE)
    im.line(145, 51, 151, 48, BRUISE)
    im.poly([(108, 43), (116, 34), (128, 32), (142, 33), (148, 36),
             (133, 36), (119, 38)], INK)
    im.line(109, 45, 119, 39, IVORY)
    im.line(119, 39, 150, 36, BRASS)
    for x in range(119, 150, 3):
        im.put(x, 39 - (x - 119) // 10, IVORY)
    im.line(126, 37, 131, 39, BRASS_DARK, 3)
    im.poly([(129, 39), (132, 39), (136, 46), (134, 48), (131, 47)], BRASS, INK)
    im.line(131, 40, 133, 44, IVORY)
    # The purse opens just past its slider. Two staggered rows of teeth
    # part around the dark throat; a loose loop hangs below the brass tab.
    im.poly([(111,44),(119,38),(130,35),(137,36),(132,39),(119,43)], INK)
    im.line(109,45,121,39,BRASS,2)
    im.line(122,39,135,36,BRASS)
    im.line(113,45,126,41,WOOD)
    for x,y in ((113,43),(117,41),(121,40),(125,39),(129,38),(137,37),(141,36),(145,36)):
        im.line(x,y,x+1,y,IVORY)
        im.put(x+1,y+2,BRASS)
    im.poly([(131,37),(134,37),(137,40),(135,43),(132,41)],BRASS,INK)
    im.poly([(135,41),(138,41),(141,47),(139,50),(136,49),(134,45)],BRASS,INK)
    im.line(136,43,138,47,IVORY)
    im.put(138,47,WOOD)
    im.line(136,55,141,53,ROSE)
    # A crescent punched out of the cream ticket lies beside the pivot.
    im.ellipse(95,56,3,2,IVORY)
    im.ellipse(97,55,2,1,BRASS_DARK)
    im.focal_areas = [(123,33,151,51,10),(76,37,100,57,5)]
    for x, name in ((25, "BELL"), (78, "PUNCH"), (132, "ZIP")):
        w = len(name) * 4
        im.rect(x - w // 2 - 3, 78, w + 6, 8, BRASS_DARK)
        im.label(x - w // 2, 79, name, IVORY)
    return im
