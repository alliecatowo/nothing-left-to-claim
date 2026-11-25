#include <gb/gb.h>
#include <gb/hardware.h>

#include "audio.h"
#include "content.h"

#pragma bank 36

enum {
    STEP_FRAMES = 7,
    ROOF_STEP_FRAMES = 11,
    PIER_STEP_FRAMES = 14,
    MATINEE_STEP_FRAMES = 12,
    MATINEE_STEPS = 48,
    SHORT_CODA_STEPS = 24,
    YEAR_STEP_FRAMES = 9,
    YEAR_END_STEPS = 36,
    YEAR_LAST_WEEK = 38,
    DOOR_FRAMES = 62,
    DOOR_TAIL_FRAMES = 22,
    FOUR_BARS = 64,
    EFFECT_PULSE = 1,
    EFFECT_NOISE = 2
};

/* Periods for the two pulse channels and the wave channel's bass register. */
enum {
    P_G3 = 1379, P_A3 = 1452, P_B3 = 1517, P_C4 = 1547, P_D4 = 1602,
    P_E4 = 1650, P_F4 = 1673, P_FS4 = 1694, P_G4 = 1714, P_A4 = 1750, P_B4 = 1783,
    P_C5 = 1798, P_D5 = 1825, P_E5 = 1849, P_F5 = 1860, P_G5 = 1881, P_A5 = 1899,
    P_CS5 = 1812, P_FS5 = 1871, P_B5 = 1915, P_D6 = 1936, P_E6 = 1949,
    W_D2 = 1155, W_E2 = 1253, W_G2 = 1379, W_A2 = 1452, W_B2 = 1517,
    W_FS2 = 1339, W_C3 = 1547, W_D3 = 1602
};

enum Percussion { REST, FLOOR, RIM, TICK, BRUSH, CLAP };
enum Duty { THIN_PULSE = 0x00, QUARTER_PULSE = 0x40, HALF_PULSE = 0x80 };

typedef struct {
    uint16_t bass;
    uint8_t beat;
    uint16_t phrase;
} MusicStep;

/* Through the Ceiling. Four bars of sixteenth notes, about 128 BPM.
 * Zero bass and phrase entries leave room for the last pluck to decay.
 */
static const MusicStep club[FOUR_BARS] = {
    /* Em */
    { W_E2, FLOOR, 0 },    { 0, REST, 0 }, { 0, TICK, 0 },    { W_E2, REST, 0 },
    { 0, RIM, P_E4 },      { 0, REST, 0 }, { W_G2, TICK, 0 }, { 0, REST, 0 },
    { W_E2, FLOOR, 0 },    { 0, REST, 0 }, { 0, TICK, P_G4 }, { W_B2, REST, 0 },
    { 0, RIM, 0 },         { 0, REST, P_A4 }, { W_G2, TICK, 0 }, { 0, REST, 0 },
    /* Am */
    { W_A2, FLOOR, 0 },    { 0, REST, 0 }, { 0, TICK, 0 },    { W_A2, REST, 0 },
    { 0, RIM, P_B4 },      { 0, REST, 0 }, { W_E2, TICK, 0 }, { 0, REST, 0 },
    { W_A2, FLOOR, 0 },    { 0, REST, 0 }, { 0, TICK, P_G4 }, { W_B2, TICK, 0 },
    { 0, RIM, 0 },         { 0, REST, 0 }, { W_D3, TICK, P_E4 }, { 0, REST, 0 },
    /* G6 */
    { W_G2, FLOOR, 0 },    { 0, REST, 0 }, { 0, TICK, 0 },    { W_G2, REST, 0 },
    { 0, RIM, P_D5 },      { 0, REST, 0 }, { W_B2, TICK, 0 }, { 0, REST, 0 },
    { W_G2, FLOOR, 0 },    { 0, REST, 0 }, { 0, TICK, P_B4 }, { W_D3, REST, 0 },
    { 0, RIM, 0 },         { 0, REST, P_A4 }, { W_B2, TICK, 0 }, { 0, REST, 0 },
    /* Em(add9) */
    { W_E2, FLOOR, 0 },    { 0, REST, 0 }, { 0, TICK, 0 },    { W_E2, REST, 0 },
    { 0, RIM, P_G4 },      { 0, REST, 0 }, { W_G2, TICK, 0 }, { 0, REST, 0 },
    { W_E2, FLOOR, 0 },    { 0, REST, 0 }, { 0, TICK, P_E4 }, { W_B2, REST, 0 },
    { 0, RIM, 0 },         { 0, REST, 0 }, { 0, TICK, 0 },    { 0, TICK, 0 }
};

/* Low Water. The stage's late set uses the same tempo, with a
 * descending answer across the bar and a lower D–G–C–D bass progression.
 */
static const MusicStep late_club[FOUR_BARS] = {
    /* Dm9 */
    { W_D2, FLOOR, 0 },    { 0, REST, 0 }, { 0, TICK, P_A4 }, { W_D2, REST, 0 },
    { 0, RIM, 0 },         { 0, REST, 0 }, { W_A2, TICK, P_F4 }, { 0, REST, 0 },
    { W_D2, FLOOR, 0 },    { 0, REST, P_E4 }, { 0, TICK, 0 }, { W_D2, REST, 0 },
    { 0, RIM, P_D4 },      { 0, REST, 0 }, { W_C3, TICK, 0 }, { 0, TICK, 0 },
    /* G6 */
    { W_G2, FLOOR, 0 },    { 0, REST, 0 }, { W_G2, TICK, P_B4 }, { 0, REST, 0 },
    { 0, RIM, 0 },         { 0, REST, P_A4 }, { W_B2, TICK, 0 }, { 0, REST, 0 },
    { W_G2, FLOOR, P_G4 }, { 0, REST, 0 }, { 0, TICK, 0 }, { W_D3, REST, P_E4 },
    { 0, RIM, 0 },         { 0, REST, 0 }, { W_G2, TICK, 0 }, { 0, REST, 0 },
    /* Cmaj7 */
    { W_C3, FLOOR, 0 },    { 0, REST, P_E4 }, { 0, TICK, 0 }, { W_G2, REST, 0 },
    { 0, RIM, P_G4 },      { 0, REST, 0 }, { W_C3, TICK, 0 }, { 0, REST, P_C5 },
    { W_C3, FLOOR, 0 },    { 0, REST, 0 }, { 0, TICK, P_B4 }, { W_G2, REST, 0 },
    { 0, RIM, 0 },         { 0, REST, P_A4 }, { W_C3, TICK, 0 }, { 0, REST, 0 },
    /* Dm */
    { W_D2, FLOOR, 0 },    { 0, REST, 0 }, { W_D2, TICK, P_F4 }, { 0, REST, 0 },
    { 0, RIM, P_E4 },      { 0, REST, 0 }, { W_A2, TICK, 0 }, { 0, REST, 0 },
    { W_D2, FLOOR, P_D4 }, { 0, REST, 0 }, { 0, TICK, 0 }, { W_D2, TICK, 0 },
    { 0, RIM, 0 },         { 0, REST, 0 }, { 0, TICK, 0 }, { 0, REST, 0 }
};

/* Through the Ceiling moves through B minor and back to E. The pickup to
 * the last bar answers the lead that was barely audible in the first bar.
 */
