#pragma bank 39
#include "year.h"
#include "visitors.h"
#include "expressions.h"
#include "world.h"
#include "render.h"
#include "ren_life.h"
#include "ledger.h"
#include "campaign_runtime.h"
#include <string.h>

uint8_t year_invite(void) BANKED {
    switch (world.shift - YEAR_FIRST_SHIFT) {
        case 10: return world.people_flags & PEA_SEEN ? CAM_NONE : YEAR_PEA_SUPPER;
        case 15: return world.people_flags & RIDE_SEEN ? CAM_NONE : YEAR_BUS_RIDE;
        case 33: return world.people_flags & BAND_SEEN ? CAM_NONE : YEAR_LATE_FEES;
    }
    return CAM_NONE;
}

void year_visit(uint8_t invite, uint8_t accept, Message *out, char *text) BANKED {
    static const char *const visits[] = {
        "On the roof Kit\nsplits a pea pod\nwith her thumb.",
        "Kit dips the bus\nfor a fox. A whole\nrow leans forward.",
        "June misses a bar.\nHer shoe counts\neverybody back in."
    };
    static const char *const home[] = {
        "Kit leaves a pod\nin the letter box.\nFive peas inside.",
        "The bus passes.\nOne quick toot\nunder the window.",
        "Up the drainpipe\ncomes the low part\nall on its own."
    };
    uint8_t index = invite - YEAR_PEA_SUPPER;
    uint8_t seen = PEA_SEEN << (index * 2);
    world.people_flags |= seen;
    if (accept) world.people_flags |= seen << 1;
    out->speaker = SP_NONE; out->text = text;
    strcpy(text, accept ? visits[index] : home[index]);
}

uint8_t year_notice_mark(uint8_t id, uint8_t view) BANKED {
    if (id < ITEM_RED_SCORE || id >= ITEM_COUNT || view != item_info[id].first_view + 1 ||
        (world.item[id].state & 1)) return 0;
    world.item[id].state |= 1;
    return 1;
}

void year_object_custody(uint8_t id, uint8_t who) BANKED {
    Object *item = &world.item[id];
    uint8_t ticket = item->ticket;
    item->depositor = who;
    if (id == ITEM_REN_COAT) item->stated_owner = SP_REN;
    else if (id == ITEM_SAL_COAT) item->stated_owner = SP_SAL;
    else if (id == ITEM_MIN_COAT) item->stated_owner = SP_MIN;
    else if (ticket == 64 && id == ITEM_BUTTON_TIN) item->stated_owner = SP_MIRI;
    else item->stated_owner = id == ITEM_ROSE || id == ITEM_HOLDALL || ticket == 26 ? SP_NONE : who;
    if ((world.shift == YEAR_FIRST_SHIFT && id == ITEM_KIT_MUG) ||
        (world.shift == YEAR_FIRST_SHIFT + 11 && id == ITEM_BOOTS))
        ledger_hold(id, dates[world.shift] + 7);
}

const Message *flat_observation(uint8_t plant) BANKED {
    static char page[CAMPAIGN_PAGE_CAP];
    static Message line;
    static const char *const tea[] = {
        "Light gets through\nyour wrist as you\nraise the cup.",
        "You leave the lid\noff. Steam brings\nthe room outside.",
        "A little skin of\nmilk sticks to the\nside of the spoon.",
        "You fill the cup\ntwice. First for\nyour hands."
    };
    static const char *const leaves[] = {
        "An open green fist\nabove the rim. It\nwas bare Friday.",
        "The sill smells\nlike a cut stem.\nOne leaf is warm.",
        "A curled edge. The\nstem leans toward\nthe evening light.",
        "One green point\nleft at the base.\nYou turn the pot."
    };
    uint8_t w = world.shift - YEAR_FIRST_SHIFT;
    uint8_t season = calendar_season(w);
    line.speaker = SP_NONE;
    line.text = page;
    if (!plant && ren_post_kettle(page)) return &line;
    if (world.shift < YEAR_FIRST_SHIFT) return plant ? &msg_home_plant : &msg_home_kettle;
    if (plant && world.item[ITEM_LEAKY_MUG].place == LOC_HOME)
        strcpy(page, "One drop seeps out\nof Kit's mug. You\nturn the saucer.");
    else if (plant && (world.year_flags & MUG_AT_HOME))
        strcpy(page, "A spare saucer.\nJust right for\nKit's chipped mug.");
    else if (!plant && w == 36)
        strcpy(page, world.year_flags & TAPPED_GLASS ?
            "Two taps below.\nYour hand is on\nthe third cup." :
            "You prop the door\nwith your shoe. A\nbus hisses level.");
    else strcpy(page, plant ? leaves[season] : tea[season]);
    return &line;
}
