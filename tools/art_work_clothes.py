"""The eight coat-check guests, painted through the hands and coat hem."""

from art_portraits import load_portrait, paint_portrait
from art_primitives import INK, WALL


# Chestnut skin, silver hair and warm wood can be very close in value.
# Reserve one bridge for the face where a new sleeve meets the painted wall.
FACE_RAMPS = {
    "ella": "kdsg", "cleaner": "khsl", "regular": "kdsg",
    "miri": "kdsl", "leon": "kdsl",
}


def work_bust(im, x, visitor, *, glance=False, away=False):
    suffix = "-away" if away else ("-work-glance" if glance else "-work")
    name = visitor + suffix
    _, rows = load_portrait(name)
    left = x - len(rows[0]) // 2
    top = 7
    colors = paint_portrait(im, name, left, top)
    # The face and the hands carrying the prop get first choice of the
    # seven hardware palettes. Keep both faces when two guests share a shot.
    im.focal_areas = getattr(im, "focal_areas", []) + [
        (x - 16, top + 2, x + 18, top + 27, 12),
        (x - 28, top + 30, x + 29, top + 52, 4),
    ]
    if visitor in FACE_RAMPS:
        face = tuple(colors.get(shade, colors["s"]) for shade in FACE_RAMPS[visitor])
        if not getattr(im, "hardware_palettes", ()):
            im.hardware_palettes = (face, (WALL, INK, face[1], face[2]))
        im.focal_areas.append((x - 12, 15, x + 10, 27, 18))
    return colors
