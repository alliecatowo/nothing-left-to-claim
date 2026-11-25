#pragma bank 17

#include "matinee.h"
#include "world.h"
#include "ledger.h"
#include <string.h>

typedef struct {
    Beat beat;
    uint8_t script;
} Entry;
#define LINE(who, words) {{BEAT_TALK, 0, 0, {0}, {who, words}}, CAM_NONE}
#define PAIR(kind, slip, a, b, who, words) {{kind, slip, 2, {a,b}, {who, words}}, CAM_NONE}
#define CHOICE(who, id, words) {{BEAT_CAMPAIGN_ASK, 0, 0, {0}, {who, words}}, id}
#define SOUND(who, words) {{BEAT_MATINEE_SOUND, 0, 0, {0}, {who, words}}, CAM_NONE}
#define COUNT(array) (sizeof(array) / sizeof((array)[0]))

static const Entry rehearsal[] = {
    LINE(SP_CLEANER, "Matinee at six.\nFor the ones who\nwork till five."),
    PAIR(BEAT_INTAKE, 72, ITEM_PUNCH, ITEM_MAP, SP_MIRI,
        "My last run's in.\nI left my bus\nwith the big kids."),
    CHOICE(SP_ELLA, MAT_POSTER, "No one sees the\nlittle door. What\ngoes on the sign?"),
    PAIR(BEAT_INTAKE, 73, ITEM_TOOL_CASE, ITEM_GLOVES, SP_ELECTRICIAN,
        "Mind the gloves.\nThe left one has\na thumb of glue."),
    LINE(SP_TOURIST, "It's warm enough\nto leave my coat\nat home today."),
    PAIR(BEAT_RETURN, 72, ITEM_PUNCH, ITEM_MAP, SP_MIRI,
        "I'll mark the stop\non every driver's\nfolding map."),
    LINE(SP_REGULAR, "Sold zero bells.\nThe one on my\ndoor works fine."),
    PAIR(BEAT_RETURN, 73, ITEM_TOOL_CASE, ITEM_GLOVES, SP_ELECTRICIAN,
        "If the glue's dry\nI have a terrible\nfinger puppet."),
    LINE(SP_CLEANER, "First name on the\nguest list is the\nwoman on bins.")
};
static const Entry soundcheck[] = {
    LINE(SP_ELLA, "Someone followed\nthe sign clear in\nfrom the baths."),
    PAIR(BEAT_INTAKE, 74, ITEM_CAMERA, ITEM_BINOCULARS, SP_TOURIST,
        "One for the stage.\nOne for my sister\nat the very back."),
    PAIR(BEAT_INTAKE, 75, ITEM_BIKE_HELMET, ITEM_KNIT_SCARF, SP_LEON,
        "Pedalled downhill\nsinging. A fly\nended the chorus."),
    SOUND(SP_LEON, "Three sounds to\ncall the room in.\nYour turn, Ren."),
    LINE(SP_REGULAR, "I heard it out by\nthe shop. I'll\nstop for that."),
    CHOICE(SP_FLOWER_BOY, MAT_CHAIR, "I've one bench.\nBy the band or\ndown by the door?"),
    PAIR(BEAT_RETURN, 74, ITEM_CAMERA, ITEM_BINOCULARS, SP_TOURIST,
        "My sister pulled\na face. I got it\nwith both eyes."),
    PAIR(BEAT_RETURN, 75, ITEM_BIKE_HELMET, ITEM_KNIT_SCARF, SP_LEON,
        "The hill home is\nup. I'll save\nmy breath."),
    LINE(SP_CLEANER, "Three cups left\non the bench. All\nall right way up.")
};
static const Entry doors[] = {
    LINE(SP_MIRI, "Whole night crew\nhere. I can tell\nby the trainers."),
    PAIR(BEAT_INTAKE, 76, ITEM_BOOK, ITEM_BROOCH, SP_REGULAR,
        "The book's a prop.\nI know the words.\nMostly."),
    PAIR(BEAT_INTAKE, 77, ITEM_ELLA_COAT, ITEM_EARRINGS, SP_ELLA,
        "Bit much to dance\nin. Can you keep\nthe drops safe?"),
    LINE(SP_FLOWER_BOY, "Someone saved you\na seat. I put\nmy hat on it."),
    SOUND(SP_LEON, "They've learned\nyour three sounds.\nGive us the call."),
    LINE(SP_MIRI, "The whole back row\ncame in together.\nEven the driver."),
    CHOICE(SP_CLEANER, MAT_ENCORE, "I can take a slip\nfor ten minutes.\nWant the floor?"),
    PAIR(BEAT_RETURN, 76, ITEM_BOOK, ITEM_BROOCH, SP_REGULAR,
        "Missed one word.\nThe man on bins\nknew it for me."),
    PAIR(BEAT_RETURN, 77, ITEM_ELLA_COAT, ITEM_EARRINGS, SP_ELLA,
        "Look at us. Out\nin the street in\nthe wedding bits."),
    LINE(SP_ELECTRICIAN, "Breakfast? I know\na place that'll\nput two eggs on.")
};

static const Entry *const programs[] = {rehearsal, soundcheck, doors};
static const uint8_t lengths[] = {COUNT(rehearsal), COUNT(soundcheck), COUNT(doors)};

