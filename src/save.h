#ifndef SAVE_H
#define SAVE_H
#include <gb/gb.h>

uint8_t save_load(void) BANKED;
uint8_t save_commit(void) BANKED;

#endif
