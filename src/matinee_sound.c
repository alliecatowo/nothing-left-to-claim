#pragma bank 17

#include "matinee.h"
#include "audio.h"
#include "render.h"
#include "world.h"

/* The written call is three base-three digits plus one. Zero is an empty card. */
static uint8_t score[3], count, instrument, player, audition_delay, audition[3], aud_count;
static const char *const names[] = {"Bell", "Punch", "Zip"};
static const char *const add[] = {"Add bell", "Add punch", "Add zip"};
static const uint8_t sounds[] = {SFX_BELL, SFX_TICKET, SFX_ZIPPER};

static uint8_t performance(void) { return world.shift == MATINEE_LAST_SHIFT; }

static uint8_t encoded(void) {
    return 1 + score[0] * 9 + score[1] * 3 + score[2];
}

static void read_call(uint8_t *dest) {
    uint8_t cue = world.matinee_cue ? world.matinee_cue - 1 : 0;
    dest[0] = cue / 9;
    dest[1] = cue / 3 % 3;
    dest[2] = cue % 3;
}

static void listen(const uint8_t *source, uint8_t length) {
    uint8_t i;
    for (i = 0; i < length; ++i) audition[i] = source[i];
    aud_count = length;
    player = 0;
    audition_delay = 28;
    audio_effect(sounds[audition[0]]);
}

void matinee_sound_open(void) BANKED {
    count = instrument = player = audition_delay = aud_count = 0;
    if (world.phase == PHASE_COMPLETE) {
        read_call(score);
        count = 3;
        listen(score, count);
    }
}

uint8_t matinee_sound_input(uint8_t key) BANKED {
    if (world.phase == PHASE_COMPLETE) {
        if (key & J_B) return MAT_BACK;
        if (key & (J_A | J_SELECT)) listen(score, count);
        return MAT_EDIT;
    }
    if (aud_count) {
        if (key & J_B) aud_count = 0;
        return MAT_EDIT;
    }
    if (key & J_B) {
        if (!count) return MAT_BACK;
        instrument = score[--count];
    } else if (key & J_SELECT) {
        if (count) listen(score, count);
        else if (performance() && world.matinee_cue) {
            read_call(score);
            listen(score, 3);
        } else audio_effect(sounds[instrument]);
    } else if (key & J_A) {
        if (count == 3) {
            if (performance() && world.matinee_cue != encoded()) world.matinee_flags |= MAT_NEW_CALL;
            world.matinee_cue = encoded();
            return MAT_DONE;
        }
        score[count++] = instrument;
        audio_effect(sounds[instrument]);
    } else if (count < 3) {
        if (key & J_LEFT) instrument = (instrument + 2) % 3;
        else if (key & J_RIGHT) instrument = (instrument + 1) % 3;
    }
    return MAT_EDIT;
}

uint8_t matinee_sound_tick(void) BANKED {
    if (!aud_count || --audition_delay) return 0;
    if (++player == aud_count) aud_count = 0;
    else {
        audition_delay = 28;
        audio_effect(sounds[audition[player]]);
    }
    return 1;
}

static void score_row(uint8_t row, const uint8_t *notes, uint8_t length, uint8_t playing) {
    uint8_t i;
    for (i = 0; i < 3; ++i) {
        uint8_t x = 1 + i * 6;
        if (i >= length) label(x, row, "___");
        else if (playing && i == player) {
            focus_band(x, row, 5);
            focus_label(x, row, names[notes[i]]);
        } else label(x, row, names[notes[i]]);
    }
}

void matinee_sound_draw(void) BANKED {
    uint8_t previous[3];
    static const uint8_t marker_x[] = {10, 60, 118};
    if (aud_count || (world.phase != PHASE_COMPLETE && count < 3))
        focus_marker(marker_x[aud_count ? audition[player] : instrument], 86);
    if (world.phase == PHASE_COMPLETE) {
        accent_label(1, 0, "MATINEE / KEEPSAKE");
        label(1, 12, "The call you played");
        score_row(14, score, 3, aud_count);
        focus_command(16, "Play again");
        label(1, 17, "B BACK");
        return;
    }
    accent_label(1, 0, performance() ? "MATINEE / DOORS" : "MATINEE / PRACTICE");
    if (performance() && world.matinee_cue) {
        accent_label(1, 12, "LAST WEEK");
        read_call(previous);
        score_row(13, previous, 3, 0);
    } else label(1, 13, "Choose three sounds");
    if (!aud_count && count < 3) accent_label(12, 12, "<> PICK");
    accent_label(1, 14, aud_count ? "LISTEN" : "YOUR CALL");
    score_row(15, aud_count ? audition : score, aud_count ? aud_count : count, aud_count);
    if (aud_count) {
        label(1, 17, "B STOP");
        return;
    }
    focus_command(16, count == 3 ? (performance() ? "Open the doors" : "Keep this call") : add[instrument]);
    label(1, 17, count ? "B UNDO    SEL HEAR" : "B BACK  SEL LISTEN");
}
