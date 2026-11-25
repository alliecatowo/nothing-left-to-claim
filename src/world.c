#include "world.h"
#include "ledger.h"
#include <string.h>

World world;
const uint16_t dates[SHIFT_COUNT] = {1, 8, 15, 18, 22, 29, 36, 43, 50, 57, 64, 71, 78, 85, 92,
    99, 106, 113, 120, 127, 134, 141, 148, 155, 162, 169, 176, 183, 190, 197, 204, 211, 218, 225, 232, 239, 246, 253, 260, 267, 274, 281, 288, 295, 302, 309, 316, 323, 330, 337, 344, 351, 358, 365};

uint8_t chapter_ends(uint8_t shift) {
    return shift == FIRST_CHAPTER_SHIFTS - 1 || shift == MATINEE_FIRST_SHIFT - 1 || shift == MATINEE_LAST_SHIFT || shift == SHIFT_COUNT - 1;
}

void world_reset(void) {
    memset(&world, 0, sizeof(world));
    ledger_reset();
    world.music = 1;
    world.sound = 1;
    world.item[ITEM_PHOTO].place = LOC_NESTED;
}

uint8_t object_at(uint8_t place) {
    uint8_t id;
    for (id = 0; id < ITEM_COUNT; ++id)
        if (world.item[id].place == place) return id;
    return NO_ITEM;
}

uint8_t first_empty(uint8_t place, uint8_t length) {
    for (; length; --length, ++place)
        if (object_at(place) == NO_ITEM) return place;
    return 0;
}

uint8_t is_rack(uint8_t place) { return place >= LOC_RACK && place < LOC_HOME; }
uint8_t is_home(uint8_t place) { return place >= LOC_HOME && place < LOC_CARRY; }

uint8_t rack_adjacent(uint8_t first, uint8_t second) {
    if (!is_rack(first) || !is_rack(second)) return 0;
    first -= LOC_RACK;
    second -= LOC_RACK;
    return (first >> 2) == (second >> 2) && (first + 1 == second || second + 1 == first);
}

uint8_t free_rack(void) {
    uint8_t id, count = RACK_SIZE;
    for (id = 0; id < ITEM_COUNT; ++id)
        if (is_rack(world.item[id].place)) --count;
    return count;
}
