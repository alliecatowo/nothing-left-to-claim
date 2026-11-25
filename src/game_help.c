#pragma bank 30

#include "game_help.h"
#include "belongings.h"
#include "campaign_runtime.h"
#include "ledger_ui.h"
#include "world.h"
#include "year.h"
#include "matinee.h"
#include "home_radio.h"
#include "render.h"
#include "ren_life.h"
#include <string.h>

void draw_title_choices(uint8_t cursor, uint8_t has_save) BANKED {
    if (!cursor) focus_choice(1, 14, 18, "Begin shift");
    else label(2, 14, "Begin shift");
    if (has_save) {
        if (cursor) focus_choice(1, 15, 18, "Return to work");
        else label(2, 15, "Return to work");
    }
}

static const char *shift_weekday(uint16_t day) {
    static const char *const days[] = {"Fri", "Sat", "Sun", "Mon", "Tue", "Wed", "Thu"};
    return days[(day - 1) % 7];
}

void draw_day_number(uint8_t x, uint8_t y, uint16_t day) BANKED {
    if (day >= 100) {
        marker(x, y, '0' + day / 100);
        ++x;
    }
    number(x, y, day % 100);
}

void draw_status_bar(uint8_t visit_scene, uint8_t working, uint8_t morning) BANKED {
    if (visit_scene) {
        accent_label(1, 0, visit_scene == YEAR_BUS_RIDE ? "KIT'S NIGHT BUS" :
            visit_scene == YEAR_LATE_FEES ? "THE LATE FEES" :
            (visit_scene == CAM_ROOF_INVITE || visit_scene == YEAR_PEA_SUPPER) ? "VESPER / ROOFTOP" : "VESPER / PIER TWO");
    } else if (working) {
        accent_label(1, 0, "HERE, FOR NOW");
        if (morning) label(15, 0, "DAWN");
        else {
            label(15, 0, "D");
            draw_day_number(17, 0, dates[world.shift]);
        }
    } else {
        accent_label(1, 0, "VESPER / HOME");
        draw_day_number(16, 0, dates[world.shift]);
    }
}

static const char *closing_action(void) {
    switch (world.closing) {
        case 0: return "Count the tickets";
        case 1:
            if (world.shift < FIRST_CHAPTER_SHIFTS) return maintenance[world.shift].action;
            campaign_prepare_maintenance();
            return campaign_title;
        case 2: return "Review the rack";
        case 3: return closing_crate_count() ? "Send crate, lights" : "Switch off lights";
        default: return "Go home";
    }
}

void draw_closing_action(void) BANKED {
    accent_label(1, 12, "CLOSING");
    focus_command(14, closing_action());
    if (world.closing == 3 && closing_crate_count()) label(1, 16, "Crate leaves now");
}

static void shift_heading(uint16_t day) {
    accent_label(0, 0, "SHIFT");
    number(6, 0, world.shift + 1);
    marker(8, 0, '/');
    number(9, 0, SHIFT_COUNT);
    label(12, 0, shift_weekday(day));
    marker(16, 0, 'D');
    draw_day_number(day < 100 ? 18 : 17, 0, day);
}

void draw_intro(uint8_t inside) BANKED {
    shift_heading(1);
    if (inside) {
        accent_label(1, 12, "THE COAT CHECK");
        label(1, 13, "The cleaner slides");
        label(1, 14, "the ledger over.");
        label(1, 15, "One slip per group.");
        focus_command(16, "Open the counter");
    } else {
        accent_label(1, 12, "REN'S FIRST SHIFT");
        label(1, 14, "The key's yours");
        label(1, 15, "until dawn.");
        focus_command(16, "Go downstairs");
    }
    label(1, 17, "B SKIP   START HELP");
}

void draw_plain_item(uint8_t id) BANKED {
    static const char *const observations[] = {
        "Two coat buttons\nhave left dents in\nthe soft collar.",
        "The pale strip on\neach sleeve shines\nwhen you turn it.",
        "Rain beads on the\ncollar. The cloth\nunder it is dry.",
        "Two bows hold the\nstems. One loop is\ntwice as long.",
    };
    paragraph(12, 3, observations[id - ITEM_ELLA_COAT]);
}

