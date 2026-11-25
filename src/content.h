#ifndef NLTC_CONTENT_H
#define NLTC_CONTENT_H

#include <stdint.h>

enum Item {
    ITEM_BURGUNDY, ITEM_HOLDALL, ITEM_ROSE, ITEM_JACKET,
    ITEM_PHOTO, ITEM_LIGHTER, ITEM_FLOWERS, ITEM_ORNAMENT,
    ITEM_ELLA_COAT, ITEM_ELECTRIC_COAT, ITEM_FLOWER_COAT,
    ITEM_DAY1_FLOWERS, ITEM_UMBRELLA, ITEM_NET_TOTE, ITEM_KNIT_SCARF,
    ITEM_BIKE_HELMET, ITEM_TOOL_CASE,
    ITEM_HEART_KEYS, ITEM_CONCERT_STUB, ITEM_EARRINGS, ITEM_LONG_COAT,
    ITEM_TIN, ITEM_GLOVES, ITEM_BOOK, ITEM_BROOCH,
    ITEM_BINOCULARS, ITEM_CAMERA, ITEM_BELL, ITEM_MAP,
    ITEM_PUNCH, ITEM_THERMOS, ITEM_TAPE, ITEM_BUTTON_TIN, ITEM_THIMBLE,
    ITEM_REN_COAT, ITEM_KIT_MUG, ITEM_LEAKY_MUG, ITEM_BOOTS, ITEM_SAL_COAT, ITEM_MIN_COAT,
    ITEM_RED_SCORE, ITEM_HEM_GAUGE, ITEM_FARE_ROLL, ITEM_TEST_PRESSING, ITEM_COUNT
};

#define HERO_COUNT 8
#define VIEW_COUNT 25
#define FIRST_CHAPTER_SHIFTS 3
#define MATINEE_FIRST_SHIFT 12
#define MATINEE_LAST_SHIFT 14
#define YEAR_FIRST_SHIFT 15
#define SHIFT_COUNT 54
#define MAX_GROUP_ITEMS 4

/* Week zero is the first Friday after the matinee, Day 99. */
static inline uint8_t calendar_season(uint8_t week) {
    return week < 9 ? 0 : week < 21 ? 1 : week < 30 ? 2 : 3;
}

enum Speaker {
    SP_NONE, SP_ELLA, SP_ELECTRICIAN, SP_TOURIST, SP_FLOWER_BOY,
    SP_CLEANER, SP_REGULAR, SP_ATTENTION, SP_TENDERNESS, SP_STATIC,
    SP_PROCEDURE, SP_REN, SP_MIRI, SP_LEON, SP_KIT, SP_VAL, SP_IVO, SP_JUNE, SP_SAL, SP_MIN, SPEAKER_COUNT
};

enum BeatKind {
    BEAT_TALK,
    BEAT_INTAKE,
    BEAT_RETURN,
    BEAT_ELLA_ROSE_HOLD,
    BEAT_JACKET_LOST,
    BEAT_ELLA_BLUE_HOLD,
    BEAT_FLOWERS_GIFT,
    BEAT_LIGHTER_GIFT,
    BEAT_PHOTO_DISCLOSURE,
    BEAT_ORNAMENT_REVIEW,
    BEAT_ELLA_PUBLIC,
    BEAT_ELLA_BLUE_RETURN,
    BEAT_ELLA_ROSE_REVIEW,
    BEAT_JACKET_RECHECK,
    BEAT_ORNAMENT_CLAIM,
    BEAT_ELLA_AFTER,
    BEAT_ROSE_CONFLICT,
    BEAT_UMBRELLA_LOAN,
    BEAT_UMBRELLA_CLAIM,
    BEAT_ELLA_ECHO,
    BEAT_CAMPAIGN_ASK,
    BEAT_CAMPAIGN_REVIEW,
    BEAT_CAMPAIGN_CLAIM,
    BEAT_CAMPAIGN_GIFT,
    BEAT_CAMPAIGN_PACK, BEAT_MATINEE_SOUND
};

enum ViewId {
    VIEW_BURGUNDY_FRONT, VIEW_BURGUNDY_STRAP,
    VIEW_HOLDALL_FRONT, VIEW_HOLDALL_LABEL,
    VIEW_ROSE_FRONT, VIEW_ROSE_LINING,
    VIEW_JACKET_FRONT, VIEW_JACKET_BACK, VIEW_JACKET_LINING, VIEW_JACKET_POCKET,
    VIEW_PHOTO_FRONT, VIEW_PHOTO_BACK,
    VIEW_LIGHTER_FRONT, VIEW_LIGHTER_BASE, VIEW_LIGHTER_OPEN,
    VIEW_FLOWERS_WRAPPED, VIEW_FLOWERS_OPEN,
    VIEW_ORNAMENT_FRONT, VIEW_ORNAMENT_BASE, VIEW_ORNAMENT_LIGHT,
    VIEW_UMBRELLA, VIEW_NET_TOTE, VIEW_KNIT_SCARF,
    VIEW_BIKE_HELMET, VIEW_TOOL_CASE
};

