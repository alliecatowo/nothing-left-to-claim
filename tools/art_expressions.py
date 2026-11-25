"""Portrait poses for specific lines and choices at Ren's counter."""

from art_people_guests import flowers_boy
from art_people_regular_ella import ella, regular
from art_people_workers import cleaner
from art_primitives import (
    BLUE, BLUE_DARK, BRASS, BRASS_DARK, BRUISE, CLOTH, GLASS, GREEN,
    INK, IVORY, NAVY, PEARL, PINK, PINK_LIGHT, PINK_LOW, PIPE, ROSE,
    SKIN, TUBE, WOOD, Image,
)
from art_rooms import work


def pose(im, x, date, person, *, turn=False, lean=0, drop=0, **details):
    """Pivot the existing portrait at the elbow; leave the rack fixed in place."""
    transparent = 255
    layer = Image(transparent, width=88, height=66)
    origin = layer.width // 2
    layer.source_colors = getattr(im, "source_colors", {})
    person(layer, origin, date, **details)
    im.source_colors = layer.source_colors
    for left, top, right, bottom, weight in getattr(layer, "focal_areas", ()):
        dx0, dx1 = (origin - right + 1, origin - left + 1) if turn else (left - origin, right - origin)
        drift = [round(lean * max(0, 60 - y) / 46) for y in (top, bottom - 1)]
        area = (x + dx0 + min(drift), top + drop, x + dx1 + max(drift), bottom + drop, weight)
        im.focal_areas = getattr(im, "focal_areas", []) + [area]
    for y in range(layer.height):
        offset = round(lean * max(0, 60 - y) / 46)
        for col in range(layer.width):
            color = layer.pixels[y * layer.width + col]
            if color != transparent:
                dx = origin - col if turn else col - origin
                im.put(x + dx + offset, y + drop, color)


def arm(im, points, color):
    im.poly(points, color, INK)


def cleaner_ledger():
    # The near sleeve and hand pass the counter edge and cover the right leaf.
    def looking_down(im, x, date):
        pose(im, x, date, cleaner, turn=True, lean=-7, drop=8)

    im = work(0, looking_down, guest_x=61)
    im.poly([(22, 66), (43, 60), (62, 60), (75, 69), (53, 77),
             (26, 76)], WOOD, INK)
    im.poly([(22, 65), (44, 59), (53, 73), (27, 74)], IVORY, BRASS_DARK)
    im.poly([(44, 59), (62, 59), (73, 68), (53, 73)], TUBE, BRASS_DARK)
    for slip in range(3):
        im.line(28 + slip, 66 + slip * 2, 39 + slip, 63 + slip * 2, BRASS)
        im.line(49 + slip, 63 + slip * 2, 61 + slip, 61 + slip * 2, GREEN)
    arm(im, [(49, 50), (55, 53), (54, 59), (51, 64), (47, 67),
             (42, 65), (45, 59)], BLUE_DARK)
    im.poly([(48, 53), (53, 54), (51, 60), (46, 64), (44, 63)], BLUE)
    im.line(45, 60, 49, 55, GLASS)
    im.poly([(43, 62), (47, 64), (45, 67), (40, 68), (36, 67), (37, 65),
             (41, 65)], SKIN, WOOD)
    im.line(37, 66, 42, 65, PEARL)
    im.line(41, 67, 44, 66, PEARL)
    return im


def two_bows(im, x, date):
    pose(im, x, date, flowers_boy, lean=5, bouquet=False, smiling=True)
    # A finished spray held upright. Two cream bows sit on the dark wrapping.
    arm(im, [(77, 55), (83, 51), (87, 54), (97, 48), (101, 51),
             (97, 57), (87, 61), (80, 59)], CLOTH)
    im.line(85, 57, 94, 54, ROSE)
    for a, b in [((100, 53), (91, 29)), ((100, 53), (103, 24)),
                 ((100, 53), (111, 31))]:
        im.line(*a, *b, GREEN, 2)
    im.poly([(100, 39), (91, 38), (87, 32), (94, 34)], PIPE)
    im.poly([(102, 35), (106, 30), (112, 28), (108, 34)], GREEN)
    for cx, cy in [(91, 28), (97, 24), (104, 21), (110, 28), (99, 31)]:
        im.ellipse(cx, cy, 4, 4, PINK_LOW)
        im.ellipse(cx - 1, cy - 1, 3, 2, PINK)
        im.line(cx - 2, cy - 1, cx, cy - 2, PINK_LIGHT)
    im.poly([(90, 36), (98, 38), (111, 32), (107, 46), (100, 57)], BRUISE, INK)
    im.poly([(90, 36), (99, 40), (100, 53), (94, 45)], WOOD)
    for cx, cy in [(99, 40), (103, 48)]:
        im.poly([(cx, cy), (cx - 6, cy - 3), (cx - 5, cy + 1),
                 (cx, cy + 1), (cx + 5, cy - 3), (cx + 5, cy)], IVORY)
        im.line(cx, cy, cx - 3, cy + 4, IVORY)
        im.line(cx + 1, cy, cx + 3, cy + 3, IVORY)
    im.poly([(96, 50), (99, 49), (102, 52), (101, 55), (98, 56),
             (95, 54)], SKIN, WOOD)
    im.line(97, 51, 100, 52, PEARL)


