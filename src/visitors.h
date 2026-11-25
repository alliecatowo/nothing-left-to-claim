#ifndef NLTC_VISITORS_H
#define NLTC_VISITORS_H
#include "campaign.h"
enum {
    VIS_FIRST = 100, VIS_COAT = VIS_FIRST, VIS_SLIPS, VIS_PRINT, VIS_STOP,
    VIS_WINDOW, VIS_MUG, VIS_BELL, VIS_LAST, VIS_DEPOT, VIS_COUNT
};
enum { OWN_TAG = 1 };
enum { TWO_SLIPS = 1, STREET_PRINT = 2, KIT_CALLS = 4, OPEN_WINDOW = 8,
       MUG_AT_HOME = 16, BELL_AT_DOOR = 32, IVO_ON_DESK = 64, TAPPED_GLASS = 128 };
uint8_t visitors_beat(uint8_t index, Beat *out, char *text, uint8_t *script) BANKED;
uint8_t visitors_option(uint8_t script, uint8_t index, CampaignOption *out) BANKED;
uint8_t visitors_title(uint8_t script, char *text) BANKED;
uint8_t visitors_apply(uint8_t script, uint8_t choice) BANKED;
uint8_t visitors_view(uint8_t id, View *out, char *name, char *action, char *text) BANKED;
uint8_t visitor_portrait(uint8_t guest, const Beat *beat, uint8_t speaker) BANKED;
#endif
