#pragma bank 39

#include "home_notes.h"
#include "audio.h"
#include "campaign.h"
#include "render.h"
#include "ren_life.h"
#include "tea_map.h"
#include "year.h"
#include "visitors.h"
#include "world.h"

enum { REVIEW_NOTE, ELLA_NOTE, BUS_NOTE, SONG_NOTE, DEPOT_NOTE, ROOF_NOTE, PIER_NOTE, TEA_NOTE,
       PEAS_NOTE, RIDE_NOTE, FEES_NOTE, SLIPS_NOTE, MUG_NOTE, BELL_NOTE, LAST_NOTE, ROTA_NOTE,
       FERRY_PAPER, TRANSFER_PAPER, SET_LIST_PAPER };
enum { NOTE_INDEX, NOTE_OPEN, NOTE_DETAIL, NOTE_COUNT_IN };
enum { ART_FERRY_PAPER = 219, ART_TRANSFER_PAPER, ART_SET_LIST_PAPER,
       ART_FERRY_THUMB = 236, ART_TRANSFER_LIGHT, ART_COUNT_FROM_CASE };

typedef struct {
    const char *title, *text;
} Note;

static const Note notes[] = {
    [REVIEW_NOTE] = {"Review reminder", "Seven days, then\nreview the slip.\nIf you gave a day,\nleave it hanging."},
    [ELLA_NOTE] = {"Ella's words", "Let her finish.\nAsk when we're on\nour own. I can\ndo that."},
    [BUS_NOTE] = {"The last bus", "Under the ramp\nat Pier Two.\nThe puddle comes\nright to the curb."},
    [SONG_NOTE] = {"Low Water", "LOW WATER, in\npencil. The title\nbarely takes a\nline on the slip."},
    [DEPOT_NOTE] = {"Miri's depot", "By the old baths.\nIf there's a wait,\nask me for a tag.\n- Miri"},
    [ROOF_NOTE] = {"Mint on the roof", "Mint called Geoff.\nSmells like gum.\nThe rail was cold\nthrough my sleeve."},
    [PIER_NOTE] = {"Along the pier", "First bollard.\nThen the curb.\nHe knows every\nplace to stop."},
    [PEAS_NOTE] = {"Pea skins", "One sweet. One dry\nKit salts them in\nthe palm of her\nhand."},
    [RIDE_NOTE] = {"Ride with Kit", "Across the bridge\nthe top deck is\nlevel with the\nbedroom windows."},
    [FEES_NOTE] = {"The Late Fees", "June counted them\nin with the toe\nof one shoe. It's\non the record."},
    [SLIPS_NOTE] = {"Two half slips", "Sal has the loop.\nMin has the darn.\nSame address, two\nways to get in."},
    [MUG_NOTE] = {"The chipped cup", "A plant takes all\nthe room it gets.\nThis one started\nin a teaspoon."},
    [BELL_NOTE] = {"Her shop bell", "The shop's dark.\nThe same bell\nstill rings when\nI get to work."},
    [LAST_NOTE] = {"Ren's ticket", "One year. My slip\nis soft enough to\nfold round the\npoint of my key."},
    [TEA_NOTE] = {"Ella's pocket map", 0},
    [ROTA_NOTE] = {"Depot rota", "D183. Early turn.\nKIT, in Miri's\nhand. The T nearly\ncuts the carbon."},
    [FERRY_PAPER] = {"The ferry stencil", 0},
    [TRANSFER_PAPER] = {"Kit's transfer", 0},
    [SET_LIST_PAPER] = {"June's set list", 0},
};

typedef struct {
    const char *opening, *actions[2];
    uint8_t points[2][2];
} Paper;

static const Paper papers[] = {
    {"O for NORTH. Still\nin the brush roll.", {"Fit your thumb", "Rub the red edge"}, {{85, 55}, {117, 68}}},
    {"Kit sent a ticket.\nGood for one fox.", {"Count the holes", "Follow the fox"}, {{67, 66}, {115, 46}}},
    {"June sent the set.\nA heel on song 1.", {"Touch the tread", "Count May in"}, {{107, 39}, {78, 70}}},
};

static uint8_t entries[sizeof(notes) / sizeof(*notes)];
static uint8_t count, cursor, reading, in_post, action, beat;

