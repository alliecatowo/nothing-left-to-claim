#pragma bank 17

#include "campaign_runtime.h"
#include "game_help.h"
#include "matinee.h"
#include "ledger.h"
#include "visitors.h"
#include "year.h"
#include "world.h"

Beat campaign_current_beat;
uint8_t campaign_script;
char campaign_title[CAMPAIGN_LABEL_CAP];
const char *campaign_choices[3];
Message campaign_message;
View campaign_view;

typedef char campaign_calendar_matches[CAMPAIGN_DAYS + FIRST_CHAPTER_SHIFTS == SHIFT_COUNT ? 1 : -1];

static CampaignOption options[3];
static char beat_text[CAMPAIGN_PAGE_CAP];
static char page_text[CAMPAIGN_PAGE_CAP];
static char view_name[CAMPAIGN_LABEL_CAP];
static char view_action[CAMPAIGN_LABEL_CAP];
static char view_text[CAMPAIGN_PAGE_CAP];

uint8_t shift_beat_count(uint8_t shift) BANKED {
    return shift < FIRST_CHAPTER_SHIFTS ? shift_lengths[shift] :
        campaign_beat_count(shift - FIRST_CHAPTER_SHIFTS);
}

void campaign_prepare_beat(void) BANKED {
    campaign_load_beat(world.shift - FIRST_CHAPTER_SHIFTS, world.beat,
        &campaign_current_beat, beat_text, &campaign_script);
}

uint8_t campaign_prepare_greeting(void) BANKED {
    const Beat *beat = &campaign_current_beat;
    const Object *item = &world.item[beat->items[0]];
    uint8_t place = item->place, variant;
    uint8_t at_home = place >= LOC_HOME && place < LOC_NESTED;
    if (campaign_script == CAM_TAPE_LOAN && (place != LOC_RETURNED || item->ticket != 64))
        return CAM_GREETING_SKIP;
    if ((beat->kind == BEAT_CAMPAIGN_ASK &&
         (campaign_script != CAM_MIRI_HOLD || is_rack(place))) ||
        (beat->kind == BEAT_CAMPAIGN_GIFT && place == LOC_NONE) ||
        (beat->kind == BEAT_CAMPAIGN_PACK && at_home) ||
        (beat->kind == BEAT_CAMPAIGN_CLAIM && is_rack(place)) ||
        (beat->kind == BEAT_CAMPAIGN_REVIEW && is_rack(place) &&
         item->basis == BASIS_UNCLAIMED && dates[world.shift] >= item->due_day)) {
        campaign_message = beat->line;
        return CAM_GREETING_ACTION;
    }
    if (at_home) variant = CAM_VARIANT_HOME;
    else if (place == LOC_DONATED || place == LOC_CRATE) variant = CAM_VARIANT_GONE;
    else if (place == LOC_RETURNED && beat->kind != BEAT_CAMPAIGN_CLAIM) variant = CAM_VARIANT_RETURNED;
    else variant = CAM_VARIANT_ABSENT;
    if (!campaign_prepare_variant(campaign_script, variant)) return CAM_GREETING_SKIP;
    return variant == CAM_VARIANT_HOME && beat->kind == BEAT_CAMPAIGN_CLAIM ?
        CAM_GREETING_ACTION : CAM_GREETING_REPLY;
}

uint8_t campaign_prepare_handoff(uint8_t item) BANKED {
    uint8_t script = item == ITEM_TAPE ? CAM_TAPE_RETURN :
        item == ITEM_HEART_KEYS ? CAM_KEYS_CLAIM : CAM_COAT_CLAIM;
    uint8_t variant = item == ITEM_TAPE && (world.item[item].state & TAPE_PLAYED) ?
        CAM_VARIANT_HANDOFF_PLAYED : CAM_VARIANT_HANDOFF;
    return campaign_prepare_variant(script, variant);
}

