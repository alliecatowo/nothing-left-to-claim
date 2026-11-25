#ifndef NLTC_BELONGINGS_H
#define NLTC_BELONGINGS_H

#include <stdint.h>

#ifdef __SDCC
#include <gb/gb.h>
#define BELONGINGS_CALL BANKED
#else
#define BELONGINGS_CALL
#endif

enum {
    REARRANGE_BLOCKED, REARRANGE_CANCEL, REARRANGE_PLACE, REARRANGE_SWAP,
    REARRANGE_BLOCKED_SWAP
};

uint8_t rearrange_action(uint8_t item, uint8_t place, uint8_t occupant) BELONGINGS_CALL;
uint8_t place_item(uint8_t id, uint8_t destination) BELONGINGS_CALL;
uint8_t swap_home_items(uint8_t first, uint8_t second) BELONGINGS_CALL;

#ifdef __SDCC
void draw_home_objects(void) BANKED;
uint8_t belongings_first_slot(void) BANKED;
uint8_t belongings_next_slot(uint8_t slot, uint8_t key) BANKED;
void draw_belongings(uint8_t cursor, uint8_t moving) BANKED;
#endif

#endif
