#pragma bank 39

#include "completion.h"
#include "game_help.h"
#include "render.h"
#include "world.h"
#include "visitors.h"

typedef struct {
    uint8_t action;
    const char *label;
} Entry;

static const Entry chapters[] = {{END_NEXT, "Next chapter"}, {END_DAWN, "Watch the dawn"}, {END_FLAT, "Stay in the flat"}};
static const Entry matinee[] = {{END_NEXT, "Play the matinee"}, {END_FLAT, "Stay in the flat"}, {END_HISTORY, "Ticket history"}};
static const Entry year[] = {{END_NEXT, "Work next Friday"}, {END_CALL, "Play the door call"}, {END_FLAT, "Stay in the flat"}};
static const Entry last[] = {{END_FLAT, "Stay in the flat"}, {END_CALL, "Play the door call"}, {END_TICKET, "The last ticket"}, {END_HISTORY, "Ticket history"}};
static const Entry dawn = {END_DAWN, "Watch the dawn"};

static const Entry *entry(uint8_t index) {
    const Entry *list;
    if (world.shift == SHIFT_COUNT - 1) list = last;
    else if (world.shift == MATINEE_LAST_SHIFT) list = year;
    else if (world.shift == MATINEE_FIRST_SHIFT - 1) list = matinee;
    else list = chapters;
    if (list[index].action == END_CALL && !world.matinee_cue) return &dawn;
    return list + index;
}

void completion_draw(uint8_t cursor) BANKED {
    uint8_t i, final = world.shift == SHIFT_COUNT - 1, y = final ? 13 : 14;
    if (final) {
        accent_label(1, 0, "HERE, FOR NOW");
        label(16, 0, "365");
        label(1, 12, world.year_flags & IVO_ON_DESK ? "Ivo has the keys" : "Two chairs here");
    } else draw_chapter_caption();
    for (i = 0; i < (final ? 4 : 3); ++i) {
        const Entry *item = entry(i);
        if (i == cursor) focus_choice(1, y + i, 18, item->label);
        else label(2, y + i, item->label);
    }
    label(1, 17, "A CHOOSE    B TITLE");
}

uint8_t completion_input(uint8_t key, uint8_t *cursor) BANKED {
    uint8_t count = world.shift == SHIFT_COUNT - 1 ? 4 : 3;
    if (key & J_UP) *cursor = *cursor ? *cursor - 1 : count - 1;
    else if (key & J_DOWN) *cursor = *cursor + 1 == count ? 0 : *cursor + 1;
    else if ((key & J_SELECT) && count == 3) return END_NEXT;
    else if (key & J_A) return entry(*cursor)->action;
    else if (key & J_B) return END_TITLE;
    return END_IDLE;
}