static const MusicStep early_bridge[FOUR_BARS * 2] = {
    /* Bm7 */
    { W_B2, FLOOR, P_FS4 }, { 0, REST, 0 }, { 0, TICK, 0 },   { W_B2, BRUSH, P_A4 },
    { 0, CLAP, 0 },        { 0, REST, P_B4 }, { W_D3, TICK, 0 }, { 0, REST, 0 },
    { W_B2, FLOOR, P_D5 }, { 0, REST, 0 }, { 0, TICK, 0 }, { W_A2, REST, P_C5 },
    { 0, RIM, 0 },         { 0, BRUSH, P_B4 }, { W_B2, TICK, 0 }, { 0, REST, 0 },
    /* Am7 */
    { W_A2, FLOOR, 0 }, { 0, REST, 0 },  { W_E2, TICK, P_A4 }, { 0, REST, 0 },
    { 0, CLAP, 0 },     { W_A2, REST, P_C5 }, { 0, BRUSH, 0 }, { W_G2, REST, 0 },
    { W_A2, FLOOR, P_E5 }, { 0, REST, 0 }, { 0, TICK, P_D5 }, { W_A2, REST, 0 },
    { 0, RIM, 0 },     { 0, REST, P_C5 }, { W_B2, TICK, 0 }, { 0, BRUSH, 0 },
    /* G6 */
    { W_G2, FLOOR, P_B4 }, { 0, REST, 0 }, { W_G2, TICK, 0 }, { 0, BRUSH, 0 },
    { 0, CLAP, P_D5 },     { 0, REST, 0 }, { W_D3, TICK, P_E5 }, { 0, REST, 0 },
    { W_G2, FLOOR, P_G5 }, { 0, REST, 0 }, { 0, TICK, 0 }, { W_B2, BRUSH, P_E5 },
    { 0, RIM, 0 },      { 0, REST, 0 }, { W_D3, TICK, P_D5 }, { 0, REST, 0 },
    /* Em9 */
    { W_E2, FLOOR, P_B4 }, { 0, REST, 0 }, { 0, TICK, 0 }, { W_E2, REST, P_FS4 },
    { 0, RIM, 0 },        { 0, REST, 0 }, { W_G2, TICK, P_G4 }, { 0, BRUSH, 0 },
    { W_E2, FLOOR, P_E4 }, { 0, REST, 0 }, { 0, TICK, 0 }, { W_B2, REST, 0 },
    { 0, RIM, P_B3 },     { 0, REST, 0 }, { 0, BRUSH, P_E4 }, { 0, REST, 0 },
    /* Em over repeated E */
    { W_E2, FLOOR, 0 }, { 0, REST, 0 }, { W_E2, TICK, P_E4 }, { 0, REST, 0 },
    { 0, RIM, 0 },      { W_G2, BRUSH, P_G4 }, { 0, TICK, 0 }, { W_E2, REST, 0 },
    { W_E2, FLOOR, P_B4 }, { 0, REST, 0 }, { W_B2, TICK, 0 }, { 0, REST, P_A4 },
    { 0, CLAP, 0 },     { 0, REST, 0 }, { W_E2, TICK, P_G4 }, { 0, REST, 0 },
    /* A minor, a short double kick */
    { W_A2, FLOOR, 0 }, { 0, REST, 0 }, { W_E2, TICK, P_A4 }, { 0, REST, 0 },
    { 0, RIM, 0 },      { W_A2, BRUSH, P_B4 }, { 0, TICK, 0 }, { W_A2, FLOOR, 0 },
    { W_A2, FLOOR, P_C5 }, { 0, REST, 0 }, { 0, TICK, P_A4 }, { W_E2, REST, 0 },
    { 0, CLAP, 0 },     { 0, REST, P_G4 }, { W_G2, TICK, 0 }, { 0, REST, 0 },
    /* D over A */
    { W_A2, FLOOR, P_FS4 }, { 0, REST, 0 }, { W_D3, TICK, 0 }, { 0, REST, 0 },
    { 0, RIM, P_A4 },   { 0, REST, 0 }, { W_A2, TICK, P_D5 }, { 0, BRUSH, 0 },
    { W_D3, FLOOR, 0 }, { 0, REST, P_B4 }, { 0, TICK, 0 }, { W_A2, REST, 0 },
    { 0, RIM, 0 },      { 0, REST, P_A4 }, { W_B2, TICK, 0 }, { 0, REST, 0 },
    /* E outro leaves a whole beat of room before the loop */
    { W_E2, FLOOR, P_G4 }, { 0, REST, 0 }, { 0, TICK, 0 }, { W_B2, REST, 0 },
    { 0, RIM, P_E4 }, { 0, REST, 0 }, { W_E2, BRUSH, 0 }, { 0, REST, 0 },
    { W_E2, FLOOR, P_B3 }, { 0, REST, 0 }, { 0, TICK, 0 }, { 0, REST, P_E4 },
    { 0, REST, 0 }, { 0, REST, 0 }, { 0, REST, 0 }, { 0, REST, 0 }
};

/* Low Water shifts the weight to C and holds a D pedal beneath the brighter
 * lift. The busier passage has two answering voices and noisier offbeats.
 */
static const MusicStep late_bridge[FOUR_BARS * 2] = {
    /* Cmaj7 */
    { W_C3, FLOOR, P_G4 }, { 0, REST, 0 }, { W_C3, TICK, 0 }, { 0, BRUSH, P_B4 },
    { 0, CLAP, 0 }, { W_G2, REST, P_C5 }, { 0, TICK, 0 }, { W_C3, FLOOR, 0 },
    { W_C3, FLOOR, P_E5 }, { 0, REST, 0 }, { 0, TICK, P_D5 }, { W_C3, BRUSH, 0 },
    { 0, RIM, 0 }, { 0, REST, P_B4 }, { W_G2, TICK, 0 }, { 0, REST, 0 },
    /* G */
    { W_G2, FLOOR, P_A4 }, { 0, REST, 0 }, { W_G2, TICK, 0 }, { 0, BRUSH, P_B4 },
    { 0, CLAP, 0 }, { W_B2, REST, P_D5 }, { 0, TICK, 0 }, { W_G2, REST, 0 },
    { W_G2, FLOOR, P_G5 }, { 0, REST, 0 }, { 0, TICK, P_E5 }, { W_D3, BRUSH, 0 },
    { 0, RIM, 0 }, { 0, REST, P_D5 }, { W_B2, TICK, 0 }, { 0, REST, 0 },
    /* D minor */
    { W_D2, FLOOR, P_C5 }, { 0, REST, 0 }, { W_D2, TICK, 0 }, { 0, BRUSH, P_A4 },
    { 0, CLAP, 0 }, { W_A2, REST, P_F4 }, { 0, TICK, 0 }, { W_D2, FLOOR, 0 },
    { W_D2, FLOOR, P_E4 }, { 0, REST, 0 }, { 0, TICK, 0 }, { W_D2, BRUSH, P_D4 },
    { 0, RIM, 0 }, { 0, REST, 0 }, { W_C3, TICK, P_A4 }, { 0, REST, 0 },
    /* Dsus2 */
    { W_D2, FLOOR, P_E4 }, { 0, REST, 0 }, { W_D3, TICK, 0 }, { 0, REST, P_A4 },
    { 0, RIM, 0 }, { W_A2, BRUSH, P_D5 }, { 0, TICK, 0 }, { W_D2, REST, 0 },
    { W_D2, FLOOR, 0 }, { 0, REST, 0 }, { 0, TICK, P_C5 }, { W_C3, REST, 0 },
    { 0, RIM, P_A4 }, { 0, REST, 0 }, { W_D2, BRUSH, 0 }, { 0, REST, 0 },
    /* Cmaj7, the bright passage */
    { W_C3, FLOOR, P_C5 }, { 0, REST, 0 }, { W_C3, TICK, P_E5 }, { 0, BRUSH, 0 },
    { 0, CLAP, P_G5 }, { W_G2, REST, 0 }, { 0, TICK, P_A5 }, { W_C3, FLOOR, 0 },
    { W_C3, FLOOR, P_G5 }, { 0, REST, 0 }, { 0, TICK, P_E5 }, { W_C3, BRUSH, 0 },
    { 0, CLAP, P_D5 }, { 0, REST, 0 }, { W_B2, TICK, P_C5 }, { 0, REST, 0 },
    /* Am7 */
    { W_A2, FLOOR, P_E5 }, { 0, REST, 0 }, { W_A2, TICK, P_C5 }, { 0, BRUSH, 0 },
    { 0, CLAP, P_A4 }, { W_E2, REST, 0 }, { 0, TICK, P_G4 }, { W_A2, FLOOR, 0 },
    { W_A2, FLOOR, P_A4 }, { 0, REST, 0 }, { 0, TICK, P_C5 }, { W_C3, BRUSH, 0 },
    { 0, RIM, 0 }, { 0, REST, P_E5 }, { W_A2, TICK, 0 }, { 0, REST, 0 },
    /* Dm9 over the pedal */
    { W_D2, FLOOR, P_F5 }, { 0, REST, 0 }, { W_D2, TICK, 0 }, { 0, BRUSH, P_E5 },
    { 0, CLAP, 0 }, { W_A2, REST, P_D5 }, { 0, TICK, 0 }, { W_D2, FLOOR, 0 },
    { W_D2, FLOOR, P_A4 }, { 0, REST, 0 }, { 0, TICK, P_C5 }, { W_D3, BRUSH, 0 },
    { 0, RIM, P_A4 }, { 0, REST, 0 }, { W_C3, TICK, P_F4 }, { 0, REST, 0 },
    /* D after the lights come up */
    { W_D2, FLOOR, P_E4 }, { 0, REST, 0 }, { W_D2, TICK, 0 }, { 0, REST, 0 },
    { 0, RIM, P_D4 }, { 0, REST, 0 }, { W_A2, BRUSH, 0 }, { 0, REST, 0 },
    { W_D2, FLOOR, P_A3 }, { 0, REST, 0 }, { 0, REST, 0 }, { 0, REST, P_D4 },
    { 0, REST, 0 }, { 0, REST, 0 }, { 0, REST, 0 }, { 0, REST, 0 }
};

