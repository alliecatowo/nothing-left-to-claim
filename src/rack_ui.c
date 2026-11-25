#pragma bank 30

#include "game_help.h"
#include "rack_ui.h"
#include "render.h"
#include "world.h"
#include "workbook.h"

uint8_t rack_pick_index(const RackState *rack, uint8_t place) BANKED {
    uint8_t i;
    for (i = 0; i < rack->picked; ++i)
        if (rack->chosen[i] == place) return i;
    return RACK_NO_PICK;
}

uint8_t rack_matches_pickup(const RackState *rack, uint8_t item) BANKED {
    uint8_t i;
    for (i = 0; i < rack->total; ++i)
        if (rack->expected[i] == item) return 1;
    return 0;
}

uint8_t rack_first_selectable(const RackState *rack) BANKED {
    uint8_t pos, id;
    for (pos = 0; pos < RACK_SIZE; ++pos) {
        id = object_at(LOC_RACK + pos);
        if (rack_pick_index(rack, LOC_RACK + pos) != RACK_NO_PICK) continue;
        if (rack->mode == RACK_RETURN) {
            if (rack_matches_pickup(rack, id)) return pos;
        } else if ((rack->mode == RACK_INTAKE) == (id == NO_ITEM)) return pos;
    }
    return 0;
}

static uint8_t uses_tray(uint8_t id) {
    switch (id) {
        case ITEM_LIGHTER:
        case ITEM_ORNAMENT:
        case ITEM_EARRINGS:
        case ITEM_BROOCH:
        case ITEM_BELL:
        case ITEM_THERMOS:
        case ITEM_BUTTON_TIN:
        case ITEM_THIMBLE:
            return 1;
        default:
            return 0;
    }
}

static uint8_t beside_first(const RackState *rack, uint8_t place) {
    return rack->second_in_pair && rack->picked == rack->second_in_pair &&
        rack_adjacent(rack->chosen[rack->second_in_pair - 1], place);
}

uint8_t rack_pair_space(const RackState *rack) BANKED {
    uint8_t place;
    if (!rack->second_in_pair || rack->picked != rack->second_in_pair) return LOC_NONE;
    for (place = LOC_RACK; place < LOC_HOME; ++place)
        if (beside_first(rack, place) && object_at(place) == NO_ITEM &&
            rack_pick_index(rack, place) == RACK_NO_PICK) return place;
    return LOC_NONE;
}

/* An error can point the player at a valid hook without moving any belongings.
   Reuse the same pickup and pairing rules as the ordinary rack controls. */
static uint8_t repair_target(const RackState *rack) {
    uint8_t place, item;
    if (rack->error < RACK_ALREADY_PICKED) return LOC_NONE;
    if (rack->mode == RACK_BROWSE)
        return rack->move_from ? first_empty(LOC_RACK, RACK_SIZE) : LOC_NONE;
    if (rack->picked >= rack->total) return LOC_NONE;
    if (rack->mode == RACK_INTAKE) {
        place = rack_pair_space(rack);
        if (place) return place;
    }
    place = LOC_RACK + rack_first_selectable(rack);
    item = object_at(place);
    if (rack_pick_index(rack, place) != RACK_NO_PICK) return LOC_NONE;
    if (rack->mode == RACK_RETURN) return rack_matches_pickup(rack, item) ? place : LOC_NONE;
    return item == NO_ITEM ? place : LOC_NONE;
}

uint8_t rack_refocus_after_error(RackState *rack) BANKED {
    uint8_t place = repair_target(rack);
    if (!place) return 0;
    rack->cursor = place - LOC_RACK;
    rack->error = 0;
    return 1;
}

static const char *intake_guide(const RackState *rack) {
    uint8_t second = rack->second_in_pair;
    if (!second) return rack->picked == rack->total ? "TEAR OFF THEIR SLIP" : "PICK AN EMPTY HOOK";
    if (rack->picked == rack->total)
        return rack_adjacent(rack->chosen[second - 1], rack->chosen[second]) ?
            "PAIR TOGETHER / OK" : "PAIR APART / OK";
    if (rack->picked == second - 1) return "PAIR IF ROOM";
    if (rack->picked != second) return "PICK AN EMPTY HOOK";
    return rack_pair_space(rack) ? "* BESIDE FIRST" : "NO ROOM TO PAIR";
}

