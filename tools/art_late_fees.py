"""The Late Fees' first paid performance, seen from a folding chair in the hall."""

from art_portraits import paint_portrait
from art_primitives import (
    BLUE, BLUE_DARK, BRASS, BRASS_DARK, BRUISE, CLOTH, GLASS, GREEN,
    INK, IVORY, NAVY, PEARL, PIPE, ROSE, SKIN, TUBE, VIOLET, WALL, WOOD, Image,
)


def hall(im):
    # Evening through the glass partition. The nearest fitting still has a tube.
    im.rect(0, 0, 62, 46, BLUE_DARK)
    # The hall used to be one of the bath-house changing rooms. Leaded
    # fanlights, one open transom and a drawn curtain make a small stage.
    im.ellipse(30, 26, 23, 20, PIPE)
    im.ellipse(30, 26, 20, 17, BLUE)
    im.rect(10, 26, 41, 13, BLUE_DARK)
    im.line(30, 10, 30, 39, NAVY, 2)
    im.line(11, 26, 50, 26, PIPE, 2)
    im.line(16, 16, 28, 25, PIPE)
    im.line(44, 16, 33, 25, PIPE)
    im.rect(0, 41, 62, 5, PIPE)
    im.rect(57, 0, 6, 43, WALL)
    im.rect(63, 0, 97, 4, PIPE)
    im.rect(89, 0, 38, 3, BRASS_DARK)
    im.line(94, 1, 120, 1, IVORY)
    im.poly([(151, 0), (159, 0), (159, 46), (154, 45), (151, 39),
             (155, 23)], BRUISE)
    im.line(157, 4, 156, 18, CLOTH)
    im.rect(63, 42, 92, 5, PIPE)
    im.rect(0, 47, 160, 3, INK)
    im.rect(0, 50, 160, 38, BRASS_DARK)
    im.poly([(66, 50), (137, 50), (155, 88), (30, 88)], BRASS)
    im.line(0, 64, 159, 64, WOOD)
    im.line(0, 82, 159, 82, WOOD)
    for x, y in [(33, 56), (93, 73), (139, 59)]:
        im.line(x, y, x + 9, y, BRASS_DARK)
    # A loose page has skidded almost under the front row.
    im.poly([(18, 75), (32, 71), (42, 75), (26, 80)], IVORY, BRASS_DARK)
    im.line(24, 75, 31, 73, BRASS)
    im.line(28, 76, 35, 74, BRASS)
    im.poly([(36, 74), (39, 72), (42, 75)], TUBE)
    # Three folded metal chairs against the window wall.
    for x in (2, 11):
        im.line(x, 36, x + 11, 62, PIPE, 2)
        im.line(x + 2, 37, x + 12, 59, GREEN)
        im.line(x + 1, 36, x + 8, 36, GREEN, 2)
        im.poly([(x + 2, 38), (x + 9, 38), (x + 12, 46), (x + 5, 46)], NAVY)


def singer(im):
    # May lifts one finger off the page before singing the fourth beat.
    # Rehearsal has pulled one curtain across the middle pane. A dark
    # backdrop keeps her raised finger clear of both the leaded glass and
    # June's hand, even when they fall in the same tile.
    im.poly([(19,0),(56,0),(54,10),(51,22),(52,40),(48,44),(24,44),
             (23,31),(25,13)], WALL)
    im.line(22,1,26,14,VIOLET)
    im.line(53,2,49,18,VIOLET)
    im.line(49,20,49,37,BRUISE)
    im.line(26,42,47,42,BRUISE)
    im.ellipse(31, 68, 12, 2, BRASS_DARK)
    c = paint_portrait(im, "may-count-in", 19, 10)
    im.hardware_palettes = ((WALL, INK, c["s"], c["l"]),
                            (INK, c["b"], c["u"], c["g"]))
    im.pigment_substitutes = {c[key]: (INK,c["d"],c["s"],c["l"],WOOD,BRASS)
                              for key in "hdsl"}


def june(im):
    im.ellipse(78, 82, 13, 2, BRASS_DARK)
    paint_portrait(im, "june-in-step", 56, 2)


def mop_player(im):
    # Her raised boot braces the rim of an upturned wash tub. The string
    # runs from its centre to the mop, with daylight between string and pole.
    im.ellipse(136, 75, 17, 2, BRASS_DARK)
    im.poly([(128,60),(149,60),(155,71),(154,74),(126,74),(123,71)],
            PIPE, NAVY)
    im.ellipse(138, 61, 12, 2, GREEN)
    im.line(126, 64, 151, 64, BLUE)
    im.line(127, 68, 152, 68, GREEN)
    im.line(128, 72, 151, 72, GREEN)
    im.line(130, 65, 129, 69, TUBE)
    paint_portrait(im, "cleaner-floor-bass", 115, 9)
    im.line(142,17,137,61,BRASS_DARK)
    im.line(142,17,141,30,IVORY)
    im.line(140,35,139,44,TUBE)
    im.put(137,61,IVORY)


def late_fees():
    im = Image(WALL)
    hall(im)
    singer(im)
    mop_player(im)
    june(im)
    im.focal_areas = [(63, 5, 87, 28, 5), (118, 12, 142, 34, 8),
                      (22, 10, 44, 35, 22), (20, 35, 44, 65, 5),
                      (61, 17, 100, 46, 10), (71, 3, 86, 22, 13)]
    return im
