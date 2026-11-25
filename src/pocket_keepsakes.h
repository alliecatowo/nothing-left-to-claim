#ifndef NLTC_POCKET_KEEPSAKES_H
#define NLTC_POCKET_KEEPSAKES_H

#include "campaign.h"

uint8_t pocket_art(uint8_t item) BANKED;
void pocket_draw(uint8_t item, uint8_t detail) BANKED;
uint8_t pocket_notice(uint8_t item) BANKED;
const Message *pocket_pickup(const Beat *beat) BANKED;

#endif