static uint8_t coat_receipt_matches(void) {
    const Object *coat = &world.item[ITEM_LONG_COAT];
    const Receipt *row;
    if (!coat->receipt || coat->receipt > receipt_count) return 0;
    row = &receipts[coat->receipt - 1];
    return row->item == ITEM_LONG_COAT && row->original_ticket == 41 &&
        row->current_ticket == coat->ticket && row->intake_day == 18 &&
        row->depositor == SP_TOURIST && row->hook == coat->place;
}

uint8_t campaign_prepare_menu(void) BANKED {
    uint8_t source, count = 0;
    CampaignOption *slot;
    campaign_load_title(campaign_script, campaign_title);
    for (source = 0; count < 3; ++source) {
        slot = &options[count];
        if (!campaign_load_option(campaign_script, source, slot)) break;
        if ((world.campaign_flags & slot->need_flags) != slot->need_flags ||
            (world.campaign_flags & slot->block_flags)) continue;
        campaign_choices[count++] = slot->label;
    }
    return count;
}

uint8_t campaign_apply_choice(uint8_t choice) BANKED {
    CampaignOption *option = &options[choice];
    uint8_t id = campaign_current_beat.items[0];
    Object *item = &world.item[id];

    switch (option->action) {
        case CAM_DONATE:
            if (!is_rack(item->place) || item->basis != BASIS_UNCLAIMED ||
                dates[world.shift] < item->due_day) return 0;
            item->place = LOC_CRATE;
            item->basis = BASIS_DONATION;
            break;
        case CAM_TAKE_GIFT:
        case CAM_TAKE_RELEASE:
            if (option->action == CAM_TAKE_RELEASE && (!is_rack(item->place) ||
                item->basis != BASIS_UNCLAIMED || dates[world.shift] < item->due_day)) return 0;
            if (!carry_item(id, option->action == CAM_TAKE_GIFT ? BASIS_GIFT : BASIS_RELEASE)) return 0;
            if (option->action == CAM_TAKE_GIFT) {
                item->depositor = item->stated_owner = campaign_current_beat.line.speaker;
                item->intake_day = dates[world.shift];
            }
            item->due_day = 0;
            break;
        case CAM_TAKE_LOAN:
            if (id != ITEM_TAPE || item->place != LOC_RETURNED || item->ticket != 64 ||
                !carry_item(id, BASIS_LOAN)) return CAM_CHOICE_FAILED;
            item->due_day = 64;
            item->state &= ~TAPE_PLAYED;
            break;
        case CAM_RETURN_CUSTODY:
            if (!is_rack(item->place) || item->ticket != campaign_current_beat.group) return 0;
            return CAM_CHOICE_RACK;
        case CAM_VERIFY_LEDGER:
            if (!is_rack(item->place)) return CAM_CHOICE_FAILED;
            campaign_message.speaker = option->speaker;
            campaign_message.text = option->text;
            return item->ticket == campaign_current_beat.group && coat_receipt_matches() ?
                CAM_CHOICE_LEDGER_MATCH : CAM_CHOICE_LEDGER_MISMATCH;
        case CAM_VERIFY_DETAIL:
            if (!is_rack(item->place) || item->ticket != campaign_current_beat.group)
                return CAM_CHOICE_FAILED;
            campaign_message.speaker = option->speaker;
            campaign_message.text = option->text;
            return CAM_CHOICE_VERIFIED;
        case CAM_DEFER_CLAIM:
            if (!is_rack(item->place) || item->ticket != campaign_current_beat.group)
                return CAM_CHOICE_FAILED;
            ledger_hold(id, dates[world.shift] + 7);
            break;
        case CAM_HOLD_CUSTODY:
            if (!is_rack(item->place) || item->ticket != campaign_current_beat.group) return 0;
            ledger_hold(id, 64);
            break;
        case CAM_PROMISE:
            if (!promise_for(id) || item->place < LOC_HOME || item->place >= LOC_NESTED) return 0;
            world.promises |= promise_for(id);
            break;
        case CAM_ADVANCE:
            if (campaign_current_beat.kind == BEAT_CAMPAIGN_REVIEW)
                ledger_hold(id, dates[world.shift] + 7);
            break;
    }
    if (campaign_script >= MAT_FIRST_SCRIPT) world.matinee_flags |= option->set_flags;
    else if (campaign_script >= VIS_FIRST) {
        if (!visitors_apply(campaign_script, choice)) return CAM_CHOICE_FAILED;
    } else if (campaign_script >= CAM_MAP_DRAW) world.story_flags |= option->set_flags;
    else world.campaign_flags |= option->set_flags;
    campaign_message.speaker = option->speaker;
    campaign_message.text = option->text;
    return 1;
}

