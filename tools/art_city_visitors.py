"""Five views from different sides of the coat check as Vesper gets busier."""

from art_portraits import load_portrait, paint_portrait, portrait_inks
from art_primitives import (
    BLUE, BLUE_DARK, BRASS, BRASS_DARK, BRUISE, CLOTH, DEEP, GLASS, GREEN,
    INK, IVORY, MIST, NAVY, PEARL, PIPE, PINK, PINK_LOW, ROSE, SKIN,
    TUBE, VIOLET, WALL, WOOD, Image,
)


def counter_wall():
    """Below the ticket hatch, the steel rack recedes into the plaster."""
    im = Image(WALL)
    im.rect(0, 4, 160, 3, VIOLET)
    im.rect(0, 10, 160, 2, INK)
    for x in (5, 27, 129, 148):
        im.line(x, 20, x + 3, 20, VIOLET)
        im.line(x + 3, 20, x + 3, 26, VIOLET)
        im.line(x + 3, 26, x - 3, 31, VIOLET)
        im.line(x + 3, 26, x + 9, 31, VIOLET)
        im.line(x - 3, 31, x + 9, 31, VIOLET)
    im.rect(0, 49, 160, 25, INK)
    im.line(0, 51, 159, 51, VIOLET)
    return im


def tabletop(im):
    im.poly([(0, 69), (159, 60), (159, 88), (0, 88)], WOOD, INK)
    im.line(0, 70, 158, 61, BRASS)
    im.line(0, 85, 158, 74, BRASS_DARK)


def mug(im, x, y, body, light, chip=False):
    im.ellipse(x + 11, y + 6, 5, 5, body)
    im.ellipse(x + 11, y + 6, 2, 2, WOOD)
    im.poly([(x - 9, y), (x + 8, y - 1), (x + 8, y + 11),
             (x + 5, y + 14), (x - 6, y + 14), (x - 9, y + 10)], body, INK)
    im.ellipse(x, y, 9, 3, light)
    im.ellipse(x, y, 7, 1, BRASS_DARK)
    im.line(x - 6, y + 3, x - 6, y + 9, light, 2)
    im.line(x - 5, y + 12, x + 3, y + 12, light)
    if chip:
        im.rect(x + 4, y - 2, 3, 2, NAVY)
        im.line(x + 6, y + 2, x + 3, y + 5, NAVY)
        im.put(x + 3, y + 6, GLASS)
    else:
        im.rect(x - 2, y + 5, 7, 5, GLASS)
        im.line(x - 1, y + 7, x + 1, y + 8, BLUE_DARK)
        im.line(x + 1, y + 8, x + 4, y + 5, BLUE_DARK)


def kit_pigments(im, colors, coins):
    # The bun is a single ink silhouette. Narrow warm ridges belong to hair
    # and the upper lid, even where they touch the seasonally lit plaster.
    families = (
        ("kvuh", "kvuh", (INK,)),
        ("lstg", "hlstg", (WOOD, BRASS, IVORY)),
        ("pr", "rphu", (INK,)),
        ("ab", "ab", (INK, PIPE, GREEN, GLASS)),
    )
    im.pigment_substitutes = {
        colors[c]: [colors[j] for j in neighbors if j in colors] + list(shared)
        for keys, neighbors, shared in families for c in keys if c in colors
    }
    im.pigment_substitutes[colors["g"]] = (colors["t"], IVORY)
    edge = (WALL, INK, colors["l"], colors["s"])
    cloth = (INK, colors["a"], colors["b"], colors["r"])
    im.hardware_palettes = (
        (WALL, INK, colors["r"], colors["p"]),
        (INK, colors["l"], colors["s"], colors["g"]),
        edge, (WOOD, INK, colors["r"], colors["a"]) if coins else cloth,
        (colors["a"], colors["b"], colors["s"], colors["g"]) if coins
        else (INK, WOOD, colors["r"], colors["a"]),
        (WOOD, INK, BRASS, IVORY) if coins else (WOOD, INK, colors["b"], IVORY),
    )


