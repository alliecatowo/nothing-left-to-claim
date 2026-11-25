#include "content.h"
#include "home_radio.h"

const char *const radio_stations[RADIO_COUNT] = {
    "Off", "Night service", "Harbor forecast", "Between stations", "Play cassette"
};


const char *const speakers[SPEAKER_COUNT] = {
    "", "ELLA", "ELECTRICIAN", "TOURIST", "FLOWER BOY", "CLEANER",
    "REGULAR", "ATTENTION", "TENDERNESS", "STATIC", "PROCEDURE", "REN", "MIRI", "LEON",
    "KIT", "VAL", "IVO", "JUNE", "SAL", "MIN"
};

const ItemInfo item_info[ITEM_COUNT] = {
    { "BURGUNDY BAG",   "BG", VIEW_BURGUNDY_FRONT,  2 },
    { "BLUE HOLDALL",   "BL", VIEW_HOLDALL_FRONT,   2 },
    { "ASH-ROSE 014",   "14", VIEW_ROSE_FRONT,      2 },
    { "LEATHER JACKET",  "LJ", VIEW_JACKET_FRONT,   4 },
    { "POOL PHOTO",     "PH", VIEW_PHOTO_FRONT,     2 },
    { "BRASS LIGHTER",  "LT", VIEW_LIGHTER_FRONT,   3 },
    { "PAPER FLOWERS",  "FL", VIEW_FLOWERS_WRAPPED, 2 },
    { "PINK ORNAMENT",  "PK", VIEW_ORNAMENT_FRONT,  3 },
    { "ELLA'S COAT",    "EC", 0, 0 },
    { "WORK COAT",      "WC", 0, 0 },
    { "RAINCOAT",       "RC", 0, 0 },
    { "FRIDAY BOUQUET", "BQ", 0, 0 },
    { "FOLDING UMBRELLA", "UM", VIEW_UMBRELLA, 1 },
    { "NET SHOPPING BAG", "NT", VIEW_NET_TOTE, 1 },
    { "KNIT SCARF", "SC", VIEW_KNIT_SCARF, 1 },
    { "BIKE HELMET", "BH", VIEW_BIKE_HELMET, 1 },
    { "TOOL CASE",       "TC", VIEW_TOOL_CASE, 1 },
    { "HEART KEYS",      "HK", VIEW_COUNT + 0,  2 },
    { "CONCERT STUB",    "ST", VIEW_COUNT + 2,  2 },
    { "AMBER EARRINGS",  "AE", VIEW_COUNT + 4,  2 },
    { "FADED LONG COAT", "LC", VIEW_COUNT + 6,  2 },
    { "BISCUIT TIN",     "BT", VIEW_COUNT + 8,  2 },
    { "WORK GLOVES",     "WG", VIEW_COUNT + 10, 2 },
    { "HARBOR BIRDS",    "HB", VIEW_COUNT + 12, 2 },
    { "GULL BROOCH",     "GB", VIEW_COUNT + 14, 2 },
    { "BINOCULARS",      "BN", VIEW_COUNT + 16, 2 },
    { "FILM CAMERA",     "FC", VIEW_COUNT + 18, 2 },
    { "BICYCLE BELL",    "BB", VIEW_COUNT + 20, 2 },
    { "FOLDED ROUTE MAP","RM", VIEW_COUNT + 22, 2 },
    { "TICKET PUNCH",    "TP", VIEW_COUNT + 24, 2 },
    { "BLUE THERMOS",    "TH", VIEW_COUNT + 26, 2 },
    { "CASSETTE",        "CS", VIEW_COUNT + 28, 2 },
    { "BUTTON TIN",      "BU", VIEW_COUNT + 30, 2 },
    { "BRASS THIMBLE",   "TM", VIEW_COUNT + 32, 2 },
    { "REN'S COAT", "RN", VIEW_COUNT + 34, 1 },
    { "ENAMEL MUG", "KM", VIEW_COUNT + 35, 1 },
    { "CHIPPED MUG", "LM", VIEW_COUNT + 36, 1 },
    { "VAL'S BOOTS", "VB", VIEW_COUNT + 37, 1 },
    { "SAL'S COAT", "SL", VIEW_COUNT + 38, 1 },
    { "MIN'S COAT", "MN", VIEW_COUNT + 39, 1 },
    { "RED SCORE", "RS", VIEW_COUNT + 40, 2 },
    { "HEM GAUGE", "HG", VIEW_COUNT + 42, 2 },
    { "FARE ROLL", "FR", VIEW_COUNT + 44, 2 },
    { "TEST PRESSING", "LP", VIEW_COUNT + 46, 2 }
};

