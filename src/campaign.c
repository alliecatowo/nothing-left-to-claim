#pragma bank 16

#include "campaign.h"
#include "world.h"
#include "matinee.h"
#include "year.h"
#include "visitors.h"
#include "tea_map.h"
#include <string.h>

#define LENGTH(array) (sizeof(array) / sizeof((array)[0]))

typedef struct {
    Beat beat;
    uint8_t script;
} CampaignEntry;

#define TALK(speaker, text) {{BEAT_TALK, 0, 0, {0}, {speaker, text}}, CAM_NONE}
#define CALLBACK(script, speaker, text) {{BEAT_TALK, 0, 0, {0}, {speaker, text}}, script}
#define ONE(kind, ticket, item, speaker, text) {{kind, ticket, 1, {item}, {speaker, text}}, CAM_NONE}
#define PAIR(kind, ticket, first, second, speaker, text) \
    {{kind, ticket, 2, {first, second}, {speaker, text}}, CAM_NONE}
#define TRIO(kind, ticket, first, second, third, speaker, text) \
    {{kind, ticket, 3, {first, second, third}, {speaker, text}}, CAM_NONE}
#define QUARTET(kind, ticket, first, second, third, fourth, speaker, text) \
    {{kind, ticket, 4, {first, second, third, fourth}, {speaker, text}}, CAM_NONE}
#define SCENE(kind, script, ticket, item, speaker, text) \
    {{kind, ticket, 1, {item}, {speaker, text}}, script}
#define ASK(script, speaker, text) \
    {{BEAT_CAMPAIGN_ASK, 0, 0, {0}, {speaker, text}}, script}
#define MAP_SCENE(scene) {{BEAT_TALK, 0, 0, {0}, {SP_NONE, 0}}, scene}

static const CampaignEntry day_18[] = {
    TALK(SP_CLEANER, "New entry price.\nSame coat price.\nIt's on the glass."),
    ONE(BEAT_INTAKE, 41, ITEM_LONG_COAT, SP_TOURIST,
        "I'm only here\ntill the morning.\nJust this coat."),
    PAIR(BEAT_INTAKE, 42, ITEM_CONCERT_STUB, ITEM_GLOVES, SP_REGULAR,
         "Borrowed gloves.\nLoose ticket too.\nKeep both dry."),
    PAIR(BEAT_INTAKE, 43, ITEM_TIN, ITEM_MAP, SP_FLOWER_BOY,
         "Seeds in the tin.\nNew way to the\nroof on the map."),
    PAIR(BEAT_RETURN, 42, ITEM_CONCERT_STUB, ITEM_GLOVES, SP_REGULAR,
         "Could I have both?\nIt's cold enough\nto thaw my hands."),
    ASK(CAM_ROOF_ASK, SP_FLOWER_BOY, "The first big pot\nis free. I tried\ntwo kinds of mint."),
    PAIR(BEAT_RETURN, 43, ITEM_TIN, ITEM_MAP, SP_FLOWER_BOY,
         "The map as well.\nThe door marked\nROOF is the bins."),
    TALK(SP_STATIC, "A cab pulls away\nwith no lights.\nThen they come on.")
};

static const CampaignEntry day_22[] = {
    TALK(SP_KIT, "I run the hatch.\nTry the good mug.\nThat one leans."),
    SCENE(BEAT_CAMPAIGN_CLAIM, CAM_ROSE, 61, ITEM_ROSE, SP_ELLA,
          "I've got her stub.\nI'll take the rose\ncoat tonight."),
    PAIR(BEAT_INTAKE, 44, ITEM_BOOK, ITEM_BROOCH, SP_REGULAR,
         "Separate hooks?\nThe book's heavier\nthan it looks."),
    PAIR(BEAT_INTAKE, 45, ITEM_CAMERA, ITEM_BINOCULARS, SP_FLOWER_BOY,
         "He says it was a\nheron. A plastic\nbag has legs too."),
    PAIR(BEAT_RETURN, 44, ITEM_BOOK, ITEM_BROOCH, SP_REGULAR,
         "Both of those.\nI read the same\npage all the way."),
    PAIR(BEAT_RETURN, 45, ITEM_CAMERA, ITEM_BINOCULARS, SP_FLOWER_BOY,
         "They want a photo\nof us going up.\nFrom the bottom."),
    SCENE(BEAT_CAMPAIGN_PACK, CAM_UMBRELLA_RETURN, 0, ITEM_UMBRELLA, SP_ELECTRICIAN,
          "Still using my\numbrella? I can\nwait till morning."),
    TALK(SP_ATTENTION, "The new tube hums\na little lower\nthan the old one."),
    MAP_SCENE(CAM_MAP_DRAW)
};

static const CampaignEntry day_29[] = {
    TALK(SP_VAL, "Can I wait here?\nI start at five.\nBoots pinch less."),
    SCENE(BEAT_CAMPAIGN_REVIEW, CAM_COAT_REVIEW, 41, ITEM_LONG_COAT, SP_PROCEDURE,
          "The long coat's\ndue for review.\nNo one's asked."),
    PAIR(BEAT_INTAKE, 46, ITEM_BELL, ITEM_MAP, SP_CLEANER,
         "He lent this map.\nBell too, please.\nIt's for upstairs."),
    PAIR(BEAT_INTAKE, 47, ITEM_KNIT_SCARF, ITEM_BIKE_HELMET, SP_FLOWER_BOY,
         "The bike stand's\nmoved. Now the\nwheel's in a bush."),
    PAIR(BEAT_RETURN, 47, ITEM_KNIT_SCARF, ITEM_BIKE_HELMET, SP_FLOWER_BOY,
         "My wheel's fine.\nIt's a bush that\nlikes attention."),
    ASK(CAM_BUS_ASK, SP_ELECTRICIAN,
        "They moved the\nlast bus. Are you\ngetting home okay?"),
    PAIR(BEAT_RETURN, 46, ITEM_BELL, ITEM_MAP, SP_CLEANER,
         "Both, please.\nWe could put the\nbell in the bush.")
};

