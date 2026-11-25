#ifdef __SDCC
#pragma bank 18
#endif

#include "ledger.h"
#include "world.h"

Receipt receipts[RECEIPT_CAPACITY];
uint8_t receipt_count;

void ledger_reset(void) LEDGER_CALL { receipt_count = 0; }

uint8_t ledger_room(uint8_t needed) LEDGER_CALL {
    return needed <= RECEIPT_CAPACITY - receipt_count;
}

void ledger_admit(uint8_t id) LEDGER_CALL {
    Object *item = &world.item[id];
    Receipt *row = &receipts[receipt_count++];
    item->receipt = receipt_count;
    row->item = id;
    row->original_ticket = row->current_ticket = item->ticket;
    row->intake_day = row->changed_day = item->intake_day;
    row->depositor = item->depositor;
    row->stated_owner = item->stated_owner;
    row->hook = is_rack(item->place) ? item->place : 0;
    row->status = RECEIPT_OPEN;
}

void ledger_hold(uint8_t id, uint16_t review_day) LEDGER_CALL {
    Object *item = &world.item[id];
    if (!is_rack(item->place)) return;
    if (item->receipt && (item->basis != BASIS_HOLD || item->due_day != review_day))
        receipts[item->receipt - 1].changed_day = dates[world.shift];
    item->basis = BASIS_HOLD;
    item->due_day = review_day;
}

static uint8_t item_state(const Object *item) {
    if (item->place == LOC_RETURNED) return RECEIPT_RETURNED;
    if (item->place == LOC_DONATED) return RECEIPT_DONATED;
    if (item->place == LOC_CRATE) return RECEIPT_CRATED;
    switch (item->basis) {
        case BASIS_HOLD: return RECEIPT_HELD;
        case BASIS_UNCLAIMED: return RECEIPT_UNCLAIMED;
        case BASIS_GIFT: return RECEIPT_RETURNED;
        case BASIS_LOAN:
        case BASIS_RELEASE: return RECEIPT_RELEASED;
        case BASIS_TAKEN: return RECEIPT_MISSING;
        default: return RECEIPT_OPEN;
    }
}

void ledger_sync(void) LEDGER_CALL {
    uint8_t id, status, markers, hook;
    Object *item;
    Receipt *row;
    for (id = 0; id < ITEM_COUNT; ++id) {
        item = &world.item[id];
        if (!item->receipt) continue;
        row = &receipts[item->receipt - 1];
        if (item->basis == BASIS_GIFT && (row->status & RECEIPT_STATE_MASK) == RECEIPT_RETURNED) continue;
        status = item_state(item);
        markers = row->status & ~RECEIPT_STATE_MASK;
        if (item->basis == BASIS_RELEASE) markers |= RECEIPT_WAS_RELEASED;
        if (item->basis == BASIS_TAKEN) markers |= RECEIPT_WAS_MISSING;
        if (item->basis == BASIS_LOAN) markers |= RECEIPT_WAS_LOANED;
        hook = is_rack(item->place) ? item->place : row->hook;
        if ((row->status & RECEIPT_STATE_MASK) != status ||
            row->current_ticket != item->ticket || row->hook != hook) {
            row->changed_day = dates[world.shift];
        }
        row->current_ticket = item->ticket;
        row->depositor = item->depositor;
        row->stated_owner = item->stated_owner;
        row->hook = hook;
        row->status = markers | status;
    }
}

void ledger_import(void) LEDGER_CALL {
    uint8_t id;
    uint16_t day, today = dates[world.shift];
    /* Older records store calendar days. A slip from between shifts still
       needs an entry before the imported world can be saved again. */
    for (day = 1; day <= today; ++day) {
        for (id = 0; id < ITEM_COUNT; ++id) {
            if (world.item[id].ticket && world.item[id].intake_day == day)
                ledger_admit(id);
        }
    }
    ledger_sync();
}