const View inspection_views[VIEW_COUNT] = {
    { "BURGUNDY BAG",   "Lift the strap",   "A row of stitches\npulls the strap\nslightly sideways." },
    { "STRAP UNDERSIDE","Lower the strap",  "The underside is\nstill the original\nred." },
    { "BLUE HOLDALL",   "Turn the label",   "One handle has\nbeen rubbed soft." },
    { "LUGGAGE LABEL",  "Turn bag over",    "A second address\nis written across\nthe first." },
    { "ASH-ROSE 014",   "Lift the lapel",   "Something pressed\na flat oval into\nthe lapel." },
    { "COAT LINING",    "Lower the lapel",  "Grey thread ends\nwhere the pink\nthread starts." },
    { "LEATHER JACKET", "Turn the jacket",  "Blue stitches\ngather the cuff\ninto one pleat." },
    { "JACKET BACK",    "Lift the lining",  "The back seam is\nstitched in small,\neven steps." },
    { "LIFTED LINING",  "Open closed flap", "The lining hangs\nheavier on this\nside." },
    { "INNER POCKET",   "Close the flap",   "A thin paper edge\ncatches the light\nunder the fold." },
    { "POOL PHOTO",     "Turn photograph",  "The man at the\nback has his cap\non one ear." },
    { "PHOTO REVERSE",  "Turn face up",     "Pencil. Someone\nhas gone over it\nwith a ruler." },
    { "BRASS LIGHTER",  "Turn to the base", "The corner has\nbeen pushed in\ntoward the hinge." },
    { "LIGHTER BASE",   "Flip the lid",     "The first initial\nmight be an R. The\nsecond is gone." },
    { "LIGHTER OPEN",   "Close the lid",    "The lid holds for\na beat, then lets\ngo with a click." },
    { "PAPER FLOWERS",  "Unwrap flowers",   "A bus route runs\nthrough the fold." },
    { "TRANSIT PAPER",  "Fold the paper",   "Eggs, soap, pears.\nPears is written\ntwice." },
    { "PINK ORNAMENT",  "Turn to the base", "Small bubbles.\nOne is nearly as\nwide as the base." },
    { "ORNAMENT BASE",  "Tilt to the light","A flat chip.\nThe faded letters\nstill say VESPER." },
    { "PINK IN THE LIGHT","Set it upright","Pink falls across\nthe ledge, then\nstops at the join." },
    { "FOLDING UMBRELLA", "Feel the grip",  "The handle fits\nflat in your palm.\nThe tip is worn." },
    { "NET SHOPPING BAG", "Feel the mesh",  "Mesh folds into\nthe width of your\nhand." },
    { "KNIT SCARF", "Feel the wool",       "The end rolls\ninto itself when\nyou let it go." },
    { "BIKE HELMET", "Check the buckle",  "The buckle's cold.\nThe shell is warm." },
    { "TOOL CASE", "Shift its weight",    "Tools shift a\nlittle inside the\nhard case." }
};

