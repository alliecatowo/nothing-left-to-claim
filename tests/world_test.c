#include <assert.h>
#include <stdio.h>
#include <string.h>

#include "world.h"
#include "belongings.h"
#include "ledger.h"

static void assert_same_world(const World *before) {
    assert(memcmp(&world, before, sizeof(world)) == 0);
}

static void admit_one(uint8_t id, uint8_t slot, uint8_t ticket) {
    assert(admit_items(&id, &slot, 1, ticket));
}

static void release_one(uint8_t id, uint8_t ticket) {
    assert(release_items(&id, 1, ticket));
}

static void rack_positions_and_peak(void) {
    static const uint8_t ella[] = {ITEM_BURGUNDY, ITEM_HOLDALL, ITEM_ELLA_COAT, ITEM_ROSE};
    static const uint8_t ella_slots[] = {1, 2, 3, 4};
    static const uint8_t electrician[] = {ITEM_ELECTRIC_COAT, ITEM_LIGHTER};
    static const uint8_t electrician_slots[] = {6, 7};
    static const uint8_t flowers[] = {ITEM_FLOWER_COAT, ITEM_DAY1_FLOWERS};
    static const uint8_t flower_slots[] = {9, 10};
    uint8_t slot;

    world_reset();
    assert(free_rack() == RACK_SIZE);
    assert(!is_rack(LOC_NONE));
    assert(!is_rack(LOC_HOME));
    assert(rack_adjacent(LOC_RACK + 2, LOC_RACK + 3));
    assert(rack_adjacent(LOC_RACK + 3, LOC_RACK + 2));
    assert(!rack_adjacent(LOC_RACK + 3, LOC_RACK + 4));
    assert(!rack_adjacent(LOC_RACK, LOC_RACK + 4));
    assert(!rack_adjacent(LOC_RACK, LOC_RACK));
    assert(!rack_adjacent(LOC_HOME - 1, LOC_HOME));
    for (slot = LOC_RACK; slot != LOC_HOME; ++slot) {
        assert(is_rack(slot));
        admit_one(ITEM_JACKET, slot, 13);
        assert(object_at(slot) == ITEM_JACKET);
        assert(first_empty(slot, 1) == LOC_NONE);
        assert(free_rack() == RACK_SIZE - 1);
        release_one(ITEM_JACKET, 13);
        assert(first_empty(slot, 1) == slot);
    }

    world_reset();
    assert(admit_items(ella, ella_slots, 4, 12));
    admit_one(ITEM_JACKET, 5, 13);
    assert(admit_items(electrician, electrician_slots, 2, 14));
    admit_one(ITEM_ORNAMENT, 8, 15);
    assert(admit_items(flowers, flower_slots, 2, 16));
    assert(free_rack() == RACK_SIZE - 10);
    assert(first_empty(LOC_RACK, 10) == LOC_NONE);
    assert(first_empty(LOC_RACK, RACK_SIZE) == 11);
}

static void group_and_atomicity(void) {
    static const uint8_t pair[] = {ITEM_BURGUNDY, ITEM_HOLDALL};
    static const uint8_t slots[] = {1, 2};
    static const uint8_t occupied_slots[] = {3, 2};
    static const uint8_t duplicate_slots[] = {4, 4};
    static const uint8_t bad_slots[] = {1, LOC_HOME};
    static const uint8_t duplicate_item[] = {ITEM_LIGHTER, ITEM_LIGHTER};
    static const uint8_t mixed_group[] = {ITEM_HOLDALL, ITEM_JACKET};
    static const uint8_t bad_item[] = {ITEM_HOLDALL, NO_ITEM};
    World before;

    world_reset();
    admit_one(ITEM_JACKET, 3, 13);
    memcpy(&before, &world, sizeof(before));
    assert(!admit_items(pair, slots, 0, 12));
    assert(!admit_items(pair, slots, 5, 12));
    assert(!admit_items(pair, slots, 2, 0));
    assert(!admit_items(pair, occupied_slots, 2, 12));
    assert(!admit_items(pair, bad_slots, 2, 12));
    assert(!admit_items(pair, duplicate_slots, 2, 12));
    assert(!admit_items(duplicate_item, slots, 2, 12));
    assert(!admit_items(bad_item, slots, 2, 12));
    assert_same_world(&before);

    assert(admit_items(pair, slots, 2, 12));
    assert(world.item[ITEM_BURGUNDY].ticket == 12);
    assert(world.item[ITEM_HOLDALL].ticket == 12);
    assert(world.item[ITEM_HOLDALL].intake_day == 1);
    memcpy(&before, &world, sizeof(before));
    assert(!release_items(pair, 2, 13));
    assert(!release_items(mixed_group, 2, 12));
    assert(!release_items(bad_item, 2, 12));
    assert_same_world(&before);

    assert(release_items(pair, 2, 12));
    assert(world.item[ITEM_BURGUNDY].place == LOC_RETURNED);
    assert(world.item[ITEM_HOLDALL].place == LOC_RETURNED);
    assert(object_at(3) == ITEM_JACKET);
    assert(!release_items(pair, 2, 12));
}

