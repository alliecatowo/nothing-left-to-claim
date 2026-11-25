#ifndef NLTC_REN_LIFE_H
#define NLTC_REN_LIFE_H

#include <gb/gb.h>

uint8_t ren_life_valid(uint16_t value, uint8_t shift) BANKED;
uint8_t ren_post_waiting(void) BANKED;
uint8_t ren_post_brushstroke(void) BANKED;
uint8_t ren_post_stall_sign(void) BANKED;
uint8_t ren_post_kettle(char *out) BANKED;
void ren_post_open(void) BANKED;
uint8_t ren_post_input(uint8_t key) BANKED;
void ren_post_draw(void) BANKED;
uint8_t ren_post_art(void) BANKED;

#endif