static const Beat shift_1[] = {
    { BEAT_TALK, 0, 0, {0},
      { SP_CLEANER, "You're up, Ren.\nHang his coat.\nHand him the stub." } },
    { BEAT_INTAKE, 11, 1, {ITEM_FLOWER_COAT},
      { SP_FLOWER_BOY, "My coat, please?\nI need both hands\nfor the ribbon." } },
    { BEAT_RETURN, 11, 1, {ITEM_FLOWER_COAT},
      { SP_FLOWER_BOY, "Did it. Two bows.\nNow I need my\ncoat after all." } },
    { BEAT_INTAKE, 12, 4, {ITEM_BURGUNDY, ITEM_HOLDALL, ITEM_ELLA_COAT, ITEM_ROSE},
      { SP_ELLA, "Two bags. Could my\ncoat hang beside\nthe ash-rose one?" } },
    { BEAT_INTAKE, 13, 1, {ITEM_JACKET},
      { SP_REGULAR, "Hang it by the\nloop, would you?\nI mended the cuff." } },
    { BEAT_INTAKE, 14, 2, {ITEM_ELECTRIC_COAT, ITEM_LIGHTER},
      { SP_ELECTRICIAN, "Coat up there.\nLighter in a tray?\nI'm off to dance." } },
    { BEAT_INTAKE, 15, 1, {ITEM_ORNAMENT},
      { SP_TOURIST, "I bought a thing\nI need a ticket\nto go on owning." } },
    { BEAT_INTAKE, 16, 2, {ITEM_FLOWER_COAT, ITEM_DAY1_FLOWERS},
      { SP_FLOWER_BOY, "She liked them.\nShe said she'd\nshow me the roof." } },
    { BEAT_RETURN, 16, 2, {ITEM_FLOWER_COAT, ITEM_DAY1_FLOWERS},
      { SP_FLOWER_BOY, "Too windy up there\nfor snapdragons.\nBus it is, then." } },
    { BEAT_RETURN, 14, 2, {ITEM_ELECTRIC_COAT, ITEM_LIGHTER},
      { SP_ELECTRICIAN, "My wife says I\ndance like a table\nbeing measured." } },
    { BEAT_ELLA_ROSE_HOLD, 12, 4, {ITEM_BURGUNDY, ITEM_HOLDALL, ITEM_ELLA_COAT, ITEM_ROSE},
      { SP_ELLA, "Can the rose coat\nstay for her?\nThrough Friday 15." } },
    { BEAT_JACKET_LOST, 13, 1, {ITEM_JACKET},
      { SP_REGULAR, "Lost the ticket.\nLeather. See that\nblue cuff repair?" } }
};

static const Beat shift_8[] = {
    { BEAT_TALK, 0, 0, {0},
      { SP_CLEANER, "One tube's gone.\nThis was a pool.\nSame drains." } },
    { BEAT_INTAKE, 22, 2, {ITEM_BURGUNDY, ITEM_HOLDALL},
      { SP_ELLA, "Both again. That\nzip drags. You can\nlift it a little." } },
    { BEAT_INTAKE, 24, 2, {ITEM_ELECTRIC_COAT, ITEM_LIGHTER},
      { SP_ELECTRICIAN, "They sold me an\nLED that needs\na union card." } },
    { BEAT_FLOWERS_GIFT, 25, 1, {ITEM_FLOWERS},
      { SP_FLOWER_BOY, "These are for you.\nCan you keep them\naway from the fan?" } },
    { BEAT_ELLA_BLUE_HOLD, 22, 2, {ITEM_BURGUNDY, ITEM_HOLDALL},
      { SP_ELLA, "Just this one.\nCan the blue stay\nthrough Friday 15?" } },
    { BEAT_ROSE_CONFLICT, 61, 1, {ITEM_ROSE},
      { SP_REGULAR, "A pink coat. I\nsaid I'd fetch it.\nDid she leave it?" } },
    { BEAT_PHOTO_DISCLOSURE, 0, 0, {0},
      { SP_REGULAR, "I thought that\ndoor would still\nsmell of chlorine." } },
    { BEAT_LIGHTER_GIFT, 24, 2, {ITEM_ELECTRIC_COAT, ITEM_LIGHTER},
      { SP_ELECTRICIAN, "Keep the lighter.\nThere's another\nin the kitchen." } },
    { BEAT_ORNAMENT_REVIEW, 15, 1, {ITEM_ORNAMENT},
      { SP_PROCEDURE, "Seven days. It can\nstay here. Release\nneeds an entry." } },
    { BEAT_UMBRELLA_LOAN, 0, 1, {ITEM_UMBRELLA},
      { SP_ELECTRICIAN, "The shelter leaks.\nWant my umbrella?\nBack next Friday." } },
    { BEAT_INTAKE, 26, 4, {ITEM_NET_TOTE, ITEM_KNIT_SCARF, ITEM_BIKE_HELMET, ITEM_TOOL_CASE},
      { SP_FLOWER_BOY, "Four off the roof.\nWe get one song.\nMind all of this?" } },
    { BEAT_RETURN, 26, 4, {ITEM_NET_TOTE, ITEM_KNIT_SCARF, ITEM_BIKE_HELMET, ITEM_TOOL_CASE},
      { SP_FLOWER_BOY, "Two songs. Yes,\nwe counted the\nsound check." } }
};

