#pragma bank 17

#include "expressions.h"
#include "render.h"
#include "world.h"

uint8_t dialogue_art(uint8_t shift, const Beat *beat, const Message *line) BANKED {
    if (shift == 1 && line == &msg_ella_boundary) return ART_ELLA_HAND_RAISED;
    if (shift != 0) return ART_NONE;
    if (line == &msg_ella_adjacent) return ART_HOOKS_TOGETHER;
    if (line == &msg_ella_separate) return ART_HOOKS_APART;
    if (!beat) return ART_NONE;
    if (beat->kind == BEAT_RETURN && beat->group == 11) return ART_TWO_BOWS;
    if (line == &beat->line && beat->kind == BEAT_INTAKE && beat->items[0] == ITEM_JACKET)
        return ART_REGULAR_SHOWS_CUFF;
    return ART_NONE;
}

uint8_t inspection_art(uint8_t item, uint8_t view, uint8_t open_zip, uint8_t flash_frames) BANKED {
    if (item >= ITEM_RED_SCORE) return ART_NEW_BELONGINGS + view - VIEW_COUNT - 40;
    if (item >= ITEM_REN_COAT) return ART_SAL_MIN + 1 + item - ITEM_REN_COAT;
    else if (item >= ITEM_PUNCH) return ART_SUPPORT_OBJECTS + view - VIEW_COUNT - 24;
    else if (item >= ITEM_HEART_KEYS) return ART_CAMPAIGN_OBJECTS + view - VIEW_COUNT;
    else if (item >= ITEM_UMBRELLA) return ART_UMBRELLA + item - ITEM_UMBRELLA;
    else if (item >= HERO_COUNT) return ART_PLAIN_COAT + item - HERO_COUNT;
    else if (open_zip) return ART_BAG_OPEN;
    else if (flash_frames && !world.calm && view == VIEW_LIGHTER_OPEN) return ART_LIGHTER_FLAME;
    else if (view == VIEW_JACKET_FRONT && (world.item[ITEM_JACKET].state & JACKET_REPAIRED))
        return ART_REPAIRED_JACKET;
    else if (view == VIEW_JACKET_POCKET && world.item[ITEM_PHOTO].place != LOC_NESTED)
        return ART_EMPTY_POCKET;
    else return ART_INSPECTION + view;
}