static const CampaignEntry day_36[] = {
    TALK(SP_JUNE, "If you hear a low\nnote coming up the\npipe, that's mine."),
    PAIR(BEAT_INTAKE, 48, ITEM_TIN, ITEM_GLOVES, SP_ELECTRICIAN,
         "Roof crew's tin.\nShe cut biscuits\nwith a socket set."),
    PAIR(BEAT_INTAKE, 49, ITEM_BOOK, ITEM_CONCERT_STUB, SP_REGULAR,
         "I made it one page\nfurther. I can\nhear the bass."),
    PAIR(BEAT_RETURN, 48, ITEM_TIN, ITEM_GLOVES, SP_ELECTRICIAN,
         "Next week I try\nthem with a spoon.\nShe's skeptical."),
    SCENE(BEAT_CAMPAIGN_GIFT, CAM_KEYS_GIFT, 0, ITEM_HEART_KEYS, SP_ELECTRICIAN,
          "Changed the lock.\nThese keys are\ndead. Want them?"),
    PAIR(BEAT_RETURN, 49, ITEM_BOOK, ITEM_CONCERT_STUB, SP_REGULAR,
         "I'll put the stub\nin the book.\nTwo pages apart."),
    TALK(SP_TENDERNESS, "The old sign was\ncut to fit this\nexact door."),
    MAP_SCENE(CAM_MAP_COPY)
};

static const CampaignEntry day_43[] = {
    TALK(SP_CLEANER, "They've fixed the\nvent. The room's\nactually warmer."),
    PAIR(BEAT_INTAKE, 50, ITEM_CAMERA, ITEM_BINOCULARS, SP_FLOWER_BOY,
         "A real heron.\nWe're documenting\na real heron."),
    PAIR(BEAT_INTAKE, 51, ITEM_BURGUNDY, ITEM_HOLDALL, SP_ELLA,
         "Both. Even the\nblue one's got\nthings this week."),
    ASK(CAM_RADIO_ASK, SP_REGULAR, "Hear that song?\nThey used to play\nit in full light."),
    PAIR(BEAT_RETURN, 50, ITEM_CAMERA, ITEM_BINOCULARS, SP_FLOWER_BOY,
         "It's left. The\nempty fence is\nalso in the photo."),
    PAIR(BEAT_RETURN, 51, ITEM_BURGUNDY, ITEM_HOLDALL, SP_ELLA,
         "You can hand me\nboth. I've got the\nstraps arranged."),
    TALK(SP_STATIC, "The vent stops.\nYour sleeve still\nmoves in the air."),
    ASK(CAM_MIRI_DEPOT, SP_MIRI, "I run late buses.\nWe moved to the\nold depot.")
};

static const CampaignEntry day_50[] = {
    TALK(SP_CLEANER, "Old price marks\ncome off with the\nedge of a coin."),
    PAIR(BEAT_INTAKE, 52, ITEM_BIKE_HELMET, ITEM_TOOL_CASE, SP_ELECTRICIAN,
         "His helmet. Mine\nhas paint in it.\nTool case too."),
    {{BEAT_INTAKE, 53, 2, {ITEM_BELL, ITEM_BROOCH},
      {SP_REGULAR, "Borrowed the bell.\nMy pin's loose.\nSet them together?"}}, CAM_BELL_PAIR},
    TALK(SP_ELLA, "I'm getting hot\nchips. The new\nplace wraps them."),
    {{BEAT_RETURN, 53, 2, {ITEM_BELL, ITEM_BROOCH},
      {SP_REGULAR, "I'll take both.\nThe bell's for the\nnew shop counter."}}, CAM_BELL_PAIR},
    PAIR(BEAT_RETURN, 52, ITEM_BIKE_HELMET, ITEM_TOOL_CASE, SP_ELECTRICIAN,
         "My hands stopped\nvibrating. That's\na good first song."),
    TALK(SP_ATTENTION, "There are two sets\nof screw holes in\nthe price board."),
    ASK(CAM_ROOF_INVITE, SP_FLOWER_BOY, "We're on the roof\nafter close. I can\nsave you a pot."),
    TRIO(BEAT_INTAKE, 64, ITEM_TAPE, ITEM_BUTTON_TIN, ITEM_THIMBLE, SP_LEON,
        "Miri's button tin.\nI borrowed it.\nMy tape, thimble."),
    ASK(CAM_LEON_REPAIR, SP_LEON, "I do repairs\nunder the arcade.\nHow's your cuff?"),
    TRIO(BEAT_RETURN, 64, ITEM_TAPE, ITEM_BUTTON_TIN, ITEM_THIMBLE, SP_LEON,
        "That's her tin.\nKeep the lid flat.\nThey're all sizes."),
    SCENE(BEAT_CAMPAIGN_ASK, CAM_TAPE_LOAN, 64, ITEM_TAPE, SP_LEON,
          "This is my late\nside. Want to\ntake it home?")
};

