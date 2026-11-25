"""Regression checks for tile-edge halos and scene-local light on the native plates."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from art_city_visitors import kit, val
from art_lighting import lighting_variants
from art_palette_fit import fit_palettes, share_tile_shapes
from art_pocket_keepsakes import amber_bottle, pilgrim
from art_waiting import waiting_fit
from art_primitives import INK, PALETTE_RGB, WALL, WOOD, X_FLIP, Y_FLIP, Image, convert, rgb555


def raster(tiles, mapping, attrs, palette, width):
    result = []
    for y in range(len(mapping) * 64 // width):
        for x in range(width):
            position = y // 8 * (width // 8) + x // 8
            attr = attrs[position]
            row = 7 - y % 8 if attr & Y_FLIP else y % 8
            bit = x % 8 if attr & X_FLIP else 7 - x % 8
            lo, hi = tiles[mapping[position]][row * 2:row * 2 + 2]
            index = ((lo >> bit) & 1) + 2 * ((hi >> bit) & 1)
            result.append(palette[(attr & 7) * 4 + index])
    return result


class PlateConversionTest(unittest.TestCase):
    def test_plate_edge_has_one_color_in_every_light(self):
        im = Image(WALL, 64, 32)
        im.source_colors = {28: (237, 183, 127), 29: (129, 63, 74)}
        im.rect(0, 16, 64, 8, INK)
        im.rect(0, 24, 64, 8, WOOD)
        im.ellipse(29, 14, 10, 12, 29)
        im.ellipse(29, 12, 6, 9, 28)
        palettes, assigned = fit_palettes(im)
        encoded = convert(im, palettes, assigned)
        lights = lighting_variants(85, palettes)
        self.assertEqual(len(lights), 6)
        for light in lights:
            pixels = raster(*encoded, light, im.width)
            for field in (WALL, INK, WOOD, 28, 29):
                self.assertEqual(len({c for i, c in enumerate(pixels) if im.pixels[i] == field}), 1)
        neutral = raster(*encoded, lights[0], im.width)
        spring = raster(*encoded, lights[1], im.width)
        self.assertEqual(neutral[0], rgb555(PALETTE_RGB[WALL]))
        self.assertNotEqual(spring[0], neutral[0])
        self.assertEqual(spring[12 * im.width + 29], rgb555(im.source_colors[28]))

    def test_kits_hair_and_hand_do_not_inherit_the_plaster_light(self):
        # Her deep curls are near the plaster in value. Spring turns that
        # plaster blue and reveals any wrong index, even on a single strand.
        for scene, im in ((139, kit()), (139, kit(turned=True)), (165, kit(True))):
            with self.subTest(scene=scene):
                palettes, assigned = fit_palettes(im)
                encoded = convert(im, palettes, assigned)
                self.assertLessEqual(len(encoded[0]), 176)
                wall_positions = [i for i, v in enumerate(im.pixels) if v == WALL]
                cel_positions = [i for i, v in enumerate(im.pixels) if v in im.source_colors]
                self.assertTrue(wall_positions and cel_positions)
                for light in lighting_variants(scene, palettes):
                    picture = raster(*encoded, light, im.width)
                    plaster = picture[wall_positions[0]]
                    self.assertTrue(all(picture[i] == plaster for i in wall_positions))
                    self.assertTrue(all(picture[i] != plaster for i in cel_positions))

    def test_artist_ramp_retains_pupil_and_catchlight(self):
        im = kit()
        palettes, assigned = fit_palettes(im)
        encoded = convert(im, palettes, assigned)
        swatches = {rgb for ramp in palettes for rgb in ramp}
        self.assertIn((255, 208, 160), swatches)
        for light in lighting_variants(139, palettes):
            picture = raster(*encoded, light, im.width)
            self.assertEqual(picture[35 * im.width + 102], rgb555(PALETTE_RGB[INK]))
            self.assertEqual(picture[35 * im.width + 104], rgb555((255, 208, 160)))

    def test_private_contents_remain_visible_after_four_color_fit(self):
        # The late pack must retain the red L from his earlier soft pack.
        im = pilgrim()
        palettes, assigned = fit_palettes(im)
        native = raster(*convert(im, palettes, assigned),
                        [rgb555(c) for row in palettes for c in row], im.width)
        self.assertEqual(native[29 * im.width + 104], rgb555((179, 84, 77)))
        self.assertNotEqual(native[27 * im.width + 108], native[29 * im.width + 104])

        # It is the very same empty pharmacy bottle and cap. Its open mouth
        # and folded label stay where they were when the sweet peas arrive.
        empty, filled = amber_bottle(), amber_bottle(True)
        for y in range(11, 20):
            self.assertEqual(empty.pixels[y * 160 + 60:y * 160 + 92],
                             filled.pixels[y * 160 + 60:y * 160 + 92])
        for y in range(30, 52):
            self.assertEqual(empty.pixels[y * 160 + 56:y * 160 + 94],
                             filled.pixels[y * 160 + 56:y * 160 + 94])
        for y in range(48, 66):
            self.assertEqual(empty.pixels[y * 160 + 103:y * 160 + 136],
                             filled.pixels[y * 160 + 103:y * 160 + 136])
        lower_wall = [y * 160 + x for y in range(56, 67) for x in range(60, 94)]
        self.assertGreater(sum(empty.pixels[i] != filled.pixels[i] for i in lower_wall), 100)

    def test_val_workwear_and_leather_survive_the_seasonal_fit(self):
        for sunday, garment in ((False, (99, 123, 107)), (True, (144, 81, 107))):
            im = val(day_off=sunday)
            palettes, assigned = fit_palettes(im)
            encoded = convert(im, palettes, assigned)
            for light in lighting_variants(166 if sunday else 140, palettes):
                art = raster(*encoded, light, im.width)
                shoulders = [art[y * im.width + x] for y in range(26, 43) for x in range(34, 71)]
                self.assertGreater(shoulders.count(rgb555(garment)), 175)
                if not sunday:
                    for x, y in ((82, 50), (103, 57)):
                        boot = [art[row * im.width + col]
                                for row in range(y, y + 20) for col in range(x, x + 27)]
                        self.assertGreater(boot.count(rgb555(PALETTE_RGB[WOOD])), 140)
                    turned = val(looking_up=True)
                    second = waiting_fit(turned, im, palettes, assigned)
                    glance = raster(*convert(turned, *second), light, im.width)
                    self.assertEqual(art[46 * im.width:], glance[46 * im.width:])

    def test_shape_reuse_preserves_color_and_flip(self):
        a, b = (20, 31, 40), (214, 182, 152)
        palettes = [(a, b, b, b), (b, a, a, a)]
        tiles = [bytes([0x80, 0] * 8), bytes([0xFE, 0] * 8)]
        mapping, attrs = [0, 0, 1], [0, X_FLIP, 1]
        colors = [rgb555(p) for pal in palettes for p in pal]
        before = raster(tiles, mapping, attrs, colors, 24)
        compact = share_tile_shapes(tiles, mapping, attrs, palettes)
        self.assertEqual(len(compact[0]), 1)
        self.assertEqual(raster(*compact, colors, 24), before)


if __name__ == "__main__":
    unittest.main()