def kit_tip_cup(im, c):
    # Her fingertips overlap the enamel. The last two pennies stand up inside
    # the rim, distinctly higher than the change lying flat on the shelf.
    im.ellipse(73, 59, 6, 6, c["b"])
    im.ellipse(73, 59, 3, 3, c["a"])
    im.poly([(52,54),(68,53),(69,65),(65,68),(56,68),(52,64)], c["b"], c["a"])
    im.line(53,56,54,63,c["c"])
    im.line(57,66,64,66,c["c"])
    im.ellipse(60,53,9,2,c["g"])
    im.line(53,53,67,53,c["h"])
    im.line(58,53,61,51,BRASS)
    im.line(62,53,65,51,IVORY)
    im.poly([(45,68),(43,64),(44,60),(47,58),(48,55),(51,54),
             (55,55),(56,57),(53,58),(57,58),(58,60),(54,62),
             (57,62),(58,64),(53,67),(50,70)], c["l"], c["h"])
    im.line(47,59,52,57,c["s"],2)
    im.line(46,62,53,60,c["s"],2)
    im.line(48,65,54,63,c["s"],2)
    im.line(50,57,53,56,c["g"])
    im.poly([(78,71),(74,70),(71,66),(70,63),(68,62),(68,60),
             (72,60),(70,58),(69,56),(72,55),(75,57),(77,60),
             (79,62),(80,67)], c["l"], c["h"])
    im.line(72,57,75,60,c["s"],2)
    im.line(71,61,75,63,c["s"],2)
    im.line(73,65,76,66,c["s"])
    im.put(71,56,c["g"])


def kit(coins=False, *, turned=False):
    im = Image(WALL)
    im.rect(0, 9, 160, 2, INK)
    im.line(0, 12, 159, 12, VIOLET)
    if coins:
        # A shelf behind her holds the last washed cups.
        im.rect(102, 13, 58, 32, BLUE_DARK)
        im.rect(105, 16, 55, 24, NAVY)
        for x in (116, 134, 152):
            im.ellipse(x, 36, 6, 1, GREEN)
            im.rect(x - 4, 29, 8, 6, PIPE)
            im.line(x - 3, 29, x + 2, 29, GLASS)
            im.line(x + 4, 30, x + 6, 30, GREEN)
        im.rect(99, 40, 61, 3, PIPE)
        im.line(99, 43, 159, 43, GREEN)
    else:
        # The pointing finger and ticked cup share the empty side of the rack.
        for x in (10, 43):
            im.line(x, 19, x + 3, 19, VIOLET)
            im.line(x + 3, 19, x + 3, 26, VIOLET)
            im.line(x + 3, 26, x - 4, 31, VIOLET)
            im.line(x + 3, 26, x + 12, 31, VIOLET)
            im.line(x - 4, 31, x + 12, 31, VIOLET)
        im.line(16, 31, 17, 35, BRASS_DARK)
        im.put(16, 31, BRASS)
    im.rect(0, 55, 160, 20, INK)
    im.line(0, 57, 159, 57, VIOLET)
    im.poly([(0,67),(159,60),(159,88),(0,88)], WOOD, INK)
    im.line(0,68,159,61,BRASS_DARK)
    im.line(0,85,159,78,BRASS_DARK)

    if coins:
        # She cradles the chipped mug in both hands. The till shelf and the
        # loose change on the wood make its new job legible before she speaks.
        colors = paint_portrait(im, "kit-coin-counter", 16, 6)
        kit_tip_cup(im, colors)
        for x, y in ((99,74),(109,71),(118,76),(104,80)):
            im.ellipse(x, y + 1, 4, 2, INK)
            im.ellipse(x, y, 4, 2, BRASS)
            im.line(x - 2, y - 1, x + 1, y - 2, IVORY)
            im.put(x + 1, y, BRASS_DARK)
        im.focal_areas = [(45,18,79,47,7),(49,24,74,37,14),
                          (39,46,82,73,8),(93,69,121,81,9)]
    else:
        # Her right index and thumb open toward the first cup. The far sleeve
        # bends at the resting elbow; her other hand stays on the wood.
        cel = "kit-tea-glance" if turned else "kit-tea-counter"
        colors = paint_portrait(im, cel, 41, -2)
        mug(im, 21, 67, BLUE, GLASS)
        mug(im, 75, 68, GREEN, IVORY, True)
        im.line(73, 83, 77, 83, BRASS_DARK)
        im.put(78, 82, TUBE)
        im.focal_areas = [(90,23,116,48,7),(92,28,109,39,20),
                          (94,13,123,24,3),(42,68,63,82,40),
                          (12,63,38,82,6),(65,64,91,84,5)]
    kit_pigments(im, colors, coins)
    return im


