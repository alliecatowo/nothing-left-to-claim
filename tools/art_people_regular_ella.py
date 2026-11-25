"""Ella's wool coat and the Regular's repaired leather at the hatch."""

from art_work_clothes import work_bust


def regular(im, x, date, *, turned=None):
    if turned is None:
        turned = date == 0
    return work_bust(im, x, "regular", glance=not turned)


def ella(im, x, date, *, expression=None):
    shade = work_bust(im, x, "ella", glance=date != 0 or expression == "firm")
    # Keep the gestures on the same shoulders while changing the line of her
    # mouth and eyelids. At this scale a crease is just two or three pixels.
    if expression == "pleased":
        im.line(x - 7, 22, x - 4, 21, shade["d"])
        im.line(x, 21, x + 2, 20, shade["d"])
        im.line(x - 3, 25, x, 25, shade["t"])
        im.put(x + 1, 24, shade["d"])
    elif expression == "firm":
        im.line(x - 7, 20, x - 4, 21, shade["h"])
        im.line(x, 20, x + 2, 19, shade["h"])
        im.line(x - 5, 26, x - 1, 26, shade["d"])
