#ifdef __SDCC
#pragma bank 40
#endif
#include "world.h"
#include "ledger.h"

uint8_t admit_items(const uint8_t *items, const uint8_t *slots, uint8_t count, uint8_t ticket) WORLD_CALL {
    uint8_t i, j, place;
    Object *item;
    if (!ticket || !count || count > 4 || !ledger_room(count)) return 0;
    for (i = 0; i < count; ++i) {
        place = slots[i];
        if (items[i] >= ITEM_COUNT || !is_rack(place) || object_at(place) != NO_ITEM) return 0;
        item = &world.item[items[i]];
        if (item->place != LOC_NONE && item->place != LOC_RETURNED) return 0;
        for (j = 0; j < i; ++j)
            if (items[j] == items[i] || place == slots[j]) return 0;
    }
    for (i = 0; i < count; ++i) {
        item = &world.item[items[i]];
        item->place = slots[i];
        item->ticket = ticket;
        item->intake_day = dates[world.shift];
        item->due_day = 0;
        item->basis = BASIS_CHECK;
        item->depositor = SP_NONE;
        item->stated_owner = SP_NONE;
        ledger_admit(items[i]);
    }
    return 1;
}

uint8_t release_items(const uint8_t *items, uint8_t count, uint8_t ticket) WORLD_CALL {
    uint8_t i, j;
    uint16_t day = 0;
    Object *item;
    if (!ticket || !count || count > 4) return 0;
    for (i = 0; i < count; ++i) {
        if (items[i] >= ITEM_COUNT) return 0;
        item = &world.item[items[i]];
        if (item->ticket != ticket || !is_rack(item->place)) return 0;
        if (i && item->intake_day != day) return 0;
        day = item->intake_day;
        for (j = 0; j < i; ++j) if (items[j] == items[i]) return 0;
    }
    for (i = 0; i < count; ++i) {
        item = &world.item[items[i]];
        item->place = LOC_RETURNED;
        item->due_day = 0;
    }
    return 1;
}

uint8_t rack_move(uint8_t from, uint8_t to) WORLD_CALL {
    uint8_t id = object_at(from);
    if (!is_rack(from) || !is_rack(to) || id == NO_ITEM || object_at(to) != NO_ITEM) return 0;
    world.item[id].place = to;
    return 1;
}

uint8_t carry_item(uint8_t id, uint8_t basis) WORLD_CALL {
    uint8_t carry, source;
    if (id >= ITEM_COUNT) return 0;
    source = world.item[id].place;
    if (!is_rack(source) && !is_home(source) && source != LOC_NESTED &&
        !(source == LOC_NONE && (basis == BASIS_GIFT || basis == BASIS_LOAN)) &&
        !(source == LOC_RETURNED && basis == BASIS_LOAN)) return 0;
    carry = first_empty(LOC_CARRY, CARRY_SIZE);
    if (!carry) return 0;
    world.item[id].place = carry;
    world.item[id].basis = basis;
    if (id == ITEM_TAPE && (world.promises & PROMISE_TAPE) && world.radio_station == RADIO_TAPE)
        world.radio_station = RADIO_OFF;
    return 1;
}

uint8_t promise_for(uint8_t id) WORLD_CALL {
    if (id == ITEM_ORNAMENT) return PROMISE_ORNAMENT;
    if (id == ITEM_PHOTO) return PROMISE_PHOTO;
    if (id == ITEM_UMBRELLA) return PROMISE_UMBRELLA;
    if (id == ITEM_HEART_KEYS) return PROMISE_KEYS;
    if (id == ITEM_LONG_COAT) return PROMISE_COAT;
    if (id == ITEM_TAPE) return PROMISE_TAPE;
    return 0;
}

static uint8_t packed(uint8_t place) { return place >= LOC_CARRY && place < LOC_NESTED; }

uint8_t tape_available(void) WORLD_CALL {
    const Object *tape = &world.item[ITEM_TAPE];
    return tape->basis == BASIS_LOAN && (is_home(tape->place) ||
        (packed(tape->place) && !(world.promises & PROMISE_TAPE)));
}

uint8_t packing_needed(void) WORLD_CALL {
    uint8_t id, needed = 0, promise;
    for (id = 0; id < ITEM_COUNT; ++id) {
        promise = world.promises & promise_for(id);
        if (promise && !packed(world.item[id].place)) needed |= promise;
    }
    return needed;
}

uint8_t return_packed(uint8_t id) WORLD_CALL {
    uint8_t promise = promise_for(id);
    if (world.phase != PHASE_MORNING || !(world.promises & promise) ||
        !packed(world.item[id].place)) return 0;
    world.item[id].place = LOC_RETURNED;
    world.item[id].due_day = 0;
    if (id == ITEM_TAPE && world.radio_station == RADIO_TAPE) world.radio_station = RADIO_OFF;
    world.promises &= ~promise;
    if (!world.promises) world.phase = chapter_ends(world.shift) ? PHASE_COMPLETE : PHASE_HOME;
    return 1;
}

void reconcile_rack(void) WORLD_CALL {
    uint8_t id;
    Object *item;
    for (id = 0; id < ITEM_COUNT; ++id) {
        item = &world.item[id];
        if (is_rack(item->place) && item->basis == BASIS_CHECK) {
            item->basis = BASIS_UNCLAIMED;
            item->due_day = item->intake_day + 7;
        }
    }
}

uint8_t dispatch_crate(void) WORLD_CALL {
    uint8_t id, sent = 0;
    for (id = 0; id < ITEM_COUNT; ++id) {
        if (world.item[id].place == LOC_CRATE) {
            world.item[id].place = LOC_DONATED;
            ++sent;
        }
    }
    return sent;
}

void unpack_all(void) WORLD_CALL {
    uint8_t id, place;
    for (id = 0; id < ITEM_COUNT; ++id) {
        place = world.item[id].place;
        if (packed(place) && !(world.promises & promise_for(id))) {
            place = first_empty(LOC_BOX, BOX_SIZE);
            if (place) world.item[id].place = place;
        }
    }
}
