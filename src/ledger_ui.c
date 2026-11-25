#pragma bank 30

#include "ledger_ui.h"
#include "game_help.h"
#include "ledger.h"
#include "content.h"
#include "render.h"
#include "world.h"
#include "workbook.h"

#define PAGE_ROWS 6

static uint8_t focus, detail, purpose, context_receipt;
static uint8_t rack_only, shown, rack_receipts[RACK_SIZE];

static const char *const states[] = {
    "On rack", "Held", "Unclaimed", "Released",
    "Missing", "In crate", "Donated", "Returned"
};
static const char marks[] = "AHULMCDR";

static const char *receipt_state_name(uint8_t status) {
    uint8_t state = status & RECEIPT_STATE_MASK;
    if (state == RECEIPT_RELEASED && (status & RECEIPT_WAS_LOANED)) return "On loan";
    return states[state];
}

static void digits(char *text, uint8_t value) {
    text[0] = '0' + value / 10 % 10;
    text[1] = '0' + value % 10;
}

static void receipt_id(uint8_t x, uint8_t y, uint8_t id) {
    marker(x, y, '#');
    marker(x + 1, y, '0' + id / 100);
    number(x + 2, y, id);
}

static void hook_name(uint8_t x, uint8_t y, uint8_t hook) {
    if (hook) {
        --hook;
        marker(x, y, 'A' + (hook >> 2));
        marker(x + 1, y, '1' + (hook & 3));
    } else label(x, y, "--");
}

void history_open(void) BANKED {
    focus = detail = purpose = rack_only = 0;
    shown = receipt_count;
}

void history_open_receipt(uint8_t receipt, uint8_t reason) BANKED {
    context_receipt = receipt <= receipt_count ? receipt : 0;
    purpose = reason;
}

static void filter_history(void) {
    uint8_t index = receipt_count;
    const Object *item;
    focus = 0;
    rack_only ^= 1;
    shown = receipt_count;
    if (!rack_only) return;
    shown = 0;
    while (index) {
        item = &world.item[receipts[index - 1].item];
        if (item->receipt == index && is_rack(item->place))
            rack_receipts[shown++] = index - 1;
        --index;
    }
}

void history_open_rack(void) BANKED {
    history_open();
    filter_history();
}

static uint8_t ordered_receipt(uint8_t position) {
    return rack_only ? rack_receipts[position] : receipt_count - position - 1;
}

uint8_t history_live_hook(void) BANKED {
    uint8_t index;
    const Object *item;
    if (!detail || purpose || !shown || !(world.work_skills & SKILL_TRACE)) return LOC_NONE;
    index = ordered_receipt(focus);
    item = &world.item[receipts[index].item];
    return item->receipt == index + 1 && is_rack(item->place) ? item->place : LOC_NONE;
}

uint8_t history_input(uint8_t key, uint8_t at_counter) BANKED {
    uint8_t step;
    if (purpose) {
        if (key & J_B) return HISTORY_BACK;
        if ((key & J_A) && purpose == HISTORY_MATCH && context_receipt) return HISTORY_USE_SLIP;
        return HISTORY_STAY;
    }
    if (key & J_B) {
        if (!detail) return HISTORY_BACK;
        detail = 0;
    } else if ((key & J_SELECT) && at_counter && history_live_hook()) return HISTORY_TRACE;
    else if ((key & J_A) && shown) detail ^= 1;
    else if (!detail && (key & J_SELECT)) filter_history();
    else if (!detail && shown) {
        step = key & (J_LEFT | J_RIGHT) ? PAGE_ROWS : 1;
        if (key & (J_UP | J_LEFT)) focus = focus >= step ? focus - step : 0;
        else if (key & (J_DOWN | J_RIGHT))
            focus = focus + step < shown ? focus + step : shown - 1;
    }
    return HISTORY_STAY;
}

static void draw_detail(uint8_t index) {
    const Receipt *row = &receipts[index];
    const Object *item = &world.item[row->item];
    accent_label(1, 0, purpose ? "CHECK IN SLIP" : "TICKET DETAIL");
    receipt_id(15, 0, index + 1);
    rule(1);
    label(1, 3, item_info[row->item].name);
    label(1, 5, "Intake date");
    draw_day_number(16, 5, row->intake_day);
    label(1, 6, "Original slip");
    number(16, 6, row->original_ticket);
    label(1, 7, "Latest slip");
    number(16, 7, row->current_ticket);
    label(1, 9, "Last hook");
    hook_name(16, 9, row->hook);
    label(1, 10, "By");
    label(7, 10, row->depositor ? speakers[row->depositor] : "Unrecorded");
    label(1, 11, "Owner");
    label(7, 11, row->stated_owner ? speakers[row->stated_owner] : "Unrecorded");
    label(1, 13, receipt_state_name(row->status));
    label(12, 13, "Day");
    draw_day_number(16, 13, row->changed_day);
    if (item->receipt == index + 1 && item->basis == BASIS_HOLD && is_rack(item->place)) {
        label(1, 14, "Review day");
        draw_day_number(16, 14, item->due_day);
    }
    if (item->receipt == index + 1 && item->basis == BASIS_GIFT)
        label(1, 15, "Given at pickup");
    else if (row->status & RECEIPT_WAS_MISSING) label(1, 15, "Missing entry");
    else if (row->status & RECEIPT_WAS_RELEASED) label(1, 15, "Staff release");
    else if (row->status & RECEIPT_WAS_LOANED)
        label(1, 15, (row->status & RECEIPT_STATE_MASK) == RECEIPT_RETURNED ? "Loan returned" : "Personal loan");
}

