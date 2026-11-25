"""Four portable belongings that acquire new associations across the year."""

from art_inspection import counter, stage, stroke
from art_primitives import (
    INK, WALL, VIOLET, MIST, BRUISE, CLOTH, ROSE, PINK_LOW, PINK, PINK_LIGHT,
    PIPE, GREEN, TUBE, BLUE_DARK, BLUE, GLASS, WOOD, BRASS_DARK, BRASS, IVORY,
)


def staff(im, x, y, length, color):
    for line in range(5):
        im.line(x, y + line * 3, x + length, y + line * 3 - 3, color)


def note(im, x, y, color, up=True):
    im.ellipse(x, y, 2, 1, color)
    if up:
        im.line(x + 2, y, x + 1, y - 7, color)
    else:
        im.line(x - 2, y, x - 2, y + 7, color)


def red_score(reverse):
    im = stage(WALL, {WALL: "382f39", IVORY: "e8d7b0", BRASS: "bfa781",
                      PINK_LOW: "833e4b", PINK: "b95459", PINK_LIGHT: "eaaa96"})
    # Stiff covers cradle several smaller, soft sheets. Page four never sat
    # right after coming loose; it sticks out in the same corner on both sides.
    # A faded ribbon slips through the bottom of the spine. Only the
    # ribbon catches red when the loose fourth sheet covers the cloth case.
    im.poly([(75,63),(83,62),(89,74),(100,78),(98,79),(102,83),
             (91,81),(84,77)],PINK_LOW,INK)
    stroke(im,[(84,70),(88,76),(95,79)],PINK)
    im.poly([(16,27),(65,17),(78,18),(136,13),(146,62),(92,72),(77,76),
             (26,77),(17,69)],PINK_LOW,INK)
    im.poly([(20,26),(62,18),(76,20),(89,72),(76,72),(24,73)],
            BRASS,BRASS_DARK)
    im.poly([(75,21),(110,16),(134,16),(142,62),(87,71)],
            IVORY,BRASS_DARK)
    im.poly([(18,24),(59,15),(73,18),(82,64),(68,67),(23,70)],
            IVORY,BRASS_DARK)
    stroke(im,[(22,70),(69,68),(80,65),(85,68),(136,60)],BRASS)
    stroke(im,[(76,22),(81,38),(84,56),(86,68)],BRASS_DARK)
    for x,y in ((76,27),(78,38),(80,51),(82,60)):
        im.line(x,y,x+5,y+1,WOOD)
    if reverse:
        staff(im,29,30,34,BRASS)
        note(im,36,36,BRASS_DARK)
        note(im,49,34,BRASS_DARK)
        note(im,58,38,BRASS_DARK,False)
        im.poly([(57,14),(116,9),(132,16),(137,66),(78,74),(64,68)],
                IVORY,BRASS_DARK)
        im.poly([(116,10),(122,17),(131,16)],BRASS)
        im.label(75,21,"4",BRASS_DARK)
        staff(im,72,36,52,BRASS)
        note(im,81,41,PINK)
        note(im,89,39,PINK)
        stroke(im,[(96,34),(99,37),(97,40),(101,44),(98,43),(96,45)],WOOD,2)
        stroke(im,[(93,46),(96,49),(104,47)],PINK)
        im.label(81,53,"MAY", PINK_LOW)
        im.line(98,55,118,52,PINK)
        im.line(106,58,120,56,PINK)
        im.line(66,67,75,71,BRASS)
        # A thick, folded signature lifts clear of the page to its left.
        stroke(im,[(58,20),(61,27),(63,41),(66,53)],BRASS)
        for x,y in ((60,24),(63,39),(65,52)):
            stroke(im,[(x-2,y),(x,y+2),(x+3,y+1)],PINK_LOW)
        im.line(69,64,83,67,BRASS)
    else:
        for x,y,length in ((27,31,36),(29,50,36),(86,28,41),(89,47,40)):
            staff(im,x,y,length,BRASS)
        for x,y in ((33,37),(43,34),(55,39),(37,57),(50,54),(60,59)):
            note(im,x,y,WOOD)
        for x,y in ((92,37),(103,35),(116,33)):
            note(im,x,y,PINK_LOW)
            im.put(x-1,y,PINK)
        note(im,98,52,WOOD)
        note(im,108,56,WOOD,False)
        im.line(107,63,120,61,WOOD)
        note(im,120,54,WOOD,False)
        # The last red note really crosses the fold described in the text.
        stroke(im,[(116,17),(116,28),(118,39),(119,43)],BRASS)
        im.line(116,32,117,34,IVORY)
        im.label(30,22,"LOW",PINK_LOW)
        stroke(im,[(20,63),(26,63),(32,67)],BRASS)
    return counter(im)


