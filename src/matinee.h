#ifndef NLTC_MATINEE_H
#define NLTC_MATINEE_H

#include "campaign.h"

enum { MAT_FIRST_SCRIPT = 200, MAT_POSTER = MAT_FIRST_SCRIPT, MAT_CHAIR, MAT_ENCORE };
enum { MAT_ARROW = 1, MAT_BENCH = 2, MAT_DANCE = 4, MAT_NEW_CALL = 8, MAT_ENCORE_PENDING = 16 };
enum { MAT_EDIT, MAT_DONE, MAT_BACK };

uint8_t matinee_count(uint8_t day) BANKED;
uint8_t matinee_beat(uint8_t day, uint8_t index, Beat *out, char *text, uint8_t *script) BANKED;
uint8_t matinee_option(uint8_t script, uint8_t index, CampaignOption *out) BANKED;
uint8_t matinee_title(uint8_t script, char *title) BANKED;
uint8_t matinee_night(uint8_t day, uint8_t part, Message *out, char *text) BANKED;
uint8_t matinee_maintenance(uint8_t day, char *title) BANKED;
void matinee_sound_open(void) BANKED;
uint8_t matinee_sound_input(uint8_t key) BANKED;
uint8_t matinee_sound_tick(void) BANKED;
void matinee_sound_draw(void) BANKED;

#endif