static const CampaignEntry day_57[] = {
    TALK(SP_MIN, "Sal's on the bus.\nYou can tell his\ncoat by the loop."),
    PAIR(BEAT_INTAKE, 54, ITEM_MAP, ITEM_NET_TOTE, SP_FLOWER_BOY,
         "Could you hang it\noff the floor?\nBasil can leak."),
    PAIR(BEAT_INTAKE, 55, ITEM_CAMERA, ITEM_EARRINGS, SP_REGULAR,
         "Borrowed camera.\nMind the earrings.\nThe case is split."),
    QUARTET(BEAT_INTAKE, 62, ITEM_ELECTRIC_COAT, ITEM_GLOVES, ITEM_TIN, ITEM_BELL,
            SP_ELECTRICIAN, "Coat and gloves.\nTin and bell too.\nWe're doing a set."),
    QUARTET(BEAT_INTAKE, 63, ITEM_BURGUNDY, ITEM_HOLDALL, ITEM_ELLA_COAT, ITEM_BROOCH,
            SP_ELLA, "Both bags. Coat.\nAnd the gull pin.\nIt's a long queue."),
    TALK(SP_ATTENTION, "People are waiting\nall the way to the\ntop of the stairs."),
    PAIR(BEAT_RETURN, 54, ITEM_MAP, ITEM_NET_TOTE, SP_FLOWER_BOY,
         "Half for the shop.\nHalf in pots.\nA decent year."),
    PAIR(BEAT_RETURN, 55, ITEM_CAMERA, ITEM_EARRINGS, SP_REGULAR,
         "Those two, thanks.\nI need the light\nby the door."),
    QUARTET(BEAT_RETURN, 63, ITEM_BURGUNDY, ITEM_HOLDALL, ITEM_ELLA_COAT, ITEM_BROOCH,
            SP_ELLA, "All four, please.\nThe gull can go\nin a palm."),
    QUARTET(BEAT_RETURN, 62, ITEM_ELECTRIC_COAT, ITEM_GLOVES, ITEM_TIN, ITEM_BELL,
            SP_ELECTRICIAN, "That's four. Good.\nI counted the\nbiscuits twice."),
    TALK(SP_PROCEDURE, "One loose catch.\nKeep the small\nitems together."),
    PAIR(BEAT_INTAKE, 65, ITEM_PUNCH, ITEM_THERMOS, SP_MIRI,
         "Punch on the hook.\nKeep the thermos\nupright, please."),
    ONE(BEAT_RETURN, 65, ITEM_PUNCH, SP_MIRI, "I'll take the\npunch first. Need\nit for the depot."),
    SCENE(BEAT_CAMPAIGN_ASK, CAM_MIRI_HOLD, 65, ITEM_THERMOS, SP_MIRI,
          "Could this stay\nuntil next Friday?\nI've got a mug."),
    MAP_SCENE(CAM_MAP_BOARD)
};

static const CampaignEntry day_64[] = {
    TALK(SP_CLEANER, "The side door\ncloses on its own\nnow. Mind the mat."),
    PAIR(BEAT_INTAKE, 56, ITEM_GLOVES, ITEM_TIN, SP_ELECTRICIAN,
         "Holes at the cuff.\nI've got better\nones for work."),
    PAIR(BEAT_INTAKE, 57, ITEM_BOOK, ITEM_NET_TOTE, SP_REGULAR,
         "His net bag again.\nBiscuits in it.\nHave one."),
    TALK(SP_ELLA, "They sold the good\nchips place. Same\nfryer. Less queue."),
    PAIR(BEAT_RETURN, 56, ITEM_GLOVES, ITEM_TIN, SP_ELECTRICIAN,
         "Two, please. The\nbus goes right\nto our street now."),
    PAIR(BEAT_RETURN, 57, ITEM_BOOK, ITEM_NET_TOTE, SP_REGULAR,
         "The bag's lighter.\nGood, isn't it?\nI'll bring more."),
    CALLBACK(CAM_BUS_ECHO, SP_ELECTRICIAN, "They lit your stop\nby Pier Two. I\nchecked myself."),
    ASK(CAM_PIER_INVITE, SP_ELECTRICIAN, "Dog walk at dawn.\nPier Two. Want to\nmeet us there?"),
    SCENE(BEAT_CAMPAIGN_CLAIM, CAM_MIRI_CLAIM, 65, ITEM_THERMOS, SP_MIRI,
          "My thermos. Here's\nthe slip from last\nFriday. Number 65."),
    ASK(CAM_MIRI_RIDE, SP_MIRI, "A late bus runs\nafter cleaning.\nYou want the bay?"),
    SCENE(BEAT_CAMPAIGN_PACK, CAM_TAPE_RETURN, 0, ITEM_TAPE, SP_LEON,
          "Any chance I can\nget the tape back\nby morning?")
};

static const CampaignEntry day_71[] = {
    TALK(SP_CLEANER, "There are new keys\nfor the side door.\nYours still works."),
    PAIR(BEAT_INTAKE, 58, ITEM_FLOWER_COAT, ITEM_BELL, SP_FLOWER_BOY,
         "Garden opens at\nsix. I borrowed\nthe bell back."),
    PAIR(BEAT_INTAKE, 59, ITEM_ELLA_COAT, ITEM_BURGUNDY, SP_ELLA,
         "Back in a minute.\nNo need to move\nthe other hooks."),
    SCENE(BEAT_CAMPAIGN_CLAIM, CAM_COAT_CLAIM, 41, ITEM_LONG_COAT, SP_TOURIST,
          "The slip went in\nthe wash. Blue\ncoat, deep pocket."),
    PAIR(BEAT_RETURN, 59, ITEM_ELLA_COAT, ITEM_BURGUNDY, SP_ELLA,
         "Both of mine.\nThanks. I've got\ntime for the bus."),
    PAIR(BEAT_RETURN, 58, ITEM_FLOWER_COAT, ITEM_BELL, SP_FLOWER_BOY,
         "The bell may work\nbetter up there.\nIt's less crowded."),
    SCENE(BEAT_CAMPAIGN_PACK, CAM_KEYS_CLAIM, 0, ITEM_HEART_KEYS, SP_ELECTRICIAN,
          "That heart ring.\nCould I have it\nback if it's free?"),
    CALLBACK(CAM_RADIO_ECHO, SP_ATTENTION, "Low Water. You\ncan hear the bass\nbefore the door."),
    PAIR(BEAT_INTAKE, 66, ITEM_TAPE, ITEM_THIMBLE, SP_LEON,
         "Miri has her tin.\nThese two are\nmine. Empty tray?"),
    PAIR(BEAT_RETURN, 66, ITEM_TAPE, ITEM_THIMBLE, SP_LEON,
         "Both, please. I\nwork faster if\nthe tape's on."),
    SCENE(BEAT_CAMPAIGN_PACK, CAM_TAPE_RETURN, 0, ITEM_TAPE, SP_LEON,
          "I'll need that\nlast side again.\nTomorrow early?"),
    MAP_SCENE(CAM_MAP_TEA)
};

