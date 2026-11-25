#pragma bank 38
#include "year.h"
#include "visitors.h"
#include "world.h"
#include "ren_life.h"
#include "matinee.h"
#include <string.h>

typedef struct {
    const char *arrival;
    uint8_t lead, guest, item, second;
    const char *intake, *visit, *pickup, *closing;
} Week;
static const Week weeks[] = {
#include "year_weeks.inc"
};
typedef char weeks_fill_year[sizeof(weeks)/sizeof(weeks[0]) == SHIFT_COUNT - YEAR_FIRST_SHIFT ? 1 : -1];

static uint8_t slip(uint8_t week) { return 81 + week % 9; }
static uint8_t decision(uint8_t week) {
    switch (week) {
        case 2: return VIS_SLIPS;
        case 7: return VIS_PRINT;
        case 15: return VIS_STOP;
        case 20: return VIS_MUG;
        case 27: return VIS_WINDOW;
        case 31: return VIS_BELL;
        case 32: return VIS_DEPOT;
        case 38: return VIS_LAST;
    }
    return CAM_NONE;
}

void year_arrival(uint8_t shift, char *text) BANKED {
    strcpy(text, weeks[shift - YEAR_FIRST_SHIFT].arrival);
}

uint8_t year_count(uint8_t shift) BANKED {
    uint8_t w = shift - YEAR_FIRST_SHIFT;
    return 3 + (w == 1 || w == 2 || w == 12 || w == 20 || w == 31 || w == 32 || w == 38);
}
static void on_hook(Beat *b, uint8_t kind, uint8_t id, uint8_t ticket) {
    b->kind = kind;
    b->items[0] = id;
    b->count = 1;
    b->group = ticket;
}
static uint8_t checked_today(uint8_t id, uint8_t ticket) {
    const Object *item = &world.item[id];
    return is_rack(item->place) && item->ticket == ticket && item->intake_day == dates[world.shift];
}

/* A pre-v8 checkpoint can resume between intake and pickup. Return the
   objects on that customer's actual receipt, including the old stand-ins. */
static uint8_t primary_claim(uint8_t id, uint8_t ticket) {
    uint8_t legacy;
    if (id == ITEM_RED_SCORE) legacy = ITEM_BOOK;
    else if (id == ITEM_TEST_PRESSING) legacy = ITEM_THIMBLE;
    else return id;
    return !checked_today(id, ticket) && checked_today(legacy, ticket) ? legacy : id;
}

static const char *noticed_claim(uint8_t week, uint8_t id, const char *ordinary) {
    if (id < ITEM_RED_SCORE || !(world.item[id].state & 1)) return ordinary;
    switch (week) {
        case 3: return "See May's rest?\nI watch her hand.\nShe cues us in.";
        case 6: return "Feel that notch?\nVal can get on her\nbike in that hem.";
        case 12: return "Kit cut that moon\nher first morning.\nTook both hands.";
        case 24: return "Val's notch. She\nfiles her own now.\nHas three.";
        case 27: return "May held the rest.\nEven the man above\nus stopped.";
        case 32: return "They want my roll.\nThe last blue fare\nis Kit's to keep.";
        case 33: return "We all waited on\nthat red rest. May\nlifted one finger.";
        case 34: return "Val made a notch\nfor my coat. Never\nhad one of my own.";
        case 37: return "My little chair.\nJune drew it with\na compass point.";
    }
    return ordinary;
}

