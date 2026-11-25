#ifndef NLTC_TEA_MAP_H
#define NLTC_TEA_MAP_H

#include "campaign.h"

enum {
    MAP_FISH = 1, MAP_LANE = 2, MAP_BOARD = 4, MAP_POCKET = 8,
    MAP_BUS = 16, MAP_TEA_ORDER = 32, MAP_SUGAR = 64
};

void tea_map_beat(uint8_t scene, Beat *out, char *text, uint8_t *script) BANKED;
uint8_t tea_map_option(uint8_t script, uint8_t index, CampaignOption *out) BANKED;
uint8_t tea_map_title(uint8_t script, char *title) BANKED;
void tea_map_home(Message *out, char *text) BANKED;

#endif