static void relocation_and_holds(void) {
    const uint8_t final_slot = LOC_RACK + RACK_SIZE - 1;
    Object *rose = &world.item[ITEM_ROSE];
    Object *holdall = &world.item[ITEM_HOLDALL];
    World before;

    world_reset();
    admit_one(ITEM_ROSE, 1, 14);
    rose->basis = BASIS_HOLD;
    rose->due_day = 15;
    world.shift = 1;
    admit_one(ITEM_HOLDALL, 2, 22);
    holdall->basis = BASIS_HOLD;
    holdall->due_day = 15;

    memcpy(&before, &world, sizeof(before));
    assert(!rack_move(1, 2));
    assert(!rack_move(1, LOC_HOME));
    assert(!rack_move(3, final_slot));
    assert_same_world(&before);

    assert(rack_move(1, final_slot));
    assert(object_at(1) == NO_ITEM);
    assert(object_at(final_slot) == ITEM_ROSE);
    assert(rose->basis == BASIS_HOLD && rose->due_day == 15);
    assert(rose->intake_day == 1 && rose->ticket == 14);

    world.shift = 2;
    release_one(ITEM_HOLDALL, 22);
    assert(holdall->place == LOC_RETURNED && holdall->due_day == 0);
    assert(rose->place == final_slot && rose->due_day == 15);
    assert(free_rack() == RACK_SIZE - 1);
}

static void nested_photo(void) {
    Object *photo = &world.item[ITEM_PHOTO];
    const uint8_t photo_id = ITEM_PHOTO;
    const uint8_t slot = 2;

    world_reset();
    assert(object_at(LOC_NESTED) == ITEM_PHOTO);
    assert(!admit_items(&photo_id, &slot, 1, 13));
    admit_one(ITEM_JACKET, 1, 13);
    world.flags |= FLAG_PHOTO_KNOWN;
    assert(photo->place == LOC_NESTED);
    release_one(ITEM_JACKET, 13);
    assert(photo->place == LOC_NESTED);

    world.shift = 1;
    admit_one(ITEM_JACKET, 1, 23);
    assert(carry_item(ITEM_PHOTO, BASIS_TAKEN));
    assert(object_at(LOC_NESTED) == NO_ITEM);
    assert(place_item(ITEM_PHOTO, LOC_HOME + 5));
    release_one(ITEM_JACKET, 23);
    world.shift = 2;
    admit_one(ITEM_JACKET, 2, 33);
    assert(object_at(LOC_NESTED) == NO_ITEM);
    assert(object_at(LOC_HOME + 5) == ITEM_PHOTO);
    assert(photo->basis == BASIS_TAKEN);
}