static const Beat shift_15[] = {
    { BEAT_TALK, 0, 0, {0},
      { SP_CLEANER, "Drawer opens now.\nTwo bus coins in\nthe runner." } },
    { BEAT_JACKET_RECHECK, 33, 1, {ITEM_JACKET},
      { SP_REGULAR, "Coat check first.\nI'll wait here a\nminute after that." } },
    { BEAT_ELLA_PUBLIC, 22, 0, {0},
      { SP_ATTENTION, "The regular waits\nby the stairs,\nclose to Ella." } },
    { BEAT_ELLA_BLUE_RETURN, 22, 1, {ITEM_HOLDALL},
      { SP_ELLA, "Could I have the\nblue bag if you've\nstill got it?" } },
    { BEAT_ELLA_AFTER, 0, 0, {0},
      { SP_ELLA, "You can ask me.\nJust not while\nhe's answering." } },
    { BEAT_ELLA_ROSE_REVIEW, 12, 1, {ITEM_ROSE},
      { SP_ELLA, "And the rose coat?\nCan Friday 22 work\nfor you?" } },
    { BEAT_INTAKE, 34, 1, {ITEM_ELECTRIC_COAT},
      { SP_ELECTRICIAN, "My wife came down\nto dance tonight.\nWe're both tables." } },
    { BEAT_TALK, 0, 0, {0},
      { SP_FLOWER_BOY, "I got basil for\nthe roof. She says\nit counts as rent." } },
    { BEAT_ORNAMENT_CLAIM, 15, 1, {ITEM_ORNAMENT},
      { SP_TOURIST, "Pink VESPER thing.\nFlat chip. I've\ntried three clubs." } },
    { BEAT_RETURN, 33, 1, {ITEM_JACKET},
      { SP_REGULAR, "Here you go.\nI folded the slip\naround a bus coin." } },
    { BEAT_RETURN, 34, 1, {ITEM_ELECTRIC_COAT},
      { SP_ELECTRICIAN, "Cheers, Ren.\nHave they fixed\nyour drawer yet?" } },
    { BEAT_UMBRELLA_CLAIM, 0, 1, {ITEM_UMBRELLA},
      { SP_ELECTRICIAN, "Did you bring my\numbrella? My train\nis just after six." } },
    { BEAT_ELLA_ECHO, 0, 0, {0},
      { SP_ELLA, "Tea for you, Ren.\nIn your big mug.\nIt's by the till." } }
};

