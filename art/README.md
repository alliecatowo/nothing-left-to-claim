# Original pixel art

The editable drawings live in the Python source files under `tools` and in `art/portraits`. They combine integer-pixel shapes, hand-authored details, and indexed portrait drawings. The build uses the Python standard library and produces Game Boy Color bitplanes directly.

- `art_rooms.py` contains the exterior, coat check, apartment, and room states.
- `art_people.py` and the adjacent `art_people_*.py` files stage the original eight visitors at the desk, including their hands, clothing and belongings.
- `art_ren_post.py` draws Ren’s papers, both signs as they take shape, and the stitched workbook with ticket 014.
- `art/portraits/*.xpm` holds editable cels for all fourteen recurring visitors. Each XPM2 character paints one pixel. `art_portraits.py` composites them into the room. `art_cast_closeups.py` and `art_city_visitors.py` stage the speaking portraits. Wide shots keep the props and hand gestures visible during exchanges.
- `art_objects.py` contains the eight hero objects, their close-ups, and the ordinary coats and bouquet.
- `art_icons.py` contains the placement silhouettes.
- `art_primitives.py` defines the shared paint colors, drawing operations, and 2bpp tile conversion. An image can supply additional RGB pigments using `im.source_colors` at indices 28–255.
- `art_palette_fit.py` selects seven four-color hardware palettes per scene. `art_lighting.py` generates the seasonal and matinee variants for the rooms that receive window light.

Run `python3 tools/art_build.py --out build` to generate the banked C data. The 160 × 88 PNGs in `build/art_preview` decode the cartridge bitplanes and palette attributes under their base lighting. `build/art_manifest.json` lists each scene’s palettes, lighting variants, tile count, and bank. The renderer places each plate below the status row, leaving rows 12–17 for controls and dialogue. Palette 7 supplies the text and focus colors.

Each 8 × 8 tile can show four colors. The converter fits those colors to the whole painting. Along a silhouette, a single tile can hold both plaster and skin. The three most common flat fields with at least two solid tiles retain their exact pigments in every tile they touch. Artists can use `im.focal_areas` to give eyes, hands, or a small object extra weight during the fit. These are `(left, top, right, bottom, added_weight)` rectangles with exclusive right and bottom edges. Seasonal light changes every instance of a wall or window pigment together, including copies in a portrait palette.

The exporter reuses mirrored patterns and can share an existing pattern under a different palette when every displayed pixel matches. The limit is 176 patterns per plate. Ordinary art banks hold at most 15,000 bytes. The matinee plates use available space alongside the score in bank 2. Run `python3 -B tests/art_palette_test.py` to check shared wall colors under every light and equivalence after tile reuse.

Each waiting portrait and its alternate use the same seven scene palettes. The renderer loads the second drawing into unused tile memory and prepares its map while the first remains visible. At vertical blank it switches the tile addressing mode and background map together. The HUD uses the common tile IDs 128–255 and stays on screen. The native playthrough checks every displayed frame of all 28 counter and speaking transitions.

`art_dawn.py` holds sixteen color stages for the dawn exterior and the ornament's projection, plus eight frames of one dust mote. The frames target two CGB background palette slots and one unique background pattern, allowing the window scene to advance without replacing the room. `build/art_dawn.inc` contains the cartridge data. Four representative stages are decoded into `build/art_preview` alongside the empty dawn apartment and folded umbrella plates.

`art_campaign.py` contains the twelve expansion objects and their paired inspection views. The expanded room plates retain each change across the six visitor compositions. The art exporter skips ROM banks 16–18 for the campaign data and reserves the text palette as before.

`art_outings.py` stages the rooftop planting and the dawn pier with the dog. `art_support_props.py` adds grip, underside, lid, tape, and rim studies for the late-bus and repair-stall belongings. The original locations keep their status row and placement anchors, with revised sight lines, lighting, and materials. Tile patterns can be reused in CGB horizontal and vertical orientation, and bank 30 remains reserved for the runtime UI.

`art_radio.py` draws the close-up of the apartment's tuner. The existing room plate remains the background for listening.

`art_expressions.py` draws six reactions at the counter. `art_regular_handoff.py` frames the Regular waiting for his jacket. `art_matinee.py` draws the dance floor and the shared desk during the last song. `art_sounddesk.py` keeps all three instruments on one counter throughout playback. The cartridge moves a focus marker and highlights each note as it sounds.

The year adds Kit, Val, Ivo, June, Sal and Min in `art_city_visitors.py`. `art_year_objects.py` draws their objects in close-up. `art_night_bus.py` and `art_late_fees.py` stage two evening visits. The sign, bench location, new hand poses, and seasonal room lighting follow choices made in play.


`art_turns.py` collects the fourteen alternate speaking poses. The smaller work cels in `art/portraits` keep hands and belongings readable in the wide shots. `art_new_belongings.py` draws the score, hem gauge, fare roll and test pressing in both inspection states. `art_paper_letters.py` draws the ferry stencil, bus transfer and set list at the scale used by their interactive hotspots.

`art_pocket_keepsakes.py` draws two cigarette packs, a mint tin and the two lives of an amber bottle. Compare the rim and cap in both bottle views, or the crease in the soft pack against the corners of the hard pack. These details have to survive conversion to four colors in each 8 × 8 tile.
