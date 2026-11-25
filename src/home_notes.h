#ifndef NLTC_HOME_NOTES_H
#define NLTC_HOME_NOTES_H

#include <gb/gb.h>

enum { NOTES_STAY, NOTES_EXIT, NOTES_CHANGED, NOTES_BOOK };

uint8_t notes_art(void) BANKED;
void notes_open(void) BANKED;
uint8_t notes_input(uint8_t key) BANKED;
void notes_draw(void) BANKED;

#endif