typedef struct {
    const CampaignEntry *entries;
    uint8_t count;
} CampaignSchedule;

#define DAY(date) {day_##date, LENGTH(day_##date)}
static const CampaignSchedule schedules[MAIN_CAMPAIGN_DAYS] = {
    DAY(18), DAY(22), DAY(29), DAY(36), DAY(43), DAY(50), DAY(57), DAY(64), DAY(71)
};

typedef struct {
    const char *label;
    Message reply;
    uint8_t action, need_flags, block_flags, set_flags;
} Option;

typedef struct {
    const char *title;
    const Option *options;
    uint8_t count;
} CampaignMenu;

static const Option roof_options[] = {
    { "Leave them growing", { SP_FLOWER_BOY, "Good. They're new.\nCome spring I'll\nhave too much." }, CAM_ADVANCE, 0, 0, 0 },
    { "Can I take a leaf?", { SP_FLOWER_BOY, "Take two. A leaf\nfor your tea and\none for the walk." }, CAM_ADVANCE, 0, 0, CAM_FLAG_ROOF }
};

static const Option coat_review_options[] = {
    { "Keep it at work", { SP_PROCEDURE, "Keep the hook.\nThe original\nticket stays open." }, CAM_ADVANCE, 0, 0, 0 },
    { "Dispatch donation", { SP_PROCEDURE, "The coat goes in\nthe crate. Out\nat closing." }, CAM_DONATE, 0, 0, 0 },
    { "Record staff claim", { SP_PROCEDURE, "The release is\nentered. You fold\nthe coat to carry." }, CAM_TAKE_RELEASE, 0, 0, 0 }
};

static const Option coat_claim_options[] = {
    { "I'll bring it.", { SP_TOURIST, "Before the bus\nwould be good. Six\nby the side door?" }, CAM_PROMISE, 0, 0, 0 },
    { "I can't return it.", { SP_TOURIST, "Oh. Right. I'll\nsee what's open\nnear the station." }, CAM_ADVANCE, 0, 0, 0 }
};

static const Option coat_verify_options[] = {
    { "Ask for a detail", { SP_TOURIST, "Bottom button's\nmissing. There's\na pale lining." }, CAM_VERIFY_DETAIL, 0, 0, 0 },
    { "Read the ledger", { SP_PROCEDURE, "Day 18. Slip 41.\nThe coat matches\nthe old entry." }, CAM_VERIFY_LEDGER, 0, 0, 0 },
    { "Hold for review", { SP_TOURIST, "All right. I'll\nbring the button\nwhen you're open." }, CAM_DEFER_CLAIM, 0, 0, 0 }
};

static const Option bus_options[] = {
    { "I'll be all right.", { SP_ELECTRICIAN, "Good. There are\ncovered steps\nif it's wet." }, CAM_ADVANCE, 0, 0, 0 },
    { "Where's the stop?", { SP_ELECTRICIAN, "Under the ramp.\nPier Two. Look for\nthe big puddle." }, CAM_ADVANCE, 0, 0, CAM_FLAG_BUS }
};

static const Option keys_gift_options[] = {
    { "Leave them", { SP_ELECTRICIAN, "I'll put the ring\non the dog's lead.\nSee if he minds." }, CAM_ADVANCE, 0, 0, 0 },
    { "Accept gift", { SP_ELECTRICIAN, "Neither key turns\nanything now.\nThe ring is yours." }, CAM_TAKE_GIFT, 0, 0, 0 }
};

static const Option song_options[] = {
    { "Let it finish", { SP_REGULAR, "Yes. I like this\nbit. No one can\nquite sing it." }, CAM_ADVANCE, 0, 0, 0 },
    { "Which song is it?", { SP_REGULAR, "Low Water. It had\na longer name.\nNobody used it." }, CAM_ADVANCE, 0, 0, CAM_FLAG_RADIO },
    { "Can the roof hear?", { SP_REGULAR, "If the vent's up.\nThe mint gets a\nsteady backbeat." }, CAM_ADVANCE, CAM_FLAG_ROOF, 0, 0 }
};

static const Option umbrella_options[] = {
    { "I'll bring it.", { SP_ELECTRICIAN, "By the side door.\nI'll show you\nwhere it catches." }, CAM_PROMISE, 0, 0, 0 },
    { "A bit longer?", { SP_ELECTRICIAN, "All right. I've\nstill got a dry\nwalk to the bus." }, CAM_ADVANCE, 0, 0, 0 }
};

static const Option keys_claim_options[] = {
    { "I'll bring them.", { SP_ELECTRICIAN, "Only if it suits\nyou. Side door\nin the morning." }, CAM_PROMISE, 0, 0, 0 },
    { "Keep the gift", { SP_ELECTRICIAN, "Of course. I did\ngive them to you.\nShe'll understand." }, CAM_ADVANCE, 0, 0, 0 }
};

static const Option roof_invite_options[] = {
    { "Maybe another time", { SP_FLOWER_BOY, "Sure. I'll put\nthe small pot\nnext to mine." }, CAM_ADVANCE, 0, 0, 0 },
    { "I'll come up.", { SP_FLOWER_BOY, "Follow the blue\nrail. I'll leave\na light on." }, CAM_ADVANCE, 0, 0, CAM_FLAG_ROOF_INVITED }
};

