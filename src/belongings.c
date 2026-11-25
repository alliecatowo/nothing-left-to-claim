#ifdef __SDCC
#pragma bank 18
#endif

#include "belongings.h"
#include "world.h"

static uint8_t portable_place(uint8_t place) {
    return place >= LOC_HOME && place < LOC_NESTED;
}

static uint8_t fits(uint8_t item, uint8_t place) {
    if (!portable_place(place)) return 0;
    switch (place - LOC_HOME) {
        case 0:
            return item == ITEM_LEAKY_MUG || item == ITEM_ORNAMENT || item == ITEM_FLOWERS || item == ITEM_LIGHTER;
        case 1:
        case 2:
            return item != ITEM_JACKET && item != ITEM_ROSE && item != ITEM_LONG_COAT;
        case 3:
            return item == ITEM_UMBRELLA || item == ITEM_JACKET ||
                item == ITEM_ROSE || item == ITEM_LONG_COAT ||
                item == ITEM_BURGUNDY || item == ITEM_HOLDALL;
        case 5:
            return item == ITEM_PHOTO;
        default:
            return 1;
    }
}

uint8_t rearrange_action(uint8_t item, uint8_t place, uint8_t occupant) BELONGINGS_CALL {
    if (item >= ITEM_COUNT || !portable_place(world.item[item].place)) return REARRANGE_BLOCKED;
    if (item == occupant) return REARRANGE_CANCEL;
    if (!fits(item, place)) return REARRANGE_BLOCKED;
    if (occupant == NO_ITEM) return REARRANGE_PLACE;
    return fits(occupant, world.item[item].place) ? REARRANGE_SWAP : REARRANGE_BLOCKED_SWAP;
}

static void check_tape(void) {
    if (world.radio_station == RADIO_TAPE && !tape_available()) world.radio_station = RADIO_OFF;
}

uint8_t place_item(uint8_t id, uint8_t destination) BELONGINGS_CALL {
    if (id >= ITEM_COUNT || !portable_place(world.item[id].place) ||
        !fits(id, destination) || object_at(destination) != NO_ITEM) return 0;
    world.item[id].place = destination;
    check_tape();
    return 1;
}

uint8_t swap_home_items(uint8_t first, uint8_t second) BELONGINGS_CALL {
    uint8_t from, to;
    if (first >= ITEM_COUNT || second >= ITEM_COUNT || first == second) return 0;
    from = world.item[first].place;
    to = world.item[second].place;
    if (from == to || !fits(first, to) || !fits(second, from)) return 0;
    world.item[first].place = to;
    world.item[second].place = from;
    check_tape();
    return 1;
}