def hem_gauge(reverse):
    im = stage(BLUE_DARK, {BLUE_DARK: "33434b", BLUE: "647e82", GLASS: "bfcbc0",
                           PINK_LOW: "773642", PINK: "c65b5f", IVORY: "efe0c1"})
    # Draw directly in the ruler's local coordinates. Keeping the long edge
    # on one grain gives its etched divisions a single, unbroken baseline.
    def point(u, v):
        return 22 + u + v // 3, 39 - u // 7 + v

    def face(points, color, outline=None):
        im.poly([point(*p) for p in points], color, outline)

    # The nick is part of the outline and casts its own shadow on the reverse.
    bottom = [(60,22),(57,17),(55,16),(51,22)] if reverse else []
    face([(0,2),(5,0),(111,0),(116,3),(116,19),(113,22),*bottom,(3,22),(0,18)],GLASS,INK)
    face([(1,19),(52,19),(50,22),(4,22)],BLUE)
    stroke(im,[point(3,2),point(111,2)],IVORY)
    for i in range(22):
        u = 6 + i * 5
        end = 10 if i % 4 == 0 else 7 if i % 2 == 0 else 5
        stroke(im,[point(u,3), point(u,end)],BLUE_DARK)
    im.ellipse(*point(8,15),3,3,BLUE_DARK)
    im.ellipse(*point(8,15),1,1,INK)
    # A rolled channel runs down the face; both ends expose its curved lip.
    face([(11,12),(103,12),(112,10),(109,14),(12,16)],BLUE)
    stroke(im,[point(12,13),point(45,13),point(69,12)],IVORY)
    if reverse:
        # The edge was filed by hand. Three short parallel scratches converge
        # on its valley, distinguished from the factory measurement divisions.
        for u in (51,54,57):
            stroke(im,[point(u,13),point(u+3,16)],BLUE)
        stroke(im,[point(51,21),point(55,16),point(57,17)],IVORY)
        im.label(*point(77,12),"E.V.",BLUE_DARK)
        stroke(im,[point(15,17),point(39,17)],BLUE)
        face([(84,0),(93,0),(92,4),(85,4)],PINK_LOW)
    else:
        # Worn spring slider flares into two jaws that project past the ruler.
        face([(63,-7),(77,-7),(82,-4),(80,3),(76,5),(77,18),(82,21),
              (80,25),(65,27),(62,24),(64,18),(65,5),(61,2)],PINK,PINK_LOW)
        face([(65,3),(73,1),(77,4),(76,11),(69,13),(64,10)],PINK_LOW)
        for u in (67,70,73):
            stroke(im,[point(u,4), point(u,9)],PINK_LIGHT)
        face([(64,-5),(76,-6),(78,-4),(75,-3),(65,-2)],PINK_LIGHT)
        stroke(im,[point(67,6),point(74,5),point(73,19),point(65,21)],PINK_LOW)
        stroke(im,[point(62,9),point(55,9),point(51,13)],BLUE)
        for i in (17,36,56,97):
            im.put(*point(i,17),IVORY)
    return counter(im)