static void rack_cell(const RackState *rack, uint8_t hook) {
    uint8_t x = 1 + (hook & 3) * 5, y = 2 + (hook >> 2) * 3;
    uint8_t place = LOC_RACK + hook, id = object_at(place);
    uint8_t pick = rack_pick_index(rack, place), ticket = 0;
    char row = 'A' + (hook >> 2), col = '1' + (hook & 3);
    char badge = ' ', status = ' ';
    const char *code;

    if (id != NO_ITEM) {
        ticket = world.item[id].ticket;
        if (world.item[id].basis == BASIS_HOLD) status = 'H';
        else if (world.item[id].basis == BASIS_UNCLAIMED) status = 'U';
    } else if (rack->mode == RACK_INTAKE && pick != RACK_NO_PICK) {
        id = rack->expected[pick];
        ticket = rack->ticket;
    }
    if (status == ' ' && uses_tray(id)) status = 'T';
    if (pick != RACK_NO_PICK) badge = '+';
    else if (place == rack->move_from) badge = '=';
    else if (rack->mode == RACK_RETURN && rack_matches_pickup(rack, id)) badge = '*';
    else if (id == NO_ITEM && (rack->move_from || beside_first(rack, place))) badge = '*';
    code = id == NO_ITEM ? "--" : item_info[id].rack;

    if (hook == rack->cursor) {
        focus_band(x - 1, y, 5);
        focus_band(x - 1, y + 1, 5);
        focus_band(x - 1, y + 2, 5);
        focus_marker_tile(x - 1, y, '>');
        focus_marker_tile(x, y, row);
        focus_marker_tile(x + 1, y, col);
        focus_marker_tile(x + 2, y, badge);
        focus_label(x, y + 1, code);
        focus_marker_tile(x + 2, y + 1, status);
        if (id != NO_ITEM) {
            focus_marker_tile(x, y + 2, '0' + ticket / 10 % 10);
            focus_marker_tile(x + 1, y + 2, '0' + ticket % 10);
        }
    } else {
        marker(x, y, row);
        marker(x + 1, y, col);
        if (badge != ' ') {
            accent_marker(x + 2, y, badge);
            accent_label(x, y + 1, code);
        } else if (id == NO_ITEM) accent_label(x, y + 1, code);
        else label(x, y + 1, code);
        if (id != NO_ITEM) number(x, y + 2, ticket);
        if (status != ' ') accent_marker(x + 2, y + 1, status);
    }
    if (id != NO_ITEM) item_icon(x + 3, y + 1, id);
}

static void rack_status(uint8_t id) {
    const Object *item = &world.item[id];
    if (id == ITEM_BURGUNDY && (item->state & BAG_ZIP_OPEN))
        accent_label(1, 16, "Zipper open");
    else if (id == ITEM_JACKET && (item->state & JACKET_FLAP_OPEN))
        accent_label(1, 16, "Inner flap open");
    else if (item->basis == BASIS_UNCLAIMED) label(1, 16, "UNCLAIMED");
    else if (item->depositor != SP_NONE) {
        label(1, 16, "BY");
        label(4, 16, speakers[item->depositor]);
    } else label(1, 16, "SEL EXAMINE ITEM");
}

static void rack_details(const RackState *rack, uint8_t id, uint8_t pick) {
    if (rack->move_from) {
        uint8_t source = rack->move_from - LOC_RACK;
        uint8_t item = object_at(rack->move_from);
        label(1, 14, item_info[item].name);
        label(1, 15, "MOVING FROM");
        marker(13, 15, 'A' + (source >> 2));
        marker(14, 15, '1' + (source & 3));
    } else if (id != NO_ITEM) {
        label(1, 14, item_info[id].name);
        label(1, 15, "TICKET");
        number(8, 15, world.item[id].ticket);
        if (world.item[id].due_day) {
            label(12, 15, "TO D");
            draw_day_number(17, 15, world.item[id].due_day);
        } else if (uses_tray(id)) label(11, 15, "IN TRAY");
    } else if (rack->mode == RACK_INTAKE) {
        if (pick != RACK_NO_PICK) {
            label(1, 14, item_info[rack->expected[pick]].name);
            label(1, 15, uses_tray(rack->expected[pick]) ? "PENDING IN TRAY" : "PENDING CHECK IN");
        } else if (rack->picked < rack->total) {
            label(1, 14, item_info[rack->expected[rack->picked]].name);
            label(1, 15, uses_tray(rack->expected[rack->picked]) ?
                "SET IN PADDED TRAY" : "SEL EXAMINE ITEM");
        } else label(1, 14, "CHECK MARKED HOOKS");
    } else label(1, 14, "EMPTY HOOK");
}

