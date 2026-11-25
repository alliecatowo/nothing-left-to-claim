#ifndef NLTC_HOME_RADIO_H
#define NLTC_HOME_RADIO_H

#include "content.h"
#include "world.h"
#include <gb/gb.h>

extern const char *const radio_stations[RADIO_COUNT];

void home_audio(void) BANKED;
uint8_t home_radio_tune(uint8_t station) BANKED;
const Message *home_radio_broadcast(void) BANKED;

#endif