static const Option pier_invite_options[] = {
    { "I'll head home.", { SP_ELECTRICIAN, "Sure. He's got his\nroute. Good night,\nRen." }, CAM_ADVANCE, 0, 0, 0 },
    { "I'll meet you.", { SP_ELECTRICIAN, "By the ramp. Six.\nHe's very keen on\nthe first bollard." }, CAM_ADVANCE, 0, 0, CAM_FLAG_PIER_INVITED }
};

static const Option miri_depot_options[] = {
    { "I'm set.", { SP_MIRI, "Good. There's a\nnew route board\nabove the stairs." }, CAM_ADVANCE, 0, 0, 0 },
    { "Where's the depot?", { SP_MIRI, "Old baths. Here,\nI'll mark it.\nAsk for a bag tag." }, CAM_ADVANCE, 0, 0, CAM_FLAG_DEPOT_KNOWN }
};

static const Option leon_repair_options[] = {
    { "It can wait.", { SP_LEON, "It'll keep. See\nwhere the rest\nof it holds?" }, CAM_ADVANCE, 0, 0, 0 },
    { "How do you fix it?", { SP_LEON, "Two short stitches\nacross the loose\nend. Don't pull." }, CAM_ADVANCE, 0, 0, 0 }
};

static const Option miri_hold_options[] = {
    { "Return it now", { SP_MIRI, "I'll take it then.\nThe mug is for\nsitting down." }, CAM_RETURN_CUSTODY, 0, 0, 0 },
    { "Hold until day 64", { SP_MIRI, "I'll tell the day\nstaff. I'll bring\nthe slip Friday." }, CAM_HOLD_CUSTODY, 0, 0, 0 }
};

static const Option miri_ride_options[] = {
    { "I'll walk.", { SP_MIRI, "The shops still\nhave their awnings\nout, at least." }, CAM_ADVANCE, 0, 0, 0 },
    { "Which bay?", { SP_MIRI, "Bay Two. Tell the\ndriver Miri sent\nyou. Bags can fit." }, CAM_ADVANCE, CAM_FLAG_DEPOT_KNOWN, 0, 0 },
    { "Where's the depot?", { SP_MIRI, "Here, a map.\nOld baths. Bay 2.\nAsk for a bag tag." }, CAM_ADVANCE, 0, CAM_FLAG_DEPOT_KNOWN, CAM_FLAG_DEPOT_KNOWN }
};

static const Option tape_loan_options[] = {
    { "Leave it with you", { SP_LEON, "Sure. It has one\nminute of empty\ntape at the end." }, CAM_ADVANCE, 0, 0, 0 },
    { "Borrow the tape", { SP_LEON, "Start at side B.\nBring it back\nnext Friday." }, CAM_TAKE_LOAN, 0, 0, 0 }
};

static const Option tape_return_options[] = {
    { "I'll bring it.", { SP_LEON, "Side door's fine.\nI'll have the\ntools with me." }, CAM_PROMISE, 0, 0, 0 },
    { "A bit longer?", { SP_LEON, "Keep it dry.\nThe case lets\nwater in." }, CAM_ADVANCE, 0, 0, 0 }
};

static const Option tape_final_reply = {
    "Keep it longer?", { SP_LEON, "All right. I have\nthe other copy.\nKeep yours dry." }, CAM_ADVANCE, 0, 0, 0
};

#define MENU(title, options) {title, options, LENGTH(options)}
static const CampaignMenu coat_verification = MENU("Coat / washed slip", coat_verify_options);
static const CampaignMenu menus[CAM_MAP_DRAW] = {
    [CAM_COAT_REVIEW] = MENU("Long coat / review", coat_review_options),
    [CAM_COAT_CLAIM] = MENU("Long coat / claim", coat_claim_options),
    [CAM_KEYS_GIFT] = MENU("Heart keys / gift", keys_gift_options),
    [CAM_KEYS_CLAIM] = MENU("Heart keys / claim", keys_claim_options),
    [CAM_ROOF_ASK] = MENU("By the roof door", roof_options),
    [CAM_BUS_ASK] = MENU("Last bus", bus_options),
    [CAM_RADIO_ASK] = MENU("The upstairs song", song_options),
    [CAM_UMBRELLA_RETURN] = MENU("Umbrella / claim", umbrella_options),
    [CAM_ROOF_INVITE] = MENU("Up on the roof", roof_invite_options),
    [CAM_PIER_INVITE] = MENU("Dawn at Pier Two", pier_invite_options),
    [CAM_MIRI_DEPOT] = MENU("Miri / late buses", miri_depot_options),
    [CAM_LEON_REPAIR] = MENU("Leon / the arcade", leon_repair_options),
    [CAM_MIRI_HOLD] = MENU("Thermos / hold", miri_hold_options),
    [CAM_MIRI_RIDE] = MENU("Miri / last bus", miri_ride_options),
    [CAM_TAPE_LOAN] = MENU("Cassette / loan", tape_loan_options),
    [CAM_TAPE_RETURN] = MENU("Cassette / return", tape_return_options)
};

typedef struct {
    uint8_t script, variant;
    Message line;
} Variant;