uint8_t year_beat(uint8_t shift, uint8_t index, Beat *b, char *text, uint8_t *script) BANKED {
    uint8_t w = shift - YEAR_FIRST_SHIFT, count = year_count(shift);
    uint8_t ask_after_pickup = w == 20 || w == 31 || w == 32 || w == 38;
    const Week *week = &weeks[w];
    const char *line;
    if (index >= count) return 0;
    memset(b, 0, sizeof(*b));
    *script = CAM_NONE;
    b->line.speaker = week->lead;
    if (index == 0 && (w == 1 || w == 12)) {
        uint8_t mug = w == 1;
        b->line.speaker = mug ? SP_KIT : SP_VAL;
        on_hook(b, BEAT_RETURN, mug ? ITEM_KIT_MUG : ITEM_BOOTS, slip(w-1));
        line = mug ? "My cup, please.\nBeen drinking out\nof a jam jar." : "Seven days. Were\nmy feet really\nthis small?";
    } else if (index == (uint8_t)(w == 1 || w == 12)) {
        on_hook(b, BEAT_INTAKE, week->item, slip(w));
        if (week->second != NO_ITEM) b->items[b->count++] = week->second;
        line = week->intake;
        if (week->item == ITEM_REN_COAT && w != 38) b->line.speaker = SP_IVO;
    } else if (index == count - 1 && ask_after_pickup) {
        *script = decision(w);
        b->kind = BEAT_CAMPAIGN_ASK;
        b->line.speaker = w == 38 ? SP_IVO : w == 32 ? SP_NONE : week->lead;
        line = w == 20 ? "We've one mug too\nmany. Yours, or\nfor the till?" : w == 31 ?
            "Where shall this\nbell go when the\nshop shuts?" : w == 32 ?
            "Two taps outside.\nKit has the bus up\nagainst the kerb." : "I can do Friday.\nAll yours, or\nshall we share?";
    } else if (index == count - 1 || (index == 2 && (w == 2 || ask_after_pickup))) {
        line = week->pickup;
        if (w != 0 && w != 11) {
            on_hook(b, BEAT_RETURN, primary_claim(week->item, slip(w)), slip(w));
            if (w == 2) {
                if (index == 2) {
                    b->items[0] = ITEM_MIN_COAT;
                    b->line.speaker = SP_MIN;
                    if (world.year_flags & TWO_SLIPS) b->group = 90;
                    line = (world.year_flags & TWO_SLIPS) ? "My own slip. I'll\nleave Sal the\nhouse keys." : "Sal's here. He's\nholding our slip\nupside down.";
                } else line = "Just mine now.\nGot the keys. Good\nnight, Ren.";
            } else if (week->second != NO_ITEM && checked_today(week->second, b->group)) {
                b->items[b->count++] = week->second;
            }
            line = noticed_claim(w, b->items[b->count - 1], line);
            if (w == 38) b->line.speaker = SP_REN;
        }
    } else {
        b->line.speaker = week->guest;
        line = week->visit;
        if (w == 1 || w == 32) {
            uint8_t sign = ren_post_stall_sign();
            if (w == 1 && sign) line = sign == 1 ?
                "That N on Nell's\nsign. Same one on\nthe NORTH ferry." :
                "That silver needle\nled me right in.\nFeel this new hem.";
            else if (sign) line = sign == 1 ?
                "I pass Nell's sign\ntwice each round.\nI wave at the N." :
                "From the top deck\nyour needle's just\na flash of white.";
        }
        if (!ask_after_pickup) *script = decision(w);
        if (*script) b->kind = BEAT_CAMPAIGN_ASK;
        if (w == 2) { b->line.speaker = SP_SAL; line = "One slip for two\ncoats. Can Min go\nahead on her own?"; }
        if (w == 7) { b->line.speaker = SP_TOURIST; line = "First photo for\nmy own wall. Which\none would you put?"; }
        if (w == 8 && (world.year_flags & TWO_SLIPS)) line = "Still got my half\nof that first slip\nin my wallet.";
        if (w == 16) line = (world.year_flags & STREET_PRINT) ? "Rain streaks. Her\nown kitchen lit up\nacross the street." : "A tap, a dish, a\nbar of yellow soap\non the windowsill.";
        if (w == 26 && (world.year_flags & KIT_CALLS)) {
            b->line.speaker = SP_MIRI;
            line = "I knew Kit's voice\nin my sleep. Old\nbaths, she said.";
        }
        if (w == 27) { b->line.speaker = SP_JUNE; line = "Should we let the\nstreet hear us\nwhile we practise?"; }
        if (w == 29) line = world.year_flags & MUG_AT_HOME ? "How's the cutting\nin your chipped\nmug, Ren?" : "Took two hands to\nempty the coins\nfrom that old mug.";
        if (w == 33) line = world.year_flags & OPEN_WINDOW ? "The man with the\nshopping bought\nthe first ticket." : "May sings first.\nWe all heard her\ntake that breath.";
        if (w == 35 && (world.people_flags & OWN_TAG)) {
            b->line.speaker = SP_IVO;
            line = "Didn't have to ask\nhow to spell it\nthis time, Ren.";
        }
        if (w == 18 && (world.people_flags & PEA_VISIT)) {
            b->line.speaker = SP_KIT;
            line = "Those peas we ate?\nTheir seeds came\nup this morning.";
        }
        if (w == 32 && (world.people_flags & RIDE_VISIT)) line = "You sat up front.\nRemember? I still\ndo the old route.";
        if (w == 37 && (world.people_flags & BAND_VISIT)) line = "Hear your chair?\nJust after the\nlast chord.";
        else if (w == 37 && (world.year_flags & BELL_AT_DOOR)) line = "That's her shop\nbell on the first\ntrack. Hear it?";
    }
    strcpy(text, line);
    b->line.text = text;
    return 1;
}