def kit_closeup(turned=False):
    # The camera stays on her as the two mugs drop below the frame. The top rail
    # and the little brass laundry clip place both views at the same hatch.
    im = Image(WALL)
    im.rect(0, 8, 160, 2, INK)
    im.line(0, 10, 159, 10, VIOLET)
    im.line(134, 19, 137, 19, VIOLET)
    im.line(137, 20, 137, 27, VIOLET)
    im.line(137, 27, 130, 32, VIOLET)
    im.line(137, 27, 146, 32, VIOLET)
    im.line(131, 32, 145, 32, VIOLET)
    im.poly([(138, 31), (140, 30), (142, 36), (140, 39), (138, 35)], BRASS_DARK, INK)
    im.line(139, 32, 140, 35, BRASS)
    im.put(140, 37, BRASS)
    im.rect(0, 72, 160, 16, INK)
    im.line(0, 73, 159, 73, VIOLET)
    if turned:
        paint_portrait(im, "kit-turn", 4, -13)
        im.focal_areas = [(48,23,107,79,4), (57,41,103,54,13)]
    else:
        paint_portrait(im, "kit-at-the-door", 1, 0)
        im.focal_areas = [(63, 19, 106, 75, 3), (66, 37, 103, 50, 12),
                          (71, 42, 84, 48, 12), (40, 4, 69, 36, 2)]
    return im


