#pragma bank 18

#include "tea_map.h"
#include "world.h"
#include <string.h>

typedef struct {
    const char *label, *reply;
    uint8_t flags;
} Answer;

typedef struct {
    const char *title;
    const Answer *answers;
    uint8_t count, speaker;
} TeaMenu;

#define MENU(title, answers, speaker) {title, answers, sizeof(answers) / sizeof(*answers), speaker}

static const Answer draw[] = {
    {"By the fish sign", "I'll draw the fish\non its bicycle.\nKit painted that.", MAP_FISH},
    {"Use Anchor Lane", "Big A for Anchor.\nThe real A leans\nagainst the wall.", MAP_LANE},
    {"Let Ella draw it", "I'll draw Kit's\nfreckles. She has\nexactly nineteen.", 0}
};
static const Answer copy[] = {
    {"Pin it at work", "Low on the board.\nKit's little boy\ncan see it there.", MAP_BOARD},
    {"Keep it folded", "For your pocket,\nthen. Mind the ink\nunder your thumb.", MAP_POCKET}
};
static const Answer board[] = {
    {"Add the bus bay", "One square in pen.\nEven if I'm late\nthe bay stays put.", MAP_BUS},
    {"Keep it simple", "I'll go on foot.\nOne cup fits in\neach hand.", 0}
};
static const Answer pocket[] = {
    {"Two sugars", "Two little cubes.\nI've drawn them\non your copy.", MAP_TEA_ORDER | MAP_SUGAR},
    {"Strong and plain", "A solid black cup.\nKit will know what\nthat means.", MAP_TEA_ORDER}
};
static const TeaMenu menus[] = {
    MENU("Kit's tea hatch", draw, SP_ELLA),
    MENU("The spare map", copy, SP_ELLA),
    MENU("Miri / bus bay", board, SP_MIRI),
    MENU("Ella / your mug", pocket, SP_ELLA)
};

void tea_map_beat(uint8_t scene, Beat *out, char *text, uint8_t *script) BANKED {
    uint8_t flags = world.story_flags;
    const char *line;
    out->kind = BEAT_TALK;
    out->line.speaker = SP_ELLA;
    *script = CAM_NONE;
    switch (scene) {
        case CAM_MAP_DRAW:
            line = "My sister Kit\nsells tea at five.\nHelp draw her map?";
            *script = CAM_MAP_DRAW;
            break;
        case CAM_MAP_COPY:
            if (flags & (MAP_FISH | MAP_LANE)) {
                line = flags & MAP_FISH ? "My fish looks like\na slice of ham.\nWant a spare map?" :
                    "I fit Anchor Lane\nunder my thumb.\nWant a spare map?";
                *script = CAM_MAP_COPY;
            } else line = "Kit ran out of tea\nbefore she ran out\nof hot water.";
            break;
        case CAM_MAP_BOARD:
            if (flags & MAP_BOARD) {
                out->line.speaker = SP_MIRI;
                line = "Your map got me\nthere. Can I mark\nour bus bay on it?";
                *script = CAM_MAP_BOARD;
            } else if (flags & MAP_POCKET) {
                line = "Kit saves a mug\nfor the mapmaker.\nHow's your tea?";
                *script = CAM_MAP_POCKET;
            } else line = "I helped Kit wash\nthe mugs. No two\nof them match.";
            break;
        default:
            if (flags & MAP_BOARD) {
                out->line.speaker = SP_MIRI;
                line = flags & MAP_BUS ? "Driver bought six\nteas. One for you.\nIt's still hot." :
                    "Made it on foot.\nOne tea for me.\nOne for you, Ren.";
            } else if (flags & MAP_TEA_ORDER)
                line = flags & MAP_SUGAR ? "Two sugars, Ren.\nKit said to watch\nout for the chip." :
                    "Strong and plain.\nSee the spoon? It\nalmost stands up.";
            else line = "Kit painted a cup\non the shutter.\nIt's her best mug.";
            break;
    }
    if (*script) out->kind = BEAT_CAMPAIGN_ASK;
    strcpy(text, line);
    out->line.text = text;
}

uint8_t tea_map_title(uint8_t script, char *title) BANKED {
    if (script < CAM_MAP_DRAW || script > CAM_MAP_POCKET) return 0;
    strcpy(title, menus[script - CAM_MAP_DRAW].title);
    return 1;
}

uint8_t tea_map_option(uint8_t script, uint8_t index, CampaignOption *out) BANKED {
    const TeaMenu *menu;
    const Answer *answer;
    if (script < CAM_MAP_DRAW || script > CAM_MAP_POCKET) return 0;
    menu = &menus[script - CAM_MAP_DRAW];
    if (index >= menu->count) return 0;
    answer = &menu->answers[index];
    strcpy(out->label, answer->label);
    strcpy(out->text, answer->reply);
    out->action = CAM_ADVANCE;
    out->speaker = menu->speaker;
    out->need_flags = out->block_flags = 0;
    out->set_flags = answer->flags;
    return 1;
}

void tea_map_home(Message *out, char *text) BANKED {
    strcpy(text, world.story_flags & MAP_POCKET ? "The map slips out\non the mat. Blue\nink on your thumb." :
        "A drawing pin left\na small white moon\non your thumb.");
    out->speaker = SP_NONE;
    out->text = text;
}