typedef struct {
    const MusicStep *line;
    const uint16_t *answer;
    uint8_t dynamics;
} WorkBar;

enum Dynamics { MUFFLED, LIFTED, ACCENTED };

static const uint16_t answer_e[8] = {0, P_B4, 0, 0, 0, P_G4, 0, P_B3};
static const uint16_t answer_a[8] = {0, P_E4, 0, P_C5, 0, 0, P_G4, 0};
static const uint16_t answer_g[8] = {0, P_D4, 0, 0, P_G4, 0, P_B4, 0};
static const uint16_t answer_b[8] = {0, P_FS4, 0, P_A4, 0, P_D5, 0, P_B4};
static const uint16_t answer_d[8] = {0, P_F4, 0, P_C5, 0, P_A4, 0, P_D4};
static const uint16_t answer_c[8] = {0, P_G4, 0, P_E5, 0, P_C5, 0, P_E4};

#define BAR(track, index, answer, dynamics) { &track[16 * (index)], answer, dynamics }

static const WorkBar early_set[16] = {
    BAR(club, 0, answer_e, MUFFLED), BAR(club, 1, answer_a, MUFFLED),
    BAR(club, 2, answer_g, MUFFLED), BAR(club, 3, answer_e, MUFFLED),
    BAR(early_bridge, 4, answer_e, LIFTED), BAR(early_bridge, 5, answer_a, LIFTED),
    BAR(early_bridge, 6, answer_g, LIFTED), BAR(club, 3, answer_e, MUFFLED),
    BAR(early_bridge, 0, answer_b, ACCENTED), BAR(early_bridge, 1, answer_a, ACCENTED),
    BAR(early_bridge, 2, answer_g, ACCENTED), BAR(early_bridge, 3, answer_e, LIFTED),
    BAR(early_bridge, 4, answer_e, LIFTED), BAR(club, 1, answer_a, MUFFLED),
    BAR(club, 2, answer_g, MUFFLED), BAR(early_bridge, 7, answer_e, MUFFLED)
};

static const WorkBar late_set[16] = {
    BAR(late_club, 0, answer_d, MUFFLED), BAR(late_club, 1, answer_g, MUFFLED),
    BAR(late_club, 2, answer_c, LIFTED), BAR(late_club, 3, answer_d, MUFFLED),
    BAR(late_bridge, 0, answer_c, LIFTED), BAR(late_bridge, 1, answer_g, LIFTED),
    BAR(late_bridge, 2, answer_d, LIFTED), BAR(late_bridge, 3, answer_d, MUFFLED),
    BAR(late_bridge, 4, answer_c, ACCENTED), BAR(late_bridge, 5, answer_a, ACCENTED),
    BAR(late_bridge, 6, answer_d, ACCENTED), BAR(late_bridge, 2, answer_d, ACCENTED),
    BAR(late_club, 2, answer_c, LIFTED), BAR(late_bridge, 1, answer_g, LIFTED),
    BAR(late_club, 0, answer_d, MUFFLED), BAR(late_bridge, 7, answer_d, MUFFLED)
};

/* The room radio carries a verse and answer in each chapter. */
static const uint16_t radio[64] = {
    P_G4, 0, 0, P_E4, 0, 0, P_D4, 0,
    P_B3, 0, 0, 0, P_C4, 0, P_D4, 0,
    P_E4, 0, 0, P_G4, 0, 0, P_A4, 0,
    P_G4, 0, 0, P_E4, 0, 0, 0, 0,
    P_B4, 0, 0, P_A4, 0, P_G4, 0, 0,
    P_D5, 0, 0, 0, P_C5, 0, P_B4, 0,
    P_A4, 0, P_G4, 0, P_E4, 0, 0, P_G4,
    P_D4, 0, 0, P_B3, 0, 0, 0, 0
};

/* The rerouted ferry announcement carries a different incidental tune. */
static const uint16_t late_radio[64] = {
    P_D4, 0, 0, P_F4, 0, 0, 0, P_E4,
    0, 0, P_D4, 0, 0, P_A4, 0, 0,
    P_C5, 0, 0, P_A4, 0, 0, P_F4, 0,
    P_E4, 0, 0, P_D4, 0, 0, 0, 0,
    P_F4, 0, 0, P_A4, 0, P_C5, 0, 0,
    P_E5, 0, 0, 0, P_D5, 0, P_A4, 0,
    P_C5, 0, P_A4, 0, P_F4, 0, 0, P_E4,
    P_D4, 0, 0, P_A3, 0, 0, 0, 0
};

/* Tunes left after closing, paced in eighth notes over the ventilation. */
static const uint16_t early_coda[32] = {
    P_E4, 0, 0, 0, P_G4, 0, P_A4, 0, P_B4, 0, 0, 0, P_A4, 0, 0, 0,
    P_G4, 0, 0, P_E4, 0, 0, 0, 0, P_B3, 0, 0, 0, P_E4, 0, 0, 0
};

static const uint16_t late_coda[32] = {
    P_A4, 0, 0, 0, P_F4, 0, 0, P_E4, P_D4, 0, 0, 0, 0, 0, 0, 0,
    P_G4, 0, 0, P_E4, 0, 0, 0, 0, P_F4, 0, 0, 0, P_D4, 0, 0, 0
};

static const uint16_t roof_phrase[32] = {
    P_G4, 0, 0, P_A4, 0, 0, P_E4, 0, P_D4, 0, 0, 0, P_G4, 0, 0, 0,
    P_B4, 0, 0, 0, P_A4, 0, 0, P_G4, P_E4, 0, 0, 0, 0, 0, 0, 0
};

static const uint16_t pier_phrase[32] = {
    P_D4, 0, 0, 0, 0, 0, P_A3, 0, 0, 0, P_E4, 0, 0, 0, 0, 0,
    P_F4, 0, 0, 0, 0, 0, P_E4, 0, 0, 0, P_D4, 0, 0, 0, 0, 0
};