def val(day_off=False, looking_up=False):
    im = Image(BLUE_DARK)
    # Across the changing room, the high window lights the old ceramic dado.
    im.rect(0, 0, 160, 6, BLUE_DARK)
    im.poly([(0, 7), (49, 7), (25, 35), (0, 37)], PIPE)
    im.poly([(2, 8), (30, 8), (8, 29), (0, 30)], GREEN)
    im.poly([(39, 8), (45, 8), (26, 27), (21, 28)], GREEN)
    for y in (32, 42):
        im.line(0, y, 31, y - 2, PIPE)
        im.line(75, y - 5, 159, y - 10, PIPE)
    for x in (20, 84, 116, 148):
        im.line(x, 32 - x // 16, x, 40 - x // 16, PIPE)
    im.line(0, 46, 159, 36, NAVY, 2)
    im.poly([(0, 61), (159, 46), (159, 88), (0, 88)], PIPE)
    im.line(0, 63, 159, 48, GREEN)
    im.line(65, 88, 107, 51, BLUE_DARK)
    im.line(144, 87, 142, 49, BLUE_DARK)
    # A cast-iron shoe bench. The seat actually meets her thighs.
    im.ellipse(52, 84, 29, 2, BLUE_DARK)
    im.poly([(7, 54), (84, 49), (96, 53), (17, 60)], BRASS_DARK, NAVY)
    im.line(11, 54, 82, 50, BRASS)
    im.line(16, 57, 85, 52, WOOD)
    im.poly([(16, 60), (21, 60), (17, 77), (20, 79), (12, 80), (14, 77)], BLUE_DARK, NAVY)
    im.line(85, 55, 89, 69, NAVY, 3)
    im.line(18, 69, 87, 61, BLUE_DARK, 2)
    pose = 'val-bench-sunday' if day_off else 'val-bench-look' if looking_up else 'val-bench'
    c = paint_portrait(im, pose, 33, 7)
    # The room has two physical grounds behind her: blue ceramic above the
    # bench and slate on the floor. Each side gets a clean silhouette ramp.
    fabric = 'pmf' if day_off else 'vglr'
    jacket = tuple(c[key] for key in fabric)
    skin = (c['d'], c['s'], c['t'], c['e'])
    ink = c['k']
    pants = (ink, c['n'], c['b'], c['w'])
    hair = (ink, c['h'], c['j'])
    im.pigment_substitutes = {
        **{c[key]: skin + (ink, WOOD) for key in 'dste'},
        **{pigment: jacket + (ink,) for pigment in jacket},
        **{c[key]: hair + (c['b'], c['s'], c['w']) for key in 'hj'},
        **{c[key]: pants for key in 'nbw'},
        WOOD: (ink, WOOD, BRASS), BRASS_DARK: (ink, WOOD, BRASS),
    }
    im.hardware_palettes = (
        (ink, BLUE_DARK, PIPE, GREEN),
        (BLUE_DARK, ink, c['s'], c['e']),
        (BLUE_DARK, ink, jacket[1], jacket[-1]),
        (ink, jacket[1], c['s'], c['e']),
        (PIPE, ink, c['b'], c['w']),
        (PIPE, ink, c['s'], c['e']),
        (PIPE, ink, WOOD, TUBE if day_off else BRASS),
    )
    # Paint the knees, rolled denim, and stocking through the seat line.
    # A single tile can contain both the wood bench and her dark trouser leg.
    im.painted_tile_slots = {
        (x, y): 4 for y in (6, 7, 8) for x in (5, 6, 7, 8)
    }
    im.painted_tile_slots.update({(4, 6): 4, (5, 1): 4, (6, 1): 4})
    if day_off:
        im.painted_tile_slots.update({(5, 9): 5, (6, 9): 3, (7, 9): 3,
                                      (5, 10): 6, (6, 10): 6, (7, 10): 6, (8, 10): 6,
                                      (7, 6): 3, (5, 2): 4})
    else:
        im.painted_tile_slots.update({(7, 1): 4, (7, 2): 1, (5, 9): 4,
                                      (5, 10): 4, (6, 10): 4, (7, 10): 6, (8, 10): 6})
    im.focal_areas = [(43, 9, 67, 29, 9), (38, 28, 68, 44, 4),
                      (43, 42, 68, 53, 6), (82, 49, 135, 80, 4)]

    if day_off:
        # The second visit is hers to spend. The clock has a chipped enamel rim.
        im.ellipse(120, 21, 15, 15, NAVY)
        im.ellipse(120, 20, 13, 13, GREEN)
        im.ellipse(120, 20, 11, 11, TUBE)
        for dx, dy in ((0,-9),(5,-7),(8,-4),(9,0),(8,4),(5,8),
                       (0,9),(-5,8),(-8,4),(-9,0),(-8,-4),(-5,-7)):
            im.put(120 + dx, 20 + dy, PIPE)
        im.line(120, 20, 125, 14, NAVY)
        im.line(120, 20, 116, 16, NAVY, 2)
        im.put(120, 20, BRASS_DARK)
        return im

    # A worn pair stands on the floor; toe creases follow the shape of the last.
    for x, y in ((84, 50), (105, 57)):
        im.ellipse(x + 12, y + 21, 16, 2, BLUE_DARK)
        im.poly([(x, y), (x+10,y+1), (x+10,y+8), (x+13,y+13), (x+22,y+14),
                 (x+26,y+17), (x+25,y+20), (x-2,y+20), (x-3,y+15)], WOOD, NAVY)
        im.poly([(x+1,y+2),(x+5,y+3),(x+6,y+9),(x+3,y+14),(x,y+14)], BRASS_DARK)
        im.poly([(x+13,y+14),(x+19,y+15),(x+23,y+16),(x+24,y+18),(x+15,y+17)], BRASS_DARK)
        im.line(x+2,y+1,x+8,y+2,BRASS)
        im.rect(x-2,y-3,3,6,NAVY)
        im.put(x-1,y-2,BRASS)
        for j in (5,8,11):
            im.line(x+6,y+j,x+11,y+j+1,BRASS)
            im.put(x+12,y+j+1,WOOD)
        im.line(x-2,y+18,x+23,y+19,NAVY,2)
        im.line(x+13,y+19,x+22,y+19,BRASS_DARK)
        im.line(x+1,y+19,x+5,y+19,PIPE)
    return im


def figure_light(im, colors, fabric):
    # In a mixed cheek-and-wall tile, retain warm skin and the dark lid.
    # On the hands the same skin ramp crosses olive, indigo and plum cuffs.
    c = colors
    im.hardware_palettes = (
        (WALL, c['k'], c['s'], c['e']),
        (c['k'], c['d'], c['t'], c['e']),
        (WALL, c['k'], c[fabric[0]], c[fabric[1]]),
    )
    skin = [c[key] for key in 'dste']
    im.pigment_substitutes = {c[key]: skin for key in 'ste'}


def face_light(im, c, bounds):
    # Keep cheek, eyelid and the bridge of the nose together. A cheek which
    # fills most of a tile needs the full flesh ramp even beside a bright collar.
    l, t, r, b = bounds
    skin = {c[key] for key in 'dste'}
    fixed = dict(getattr(im, 'painted_tile_slots', {}))
    for col in range(l // 8, (r + 7) // 8):
        for row in range(t // 8, (b + 7) // 8):
            pixels = [im.pixels[y * im.width + x]
                      for y in range(row * 8, row * 8 + 8)
                      for x in range(col * 8, col * 8 + 8)]
            if sum(pigment in skin for pigment in pixels) >= 25 and pixels.count(WALL) <= 4:
                fixed[col, row] = 1
    im.painted_tile_slots = fixed


def ivo(giving=False, looking_up=False):
    im = counter_wall()
    # Ren's side of the hatch is close to the lens. The tear in the slip
    # faces us; the clerk across the table keeps both hands on the coat.
    cel = "ivo-handback" if giving else "ivo-figure-aside" if looking_up else "ivo-figure"
    if giving:
        c = paint_portrait(im, cel, 12, 0)
    else:
        c = paint_portrait(im, cel, 26, 0, width=67, height=84)
    tabletop(im)
    figure_light(im, c, "bB")
    if not giving:
        # The brass button and cream maker's tab distinguish Ren's old coat.
        im.line(70, 57, 75, 55, BRASS_DARK, 2)
        im.line(71, 56, 74, 55, IVORY)
    im.poly([(24, 73), (44, 69), (48, 72), (45, 73), (49, 75),
             (28, 81)], IVORY, BRASS_DARK)
    im.line(28, 74, 39, 72, BRASS)
    im.line(32, 77, 43, 75, BRASS_DARK)
    # Ren's palm carries the torn counterfoil back across the glass.
    paint_portrait(im, "ren-offers-slip", 99, 64)
    im.hardware_palettes += (
        (WOOD, c['d'], c['t'], IVORY),
        (WOOD, PIPE, GREEN, IVORY),
        (INK, c['b'], c['s'], c['y']),
    )
    im.pigment_substitutes.update({c[key]: (c['q'], c['y'], c['Y'], BRASS, IVORY)
                                   for key in 'qyY'})
    # Paper in the crook of Ren's thumb keeps a cream edge even though the
    # rest of these two tiles is wood and the rose shadow of the fingers.
    im.painted_tile_slots = {(14, 9): 3, (15, 9): 3}
    face_light(im, c, (40, 5, 76, 34))
    im.focal_areas = [(43, 8, 84, 39, 6), (46, 41, 92, 64, 4),
                      (99, 64, 139, 83, 9)]
    return im


def june(laughing=False, listening=False):
    # Half on the stair, half in the landing. Her head turns back into the sound.
    im = Image(BRUISE)
    im.poly([(0, 0), (76, 0), (69, 88), (0, 88)], WALL)
    im.rect(8, 10, 43, 53, INK)
    im.rect(12, 14, 35, 44, VIOLET)
    im.rect(16, 18, 27, 35, WALL)
    im.rect(58, 0, 7, 81, INK)
    im.poly([(72, 0), (155, 0), (148, 24), (76, 56)], PINK_LOW)
    im.poly([(89, 0), (154, 0), (151, 9), (92, 43)], CLOTH)
    for y in (43, 51, 61, 73, 85):
        im.poly([(70,y), (159,y-32), (159,y-27), (70,y+5)], VIOLET)
        im.line(70,y,159,y-32,ROSE)
    im.line(114, 63, 155, 34, INK, 4)
    im.line(114, 61, 155, 32, CLOTH)
    im.line(150, 37, 150, 60, INK, 3)
    pose = "june-figure-aside" if laughing else "june-leans" if listening else "june-figure"
    c = paint_portrait(im, pose, 31, 4)
    figure_light(im, c, "pm")
    face_light(im, c, (48, 7, 83, 45))
    im.focal_areas = [(49, 6, 92, 45, 7), (42, 34, 74, 52, 3)]
    return im


def shared_slip(sal=True, min_present=True, glance=False):
    # Distance along the counter leaves a whole empty place at split pickup.
    im = counter_wall()
    if sal and min_present:
        c = paint_portrait(im, "one-slip", 8, 0)
    elif sal:
        c = paint_portrait(im, "sal-figure" if glance else "sal-figure-aside", 15, 1, width=59, height=77)
    else:
        c = paint_portrait(im, "min-figure" if glance else "min-figure-aside", 85, 0, width=59, height=76)
    tabletop(im)
    figure_light(im, c, "oO" if sal else "gG")
    if sal and min_present:
        im.hardware_palettes += ((WALL, INK, c['g'], c['G']),)
    im.hardware_palettes += (
        (WALL, c['d'], c['t'], IVORY),
        (WOOD, PIPE, GREEN, IVORY) if sal else (WOOD, BRUISE, CLOTH, ROSE),
    )
    if sal and min_present:
        im.hardware_palettes += ((WOOD, BRUISE, CLOTH, ROSE),)
    if sal:
        face_light(im, c, (23, 2, 62, 38))
    if min_present:
        face_light(im, c, (97, 3, 143, 37))
    # The ochre checks are warm like Sal's hair. The paper crossing the two
    # sets of fingers catches the white hatch light.
    im.pigment_substitutes.update({c[key]: (IVORY, c['e'], TUBE) for key in 'wW'})
    # The same cut as the inspected still lifes. Only the owner's garment
    # reaches the table at a solo pickup; the loop and darn distinguish them.
    if sal:
        im.poly([(2,82),(9,75),(21,71),(30,72),(41,80),(35,84),
                 (17,87),(5,86)],GREEN,PIPE)
        im.line(8,82,31,78,PIPE)
        im.line(10,81,28,77,TUBE)
        im.ellipse(22,73,4,2,BRASS)
        im.ellipse(22,73,2,1,PIPE)
    if min_present:
        im.poly([(115,79),(122,72),(134,68),(143,69),(154,77),(148,81),
                 (130,84),(118,83)],CLOTH,BRUISE)
        im.line(120,79,143,75,BRUISE,2)
        for sx,sy in [(136,78),(139,77),(142,76),(145,75)]:
            im.line(sx,sy-1,sx+1,sy+1,ROSE)
    # Each guest actually holds the ticket. At the shared intake both
    # thumbs meet the same slip; at pickup its torn edge stays with its owner.
    im.focal_areas = [(20, 3, 65, 35, 4), (96, 4, 135, 36, 4), (58, 43, 96, 62, 3)]
    return im


def scenes():
    yield "kit-mismatched-mugs", kit()
    yield "val-changing-shoes", val()
    yield "ivo-takes-rens-coat", ivo()
    yield "june-listening-at-the-door", june()
    yield "sal-and-min-one-slip", shared_slip()


def annual_closeups(turned=False):
    suffix = "-turn" if turned else "-speaks"
    # Familiar places anchor the close reverse shots during a spoken line.
    im = Image(BLUE_DARK)
    im.rect(0, 0, 160, 11, WALL)
    im.rect(0, 11, 160, 2, PIPE)
    im.line(117, 33, 159, 26, BLUE)
    im.line(117, 48, 159, 41, BLUE)
    im.poly([(126, 78), (159, 69), (159, 73), (126, 82)], PIPE)
    paint_portrait(im, "val" + suffix, 11, 0, width=96, height=96)
    im.focal_areas = [(52, 27, 86, 51, 6)] if turned else [(57, 33, 69, 40, 9)]
    yield "val" + suffix, im

    im = counter_wall()
    paint_portrait(im, "ivo" + suffix, 0, -9)
    im.focal_areas = [(40, 26, 78, 45, 6)] if turned else [(59, 34, 71, 40, 10)]
    yield "ivo" + suffix, im

    im = Image(WALL)
    im.rect(122, 0, 3, 88, INK)
    im.poly([(125, 2), (159, 0), (159, 26), (125, 46)], PINK_LOW)
    im.line(126, 54, 159, 34, VIOLET, 3)
    im.line(126, 71, 159, 51, VIOLET, 3)
    paint_portrait(im, "june" + suffix, 3, -10)
    im.focal_areas = [(35, 28, 72, 51, 6)] if turned else [(65, 24, 74, 30, 10)]
    yield "june" + suffix, im

    im = counter_wall()
    paint_portrait(im, "sal" + suffix, 2, -9)
    im.focal_areas = [(40, 34, 78, 55, 6)] if turned else [(58, 31, 67, 37, 10)]
    yield "sal" + suffix, im

    im = counter_wall()
    paint_portrait(im, "min" + suffix, 44, -11)
    im.focal_areas = [(101, 19, 131, 43, 6)] if turned else [(85, 31, 94, 37, 10)]
    yield "min" + suffix, im


def annual_turns():
    yield from annual_closeups(turned=True)


def annual_waiting():
    # The prop stays in the hands it was in when Ren opened the counter.
    yield "val-wait", val(looking_up=True)
    yield "ivo-wait", ivo(looking_up=True)
    yield "june-wait", june(listening=True)
    yield "sal-wait", shared_slip(True, False, glance=True)
    yield "min-wait", shared_slip(False, True, glance=True)
