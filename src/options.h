#ifndef OPTIONS_H
#define OPTIONS_H

#include <gb/gb.h>

enum { OPTION_IDLE, OPTION_RESUME, OPTION_CHANGED, OPTION_TITLE, OPTION_SAVE, OPTION_HELP, OPTION_WORKBOOK };

void options_begin(void) BANKED;
uint8_t options_input(uint8_t keys, uint8_t at_title) BANKED;
void options_draw(uint8_t at_title, uint8_t has_save, uint8_t save_issue) BANKED;

#endif