/* First Pot. Eight bars of 6/8. The second pulse answers just ahead of
 * each bass change, like a second player picking up the loose end of a bar. */
static const uint16_t matinee_melody[MATINEE_STEPS] = {
    P_A4, 0, P_D5, P_FS5, 0, P_E5,  /* D */
    P_D5, 0, 0, P_B4, 0, P_D5,      /* G */
    P_FS5, 0, P_E5, P_D5, 0, P_B4,  /* Bm */
    P_CS5, 0, 0, P_A4, P_B4, P_CS5, /* A */
    P_D5, 0, P_A4, P_FS4, 0, 0,     /* D/F# */
    P_G4, P_A4, P_B4, P_D5, 0, P_B4,/* G */
    P_E5, 0, P_G4, P_CS5, 0, P_E5,  /* Em to A */
    P_D5, 0, 0, P_A4, 0, 0          /* D, with room for the pickup */
};
static const uint16_t matinee_bass[16] = {
    W_D3, W_A2, W_G2, W_D3, W_B2, W_FS2, W_A2, W_E2,
    W_FS2, W_A2, W_G2, W_B2, W_E2, W_A2, W_D3, 0
};
static const uint16_t matinee_answer[16] = {
    0, P_A4, P_B3, 0, P_D4, P_FS4, 0, P_E4,
    P_D4, 0, P_B3, P_G4, 0, P_E4, P_FS4, 0
};

/* The room's final four bars. The opening figure comes back, then the
 * wavetable holds the tonic under a low D and lets the room go quiet. */
static const uint16_t matinee_coda[SHORT_CODA_STEPS] = {
    P_A4, 0, P_D5, P_FS5, 0, P_E5,
    P_G4, 0, P_B4, P_D5, 0, P_B4,
    P_E5, 0, P_CS5, P_A4, 0, 0,
    P_D5, 0, 0, P_D4, 0, 0
};
static const uint16_t matinee_coda_bass[8] = {
    W_D3, 0, W_G2, 0, W_A2, 0, W_D3, 0
};

typedef struct {
    uint16_t root, turn;
    uint16_t lead[8];
} YearBar;

/* After the Room. Four arrangements of a walking 4/4 ostinato.
 * First Pot's A–D–F# survives the reopening, summer pushes up into E,
 * autumn gives the same room a minor third, and winter finds F# again. */
static const YearBar year_score[4][4] = {
    {
        { W_D2, W_A2, { P_A4, 0, P_D5, P_FS5, 0, P_E5, 0, P_D5 } },
        { W_G2, W_D3, { P_B4, 0, P_G4, 0, P_D5, 0, P_A4, 0 } },
        { W_B2, W_FS2, { P_FS4, P_A4, P_B4, 0, P_D5, 0, P_FS5, 0 } },
        { W_A2, W_E2, { P_E5, 0, P_CS5, 0, P_A4, 0, P_A3, 0 } }
    }, {
        { W_E2, W_B2, { 0, P_B4, P_E5, P_G5, 0, P_FS5, P_E5, 0 } },
        { W_G2, W_B2, { P_D5, 0, P_B4, P_G4, 0, P_A4, 0, P_B4 } },
        { W_FS2, W_A2, { P_CS5, 0, P_E5, 0, P_FS5, P_E5, 0, P_CS5 } },
        { W_A2, W_E2, { P_E5, P_A5, 0, P_FS5, 0, P_E5, P_CS5, 0 } }
    }, {
        { W_D2, W_A2, { P_A4, 0, P_D5, P_F5, 0, 0, P_E5, P_D5 } },
        { W_C3, W_G2, { P_G4, 0, 0, P_B4, P_E5, 0, 0, 0 } },
        { W_G2, W_D3, { P_D5, 0, P_B4, 0, P_A4, 0, P_G4, 0 } },
        { W_A2, W_D2, { P_E4, 0, P_A4, 0, P_G4, P_E4, P_D4, 0 } }
    }, {
        { W_D2, W_A2, { P_F4, 0, P_E4, 0, P_D4, 0, 0, P_A3 } },
        { W_G2, W_D3, { P_B3, 0, P_D4, 0, 0, P_G4, 0, P_A4 } },
        { W_A2, W_E2, { P_E4, 0, P_G4, P_A4, 0, P_E5, 0, 0 } },
        { W_D2, W_FS2, { P_D5, 0, P_A4, 0, P_FS4, P_E4, P_D4, 0 } }
    }
};

/* The final closing joins Low Water's F natural to First Pot's F# and
 * leaves an octave of D in the room after the last written note. */
static const uint16_t year_end[YEAR_END_STEPS] = {
    P_A4, 0, P_F4, P_E4, 0, P_D4,
    P_D4, 0, P_FS4, P_A4, 0, P_D5,
    P_B4, 0, P_G4, P_E4, 0, P_G4,
    P_A4, 0, P_D5, P_FS5, 0, P_E5,
    P_E5, 0, P_CS5, P_A4, 0, 0,
    P_D5, 0, P_A4, P_D4, 0, 0
};
static const uint16_t year_end_bass[12] = {
    W_D2, 0, W_D3, 0, W_G2, 0, W_B2, 0, W_A2, 0, W_D2, W_D3
};

/* The stamp settles before a note is heard. In the pocket, First Pot's
 * three notes fold down into the coat. Under glass, the line rises, and
 * a quieter second voice answers it across the empty counter. */
static const uint16_t ticket_pocket[SHORT_CODA_STEPS] = {
    0, 0, P_A4, 0, 0, P_FS4, 0, P_E4, 0, 0, 0, P_D4,
    0, 0, 0, P_B3, 0, P_A3, 0, 0, P_D4, 0, 0, 0
};
static const uint16_t ticket_pocket_bass[8] = {
    0, W_D3, 0, W_B2, 0, W_G2, W_A2, W_D2
};
static const uint16_t ticket_glass[SHORT_CODA_STEPS] = {
    0, 0, P_D4, 0, P_FS4, 0, 0, P_A4, 0, 0, 0, 0,
    P_E5, 0, 0, P_D5, 0, 0, 0, 0, 0, 0, 0, 0
};
static const uint16_t ticket_glass_bass[8] = {
    0, W_D2, 0, W_G2, W_A2, W_D3, 0, W_D2
};

/* A soft, rounded bass wave with a small second harmonic. */
static const uint8_t ceiling_wave[16] = {
    0x8A, 0xBC, 0xDE, 0xEF, 0xFE, 0xED, 0xCB, 0xA9,
    0x87, 0x65, 0x43, 0x22, 0x11, 0x12, 0x34, 0x56
};

typedef struct {
    uint8_t frames;
    uint16_t pitch;
    uint8_t pulse_envelope;
    uint8_t noise_period;
    uint8_t noise_envelope;
} EffectFrame;

typedef struct {
    const EffectFrame *frames;
    uint8_t count;
    uint8_t pulse_duty;
    uint8_t priority;
} Effect;

