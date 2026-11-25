#ifndef NLTC_COMPLETION_H
#define NLTC_COMPLETION_H

#include <gb/gb.h>

enum CompletionAction {
    END_IDLE, END_NEXT, END_FLAT, END_DAWN, END_CALL, END_HISTORY, END_TICKET, END_TITLE
};

void completion_draw(uint8_t cursor) BANKED;
uint8_t completion_input(uint8_t key, uint8_t *cursor) BANKED;

#endif