static const char *rack_controls(const RackState *rack, uint8_t place, uint8_t id, uint8_t pick) {
    if (rack->move_from) {
        if (place == rack->move_from) return "A/B CANCEL";
        return id == NO_ITEM ? "A PLACE   B CANCEL" : "B CANCEL";
    }
    if (rack->mode == RACK_BROWSE) return id == NO_ITEM ? "B BACK" : "A MOVE SEL VIEW";
    if (pick != RACK_NO_PICK && rack->mode == RACK_RETURN && (world.work_skills & SKILL_GATHER))
        return "A GATHER   B UNDO";
    if (pick != RACK_NO_PICK) return rack->mode == RACK_RETURN ? "D-PAD MOVE  B UNDO" : "SEL VIEW   B UNDO";
    if (rack->mode == RACK_INTAKE && id == NO_ITEM) {
        if (uses_tray(rack->expected[rack->picked]))
            return rack->picked ? "A SET DOWN B UNDO" : "A SET DOWN B BACK";
        return rack->picked ? "A PLACE    B UNDO" : "A PLACE    B BACK";
    }
    if (rack->mode == RACK_RETURN && rack_matches_pickup(rack, id))
        return rack->picked ? "A PICK     B UNDO" : "A PICK     B BACK";
    if (id != NO_ITEM) return rack->picked ? "SEL VIEW   B UNDO" : "SEL VIEW   B BACK";
    return rack->picked ? "B UNDO" : "B BACK";
}

void draw_rack(const RackState *rack) BANKED {
    uint8_t i, place = LOC_RACK + rack->cursor, id = object_at(place);
    uint8_t pick = rack_pick_index(rack, place);
    uint8_t target = repair_target(rack);
    static const char *const errors[] = {
        "Check the selection", "Already picked", "Hook occupied", "Empty hook",
        "Different ticket", "Outside this pickup"
    };
    if (rack->mode == RACK_BROWSE) {
        uint8_t free = free_rack();
        accent_label(1, 0, "COAT RACK");
        number(15, 0, RACK_SIZE - free);
        marker(17, 0, '/');
        number(18, 0, RACK_SIZE);
        accent_label(1, 1, rack->move_from ? (free ? "* OPEN TO MOVE" : "NO EMPTY HOOKS") :
            rack->from_log ? "B TO TICKET DETAIL" : free == RACK_SIZE ? "ALL HOOKS OPEN" : "H HOLD U UNCLAIMED");
    } else {
        accent_label(1, 0, rack->mode == RACK_INTAKE ? "CHECK IN / NO." : "PICKUP / NO.");
        number(17, 0, rack->ticket);
        if (rack->mode == RACK_INTAKE) accent_label(1, 1, intake_guide(rack));
        else if (rack->picked == rack->total)
            accent_label(1, 1, rack->total == 1 ? "HAND IT BACK" : "HAND THEM BACK");
        else if (pick != RACK_NO_PICK && (world.work_skills & SKILL_GATHER))
            accent_label(1, 1, "GATHER THIS SLIP");
        else if (rack->picked) accent_label(1, 1, "MOVE TO NEXT *");
        else accent_label(1, 1, "* ON THIS PICKUP");
    }
    for (i = 0; i < RACK_SIZE; ++i) rack_cell(rack, i);
    rack_details(rack, id, pick);
    if (rack->error) accent_label(1, 16, errors[rack->error - RACK_CHECK_SELECTION]);
    else if (rack->mode != RACK_BROWSE) {
        marker(1, 16, '0' + rack->picked);
        marker(2, 16, '/');
        marker(3, 16, '0' + rack->total);
        label(5, 16, "SELECTED");
    } else if (!rack->move_from && id != NO_ITEM) rack_status(id);
    if (target) {
        uint8_t hook = target - LOC_RACK;
        focus_band(0, 17, 11);
        focus_label(1, 17, "A FIND");
        focus_marker_tile(8, 17, 'A' + (hook >> 2));
        focus_marker_tile(9, 17, '1' + (hook & 3));
        label(12, 17, rack->move_from ? "B CANCEL" : rack->picked ? "B UNDO" : "B BACK");
    } else if (rack->mode != RACK_BROWSE && rack->picked == rack->total) {
        focus_band(0, 17, 10);
        focus_label(1, 17, "A CONFIRM");
        label(12, 17, "B UNDO");
    } else label(1, 17, rack_controls(rack, place, id, pick));
}