def together(im, x, date):
    pose(im, x, date, ella, lean=6, drop=2, expression="pleased")
    # Ella tucks her empty hand to her scarf, the other still on the counter.
    arm(im, [(55, 55), (59, 50), (62, 52), (66, 54), (73, 48),
             (78, 51), (71, 58), (64, 61), (57, 60)], CLOTH)
    im.line(62, 55, 66, 56, ROSE)
    im.line(66, 56, 72, 51, ROSE)
    im.poly([(71, 50), (73, 46), (77, 41), (79, 42), (78, 45),
             (82, 43), (83, 45), (80, 49), (76, 52)], SKIN, WOOD)
    im.line(74, 48, 78, 43, PEARL)
    im.line(78, 47, 81, 45, PEARL)


def apart(im, x, date):
    # She glances back at the hooks and indicates the row with her free hand.
    pose(im, x, date, ella, turn=True, lean=-7, drop=2)
    arm(im, [(54, 53), (59, 53), (59, 58), (53, 61), (45, 57),
             (38, 48), (42, 43), (48, 49)], CLOTH)
    im.line(43, 48, 51, 55, ROSE)
    im.poly([(39, 48), (36, 45), (34, 39), (29, 36), (26, 34),
             (27, 32), (33, 34), (39, 37), (38, 33), (40, 33),
             (43, 39), (43, 44)], SKIN, WOOD)
    im.line(28, 33, 35, 36, PEARL)
    im.line(37, 39, 40, 41, PEARL)
    im.line(39, 45, 42, 43, GLASS)


def boundary(im, x, date):
    pose(im, x, date, ella, lean=-5, expression="firm")
    # The hand is edge-lit, with room between the thumb and raised fingers.
    arm(im, [(55, 51), (62, 48), (66, 54), (60, 59), (53, 59),
             (45, 50), (44, 44), (49, 42)], CLOTH)
    im.line(49, 46, 56, 55, ROSE)
    im.poly([(44, 46), (41, 40), (37, 34), (38, 32), (42, 36),
             (38, 26), (40, 25), (44, 33), (42, 22), (44, 21),
             (47, 32), (46, 22), (48, 22), (50, 33), (51, 27),
             (53, 27), (53, 39), (50, 45)], SKIN, WOOD)
    im.line(40, 27, 44, 35, PEARL)
    im.line(44, 23, 47, 33, PEARL)
    im.line(48, 24, 50, 32, PEARL)
    im.line(47, 43, 51, 38, WOOD)


def show_cuff(im, x, date):
    pose(im, x, date, regular, lean=-6, drop=3)
    # Holding the sleeve up allows Ren to see where the blue thread goes.
    arm(im, [(69, 52), (73, 48), (78, 50), (82, 55), (78, 61),
             (69, 61), (62, 57), (55, 47), (62, 42)], BLUE_DARK)
    im.line(60, 48, 69, 56, BLUE, 2)
    im.poly([(53, 43), (61, 37), (68, 45), (58, 51)], NAVY, INK)
    for ax, ay in [(55, 43), (58, 41), (61, 39)]:
        im.line(ax, ay, ax + 2, ay + 2, BLUE, 2)
        im.put(ax + 1, ay + 1, GLASS)
    im.poly([(54, 44), (50, 42), (48, 38), (50, 35), (56, 34),
             (61, 37), (60, 40)], SKIN, WOOD)
    im.line(51, 36, 55, 35, PEARL)
    im.line(50, 38, 54, 37, PEARL)
    im.line(51, 40, 54, 39, WOOD)


def scenes():
    yield "flower-boy-two-bows", work(0, two_bows, guest_x=70)
    yield "cleaner-passes-ledger", cleaner_ledger()
    yield "ella-hooks-together", work(0, together, guest_x=76)
    yield "ella-hooks-apart", work(0, apart, guest_x=76)
    yield "ella-hand-raised", work(1, boundary, guest_x=76)
    yield "regular-shows-cuff", work(0, show_cuff, guest_x=90)