typedef struct {
    uint8_t speaker;
    const char *text;
} Message;

typedef struct {
    uint8_t kind;
    uint8_t group;
    uint8_t count;
    uint8_t items[MAX_GROUP_ITEMS];
    Message line;
} Beat;

typedef struct {
    const char *name;
    char rack[3];
    uint8_t first_view;
    uint8_t view_count;
} ItemInfo;

typedef struct {
    const char *name;
    const char *action;
    const char *text;
} View;

typedef struct {
    const char *action;
    Message done;
} Maintenance;

extern const char *const speakers[SPEAKER_COUNT];
extern const Beat *const shifts[FIRST_CHAPTER_SHIFTS];
extern const uint8_t shift_lengths[FIRST_CHAPTER_SHIFTS];
extern const ItemInfo item_info[ITEM_COUNT];
extern const View inspection_views[VIEW_COUNT];
extern const Maintenance maintenance[FIRST_CHAPTER_SHIFTS];

extern const char *const choices_ella_private[3];
extern const char *const choices_ella_public[4];
extern const char *const choices_ella_boundary[2];
extern const char *const choices_ornament_early[2];
extern const char *const choices_ornament_review[3];
extern const char *const choices_ornament_home[3];
extern const char *const choices_photo[2];
extern const char *const choices_rose_conflict[3];
extern const Message msg_rose_conflict_replies[3];
extern const char *const choices_umbrella_loan[2];
extern const char *const choices_umbrella_claim[2];

extern const Message msg_ella_ro_hold;
extern const Message msg_ella_ro_take;
extern const Message msg_ella_adjacent;
extern const Message msg_ella_separate;
extern const Message msg_ella_blue_hold;
extern const Message msg_ella_blue_take;
extern const Message msg_ella_blue_hold_open;
extern const Message msg_ella_blue_take_open;
extern const Message msg_ella_zip_notice;
extern const Message msg_ella_help;
extern const Message msg_ella_boundary;
extern const Message msg_ella_boundary_later;
extern const Message msg_ella_apology;
extern const Message msg_ella_quiet;
extern const Message msg_ella_companion;
extern const Message msg_ella_public_response;
extern const Message msg_ella_public_rose;
extern const Message msg_ella_no_blue;
extern const Message msg_ella_no_rose;
extern const Message msg_ella_reciprocal;
extern const Message msg_ella_rose_return;
extern const Message msg_ella_rose_renew;
extern const Message msg_ella_blue_return;
extern const Message msg_rose_verified;
extern const Message msg_jacket_clues;
extern const Message msg_jacket_permission;
extern const Message msg_jacket_procedure;
extern const Message msg_jacket_flap_notice;
extern const Message msg_jacket_repair;
extern const Message msg_jacket_still_held;
extern const Message msg_jacket_ticket_found;
extern const Message msg_photo_attention;
extern const Message msg_photo_tenderness;
extern const Message msg_photo_refuse;
extern const Message msg_photo_restore;
extern const Message msg_photo_transcript;
extern const Message msg_lighter_clue;
extern const Message msg_lighter_food;
extern const Message msg_lighter_accepted;
extern const Message msg_lighter_declined;
extern const Message msg_flowers_accepted;
extern const Message msg_flowers_declined;
extern const Message msg_ornament_static;
extern const Message msg_ornament_no_visit;
extern const Message msg_ornament_policy;
extern const Message msg_ornament_recorded;
extern const Message msg_ornament_missing;
extern const Message msg_ornament_crated;
extern const Message msg_ornament_dispatched;
extern const Message msg_ornament_return;
extern const Message msg_ornament_promise;
extern const Message msg_ornament_gone;
extern const Message msg_ornament_lie;
extern const Message msg_ornament_refused;
extern const Message msg_handoff_ready;
extern const Message msg_handoff_done;
extern const Message msg_umbrella_accepted;
extern const Message msg_umbrella_declined;
extern const Message msg_umbrella_promise;
extern const Message msg_umbrella_defer;
extern const Message msg_umbrella_handoff_ready;
extern const Message msg_umbrella_handoff;
extern const Message msg_closing[FIRST_CHAPTER_SHIFTS];
extern const Message msg_home_intro[FIRST_CHAPTER_SHIFTS];
extern const Message msg_home_kettle;
extern const Message msg_home_window;
extern const Message msg_home_plant;
extern const Message msg_home_radio;
extern const Message msg_home_radio_off;
extern const Message msg_home_pink;
extern const Message msg_home_after;

#endif