static const EffectFrame door[] = {
    { 5, P_G3, 0x31, 0x75, 0x32 }, { 6, 0, 0, 0x46, 0x22 },
    { 4, P_B3, 0x11, 0, 0 }
};
static const EffectFrame ticket[] = {
    { 2, 0, 0, 0x32, 0x42 }, { 3, P_G5, 0x21, 0x43, 0x21 },
    { 2, P_D5, 0x11, 0, 0 }
};
static const EffectFrame cloth[] = {
    { 2, 0, 0, 0x56, 0x21 }, { 3, 0, 0, 0x64, 0x31 }, { 4, 0, 0, 0x75, 0x22 }
};
static const EffectFrame zipper[] = {
    { 3, 0, 0, 0x57, 0x41 }, { 3, 0, 0, 0x47, 0x41 },
    { 4, 0, 0, 0x37, 0x31 }
};
static const EffectFrame lighter[] = {
    { 2, P_E6, 0x51, 0x3B, 0x51 }, { 5, P_G5, 0x22, 0x23, 0x31 }
};
static const EffectFrame paper[] = {
    { 2, 0, 0, 0x43, 0x31 }, { 2, 0, 0, 0x34, 0x21 }, { 4, 0, 0, 0x56, 0x21 }
};
static const EffectFrame kettle[] = {
    { 6, P_E5, 0x21, 0x56, 0x31 }, { 6, P_G5, 0x32, 0x46, 0x31 },
    { 9, P_B5, 0x33, 0x36, 0x21 }, { 7, P_G5, 0x21, 0, 0 }
};
static const EffectFrame switch_click[] = {
    { 4, P_D5, 0x31, 0x5D, 0x41 }
};
static const EffectFrame hook[] = {
    { 2, P_G5, 0x51, 0x47, 0x31 }, { 3, P_E5, 0x31, 0, 0 },
    { 4, P_E5, 0x12, 0, 0 }
};
static const EffectFrame bell[] = {
    { 3, P_E6, 0x62, 0x3B, 0x31 }, { 11, P_E6, 0x34, 0, 0 }
};

/* Bristles spread on contact and taper as the brush leaves the wood. */
static const EffectFrame paint_stroke[] = {
    { 2, 0, 0, 0x47, 0x21 }, { 6, 0, 0, 0x64, 0x32 }, { 5, 0, 0, 0x75, 0x21 }
};
static const EffectFrame pencil[] = {
    { 2, 0, 0, 0x31, 0x22 }, { 3, 0, 0, 0x45, 0x21 }
};
/* A ring against a hatch pane, a breath, then the softer answering tap. */
static const EffectFrame glass_taps[] = {
    { 3, P_B5, 0x31, 0x34, 0x21 }, { 9, 0, 0, 0, 0 },
    { 4, P_A5, 0x21, 0x34, 0x11 }
};
static const EffectFrame ticket_in_wool[] = {
    { 3, 0, 0, 0x54, 0x21 }, { 5, 0, 0, 0x65, 0x31 },
    { 4, 0, 0, 0x74, 0x21 }
};
static const EffectFrame ticket_on_glass[] = {
    { 3, 0, 0, 0x35, 0x21 }, { 4, 0, 0, 0x44, 0x21 },
    { 2, P_D6, 0x31, 0x35, 0x21 }, { 4, P_A5, 0x11, 0, 0 }
};

#define EFFECT(frames, duty, priority) \
    { frames, sizeof(frames) / sizeof((frames)[0]), duty, priority }

static const Effect effects[] = {
    EFFECT(door, HALF_PULSE, 3),
    EFFECT(ticket, THIN_PULSE, 2),
    EFFECT(cloth, THIN_PULSE, 1),
    EFFECT(zipper, THIN_PULSE, 2),
    EFFECT(lighter, QUARTER_PULSE, 3),
    EFFECT(paper, THIN_PULSE, 1),
    EFFECT(kettle, THIN_PULSE, 4),
    EFFECT(switch_click, HALF_PULSE, 2),
    EFFECT(hook, THIN_PULSE, 2),
    EFFECT(bell, QUARTER_PULSE, 3),
    EFFECT(paint_stroke, THIN_PULSE, 2),
    EFFECT(pencil, THIN_PULSE, 2),
    EFFECT(glass_taps, QUARTER_PULSE, 3),
    EFFECT(ticket_in_wool, THIN_PULSE, 4),
    EFFECT(ticket_on_glass, THIN_PULSE, 4)
};

/* The band answers with the objects' transients on the 6/8 grid.
 * A D bell and A–D punch fit the first bar's harmony. */
static const EffectFrame call_bell[] = {
    { 2, P_D6, 0x43, 0x3B, 0x21 }, { 8, P_D6, 0x23, 0, 0 }
};
static const EffectFrame call_punch[] = {
    { 2, 0, 0, 0x32, 0x42 }, { 3, P_A5, 0x21, 0x43, 0x21 }, { 2, P_D5, 0x11, 0, 0 }
};
static const EffectFrame call_zip[] = {
    { 3, 0, 0, 0x57, 0x31 }, { 3, 0, 0, 0x47, 0x31 }, { 4, 0, 0, 0x37, 0x21 }
};
static const Effect call_sound[] = {
    EFFECT(call_bell, QUARTER_PULSE, 3),
    EFFECT(call_punch, THIN_PULSE, 3),
    EFFECT(call_zip, THIN_PULSE, 3)
};

static uint8_t current_scene, step, step_frames, door_frames, closing_steps;
static uint8_t coda_step, wave_release, tape_flutter;
static uint16_t tape_pitch;
static uint8_t music_on, effects_on, work_pressure;
static const Effect *active_effect;
static uint8_t effect_frame, effect_frames, effect_channels, musical_effect;
static uint8_t call_notes[3], call_left, matinee_floor, perspective_steps, coda_wait;
static uint8_t year_season;

/* The APU length counters tick at 256 Hz. */
static void pulse1(uint16_t pitch, uint8_t envelope, uint8_t length, uint8_t duty) {
    NR11_REG = duty | (64u - length);
    NR12_REG = envelope;
    NR13_REG = (uint8_t)pitch;
    NR14_REG = 0xC0 | (uint8_t)(pitch >> 8);
}

static void pulse2(uint16_t pitch, uint8_t envelope, uint8_t length, uint8_t duty) {
    NR21_REG = duty | (64u - length);
    NR22_REG = envelope;
    NR23_REG = (uint8_t)pitch;
    NR24_REG = 0xC0 | (uint8_t)(pitch >> 8);
}

static void wave_note(uint16_t pitch, uint8_t level, uint8_t length) {
    NR31_REG = (uint8_t)(256u - length);
    NR32_REG = level;
    NR33_REG = (uint8_t)pitch;
    NR34_REG = 0xC0 | (uint8_t)(pitch >> 8);
    wave_release = level == 0x40 ? (length >> 2) - 2u : 0u;
}

static void noise(uint8_t period, uint8_t envelope, uint8_t length) {
    NR41_REG = 64u - length;
    NR42_REG = envelope;
    NR43_REG = period;
    NR44_REG = 0xC0;
}

static uint8_t channel_borrowed(uint8_t channels) {
    return effect_channels & channels;
}

static void stop_effect(void) {
    if (channel_borrowed(EFFECT_PULSE)) NR22_REG = 0;
    if (channel_borrowed(EFFECT_NOISE)) NR42_REG = 0;
    active_effect = 0;
    effect_channels = musical_effect = 0;
}

static void quiet_music(void) {
    NR12_REG = 0;
    NR32_REG = 0;
    wave_release = 0;
    if (!channel_borrowed(EFFECT_PULSE)) NR22_REG = 0;
    if (!channel_borrowed(EFFECT_NOISE)) NR42_REG = 0;
}

static uint8_t club_music(uint8_t cue) {
    return cue == AUDIO_CLUB || cue == AUDIO_LATE_CLUB || cue == AUDIO_LOW_WATER_REDUCED || cue == AUDIO_YEAR_WORK;
}

static uint8_t closing_music(uint8_t cue) {
    return cue == AUDIO_CLOSING || cue == AUDIO_LATE_CLOSING || cue == AUDIO_YEAR_CLOSE;
}

static uint8_t vent_music(uint8_t cue) {
    return cue == AUDIO_VENT || cue == AUDIO_LATE_VENT || cue == AUDIO_YEAR_VENT;
}

static uint8_t work_music(uint8_t cue) {
    return club_music(cue) || closing_music(cue) || vent_music(cue);
}

static uint8_t late_music(uint8_t cue) {
    return (cue >= AUDIO_LATE_CLUB && cue <= AUDIO_LATE_VENT) || cue == AUDIO_LOW_WATER_REDUCED ||
        cue == AUDIO_YEAR_CLOSE || cue == AUDIO_YEAR_VENT;
}