def fare_roll(reverse):
    im = stage(WALL, {WALL:"332e3a", BLUE_DARK:"314963", BLUE:"6589a5",
                      GLASS:"b1c7cb", BRASS_DARK:"75543d", IVORY:"e4d5ae"})
    if reverse:
        im.poly([(16,38),(60,28),(84,30),(132,21),(134,29),(132,31),
                 (137,35),(135,38),(140,43),(138,47),(143,51),(141,55),(144,61),
                 (94,69),(69,64),(28,72)],GLASS,BLUE_DARK)
        im.poly([(18,39),(59,30),(66,54),(29,66)],BLUE,BLUE_DARK)
        im.label(26,41,"VESPER",IVORY)
        im.label(33,50,"BUS",GLASS)
        im.line(69,61,82,59,BLUE)
        for y in range(32,64,4):
            im.line(62+(y-32)//4,y,62+(y-32)//4,y+1,BLUE_DARK)
        im.label(85,34,"OLD BATHS",BLUE_DARK)
        im.line(84,42,132,35,BLUE)
        im.label(106,46,"017",BLUE_DARK)
        # The little punch is crescent-shaped, with a genuine void at its tip.
        im.ellipse(91,50,8,7,WALL)
        im.ellipse(94,47,7,6,GLASS)
        stroke(im,[(84,51),(86,54),(91,55),(94,54)],BLUE_DARK)
        im.line(105,57,133,52,BLUE)
        # The last fare is thin enough to take a thumb crease. The serrated
        # edge remains attached at two pale fibres, each picked out against blue.
        stroke(im,[(67,36),(79,40),(87,40)],IVORY)
        stroke(im,[(136,38),(138,42),(138,45)],IVORY)
        im.line(139,47,141,49,IVORY)
    else:
        im.poly([(40,20),(59,13),(88,18),(100,30),(102,47),(97,60),
                 (78,68),(54,65),(38,55)],BLUE,INK)
        im.poly([(56,17),(73,17),(91,23),(99,32),(98,40),(79,35),
                 (62,30)],GLASS)
        im.ellipse(53,40,22,24,BLUE_DARK)
        im.ellipse(53,39,20,23,GLASS)
        for rx,ry,color in ((17,20,BLUE),(15,18,GLASS),(12,15,BLUE),(10,12,GLASS),
                            (7,9,BRASS_DARK),(4,6,INK)):
            im.ellipse(53,39,rx,ry,color)
        im.line(49,35,52,32,IVORY)
        # Offset ends in the paper spiral give the roll a beginning and an end.
        stroke(im,[(41,23),(48,20),(57,20),(63,23)],IVORY)
        stroke(im,[(44,51),(48,55),(54,56),(59,54)],GLASS)
        stroke(im,[(52,44),(55,41),(55,35)],BRASS_DARK)
        for x,y in ((79,23),(84,25),(89,27),(93,30)):
            im.line(x,y,x+1,y+2,BLUE_DARK)
        im.poly([(72,51),(84,53),(99,49),(121,43),(135,47),(143,65),
                 (127,63),(110,65),(96,72),(83,73)],GLASS,BLUE_DARK)
        im.poly([(118,45),(132,46),(137,51),(123,52)],BLUE)
        im.label(92,55,"017",BLUE_DARK)
        for y in (51,54,57,60,63):
            im.put(114+(y-51)//3,y,BLUE_DARK)
        im.line(80,57,86,67,BLUE)
        stroke(im,[(77,27),(85,29),(94,34)],BLUE)
    return counter(im)


def test_pressing(reverse):
    im = stage(BRUISE, {BRUISE:"43333c", BLUE_DARK:"384250", BLUE:"748993",
                        MIST:"a499a9", IVORY:"e9d8b7", BRASS:"be9e79"})
    # The record and sleeve reflect different parts of the same table lamp.
    im.poly([(17,22),(85,12),(100,61),(92,69),(27,79)],IVORY,BRASS_DARK)
    im.line(21,26,82,17,BRASS)
    im.line(29,73,88,65,BRASS)
    im.poly([(23,60),(29,61),(35,71),(28,73)],BRASS)
    x,y = (86,43) if reverse else (94,44)
    im.ellipse(x,y+2,50,31,INK)
    im.ellipse(x,y,49,31,BLUE_DARK)
    im.ellipse(x,y,48,30,INK)
    for dx,dy in ((-27,-18),(-24,-21),(21,18),(26,17)):
        direction = 1 if dy < 0 else -1
        stroke(im,[(x+dx,y+dy),(x+dx+direction*9,y+dy-direction*3),
                   (x+dx+direction*16,y+dy-direction*3)],BLUE_DARK)
    im.poly([(x-39,y-11),(x-26,y-21),(x-18,y-24),(x-7,y-8),(x-14,y-5)],BLUE_DARK)
    stroke(im,[(x-36,y-14),(x-29,y-19),(x-24,y-21)],BLUE)
    stroke(im,[(x+15,y+20),(x+25,y+17),(x+33,y+11)],VIOLET)
    # Grazing lamp light picks out concentric grooves only in two wedges.
    # Their opposite curvature and stepped edges follow the vinyl ellipse.
    for inset in (0,4,8):
        stroke(im,[(x-43+inset,y+3),(x-42+inset,y+8),
                   (x-36+inset,y+14),(x-30+inset,y+17)],BLUE_DARK)
        stroke(im,[(x+38-inset,y-9),(x+34-inset,y-14),
                   (x+27-inset,y-18),(x+21-inset,y-20)],VIOLET)
    stroke(im,[(x-32,y-15),(x-25,y-18),(x-20,y-19)],MIST)
    im.ellipse(x,y,17,11,BRASS_DARK)
    im.ellipse(x,y-1,16,10,IVORY)
    im.ellipse(x,y-1,2,1,INK)
    im.label(x-10,y-6,"B" if reverse else "A",BRASS_DARK)
    if reverse:
        # A tiny scratched chair on the smooth runout band. Its four legs
        # and angled back are legible at native scale.
        stroke(im,[(x+7,y+10),(x+7,y+15),(x+13,y+14),(x+12,y+10)],MIST)
        stroke(im,[(x+8,y+15),(x+8,y+18)],MIST)
        im.line(x+13,y+14,x+14,y+17,MIST)
        im.line(x+9,y+12,x+12,y+12,BLUE)
    else:
        im.line(x+4,y+4,x+11,y+3,BRASS)
        im.poly([(25,34),(57,30),(62,51),(29,55)],BRASS,BRASS_DARK)
        im.label(30,39,"LEON",BRASS_DARK)
        im.line(33,48,53,45,BRASS_DARK)
    return counter(im)


def new_belonging_scenes():
    for name, draw, sides in (
        ("red-score", red_score, ("bass-line", "page-four")),
        ("hem-gauge", hem_gauge, ("slider", "filed-notch")),
        ("fare-roll", fare_roll, ("spool", "last-transfer")),
        ("test-pressing", test_pressing, ("white-label", "runout-chair")),
    ):
        for side, title in enumerate(sides):
            yield f"{name}-{title}", draw(side)