static void home_and_packing(void) {
    Object *ornament = &world.item[ITEM_ORNAMENT];
    Object *flowers = &world.item[ITEM_FLOWERS];
    Object *lighter = &world.item[ITEM_LIGHTER];
    uint8_t slot;
    World before;

    world_reset();
    admit_one(ITEM_ORNAMENT, 1, 15);
    assert(carry_item(ITEM_ORNAMENT, BASIS_RELEASE));
    assert(object_at(1) == NO_ITEM);
    assert(carry_item(ITEM_FLOWERS, BASIS_GIFT));
    admit_one(ITEM_LIGHTER, 2, 14);
    assert(carry_item(ITEM_LIGHTER, BASIS_LOAN));
    assert(carry_item(ITEM_PHOTO, BASIS_TAKEN));
    admit_one(ITEM_JACKET, 3, 13);
    memcpy(&before, &world, sizeof(before));
    assert(!carry_item(ITEM_JACKET, BASIS_LOAN));
    assert(!carry_item(NO_ITEM, BASIS_GIFT));
    assert_same_world(&before);

    unpack_all();
    assert(object_at(LOC_BOX) == ITEM_PHOTO);
    assert(first_empty(LOC_BOX, BOX_SIZE) == LOC_NONE);
    assert(first_empty(LOC_CARRY, CARRY_SIZE) == LOC_CARRY);
    assert(flowers->basis == BASIS_GIFT);
    assert(lighter->basis == BASIS_LOAN);

    assert(place_item(ITEM_ORNAMENT, LOC_HOME));
    assert(place_item(ITEM_FLOWERS, LOC_HOME + 1));
    memcpy(&before, &world, sizeof(before));
    assert(!place_item(ITEM_LIGHTER, LOC_HOME));
    assert(!place_item(ITEM_LIGHTER, LOC_NESTED));
    assert(!place_item(ITEM_JACKET, LOC_HOME + 2));
    assert_same_world(&before);

    assert(!swap_home_items(ITEM_ORNAMENT, ITEM_JACKET));
    assert(!swap_home_items(ITEM_ORNAMENT, ITEM_ORNAMENT));
    assert(!swap_home_items(ITEM_ORNAMENT, NO_ITEM));
    assert_same_world(&before);
    assert(swap_home_items(ITEM_ORNAMENT, ITEM_FLOWERS));
    assert(object_at(LOC_HOME) == ITEM_FLOWERS);
    assert(object_at(LOC_HOME + 1) == ITEM_ORNAMENT);
    assert(ornament->basis == BASIS_RELEASE && ornament->ticket == 15);
    assert(flowers->basis == BASIS_GIFT);
    assert(swap_home_items(ITEM_ORNAMENT, ITEM_FLOWERS));

    world.promises = 3;
    assert(packing_needed() == 3);
    assert(carry_item(ITEM_ORNAMENT, ornament->basis));
    assert(packing_needed() == 2);
    assert(object_at(LOC_HOME) == NO_ITEM);
    assert(object_at(LOC_CARRY) == ITEM_ORNAMENT);
    assert(ornament->basis == BASIS_RELEASE && ornament->ticket == 15);
    for (slot = LOC_HOME; slot < LOC_BOX; ++slot) {
        if (slot == LOC_HOME + 3 || slot == LOC_HOME + 5) {
            assert(!place_item(ITEM_FLOWERS, slot));
            assert(object_at(slot) == NO_ITEM);
        } else {
            assert(place_item(ITEM_FLOWERS, slot));
            assert(object_at(slot) == ITEM_FLOWERS);
        }
    }
    assert(flowers->place == LOC_HOME + 4);
}

