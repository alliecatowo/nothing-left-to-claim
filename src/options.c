#pragma bank 3

#include "options.h"
#include "render.h"
#include "world.h"

static uint8_t cursor;
static const char *const menu_items[] = {
    "Continue", "Text speed", "Scene motion", "Hotspot labels",
    "Music", "Effects", "Save checkpoint", "Return to title", "How to play", "Ren's workbook"
};

static const char *const speeds[] = {"Instant", "Fast", "Slow"};

void options_begin(void) BANKED { cursor = 0; }

uint8_t options_input(uint8_t keys, uint8_t at_title) BANKED {
    uint8_t count = at_title ? 7 : 10;
    if (keys & (J_B | J_START)) return OPTION_RESUME;
    if (keys & J_UP) cursor = cursor ? cursor - 1 : count - 1;
    if (keys & J_DOWN) cursor = cursor + 1 == count ? 0 : cursor + 1;
    if (!(keys & J_A)) return OPTION_IDLE;
    switch (cursor) {
        case 0: return OPTION_RESUME;
        case 1: world.text_speed = (world.text_speed + 1) % 3; break;
        case 2: world.calm ^= 1; break;
        case 3: world.hotspots ^= 1; break;
        case 4: world.music ^= 1; break;
        case 5: world.sound ^= 1; break;
        case 6: return at_title ? OPTION_HELP : OPTION_SAVE;
        case 7: return OPTION_TITLE;
        case 8: return OPTION_HELP;
        case 9: return OPTION_WORKBOOK;
    }
    return OPTION_CHANGED;
}

static void option_value(uint8_t item, uint8_t x, const char *value) {
    if (cursor == item) focus_label(x, 5 + item, value);
    else label(x, 5 + item, value);
}

void options_draw(uint8_t at_title, uint8_t has_save, uint8_t save_issue) BANKED {
    uint8_t i, count = at_title ? 7 : 10;
    accent_label(1, 1, at_title ? "OPTIONS" : "PAUSED");
    rule(2);
    if (save_issue) label(1, 3, "SAVE RETRY NEEDED");
    else if (has_save) label(1, 3, "CHECKPOINT SAVED");
    else label(1, 3, "NO SHIFT STARTED");
    for (i = 0; i < count; ++i) {
        const char *name = menu_items[at_title && i == 6 ? 8 : i];
        if (i == cursor) {
            focus_band(0, 5 + i, 20);
            focus_marker_tile(1, 5 + i, '>');
            focus_label(2, 5 + i, name);
        } else label(2, 5 + i, name);
    }
    option_value(1, 13, speeds[world.text_speed]);
    option_value(2, 15, world.calm ? "Calm" : "Full");
    option_value(3, 17, world.hotspots ? "On" : "Off");
    option_value(4, 17, world.music ? "On" : "Off");
    option_value(5, 17, world.sound ? "On" : "Off");
    label(1, 17, "A SELECT  B BACK");
}
