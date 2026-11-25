#ifndef NLTC_CAMPAIGN_H
#define NLTC_CAMPAIGN_H

#include <gb/gb.h>
#include "content.h"

#define CAMPAIGN_DAYS (SHIFT_COUNT - FIRST_CHAPTER_SHIFTS)
#define MAIN_CAMPAIGN_DAYS (MATINEE_FIRST_SHIFT - FIRST_CHAPTER_SHIFTS)
#define CAMPAIGN_VIEW_COUNT 34
#define CAMPAIGN_PAGE_CAP 57
#define CAMPAIGN_LABEL_CAP 19

enum CampaignScript {
    CAM_NONE, CAM_ROSE, CAM_BLUE, CAM_COAT_REVIEW, CAM_COAT_CLAIM,
    CAM_KEYS_GIFT, CAM_KEYS_CLAIM, CAM_ROOF_ASK, CAM_BUS_ASK, CAM_RADIO_ASK,
    CAM_UMBRELLA_RETURN, CAM_BUS_ECHO, CAM_RADIO_ECHO,
    CAM_ROOF_INVITE, CAM_PIER_INVITE,
    CAM_MIRI_DEPOT, CAM_LEON_REPAIR, CAM_MIRI_HOLD, CAM_MIRI_CLAIM, CAM_MIRI_RIDE,
    CAM_TAPE_LOAN, CAM_TAPE_RETURN, CAM_BELL_PAIR,
    CAM_MAP_DRAW, CAM_MAP_COPY, CAM_MAP_BOARD, CAM_MAP_POCKET, CAM_MAP_TEA,
    CAM_SCRIPT_COUNT
};

enum CampaignVariant {
    CAM_VARIANT_ABSENT, CAM_VARIANT_HOME, CAM_VARIANT_GONE, CAM_VARIANT_RETURNED,
    CAM_VARIANT_HANDOFF, CAM_VARIANT_VISIT, CAM_VARIANT_DECLINED, CAM_VARIANT_HANDOFF_PLAYED,
    CAM_VARIANT_ADJACENT, CAM_VARIANT_APART
};

enum CampaignAction {
    CAM_ADVANCE, CAM_DONATE, CAM_TAKE_GIFT, CAM_PROMISE, CAM_TAKE_RELEASE,
    CAM_RETURN_CUSTODY, CAM_HOLD_CUSTODY, CAM_TAKE_LOAN,
    CAM_VERIFY_DETAIL, CAM_VERIFY_LEDGER, CAM_DEFER_CLAIM
};

enum CampaignFlag {
    CAM_FLAG_ROOF = 1, CAM_FLAG_BUS = 2, CAM_FLAG_RADIO = 4,
    CAM_FLAG_ROOF_INVITED = 8, CAM_FLAG_ROOF_VISITED = 16,
    CAM_FLAG_PIER_INVITED = 32, CAM_FLAG_PIER_VISITED = 64,
    CAM_FLAG_DEPOT_KNOWN = 128
};

enum CampaignNight {
    CAM_NIGHT_MAINTENANCE, CAM_NIGHT_CLOSING, CAM_NIGHT_HOME, CAM_NIGHT_COUNT
};

typedef struct {
    char label[CAMPAIGN_LABEL_CAP];
    char text[CAMPAIGN_PAGE_CAP];
    uint8_t speaker;
    uint8_t action;
    uint8_t need_flags;
    uint8_t block_flags;
    uint8_t set_flags;
} CampaignOption;

uint16_t campaign_date(uint8_t day) BANKED;
uint8_t campaign_beat_count(uint8_t day) BANKED;
uint8_t campaign_load_beat(uint8_t day, uint8_t index, Beat *out, char *text, uint8_t *script) BANKED;
uint8_t campaign_load_option(uint8_t script, uint8_t index, CampaignOption *out) BANKED;
uint8_t campaign_load_title(uint8_t script, char *title) BANKED;
uint8_t campaign_load_variant(uint8_t script, uint8_t variant, Message *out, char *text) BANKED;
uint8_t campaign_load_night(uint8_t day, uint8_t fragment, Message *out, char *text) BANKED;
uint8_t campaign_load_maintenance(uint8_t day, char *title) BANKED;
uint8_t campaign_load_view(uint8_t index, View *out, char *name, char *action, char *text) BANKED;

#endif