uint8_t campaign_prepare_variant(uint8_t script, uint8_t variant) BANKED {
    return campaign_load_variant(script, variant, &campaign_message, page_text);
}

uint8_t campaign_prepare_paired_pickup(void) BANKED {
    const Object *bell = &world.item[ITEM_BELL], *pin = &world.item[ITEM_BROOCH];
    if (!is_rack(bell->place) || !is_rack(pin->place) ||
        bell->ticket != campaign_current_beat.group || pin->ticket != bell->ticket ||
        pin->intake_day != bell->intake_day) return 0;
    return campaign_prepare_variant(CAM_BELL_PAIR, rack_adjacent(bell->place, pin->place) ?
        CAM_VARIANT_ADJACENT : CAM_VARIANT_APART);
}

void campaign_prepare_night(uint8_t fragment) BANKED {
    campaign_load_night(world.shift - FIRST_CHAPTER_SHIFTS, fragment, &campaign_message, page_text);
}

void campaign_recall_encore(void) BANKED {
    matinee_option(MAT_ENCORE, (world.matinee_flags & MAT_DANCE) != 0, &options[0]);
    campaign_message.speaker = options[0].speaker;
    campaign_message.text = options[0].text;
}

void campaign_prepare_ending(void) BANKED {
    prepare_home_ending(&campaign_message, page_text);
}

void campaign_prepare_maintenance(void) BANKED {
    campaign_load_maintenance(world.shift - FIRST_CHAPTER_SHIFTS, campaign_title);
}

void campaign_prepare_view(uint8_t view) BANKED {
    campaign_load_view(view - VIEW_COUNT, &campaign_view, view_name, view_action, view_text);
}

uint8_t campaign_home_invite(void) BANKED {
    if (world.phase != PHASE_HOME) return CAM_NONE;
    if (world.shift >= YEAR_FIRST_SHIFT) return year_invite();
    if (dates[world.shift] == 50 && (world.campaign_flags & CAM_FLAG_ROOF_INVITED)) return CAM_ROOF_INVITE;
    if (dates[world.shift] == 64 && (world.campaign_flags & CAM_FLAG_PIER_INVITED)) return CAM_PIER_INVITE;
    return CAM_NONE;
}

void campaign_skip_invite(void) BANKED {
    uint8_t invite = campaign_home_invite();
    if (invite == CAM_ROOF_INVITE) world.campaign_flags &= ~CAM_FLAG_ROOF_INVITED;
    if (invite == CAM_PIER_INVITE) world.campaign_flags &= ~CAM_FLAG_PIER_INVITED;
}

uint8_t campaign_visit(uint8_t accept) BANKED {
    uint8_t invite = campaign_home_invite();
    if (!invite) return CAM_NONE;
    if (invite >= YEAR_PEA_SUPPER) {
        year_visit(invite, accept, &campaign_message, page_text);
        return invite;
    }
    campaign_skip_invite();
    if (accept) world.campaign_flags |= invite == CAM_ROOF_INVITE ?
        CAM_FLAG_ROOF_VISITED : CAM_FLAG_PIER_VISITED;
    campaign_prepare_variant(invite, accept ? CAM_VARIANT_VISIT : CAM_VARIANT_DECLINED);
    return invite;
}