static const Variant variants[] = {
    { CAM_ROSE, CAM_VARIANT_ABSENT, { SP_ELLA, "I've changed the\nring to this hand.\nLess room there." } },
    { CAM_ROSE, CAM_VARIANT_RETURNED, { SP_ELLA, "It's all here.\nI'll take it by\nher place now." } },
    { CAM_COAT_REVIEW, CAM_VARIANT_ABSENT, { SP_PROCEDURE, "No review today.\nThe rack is up\nto date." } },
    { CAM_COAT_CLAIM, CAM_VARIANT_ABSENT, { SP_TOURIST, "Maybe the place\nwith the mirror.\nThanks anyway." } },
    { CAM_COAT_CLAIM, CAM_VARIANT_HOME, { SP_TOURIST, "If you have it,\nI can come back\nbefore the bus." } },
    { CAM_COAT_CLAIM, CAM_VARIANT_GONE, { SP_TOURIST, "Oh. Right. I did\nleave it a while.\nThanks anyway." } },
    { CAM_COAT_CLAIM, CAM_VARIANT_RETURNED, { SP_TOURIST, "There it is. I've\nbeen to the place\non Wharf Street." } },
    { CAM_COAT_CLAIM, CAM_VARIANT_HANDOFF, { SP_TOURIST, "It still fits.\nI thought it was\non a bus. Thanks." } },
    { CAM_KEYS_CLAIM, CAM_VARIANT_HOME, { SP_ELECTRICIAN, "My niece saw an\nold picture with\nthat ring in it." } },
    { CAM_KEYS_CLAIM, CAM_VARIANT_HANDOFF, { SP_ELECTRICIAN, "Ah. She'll hang\nit on her bike.\nThanks, Ren." } },
    { CAM_UMBRELLA_RETURN, CAM_VARIANT_HANDOFF, { SP_ELECTRICIAN, "That's the one.\nMy spare's still\non the ferry." } },
    { CAM_BUS_ECHO, CAM_VARIANT_ABSENT, { SP_ATTENTION, "The door closes\nslowly, then\nquickly at last." } },
    { CAM_RADIO_ECHO, CAM_VARIANT_ABSENT, { SP_NONE, "The upstairs door\nopens once more.\nSomebody laughs." } },
    { CAM_ROOF_INVITE, CAM_VARIANT_VISIT, { SP_FLOWER_BOY, "This one's mint.\nSmells like gum.\nWe call it Geoff." } },
    { CAM_ROOF_INVITE, CAM_VARIANT_DECLINED, { SP_NONE, "You set your shoes\nback by the door.\nYou can stay in." } },
    { CAM_PIER_INVITE, CAM_VARIANT_VISIT, { SP_ELECTRICIAN, "He found a chip\nhere once. He's\nstill checking." } },
    { CAM_PIER_INVITE, CAM_VARIANT_DECLINED, { SP_NONE, "You're still by\nthe window when\nthe sky goes pale." } },
    { CAM_MIRI_HOLD, CAM_VARIANT_ABSENT, { SP_MIRI, "I'll take the mug\nto work. Someone\ncan warm the pot." } },
    { CAM_MIRI_HOLD, CAM_VARIANT_RETURNED, { SP_MIRI, "I'll take it then.\nThe mug is for\nsitting down." } },
    { CAM_MIRI_CLAIM, CAM_VARIANT_ABSENT, { SP_MIRI, "It's a slow night.\nI even had time\nto brew the tea." } },
    { CAM_MIRI_CLAIM, CAM_VARIANT_RETURNED, { SP_MIRI, "Right lid. Good.\nThe other one\nalways leaks." } },
    { CAM_TAPE_RETURN, CAM_VARIANT_HANDOFF, { SP_LEON, "Back in its case.\nGood. I'll take it\nup with the hems." } },
    { CAM_TAPE_RETURN, CAM_VARIANT_HANDOFF_PLAYED, { SP_LEON, "Side B's wound on.\nThat chair scrape.\nI kept that in." } },
    { CAM_BELL_PAIR, CAM_VARIANT_ADJACENT, { SP_REGULAR, "Together. Good.\nThe bell's for the\nnew shop counter." } },
    { CAM_BELL_PAIR, CAM_VARIANT_APART, { SP_REGULAR, "One at a time.\nThe bell's for the\nnew shop counter." } }
};

typedef struct {
    const char *action;
    Message fragments[CAM_NIGHT_COUNT];
} CampaignNightText;

static const CampaignNightText nights[MAIN_CAMPAIGN_DAYS] = {
    { "Retape the price", {
        { SP_NONE, "You pin the corner\nunder fresh tape.\nThe curl stays." },
        { SP_PROCEDURE, "The count matches.\nAn open hook\nstays on the page." },
        { SP_NONE, "The bus pulls in\nwith the inside\nlights still off." }
    } },
    { "Line the tray", {
        { SP_NONE, "A folded square\nof felt. The tray\nstops rattling." },
        { SP_CLEANER, "You can leave both\ntubes on till I've\nfound my keys." },
        { SP_NONE, "Warm on the floor.\nCold when you\nreach the window." }
    } },
    { "Rinse the cloth", {
        { SP_NONE, "Dust loosens in\nthe water. Two\nmore turns." },
        { SP_CLEANER, "I'll take it out\nif there's a mark\non the side." },
        { SP_NONE, "A bus still lit\npasses with nobody\nin the top row." }
    } },
    { "Square the sign", {
        { SP_NONE, "You line it up\nwith the old screw\nholes. Nearly." },
        { SP_STATIC, "An air vent can\nsound like a slow\nlorry setting off." },
        { SP_NONE, "The neighbor's\nplant has reached\nthe window latch." }
    } },
    { "Dust the vent", {
        { SP_NONE, "The grille's warm.\nThe rag comes away\nwith four lines." },
        { SP_CLEANER, "I used to close\nwith gloves on.\nThis'll do." },
        { SP_NONE, "The cup leaves\na circle where\nthe table is dry." }
    } },
    { "Scrape the glass", {
        { SP_NONE, "The coin catches.\nA clear patch\nin the adhesive." },
        { SP_ATTENTION, "The lower number\nis still visible\nfrom this side." },
        { SP_NONE, "One window stays\nlit despite the\nfirst pale light." }
    } },
    { "Set the radio", {
        { SP_NONE, "You raise its\ncorner with a\nfolded ticket." },
        { SP_CLEANER, "That's good. Leave\nit just there.\nI like the scores." },
        { SP_NONE, "The ferry sounds\nits horn. The\nglass just stirs." }
    } },
    { "Flatten the mat", {
        { SP_NONE, "The corner sits\nunder the weight\nof the door." },
        { SP_PROCEDURE, "Door closes.\nBolt turns.\nTest it once." },
        { SP_NONE, "The light upstairs\nis on over a sink\nyou've never seen." }
    } },
    { "Straighten hooks", {
        { SP_NONE, "The empty hooks\nswing a little.\nThen they settle." },
        { SP_STATIC, "Footsteps carry\nfarther with\nthe music off." },
        { SP_NONE, "The kettle takes\nlong enough for\nyou to sit down." }
    } }
};

