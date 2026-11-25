#pragma bank 18

#include "belongings.h"
#include "render.h"
#include "world.h"

static const char *const anchors[] = {
    "Sill", "Shelf L", "Shelf R", "Door hook", "Bedside", "Wall clip"
};

static const char *const names[ITEM_COUNT] = {
    "Red bag", "Holdall", "Rose", "Jacket", "Photo", "Lighter", "Flowers", "Glass",
    "Ella's", "Work", "Slicker", "Bouquet", "Brolly", "Net bag", "Scarf", "Helmet",
    "Tools", "Keys", "Stub", "Amber", "Coat", "Tin", "Gloves", "Birds", "Brooch",
    "Lenses", "Camera", "Bell", "Map", "Punch", "Thermos", "Tape", "Buttons", "Thimble",
    "Ren's", "Enamel", "Chipped", "Boots", "Sal's", "Min's", "Score", "Gauge", "Fares", "Record"
};

void draw_home_objects(void) BANKED {
    uint8_t i, item;
    for (i = 0; i < ANCHOR_COUNT; ++i) {
        item = object_at(LOC_HOME + i);
        if (item != NO_ITEM && (item != ITEM_ORNAMENT || i != 0)) home_icon(i, item);
    }
}

uint8_t belongings_first_slot(void) BANKED {
    uint8_t slot, first = NO_ITEM;
    for (slot = 0; slot < LOC_NESTED - LOC_HOME; ++slot) {
        uint8_t id = object_at(LOC_HOME + slot);
        if (id == NO_ITEM) continue;
        if (slot < ANCHOR_COUNT + BOX_SIZE && (world.promises & promise_for(id))) return slot;
        if (first == NO_ITEM) first = slot;
    }
    return first;
}

uint8_t belongings_next_slot(uint8_t slot, uint8_t key) BANKED {
    uint8_t bag = ANCHOR_COUNT + BOX_SIZE;
    if (key & (J_LEFT | J_RIGHT)) {
        if (slot < ANCHOR_COUNT) return (key & J_LEFT) ? ANCHOR_COUNT : bag;
        return slot < bag ? slot + BOX_SIZE : slot - BOX_SIZE;
    }
    if (key & J_UP) {
        if (!slot) return bag - 1;
        if (slot == bag) return ANCHOR_COUNT - 1;
        return slot - 1;
    }
    if (slot == bag - 1 || slot == bag + CARRY_SIZE - 1) return 0;
    return slot + 1;
}

static void draw_return_count(void) {
    uint8_t owed = world.promises, unpacked = packing_needed();
    uint8_t total = 0, packed = 0;
    for (; owed; owed >>= 1, unpacked >>= 1) {
        total += owed & 1;
        packed += (owed & 1) && !(unpacked & 1);
    }
    label(1, 1, "Returns");
    marker(9, 1, '0' + packed);
    marker(10, 1, '/');
    marker(11, 1, '0' + total);
    label(13, 1, "packed");
}

static char slot_mark(uint8_t moving, uint8_t place, uint8_t id) {
    if (moving != NO_ITEM) {
        uint8_t action = rearrange_action(moving, place, id);
        if (action == REARRANGE_CANCEL) return '=';
        if (action == REARRANGE_PLACE || action == REARRANGE_SWAP) return '*';
    } else if (world.promises & promise_for(id)) return is_home(place) ? '!' : '+';
    return ' ';
}

static void draw_slot(uint8_t slot, uint8_t id, uint8_t focused, uint8_t moving) {
    uint8_t room = slot < ANCHOR_COUNT, in_bag = slot >= ANCHOR_COUNT + BOX_SIZE;
    uint8_t x = in_bag ? 10 : 0;
    uint8_t y = room ? 3 + slot : 11 + ((slot - ANCHOR_COUNT) % BOX_SIZE);
    uint8_t icon_x = room ? 11 : x + 1;
    char mark = slot_mark(moving, LOC_HOME + slot, id);

    if (focused) {
        focus_band(x, y, room ? 20 : 10);
        focus_marker_tile(x, y, '>');
        if (room) focus_label(1, y, anchors[slot]);
        if (id != NO_ITEM) focus_label(icon_x + 1, y, names[id]);
        else if (!room) focus_marker_tile(icon_x, y, '1' + (slot - ANCHOR_COUNT) % BOX_SIZE);
        focus_marker_tile(room ? 19 : x + 9, y, mark);
    } else {
        if (room) label(1, y, anchors[slot]);
        if (id != NO_ITEM) label(icon_x + 1, y, names[id]);
        else if (!room) marker(icon_x, y, '1' + (slot - ANCHOR_COUNT) % BOX_SIZE);
        if (mark != ' ') accent_marker(room ? 19 : x + 9, y, mark);
    }
    if (id != NO_ITEM) item_icon(icon_x, y, id);
}