const Beat *const shifts[FIRST_CHAPTER_SHIFTS] = {shift_1, shift_8, shift_15};
const uint8_t shift_lengths[FIRST_CHAPTER_SHIFTS] = {
    sizeof shift_1 / sizeof *shift_1,
    sizeof shift_8 / sizeof *shift_8,
    sizeof shift_15 / sizeof *shift_15
};

const char *const choices_ella_private[3] = {
    "Of course.", "Can I help carry?", "Everything okay?"
};
const char *const choices_ella_public[4] = {
    "Ticket, please.", "Your blue bag?", "The rose coat?", "Wait for privacy"
};
const char *const choices_ella_boundary[2] = {
    "I understand.", "I'm sorry."
};
const char *const choices_ornament_early[2] = {
    "Retain at work", "Take, mark missing"
};
const char *const choices_ornament_review[3] = {
    "Retain at work", "Record staff claim", "Put in donate box"
};
const char *const choices_ornament_home[3] = {
    "I'll bring it.", "I can't return it.", "It went missing."
};
const char *const choices_photo[2] = {
    "Finish service", "I saw the photo."
};
const char *const choices_rose_conflict[3] = {
    "Keep the hold", "Check a detail", "Check with Ella"
};
const Message msg_rose_conflict_replies[3] = {
    { SP_REGULAR, "Fair. I'd hear it\nif I brought the\nwrong one." },
    { SP_REGULAR, "She said fur\ncollar. That one\nhasn't got one." },
    { SP_ELLA, "I have the stub.\nI'll bring it\non Friday." }
};
const char *const choices_umbrella_loan[2] = {
    "Decline", "Borrow umbrella"
};
const char *const choices_umbrella_claim[2] = {
    "I'll bring it.", "I need more time."
};