void audio_init(void) __banked {
    uint8_t i;
    NR52_REG = 0;
    for (i = 0; i != sizeof(ceiling_wave); ++i) _AUD3WAVERAM[i] = ceiling_wave[i];
    NR52_REG = 0x80;
    NR50_REG = 0x44;
    NR51_REG = 0xFF;
    NR30_REG = 0x80;
    current_scene = AUDIO_TITLE;
    step = step_frames = door_frames = closing_steps = 0;
    coda_step = wave_release = tape_flutter = 0;
    tape_pitch = 0;
    work_pressure = 0;
    active_effect = 0;
    effect_channels = musical_effect = 0;
    call_left = perspective_steps = coda_wait = 0;
    music_on = effects_on = 1;
}

void audio_scene(uint8_t cue) __banked {
    if (cue > AUDIO_TICKET_GLASS || cue == current_scene) return;
    if (cue == AUDIO_MATINEE_CODA && current_scene == AUDIO_MATINEE) {
        uint8_t in_bar = step % 6u;
        coda_wait = in_bar ? 6u - in_bar : 0;
        if (!coda_wait) step = 0;
        door_frames = 0;
    } else if (!work_music(cue) || !work_music(current_scene)) {
        quiet_music();
        step = step_frames = door_frames = 0;
        coda_wait = 0;
    }
    if (current_scene == AUDIO_MATINEE) {
        call_left = perspective_steps = 0;
        if (musical_effect) stop_effect();
    }
    if (closing_music(cue)) closing_steps = coda_step = door_frames = 0;
    else if (vent_music(cue) && !closing_music(current_scene) && !vent_music(current_scene)) coda_step = 0;
    tape_pitch = tape_flutter = 0;
    current_scene = cue;
    if (cue == AUDIO_TICKET_POCKET) audio_effect(SFX_TICKET_IN_WOOL);
    else if (cue == AUDIO_TICKET_GLASS) audio_effect(SFX_TICKET_ON_GLASS);
}

void audio_pressure(uint8_t crowded) __banked {
    work_pressure = crowded != 0;
}

void audio_matinee_call(uint8_t encoded_call) __banked {
    if (current_scene != AUDIO_MATINEE || !music_on || !encoded_call || encoded_call > 27) return;
    --encoded_call;
    call_notes[0] = encoded_call / 9u;
    call_notes[1] = encoded_call / 3u % 3u;
    call_notes[2] = encoded_call % 3u;
    call_left = 3;
}

void audio_matinee_perspective(uint8_t floor) __banked {
    matinee_floor = floor != 0;
    perspective_steps = 12;
}

static void audio_year_scene(uint8_t week, uint8_t cue) {
    year_season = calendar_season(week);
    if (cue == AUDIO_CLUB) cue = AUDIO_YEAR_WORK;
    else if (week >= YEAR_LAST_WEEK) cue = AUDIO_YEAR_END;
    else cue = cue == AUDIO_CLOSING ? AUDIO_YEAR_CLOSE : AUDIO_YEAR_VENT;
    audio_scene(cue);
}

void audio_home_station(uint8_t shift, uint8_t cue) __banked {
    if (shift >= YEAR_FIRST_SHIFT) {
        year_season = calendar_season(shift - YEAR_FIRST_SHIFT);
        if (cue == AUDIO_RADIO) cue = AUDIO_YEAR_RADIO;
        else if (cue == AUDIO_FORECAST) cue = AUDIO_YEAR_FORECAST;
    } else if (cue == AUDIO_RADIO && shift >= FIRST_CHAPTER_SHIFTS) cue = AUDIO_LATE_RADIO;
    audio_scene(cue);
}

void audio_work_scene(uint8_t shift, uint8_t cue) __banked {
    if (shift >= YEAR_FIRST_SHIFT) {
        audio_year_scene(shift - YEAR_FIRST_SHIFT, cue);
        return;
    }
    if (shift >= MATINEE_FIRST_SHIFT) {
        cue = cue == AUDIO_CLUB ? AUDIO_MATINEE : AUDIO_MATINEE_CODA;
    } else if (shift >= FIRST_CHAPTER_SHIFTS) {
        if (cue == AUDIO_CLUB) {
            cue = shift >= FIRST_CHAPTER_SHIFTS + 3 && shift < MATINEE_FIRST_SHIFT - 3 ?
                AUDIO_LOW_WATER_REDUCED : AUDIO_LATE_CLUB;
        } else cue = cue == AUDIO_CLOSING ? AUDIO_LATE_CLOSING : AUDIO_LATE_VENT;
    }
    audio_scene(cue);
}

void audio_settings(uint8_t music, uint8_t effects_enabled) __banked {
    if (!music && music_on) {
        quiet_music();
        call_left = 0;
        if (musical_effect) stop_effect();
    }
    if (!effects_enabled && active_effect && !musical_effect) stop_effect();
    music_on = music;
    effects_on = effects_enabled;
}

static void play_effect_frame(void) {
    const EffectFrame *frame = &active_effect->frames[effect_frame];
    const uint8_t length = frame->frames * 4u;
    uint8_t previous_channels = effect_channels;
    effect_frames = frame->frames;
    effect_channels = 0;
    if (frame->pulse_envelope) {
        effect_channels |= EFFECT_PULSE;
        pulse2(frame->pitch, frame->pulse_envelope, length, active_effect->pulse_duty);
    } else if (previous_channels & EFFECT_PULSE) NR22_REG = 0;
    if (frame->noise_envelope) {
        effect_channels |= EFFECT_NOISE;
        noise(frame->noise_period, frame->noise_envelope, length);
    } else if (previous_channels & EFFECT_NOISE) NR42_REG = 0;
}

static void start_effect(const Effect *effect, uint8_t in_score) {
    active_effect = effect;
    musical_effect = in_score;
    effect_frame = 0;
    play_effect_frame();
}

void audio_effect(uint8_t effect) __banked {
    const Effect *next;
    if (effect == SFX_DOOR && (club_music(current_scene) || current_scene == AUDIO_MATINEE))
        door_frames = DOOR_FRAMES;
    if (!effects_on || effect >= sizeof(effects) / sizeof(effects[0])) return;
    next = &effects[effect];
    if (active_effect && (musical_effect || active_effect->priority > next->priority)) return;
    start_effect(next, 0);
}

static void play_room_tone(void) {
    const uint16_t *coda = late_music(current_scene) ? late_coda : early_coda;
    uint16_t pitch = coda[(coda_step >> 1) & 31u];
    if ((coda_step & 15u) == 0 && !channel_borrowed(EFFECT_NOISE)) noise(0x74, 0x14, 49);
    if ((coda_step & 1u) == 0 && pitch)
        pulse1(pitch, (coda_step & 7u) == 0 ? 0x33 : 0x23, 53, HALF_PULSE);
    ++coda_step;
}

