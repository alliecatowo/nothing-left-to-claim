#pragma bank 43

#include "workbook.h"
#include "ledger.h"
#include "world.h"
#include "render.h"
#include "expressions.h"
#include "audio.h"

enum { INDEX, LESSON, REMINDER };
static uint8_t page, lesson, ready, cursor, pencil, correction;
static const char *const titles[] = {"Trace a ticket", "Gather a slip"};

void workbook_open(void) BANKED {
    uint8_t i;
    page = INDEX;
    lesson = 0;
    ready = receipt_count ? SKILL_TRACE : 0;
    for (i = 1; i < receipt_count; ++i) {
        const Receipt *row = &receipts[i];
        const Receipt *prev = row - 1;
        if (row->intake_day == prev->intake_day && row->original_ticket == prev->original_ticket) {
            ready |= SKILL_GATHER;
            break;
        }
    }
}

uint8_t workbook_art(void) BANKED {
    return page == INDEX ? ART_REN_WORKBOOK : ART_NONE;
}

static void index_draw(void) {
    uint8_t i;
    accent_label(1, 0, "REN'S WORKBOOK");
    for (i = 0; i < 2; ++i) {
        uint8_t row = 6 + i * 3, bit = 1u << i;
        if (i == lesson) focus_choice(0, row, 20, titles[i]);
        else label(1, row, titles[i]);
        label(2, row + 1, world.work_skills & bit ? "In my hands" :
            ready & bit ? "Ready to try" : "For later");
    }
    rule(12);
    if (world.work_skills & (1u << lesson))
        paragraph(13, 3, "I wrote down how\nto do it.");
    else if (ready & (1u << lesson))
        paragraph(13, 3, "Try it here on a\nspare ticket.");
    else paragraph(13, 3, lesson ? "First, check in a\ngroup on one slip." :
        "First, put a coat\non the rack.");
    label(1, 17, (ready | world.work_skills) & (1u << lesson) ? "A OPEN      B BACK" : "B BACK");
}

static void practice_draw(void) {
    static const char *const hooks[] = {"Hook B2", "Hook C1"};
    static const char *const stubs[] = {"Scarf      17", "Hat        71", "Coat       17"};
    uint8_t i;
    accent_label(1, 0, titles[lesson]);
    rule(1);
    if (page == REMINDER) {
        accent_label(1, 3, "IN MY HANDS");
        paragraph(5, 8, lesson ?
            "On a group pickup,\npick one piece.\nPress A on it\nagain to gather\nthe matching ones." :
            "At the counter, B\nopens the log.\nRead a live slip.\nSELECT takes me to\nthe hook it uses.");
        label(1, 14, lesson ? "B undoes a pick." : "B goes to the slip.");
        label(1, 17, "B WORKBOOK");
        return;
    }
    if (!lesson) {
        accent_label(1, 3, "TICKET 08");
        item_icon(16, 3, ITEM_JACKET);
        paragraph(5, 4, "Coat in at B2.\nMoved to C1 at 10.\nWhere is it now?");
    } else {
        accent_label(1, 3, "PICKUP 17");
        paragraph(5, 3, "Mark both pieces\nthat go together.");
    }
    for (i = 0; i < (lesson ? 3 : 2); ++i) {
        uint8_t y = 9 + i;
        const char *name = lesson ? stubs[i] : hooks[i];
        if (cursor == i) focus_choice(0, y, 20, name);
        else label(1, y, name);
        if (lesson && (pencil & (1u << i))) {
            if (cursor == i) focus_marker_tile(17, y, '+');
            else accent_marker(17, y, '+');
        }
    }
    if (correction) paragraph(13, 2, lesson ? "Read the digits\nleft to right." : "Look at the move\nunder the intake.");
    else if (lesson && pencil) label(1, 13, "One more to find.");
    label(1, 17, lesson ? "A MARK      B BACK" : "A TRACE     B BACK");
}

void workbook_draw(void) BANKED {
    if (page == INDEX) index_draw();
    else practice_draw();
}

uint8_t workbook_input(uint8_t key) BANKED {
    uint8_t bit = 1u << lesson;
    if (key & J_START) return BOOK_EXIT;
    if (key & J_B) {
        if (page == INDEX) return BOOK_EXIT;
        page = INDEX;
    } else if (page == INDEX) {
        if (key & (J_UP | J_DOWN)) lesson ^= 1;
        else if (key & J_A) {
            if (world.work_skills & bit) page = REMINDER;
            else if (ready & bit) {
                page = LESSON;
                cursor = pencil = correction = 0;
            }
        }
    } else if (page == LESSON) {
        uint8_t count = lesson ? 3 : 2;
        if (key & J_UP) cursor = cursor ? cursor - 1 : count - 1;
        else if (key & J_DOWN) cursor = cursor + 1 == count ? 0 : cursor + 1;
        else if (key & J_A) {
            correction = lesson ? cursor == 1 : cursor != 1;
            if (correction) return BOOK_STAY;
            audio_effect(SFX_PENCIL);
            if (lesson) {
                pencil ^= 1u << cursor;
                if (pencil != 5) return BOOK_STAY;
            }
            world.work_skills |= bit;
            page = REMINDER;
            return BOOK_LEARNED;
        }
    }
    return BOOK_STAY;
}

/* Only stage the exact items admitted to this pickup. The usual A confirmation
   still handles custody, promises, hold decisions and nested objects. */
uint8_t gather_pickup(RackState *rack) BANKED {
    uint8_t i, places[4], n = 0;
    if (!(world.work_skills & SKILL_GATHER) || rack->mode != RACK_RETURN ||
        !rack->picked || rack->picked >= rack->total) return 0;
    for (i = 0; i < rack->total; ++i) {
        const Object *item = &world.item[rack->expected[i]];
        if (!is_rack(item->place) || item->ticket != rack->ticket) return 0;
        if (rack_pick_index(rack, item->place) == RACK_NO_PICK) places[n++] = item->place;
    }
    if (n != rack->total - rack->picked) return 0;
    for (i = 0; i < n; ++i) rack->chosen[rack->picked++] = places[i];
    return 1;
}