void draw_shift_date(void) BANKED {
    static const char *const arrivals[] = {
        "One tube stays\ndark.",
        "Someone relabeled\nthe little tray.",
        "The side door\nopens quietly.",
        "A square of felt\nwaits by the tray.",
        "A draft lifts the\ncorner of a slip.",
        "A bus notice went\nup by the door.",
        "The grille's warm.\nThe vent is fixed.",
        "The old price\nshows through.",
        "The landing smells\nof fresh paint.",
        "Someone wiped the\nrail clean.",
        "You try your key.\nIt still turns.",
        "A poster on the\ndoor says MATINEE.",
        "A bell waits on\nthe ticket desk.",
        "A queue in aprons\nturns the corner.",
    };
    uint16_t day = dates[world.shift];
    uint8_t gap = day - dates[world.shift - 1];
    shift_heading(day);
    if (gap < 10) accent_marker(1, 12, '0' + gap);
    else number(1, 12, gap);
    accent_label(gap < 10 ? 3 : 4, 12, gap == 1 ? "DAY LATER" : "DAYS LATER");
    if (world.shift <= sizeof(arrivals) / sizeof(arrivals[0])) paragraph(13, 2, arrivals[world.shift - 1]);
    else {
        char arrival[40];
        year_arrival(world.shift, arrival);
        paragraph(13, 2, arrival);
    }
    focus_command(16, "Open the counter");
    label(1, 17, "START MENU");
}

void draw_counter_clock(void) BANKED {
    uint16_t day = dates[world.shift];
    uint16_t time;
    if (world.shift >= MATINEE_FIRST_SHIFT && world.shift <= MATINEE_LAST_SHIFT)
        time = 340u + world.beat * 9u;
    else if (world.shift >= YEAR_FIRST_SHIFT) time = 1380u + world.beat * 27u;
    else time = (1380u + world.shift * 13u) % 1440u + world.beat * 27u;
    if (time >= 1440u) {
        time -= 1440u;
        ++day;
    }
    label(1, 16, shift_weekday(day));
    number(5, 16, time / 60);
    marker(7, 16, ':');
    number(8, 16, time % 60);
}

static void help_hooks(uint8_t pickup) {
    focus_choice(1, 7, 8, pickup ? "A1*" : "A1");
    focus_band(1, 8, 8);
    focus_label(3, 8, pickup ? "RC" : "--");
    if (pickup) {
        item_icon(6, 8, ITEM_FLOWER_COAT);
        accent_label(3, 9, "11");
    }
    label(12, 7, "A2");
    label(12, 8, "BG");
    item_icon(15, 8, ITEM_BURGUNDY);
    label(12, 9, "12");
}

void draw_help(uint8_t page) BANKED {
    static const char *const topics[] = {"CHECK IN", "RETURN", "GO HOME"};
    accent_label(1, 0, "HOW TO PLAY");
    marker(16, 0, '1' + page);
    label(17, 0, "/3");
    rule(1);
    focus_band(0, 3, 20);
    focus_label(1, 3, topics[page]);
    if (!page) {
        label(1, 5, "A picks empty hook.");
        label(1, 6, "Next hook lights up");
        help_hooks(0);
        label(1, 11, "After the last pick");
        label(1, 12, "A again confirms.");
        label(1, 14, "D-pad moves focus.");
        label(1, 15, "B undoes a pick.");
    } else if (page == 1) {
        label(1, 5, "A picks each * hook");
        help_hooks(1);
        label(1, 11, "A confirms pickup.");
        label(1, 12, "Select examines.");
        label(1, 13, "At the counter,");
        label(1, 14, "B opens work log.");
        label(1, 16, "START > Workbook");
    } else {
        label(1, 5, "Open Items to move.");
        item_icon(3, 8, ITEM_UMBRELLA);
        accent_label(5, 8, "START > BAG");
        label(1, 11, "Pack what you owe.");
        label(1, 12, "Sleep ends a day.");
        label(1, 14, "Work and home save.");
        label(1, 15, "New post in Notes.");
    }
    accent_label(1, 17, page == HELP_PAGES - 1 ? "A DONE    B CLOSE" : "A NEXT    B CLOSE");
}

