#ifndef NLTC_LEDGER_UI_H
#define NLTC_LEDGER_UI_H

#include <gb/gb.h>

enum { HISTORY_STAY, HISTORY_BACK, HISTORY_USE_SLIP, HISTORY_TRACE };
enum { HISTORY_REFERENCE = 1, HISTORY_MATCH, HISTORY_MISMATCH };

void history_open(void) BANKED;
void history_open_rack(void) BANKED;
void history_open_receipt(uint8_t receipt, uint8_t purpose) BANKED;
uint8_t history_live_hook(void) BANKED;
uint8_t history_input(uint8_t key, uint8_t at_counter) BANKED;
void history_draw(uint8_t at_counter) BANKED;
uint8_t closing_crate_count(void) BANKED;
uint8_t quiet_closing(void) BANKED;
void draw_closing_sheet(void) BANKED;

#endif
