#ifndef NLTC_WORKBOOK_H
#define NLTC_WORKBOOK_H

#include <gb/gb.h>
#include "rack_ui.h"

enum { SKILL_TRACE = 1, SKILL_GATHER = 2, WORK_SKILLS_MASK = SKILL_TRACE | SKILL_GATHER };
enum { BOOK_STAY, BOOK_EXIT, BOOK_LEARNED };

uint8_t workbook_art(void) BANKED;
void workbook_open(void) BANKED;
void workbook_draw(void) BANKED;
uint8_t workbook_input(uint8_t key) BANKED;
uint8_t gather_pickup(RackState *rack) BANKED;

#endif
