#ifndef HOTSPOTS_H
#define HOTSPOTS_H

#include <gb/gb.h>

uint8_t has_detail(uint8_t view) BANKED;
void draw_belonging_view(uint8_t id, uint8_t view, uint8_t pocket) BANKED;
void draw_campaign_hotspot(uint8_t view) BANKED;
void draw_hotspot(uint8_t view, uint8_t detail, uint8_t labels) BANKED;

#endif
