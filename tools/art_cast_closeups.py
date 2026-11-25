"""Counter conversation plates in visitor speaker-ID order, excluding Kit."""

from art_portraits import paint_portrait
from art_primitives import (
    BLUE, BLUE_DARK, BRASS_DARK, BRUISE, CLOTH, GREEN, INK, NAVY, PIPE, VIOLET,
    WALL, WOOD, Image,
)


def back_rail():
    im = Image(WALL)
    im.rect(0, 13, 160, 2, INK)
    im.line(0, 16, 159, 16, VIOLET)
    im.rect(0, 72, 160, 16, INK)
    im.line(0, 73, 159, 73, VIOLET)
    return im


def hanger(im, x, y):
    im.line(x, y, x + 3, y, VIOLET)
    im.line(x + 3, y, x + 3, y + 7, VIOLET)
    im.line(x + 3, y + 7, x - 4, y + 12, VIOLET)
    im.line(x + 3, y + 7, x + 12, y + 12, VIOLET)
    im.line(x - 3, y + 12, x + 11, y + 12, VIOLET)


TURN_FRAMES = {
    "ella": (6, -6, (32, 14, 94, 75), (43, 35, 83, 52)),
    "electrician": (35, -8, (65, 9, 134, 74), (86, 25, 123, 44)),
    "tourist": (38, -8, (81, 12, 139, 81), (88, 38, 123, 54)),
    "flower-boy": (6, -7, (40, 10, 103, 76), (38, 38, 76, 52)),
    "cleaner": (7, -7, (37, 6, 104, 81), (31, 32, 66, 52)),
    "regular": (3, -8, (23, 10, 86, 80), (27, 37, 56, 59)),
    "miri": (6, -5, (35, 10, 102, 75), (38, 32, 71, 49)),
    "leon": (36, -7, (87, 9, 149, 79), (105, 34, 143, 53)),
}


def speak(im, name, left, top, face, eyes, turned):
    cel = name + "-speaking"
    if turned:
        cel = name + "-turn"
        left, top, face, eyes = TURN_FRAMES[name]
    paint_portrait(im, cel, left, top)
    im.focal_areas = [(*face, 3), (*eyes, 12)]
    return im


def ella(turned=False):
    im = back_rail()
    # The little pair of adjacent hooks is at Ren's shoulder.
    hanger(im, 118, 22)
    hanger(im, 138, 22)
    return speak(im, "ella", 4, -5, (23, 12, 84, 79), (35, 32, 75, 49), turned)


def electrician(turned=False):
    im = Image(PIPE)
    # The old folded-steel fuse box is a dark mass behind her lit profile.
    im.rect(0, 0, 51, 88, NAVY)
    im.rect(4, 14, 36, 48, BLUE_DARK)
    im.rect(7, 18, 29, 37, PIPE)
    for x in (12, 19, 26):
        im.rect(x, 27, 4, 13, NAVY)
        im.rect(x, 30, 4, 4, GREEN)
    im.line(6, 58, 35, 58, BLUE_DARK)
    im.line(10, 64, 10, 87, PIPE, 2)
    im.line(32, 64, 32, 87, PIPE, 2)
    return speak(im, "electrician", 36, -5, (65, 9, 124, 70), (70, 25, 109, 39), turned)


def tourist(turned=False):
    im = back_rail()
    # The tourist faces the coat-check glass. The stair light glances off it
    # below her spectacles, leaving her eyes the brightest shapes in the shot.
    im.rect(0, 0, 32, 72, BLUE_DARK)
    im.rect(29, 0, 5, 72, INK)
    im.line(0, 54, 19, 37, PIPE, 2)
    im.line(1, 63, 24, 42, BLUE)
    im.line(9, 66, 19, 57, PIPE)
    return speak(im, "tourist", 41, -6, (59, 14, 121, 77), (64, 29, 112, 44), turned)


def flower_boy(turned=False):
    im = back_rail()
    # A larger curl has the same outline as the carnation at his collar.
    # One loop of the club's hanging cable stays against the far jamb.
    im.rect(136, 0, 24, 72, BRUISE)
    im.line(145, 0, 141, 24, WALL, 2)
    im.line(141, 24, 143, 37, WALL, 2)
    im.line(143, 37, 148, 41, WALL, 2)
    im.line(148, 41, 152, 36, WALL, 2)
    im.line(152, 36, 153, 0, WALL, 2)
    return speak(im, "flower-boy", 1, -4, (42, 8, 103, 71), (50, 23, 99, 38), turned)


def cleaner(turned=False):
    im = back_rail()
    # Service window from the guest side. Its latch sits above the ledger.
    im.rect(125, 0, 5, 73, INK)
    im.rect(130, 0, 30, 72, PIPE)
    im.line(134, 0, 134, 71, BLUE_DARK)
    im.rect(128, 52, 14, 3, BLUE_DARK)
    im.put(140, 52, GREEN)
    im.poly([(121, 88), (136, 76), (153, 75), (160, 82), (160, 88)], WOOD)
    im.line(137, 78, 151, 77, BRASS_DARK)
    return speak(im, "cleaner", 2, -6, (37, 10, 101, 79), (48, 30, 98, 48), turned)


def regular(turned=False):
    im = back_rail()
    # Light on the rail comes through the stair door he has left ajar.
    im.rect(128, 0, 5, 73, INK)
    im.rect(133, 0, 27, 72, BRUISE)
    im.poly([(145, 0), (159, 0), (159, 12), (135, 36)], CLOTH)
    im.line(135, 44, 159, 27, WALL, 2)
    return speak(im, "regular", 1, -7, (33, 11, 97, 79), (47, 32, 95, 47), turned)


def miri(turned=False):
    im = back_rail()
    # The posted route bends round the swimming baths. Two holes in the
    # bottom corner are from Miri's old ticket punch.
    im.rect(123, 16, 26, 36, INK)
    im.rect(125, 18, 22, 32, BLUE_DARK)
    im.line(128, 22, 141, 22, GREEN)
    im.line(129, 27, 135, 27, BLUE)
    im.line(135, 27, 135, 33, BLUE)
    im.line(135, 33, 142, 38, BLUE)
    im.put(128, 46, INK)
    im.put(131, 46, INK)
    return speak(im, "miri", 1, -6, (39, 16, 103, 75), (51, 31, 99, 45), turned)


def leon(turned=False):
    im = back_rail()
    # A spool and a loose tail are just inside the drawer on the repair side.
    im.ellipse(20, 75, 12, 2, INK)
    im.rect(16, 60, 9, 13, CLOTH)
    im.line(14, 59, 27, 59, BRASS_DARK, 2)
    im.line(14, 73, 27, 73, BRASS_DARK, 2)
    im.line(17, 64, 23, 63, BRUISE)
    im.line(17, 68, 23, 67, BRUISE)
    im.line(24, 69, 32, 74, CLOTH)
    im.line(32, 74, 36, 74, CLOTH)
    return speak(im, "leon", 40, -5, (58, 8, 126, 77), (69, 30, 117, 43), turned)


def closeup_scenes(turned=False):
    for name, draw in (("ella", ella), ("electrician", electrician), ("tourist", tourist),
                       ("flower-boy", flower_boy), ("cleaner", cleaner), ("regular", regular),
                       ("miri", miri), ("leon", leon)):
        yield (name + "-turn" if turned else name + "-speaking"), draw(turned)