uint8_t matinee_count(uint8_t day) BANKED {
    return day < COUNT(programs) ? lengths[day] : 0;
}

uint8_t matinee_beat(uint8_t day, uint8_t index, Beat *out, char *text, uint8_t *script) BANKED {
    const Entry *entry;
    const char *line;
    if (day >= COUNT(programs) || index >= lengths[day]) return 0;
    entry = programs[day] + index;
    *out = entry->beat;
    *script = entry->script;
    line = out->line.text;
    if (!day && out->line.speaker == SP_TOURIST) {
        const Object *coat = &world.item[ITEM_LONG_COAT];
        if (is_rack(coat->place) && coat->ticket == 41 && coat->receipt &&
            coat->depositor == SP_TOURIST && receipts[coat->receipt - 1].original_ticket == 41) {
            out->kind = BEAT_RETURN;
            out->group = 41;
            out->count = 1;
            out->items[0] = ITEM_LONG_COAT;
            line = "Found the stub!\nForty-one. It was\nin my other coat.";
        } else if (coat->place >= LOC_HOME && coat->place < LOC_NESTED) {
            out->kind = BEAT_CAMPAIGN_CLAIM;
            out->group = 41;
            out->items[0] = ITEM_LONG_COAT;
            out->count = 1;
            *script = CAM_COAT_CLAIM;
        } else if (coat->place == LOC_DONATED)
            line = "My new coat has\nshallow pockets.\nI find everything.";
        else if (is_rack(coat->place))
            line = "I'll find the stub\nwith both numbers.\nLeave it for now.";
    } else if (day == 1 && index == 0)
        line = world.matinee_flags & MAT_ARROW ? "Your chalk arrow\ngot wet. Someone\nredrew it bigger." :
            "Someone read our\nposter aloud. The\nbird got a laugh.";
    else if (day == 2 && out->line.speaker == SP_FLOWER_BOY)
        line = world.matinee_flags & MAT_BENCH ? "Your bench is by\nthe door. The bus\ncrew took a turn." :
            "Your bench is up\nfront. You feel\nthe kick in it.";
    else if (day == 2 && index == 5 && (world.matinee_flags & MAT_NEW_CALL))
        line = "You changed it!\nWe came in late.\nWe got there.";
    strcpy(text, line);
    out->line.text = text;
    return 1;
}

typedef struct {
    const char *title, *choices[2], *replies[2];
    uint8_t speaker, flag;
} Decision;

static const Decision decisions[] = {
    {"Sign for the door", {"Draw a pigeon", "Chalk an arrow"},
     {"Give it my scarf.\nPeople know that\nbird from behind.", "Make it a fat one.\nI can lend you\nmy entire thumb."}, SP_ELLA, MAT_ARROW},
    {"The spare bench", {"Beside the band", "Beside the door"},
     {"My mum sits there.\nSays the bass is\ngood for her knee.", "Good for people\nwho want to try\none song first."}, SP_FLOWER_BOY, MAT_BENCH},
    {"One last song", {"Stay at the desk", "Take the floor"},
     {"Then budge up.\nThere's room for\ntwo behind here.", "Leave me the pen.\nGo on. She's doing\nthe little step."}, SP_CLEANER, MAT_DANCE}
};

uint8_t matinee_title(uint8_t script, char *title) BANKED {
    if (script < MAT_POSTER || script > MAT_ENCORE) return 0;
    strcpy(title, decisions[script - MAT_FIRST_SCRIPT].title);
    return 1;
}

uint8_t matinee_option(uint8_t script, uint8_t index, CampaignOption *out) BANKED {
    const Decision *d;
    if (script < MAT_POSTER || script > MAT_ENCORE || index > 1) return 0;
    d = decisions + (script - MAT_FIRST_SCRIPT);
    strcpy(out->label, d->choices[index]);
    strcpy(out->text, d->replies[index]);
    out->speaker = d->speaker;
    out->action = CAM_ADVANCE;
    out->need_flags = out->block_flags = 0;
    out->set_flags = index ? d->flag : 0;
    return 1;
}

static const char *const closing_tasks[] = {"Hang the poster", "Stack the cups", "Take down the sign"};
static const char *const night_pages[][3] = {
    {"You put the sign\nat the height of\nsomeone walking.", "Clean hooks. A new\nposter flaps when\nthe door shuts.", "On your walk home\nthe shop clocks\nall say OPEN."},
    {"One cup has a\nlipstick print. It\nwashes right off.", "Your three sounds\ncome back through\nthe empty room.", "Three soft taps\nfrom the pipes.\nYou tap one back."},
    {"Tape peels away.\nA little chalk is\nunder your nail.", "A chair leg knocks\nupstairs. Someone\nsets it straight.", "Sun on the sill.\nTwo cups drying\nupside down."}
};

uint8_t matinee_maintenance(uint8_t day, char *title) BANKED {
    if (day >= COUNT(closing_tasks)) return 0;
    strcpy(title, closing_tasks[day]);
    return 1;
}

uint8_t matinee_night(uint8_t day, uint8_t part, Message *out, char *text) BANKED {
    if (day >= COUNT(night_pages) || part >= CAM_NIGHT_COUNT) return 0;
    strcpy(text, night_pages[day][part]);
    out->speaker = SP_NONE;
    out->text = text;
    return 1;
}
