#ifndef NLTC_LEDGER_H
#define NLTC_LEDGER_H

#include <stdint.h>

#ifdef __SDCC
#include <gb/gb.h>
#define LEDGER_CALL BANKED
#else
#define LEDGER_CALL
#endif

#define RECEIPT_CAPACITY 176
#define RECEIPT_BYTES 9

enum {
    RECEIPT_OPEN, RECEIPT_HELD, RECEIPT_UNCLAIMED, RECEIPT_RELEASED,
    RECEIPT_MISSING, RECEIPT_CRATED, RECEIPT_DONATED, RECEIPT_RETURNED
};
enum { RECEIPT_STATE_MASK = 7, RECEIPT_WAS_RELEASED = 8, RECEIPT_WAS_MISSING = 16, RECEIPT_WAS_LOANED = 32 };

typedef struct {
    uint8_t item, original_ticket, depositor;
    uint16_t intake_day, changed_day;
    uint8_t hook, status, current_ticket, stated_owner;
} Receipt;

extern Receipt receipts[RECEIPT_CAPACITY];
extern uint8_t receipt_count;

void ledger_reset(void) LEDGER_CALL;
uint8_t ledger_room(uint8_t needed) LEDGER_CALL;
void ledger_admit(uint8_t item) LEDGER_CALL;
void ledger_hold(uint8_t item, uint16_t review_day) LEDGER_CALL;
void ledger_sync(void) LEDGER_CALL;
void ledger_import(void) LEDGER_CALL;

#endif
