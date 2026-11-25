"""Reflect seasonal daylight in the painted wall and window pigments."""

from art_primitives import PALETTES, rgb555

# RGB555 triples. Shared ink stays the same in skin, wood and plaster.
PLASTER = (
    ((6, 7, 10), (12, 15, 16), (18, 22, 19)),
    ((9, 7, 10), (17, 13, 14), (24, 20, 17)),
    ((8, 6, 9), (15, 11, 13), (21, 15, 15)),
    ((6, 6, 10), (11, 13, 18), (18, 20, 24)),
)
WINDOW = (
    ((7, 11, 14), (13, 18, 19), (23, 26, 23)),
    ((11, 12, 15), (21, 18, 16), (29, 25, 18)),
    ((10, 9, 14), (19, 13, 15), (26, 19, 17)),
    ((7, 10, 15), (14, 17, 22), (23, 26, 29)),
)
# At the flat the shelf plant and glazed kitchenware catch distinct colors
# as the year turns. Other locations keep their own green materials.
FLAT_GREEN = (
    ((7, 11, 11), (13, 19, 14), (22, 25, 18)),
    ((7, 12, 10), (12, 20, 12), (23, 26, 15)),
    ((10, 10, 10), (18, 16, 10), (26, 22, 14)),
    ((7, 10, 13), (13, 16, 18), (23, 25, 23)),
)
MATINEE = {
    0: ((9, 8, 12), (18, 16, 18), (27, 23, 22)),
    2: ((9, 12, 13), (18, 20, 17), (29, 27, 22)),
    3: ((12, 13, 15), (23, 19, 17), (31, 26, 19)),
}


def lighting_variants(scene_id, palettes):
    # These are stable plate IDs shared with src/render.h and src/expressions.h.
    if 197 <= scene_id <= 210:
        scene_id -= 14
    shared_counter = 85 <= scene_id <= 105 or scene_id in (114, 115) or 184 <= scene_id <= 191
    year_room = (shared_counter or scene_id in (2, 25) or 183 <= scene_id <= 196 or
                 139 <= scene_id <= 143 or 150 <= scene_id <= 168)
    # entry 0: unlit; 1..4: spring through winter; 5: matinee
    changes = [{}]
    if year_room:
        for season, (wall, glass) in enumerate(zip(PLASTER, WINDOW)):
            ramps = {0: wall, 3: glass}
            if scene_id in (2, 25):
                ramps[2] = FLAT_GREEN[season]
            changes.append(ramps)
    if shared_counter:
        changes.append(MATINEE)
    words = []
    for ramps in changes:
        reflected = {
            pigment: r | g << 5 | b << 10
            for ramp, triples in ramps.items()
            for pigment, (r, g, b) in zip(PALETTES[ramp][1:], triples)
        }
        words.append([reflected.get(pigment, rgb555(pigment)) for pal in palettes for pigment in pal])
    return words