const Message msg_ella_ro_hold = {
    SP_ELLA, "Thanks. I'll tell\nher you put it on\na separate ticket."
};
const Message msg_ella_ro_take = {
    SP_ELLA, "I'll take it too.\nPut it on top,\nwill you?"
};
const Message msg_ella_adjacent = {
    SP_ELLA, "Oh, together.\nThat makes it easy\nto get them down."
};
const Message msg_ella_separate = {
    SP_ELLA, "Next time, could\nthe two coats hang\nside by side?"
};
const Message msg_ella_blue_hold = {
    SP_ELLA, "Burgundy today.\nI'll come back\nfor the blue."
};
const Message msg_ella_blue_take = {
    SP_ELLA, "I'll carry both.\nIt's barely heavy.\nJust badly shaped."
};
const Message msg_ella_blue_hold_open = {
    SP_ELLA, "Burgundy today.\nThe zip's open.\nThe blue can stay."
};
const Message msg_ella_blue_take_open = {
    SP_ELLA, "I'll carry both.\nLet me close this\nzip first."
};
const Message msg_ella_zip_notice = {
    SP_ELLA, "I'll close this.\nThe zip catches.\nPull from here."
};
const Message msg_ella_help = {
    SP_ELLA, "Could you lift\nthe strap over my\nsleeve? There."
};
const Message msg_ella_boundary = {
    SP_ELLA, "I asked you to\nkeep a bag."
};
const Message msg_ella_boundary_later = {
    SP_ELLA, "You can ask. Just\nnot while someone\nelse is answering."
};
const Message msg_ella_apology = {
    SP_ELLA, "Thanks. Hold the\nhandle a second,\nwould you?"
};
const Message msg_ella_quiet = {
    SP_ELLA, "Same ticket, then.\nThanks for keeping\nit folded."
};
const Message msg_ella_companion = {
    SP_REGULAR, "I thought you'd\ngiven that back."
};
const Message msg_ella_public_response = {
    SP_ELLA, "Could you give me\na second?"
};
const Message msg_ella_public_rose = {
    SP_ELLA, "I've got the slip.\nI'll ask you once\nwe have a minute."
};
const Message msg_ella_no_blue = {
    SP_ELLA, "Hands free today.\nFeels peculiar\non the stairs."
};
const Message msg_ella_no_rose = {
    SP_ELLA, "Have you seen my\nring catch here?\nThis bit of tin."
};
const Message msg_ella_reciprocal = {
    SP_ELLA, "Do you ever go\nupstairs to hear\nthe music, Ren?"
};
const Message msg_ella_rose_return = {
    SP_ELLA, "I'll take the rose\none now. It's got\na wide hanger."
};
const Message msg_ella_rose_renew = {
    SP_ELLA, "Friday 22.\nLet me write it\non my copy too."
};
const Message msg_ella_blue_return = {
    SP_ELLA, "That's the one.\nIt looks smaller\nwhen you carry it."
};
const Message msg_rose_verified = {
    SP_ELLA, "Here's the stub I\nsaid I'd bring.\nCould it stay?"
};
const Message msg_jacket_clues = {
    SP_REGULAR, "My blue stitches\non the right cuff.\nGreen lining."
};
const Message msg_jacket_permission = {
    SP_REGULAR, "Yes, look at the\nlining. It's green\nunder the wear."
};
const Message msg_jacket_flap_notice = {
    SP_REGULAR, "That flap catches.\nHere. It goes down\nfrom the corner."
};
const Message msg_jacket_procedure = {
    SP_PROCEDURE, "You have enough\nto return the\njacket."
};
const Message msg_jacket_repair = {
    SP_ATTENTION, "New stitches at\nthe cuff. A bright\nblue this time."
};
const Message msg_jacket_still_held = {
    SP_REGULAR, "Still on the hook?\nLeave it a minute.\nI'll get the slip."
};
const Message msg_jacket_ticket_found = {
    SP_REGULAR, "The first slip.\nIt was inside my\nbus pass holder."
};
const Message msg_photo_attention = {
    SP_ATTENTION, "There's a thin\nedge under the\nflap."
};
const Message msg_photo_tenderness = {
    SP_TENDERNESS, "Somebody may have\nwanted it to stay\nclosed."
};
const Message msg_photo_refuse = {
    SP_REGULAR, "You went through\nthat?"
};
const Message msg_photo_restore = {
    SP_REGULAR, "I'd like it back."
};
const Message msg_photo_transcript = {
    SP_NONE, "WED, not THURS."
};
const Message msg_lighter_clue = {
    SP_ELECTRICIAN, "Mine has a dent\nby the hinge.\nFell off a table."
};
const Message msg_lighter_food = {
    SP_ELECTRICIAN, "Second sandwich.\nYou never seem\nto get upstairs."
};
const Message msg_lighter_accepted = {
    SP_ELECTRICIAN, "Good. It works if\nyou keep your\nthumb against it."
};
const Message msg_lighter_declined = {
    SP_ELECTRICIAN, "All right. There's\na tram in about\nfour minutes."
};
const Message msg_flowers_accepted = {
    SP_FLOWER_BOY, "Milk bottle works.\nPull the bottom\nleaves off first."
};
const Message msg_flowers_declined = {
    SP_FLOWER_BOY, "I'll ask upstairs.\nThere are six in\nthis one. Easy."
};
const Message msg_ornament_static = {
    SP_STATIC, "The last bus has\nthe same red patch\nabove its doorway."
};
const Message msg_ornament_no_visit = {
    SP_ATTENTION, "Nobody has asked\nabout the pink\nornament tonight."
};
const Message msg_ornament_policy = {
    SP_PROCEDURE, "One review entry.\nAgreed holds keep\ntheir own dates."
};
const Message msg_ornament_recorded = {
    SP_PROCEDURE, "Release entered.\nStaff claim: Ren.\nOrnament packed."
};
const Message msg_ornament_missing = {
    SP_PROCEDURE, "Entry: missing.\nOrnament in your\nbag."
};
const Message msg_ornament_crated = {
    SP_PROCEDURE, "In the crate.\nDispatch happens\nat closing."
};
const Message msg_ornament_dispatched = {
    SP_CLEANER, "The donation crate\nhas gone with the\nearly van."
};
const Message msg_ornament_return = {
    SP_TOURIST, "There it is.\nI've still got the\nlittle paper bag."
};
const Message msg_ornament_promise = {
    SP_TOURIST, "Morning's fine.\nI can move my bus\nback a bit."
};
const Message msg_ornament_gone = {
    SP_TOURIST, "Oh. All right.\nI'll get a coffee\nbefore the bus."
};
const Message msg_ornament_lie = {
    SP_TOURIST, "I suppose it's a\nsmall thing. I'll\ntry down the road."
};
const Message msg_ornament_refused = {
    SP_TOURIST, "I see. I might get\nanother one before\nthe shop shuts."
};
const Message msg_handoff_ready = {
    SP_CLEANER, "She's by the door.\nYou can hand it to\nher yourself."
};
const Message msg_handoff_done = {
    SP_TOURIST, "Thanks. I thought\nit was gone."
};
const Message msg_umbrella_accepted = {
    SP_ELECTRICIAN, "The catch sticks.\nThumb here. See?\nBack Friday, Ren."
};
const Message msg_umbrella_declined = {
    SP_ELECTRICIAN, "All right. Hood\nup before you're\nout the door."
};
const Message msg_umbrella_promise = {
    SP_ELECTRICIAN, "I'll wait at the\nside door at six.\nTea if you want."
};
const Message msg_umbrella_defer = {
    SP_ELECTRICIAN, "I have a dry coat.\nI'll manage the\nwalk to the train."
};
const Message msg_umbrella_handoff_ready = {
    SP_CLEANER, "Your electrician\nis at the side\ndoor with the dog."
};
const Message msg_umbrella_handoff = {
    SP_ELECTRICIAN, "Cheers. He doesn't\nlike rain. Look,\nhe's under it now."
};