static const View views[CAMPAIGN_VIEW_COUNT] = {
    { "HEART KEYS", "Turn the keys", "One key shines.\nThe other has\na soft edge." },
    { "SCRATCHED BACK", "Turn face up", "A seven scratched\ninto the heart.\nNo other mark." },
    { "CONCERT STUB", "Turn the stub", "Second Set. The\ntorn side has\nhalf a number." },
    { "PENCIL NOTE", "Turn to print", "SIDE DOOR,\nunderlined twice.\nIt went through." },
    { "DROP EARRINGS", "Turn the drops", "One edge has lost\nits shine.\nThe other hasn't." },
    { "EARRING BACKS", "Turn face up", "Different backs.\nOne makes a soft\nclick on the post." },
    { "LONG COAT", "Lift the lining", "Above the hem,\nthread where the\nlast button was." },
    { "COAT LINING", "Lower the lining", "A pale strip sewn\nunder the blue.\nThe hem is heavy." },
    { "SEA SALT TIN", "Turn to the base", "The lid fits.\nOnly the square\nside is dented." },
    { "TIN BASE", "Turn it upright", "A bright ring\nwhere the tin\nmet the table." },
    { "WORK GLOVES", "Turn the gloves", "Blue thread on\none thumb. The\nother is smooth." },
    { "GLOVE PALMS", "Turn them over", "The palms shine\nthrough the dust\nwhere a tool fits." },
    { "HARBOR BIRDS", "Check the slip", "The title is\nworn at the spine.\nA gull remains." },
    { "RETURN SLIP", "Close the book", "RETURN THU.\nThe slip doesn't\nsay which one." },
    { "GULL BROOCH", "Turn to the pin", "Blue in the wing.\nOne small chip\nshows the brass." },
    { "BROOCH PIN", "Turn face up", "The pin bends\nslightly before\nit clicks shut." },
    { "BINOCULARS", "Tilt to eyecups", "The 8X stamp has\nworn away where\na thumb rests." },
    { "EYECUPS", "Tilt to the stamp", "A split on the\nright. It draws\nlight like a line." },
    { "FILM CAMERA", "Check the back", "Eleven left, or\neleven used. The\nwheel reads 11." },
    { "FILM DOOR", "Turn to the lens", "Tape by the latch.\nA cloth strap\ntied through it." },
    { "BICYCLE BELL", "Press the lever", "The plate has\ngone green at\nthe screw." },
    { "BELL LEVER", "Release the lever", "A light ring.\nThe lever comes\nback on its own." },
    { "TRANSIT MAP", "Unfold the map", "VESPER TRANSIT.\nA three circled\nby the fold." },
    { "UNFOLDED MAP", "Fold it back", "BATHS is still on\nthe map. The line\nstops at the door." },
    { "TICKET PUNCH", "Turn to the jaws", "The grip's worn\nsmooth under\none thumb." },
    { "PUNCH JAWS", "Turn to the grip", "The teeth meet\nin one spot.\nPaper goes here." },
    { "BLUE THERMOS", "Turn to the lid", "A flat spot near\nthe foot. It still\nstands upright." },
    { "THERMOS LID", "Turn it upright", "A ring around\nthe lip where\nthe cup screws on." },
    { "CASSETTE", "Turn to side B", "The label curls\nby the top screw.\nIt won't lie flat." },
    { "CASSETTE / SIDE B", "Turn to side A", "A little slack\nbehind the clear\nwindow." },
    { "BUTTON TIN", "Lift the lid", "The lid's loose\non one side.\nKeep it flat." },
    { "INSIDE THE TIN", "Lower the lid", "Some buttons have\nmatching partners.\nThree stand alone." },
    { "BRASS THIMBLE", "Turn open end up", "Small dents all\naround the tip\nhold a needle." },
    { "THIMBLE RIM", "Turn it upright", "The rim is bright\nwhere it rubs\nagainst a finger." }
};

static void copy_line(const Message *line, Message *out, char *text) {
    strcpy(text, line->text);
    out->text = text;
    out->speaker = line->speaker;
}

uint16_t campaign_date(uint8_t day) BANKED {
    if (day >= CAMPAIGN_DAYS) return 0;
    return dates[FIRST_CHAPTER_SHIFTS + day];
}

uint8_t campaign_beat_count(uint8_t day) BANKED {
    if (day >= CAMPAIGN_DAYS) return 0;
    if (day >= YEAR_FIRST_SHIFT - FIRST_CHAPTER_SHIFTS) return year_count(day + FIRST_CHAPTER_SHIFTS);
    if (day >= MAIN_CAMPAIGN_DAYS) return matinee_count(day - MAIN_CAMPAIGN_DAYS);
    return schedules[day].count + (day == 0 ? 4 : 0);
}

static const Message roof_return = {
    SP_FLOWER_BOY, "That pot you set\nby the rail has\na new leaf on it."
};
static const Message pier_home = {
    SP_NONE, "You remember the\ndog going ahead.\nHe knew the curb."
};

static const Message thimble_only_intake = {
    SP_LEON, "Just the thimble.\nI'm hemming\nchoir trousers."
};
static const Message thimble_only_return = {
    SP_LEON, "That small one.\nI keep putting it\nin the wrong tin."
};