void notes_open(void) BANKED {
    uint8_t flags = world.campaign_flags;
    count = cursor = reading = in_post = 0;
    if (world.people_flags & BAND_SEEN) entries[count++] = SET_LIST_PAPER;
    if (world.people_flags & RIDE_SEEN) entries[count++] = TRANSFER_PAPER;
    if (ren_post_brushstroke()) entries[count++] = FERRY_PAPER;
    if (dates[world.shift] >= 183) entries[count++] = ROTA_NOTE;
    entries[count++] = REVIEW_NOTE;
    if (world.service_flags & SERVICE_ELLA_HEARD) entries[count++] = ELLA_NOTE;
    if (flags & CAM_FLAG_BUS) entries[count++] = BUS_NOTE;
    if (flags & CAM_FLAG_RADIO) entries[count++] = SONG_NOTE;
    if (flags & CAM_FLAG_DEPOT_KNOWN) entries[count++] = DEPOT_NOTE;
    if (flags & CAM_FLAG_ROOF_VISITED) entries[count++] = ROOF_NOTE;
    if (flags & CAM_FLAG_PIER_VISITED) entries[count++] = PIER_NOTE;
    if (world.story_flags & MAP_POCKET) entries[count++] = TEA_NOTE;
    if (world.year_flags & TWO_SLIPS) entries[count++] = SLIPS_NOTE;
    if (world.people_flags & PEA_VISIT) entries[count++] = PEAS_NOTE;
    if (world.people_flags & RIDE_VISIT) entries[count++] = RIDE_NOTE;
    if (world.year_flags & MUG_AT_HOME) entries[count++] = MUG_NOTE;
    if (world.year_flags & BELL_AT_DOOR) entries[count++] = BELL_NOTE;
    if (world.people_flags & BAND_VISIT) entries[count++] = FEES_NOTE;
    if (world.shift == SHIFT_COUNT - 1 && world.phase == PHASE_COMPLETE) entries[count++] = LAST_NOTE;
}

static const char *paper_detail(uint8_t note) {
    if (note == FERRY_PAPER) {
        if (action) return ren_post_brushstroke() == 1 ?
            "A red hair comes\nfree. You wind it\nround a blue one." :
            "A thumbprint. Your\nblue thumb fits it\nridge for ridge.";
        switch (ren_post_stall_sign()) {
            case 1: return "Nell's new board\nlay still. Your\nthumb braced it.";
            case 2: return "You painted Nell's\nneedle eye without\na bridge of card.";
            default: return "Two thin bridges\nheld the middle O\nabove the water.";
        }
    }
    if (note == TRANSFER_PAPER) {
        if (action) return world.year_flags & KIT_CALLS ?
            "OLD BATHS by its\nnose. You hear Kit\ncall it out." :
            "Its tail runs off\nthe fare box. No\nroom to turn back.";
        return world.people_flags & RIDE_VISIT ?
            "Two holes touch.\nRight where Kit\nstopped for a fox." :
            "On the sill, one\nstreet lamp shines\nthrough two stops.";
    }
    if (action) return world.year_flags & OPEN_WINDOW ?
        "Out in the street\na man lifts both\nbags on beat four." :
        "After three, May\ntakes a breath.\nFour is all hers.";
    return world.people_flags & BAND_VISIT ?
        "One tread missing.\nJune's shoe stuck\nto the stage here." :
        "Three ridges. You\nheard them through\nthe pipe at home.";
}

static void handle_paper(uint8_t key, uint8_t note) {
    if (key & J_B) {
        reading = reading == NOTE_OPEN ? NOTE_INDEX : NOTE_OPEN;
    } else if (reading == NOTE_OPEN) {
        if (key & J_UP) action = 0;
        else if (key & J_DOWN) action = 1;
        else if (key & J_A) {
            beat = 0;
            reading = (note == SET_LIST_PAPER && action) ? NOTE_COUNT_IN : NOTE_DETAIL;
            audio_effect(SFX_PAPER);
        }
    } else if (key & J_A) {
        if (reading == NOTE_COUNT_IN) {
            audio_effect(SFX_PENCIL);
            if (++beat == 3) reading = NOTE_DETAIL;
        } else reading = NOTE_OPEN;
    }
}

