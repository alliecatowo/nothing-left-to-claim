"""Close counter actions and the lasting signs of the sunrise show."""

from art_city_visitors import counter_wall, ivo, june, kit, shared_slip, tabletop, val
from art_people_guests import tourist
from art_people_late import leon, miri
from art_portraits import paint_portrait
from art_people_workers import cleaner, electrician
from art_primitives import (
    BLUE, BLUE_DARK, BRASS, BRASS_DARK, BRUISE, CLOTH, GLASS, GREEN, INK, IVORY,
    NAVY, PEARL, PINK, PINK_DARK, PINK_LIGHT, PINK_LOW, PIPE, ROSE, SKIN, TUBE,
    WOOD, Image,
)
from art_rooms import work


def closer(im, person, x, y, date, *, lean=0, tilt=0, flip=False):
    """Reframe a visitor at the near edge; tilt at the shoulder carrying weight."""
    src = Image(255, 96, 70)
    src.source_colors = getattr(im, "source_colors", {})
    person(src, 48, date)
    im.source_colors = src.source_colors
    for left, top, right, bottom, weight in getattr(src, "focal_areas", ()):
        dx0, dx1 = (49 - right, 49 - left) if flip else (left - 48, right - 48)
        drift = [max(0, 60 - sy) * lean // 46 for sy in (top, bottom - 1)]
        rise = [dx * tilt // 24 for dx in (dx0, dx1 - 1)]
        area = (x + dx0 * 3 // 2 + min(drift), y + top * 3 // 2 + min(rise),
                x + dx1 * 3 // 2 + max(drift), y + bottom * 3 // 2 + max(rise), weight)
        im.focal_areas = getattr(im, "focal_areas", []) + [area]
    for sy in range(70):
        for sx in range(96):
            pixel = src.pixels[sy * 96 + sx]
            if pixel == 255:
                continue
            dx = (48 - sx) if flip else (sx - 48)
            px = x + dx * 3 // 2 + max(0, 60 - sy) * lean // 46
            py = y + sy * 3 // 2 + dx * tilt // 24
            im.rect(px, py, (dx + 1) * 3 // 2 - dx * 3 // 2,
                    (sy + 1) * 3 // 2 - sy * 3 // 2, pixel)


def ella_with_bags(loaded, *, glance=False):
    im = counter_wall()
    # She holds the webbing against her coat. The same hand curls around
    # the remembered strap when she has come downstairs without the blue bag.
    left, top = (20, 4) if loaded else (37, 5)
    name = "ella-work-glance" if glance or not loaded else "ella-work"
    color = paint_portrait(im, name, left, top, width=92, height=83, flip=True)
    im.focal_areas = [(left + 27, top + 6, left + 65, top + 36, 7),
                      (left + 46, top + 36, left + 66, top + 50, 8)]
    if loaded:
        im.line(79, 31, 83, 42, NAVY, 3)
        im.line(78, 32, 82, 40, BLUE)
        im.line(85, 49, 101, 66, NAVY, 4)
        im.line(85, 48, 101, 65, BLUE, 2)
    tabletop(im)
    if loaded:
        # The blue webbing pulls her lower shoulder toward the bag's weight.
        for bx in (107, 123):
            im.line(bx - 4, 67, bx - 3, 57, NAVY, 3)
            im.line(bx - 3, 57, bx, 53, BLUE, 3)
            im.line(bx, 53, bx + 4, 53, GLASS, 2)
            im.line(bx + 4, 53, bx + 7, 64, BLUE, 3)
        im.poly([(89, 83), (96, 67), (105, 63), (123, 62), (136, 66),
                 (148, 76), (149, 87), (91, 87)], BLUE_DARK, NAVY)
        im.poly([(96, 74), (101, 68), (121, 65), (128, 68), (117, 70),
                 (109, 77), (98, 80)], BLUE)
        im.line(102, 68, 120, 65, GLASS)
        im.line(129, 69, 140, 83, NAVY, 2)
        im.line(93, 82, 114, 78, BLUE)
        im.line(100, 73, 130, 68, NAVY, 2)
        im.line(100, 72, 128, 67, GLASS)
        # The dragging zip has a folded fabric pull. The worn handle is
        # lighter right where her palm has rubbed the blue webbing smooth.
        for zx, zy in ((102,72),(106,71),(110,70),(114,70),(118,69),(122,68)):
            im.put(zx, zy, NAVY)
            im.put(zx + 1, zy + 1, BLUE)
        im.poly([(125,67),(129,66),(131,68),(129,71),(126,72),(124,70)], BRASS_DARK, NAVY)
        im.line(126,68,129,67,IVORY)
        im.line(128,70,132,73,NAVY,3)
        im.line(129,70,132,72,BLUE)
        im.line(103,59,106,55,BLUE,2)
        im.line(105,55,109,54,GLASS)
        for bx in (105, 122):
            im.line(bx, 73, bx - 2, 85, NAVY, 3)
            im.line(bx + 1, 75, bx, 83, BLUE)
        im.poly([(131, 73), (138, 75), (136, 82), (130, 79)], GLASS, NAVY)
        im.poly([(17, 82), (21, 72), (44, 72), (51, 83), (48, 87),
                 (16, 87)], PINK_LOW, INK)
        im.line(25, 72, 29, 61, PINK_LOW, 3)
        im.line(29, 61, 34, 59, PINK_LOW, 3)
        im.line(34, 59, 41, 72, PINK_LOW, 3)
        im.poly([(21,74),(43,74),(42,80),(24,82)],CLOTH,BRUISE)
        im.rect(31,78,5,3,BRASS_DARK)
        im.line(32,78,35,78,IVORY)
        im.line(21, 75, 43, 75, ROSE)
        for sx, sy in ((25,73),(26,71),(28,69)):
            im.line(sx,sy,sx+2,sy+1,ROSE)
        im.put(35,80,BRASS)
        im.focal_areas += [(99, 53, 137, 76, 4), (21, 69, 46, 82, 3)]
    else:
        # The blue bag used to hide this bright nick in the worn laminate.
        im.line(103, 70, 123, 67, BRASS_DARK)
        im.line(116, 68, 122, 67, BRASS)
    return im


def ornament_chip():
    im = counter_wall()
    closer(im, tourist, 71, -15, 2, lean=5)
    tabletop(im)
    # Viewed against the stair lamp, with the small flat bite in the bottom left.
    im.ellipse(116, 78, 25, 4, BRASS_DARK)
    im.poly([(98, 63), (101, 51), (110, 43), (121, 43), (130, 49),
             (135, 61), (133, 69), (126, 76), (107, 76), (105, 72),
             (99, 72)], PINK_LOW, PINK_DARK)
    im.poly([(102, 60), (106, 52), (113, 46), (121, 46), (116, 50),
             (113, 55), (105, 61)], PINK_LIGHT)
    im.poly([(113, 60), (119, 52), (127, 52), (131, 61),
             (128, 67), (119, 69), (107, 68)], PINK)
    im.line(100, 69, 106, 69, PINK_LIGHT)
    im.line(106, 69, 108, 74, PINK_LIGHT)
    im.line(111, 74, 125, 74, PINK)
    im.ellipse(121, 62, 2, 2, PINK_LOW)
    im.put(120, 61, PINK_LIGHT)
    im.poly([(87, 66), (91, 61), (96, 60), (102, 63), (107, 66),
             (107, 68), (104, 68), (98, 65), (96, 68), (91, 70)], SKIN, WOOD)
    im.line(96, 62, 103, 65, PEARL)
    return im


def miri_lid():
    im = counter_wall()
    closer(im, miri, 74, -14, 2, lean=4)
    tabletop(im)
    # The vacuum flask is still upright. Tea has left a brown ring in the lid.
    im.ellipse(31, 73, 13, 3, BRASS_DARK)
    im.poly([(21, 45), (26, 40), (35, 40), (40, 44), (42, 66),
             (38, 72), (24, 73), (20, 69)], BLUE_DARK, NAVY)
    im.poly([(24, 47), (29, 45), (31, 49), (30, 66), (24, 68)], BLUE)
    im.line(25, 49, 25, 62, GLASS)
    im.ellipse(31, 41, 8, 3, GLASS)
    im.ellipse(31, 41, 5, 1, NAVY)
    im.line(24, 44, 38, 44, BLUE)
    im.ellipse(111, 77, 15, 3, BRASS_DARK)
    im.poly([(97, 63), (119, 62), (120, 72), (116, 76), (103, 77),
             (98, 72)], BLUE, NAVY)
    im.ellipse(108, 63, 12, 4, GLASS)
    im.ellipse(108, 63, 9, 2, BRASS_DARK)
    im.line(104, 63, 111, 62, BRASS)
    im.line(101, 68, 102, 73, GLASS)
    im.poly([(83, 61), (88, 58), (94, 59), (99, 62), (103, 64),
             (102, 66), (98, 65), (99, 69), (97, 70), (93, 65),
             (87, 66)], SKIN, WOOD)
    im.line(91, 60, 97, 62, PEARL)
    return im


def leon_winding():
    im = counter_wall()
    closer(im, leon, 64, -15, 2, lean=5, flip=True)
    tabletop(im)
    # The pressed case is translucent; his thumb holds the solid lower rail.
    im.poly([(70, 68), (108, 60), (115, 63), (118, 76), (112, 80),
             (76, 85), (70, 82)], BLUE_DARK, GLASS)
    im.poly([(74, 71), (108, 64), (111, 70), (77, 77)], IVORY, NAVY)
    im.ellipse(83, 75, 5, 4, GLASS)
    im.ellipse(83, 75, 2, 2, NAVY)
    im.ellipse(104, 71, 5, 4, GLASS)
    im.ellipse(104, 71, 2, 2, NAVY)
    im.line(85, 78, 104, 75, NAVY)
    im.poly([(101, 72), (120, 51), (125, 50), (125, 54),
             (105, 73)], BRASS, BRASS_DARK)
    im.line(105, 70, 121, 53, IVORY)
    im.line(122, 51, 124, 53, ROSE)
    im.poly([(50, 67), (56, 62), (63, 64), (68, 69), (75, 71),
             (77, 73), (74, 75), (70, 74), (72, 79), (70, 82),
             (64, 79), (58, 74)], SKIN, WOOD)
    im.line(62, 66, 67, 70, PEARL)
    im.line(67, 71, 74, 73, PEARL)
    im.poly([(86, 58), (90, 52), (98, 50), (107, 54), (116, 53),
             (119, 55), (116, 58), (110, 58), (113, 60), (112, 62),
             (104, 61), (100, 57), (95, 58), (91, 62)], SKIN, WOOD)
    im.line(99, 52, 106, 55, PEARL)
    im.line(110, 56, 116, 55, PEARL)
    return im


def cleaner_off_duty():
    im = counter_wall()
    closer(im, cleaner, 76, -16, 2)
    tabletop(im)
    # The ledger stays on Ren's side. Both palms are at rest across from it.
    im.poly([(21, 69), (28, 64), (35, 63), (42, 66), (51, 65), (56, 67),
             (54, 69), (47, 69), (51, 71), (48, 73), (40, 70),
             (33, 72), (25, 73)], SKIN, WOOD)
    im.line(30, 66, 36, 65, PEARL)
    im.line(44, 67, 52, 67, PEARL)
    im.poly([(99, 65), (106, 60), (112, 61), (117, 64), (124, 65),
             (128, 68), (126, 70), (120, 68), (121, 71), (118, 72),
             (112, 68), (106, 70)], SKIN, WOOD)
    im.line(108, 63, 113, 63, PEARL)
    im.line(116, 66, 124, 67, PEARL)
    im.poly([(0, 81), (24, 75), (37, 85), (33, 88), (0, 88)], IVORY, INK)
    im.line(5, 82, 18, 79, BRASS)
    im.line(8, 85, 22, 82, BRASS)
    return im


def landing(arrow, bench=None):
    im = work(2, campaign=3)
    # The notice hangs from two of the empty hooks. Old gum and the one
    # curling corner belong to the pigeon; the chalkboard is the reverse.
    im.line(47, 23, 55, 19, BRASS_DARK)
    im.line(55, 19, 75, 21, BRASS_DARK)
    im.poly([(44, 25), (82, 22), (84, 48), (79, 54), (46, 57)], INK)
    if arrow:
        im.poly([(44, 23), (80, 21), (82, 48), (77, 53), (46, 55)], PIPE, WOOD)
        im.line(46, 25, 76, 23, GREEN)
        # A washed-out first attempt runs down the slate. The emphatic new
        # arrow has the broad white flank of a stick used on its side.
        im.line(51, 44, 67, 39, GREEN, 2)
        for x,y,length in ((53,44,6),(57,43,5),(65,41,7),(71,39,5)):
            im.line(x,y,x-1,y+length,GREEN)
        im.poly([(48, 39), (65, 34), (62, 28), (78, 32),
                 (70, 44), (68, 39), (51, 45)], IVORY)
        im.line(54, 42, 66, 37, TUBE)
        im.put(58, 37, PIPE)
        im.line(65, 30, 69, 31, TUBE)
        im.line(74, 48, 78, 46, GREEN)
    else:
        im.poly([(44, 23), (80, 21), (82, 47), (77, 53), (46, 55)], IVORY, WOOD)
        im.poly([(76, 48), (80, 46), (77, 52), (72, 52)], BRASS)
        im.line(48, 26, 56, 25, TUBE)
        # The bird is turning its head. Ella's scarf has two loose ends,
        # a different ink from the overlapping primary feathers.
        im.poly([(49, 45), (53, 40), (56, 34), (62, 32), (65, 28),
                 (69, 27), (73, 29), (74, 32), (78, 33), (73, 35),
                 (72, 40), (67, 45), (61, 46), (54, 44)], BLUE_DARK)
        im.poly([(53, 40), (60, 34), (65, 34), (67, 37), (63, 42), (55, 44)], BLUE)
        im.line(54, 43, 61, 40, BLUE_DARK)
        im.put(71, 30, IVORY)
        im.poly([(64, 31), (68, 32), (73, 32), (72, 35), (66, 34),
                 (61, 37), (56, 36), (60, 34), (55, 33), (61, 32)], PINK)
        im.line(67, 32, 70, 33, PINK_LIGHT)
        for x in (61, 67):
            im.line(x, 44, x - 1, 48, WOOD)
            im.line(x - 3, 48, x + 1, 48, BRASS_DARK)
    if bench == "door":
        # A low wooden seat by the door. Two pairs of laces catch the
        # stair light, and the rail behind stops at the bench’s silhouette.
        im.poly([(108, 48), (143, 43), (153, 47), (116, 54)], BRASS, INK)
        im.poly([(116, 54), (151, 47), (152, 50), (117, 57)], BRASS_DARK)
        im.line(111, 48, 141, 44, IVORY)
        im.line(116, 51, 147, 46, BRASS_DARK)
        im.line(115, 54, 114, 62, WOOD, 3)
        im.line(148, 50, 149, 58, WOOD, 3)
        im.line(116, 60, 148, 55, BRASS_DARK, 2)
        for sx, sy in ((138, 52), (127, 55)):
            im.poly([(sx, sy), (sx + 5, sy), (sx + 5, sy + 6),
                     (sx + 3, sy + 8), (sx - 6, sy + 8), (sx - 7, sy + 6),
                     (sx - 2, sy + 4)], WOOD, INK)
            im.line(sx, sy + 2, sx + 3, sy + 1, TUBE)
            im.line(sx - 1, sy + 4, sx + 2, sy + 3, BRASS)
            im.line(sx - 5, sy + 7, sx + 2, sy + 7, BRASS_DARK)
    elif bench == "band":
        # Upstairs, the seat stands across the bright landing. The little
        # bass drum just visible behind it fixes its place beside the band.
        im.poly([(121, 25), (144, 18), (150, 19), (150, 32),
                 (126, 36)], BLUE_DARK)
        im.ellipse(141, 22, 6, 6, NAVY)
        im.ellipse(140, 22, 4, 4, TUBE)
        im.ellipse(140, 22, 2, 3, BLUE)
        im.poly([(121, 29), (143, 23), (149, 25), (126, 32)], BRASS, INK)
        im.line(124, 29, 143, 24, IVORY)
        im.line(126, 31, 126, 37, WOOD, 2)
        im.line(145, 26, 146, 31, WOOD, 2)
        im.line(127, 35, 145, 30, BRASS_DARK)
    im.focal_areas = [(47, 27, 80, 49, 5)]
    if bench:
        im.focal_areas.append((109, 16, 153, 63, 4))
    return im


def released_snap(im, x, date):
    electrician(im, x, date, released=True)


def scenes():
    yield "ella-two-bags", ella_with_bags(True)
    yield "ella-without-the-blue-bag", ella_with_bags(False)
    yield "tourist-finds-the-chip", ornament_chip()
    yield "miri-and-the-thermos-lid", miri_lid()
    yield "leon-winds-side-b", leon_winding()
    yield "cleaner-as-a-guest", cleaner_off_duty()
    yield "sal-at-pickup", shared_slip(True, False)
    yield "min-at-pickup", shared_slip(False, True)
    for bench, location in [(None, ""), ("band", "-bench-upstairs"), ("door", "-bench-by-door")]:
        for arrow, sign in [(False, "pigeon"), (True, "arrow")]:
            yield f"landing-{sign}{location}", landing(arrow, bench)
    yield "electrician-second-beat", work(0, released_snap, guest_x=96)
    yield "kit-coin-mug", kit(coins=True)
    yield "val-on-her-day-off", val(day_off=True)
    yield "ivo-returns-rens-coat", ivo(giving=True)
    yield "june-misses-the-ending", june(laughing=True)
