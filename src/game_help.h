#ifndef NLTC_GAME_HELP_H
#define NLTC_GAME_HELP_H

#include <gb/gb.h>
#include "content.h"

#define HELP_PAGES 3

void draw_title_choices(uint8_t cursor, uint8_t has_save) BANKED;
void draw_intro(uint8_t inside) BANKED;
void draw_shift_date(void) BANKED;
void draw_status_bar(uint8_t visit_scene, uint8_t working, uint8_t morning) BANKED;
void draw_closing_action(void) BANKED;
void draw_day_number(uint8_t x, uint8_t y, uint16_t day) BANKED;
void draw_plain_item(uint8_t id) BANKED;
void draw_counter_clock(void) BANKED;
void draw_help(uint8_t page) BANKED;
void draw_counter_action(uint8_t beat) BANKED;
void draw_complete_actions(uint8_t cursor, uint8_t next_chapter) BANKED;
void prepare_home_ending(Message *out, char *text) BANKED;
void draw_flat_actions(uint8_t focus, uint8_t invite) BANKED;

#endif
