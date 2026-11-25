#ifndef NLTC_CAMPAIGN_RUNTIME_H
#define NLTC_CAMPAIGN_RUNTIME_H

#include "campaign.h"

enum {
    CAM_CHOICE_FAILED, CAM_CHOICE_DONE, CAM_CHOICE_RACK, CAM_CHOICE_VERIFIED,
    CAM_CHOICE_LEDGER_MATCH, CAM_CHOICE_LEDGER_MISMATCH
};
enum { CAM_GREETING_SKIP, CAM_GREETING_REPLY, CAM_GREETING_ACTION };
extern Beat campaign_current_beat;
extern uint8_t campaign_script;
extern char campaign_title[CAMPAIGN_LABEL_CAP];
extern const char *campaign_choices[3];
extern Message campaign_message;
extern View campaign_view;

uint8_t shift_beat_count(uint8_t shift) BANKED;
void campaign_prepare_beat(void) BANKED;
uint8_t campaign_prepare_greeting(void) BANKED;
uint8_t campaign_prepare_handoff(uint8_t item) BANKED;
uint8_t campaign_prepare_menu(void) BANKED;
uint8_t campaign_apply_choice(uint8_t choice) BANKED;
uint8_t campaign_prepare_variant(uint8_t script, uint8_t variant) BANKED;
uint8_t campaign_prepare_paired_pickup(void) BANKED;
void campaign_prepare_night(uint8_t fragment) BANKED;
void campaign_recall_encore(void) BANKED;
void campaign_prepare_ending(void) BANKED;
void campaign_prepare_maintenance(void) BANKED;
void campaign_prepare_view(uint8_t view) BANKED;
uint8_t campaign_home_invite(void) BANKED;
void campaign_skip_invite(void) BANKED;
uint8_t campaign_visit(uint8_t accept) BANKED;

#endif