void draw_counter_action(uint8_t beat) BANKED {
    const char *action;
    switch (beat) {
        case BEAT_MATINEE_SOUND: action = "Play the door call"; break;
        case BEAT_INTAKE: action = "CHECK IN ITEMS"; break;
        case BEAT_RETURN:
        case BEAT_ELLA_BLUE_RETURN:
        case BEAT_CAMPAIGN_CLAIM: action = "HANDLE A PICKUP"; break;
        case BEAT_JACKET_LOST: action = "VERIFY A LOST SLIP"; break;
        case BEAT_ELLA_ROSE_HOLD:
        case BEAT_ELLA_BLUE_HOLD:
        case BEAT_ELLA_ROSE_REVIEW:
        case BEAT_ROSE_CONFLICT: action = "DISCUSS A HOLD"; break;
        case BEAT_ORNAMENT_REVIEW:
        case BEAT_CAMPAIGN_REVIEW: action = "REVIEW THE ITEM"; break;
        default: action = "HEAR THEM OUT"; break;
    }
    focus_command(14, action);
}

typedef struct {
    const char *caption;
    const char *text;
} Ending;

enum {
    END_CUP, END_PINK_ABSENT, END_USUAL_BLUE, END_ORNAMENT_DONATED,
    END_ORNAMENT_SILL, END_ORNAMENT_STORED, END_ORNAMENT_HELD,
    END_COAT_HELD, END_COAT_DONATED, END_COAT_RETAINED, END_COAT_HANDOFF, END_COAT_PICKUP, END_DANCE, END_DESK
};

static const Ending endings[] = {
    [END_DANCE] = {"Chalk on your shoe", "You kick off one\nshoe. A chalk mark\narcs on the floor."},
    [END_DESK] = {"Two on the bench", "You left the desk\nwarm. At home you\npull up a chair."},
    [END_CUP] = {"The cup cools", "The cup is warm\nfor a while.\nYou leave it out."},
    [END_PINK_ABSENT] = {"Blue on the wall", "Where the pink\nlight once fell,\nthe wall is plain."},
    [END_USUAL_BLUE] = {"The usual blue", "On the wall,\nthe morning light\nis its usual blue."},
    [END_ORNAMENT_DONATED] = {"Tape on your cuff", "The tape from the\ncrate snags on\nyour cuff."},
    [END_ORNAMENT_SILL] = {"Pink at the sill", "Pink moves over\nthe sill. You let\nthe cup cool."},
    [END_ORNAMENT_STORED] = {"Pink put away", "The glass makes\na small sound as\nyou put it away."},
    [END_ORNAMENT_HELD] = {"A note for Friday", "On the back of\nyour work ticket,\nyou write:\nPink glass."},
    [END_COAT_HELD] = {"One coat on hold", "The coat stays on\nits hook. Outside,\nthe first bus."},
    [END_COAT_DONATED] = {"A folded ticket", "You leave the\ncoat's old ticket\nunder the radio."},
    [END_COAT_RETAINED] = {"Night air", "The long coat has\nbrought the night\nair inside."},
    [END_COAT_HANDOFF] = {"The door latch", "The latch catches.\nNothing trails\nthrough it."},
    [END_COAT_PICKUP] = {"The first bus", "The first bus\npulls away. At the\nstop, one bench."},
};

static const Ending *home_ending(void) {
    const Object *item;
    if (world.shift >= MATINEE_FIRST_SHIFT) return &endings[world.matinee_flags & MAT_DANCE ? END_DANCE : END_DESK];
    if (world.shift < FIRST_CHAPTER_SHIFTS) {
        item = &world.item[ITEM_ORNAMENT];
        if (item->place == LOC_RETURNED)
            return &endings[world.flags & FLAG_PINK_SEEN ? END_PINK_ABSENT : END_USUAL_BLUE];
        if (item->place == LOC_DONATED) return &endings[END_ORNAMENT_DONATED];
        if (item->place == LOC_HOME) return &endings[END_ORNAMENT_SILL];
        if (item->place > LOC_HOME && item->place < LOC_NESTED) return &endings[END_ORNAMENT_STORED];
        if (is_rack(item->place)) return &endings[END_ORNAMENT_HELD];
    } else {
        item = &world.item[ITEM_LONG_COAT];
        if (is_rack(item->place)) return &endings[END_COAT_HELD];
        if (item->place == LOC_DONATED) return &endings[END_COAT_DONATED];
        if (item->place >= LOC_HOME && item->place < LOC_NESTED) return &endings[END_COAT_RETAINED];
        if (item->place == LOC_RETURNED)
            return &endings[item->basis == BASIS_RELEASE ? END_COAT_HANDOFF : END_COAT_PICKUP];
    }
    return &endings[END_CUP];
}

