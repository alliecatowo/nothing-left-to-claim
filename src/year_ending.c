#pragma bank 39

#include "year_ending.h"
#include "audio.h"
#include "expressions.h"
#include "render.h"
#include "visitors.h"
#include "world.h"
#include "year.h"

enum { ARRIVAL, IN_THE_ROOM, IN_YOUR_HAND, PLACED, LAST_LINE };
enum { FIRST_ROOF = 11, PIER_WALK, PEA_SUPPER, BUS_RIDE, BAND_NIGHT };

static uint8_t page, choice;

static const char *const memories[] = {
    "A hinge squeals.\nYou reach for the\noil. So does Ivo.",
    "Your bell rings\nupstairs. This\ntime it isn't you.",
    "Your key tag says\nREN. The paper is\nsoft at the fold.",
    "One blue hair on\nyour coat. Nell's\nbrush sheds them.",
    "Your thumb sweeps\nthe broad ferry S\non the damp glass.",
    "Nell draws two Ls\non her slip. They\nstill lean left.",
    "Nell has a needle\nin her cuff. Its\neye winks at you.",
    "A red crescent\nunder Nell's nail.\nFerry red.",
    "Nell arrives with\ntoast for two in\na twist of paper.",
    "Nell leans over.\n'Saw ROOM SIX lit\nfrom the street.'",
    "Nell's coat goes\non the rail. No\npins in the cuff.",
    "A sprig of Geoff\nsticks out of the\nFlower Boy's cuff.",
    "A wet nose finds\nyour hand. Same\ndog from the pier.",
    "Kit tips dry peas\ninto your hand.\n'Next spring, eh?'",
    "Kit sees you and\npats the empty\nspot at her side.",
    "June's chair goes\nskrrt. You clap a\nbeat before Ivo."
};
typedef char all_ticket_memories[sizeof(memories) / sizeof(memories[0]) == TICKET_MEMORIES ? 1 : -1];

static uint8_t filed_place(void) {
    return world.item[ITEM_REN_COAT].state & TICKET_PLACE_MASK;
}

/* Service has ended. Moving an item between shelf, bag and box in the
   completed flat cannot change which of these custody outcomes took place. */
static const char *at_the_counter(void) {
    const Object *coat = &world.item[ITEM_LONG_COAT];
    if (world.flags & FLAG_PHOTO_TOLD) {
        uint8_t photo = world.item[ITEM_PHOTO].place;
        if (photo >= LOC_HOME && photo < LOC_NESTED)
            return "The blue cuff goes\nby. You still have\nthe pool photo.";
        return "The Regular pats\nthe green lining.\nA dry paper hiss.";
    }
    if (coat->place == LOC_DONATED)
        return "Under the radio,\nthe corner of 41\nhas curled brown.";
    if (is_rack(coat->place))
        return "The old coat hangs\nlow. Ivo lifts its\nhem off the floor.";
    if (coat->place >= LOC_HOME && coat->place < LOC_NESTED)
        return "You carried a coat\nup those stairs.\nIt's there still.";
    if (coat->place == LOC_RETURNED && coat->basis == BASIS_RELEASE)
        return "The long blue coat\nbrushes your knee.\n'Still fits, Ren.'";
    if (coat->place == LOC_RETURNED)
        return "The long blue coat\ngoes by. A button\nnow fills the gap.";
    return "Two ragged edges\nmeet in your hand.\nThe stubs match.";
}

/* Ren's five papers occupy consecutive pairs, each containing zero, one
   or two. The last answered paper supplies one of the first ten memories. */
static uint8_t memory_in_the_room(void) {
    uint16_t papers = world.ren_life;
    uint8_t pair = 0, memory = 0;
    if (filed_place()) return world.item[ITEM_REN_COAT].state >> 2;
    while (papers) {
        memory = pair + (papers & 3u);
        pair += 2;
        papers >>= 2;
    }
    if (memory) return memory;
    if (world.people_flags & BAND_VISIT) return BAND_NIGHT;
    if (world.people_flags & RIDE_VISIT) return BUS_RIDE;
    if (world.people_flags & PEA_VISIT) return PEA_SUPPER;
    if (world.campaign_flags & CAM_FLAG_PIER_VISITED) return PIER_WALK;
    if (world.campaign_flags & CAM_FLAG_ROOF_VISITED) return FIRST_ROOF;
    return 0;
}

