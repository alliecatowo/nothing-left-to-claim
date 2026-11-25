#ifndef NLTC_RACK_UI_H
#define NLTC_RACK_UI_H

#include <gb/gb.h>

enum { RACK_BROWSE, RACK_INTAKE, RACK_RETURN };
enum {
    RACK_CHECK_SELECTION = 1, RACK_ALREADY_PICKED, RACK_OCCUPIED, RACK_EMPTY,
    RACK_WRONG_SLIP, RACK_OUTSIDE_PICKUP
};
enum { RACK_NO_PICK = 255 };

typedef struct {
    uint8_t mode, cursor, picked, total, ticket, move_from, error, second_in_pair, from_log;
    uint8_t chosen[4], expected[4];
} RackState;

uint8_t rack_first_selectable(const RackState *rack) BANKED;
uint8_t rack_pick_index(const RackState *rack, uint8_t place) BANKED;
uint8_t rack_matches_pickup(const RackState *rack, uint8_t item) BANKED;
uint8_t rack_pair_space(const RackState *rack) BANKED;
uint8_t rack_refocus_after_error(RackState *rack) BANKED;
void draw_rack(const RackState *rack) BANKED;

#endif