static void play_club_step(void) {
    static const uint8_t lead_level[3] = {0x23, 0x34, 0x45};
    static const uint8_t answer_level[3] = {0x12, 0x23, 0x33};
    const WorkBar *set = late_music(current_scene) ? late_set : early_set;
    const WorkBar *bar = &set[step >> 4];
    uint8_t beat = step & 15u;
    const MusicStep *note = &bar->line[beat];
    uint16_t answer = bar->answer[beat >> 1];
    const uint8_t door_open = door_frames > DOOR_TAIL_FRAMES;
    const uint8_t closing = closing_music(current_scene);
    const uint8_t reduced = current_scene == AUDIO_LOW_WATER_REDUCED && !door_open;
    uint8_t dynamics = bar->dynamics;
    if (closing && closing_steps >= 24) {
        play_room_tone();
        return;
    }
    if (!closing && (work_pressure || door_frames) && dynamics < ACCENTED) ++dynamics;
    if (reduced && dynamics > MUFFLED) --dynamics;
    if (note->bass && (!closing || closing_steps < 8 || (step & 3u) == 0)) {
        const uint8_t level = (door_open || (!closing && (note->beat == FLOOR || dynamics == ACCENTED))) ? 0x40 : 0x60;
        wave_note(note->bass, level, (note->beat == FLOOR) ? 40 : 23);
    }
    if (note->phrase) pulse1(note->phrase,
        door_open ? 0x64 : closing ? 0x22 : lead_level[dynamics],
        door_open ? 41 : (beat & 3u) == 0 ? 31 : 23,
        door_open || dynamics == ACCENTED ? QUARTER_PULSE : HALF_PULSE);
    if (!closing && !(beat & 1u) && answer && (!reduced || (beat & 7u) == 2u) &&
        !channel_borrowed(EFFECT_PULSE))
        pulse2(answer, door_open ? 0x43 : answer_level[dynamics], 26, QUARTER_PULSE);
    if (channel_borrowed(EFFECT_NOISE) || (closing && closing_steps >= 16)) return;
    if (reduced) {
        if (note->beat == FLOOR) noise(0x79, 0x32, 17);
        else if (note->beat == RIM || note->beat == CLAP) noise(0x65, 0x22, 13);
        else if (work_pressure && note->beat == BRUSH) noise(0x45, 0x21, 11);
        return;
    }
    switch (note->beat) {
        case FLOOR: noise(0x79, door_open ? 0x63 : 0x43, 17); break;
        case RIM:   noise(0x55, door_open ? 0x43 : 0x22, 13); break;
        case TICK:  if (!closing) noise(0x37, door_open ? 0x32 : 0x11, 8); break;
        case BRUSH: if (!closing) noise(0x45, door_open ? 0x32 : 0x21, 11); break;
        case CLAP:  if (!closing) noise(0x56, door_open ? 0x54 : 0x34, 16); break;
        case REST:  if (!closing && work_pressure && (beat & 7u) == 7u) noise(0x45, 0x22, 11); break;
    }
}

static void play_year(void) {
    static const uint8_t lead_levels[] = {0x33, 0x43, 0x32, 0x23};
    const YearBar *bar = &year_score[year_season][step >> 4];
    uint8_t beat = step & 15u;
    uint8_t closing = current_scene == AUDIO_YEAR_CLOSE;
    uint8_t at_door = door_frames > DOOR_TAIL_FRAMES;
    uint16_t pitch = bar->lead[beat >> 1];
    if (closing && closing_steps >= 24) {
        play_room_tone();
        return;
    }
    if (!(beat & 7u)) wave_note(beat ? bar->turn : bar->root, at_door ? 0x40 : 0x60, closing ? 60 : 106);
    if (!(beat & 1u) && pitch)
        pulse1(pitch, at_door ? 0x54 : closing ? 0x22 : lead_levels[year_season],
            beat & 3u ? 33 : 53, year_season == 1 ? QUARTER_PULSE : HALF_PULSE);
    if (!closing && (beat == 6 || (year_season == 1 && beat == 14)) && !channel_borrowed(EFFECT_PULSE))
        pulse2(bar->lead[0] ? bar->lead[0] : P_E4, 0x22, 25, THIN_PULSE);
    if (channel_borrowed(EFFECT_NOISE) || (closing && closing_steps >= 12)) return;
    if (!beat) noise(0x79, at_door ? 0x53 : 0x32, 15);
    else if (beat == 8 && year_season != 3) noise(year_season == 2 ? 0x65 : 0x55, 0x22, 13);
    else if ((beat == 6 || beat == 14) && (work_pressure || at_door || year_season == 1))
        noise(0x47, 0x22, 12);
}

static void play_radio(void) {
    uint8_t later = current_scene == AUDIO_LATE_RADIO;
    const uint16_t *phrase = later ? late_radio : radio;
    uint16_t pitch = phrase[step & 63u];
    if (pitch) pulse1(pitch, later ? 0x32 : 0x42, later ? 50 : 40, QUARTER_PULSE);
    if ((step & 15u) == 0 && !channel_borrowed(EFFECT_NOISE)) noise(later ? 0x43 : 0x37, 0x21, 9);
    if ((step & 32u) && (step & 7u) == 4u && !channel_borrowed(EFFECT_PULSE))
        pulse2(later ? P_D4 : P_G4, 0x22, 45, THIN_PULSE);
}

static void play_year_radio(void) {
    static const uint16_t station_bell[] = {P_FS4, P_E4, P_F4, P_D4};
    uint8_t beat = step & 15u;
    const YearBar *bar = &year_score[year_season][(step >> 4) & 3u];
    uint16_t pitch = bar->lead[beat >> 1];
    if (!(beat & 3u) && pitch) pulse1(pitch, 0x32, 40, THIN_PULSE);
    if (beat == 13 && !channel_borrowed(EFFECT_PULSE))
        pulse2(station_bell[year_season], 0x22, 36, HALF_PULSE);
    if ((step & 31u) == 0 && !channel_borrowed(EFFECT_NOISE)) noise(0x53, 0x11, 14);
}

/* A maritime interval signal, followed by room for the weather bulletin. */
static void play_forecast(void) {
    static const uint16_t call[] = {
        P_D4, 0, P_A4, P_FS4, 0, P_E4, P_D4, 0,
        0, 0, 0, 0, P_G4, 0, P_E4, 0,
        P_B3, 0, P_D4, 0, P_FS4, 0, P_A4, 0,
        P_E4, P_D4, 0, 0, 0, 0, 0, 0
    };
    uint8_t part = step & 63u;
    uint16_t pitch = part < 32 ? call[part] : 0;
    if (current_scene == AUDIO_YEAR_FORECAST) {
        static const uint16_t last_note[] = {P_D4, P_E4, P_F4, P_A3};
        if (part == 20 && year_season >= 2) pitch = P_F4;
        if (part == 26) pitch = last_note[year_season];
    }
    if (pitch) pulse1(pitch, 0x32, 33, HALF_PULSE);
    if ((part == 2 || part == 18) && !channel_borrowed(EFFECT_PULSE))
        pulse2(part == 2 ? P_D4 : P_G3, 0x22, 34, THIN_PULSE);
    if (part < 32 && (part & 15u) == 2u) wave_note(part < 16 ? W_D2 : W_G2, 0x60, 53);
    if ((part & 15u) == 10u && !channel_borrowed(EFFECT_NOISE)) noise(0x52, 0x11, 19);
}

static void play_interference(void) {
    static const uint8_t tuning_noise[] = {0x53, 0x63, 0x47, 0x58, 0x6a, 0x76, 0x5a, 0x43};
    uint8_t part = step & 63u;
    /* A phrase leaks through the cracked station while the carrier falls out. */
    if (part >= 55) return;
    if (part & 2u) {
        if (!channel_borrowed(EFFECT_NOISE))
            noise(tuning_noise[(part >> 2) & 7u], (part & 8u) ? 0x22 : 0x13, 35);
    } else if (part == 37 || part == 41 || part == 45)
        pulse1(part == 37 ? P_B3 : part == 41 ? P_D4 : P_E4, 0x11, 19, QUARTER_PULSE);
}

static void play_tape(void) {
    static const uint16_t notes[] = {
        P_A3, 0, P_E4, 0, P_C5, 0, 0, 0, P_B4, 0, P_A4, P_E4, 0, 0, 0, 0,
        P_B3, 0, P_D4, P_G4, 0, P_C5, 0, 0, P_E4, 0, 0, P_A3, 0, 0, 0, 0
    };
    uint8_t part = step & 63u;
    uint16_t note = part < 32u ? notes[part] : 0;
    if (note) {
        tape_pitch = note;
        pulse1(note, 0x32, 47, QUARTER_PULSE);
    }
    if (part == 4 || part == 21) wave_note(part == 4 ? W_A2 : W_G2, 0x60, 68);
    if (!channel_borrowed(EFFECT_NOISE)) {
        if (part == 32) noise(0x74, 0x23, 29);
        else if (part < 32 && (part & 7u) == 2u) noise(0x46, 0x12, 26);
    }
}