void prepare_home_ending(Message *out, char *text) BANKED {
    out->speaker = SP_NONE;
    out->text = text;
    if (world.shift == SHIFT_COUNT - 1) { year_ending(out, text); return; }
    strcpy(text, home_ending()->text);
}

void draw_complete_actions(uint8_t cursor, uint8_t next_chapter) BANKED {
    uint8_t i;
    static const char *const between[] = {"Next chapter", "Watch the dawn", "Stay in the flat"};
    static const char *const final[] = {"Stay in the flat", "Watch the dawn", "Ticket history"};
    static const char *const matinee[] = {"Play the matinee", "Stay in the flat", "Ticket history"};
    static const char *const keepsake[] = {"Stay in the flat", "Play the door call", "Ticket history"};
    static const char *const year[] = {"Work next Friday", "Play the door call", "Stay in the flat"};
    static const char *const year_quiet[] = {"Work next Friday", "Watch the dawn", "Stay in the flat"};
    const char *const *choices = world.shift == MATINEE_FIRST_SHIFT - 1 ? matinee : world.shift == MATINEE_LAST_SHIFT ? (world.matinee_cue ? year : year_quiet) : next_chapter ? between : world.matinee_cue ? keepsake : final;
    label(1, 12, world.shift == SHIFT_COUNT - 1 ? "A year at the door" : home_ending()->caption);
    accent_label(1, 13, next_chapter ? "CHAPTER COMPLETE" : "CAMPAIGN COMPLETE");
    for (i = 0; i < 3; ++i) {
        if (i == cursor) focus_choice(1, 14 + i, 18, choices[i]);
        else label(2, 14 + i, choices[i]);
    }
    label(1, 17, "A CHOOSE    B TITLE");
}

void draw_flat_actions(uint8_t focus, uint8_t invite) BANKED {
    static const char *const actions[] = {
        "Make tea", "Look out", "Plant", "Radio", "Items", "Sleep", "Notes", "Tickets"
    };
    static const char *const descriptions[] = {
        "Fill the kettle.", "Watch the dawn.", "Check the leaves.",
        "", "Move or pack items.", "", "Ren's post & notes", "Read the work log."
    };
    uint8_t i, x, y, radio = world.radio_station;
    uint8_t post_waiting = ren_post_waiting();
    for (i = 0; i < 8; ++i) {
        const char *action = i == 5 && world.phase == PHASE_COMPLETE ? "Ending" :
            i == 7 && invite ? "Go out" : actions[i];
        x = 1 + (i & 1) * 10;
        y = 12 + (i >> 1);
        if (i == focus) focus_choice(x - 1, y, 10, action);
        else label(x, y, action);
        if (i == 6 && post_waiting) {
            if (i == focus) focus_label(7, y, "NEW");
            else accent_label(7, y, "NEW");
        }
    }
    if (focus == 5 && world.phase == PHASE_COMPLETE) label(1, 16, "Back to the ending");
    else if ((focus == 4 || focus == 5) && world.promises)
        label(1, 16, world.shift < FIRST_CHAPTER_SHIFTS - 1 ? "Return after day 15" :
            packing_needed() ? "Pack before sleep." : "Sleep to hand off.");
    else if (focus == 4 && belongings_first_slot() == NO_ITEM) label(1, 16, "Nothing stored yet.");
    else if (focus == 5) {
        if (chapter_ends(world.shift)) label(1, 16, "Finish the chapter.");
        else {
            uint16_t next = dates[world.shift + 1];
            label(1, 16, "Next shift");
            label(12, 16, shift_weekday(next));
            draw_day_number(16, 16, next);
        }
    }
    else if (focus == 3)
        label(1, 16, radio == RADIO_TAPE ? "Cassette playing" : radio ? radio_stations[radio] : "Radio is off");
    else if (focus == 6 && post_waiting) label(1, 16, "New post for Ren.");
    else if (focus == 7 && invite) label(1, 16, "An invitation.");
    else label(1, 16, descriptions[focus]);
    label(1, 17, world.phase == PHASE_COMPLETE ? "A USE SEL LOG B END" :
        invite ? "A USE   SEL INVITE" : "A USE      SEL LOG");
}