static void hear_ticket(void) {
    audio_scene(filed_place() == TICKET_GLASS ? AUDIO_TICKET_GLASS : AUDIO_TICKET_POCKET);
}

void year_ticket_open(uint8_t resume) BANKED {
    choice = TICKET_LINING;
    page = resume && filed_place() ? PLACED : ARRIVAL;
    if (page == PLACED) hear_ticket();
    else audio_scene(AUDIO_HOME);
}

uint8_t year_ticket_filed(void) BANKED { return filed_place() != 0; }

uint8_t year_ticket_saved_art(void) BANKED {
    if (filed_place() == TICKET_LINING) return ART_YEAR_TICKET_POCKET;
    if (filed_place() == TICKET_GLASS) return ART_YEAR_TICKET_GLASS;
    return ART_YEAR_TICKET_HELD;
}

uint8_t year_ticket_art(void) BANKED {
    return page >= PLACED ? year_ticket_saved_art() : ART_YEAR_TICKET_HELD;
}

uint8_t year_ticket_input(uint8_t key) BANKED {
    if (page == IN_YOUR_HAND) {
        if (key & J_B) page = IN_THE_ROOM;
        else if (key & J_UP) choice = TICKET_LINING;
        else if (key & J_DOWN) choice = TICKET_GLASS;
        else if (key & J_A) {
            /* The coat's state is already serialized across all versions in
               which it exists. Remember this evening even if Ren opens the
               rest of the post later in the completed flat. */
            world.item[ITEM_REN_COAT].state = (memory_in_the_room() << 2) | choice;
            page = PLACED;
            hear_ticket();
            return TICKET_COMMITTED;
        }
    } else if (page == IN_THE_ROOM && (key & J_B)) page = ARRIVAL;
    else if (key & J_A) {
        if (page == LAST_LINE) return TICKET_FINISHED;
        if (page == IN_THE_ROOM && filed_place()) {
            page = PLACED;
            hear_ticket();
        } else ++page;
    }
    return TICKET_STAY;
}

void year_ticket_draw(void) BANKED {
    uint8_t alone = world.year_flags & IVO_ON_DESK;
    const char *line;
    accent_label(1, 0, page == LAST_LINE ? (alone ? "On the floor" : "At the counter") :
        page == ARRIVAL ? "Next Friday" : "The last ticket");
    if (page == IN_YOUR_HAND) {
        static const char *const options[] = {"Tuck into lining", "Slip under glass"};
        uint8_t i;
        accent_label(1, 12, "Your own No. 83");
        for (i = 0; i < 2; ++i) {
            if (choice == i + 1) focus_choice(0, 14 + i, 20, options[i]);
            else label(1, 14 + i, options[i]);
        }
        label(1, 17, "A PLACE    B BACK");
        return;
    }
    if (page == ARRIVAL) {
        accent_label(1, 12, alone ? "In line for a song" : "At work beside Ivo");
        line = at_the_counter();
    }
    else if (page == IN_THE_ROOM) line = memories[memory_in_the_room()];
    else if (page == PLACED) line = filed_place() == TICKET_LINING ?
        "Your thumb smooths\nthe paper over the\nold bus stop." :
        "One corner curls.\nHis thumb and your\nthumb flatten it.";
    else if (alone) line = filed_place() == TICKET_LINING ?
        "You shut your eyes\nfor a whole song.\nIvo has the door." :
        "Beyond the rail, a\nhand takes yours\nfor the slow one.";
    else line = filed_place() == TICKET_LINING ?
        "'Swap?' says Ivo.\nYou tear a ticket.\nHe takes a coat." :
        "Ivo taps the 83.\n'You mind it. I'll\nget us some tea.'";
    paragraph(page == ARRIVAL ? 13 : 12, 3, line);
    focus_command(16, page == ARRIVAL ? "Look round" :
        page == IN_THE_ROOM ? "Take out the slip" :
        page == PLACED ? (alone ? "Step inside" : "Open the door") : "End the night");
    if (page == IN_THE_ROOM) label(1, 17, "B BACK");
}