typedef struct { const char *task, *done, *home; } Season;
static const Season seasons[] = {
    {"Oil the door", "Once back and\nforth. The hinge\ngoes quiet.", "Your coat hangs\nwith the lining\nfacing the room."},
    {"Water the mint", "The pot drinks\nfaster than you\ncan tip the tin.", "Both windows open.\nSomeone downstairs\nis shelling peas."},
    {"Brush the steps", "A little fan of\nseed wings gathers\nunder the brush.", "Out on the sill a\nseed head taps the\npane, on and off."},
    {"Dry the rail", "The cloth smells\nof iron. A dry\nstripe to hold.", "The pane is cold.\nYour palm leaves\na clear patch."}
};
void year_maintenance(uint8_t shift, char *text) BANKED {
    strcpy(text, seasons[calendar_season(shift - YEAR_FIRST_SHIFT)].task);
}
uint8_t year_night(uint8_t shift, uint8_t part, Message *out, char *text) BANKED {
    uint8_t week = shift - YEAR_FIRST_SHIFT;
    const Season *s = &seasons[calendar_season(week)];
    const char *line = s->home;
    if (part == CAM_NIGHT_MAINTENANCE) line = s->done;
    else if (part == CAM_NIGHT_CLOSING) {
        line = weeks[week].closing;
        if (week == 32 && (world.year_flags & TAPPED_GLASS))
            line = "Kit holds up three\nfingers. Miri puts\nthe kettle on.";
        else if (week == 36 && (world.year_flags & TAPPED_GLASS))
            line = "Sal hears two taps\nand turns. Kit has\na seat for Min.";
    }
    if (part == CAM_NIGHT_HOME && world.item[ITEM_LEAKY_MUG].place == LOC_HOME)
        line = calendar_season(shift - YEAR_FIRST_SHIFT) < 3 ? "A green root shows\nthrough the chip\nin Kit's old mug." : "You turn the mug.\nThe little plant\nleans to the pane.";
    if (part == CAM_NIGHT_HOME && shift == SHIFT_COUNT - 1) line = "There's a ticket\nin your coat. You\nlet it stay there.";
    strcpy(text, line); out->speaker = SP_NONE; out->text = text;
    return 1;
}
void year_ending(Message *out, char *text) BANKED {
    strcpy(text, world.year_flags & IVO_ON_DESK ?
        "From upstairs you\nhear Ivo call for\nthe next in line." :
        "Two chairs by the\nrail. His pen runs\nout. You pass one.");
    out->speaker = SP_NONE; out->text = text;
}