const Maintenance maintenance[FIRST_CHAPTER_SHIFTS] = {
    { "Wipe the counter", { SP_STATIC, "The cloth catches\non a nick. There\nwent the good rag." } },
    { "Steady the hook", { SP_NONE, "One turn of the\nscrew. The hook\nhangs straight." } },
    { "Relabel the tray", { SP_PROCEDURE, "Under the tape it\nsaid TEASPOONS.\nYou write FRAGILE." } }
};
const Message msg_closing[FIRST_CHAPTER_SHIFTS] = {
    { SP_PROCEDURE, "Open holds stay\non the ledger.\nLeave their hooks." },
    { SP_CLEANER, "No one asked for\nthat pink thing.\nSide door sticks." },
    { SP_STATIC, "The vent is still\ngoing. There's a\nnote behind it." }
};
const Message msg_home_intro[FIRST_CHAPTER_SHIFTS] = {
    { SP_NONE, "You can reach\nthe kettle from\nthe edge of bed." },
    { SP_NONE, "A kitchen window\nacross the street\nis open a crack." },
    { SP_NONE, "The night bus\ndims its sign at\nthe last stop." }
};
const Message msg_home_kettle = {
    SP_NONE, "The switch goes\nup on its own.\nYou like this mug."
};
const Message msg_home_window = {
    SP_NONE, "A light across the\nstreet goes on.\nAn early kitchen."
};
const Message msg_home_plant = {
    SP_NONE, "One leaf turned\ntoward the street\nsince Friday."
};
const Message msg_home_radio = {
    SP_NONE, "The ferry leaves\nfrom Pier Two.\nBicycles welcome."
};
const Message msg_home_radio_off = {
    SP_NONE, "The speaker ticks.\nThe room is quiet\nagain."
};
const Message msg_home_pink = {
    SP_NONE, "The light moves\nup the wall as\nthe street wakes."
};
const Message msg_home_after = {
    SP_NONE, "A pale rectangle\non the wall. You\nset the mug down."
};
