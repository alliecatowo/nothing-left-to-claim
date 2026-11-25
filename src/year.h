#ifndef NLTC_YEAR_H
#define NLTC_YEAR_H
#include "campaign.h"
void year_arrival(uint8_t shift, char *text) BANKED;
uint8_t year_count(uint8_t shift) BANKED;
uint8_t year_beat(uint8_t shift, uint8_t index, Beat *out, char *text, uint8_t *script) BANKED;
uint8_t year_night(uint8_t shift, uint8_t part, Message *out, char *text) BANKED;
void year_maintenance(uint8_t shift, char *text) BANKED;
void year_ending(Message *out, char *text) BANKED;
enum { YEAR_PEA_SUPPER = 120, YEAR_BUS_RIDE, YEAR_LATE_FEES };
enum { PEA_SEEN = 2, PEA_VISIT = 4, RIDE_SEEN = 8, RIDE_VISIT = 16, BAND_SEEN = 32, BAND_VISIT = 64 };
uint8_t year_invite(void) BANKED;
void year_visit(uint8_t invite, uint8_t accept, Message *out, char *text) BANKED;
uint8_t year_notice_mark(uint8_t item, uint8_t view) BANKED;
void year_object_custody(uint8_t item, uint8_t depositor) BANKED;
const Message *flat_observation(uint8_t plant) BANKED;
#endif
