#ifndef WORLD_H
#define WORLD_H

#include <stdint.h>
#include "content.h"

enum {
    LOC_NONE, LOC_RACK = 1, LOC_HOME = 17, LOC_BOX = 23, LOC_CARRY = 27,
    LOC_NESTED = 31, LOC_RETURNED, LOC_DONATED, LOC_CRATE, LOC_DESK
};

enum { BASIS_CHECK, BASIS_HOLD, BASIS_UNCLAIMED, BASIS_RELEASE, BASIS_GIFT, BASIS_TAKEN, BASIS_DONATION, BASIS_LOAN };

enum { DAWN_DURATION = 420 };
enum { TEXT_INSTANT, TEXT_FAST, TEXT_SLOW };
enum { RADIO_OFF, RADIO_SERVICE, RADIO_FORECAST, RADIO_INTERFERENCE, RADIO_TAPE, RADIO_COUNT };
enum {
    SERVICE_ELLA_HEARD = 1, SERVICE_INTRO_DONE = 2,
    SERVICE_PUBLIC_REGULAR = 4, SERVICE_PUBLIC_ELLA = 8,
    SERVICE_PUBLIC_MASK = SERVICE_PUBLIC_REGULAR | SERVICE_PUBLIC_ELLA,
    SERVICE_STAY_AT_HOME = 16, SERVICE_EPILOGUE_PENDING = 32, SERVICE_INTRO_INSIDE = 64,
    SERVICE_DATE_PENDING = 128
};
enum { BAG_ZIP_OPEN = 1, BAG_ZIP_NOTICED = 2 };
enum { JACKET_REPAIRED = 1, JACKET_FLAP_OPEN = 2 };
enum { TAPE_PLAYED = 1 };
enum { PROMISE_ORNAMENT = 1, PROMISE_PHOTO = 2, PROMISE_UMBRELLA = 4, PROMISE_KEYS = 8, PROMISE_COAT = 16, PROMISE_TAPE = 32 };

enum { PHASE_WORK, PHASE_CLOSE, PHASE_HOME, PHASE_MORNING, PHASE_COMPLETE };
enum { NO_ITEM = 255, RACK_SIZE = 16, ANCHOR_COUNT = 6, BOX_SIZE = 4, CARRY_SIZE = 4 };

typedef struct {
    uint8_t place, ticket, basis, state;
    uint16_t intake_day, due_day;
    uint8_t depositor, stated_owner, receipt;
} Object;

typedef struct {
    uint8_t shift, beat, phase, closing;
    uint8_t flags, promises, music, sound;
    uint8_t text_speed, calm, hotspots, dawn_open, radio_station, service_flags, campaign_flags;
    uint8_t story_flags, matinee_flags, matinee_cue, people_flags, year_flags;
    uint16_t dawn_seconds, ren_life;
    uint8_t work_skills;
    Object item[ITEM_COUNT];
} World;

enum {
    FLAG_BOUNDARY = 1, FLAG_HELP = 2, FLAG_PHOTO_KNOWN = 4,
    FLAG_PHOTO_TOLD = 8, FLAG_JACKET_RETURNED = 16,
    FLAG_PUBLIC = 32, FLAG_PINK_SEEN = 64, FLAG_REPAIRED = 128
};

extern World world;
extern const uint16_t dates[SHIFT_COUNT];

uint8_t chapter_ends(uint8_t shift);

void world_reset(void);
uint8_t object_at(uint8_t place);
uint8_t first_empty(uint8_t place, uint8_t length);
uint8_t free_rack(void);
uint8_t is_rack(uint8_t place);
uint8_t rack_adjacent(uint8_t first, uint8_t second);
uint8_t is_home(uint8_t place);
#ifdef __SDCC
#include <gb/gb.h>
#define WORLD_CALL BANKED
#else
#define WORLD_CALL
#endif
uint8_t admit_items(const uint8_t *items, const uint8_t *slots, uint8_t count, uint8_t ticket) WORLD_CALL;
uint8_t release_items(const uint8_t *items, uint8_t count, uint8_t ticket) WORLD_CALL;
uint8_t rack_move(uint8_t from, uint8_t to) WORLD_CALL;
uint8_t carry_item(uint8_t id, uint8_t basis) WORLD_CALL;
uint8_t tape_available(void) WORLD_CALL;
uint8_t promise_for(uint8_t id) WORLD_CALL;
uint8_t packing_needed(void) WORLD_CALL;
uint8_t return_packed(uint8_t id) WORLD_CALL;
void reconcile_rack(void) WORLD_CALL;
uint8_t dispatch_crate(void) WORLD_CALL;
void unpack_all(void) WORLD_CALL;

#endif