static void cassette_loan(void) {
    World before;
    uint8_t bag;
    world_reset();
    world.shift = 8;
    admit_one(ITEM_TAPE, LOC_RACK, 64);
    release_one(ITEM_TAPE, 64);
    assert(carry_item(ITEM_UMBRELLA, BASIS_LOAN));
    assert(carry_item(ITEM_FLOWERS, BASIS_GIFT));
    assert(carry_item(ITEM_HEART_KEYS, BASIS_GIFT));
    assert(carry_item(ITEM_PHOTO, BASIS_TAKEN));

    before = world;
    assert(!carry_item(ITEM_TAPE, BASIS_LOAN));
    assert_same_world(&before);
    assert(place_item(ITEM_FLOWERS, LOC_BOX));
    assert(carry_item(ITEM_TAPE, BASIS_LOAN));
    assert(tape_available());
    assert(place_item(ITEM_TAPE, LOC_HOME + 2));

    world.promises |= PROMISE_TAPE;
    world.radio_station = RADIO_TAPE;
    assert(packing_needed() == PROMISE_TAPE);
    bag = first_empty(LOC_CARRY, CARRY_SIZE);
    assert(place_item(ITEM_FLOWERS, bag));
    assert(!first_empty(LOC_CARRY, CARRY_SIZE));
    assert(rearrange_action(ITEM_TAPE, bag, ITEM_FLOWERS) == REARRANGE_SWAP);
    assert(swap_home_items(ITEM_TAPE, ITEM_FLOWERS));
    assert(object_at(bag) == ITEM_TAPE);
    assert(object_at(LOC_HOME + 2) == ITEM_FLOWERS);
    assert(!tape_available() && world.radio_station == RADIO_OFF);
    world.phase = PHASE_MORNING;
    assert(return_packed(ITEM_TAPE));
    assert(world.item[ITEM_TAPE].place == LOC_RETURNED);
    assert(world.item[ITEM_TAPE].ticket == 64);
    assert(world.phase == PHASE_HOME && !world.promises);
    assert(!return_packed(ITEM_TAPE));
}

static void full_year_ledger_capacity(void) {
    const uint8_t coats[] = {ITEM_SAL_COAT, ITEM_MIN_COAT};
    const uint8_t hooks[] = {1, 2};
    uint8_t ref;
    World before;
    world_reset();
    world.shift = SHIFT_COUNT - 1;
    for (ref = 0; ref < RECEIPT_CAPACITY - 1; ++ref) {
        admit_one(ITEM_REN_COAT, 1, 80);
        release_one(ITEM_REN_COAT, 80);
        ledger_sync();
    }
    before = world;
    assert(!admit_items(coats, hooks, 2, 83));
    assert_same_world(&before);
    assert(receipt_count == RECEIPT_CAPACITY - 1);
    admit_one(ITEM_SAL_COAT, 1, 83);
    assert(receipt_count == RECEIPT_CAPACITY);
    assert(!admit_items(&coats[1], &hooks[1], 1, 90));
    assert(receipts[0].current_ticket == 80 && receipts[0].status == RECEIPT_RETURNED);
    assert(receipts[receipt_count - 1].current_ticket == 83);
}

static void year_dates_and_history(void) {
    uint8_t i;
    world_reset();
    assert(SHIFT_COUNT == 54 && dates[SHIFT_COUNT - 1] == 365);
    for (i = YEAR_FIRST_SHIFT; i < SHIFT_COUNT; ++i)
        assert(dates[i] == dates[i - 1] + 7);
    for (i = 0; dates[i] != 253; ++i) assert(i + 1 < SHIFT_COUNT);
    world.shift = i;
    admit_one(ITEM_MIN_COAT, 1, 83);
    ledger_hold(ITEM_MIN_COAT, 260);
    assert(world.item[ITEM_MIN_COAT].due_day == 260);
    ++world.shift;
    release_one(ITEM_MIN_COAT, 83);
    ledger_sync();
    assert(receipts[0].intake_day == 253 && receipts[0].changed_day == 260);
    world.shift = SHIFT_COUNT - 1;
    admit_one(ITEM_MIN_COAT, 1, 84);
    reconcile_rack();
    assert(world.item[ITEM_MIN_COAT].intake_day == 365);
    assert(world.item[ITEM_MIN_COAT].due_day == 372);
    assert(receipts[1].intake_day == 365 && receipts[1].current_ticket == 84);
    assert(receipts[0].original_ticket == 83 && receipts[0].status == RECEIPT_RETURNED);
}

int main(void) {
    full_year_ledger_capacity();
    year_dates_and_history();
    rack_positions_and_peak();
    group_and_atomicity();
    relocation_and_holds();
    nested_photo();
    home_and_packing();
    cassette_loan();
    puts("World tests passed");
    return 0;
}