uint8_t campaign_load_beat(uint8_t day, uint8_t index, Beat *out, char *text, uint8_t *script) BANKED {
    const CampaignEntry *entry;
    if (day >= YEAR_FIRST_SHIFT - FIRST_CHAPTER_SHIFTS) return year_beat(day + FIRST_CHAPTER_SHIFTS, index, out, text, script);
    if (day >= MAIN_CAMPAIGN_DAYS) return matinee_beat(day - MAIN_CAMPAIGN_DAYS, index, out, text, script);
    if (day == 0 && index >= schedules[0].count) return visitors_beat(index - schedules[0].count, out, text, script);
    if (index >= schedules[day].count) return 0;
    entry = &schedules[day].entries[index];
    *out = entry->beat;
    if (entry->script >= CAM_MAP_DRAW) {
        tea_map_beat(entry->script, out, text, script);
        return 1;
    }
    if (day == 8 && out->kind == BEAT_INTAKE && out->group == 58 &&
        (world.campaign_flags & CAM_FLAG_ROOF_VISITED)) copy_line(&roof_return, &out->line, text);
    else if (out->group == 66 && world.item[ITEM_TAPE].place >= LOC_HOME &&
             world.item[ITEM_TAPE].place < LOC_NESTED) {
        out->count = 1;
        out->items[0] = ITEM_THIMBLE;
        copy_line(out->kind == BEAT_INTAKE ? &thimble_only_intake : &thimble_only_return, &out->line, text);
    } else copy_line(&entry->beat.line, &out->line, text);
    *script = entry->script;
    return 1;
}

static const CampaignMenu *menu_for(uint8_t script) {
    if (script == CAM_COAT_CLAIM && is_rack(world.item[ITEM_LONG_COAT].place))
        return &coat_verification;
    return &menus[script];
}

uint8_t campaign_load_option(uint8_t script, uint8_t index, CampaignOption *out) BANKED {
    const CampaignMenu *menu;
    const Option *option;
    if (script >= MAT_FIRST_SCRIPT) return matinee_option(script, index, out);
    if (script >= VIS_FIRST) return visitors_option(script, index, out);
    if (script >= CAM_SCRIPT_COUNT) return 0;
    if (script >= CAM_MAP_DRAW) return tea_map_option(script, index, out);
    menu = menu_for(script);
    if (index >= menu->count) return 0;
    option = script == CAM_TAPE_RETURN && world.shift == MATINEE_FIRST_SHIFT - 1 && index == 1 ?
        &tape_final_reply : &menu->options[index];
    strcpy(out->label, option->label);
    strcpy(out->text, option->reply.text);
    out->speaker = option->reply.speaker;
    out->action = option->action;
    out->need_flags = option->need_flags;
    out->block_flags = option->block_flags;
    out->set_flags = option->set_flags;
    return 1;
}

uint8_t campaign_load_title(uint8_t script, char *title) BANKED {
    const CampaignMenu *menu;
    if (script >= MAT_FIRST_SCRIPT) return matinee_title(script, title);
    if (script >= VIS_FIRST) return visitors_title(script, title);
    if (script >= CAM_SCRIPT_COUNT) return 0;
    if (script >= CAM_MAP_DRAW) return tea_map_title(script, title);
    menu = menu_for(script);
    if (!menu->count) return 0;
    strcpy(title, menu->title);
    return 1;
}

uint8_t campaign_load_variant(uint8_t script, uint8_t variant, Message *out, char *text) BANKED {
    uint8_t index;
    for (index = 0; index < LENGTH(variants); ++index) {
        if (variants[index].script == script && variants[index].variant == variant) {
            copy_line(&variants[index].line, out, text);
            return 1;
        }
    }
    return 0;
}

uint8_t campaign_load_night(uint8_t day, uint8_t fragment, Message *out, char *text) BANKED {
    if (day >= CAMPAIGN_DAYS || fragment >= CAM_NIGHT_COUNT) return 0;
    if (day >= YEAR_FIRST_SHIFT - FIRST_CHAPTER_SHIFTS) return year_night(day + FIRST_CHAPTER_SHIFTS, fragment, out, text);
    if (day >= MAIN_CAMPAIGN_DAYS) return matinee_night(day - MAIN_CAMPAIGN_DAYS, fragment, out, text);
    if (day == 3 && fragment == CAM_NIGHT_HOME && (world.story_flags & (MAP_BOARD | MAP_POCKET))) {
        tea_map_home(out, text);
        return 1;
    }
    if (day == MAIN_CAMPAIGN_DAYS - 1 && fragment == CAM_NIGHT_HOME &&
        (world.campaign_flags & CAM_FLAG_PIER_VISITED)) copy_line(&pier_home, out, text);
    else copy_line(&nights[day].fragments[fragment], out, text);
    return 1;
}

uint8_t campaign_load_maintenance(uint8_t day, char *title) BANKED {
    if (day >= CAMPAIGN_DAYS) return 0;
    if (day >= YEAR_FIRST_SHIFT - FIRST_CHAPTER_SHIFTS) { year_maintenance(day + FIRST_CHAPTER_SHIFTS, title); return 1; }
    if (day >= MAIN_CAMPAIGN_DAYS) return matinee_maintenance(day - MAIN_CAMPAIGN_DAYS, title);
    strcpy(title, nights[day].action);
    return 1;
}

uint8_t campaign_load_view(uint8_t index, View *out, char *name, char *action, char *text) BANKED {
    const View *view;
    if (index >= LENGTH(views)) return visitors_view(index - LENGTH(views), out, name, action, text);
    view = &views[index];
    strcpy(name, view->name);
    strcpy(action, view->action);
    strcpy(text, view->text);
    out->name = name;
    out->action = action;
    out->text = text;
    return 1;
}
