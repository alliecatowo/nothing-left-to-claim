"""Waiting poses at the same counter, with the same room light and belongings."""

from collections import Counter
from functools import partial

from art_city_visitors import annual_waiting, kit
from art_counter_habits import ella_with_bags
from art_people import cleaner, electrician, flowers_boy, leon, miri, regular, tourist
from art_primitives import color_distance, pigment_distance, source_colors
from art_rooms import work


# Each glance uses the hardware palettes of this exact encounter. Order matches
# entries 222–235 in the cartridge art directory.
WAIT_BASES = (139, 150, 27, 28, 29, 30, 31, 114, 115, 140, 141, 142, 156, 157)


def late_counter(person, x):
    # Their dated heads are the only changing marks in the blue-landing pose.
    def glance(im, position, date):
        person(im, position, 1)
    return work(2, glance, campaign=3, guest_x=x)


def wide_turns():
    yield "kit-wait", kit(turned=True)
    yield "ella-wait", ella_with_bags(True, glance=True)
    for name, person, x in (
        ("electrician", electrician, 96), ("tourist", tourist, 109),
        ("flower-boy", flowers_boy, 70), ("cleaner", cleaner, 56), ("regular", regular, 90),
    ):
        yield name + "-wait", work(0, partial(person, turned=False), guest_x=x)
    yield "miri-wait", late_counter(miri, 98)
    yield "leon-wait", late_counter(leon, 66)
    yield from annual_waiting()


def closest_shades(im, palettes):
    colors = source_colors(im)
    distance = pigment_distance(im, colors)
    return [[min(palette, key=lambda shade: distance(rgb, shade)) for rgb in colors]
            for palette in palettes]


def waiting_fit(im, base, palettes, assigned):
    """Keep the decoded base picture steady around the turning figure."""
    before = source_colors(base)
    after = source_colors(im)
    old_shades = closest_shades(base, palettes)
    new_shades = closest_shades(im, palettes)
    distance = pigment_distance(im, after)
    slots = list(assigned)
    columns = im.width // 8
    for tile, old_slot in enumerate(assigned):
        left, top = tile % columns * 8, tile // columns * 8
        pairs = Counter((base.pixels[pos], im.pixels[pos])
                        for y in range(top, top + 8)
                        for pos in range(y * im.width + left, y * im.width + left + 8))
        if all(before[a] == after[b] for a, b in pairs):
            continue

        def cost(slot):
            total = 0
            for (a, b), count in pairs.items():
                shade = new_shades[slot][b]
                if before[a] == after[b]:
                    # A stationary wall can share a tile with a moving cheek.
                    # Match what that wall actually looked like in the base ROM.
                    total += 32 * count * color_distance(old_shades[old_slot][a], shade)
                else:
                    total += count * distance(after[b], shade)
            return total, slot != old_slot

        slots[tile] = min(range(len(palettes)), key=cost)
    return palettes, slots