void history_draw(uint8_t at_counter) BANKED {
    uint8_t start, i, y, index, status;
    const Receipt *row;
    const char *code;
    char line[] = "#000 00 00  --  -";
    if (purpose || detail) {
        if (!purpose) draw_detail(ordered_receipt(focus));
        else if (context_receipt) draw_detail(context_receipt - 1);
        else {
            accent_label(1, 0, "CHECK IN SLIP");
            rule(1);
            label(1, 7, "No intake entry.");
        }
        if (purpose == HISTORY_MATCH && context_receipt) {
            accent_label(1, 16, "Matches the claim");
            accent_label(1, 17, "A USE SLIP  B BACK");
        } else {
            if (purpose == HISTORY_MISMATCH && context_receipt)
                accent_label(1, 16, "Entry differs");
            accent_label(1, 17, at_counter && history_live_hook() ? "SEL HOOK    B BACK" : "B BACK");
        }
        return;
    }
    accent_label(1, 0, rack_only ? "RACK TICKETS" : "TICKET HISTORY");
    rule(1);
    label(1, 2, rack_only ? "SEL SHOW ALL" : "SEL SHOW ON RACK");
    if (!shown) {
        label(1, 7, rack_only ? "No rack receipts." : "No receipts yet.");
        accent_label(1, 17, at_counter ? "B COUNTER" : "B BACK");
        return;
    }
    accent_label(1, 3, "REF DAY  NO  ITEM");
    start = focus / PAGE_ROWS * PAGE_ROWS;
    for (i = 0; i < PAGE_ROWS && start + i < shown; ++i) {
        index = ordered_receipt(start + i);
        row = &receipts[index];
        y = 5 + i * 2;
        code = item_info[row->item].rack;
        status = row->status & RECEIPT_STATE_MASK;
        line[1] = '0' + (index + 1u) / 100u;
        digits(line + 2, index + 1);
        if (row->intake_day >= 100) {
            line[5] = '0' + row->intake_day / 100;
            digits(line + 6, row->intake_day % 100);
        } else {
            digits(line + 5, row->intake_day);
            line[7] = ' ';
        }
        digits(line + 9, row->current_ticket);
        line[8] = ' ';
        line[12] = code[0];
        line[13] = code[1];
        line[16] = marks[status];
        if (start + i == focus) {
            focus_choice(0, y, 20, line);
            label(1, 16, receipt_state_name(row->status));
        } else label(1, y, line);
    }
    accent_label(1, 17, at_counter ? "A VIEW   B COUNTER" : "A VIEW      B BACK");
}

uint8_t closing_crate_count(void) BANKED {
    uint8_t id, count = 0;
    for (id = 0; id < ITEM_COUNT; ++id)
        if (world.item[id].place == LOC_CRATE) ++count;
    return count;
}

static void closing_count(uint8_t row, const char *category, uint8_t count) {
    label(1, row, category);
    number(17, row, count);
}

static uint8_t needs_review(const Object *item) {
    return item->basis == BASIS_CHECK || (world.shift &&
        item->due_day > dates[world.shift - 1] && item->due_day <= dates[world.shift]);
}

uint8_t quiet_closing(void) BANKED {
    uint8_t id;
    if (!world.shift) return 0;
    for (id = 0; id < ITEM_COUNT; ++id) {
        const Object *item = &world.item[id];
        if (item->place == LOC_CRATE) return 0;
        if (is_rack(item->place) && needs_review(item)) return 0;
    }
    return 1;
}

void draw_closing_sheet(void) BANKED {
    uint8_t i, j;
    uint16_t day = dates[world.shift];
    uint8_t intake = 0, collected = 0, occupied = 0, held = 0, unclaimed = 0, review = 0, slips = 0;
    uint8_t ticket[RACK_SIZE];
    uint16_t intake_day[RACK_SIZE];
    const Object *item;

    for (i = 0; i < receipt_count; ++i) {
        const Receipt *row = &receipts[i];
        uint8_t arrived = row->intake_day == day;
        if (arrived) ++intake;
        /* An old save can know that a coat went home without retaining its
           hook or its handover date. It did not just leave on the import day. */
        if (row->changed_day == day && (row->status & RECEIPT_STATE_MASK) == RECEIPT_RETURNED &&
            (arrived || row->hook)) ++collected;
    }
    for (i = 0; i < ITEM_COUNT; ++i) {
        item = &world.item[i];
        if (!is_rack(item->place)) continue;
        ++occupied;
        held += item->basis == BASIS_HOLD;
        unclaimed += item->basis == BASIS_UNCLAIMED;
        review += needs_review(item);
        for (j = 0; j < slips; ++j)
            if (ticket[j] == item->ticket && intake_day[j] == item->intake_day) break;
        if (j == slips) {
            ticket[slips] = item->ticket;
            intake_day[slips++] = item->intake_day;
        }
    }

    accent_label(1, 0, "CLOSING SHEET");
    label(15, 0, "D");
    draw_day_number(17, 0, day);
    accent_label(1, 5, "THIS SHIFT");
    closing_count(6, "Checked in", intake);
    closing_count(7, "Picked up", collected);
    rule(8);
    accent_label(1, 9, "ON THE RACK");
    number(14, 9, occupied);
    marker(16, 9, '/');
    number(17, 9, RACK_SIZE);
    closing_count(10, "On hold", held);
    closing_count(11, "Unclaimed", unclaimed);
    closing_count(12, "Needs review", review);
    closing_count(13, "Open slips", slips);
    closing_count(14, "Donation crate", closing_crate_count());
    if (quiet_closing()) {
        label(1, 15, "RIGHT Do each task");
        focus_command(16, "Close up and leave");
    } else focus_command(16, "Sign off");
    label(1, 17, "SEL RACK LOG B BACK");
}
