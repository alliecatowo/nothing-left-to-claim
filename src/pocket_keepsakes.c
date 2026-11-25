#pragma bank 42

#include "pocket_keepsakes.h"
#include "render.h"
#include "world.h"
#include <string.h>

enum { SOFT_PACK = 239, HARD_PACK, MINT_TIN, AMBER_BOTTLE, SEED_BOTTLE };
enum { EARLY_POCKET_NOTICED = 32, LATE_POCKET_NOTICED = 64 };

typedef struct {
    const char *title, *text, *action, *reverse, *detail;
} Pocket;

static const Pocket pockets[] = {
    {"Lighthouse", "A red soft pack.\nThe paper gives\nunder your thumb.",
     "Turn the pack", "Behind the pack", "A folded rota. One\nshift circled. One\nticked in blue."},
    {"Pilgrim", "Navy cardboard.\nOne white tip has\na little red L.",
     "Turn the pack", "Two ferry tickets", "Two return fares.\nOne folded small\nenough for a ring."},
    {"Min's mint tin", "A half-smoked\njoint in a dented\npeppermint tin.",
     "Lift the paper", "Under the lid", "MILK, then SOAP.\nThe S starts under\nthe lid hinge."},
    {"Amber bottle", "An empty pill pot.\nOne clean patch\nunder the label.",
     "Turn the bottle", "Folded label", "Old blue gum. The\nname stays inside\nthe folded label."},
    {"The amber bottle", "Same amber glass.\nLittle brown seeds\nknock at the cap.",
     "Turn the bottle", "New handwriting", "SWEET PEA. A knot\nof garden twine\nholds the new tag."}
};

uint8_t pocket_art(uint8_t id) BANKED {
    const Object *item;
    uint16_t day;
    if (id == ITEM_MIN_COAT) return MINT_TIN;
    if (id != ITEM_ELECTRIC_COAT && id != ITEM_FLOWER_COAT) return ART_NONE;
    /* An inspected intake can precede its new receipt. A coat in continued
       custody, including one kept in the flat, still has its original contents. */
    item = &world.item[id];
    day = item->place == LOC_NONE || item->place == LOC_RETURNED || !item->intake_day ?
        dates[world.shift] : item->intake_day;
    if (id == ITEM_ELECTRIC_COAT) return day < 57 ? SOFT_PACK : HARD_PACK;
    return day < 71 ? AMBER_BOTTLE : SEED_BOTTLE;
}

void pocket_draw(uint8_t id, uint8_t detail) BANKED {
    uint8_t art = pocket_art(id);
    const Pocket *p;
    if (art == ART_NONE) return;
    p = &pockets[art - SOFT_PACK];
    accent_label(1, 0, detail ? p->reverse : p->title);
    paragraph(12, 3, detail ? p->detail : p->text);
    focus_command(16, detail ? "Put back" : p->action);
    label(1, 17, "B Close pocket");
}

static uint8_t notice_flag(uint8_t art) {
    return art == HARD_PACK || art == SEED_BOTTLE ? LATE_POCKET_NOTICED : EARLY_POCKET_NOTICED;
}

uint8_t pocket_notice(uint8_t id) BANKED {
    uint8_t art = pocket_art(id), flag;
    if (art == ART_NONE) return 0;
    flag = notice_flag(art);
    if (world.item[id].state & flag) return 0;
    world.item[id].state |= flag;
    return 1;
}

const Message *pocket_pickup(const Beat *beat) BANKED {
    static char page[CAMPAIGN_PAGE_CAP];
    static Message answer;
    const char *line = 0;
    uint8_t id, i, art;
    uint16_t day;
    if (beat->kind != BEAT_RETURN) return &beat->line;
    for (i = 0; i < beat->count; ++i) {
        id = beat->items[i];
        if (!world.item[id].state || !is_rack(world.item[id].place) ||
            world.item[id].ticket != beat->group) continue;
        art = pocket_art(id);
        if (art == ART_NONE || !(world.item[id].state & notice_flag(art))) continue;
        day = dates[world.shift];
        if (id == ITEM_FLOWER_COAT && beat->line.speaker == SP_FLOWER_BOY) {
            if (day == 1 && beat->group == 16)
                line = "Slept last night.\nFirst in a while.\nBoth, please.";
            else if (day == 71) line = "Sweet peas, Ren.\nShake it. Always\none in the cap.";
            else if (day == 225) line = "The first flowers\nwere blue as the\nseats on the bus.";
        } else if (id == ITEM_ELECTRIC_COAT && beat->line.speaker == SP_ELECTRICIAN) {
            if (day == 15) line = "One for the walk.\nHalf now, half in\nthe ferry queue.";
            else if (day == 57) line = "My wife folds hers\nthat small. We get\nthe ferry at six.";
            else if (day == 260) line = "That red one's for\nmy wife. She gets\nthe last boat in.";
        } else if (id == ITEM_MIN_COAT && beat->line.speaker == SP_MIN) {
            if (day == 155) line = "Did I put milk?\nThere's a list in\nthere somewhere.";
            else if (day == 253) line = "We both got milk.\nTwo whole pints in\none little fridge.";
        }
        if (line) {
            strcpy(page, line);
            answer.speaker = beat->line.speaker;
            answer.text = page;
            return &answer;
        }
    }
    return &beat->line;
}