uint8_t notes_input(uint8_t key) BANKED {
    if (in_post) {
        uint8_t result = ren_post_input(key);
        if (result != NOTES_EXIT) return result;
        /* Filing the brush roll can leave its stencil on the notes pile. */
        uint8_t old_count = count, old_cursor = cursor;
        notes_open();
        if (count == old_count) cursor = old_cursor;
    } else if (reading && entries[cursor] >= FERRY_PAPER) {
        handle_paper(key, entries[cursor]);
    } else if (!reading && (key & J_SELECT)) return NOTES_BOOK;
    else if (!reading && (key & J_RIGHT)) {
        ren_post_open();
        in_post = 1;
    } else if (key & J_B) {
        if (reading) reading = 0;
        else return NOTES_EXIT;
    } else if (key & J_A) {
        action = 0;
        reading = NOTE_OPEN;
    }
    else if (!reading && (key & J_DOWN) && cursor + 1 < count) ++cursor;
    else if (!reading && (key & J_UP) && cursor) --cursor;
    return NOTES_STAY;
}

uint8_t notes_art(void) BANKED {
    if (in_post) return ren_post_art();
    if (reading && entries[cursor] >= FERRY_PAPER) {
        uint8_t note = entries[cursor];
        if (reading != NOTE_OPEN) {
            if (note == FERRY_PAPER && !action) return ART_FERRY_THUMB;
            if (note == TRANSFER_PAPER && !action) return ART_TRANSFER_LIGHT;
            if (note == SET_LIST_PAPER && action) return ART_COUNT_FROM_CASE;
        }
        return ART_FERRY_PAPER + note - FERRY_PAPER;
    }
    return ART_FLAT_NOTES;
}

static void draw_paper(uint8_t note) {
    const Paper *paper = &papers[note - FERRY_PAPER];
    uint8_t i;
    accent_label(1, 0, notes[note].title);
    focus_marker(paper->points[action][0], paper->points[action][1]);
    if (reading == NOTE_OPEN) {
        paragraph(12, 2, paper->opening);
        for (i = 0; i < 2; ++i) {
            if (i == action) focus_choice(0, 14 + i, 20, paper->actions[i]);
            else label(1, 14 + i, paper->actions[i]);
        }
        label(1, 17, "A TRY      B NOTES");
    } else if (reading == NOTE_COUNT_IN) {
        static const char *const steps[] = {"Tap one", "Tap two", "Tap three"};
        paragraph(12, 3, "Tap on the case.\nGive May a whole\nbeat to breathe.");
        focus_command(16, steps[beat]);
        label(1, 17, "B PAPER");
    } else {
        paragraph(12, 3, paper_detail(note));
        focus_command(16, "Look again");
        label(1, 17, "B PAPER");
    }
}

void notes_draw(void) BANKED {
    uint8_t i;
    if (in_post) {
        ren_post_draw();
        return;
    }
    if (reading && entries[cursor] >= FERRY_PAPER) {
        draw_paper(entries[cursor]);
        return;
    }
    accent_label(1, 0, "FLAT / NOTES");
    if (reading) {
        const Note *note = &notes[entries[cursor]];
        accent_label(1, 6, note->title);
        rule(7);
        if (entries[cursor] == TEA_NOTE) {
            paragraph(9, 3, world.story_flags & MAP_FISH ?
                "Fish on a bicycle.\nFollow its nose.\nKit opens at five." :
                "Down Anchor Lane.\nPast the bent A.\nKit opens at five.");
            if (world.story_flags & MAP_TEA_ORDER)
                label(1, 12, world.story_flags & MAP_SUGAR ? "Two sugar cubes." : "A solid black cup.");
        } else if (entries[cursor] == ROTA_NOTE && dates[world.shift] >= 323) {
            paragraph(9, 4, world.year_flags & TAPPED_GLASS ?
                "D323. One for Ren.\nThree rings touch.\nA grain of sugar\nsticks to the T." :
                "D323. Last run.\nMiri signs out.\nKit's thumb holds\nthe carbon flat.");
        } else paragraph(9, 6, note->text);
        label(1, 17, "B NOTES");
    } else {
        uint8_t top = cursor < 9 ? 0 : cursor - 8;
        accent_label(1, 3, ren_post_waiting() ? "RIGHT  New post" : "RIGHT  Ren's post");
        accent_label(1, 4, "SEL    Workbook");
        for (i = top; i < count && i < top + 9; ++i) {
            const char *title = notes[entries[i]].title;
            if (i == cursor) focus_choice(1, 6 + i - top, 18, title);
            else label(2, 6 + i - top, title);
        }
        label(1, 17, "A READ      B FLAT");
    }
}