static void draw_storage_count(uint8_t x, uint8_t filled) {
    marker(x, 10, '0' + filled);
    marker(x + 1, 10, '/');
    marker(x + 2, 10, '4');
}

static void draw_destination(uint8_t cursor) {
    if (cursor < ANCHOR_COUNT) label(1, 16, anchors[cursor]);
    else {
        label(1, 16, cursor < ANCHOR_COUNT + BOX_SIZE ? "Box slot" : "Bag slot");
        marker(10, 16, '1' + (cursor - ANCHOR_COUNT) % BOX_SIZE);
    }
}

void draw_belongings(uint8_t cursor, uint8_t moving) BANKED {
    uint8_t slot, action, mark, id, place;
    uint8_t box_count = 0, bag_count = 0;
    const char *command = "";
    accent_label(1, 0, moving == NO_ITEM ? "FLAT / BELONGINGS" : "FLAT / MOVE  * FITS");
    if (cursor == NO_ITEM) {
        accent_label(1, 12, "THE EMPTY BOX");
        label(1, 13, "Nothing to put away");
        label(1, 14, "tonight. The box is");
        label(1, 15, "under the bed.");
        label(1, 17, "B FLAT");
        return;
    }
    if (moving != NO_ITEM) label(1, 1, item_info[moving].name);
    else if (world.promises) draw_return_count();
    else label(1, 1, cursor < ANCHOR_COUNT ? "Left Box  Right Bag" : "< > Switch storage");

    accent_label(1, 2, "ROOM");
    accent_marker(0, 10, '<');
    accent_label(1, 10, "BOX");
    accent_label(11, 10, "BAG");
    accent_marker(19, 10, '>');
    for (slot = 0; slot < LOC_NESTED - LOC_HOME; ++slot) {
        id = object_at(LOC_HOME + slot);
        if (slot >= ANCHOR_COUNT && id != NO_ITEM) {
            if (slot < ANCHOR_COUNT + BOX_SIZE) ++box_count;
            else ++bag_count;
        }
        draw_slot(slot, id, slot == cursor, moving);
    }
    draw_storage_count(5, box_count);
    draw_storage_count(15, bag_count);
    place = LOC_HOME + cursor;
    id = object_at(place);
    if (moving != NO_ITEM) {
        action = rearrange_action(moving, place, id);
        if (action == REARRANGE_BLOCKED) label(1, 16, "DOESN'T FIT HERE");
        else if (action == REARRANGE_BLOCKED_SWAP) label(1, 16, "SWAP DOESN'T FIT");
        else if (action == REARRANGE_SWAP) {
            accent_label(1, 15, "SWAP WITH");
            label(1, 16, item_info[id].name);
            command = "A SWAP";
        } else if (action == REARRANGE_PLACE) {
            accent_label(1, 15, "MOVE TO");
            draw_destination(cursor);
            command = place >= LOC_CARRY && (world.promises & promise_for(moving)) ? "A PACK" : "A PLACE";
        } else {
            label(1, 16, "Current spot");
            command = "A CANCEL";
        }
        accent_label(1, 17, command);
        label(11, 17, "B CANCEL");
    } else {
        mark = slot_mark(NO_ITEM, place, id);
        if (mark == '!') accent_label(1, 15, "! PACK FOR RETURN");
        else if (mark == '+') accent_label(1, 15, "+ PACKED FOR RETURN");
        else if (id != NO_ITEM) label(1, 15, "Select to examine");
        if (id != NO_ITEM) label(1, 16, item_info[id].name);
        else if (world.promises) label(1, 16, "! PACK   + PACKED");
        else label(1, 16, "Empty");
        if (mark == '!')
            label(1, 17, first_empty(LOC_CARRY, CARRY_SIZE) ? "START PACK  A MOVE" : "START SWAP  A MOVE");
        else label(1, 17, id == NO_ITEM ? "B FLAT" : "A MOVE      B FLAT");
    }
}