/* The cassette motor drifts a few cents while the note is held. Writing the
 * period without the trigger bit preserves the hardware envelope and phase. */
static void drift_tape_pitch(void) {
    static const int8_t drift[] = {0, 1, 2, 1, 0, -1, -2, -1};
    uint16_t pitch = tape_pitch + drift[(tape_flutter++ >> 1) & 7u];
    NR13_REG = (uint8_t)pitch;
    NR14_REG = 0x40 | (uint8_t)(pitch >> 8);
}

static void play_visit(void) {
    uint8_t on_pier = current_scene == AUDIO_PIER;
    const uint16_t *phrase = on_pier ? pier_phrase : roof_phrase;
    uint16_t pitch = phrase[step & 31u];
    if (pitch) pulse1(pitch, on_pier ? 0x23 : 0x32, on_pier ? 52 : 45,
        on_pier ? HALF_PULSE : QUARTER_PULSE);
    if ((step & 7u) == 0 && !channel_borrowed(EFFECT_NOISE))
        noise(on_pier ? 0x83 : 0x73, 0x15, on_pier ? 59 : 45);
    if (on_pier && (step & 15u) == 0) wave_note(W_D2, 0x60, 72);
    else if (!on_pier && (step & 15u) == 10 && !channel_borrowed(EFFECT_PULSE))
        pulse2(P_B3, 0x22, 37, THIN_PULSE);
}

static void play_matinee(void) {
    uint8_t beat = step / 3u, eighth = step % 3u;
    uint16_t pitch = matinee_melody[step];
    uint8_t lead = 0x43, answer = work_pressure ? 0x32 : 0x22, duty = HALF_PULSE;
    uint8_t floor = 0;
    if (perspective_steps) {
        --perspective_steps;
        floor = matinee_floor;
        lead = floor ? 0x44 : 0x33;
        answer = floor ? 0x33 : 0x12;
        duty = floor ? QUARTER_PULSE : HALF_PULSE;
    }
    if (pitch) pulse1(pitch, door_frames ? 0x54 : lead, eighth ? 32 : 60, duty);
    if (!eighth && matinee_bass[beat]) wave_note(matinee_bass[beat], 0x60, 86);
    if (call_left && step < 3) {
        start_effect(&call_sound[call_notes[3 - call_left--]], 1);
        return;
    }
    if (eighth == 2 && matinee_answer[beat] && !channel_borrowed(EFFECT_PULSE))
        pulse2(matinee_answer[beat], answer, floor ? 33 : 27, THIN_PULSE);
    if (eighth == 1 && ((beat & 3u) == 1 || floor) && !channel_borrowed(EFFECT_NOISE))
        noise(floor ? 0x55 : 0x53, floor ? 0x32 : 0x21, 14);
}

static void play_coda(const uint16_t *melody, const uint16_t *roots, uint8_t final_bar) {
    uint16_t pitch = melody[step];
    uint16_t bass = roots[step / 3u];
    if (bass && step % 3u == 0) wave_note(bass, 0x60, step >= final_bar ? 205 : 99);
    if (pitch) pulse1(pitch, step >= final_bar ? 0x22 : 0x33, step % 3u ? 28 : 61, HALF_PULSE);
}

static void play_music_step(void) {
    switch (current_scene) {
        case AUDIO_TITLE:
            /* The door is still closed. No tune on the title. */
            if ((step & 7u) == 0 && !channel_borrowed(EFFECT_NOISE)) noise(0x79, 0x33, 20);
            break;
        case AUDIO_CLUB:
        case AUDIO_CLOSING:
        case AUDIO_LATE_CLUB:
        case AUDIO_LATE_CLOSING:
        case AUDIO_LOW_WATER_REDUCED:
            play_club_step();
            break;
        case AUDIO_VENT:
        case AUDIO_LATE_VENT:
        case AUDIO_YEAR_VENT:
            play_room_tone();
            break;
        case AUDIO_RADIO:
        case AUDIO_LATE_RADIO:
            play_radio();
            break;
        case AUDIO_YEAR_RADIO:
            play_year_radio();
            break;
        case AUDIO_MATINEE:
            play_matinee();
            break;
        case AUDIO_MATINEE_CODA:
            play_coda(matinee_coda, matinee_coda_bass, 18);
            break;
        case AUDIO_YEAR_WORK:
        case AUDIO_YEAR_CLOSE:
            play_year();
            break;
        case AUDIO_YEAR_END:
            play_coda(year_end, year_end_bass, 30);
            break;
        case AUDIO_TICKET_POCKET:
            play_coda(ticket_pocket, ticket_pocket_bass, 18);
            break;
        case AUDIO_TICKET_GLASS:
            play_coda(ticket_glass, ticket_glass_bass, 15);
            if (!channel_borrowed(EFFECT_PULSE)) {
                if (step == 9) pulse2(P_FS4, 0x22, 37, QUARTER_PULSE);
                if (step == 17) pulse2(P_A4, 0x22, 39, QUARTER_PULSE);
                if (step == 20) pulse2(P_D4, 0x12, 58, QUARTER_PULSE);
            }
            break;
        case AUDIO_FORECAST:
        case AUDIO_YEAR_FORECAST:
            play_forecast();
            break;
        case AUDIO_INTERFERENCE:
            play_interference();
            break;
        case AUDIO_TAPE:
            play_tape();
            break;
        case AUDIO_ROOF:
        case AUDIO_PIER:
            play_visit();
            break;
    }
}

void audio_tick(void) __banked {
    if (active_effect && --effect_frames == 0) {
        if (++effect_frame < active_effect->count) play_effect_frame();
        else {
            active_effect = 0;
            effect_channels = musical_effect = 0;
        }
    }
    if (wave_release && !--wave_release) NR32_REG = 0x60;
    if (current_scene == AUDIO_TAPE && music_on && tape_pitch && (NR52_REG & 1)) drift_tape_pitch();
    if (door_frames) --door_frames;
    if (step_frames) {
        --step_frames;
        return;
    }
    if (current_scene == AUDIO_MATINEE_CODA || current_scene == AUDIO_YEAR_END ||
        current_scene == AUDIO_TICKET_POCKET || current_scene == AUDIO_TICKET_GLASS) {
        uint8_t end = current_scene == AUDIO_YEAR_END ? YEAR_END_STEPS : SHORT_CODA_STEPS;
        if (coda_wait) {
            if (music_on) play_matinee();
            if (--coda_wait) ++step;
            else step = 0;
        } else if (step < end) {
            if (music_on) play_music_step();
            ++step;
        }
        step_frames = MATINEE_STEP_FRAMES - 1u;
        return;
    }
    if (music_on) play_music_step();
    if (closing_steps < 24 && closing_music(current_scene)) ++closing_steps;
    ++step;
    if (current_scene == AUDIO_MATINEE) {
        if (step >= MATINEE_STEPS) step = 0;
        step_frames = MATINEE_STEP_FRAMES - 1u;
        return;
    }
    if (current_scene >= AUDIO_YEAR_WORK && current_scene <= AUDIO_YEAR_VENT) {
        step &= 63u;
        step_frames = YEAR_STEP_FRAMES - 1u;
        return;
    }
    step_frames = (current_scene == AUDIO_ROOF ? ROOF_STEP_FRAMES :
        current_scene == AUDIO_PIER ? PIER_STEP_FRAMES : STEP_FRAMES) - 1u;
}
