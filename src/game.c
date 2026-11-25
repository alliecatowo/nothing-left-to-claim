#pragma bank 1

#include "game.h"
#include "visitors.h"
#include "year.h"
#include "expressions.h"
#include "game_help.h"
#include "completion.h"
#include "year_ending.h"
#include "opening_service.h"
#include "rack_ui.h"
#include "belongings.h"
#include "home_notes.h"
#include "home_radio.h"
#include "world.h"
#include "audio.h"
#include "matinee.h"
#include "options.h"
#include "workbook.h"
#define WORKBOOK_PAGE (HELP_PAGES + 1)
#include "hotspots.h"
#include "pocket_keepsakes.h"
#include "ledger_ui.h"
#include "ledger.h"
#include "campaign_runtime.h"
#include "render.h"
#include "save.h"
#include <gb/cgb.h>

enum {
    TITLE, COUNTER, TEXT, MENU, RACK, INSPECT, HOME, OBJECTS, MORNING, COMPLETE,
    WINDOW, HISTORY, INTRO, CLOSING_SHEET, FLAT_NOTES, SHIFT_DATE, SOUNDCHECK, FLAT_WORKBOOK, YEAR_TICKET
};
enum { CHECK_ATTACHMENT, JACKET_ONLY, JACKET_WITH_PHOTO };
enum {
    NEXT_COUNTER, NEXT_BEAT, NEXT_ROUTE, NEXT_HOME, NEXT_PRIVATE,
    NEXT_RACK, NEXT_PUBLIC_REPLY, NEXT_PUBLIC_DONE, NEXT_MORNING, NEXT_INSPECT,
    NEXT_OPERATE, NEXT_AFTER_HANDOFF, NEXT_ENDING, NEXT_AFTER_ENCORE, NEXT_INTAKE_RACK, NEXT_LEAVE_WORK, NEXT_YEAR_TICKET
};
enum {
    CH_RESTART, CH_ROSE_HOLD, CH_BLUE_HOLD, CH_PRIVATE, CH_LOST, CH_FLOWERS, CH_LIGHTER,
    CH_PHOTO, CH_REVIEW, CH_PUBLIC, CH_BOUNDARY, CH_ROSE_REVIEW, CH_CLAIM, CH_EARLY, CH_CONFLICT, CH_LOAN, CH_LOAN_CLAIM, CH_CAMPAIGN, CH_VISIT, CH_JACKET_RETURN, CH_RADIO, CH_ELLA_FIRST
};

static const char *const restart_options[] = {"Keep my save", "Start over"};
static const char *const hold_options[] = {"Hold to day 15", "Return it now"};
static const char *const rose_options[] = {"Renew to day 22", "Return coat 014"};
static const char *const lost_options[] = {"Check the repair", "Ask about lining", "Hold for now"};
static const char *const visit_options[] = {"Stay home", "Go out"};
static const char *const gift_options[] = {"Accept the gift", "Decline"};
static const Message counter_full = {SP_PROCEDURE, "There is no room\nfor this group.\nYou decline intake."};
static const Message counter_hold = {SP_PROCEDURE, "Held for review.\nThe hook stays\noccupied."};
static const char *const first_ella_options[] = {"Take the bags", "Lift the coats"};
static const Message counter_noitem = {SP_PROCEDURE, "The ledger has\nno open claim for\nthat item."};
static const Message crate_sent = {SP_PROCEDURE, "The van took the\ndonation crate."};
static const Message counter_switch = {SP_NONE, "The fan goes on\nturning."};
static const Message campaign_handoff_ready = {SP_CLEANER, "Someone's waiting\nby the door for\nyou."};
static const Message morning_photo = {SP_REGULAR, "Thanks. I'll put\nit back myself."};
static const Message no_capacity = {SP_PROCEDURE, "Your bag is full.\nIt stays where\nit is."};
static const Message need_pack = {SP_PROCEDURE, "Pack the promised\nreturn from your\nbelongings first."};
static const Message next_window = {SP_NONE, "Across the street,\nsomeone turns a\nkitchen light on."};

// The browser save checker reads this status from an isolated cartridge boot.
uint8_t has_save;
static uint8_t screen_mode, save_issue, title_cursor, home_focus;
static uint8_t text_speaker, text_next, text_reveal, text_tick;
static uint8_t menu_kind, menu_cursor, menu_count;
static const char *text, *text_end, *menu_label;
static const char *const *menu_options;
static uint8_t paused, help_page, chapter_focus, dawn_tick, history_parent;
static RackState rack;
static uint8_t hold_id, take_lighter, intake_zip;
static uint8_t pocket_scene, pocket_layer;
static uint8_t inspect_id, inspect_view, inspect_parent, photo_inspection, flash_frames, open_zip;
static uint8_t visitor, public_scene, inspect_focus, morning_reply, visit_scene;
static uint8_t object_cursor, place_source;
static const Beat *beat;
static const Message *current_line;

static void redraw(void);
static void resume(void);
static void dispatch(uint8_t next);
static void route(void);
static void select_choice(void);
static void open_counter(void);
static void open_home(void);
static void close_step(void);
static const char *const jacket_options[] = {"Return jacket only", "Return with photo"};
static const char *const pocket_options[] = {"Replace photo", "Keep the photo"};

static void message(const Message *line, uint8_t next) {
    current_line = line;
    text_speaker = line->speaker;
    text = line->text;
    text_next = next;
    text_reveal = world.text_speed == TEXT_INSTANT ? 255 : 0;
    text_tick = 0;
    screen_mode = TEXT;
}

static void open_year_ticket(uint8_t resume_filed) {
    year_ticket_open(resume_filed);
    screen_mode = YEAR_TICKET;
}

static void show_ending(void) {
    if (world.shift == SHIFT_COUNT - 1 && year_ticket_filed()) {
        open_year_ticket(1);
        return;
    }
    campaign_prepare_ending();
    message(&campaign_message, world.shift == SHIFT_COUNT - 1 ? NEXT_YEAR_TICKET : NEXT_ENDING);
}

static void menu(uint8_t kind, const char *title, const char *const *options, uint8_t count) {
    menu_kind = kind;
    menu_label = title;
    menu_options = options;
    menu_count = count;
    menu_cursor = 0;
    screen_mode = MENU;
}

static void open_receipt(uint8_t item, uint8_t purpose) {
    history_parent = screen_mode;
    history_open_receipt(world.item[item].receipt, purpose);
    screen_mode = HISTORY;
}

static void update_pressure(void) {
    audio_pressure(world.phase == PHASE_WORK && free_rack() <= 7);
}

static void checkpoint(void) {
    update_pressure();
    save_issue = !save_commit();
    if (!save_issue) has_save = 1;
}

static void reset_shift(void) {
    uint8_t music = world.music, sound = world.sound, speed = world.text_speed;
    uint8_t calm = world.calm, hotspots = world.hotspots;
    world_reset();
    world.music = music;
    world.sound = sound;
    world.text_speed = speed;
    world.calm = calm;
    world.hotspots = hotspots;
}

static uint8_t in_campaign(void) { return world.shift >= FIRST_CHAPTER_SHIFTS; }

static void work_audio(uint8_t cue) {
    audio_work_scene(world.shift, cue);
}

static uint8_t campaign_room(void) {
    return world.shift >= MATINEE_FIRST_SHIFT ? 2 : (world.shift - FIRST_CHAPTER_SHIFTS) / 3;
}

static uint8_t at_morning(void) { return world.phase == PHASE_MORNING || morning_reply; }

static uint8_t at_work(void) { return world.phase <= PHASE_CLOSE || at_morning(); }

static uint8_t background(void) {
    if (screen_mode == MENU && menu_kind == CH_JACKET_RETURN) return ART_REGULAR_HANDOFF;
    if (screen_mode == TEXT && text_next == NEXT_AFTER_ENCORE)
        return world.matinee_flags & MAT_DANCE ? ART_MATINEE_FLOOR : ART_MATINEE_DESK;
    if (visit_scene) return visit_scene == YEAR_LATE_FEES ? ART_LATE_FEES :
        visit_scene == YEAR_BUS_RIDE ? ART_NIGHT_BUS :
        (visit_scene == CAM_ROOF_INVITE || visit_scene == YEAR_PEA_SUPPER) ? ART_ROOF : ART_PIER;
    if ((screen_mode == WINDOW || (world.phase == PHASE_COMPLETE && !morning_reply)) &&
        world.item[ITEM_ORNAMENT].place != LOC_HOME) return ART_HOME_DAWN;
    if (at_morning()) {
        if (morning_reply && visitor == SP_LEON) return ART_LEON;
        if (morning_reply && visitor >= SP_ELLA && visitor <= SP_REGULAR)
            return in_campaign() ? ART_CAMPAIGN_VISITOR + campaign_room() * 6 + visitor - SP_ELLA :
                ART_VISITOR + 12 + visitor - SP_ELLA;
        return in_campaign() ? ART_CAMPAIGN_WORK + campaign_room() : ART_WORK_15;
    }
    if (world.phase == PHASE_CLOSE) {
        uint8_t lights_out = world.closing >= 4;
        return in_campaign() ? ART_CAMPAIGN_CLOSING + campaign_room() * 2 + lights_out :
            lights_out ? ART_LIGHTS_OUT : ART_DOOR_CLOSED;
    }
    if (at_work()) {
        uint8_t guest = screen_mode == COUNTER && beat ? beat->line.speaker : visitor;
        uint8_t portrait;
        if (!in_campaign() && (public_scene || (screen_mode == COUNTER && beat && beat->kind == BEAT_ELLA_PUBLIC)))
            return ART_PUBLIC;
        if (!in_campaign() && screen_mode == TEXT) {
            uint8_t art = dialogue_art(world.shift, beat, current_line);
            if (art != ART_NONE) return art;
        }
        portrait = visitor_portrait(guest, beat, screen_mode == TEXT ? text_speaker : SP_NONE);
        if (portrait != ART_NONE) return portrait;
        if (in_campaign()) {
            uint8_t room = campaign_room();
            if (guest >= SP_ELLA && guest <= SP_REGULAR)
                return ART_CAMPAIGN_VISITOR + room * 6 + guest - SP_ELLA;
            return ART_CAMPAIGN_WORK + room;
        }
        if (guest >= SP_ELLA && guest <= SP_REGULAR)
            return ART_VISITOR + world.shift * 6 + guest - SP_ELLA;
        return world.shift == 0 ? ART_WORK : ART_WORK_8 + world.shift - 1;
    }
    return world.item[ITEM_ORNAMENT].place == LOC_HOME ? ART_HOME_PINK : ART_HOME;
}

static uint8_t owns(uint8_t id) {
    uint8_t place = world.item[id].place;
    return place >= LOC_HOME && place < LOC_NESTED;
}

static void rack_open(uint8_t kind, uint8_t count, uint8_t ticket) {
    rack.mode = kind;
    rack.total = count;
    rack.ticket = ticket;
    rack.picked = 0;
    rack.move_from = 0;
    rack.error = rack.second_in_pair = intake_zip = 0;
    rack.from_log = 0;
    rack.cursor = rack_first_selectable(&rack);
    screen_mode = RACK;
}

static void intake(void) {
    uint8_t i, id, count = 0;
    for (i = 0; i < beat->count; ++i) {
        id = beat->items[i];
        if (world.item[id].place == LOC_NONE || world.item[id].place == LOC_RETURNED)
            rack.expected[count++] = id;
    }
    if (count > free_rack() || !ledger_room(count)) message(&counter_full, NEXT_BEAT);
    else if (count) {
        rack_open(RACK_INTAKE, count, beat->group);
        if (!world.shift && beat->group == 12 && count == 4) rack.second_in_pair = 3;
        else if (in_campaign() && campaign_script == CAM_BELL_PAIR && count == 2)
            rack.second_in_pair = 1;
    }
    else dispatch(NEXT_BEAT);
}

static uint8_t start_return(void) {
    uint8_t i, id, count = 0, ticket = 0;
    uint8_t group = beat->kind == BEAT_ELLA_ROSE_REVIEW ? 61 : beat->group;
    if (beat->kind == BEAT_CAMPAIGN_CLAIM) group = world.item[beat->items[0]].ticket;
    if (group == 33 && world.item[ITEM_JACKET].ticket == 13) group = 13;
    for (i = 0; i < beat->count; ++i) {
        id = beat->items[i];
        if (id != hold_id && is_rack(world.item[id].place) &&
            world.item[id].ticket == group) {
            rack.expected[count++] = id;
            ticket = world.item[id].ticket;
        }
    }
    if (count) rack_open(RACK_RETURN, count, ticket);
    return count;
}

static void advance(void) {
    ++world.beat;
    if (world.beat >= shift_beat_count(world.shift)) {
        world.phase = PHASE_CLOSE;
        world.closing = 0;
        work_audio(AUDIO_CLOSING);
    }
    checkpoint();
}

static void after_advance(const Message *line) {
    advance();
    message(line, NEXT_COUNTER);
}

static void open_counter(void) {
    screen_mode = COUNTER;
    visitor = public_scene = 0;
    if (world.phase == PHASE_WORK) {
        if (in_campaign()) {
            campaign_prepare_beat();
            beat = &campaign_current_beat;
        } else beat = &shifts[world.shift][world.beat];
    }
}

static void inspect_start(uint8_t id, uint8_t parent) {
    if (id == NO_ITEM) return;
    inspect_id = id;
    pocket_scene = pocket_art(id);
    pocket_layer = 0;
    inspect_view = item_info[id].first_view;
    inspect_parent = parent;
    photo_inspection = 0;
    flash_frames = inspect_focus = 0;
    open_zip = id == ITEM_BURGUNDY && (is_rack(world.item[id].place) ?
        world.item[id].state & BAG_ZIP_OPEN : intake_zip);
    screen_mode = INSPECT;
}

static void toggle_zipper(void) {
    Object *bag = &world.item[ITEM_BURGUNDY];
    open_zip ^= 1;
    inspect_focus = 0;
    if (is_rack(bag->place)) {
        bag->state = open_zip ? BAG_ZIP_OPEN : 0;
        checkpoint();
    } else intake_zip = open_zip;
    audio_effect(SFX_ZIPPER);
}

static void inspect_detail(void) {
    if (inspect_id == ITEM_BURGUNDY) toggle_zipper();
    else if (inspect_view == VIEW_PHOTO_BACK) message(&msg_photo_transcript, NEXT_INSPECT);
    else if (inspect_view == VIEW_JACKET_LINING) message(&msg_photo_attention, NEXT_INSPECT);
    else if (inspect_view == VIEW_JACKET_POCKET) message(&msg_photo_tenderness, NEXT_INSPECT);
    else if (inspect_view == VIEW_LIGHTER_OPEN) {
        flash_frames = 0;
        inspect_view = VIEW_LIGHTER_BASE;
        inspect_focus = 0;
        audio_effect(SFX_LIGHTER);
    }
}

static uint8_t flap_open(void) {
    return world.item[ITEM_JACKET].state & JACKET_FLAP_OPEN;
}

static void close_flap(void) {
    world.item[ITEM_JACKET].state &= ~JACKET_FLAP_OPEN;
    inspect_view = VIEW_JACKET_LINING;
    inspect_focus = 0;
    audio_effect(SFX_ZIPPER);
    checkpoint();
}

static void inspect_input(uint8_t key) {
    uint8_t first = item_info[inspect_id].first_view;
    uint8_t last = first + item_info[inspect_id].view_count - 1;
    if (pocket_scene != ART_NONE && (pocket_layer || (key & J_A && !(key & J_B)))) {
        if (key & J_B) pocket_layer = 0;
        else if (key & J_A) {
            if (++pocket_layer == 3) pocket_layer = 0;
            else if (pocket_layer == 2 && pocket_notice(inspect_id)) checkpoint();
            audio_effect(SFX_CLOTH);
        }
        return;
    }
    if (inspect_id >= HERO_COUNT && inspect_id < ITEM_HEART_KEYS) {
        if (key & J_B) screen_mode = inspect_parent;
        return;
    }
    if ((key & (J_UP | J_DOWN)) && !open_zip && inspect_view < VIEW_COUNT && has_detail(inspect_view)) {
        inspect_focus ^= 1;
        return;
    }
    if (key & (J_LEFT | J_RIGHT | J_B)) inspect_focus = 0;
    if (key & J_B) {
        if (photo_inspection) {
            inspect_id = ITEM_JACKET;
            inspect_view = VIEW_JACKET_POCKET;
            photo_inspection = 0;
        } else screen_mode = inspect_parent;
    } else if (key & J_LEFT) {
        if (open_zip) toggle_zipper();
        else if (inspect_view > first) --inspect_view;
    } else if (key & J_RIGHT) {
        if (open_zip) return;
        if (inspect_view < last && inspect_id != ITEM_JACKET) {
            ++inspect_view;
            audio_effect(SFX_CLOTH);
        } else if (inspect_id == ITEM_JACKET && inspect_view < VIEW_JACKET_LINING) {
            ++inspect_view;
            audio_effect(SFX_CLOTH);
        }
    } else if (key & J_SELECT) {
        if (inspect_view == VIEW_JACKET_POCKET) close_flap();
        else inspect_detail();
    } else if (key & J_A) {
        if (inspect_focus && !open_zip) {
            inspect_detail();
            return;
        }
        if (open_zip) toggle_zipper();
        else if (inspect_view == VIEW_JACKET_LINING) {
            ++inspect_view;
            audio_effect(SFX_ZIPPER);
            if (!flap_open()) {
                world.item[ITEM_JACKET].state |= JACKET_FLAP_OPEN;
                if (world.item[ITEM_PHOTO].place == LOC_NESTED) {
                    world.flags |= FLAG_PHOTO_KNOWN;
                    message(&msg_photo_attention, NEXT_INSPECT);
                }
                checkpoint();
            }
        } else if (inspect_view == VIEW_JACKET_POCKET) {
            if (world.item[ITEM_PHOTO].place == LOC_NESTED) {
                inspect_id = ITEM_PHOTO;
                inspect_view = VIEW_PHOTO_FRONT;
                photo_inspection = 1;
                audio_effect(SFX_PAPER);
            } else close_flap();
        } else if (inspect_view == VIEW_PHOTO_BACK && photo_inspection && is_rack(world.item[ITEM_JACKET].place)) {
            menu(CH_PHOTO, "Lining", pocket_options, 2);
        } else if (inspect_view == VIEW_LIGHTER_OPEN) {
            audio_effect(SFX_LIGHTER);
            flash_frames = 28;
        } else {
            inspect_view = inspect_view == last ? first : inspect_view + 1;
            if (inspect_id == ITEM_LIGHTER) audio_effect(SFX_LIGHTER);
            else if (inspect_id == ITEM_BELL && inspect_view != first) audio_effect(SFX_BELL);
            else if (inspect_id == ITEM_HEM_GAUGE) audio_effect(SFX_HOOK);
            else if (inspect_id >= ITEM_RED_SCORE || inspect_id == ITEM_PHOTO || inspect_id == ITEM_FLOWERS ||
                inspect_id == ITEM_CONCERT_STUB || inspect_id == ITEM_BOOK || inspect_id == ITEM_MAP)
                audio_effect(SFX_PAPER);
            else audio_effect(SFX_CLOTH);
        }
    }
    if (screen_mode == INSPECT && inspect_id >= ITEM_RED_SCORE && year_notice_mark(inspect_id, inspect_view)) checkpoint();
}

static uint8_t blue_handoff_done(void) {
    const Object *bag = &world.item[ITEM_BURGUNDY];
    return bag->place == LOC_RETURNED && bag->ticket == beat->group &&
        bag->intake_day == dates[world.shift];
}

static void blue_handoff_reply(void) {
    visitor = SP_ELLA;
    if (world.item[ITEM_BURGUNDY].state & BAG_ZIP_NOTICED)
        message(is_rack(world.item[ITEM_HOLDALL].place) ? &msg_ella_blue_hold_open :
            &msg_ella_blue_take_open, NEXT_PRIVATE);
    else message(is_rack(world.item[ITEM_HOLDALL].place) ? &msg_ella_blue_hold :
        &msg_ella_blue_take, NEXT_PRIVATE);
}

static void public_reply(void) {
    public_scene = 1;
    if (world.service_flags & SERVICE_PUBLIC_ELLA)
        message(&msg_ella_public_response, NEXT_PUBLIC_DONE);
    else message(&msg_ella_companion, NEXT_PUBLIC_REPLY);
}

static void return_complete(uint8_t zip_noticed) {
    if (hold_id != NO_ITEM && is_rack(world.item[hold_id].place)) {
        ledger_hold(hold_id, 15);
        if (hold_id == ITEM_ROSE) world.item[hold_id].ticket = 61;
    }
    switch (beat->kind) {
        case BEAT_ELLA_ROSE_HOLD:
            after_advance(zip_noticed ? &msg_ella_zip_notice :
                hold_id == ITEM_ROSE ? &msg_ella_ro_hold : &msg_ella_ro_take);
            break;
        case BEAT_ELLA_BLUE_HOLD:
            checkpoint();
            blue_handoff_reply();
            break;
        case BEAT_JACKET_LOST:
            world.flags |= FLAG_JACKET_RETURNED;
            if (!flap_open()) {
                after_advance(&msg_jacket_procedure);
                break;
            }
            /* The regular can see an open flap during either handover. */
        case BEAT_RETURN:
            if (!world.shift && beat->group == 11) {
                opening_reply(&campaign_message, OPENING_RETURN, 0);
                after_advance(&campaign_message);
            }
            else if (beat->items[0] == ITEM_JACKET && flap_open()) {
                world.item[ITEM_JACKET].state &= ~JACKET_FLAP_OPEN;
                after_advance(&msg_jacket_flap_notice);
            } else if (zip_noticed) after_advance(&msg_ella_zip_notice);
            else dispatch(NEXT_BEAT);
            break;
        case BEAT_ELLA_BLUE_RETURN:
            after_advance(&msg_ella_blue_return);
            break;
        case BEAT_ELLA_ROSE_REVIEW:
            after_advance(&msg_ella_rose_return);
            break;
        case BEAT_ORNAMENT_CLAIM:
            after_advance(&msg_ornament_return);
            break;
        case BEAT_CAMPAIGN_ASK:
            if (campaign_script != CAM_MIRI_HOLD) {
                dispatch(NEXT_BEAT);
                break;
            }
            /* The thermos can be returned now or during the later claim. */
        case BEAT_CAMPAIGN_CLAIM:
            if (campaign_prepare_variant(campaign_script, CAM_VARIANT_RETURNED))
                after_advance(&campaign_message);
            else dispatch(NEXT_BEAT);
            break;
        case BEAT_LIGHTER_GIFT:
            after_advance(take_lighter ? &msg_lighter_accepted : &msg_lighter_declined);
            break;
        default:
            advance();
            open_counter();
            break;
    }
}

static void rack_commit(uint8_t attachment) {
    uint8_t i, id[4], zip_noticed = 0;
    Object *photo = &world.item[ITEM_PHOTO];
    if (rack.mode == RACK_INTAKE) {
        if (!admit_items(rack.expected, rack.chosen, rack.total, rack.ticket)) {
            rack.error = RACK_CHECK_SELECTION;
            return;
        }
        for (i = 0; i < rack.total; ++i) {
            if (rack.expected[i] == ITEM_BURGUNDY) world.item[ITEM_BURGUNDY].state = intake_zip;
            year_object_custody(rack.expected[i], beat->line.speaker);
        }
        audio_effect(SFX_TICKET);
        if (!world.shift && beat->group == 11) {
            opening_reply(&campaign_message, OPENING_TICKET, rack.chosen[0] - LOC_RACK);
            after_advance(&campaign_message);
        } else if (beat->kind == BEAT_JACKET_RECHECK) {
            world.item[ITEM_JACKET].state = JACKET_REPAIRED;
            after_advance(&msg_jacket_repair);
        } else if (beat->items[0] == ITEM_BURGUNDY && !world.shift) {
            after_advance(rack_adjacent(world.item[ITEM_ELLA_COAT].place, world.item[ITEM_ROSE].place) ?
                &msg_ella_adjacent : &msg_ella_separate);
        } else dispatch(NEXT_BEAT);
        return;
    }
    for (i = 0; i < rack.total; ++i) {
        id[i] = object_at(rack.chosen[i]);
        if (!rack_matches_pickup(&rack, id[i])) {
            rack.error = RACK_CHECK_SELECTION;
            return;
        }
    }
    for (i = 0; i < rack.total; ++i) {
        if (id[i] == ITEM_JACKET && attachment == CHECK_ATTACHMENT &&
            (world.flags & FLAG_PHOTO_KNOWN) && photo->place != LOC_NESTED) {
            uint8_t can_restore = photo->place >= LOC_CARRY && photo->place < LOC_NESTED;
            menu(CH_JACKET_RETURN, can_restore ? "Photo in your bag" :
                 is_home(photo->place) ? "Photo at your flat" : "Pocket is empty",
                 jacket_options, can_restore ? 2 : 1);
            return;
        }
    }
    if (!release_items(id, rack.total, rack.ticket)) {
        rack.error = RACK_CHECK_SELECTION;
        return;
    }
    for (i = 0; i < rack.total; ++i) {
        if (id[i] == ITEM_BURGUNDY && (world.item[ITEM_BURGUNDY].state & BAG_ZIP_OPEN)) {
            world.item[ITEM_BURGUNDY].state = BAG_ZIP_NOTICED;
            zip_noticed = 1;
        }
    }
    if (attachment == JACKET_WITH_PHOTO) {
        photo->place = LOC_NESTED;
        photo->basis = BASIS_CHECK;
        world.item[ITEM_JACKET].state &= ~JACKET_FLAP_OPEN;
        world.promises &= ~PROMISE_PHOTO;
    }
    audio_effect(SFX_HOOK);
    return_complete(zip_noticed);
}

static void rack_input(uint8_t key) {
    uint8_t index, place = LOC_RACK + rack.cursor, id = object_at(place);
    if (rack.error && (key & J_A) && !(key & (J_B | J_SELECT)) && rack_refocus_after_error(&rack)) return;
    rack.error = 0;
    if (key & J_SELECT) {
        if (id == NO_ITEM && rack.mode == RACK_INTAKE) {
            index = rack_pick_index(&rack, place);
            if (index == RACK_NO_PICK) index = rack.picked;
            if (index < rack.total) id = rack.expected[index];
        }
        inspect_start(id, RACK);
    } else if (key & J_B) {
        if (rack.move_from) rack.move_from = 0;
        else if (rack.picked) rack.cursor = rack.chosen[--rack.picked] - LOC_RACK;
        else screen_mode = rack.from_log ? HISTORY : COUNTER;
    } else if (key & J_A) {
        if (rack.mode == RACK_BROWSE) {
            if (rack.move_from == place) rack.move_from = 0;
            else if (rack.move_from) {
                if (rack_move(rack.move_from, place)) {
                    rack.move_from = 0;
                    checkpoint();
                    audio_effect(SFX_HOOK);
                } else rack.error = RACK_OCCUPIED;
            } else if (id != NO_ITEM) rack.move_from = place;
        } else if (rack.picked == rack.total) rack_commit(CHECK_ATTACHMENT);
        else if (rack_pick_index(&rack, place) != RACK_NO_PICK) {
            if (gather_pickup(&rack)) audio_effect(SFX_HOOK);
            else rack.error = RACK_ALREADY_PICKED;
        }
        else if (rack.mode == RACK_INTAKE && id != NO_ITEM) rack.error = RACK_OCCUPIED;
        else if (rack.mode == RACK_RETURN && !rack_matches_pickup(&rack, id))
            rack.error = id == NO_ITEM ? RACK_EMPTY :
                world.item[id].ticket != rack.ticket ? RACK_WRONG_SLIP : RACK_OUTSIDE_PICKUP;
        else {
            rack.chosen[rack.picked++] = place;
            if (rack.mode == RACK_INTAKE && rack.picked != rack.total) {
                uint8_t beside = rack_pair_space(&rack);
                rack.cursor = beside ? beside - LOC_RACK : rack_first_selectable(&rack);
            }
            audio_effect(SFX_HOOK);
        }
    } else if (key & J_LEFT) rack.cursor = (rack.cursor & 12) | ((rack.cursor - 1) & 3);
    else if (key & J_RIGHT) rack.cursor = (rack.cursor & 12) | ((rack.cursor + 1) & 3);
    else if (key & J_UP) rack.cursor = (rack.cursor - 4) & 15;
    else if (key & J_DOWN) rack.cursor = (rack.cursor + 4) & 15;
}

static const char *public_options[4];
static uint8_t public_action[4];
static const char *const photo_return_options[] = {"Leave it there", "Promise to bring it"};
static const Message photo_taken = {SP_PROCEDURE, "The photograph is\nin your bag. The\nflap is still open."};
static const Message photo_promised = {SP_REN, "I'll bring it down\nFriday morning."};
static const Message photo_empty = {SP_ATTENTION, "The inside fold\nis empty."};

static void public_menu(void) {
    uint8_t i, count = 0;
    for (i = 0; i < 4; ++i) {
        if (i == 1 && world.item[ITEM_HOLDALL].basis != BASIS_HOLD) continue;
        if (i == 2 && world.item[ITEM_ROSE].basis != BASIS_HOLD) continue;
        public_options[count] = choices_ella_public[i];
        public_action[count++] = i;
    }
    menu(CH_PUBLIC, "Ella / at the rack", public_options, count);
}

static void campaign_menu(void) {
    uint8_t count = campaign_prepare_menu();
    if (count) menu(CH_CAMPAIGN, campaign_title, campaign_choices, count);
    else dispatch(NEXT_BEAT);
}

static void campaign_greeting(void) {
    uint8_t result = campaign_prepare_greeting();
    if (result == CAM_GREETING_ACTION) message(&campaign_message, NEXT_ROUTE);
    else if (result == CAM_GREETING_REPLY) after_advance(&campaign_message);
    else dispatch(NEXT_BEAT);
}

static void route(void) {
    if (beat->kind == BEAT_MATINEE_SOUND) {
        matinee_sound_open();
        audio_scene(AUDIO_HOME);
        screen_mode = SOUNDCHECK;
        return;
    }
    hold_id = NO_ITEM;
    switch (beat->kind) {
        case BEAT_TALK:
        case BEAT_ELLA_ECHO:
            dispatch(NEXT_BEAT);
            break;
        case BEAT_INTAKE:
            intake();
            if (!world.shift && screen_mode == RACK && rack.second_in_pair == 3)
                menu(CH_ELLA_FIRST, "Ella's armful", first_ella_options, 2);
            break;
        case BEAT_RETURN:
        case BEAT_ELLA_BLUE_RETURN:
            if (!start_return()) after_advance(beat->kind == BEAT_ELLA_BLUE_RETURN ?
                &msg_ella_no_blue : &counter_noitem);
            break;
        case BEAT_ELLA_ROSE_HOLD:
            menu(CH_ROSE_HOLD, "Ash-rose coat 014", hold_options, 2);
            break;
        case BEAT_ELLA_BLUE_HOLD:
            if (blue_handoff_done()) dispatch(NEXT_PRIVATE);
            else if (is_rack(world.item[ITEM_BURGUNDY].place))
                menu(CH_BLUE_HOLD, "Blue holdall", hold_options, 2);
            else after_advance(&msg_ella_no_blue);
            break;
        case BEAT_JACKET_LOST:
            menu(CH_LOST, "Verify lost ticket", lost_options, 3);
            break;
        case BEAT_FLOWERS_GIFT:
            menu(CH_FLOWERS, "Paper flowers", gift_options, 2);
            break;
        case BEAT_LIGHTER_GIFT:
            if (owns(ITEM_LIGHTER)) {
                take_lighter = 1;
                if (!start_return()) dispatch(NEXT_BEAT);
            } else message(&msg_lighter_food, NEXT_OPERATE);
            break;
        case BEAT_PHOTO_DISCLOSURE:
            if ((world.flags & FLAG_PHOTO_TOLD) && owns(ITEM_PHOTO))
                message(&msg_photo_restore, NEXT_OPERATE);
            else if (world.flags & FLAG_PHOTO_KNOWN)
                menu(CH_PHOTO, "Regular / alone", choices_photo, 2);
            else dispatch(NEXT_BEAT);
            break;
        case BEAT_ORNAMENT_REVIEW:
            if (is_rack(world.item[ITEM_ORNAMENT].place) &&
                world.item[ITEM_ORNAMENT].basis == BASIS_UNCLAIMED &&
                dates[world.shift] - world.item[ITEM_ORNAMENT].intake_day >= 7)
                menu(CH_REVIEW, "Unclaimed item", choices_ornament_review, 3);
            else after_advance(&counter_noitem);
            break;
        case BEAT_ELLA_PUBLIC:
            public_menu();
            break;
        case BEAT_ELLA_AFTER:
            menu(CH_BOUNDARY, "Ella / just you", choices_ella_boundary, 2);
            break;
        case BEAT_ELLA_ROSE_REVIEW:
            if (world.item[ITEM_ROSE].basis == BASIS_HOLD && is_rack(world.item[ITEM_ROSE].place))
                menu(CH_ROSE_REVIEW, "Coat 014 / hold", rose_options, 2);
            else after_advance(&msg_ella_no_rose);
            break;
        case BEAT_JACKET_RECHECK:
            if (world.flags & FLAG_JACKET_RETURNED) intake();
            else if (is_rack(world.item[ITEM_JACKET].place))
                after_advance(&msg_jacket_still_held);
            else after_advance(&counter_noitem);
            break;
        case BEAT_ROSE_CONFLICT:
            menu(CH_CONFLICT, "Coat 014 / claim", choices_rose_conflict, 3);
            break;
        case BEAT_UMBRELLA_LOAN:
            menu(CH_LOAN, "Umbrella / loan", choices_umbrella_loan, 2);
            break;
        case BEAT_UMBRELLA_CLAIM:
            menu(CH_LOAN_CLAIM, "Umbrella / claim", choices_umbrella_claim, 2);
            break;
        case BEAT_CAMPAIGN_ASK:
        case BEAT_CAMPAIGN_REVIEW:
        case BEAT_CAMPAIGN_GIFT:
        case BEAT_CAMPAIGN_PACK:
            campaign_menu();
            break;
        case BEAT_CAMPAIGN_CLAIM:
            if (campaign_script == CAM_COAT_CLAIM || !is_rack(world.item[beat->items[0]].place))
                campaign_menu();
            else if (!start_return()) after_advance(&counter_noitem);
            break;
        case BEAT_ORNAMENT_CLAIM:
            if (owns(ITEM_ORNAMENT)) menu(CH_CLAIM, "It's at your flat", choices_ornament_home, 3);
            else if (is_rack(world.item[ITEM_ORNAMENT].place)) {
                if (!start_return()) after_advance(&counter_noitem);
            } else if (world.item[ITEM_ORNAMENT].place == LOC_DONATED) after_advance(&msg_ornament_gone);
            else after_advance(&counter_noitem);
            break;
    }
}

static void night_text(uint8_t fragment, const Message *default_line, uint8_t next) {
    if (in_campaign()) {
        campaign_prepare_night(fragment);
        message(&campaign_message, next);
    } else message(default_line, next);
}

static void close_step(void) {
    Object *ornament = &world.item[ITEM_ORNAMENT];
    switch (world.closing) {
        case 0:
            screen_mode = CLOSING_SHEET;
            break;
        case 1:
            world.closing = 2;
            checkpoint();
            audio_effect(world.shift == 0 ? SFX_CLOTH : world.shift == 1 ? SFX_HOOK : SFX_PAPER);
            night_text(CAM_NIGHT_MAINTENANCE, &maintenance[world.shift % FIRST_CHAPTER_SHIFTS].done,
                NEXT_COUNTER);
            break;
        case 2:
            if (!world.shift && is_rack(ornament->place) && ornament->basis == BASIS_CHECK) {
                message(&msg_ornament_static, NEXT_OPERATE);
                break;
            }
            world.closing = 3;
            checkpoint();
            night_text(CAM_NIGHT_CLOSING, &msg_closing[world.shift % FIRST_CHAPTER_SHIFTS], NEXT_COUNTER);
            break;
        case 3:
            reconcile_rack();
            world.closing = 4;
            work_audio(AUDIO_VENT);
            audio_effect(SFX_SWITCH);
            {
                uint8_t ornament_crated = ornament->place == LOC_CRATE;
                uint8_t sent = dispatch_crate();
                checkpoint();
                message(ornament_crated ? &msg_ornament_dispatched :
                    sent ? &crate_sent : &counter_switch, NEXT_COUNTER);
            }
            break;
        default:
            world.phase = PHASE_HOME;
            unpack_all();
            checkpoint();
            home_audio();
            home_focus = 0;
            night_text(CAM_NIGHT_HOME, &msg_home_intro[world.shift % FIRST_CHAPTER_SHIFTS], NEXT_HOME);
            break;
    }
}

static void open_home(void) {
    morning_reply = visit_scene = 0;
    screen_mode = world.phase == PHASE_COMPLETE && !(world.service_flags & SERVICE_STAY_AT_HOME) ?
        COMPLETE : HOME;
}

static void thought_about_photo(uint8_t decision) {
    if (!decision) {
        dispatch(NEXT_BEAT);
        return;
    }
    world.flags |= FLAG_PHOTO_TOLD;
    if (owns(ITEM_PHOTO)) {
        checkpoint();
        message(&msg_photo_restore, NEXT_OPERATE);
    } else after_advance(&msg_photo_refuse);
}

static void select_choice(void) {
    Object *ornament = &world.item[ITEM_ORNAMENT];
    Object *lighter = &world.item[ITEM_LIGHTER];
    uint8_t choice = menu_cursor;

    if (menu_options == pocket_options) {
        if (choice) {
            if (carry_item(ITEM_PHOTO, BASIS_TAKEN)) {
                world.flags |= FLAG_PHOTO_KNOWN;
                checkpoint();
                inspect_id = ITEM_JACKET;
                inspect_view = VIEW_JACKET_POCKET;
                photo_inspection = 0;
                message(&photo_taken, NEXT_INSPECT);
            } else message(&no_capacity, NEXT_INSPECT);
        } else {
            inspect_id = ITEM_JACKET;
            inspect_view = VIEW_JACKET_POCKET;
            photo_inspection = 0;
            screen_mode = INSPECT;
        }
        return;
    }
    if (menu_options == photo_return_options) {
        if (choice) {
            world.promises |= PROMISE_PHOTO;
            after_advance(&photo_promised);
        } else dispatch(NEXT_BEAT);
        return;
    }

    switch (menu_kind) {
        case CH_ELLA_FIRST:
            if (choice) ella_coats_first(&rack);
            opening_reply(&campaign_message, choice ? OPENING_COATS : OPENING_BAGS, 0);
            message(&campaign_message, NEXT_INTAKE_RACK);
            break;
        case CH_RESTART:
            if (choice) {
                reset_shift();
                checkpoint();
                resume();
            } else {
                title_cursor = 1;
                screen_mode = TITLE;
            }
            break;
        case CH_ROSE_HOLD:
        case CH_BLUE_HOLD:
            hold_id = choice ? NO_ITEM : menu_kind == CH_ROSE_HOLD ? ITEM_ROSE : ITEM_HOLDALL;
            if (!start_return()) after_advance(&counter_noitem);
            break;
        case CH_PRIVATE:
            if (choice == 1) {
                world.flags |= FLAG_HELP;
                after_advance(&msg_ella_help);
            } else if (choice == 2) {
                world.flags |= FLAG_BOUNDARY;
                after_advance(&msg_ella_boundary);
            } else after_advance(&msg_ella_quiet);
            break;
        case CH_LOST:
            if (choice == 2) {
                ledger_hold(ITEM_JACKET, 15);
                after_advance(&counter_hold);
            } else if (choice == 1) message(&msg_jacket_permission, NEXT_RACK);
            else message(&msg_jacket_clues, NEXT_RACK);
            break;
        case CH_FLOWERS:
            if (!choice && carry_item(ITEM_FLOWERS, BASIS_GIFT)) after_advance(&msg_flowers_accepted);
            else if (!choice) after_advance(&no_capacity);
            else after_advance(&msg_flowers_declined);
            break;
        case CH_LIGHTER:
            take_lighter = !choice && is_rack(lighter->place) && carry_item(ITEM_LIGHTER, BASIS_GIFT);
            if (!choice && is_rack(lighter->place) && !take_lighter) {
                message(&no_capacity, NEXT_RACK);
                break;
            }
            if (take_lighter) checkpoint();
            if (!start_return()) {
                if (take_lighter) after_advance(&msg_lighter_accepted);
                else after_advance(&msg_lighter_declined);
            }
            break;
        case CH_PHOTO:
            thought_about_photo(choice);
            break;
        case CH_JACKET_RETURN:
            screen_mode = RACK;
            rack_commit(choice ? JACKET_WITH_PHOTO : JACKET_ONLY);
            break;
        case CH_REVIEW:
            if (choice == 1 && carry_item(ITEM_ORNAMENT, BASIS_RELEASE))
                after_advance(&msg_ornament_recorded);
            else if (choice == 1) after_advance(&no_capacity);
            else if (choice == 2) {
                ornament->basis = BASIS_DONATION;
                ornament->place = LOC_CRATE;
                after_advance(&msg_ornament_crated);
            } else after_advance(&msg_ornament_policy);
            break;
        case CH_PUBLIC:
            switch (public_action[choice]) {
                case 1:
                    world.flags |= FLAG_PUBLIC;
                    world.service_flags |= SERVICE_PUBLIC_REGULAR;
                    advance();
                    public_reply();
                    break;
                case 2:
                    after_advance(&msg_ella_public_rose);
                    break;
                case 3:
                    public_scene = 0;
                    visitor = SP_ELLA;
                    if (world.flags & FLAG_BOUNDARY) dispatch(NEXT_BEAT);
                    else after_advance(&msg_ella_reciprocal);
                    break;
                default:
                    if (world.flags & FLAG_HELP) after_advance(&msg_ella_reciprocal);
                    else dispatch(NEXT_BEAT);
                    break;
            }
            break;
        case CH_BOUNDARY:
            world.service_flags |= SERVICE_ELLA_HEARD;
            after_advance(choice ? &msg_ella_apology : &msg_ella_quiet);
            break;
        case CH_ROSE_REVIEW:
            if (choice) {
                hold_id = NO_ITEM;
                if (!start_return()) after_advance(&counter_noitem);
            } else {
                ledger_hold(ITEM_ROSE, 22);
                after_advance(&msg_ella_rose_renew);
            }
            break;
        case CH_CLAIM:
            if (!choice) {
                world.promises |= PROMISE_ORNAMENT;
                after_advance(&msg_ornament_promise);
            } else after_advance(choice == 2 ? &msg_ornament_lie : &msg_ornament_refused);
            break;
        case CH_CAMPAIGN: {
            uint8_t result = campaign_apply_choice(choice);
            if (result == CAM_CHOICE_RACK) {
                if (!start_return()) after_advance(&counter_noitem);
            } else if (result == CAM_CHOICE_VERIFIED) message(&campaign_message, NEXT_RACK);
            else if (result >= CAM_CHOICE_LEDGER_MATCH)
                open_receipt(ITEM_LONG_COAT, result == CAM_CHOICE_LEDGER_MATCH ? HISTORY_MATCH : HISTORY_MISMATCH);
            else if (result == CAM_CHOICE_DONE && campaign_script == MAT_ENCORE) {
                world.matinee_flags |= MAT_ENCORE_PENDING;
                audio_matinee_perspective(world.matinee_flags & MAT_DANCE);
                advance();
                message(&campaign_message, NEXT_AFTER_ENCORE);
            } else if (result == CAM_CHOICE_DONE) after_advance(&campaign_message);
            else after_advance(&no_capacity);
            break;
        }
        case CH_RADIO:
            if (home_radio_tune(choice)) {
                checkpoint();
                audio_effect(SFX_SWITCH);
            }
            message(home_radio_broadcast(), NEXT_HOME);
            break;
        case CH_VISIT: {
            uint8_t invite = campaign_visit(choice);
            if (!invite) { open_home(); break; }
            checkpoint();
            if (choice) {
                visit_scene = invite;
                audio_scene(invite == YEAR_LATE_FEES ? AUDIO_MATINEE :
                        (invite == CAM_ROOF_INVITE || invite == YEAR_PEA_SUPPER) ? AUDIO_ROOF : AUDIO_PIER);
            }
            message(&campaign_message, NEXT_HOME);
            break;
        }
        case CH_CONFLICT:
            if (choice == 2) world.item[ITEM_ROSE].state |= 1;
            after_advance(&msg_rose_conflict_replies[choice]);
            break;
        case CH_LOAN:
            if (!choice) after_advance(&msg_umbrella_declined);
            else if (carry_item(ITEM_UMBRELLA, BASIS_LOAN)) {
                Object *umbrella = &world.item[ITEM_UMBRELLA];
                umbrella->depositor = umbrella->stated_owner = SP_ELECTRICIAN;
                umbrella->intake_day = dates[world.shift];
                umbrella->due_day = 15;
                after_advance(&msg_umbrella_accepted);
            } else after_advance(&no_capacity);
            break;
        case CH_LOAN_CLAIM:
            if (!choice) {
                world.promises |= PROMISE_UMBRELLA;
                after_advance(&msg_umbrella_promise);
            } else {
                world.item[ITEM_UMBRELLA].due_day = 22;
                after_advance(&msg_umbrella_defer);
            }
            break;
        case CH_EARLY:
            if (choice && carry_item(ITEM_ORNAMENT, BASIS_TAKEN)) {
                world.closing = 3;
                checkpoint();
                message(&msg_ornament_missing, NEXT_COUNTER);
            } else {
                ornament->basis = BASIS_UNCLAIMED;
                ornament->due_day = 8;
                world.closing = 3;
                checkpoint();
                message(choice ? &no_capacity : &msg_ornament_policy, NEXT_COUNTER);
            }
            break;
    }
}

static void dispatch(uint8_t next) {
    switch (next) {
        case NEXT_BEAT:
            advance();
            open_counter();
            break;
        case NEXT_ROUTE: route(); break;
        case NEXT_INTAKE_RACK: screen_mode = RACK; break;
        case NEXT_LEAVE_WORK: close_step(); break;
        case NEXT_HOME:
            if (visit_scene) home_audio();
            open_home();
            break;
        case NEXT_PRIVATE:
            menu(CH_PRIVATE, "Ella / just you", choices_ella_private, 3);
            break;
        case NEXT_RACK:
            if (!start_return()) after_advance(&counter_noitem);
            break;
        case NEXT_PUBLIC_REPLY:
            world.service_flags = (world.service_flags & ~SERVICE_PUBLIC_MASK) | SERVICE_PUBLIC_ELLA;
            checkpoint();
            public_reply();
            break;
        case NEXT_PUBLIC_DONE:
            world.service_flags &= ~SERVICE_PUBLIC_MASK;
            checkpoint();
            open_counter();
            break;
        case NEXT_MORNING:
            morning_reply = 0;
            screen_mode = MORNING;
            break;
        case NEXT_AFTER_HANDOFF:
            morning_reply = 0;
            home_audio();
            if (world.service_flags & SERVICE_EPILOGUE_PENDING) show_ending();
            else open_home();
            break;
        case NEXT_AFTER_ENCORE:
            world.matinee_flags &= ~MAT_ENCORE_PENDING;
            checkpoint();
            open_counter();
            break;
        case NEXT_YEAR_TICKET:
            open_year_ticket(0);
            break;
        case NEXT_ENDING:
            world.service_flags &= ~SERVICE_EPILOGUE_PENDING;
            checkpoint();
            open_home();
            break;
        case NEXT_INSPECT:
            screen_mode = INSPECT;
            break;
        case NEXT_OPERATE:
            if (world.phase == PHASE_CLOSE) menu(CH_EARLY, "Unclaimed ornament", choices_ornament_early, 2);
            else if (beat->kind == BEAT_PHOTO_DISCLOSURE)
                menu(CH_PHOTO, "Return photograph", photo_return_options, 2);
            else menu(CH_LIGHTER, "Brass lighter", gift_options, 2);
            break;
        default:
            open_counter();
            break;
    }
}

static void start_next_shift(void) {
    campaign_skip_invite();
    ++world.shift;
    world.beat = 0;
    world.phase = PHASE_WORK;
    world.closing = 0;
    world.radio_station = RADIO_OFF;
    world.dawn_open = 0;
    world.dawn_seconds = 0;
    world.service_flags = (world.service_flags & ~SERVICE_STAY_AT_HOME) | SERVICE_DATE_PENDING;
    visitor = public_scene = 0;
    checkpoint();
    work_audio(AUDIO_CLUB);
    screen_mode = SHIFT_DATE;
}

static void home_sleep(void) {
    if (!in_campaign() && !chapter_ends(world.shift)) start_next_shift();
    else if (packing_needed()) message(&need_pack, NEXT_HOME);
    else if (world.promises) {
        world.phase = PHASE_MORNING;
        checkpoint();
        work_audio(AUDIO_VENT);
        if (world.promises & (PROMISE_KEYS | PROMISE_COAT | PROMISE_TAPE))
            message(&campaign_handoff_ready, NEXT_MORNING);
        else message(world.promises == PROMISE_UMBRELLA ? &msg_umbrella_handoff_ready :
            &msg_handoff_ready, NEXT_MORNING);
    } else if (!chapter_ends(world.shift)) start_next_shift();
    else {
        world.phase = PHASE_COMPLETE;
        world.service_flags |= SERVICE_EPILOGUE_PENDING;
        checkpoint();
        show_ending();
    }
}

static uint8_t handoff_item(void) {
    if (world.promises & PROMISE_ORNAMENT) return ITEM_ORNAMENT;
    if (world.promises & PROMISE_PHOTO) return ITEM_PHOTO;
    if (world.promises & PROMISE_UMBRELLA) return ITEM_UMBRELLA;
    if (world.promises & PROMISE_KEYS) return ITEM_HEART_KEYS;
    if (world.promises & PROMISE_COAT) return ITEM_LONG_COAT;
    if (world.promises & PROMISE_TAPE) return ITEM_TAPE;
    return NO_ITEM;
}

static void do_handoff(void) {
    const Message *reply = &counter_switch;
    uint8_t id = handoff_item();
    if (id == NO_ITEM || !return_packed(id)) return;
    if (world.phase == PHASE_COMPLETE) world.service_flags |= SERVICE_EPILOGUE_PENDING;
    checkpoint();
    if (id == ITEM_ORNAMENT) reply = &msg_handoff_done;
    else if (id == ITEM_PHOTO) reply = &morning_photo;
    else if (id == ITEM_UMBRELLA) reply = &msg_umbrella_handoff;
    else if (campaign_prepare_handoff(id)) reply = &campaign_message;
    visitor = reply->speaker;
    morning_reply = 1;
    message(reply, world.promises ? NEXT_MORNING : NEXT_AFTER_HANDOFF);
}

static void watch_window(void) {
    world.dawn_open = 1;
    dawn_tick = 0;
    if (world.item[ITEM_ORNAMENT].place == LOC_HOME) world.flags |= FLAG_PINK_SEEN;
    checkpoint();
    audio_scene(AUDIO_HOME);
    screen_mode = WINDOW;
}

static void leave_window(uint8_t read) {
    world.dawn_open = 0;
    dawn_reset();
    checkpoint();
    home_audio();
    if (!read) open_home();
    else if (world.item[ITEM_ORNAMENT].place == LOC_HOME)
        message(world.dawn_seconds < DAWN_DURATION ? &msg_home_pink : &next_window, NEXT_HOME);
    else if (world.item[ITEM_ORNAMENT].place == LOC_RETURNED && (world.flags & FLAG_PINK_SEEN))
        message(&msg_home_after, NEXT_HOME);
    else message(&msg_home_window, NEXT_HOME);
}

static void window_step(void) {
    uint8_t pink = world.item[ITEM_ORNAMENT].place == LOC_HOME;
    if (world.dawn_seconds < DAWN_DURATION && ++dawn_tick == 60) {
        dawn_tick = 0;
        ++world.dawn_seconds;
        if (world.dawn_seconds % 15 == 0) checkpoint();
    }
    dawn_frame(world.dawn_seconds, (dawn_tick >> 4) + ((world.dawn_seconds & 1) << 2), pink, world.calm);
}

static void open_history(void) {
    history_parent = screen_mode;
    history_open();
    screen_mode = HISTORY;
}

static void leave_completed_flat(void) {
    world.service_flags &= ~SERVICE_STAY_AT_HOME;
    checkpoint();
    open_home();
}

static void home_invite_or_log(void) {
    if (in_campaign() && campaign_home_invite())
        menu(CH_VISIT, "A little time", visit_options, 2);
    else open_history();
}

static void home_input(uint8_t key) {
    if (key & J_SELECT) home_invite_or_log();
    else if ((key & J_B) && world.phase == PHASE_COMPLETE) leave_completed_flat();
    else if (key & (J_UP | J_DOWN)) home_focus = (home_focus + ((key & J_DOWN) ? 2 : 6)) & 7;
    else if (key & (J_LEFT | J_RIGHT)) home_focus ^= 1;
    else if (key & J_A) {
        switch (home_focus) {
            case 0: audio_effect(SFX_KETTLE); message(flat_observation(0), NEXT_HOME); break;
            case 1: watch_window(); break;
            case 2: audio_effect(SFX_PAPER); message(flat_observation(1), NEXT_HOME); break;
            case 3:
                menu(CH_RADIO, "Tune the radio", radio_stations, tape_available() ? RADIO_COUNT : RADIO_TAPE);
                menu_cursor = world.radio_station;
                break;
            case 4:
                object_cursor = belongings_first_slot();
                place_source = NO_ITEM;
                screen_mode = OBJECTS;
                break;
            case 5:
                if (world.phase == PHASE_COMPLETE) leave_completed_flat();
                else home_sleep();
                break;
            case 6:
                audio_effect(SFX_PAPER);
                notes_open();
                screen_mode = FLAT_NOTES;
                break;
            case 7: home_invite_or_log(); break;
        }
    }
}

static void focus_bag_swap(uint8_t id) {
    uint8_t place;
    place_source = id;
    object_cursor = LOC_CARRY - LOC_HOME;
    for (place = LOC_CARRY; place < LOC_NESTED; ++place) {
        if (rearrange_action(id, place, object_at(place)) == REARRANGE_SWAP) {
            object_cursor = place - LOC_HOME;
            break;
        }
    }
}

static void belongings_input(uint8_t key) {
    uint8_t place, id, promise;
    if (object_cursor == NO_ITEM) {
        if (key & J_B) open_home();
        return;
    }
    place = LOC_HOME + object_cursor;
    id = object_at(place);
    promise = promise_for(id);
    if (key & J_B) {
        if (place_source != NO_ITEM) place_source = NO_ITEM;
        else open_home();
    } else if (key & (J_UP | J_DOWN | J_LEFT | J_RIGHT))
        object_cursor = belongings_next_slot(object_cursor, key);
    else if (key & J_SELECT) inspect_start(id, OBJECTS);
    else if (key & J_A) {
        if (place_source == NO_ITEM) place_source = id;
        else {
            uint8_t radio = world.radio_station;
            uint8_t action = rearrange_action(place_source, place, id);
            if (action == REARRANGE_CANCEL) place_source = NO_ITEM;
            else if ((action == REARRANGE_PLACE && place_item(place_source, place)) ||
                     (action == REARRANGE_SWAP && swap_home_items(place_source, id))) {
                if (place_source == ITEM_ORNAMENT || id == ITEM_ORNAMENT) world.dawn_seconds = 0;
                place_source = NO_ITEM;
                if (radio != world.radio_station) home_audio();
                checkpoint();
                audio_effect(SFX_HOOK);
            }
        }
    } else if (key & J_START && place_source == NO_ITEM && (world.promises & promise) && is_home(place)) {
        if (carry_item(id, world.item[id].basis)) {
            if (id == ITEM_ORNAMENT) world.dawn_seconds = 0;
            place_source = NO_ITEM;
            object_cursor = world.item[id].place - LOC_HOME;
            home_audio();
            checkpoint();
            audio_effect(SFX_PAPER);
        } else focus_bag_swap(id);
    }
}

static void draw_home(void) {
    if (screen_mode == COMPLETE)
        completion_draw(chapter_focus);
    else draw_flat_actions(home_focus, in_campaign() && campaign_home_invite());
}

static void redraw(void) {
    uint8_t i, row, last_menu = screen_mode == COMPLETE && world.shift == SHIFT_COUNT - 1;
    if (paused ? help_page == WORKBOOK_PAGE : screen_mode == FLAT_WORKBOOK) screen_begin(workbook_art());
    else if (paused || screen_mode == RACK || (screen_mode == OBJECTS && object_cursor != NO_ITEM) ||
        screen_mode == HISTORY) screen_begin(ART_NONE);
    else if (last_menu) screen_begin(year_ticket_saved_art());
    else if (screen_mode == YEAR_TICKET) screen_begin(year_ticket_art());
    else if (screen_mode == SOUNDCHECK) screen_begin(ART_SOUND_DESK);
    else if (screen_mode == CLOSING_SHEET) screen_begin(ART_CLOSING_SHEET);
    else if (screen_mode == FLAT_NOTES) screen_begin(notes_art());
    else if (screen_mode == INTRO) screen_begin(world.service_flags & SERVICE_INTRO_INSIDE ?
        ART_LEDGER_SLIDE : ART_TITLE);
    else if (screen_mode == TITLE || (screen_mode == MENU && menu_kind == CH_RESTART)) screen_begin(ART_TITLE);
    else if (screen_mode == MENU && menu_kind == CH_RADIO) screen_begin(ART_RADIO);
    else if (screen_mode == INSPECT) screen_begin(pocket_layer ? pocket_scene : inspection_art(inspect_id, inspect_view, open_zip, flash_frames));
    else screen_begin(background());
    if (!paused && !last_menu && (screen_mode == COUNTER || screen_mode == TEXT || screen_mode == HOME ||
        screen_mode == COMPLETE || screen_mode == MORNING ||
        (screen_mode == MENU && menu_kind != CH_RESTART))) draw_status_bar(visit_scene, at_work(), at_morning());
    if (!paused && !last_menu && !visit_scene && !at_work() &&
        (screen_mode == HOME || screen_mode == COMPLETE || screen_mode == TEXT ||
         screen_mode == WINDOW)) draw_home_objects();
    if (paused) {
        if (help_page == WORKBOOK_PAGE) workbook_draw();
        else if (help_page) draw_help(help_page - 1);
        else options_draw(screen_mode == TITLE, has_save, save_issue);
        screen_end();
        return;
    }
    switch (screen_mode) {
        case TITLE:
            accent_label(1, 0, "VESPER");
            label(14, 0, "02:17");
            accent_label(1, 12, "NOTHING LEFT");
            accent_label(1, 13, "TO CLAIM");
            draw_title_choices(title_cursor, has_save);
            label(1, 16, "START OPTIONS");
            label(1, 17, "RETAIN YOUR TICKET");
            break;
        case INTRO:
            draw_intro(world.service_flags & SERVICE_INTRO_INSIDE);
            break;
        case SHIFT_DATE:
            draw_shift_date();
            break;
        case COUNTER:
            if (world.phase == PHASE_CLOSE) {
                draw_closing_action();
            } else {
                accent_label(1, 12, "COAT CHECK");
                draw_counter_action(beat->kind == BEAT_CAMPAIGN_CLAIM &&
                    campaign_script == CAM_COAT_CLAIM && is_rack(world.item[ITEM_LONG_COAT].place) ?
                    BEAT_JACKET_LOST : beat->kind);
                label(1, 15, speakers[beat->line.speaker]);
                draw_counter_clock();
            }
            accent_label(1, 17, "SEL RACK      B LOG");
            break;
        case SOUNDCHECK: matinee_sound_draw(); break;
        case YEAR_TICKET: year_ticket_draw(); break;
        case CLOSING_SHEET:
            draw_closing_sheet();
            break;
        case FLAT_WORKBOOK: workbook_draw(); break;
        case FLAT_NOTES:
            notes_draw();
            break;
        case TEXT:
            accent_label(1, 12, speakers[text_speaker]);
            text_end = paragraph_reveal(13, 4, text, text_reveal);
            label(1, 17, text_reveal < text_end - text ? "A SHOW  SEL REPLAY" :
                *text_end ? "A MORE" : "A CONTINUE");
            break;
        case MENU:
            row = 12;
            if (menu_kind == CH_RADIO) {
                if (menu_cursor < RADIO_TAPE) radio_needle(menu_cursor);
                if (menu_count == RADIO_COUNT) row = 11;
            }
            accent_label(1, row, menu_label);
            for (i = 0; i < menu_count; ++i) {
                if (i == menu_cursor) focus_choice(0, row + 1 + i, 20, menu_options[i]);
                else label(1, row + 1 + i, menu_options[i]);
            }
            if (menu_kind == CH_LOST) accent_label(1, 16, "SELECT READ SLIP");
            label(1, 17, "A CHOOSE    B BACK");
            break;
        case HISTORY:
            history_draw(history_parent == COUNTER);
            break;
        case RACK:
            draw_rack(&rack);
            break;
        case INSPECT:
            if (pocket_layer) {
                pocket_draw(inspect_id, pocket_layer == 2);
                break;
            }
            if (inspect_id >= HERO_COUNT) {
                draw_belonging_view(inspect_id, inspect_view, pocket_scene != ART_NONE);
                break;
            }
            accent_label(1, 0, open_zip ? "BAG INTERIOR" : inspection_views[inspect_view].name);
            if (open_zip) {
                paragraph(12, 3, "A folded receipt.\nThe ink is gone.");
                focus_command(16, "Close zipper");
                label(1, 17, "B BACK");
                break;
            }
            if (inspect_view == VIEW_JACKET_POCKET && world.item[ITEM_PHOTO].place != LOC_NESTED)
                paragraph(12, 3, photo_empty.text);
            else if (flash_frames && inspect_view == VIEW_LIGHTER_OPEN)
                paragraph(12, 3, "The wheel catches.");
            else paragraph(12, 3, inspection_views[inspect_view].text);
            if (world.hotspots || inspect_focus) draw_hotspot(inspect_view, inspect_focus, world.hotspots);
            if (inspect_focus && !open_zip) focus_command(16, "Examine detail");
            else if (inspect_view == VIEW_JACKET_POCKET && world.item[ITEM_PHOTO].place == LOC_NESTED)
                focus_command(16, "Look at photo");
            else if (inspect_view == VIEW_JACKET_LINING && flap_open()) focus_command(16, "View open flap");
            else if (inspect_view == VIEW_LIGHTER_OPEN) focus_command(16, "Strike wheel");
            else if (inspect_view == VIEW_PHOTO_BACK && photo_inspection)
                focus_command(16, "Photo options");
            else focus_command(16, inspection_views[inspect_view].action);
            label(1, 17, inspect_id == ITEM_LIGHTER && inspect_view == VIEW_LIGHTER_OPEN ?
                "< CLOSE   B BACK" : inspect_id == ITEM_BURGUNDY ? "SEL ZIPPER  B BACK" :
                inspect_view == VIEW_PHOTO_BACK ? "SEL READ   B BACK" :
                inspect_view == VIEW_JACKET_POCKET ? "SEL CLOSE   B BACK" : "B BACK    < > VIEW");
            break;
        case HOME:
        case COMPLETE:
            draw_home();
            break;
        case OBJECTS:
            draw_belongings(object_cursor, place_source);
            break;
        case MORNING:
            label(1, 13, "MORNING HANDOFF");
            if (handoff_item() != NO_ITEM) label(1, 14, item_info[handoff_item()].name);
            label(1, 16, "A RETURN THE ITEM");
            break;
        case WINDOW:
            label(1, 0, "VESPER / DAWN");
            label(1, 17, "A READ     B LEAVE");
            break;
    }
    screen_end();
}

static void resume(void) {
    morning_reply = visit_scene = chapter_focus = visitor = public_scene = 0;
    update_pressure();
    audio_settings(world.music, world.sound);
    switch (world.phase) {
        case PHASE_WORK:
            if (world.shift == 0 && world.beat == 0 && !(world.service_flags & SERVICE_INTRO_DONE)) {
                if (world.service_flags & SERVICE_INTRO_INSIDE) work_audio(AUDIO_CLUB);
                else audio_scene(AUDIO_TITLE);
                screen_mode = INTRO;
            } else {
                work_audio(AUDIO_CLUB);
                if (world.service_flags & SERVICE_DATE_PENDING) {
                    screen_mode = SHIFT_DATE;
                    break;
                }
                open_counter();
                if (world.matinee_flags & MAT_ENCORE_PENDING) {
                    audio_matinee_perspective(world.matinee_flags & MAT_DANCE);
                    campaign_recall_encore();
                    message(&campaign_message, NEXT_AFTER_ENCORE);
                } else if (world.service_flags & SERVICE_PUBLIC_MASK) public_reply();
                else if (beat->kind == BEAT_ELLA_BLUE_HOLD && blue_handoff_done())
                    blue_handoff_reply();
            }
            break;
        case PHASE_CLOSE:
            work_audio(world.closing >= 4 ? AUDIO_VENT : AUDIO_CLOSING);
            open_counter();
            break;
        case PHASE_MORNING: work_audio(AUDIO_VENT); screen_mode = MORNING; break;
        default:
            if (world.dawn_open) {
                audio_scene(AUDIO_HOME);
                screen_mode = WINDOW;
            } else {
                home_audio();
                if (world.service_flags & SERVICE_EPILOGUE_PENDING) show_ending();
                else open_home();
            }
            break;
    }
}

static void pause_input(uint8_t key) {
    if (help_page == WORKBOOK_PAGE) {
        switch (workbook_input(key)) {
            case BOOK_LEARNED: audio_effect(SFX_PAPER); checkpoint(); break;
            case BOOK_EXIT: help_page = 0; break;
        }
        return;
    }
    if (help_page) {
        if ((key & (J_B | J_START)) || ((key & J_A) && help_page == HELP_PAGES)) {
            help_page = 0;
            if (screen_mode == INTRO) paused = 0;
        } else if ((key & (J_A | J_RIGHT)) && help_page < HELP_PAGES) ++help_page;
        else if ((key & J_LEFT) && help_page > 1) --help_page;
        return;
    }
    switch (options_input(key, screen_mode == TITLE)) {
        case OPTION_RESUME:
            paused = 0;
            break;
        case OPTION_CHANGED:
            audio_settings(world.music, world.sound);
            if (world.text_speed == TEXT_INSTANT) text_reveal = 255;
            if (has_save || screen_mode != TITLE) checkpoint();
            break;
        case OPTION_SAVE:
            checkpoint();
            break;
        case OPTION_WORKBOOK:
            workbook_open();
            help_page = WORKBOOK_PAGE;
            break;
        case OPTION_HELP:
            help_page = 1;
            break;
        case OPTION_TITLE:
            checkpoint();
            paused = 0;
            screen_mode = TITLE;
            title_cursor = 1;
            audio_scene(AUDIO_TITLE);
            break;
    }
}

static void input(uint8_t key) {
    if (paused) {
        pause_input(key);
        return;
    }
    if ((key & J_START) && screen_mode != FLAT_WORKBOOK &&
        !(screen_mode == OBJECTS && object_cursor < ANCHOR_COUNT + BOX_SIZE &&
          place_source == NO_ITEM && (world.promises & promise_for(object_at(LOC_HOME + object_cursor)))) &&
        !(screen_mode == MENU && menu_kind == CH_RESTART)) {
        paused = 1;
        if (screen_mode == INTRO) help_page = 1;
        else options_begin();
        if (screen_mode == WINDOW) checkpoint();
        return;
    }
    switch (screen_mode) {
        case TITLE:
            if ((key & (J_UP | J_DOWN)) && has_save) title_cursor ^= 1;
            else if (key & J_A) {
                if (title_cursor && has_save) {
                    if (!save_issue || save_load()) resume();
                } else if (has_save) menu(CH_RESTART, "Replace your save?", restart_options, 2);
                else {
                    reset_shift();
                    checkpoint();
                    resume();
                }
            }
            break;
        case INTRO:
            if ((key & J_B) || ((key & J_A) && (world.service_flags & SERVICE_INTRO_INSIDE))) {
                world.service_flags = (world.service_flags & ~SERVICE_INTRO_INSIDE) | SERVICE_INTRO_DONE;
                checkpoint();
                work_audio(AUDIO_CLUB);
                open_counter();
            } else if (key & J_A) {
                world.service_flags |= SERVICE_INTRO_INSIDE;
                checkpoint();
                work_audio(AUDIO_CLUB);
                audio_effect(SFX_DOOR);
            }
            break;
        case SHIFT_DATE:
            if (key & J_A) {
                world.service_flags &= ~SERVICE_DATE_PENDING;
                if (world.year_flags & BELL_AT_DOOR) audio_effect(SFX_BELL);
                checkpoint();
                open_counter();
            }
            break;
        case COUNTER:
            if (key & J_B) {
                open_history();
            } else if (key & J_SELECT) rack_open(RACK_BROWSE, 0, 0);
            else if (key & J_A) {
                if (world.phase == PHASE_CLOSE) close_step();
                else {
                    if (beat->kind == BEAT_INTAKE) audio_effect(SFX_DOOR);
                    visitor = beat->line.speaker;
                    public_scene = beat->kind == BEAT_ELLA_PUBLIC;
                    if (beat->kind == BEAT_MATINEE_SOUND) message(&beat->line, NEXT_ROUTE);
                    else if (beat->kind >= BEAT_CAMPAIGN_ASK) campaign_greeting();
                    else if (in_campaign() &&
                        ((campaign_script == CAM_BUS_ECHO && !(world.campaign_flags & CAM_FLAG_BUS)) ||
                         (campaign_script == CAM_RADIO_ECHO && !(world.campaign_flags & CAM_FLAG_RADIO)))) {
                        if (campaign_prepare_variant(campaign_script, CAM_VARIANT_ABSENT))
                            after_advance(&campaign_message);
                        else dispatch(NEXT_BEAT);
                    } else if (beat->kind == BEAT_ELLA_BLUE_RETURN && !is_rack(world.item[ITEM_HOLDALL].place))
                        after_advance(&msg_ella_no_blue);
                    else if (beat->kind == BEAT_ELLA_ROSE_REVIEW && !is_rack(world.item[ITEM_ROSE].place))
                        after_advance(&msg_ella_no_rose);
                    else if (beat->kind == BEAT_JACKET_RECHECK && is_rack(world.item[ITEM_JACKET].place))
                        route();
                    else if (beat->kind == BEAT_RETURN && beat->group == 33 && world.item[ITEM_JACKET].ticket == 13)
                        message(&msg_jacket_ticket_found, NEXT_ROUTE);
                    else if (beat->kind == BEAT_ELLA_AFTER && !(world.flags & (FLAG_PUBLIC | FLAG_BOUNDARY)))
                        dispatch(NEXT_BEAT);
                    else if (beat->kind == BEAT_ORNAMENT_REVIEW && !is_rack(world.item[ITEM_ORNAMENT].place))
                        dispatch(NEXT_BEAT);
                    else if (beat->kind == BEAT_ROSE_CONFLICT &&
                        (!is_rack(world.item[ITEM_ROSE].place) || world.item[ITEM_ROSE].basis != BASIS_HOLD))
                        after_advance(&msg_ornament_no_visit);
                    else if (beat->kind == BEAT_ELLA_ROSE_REVIEW && world.item[ITEM_ROSE].state)
                        message(&msg_rose_verified, NEXT_ROUTE);
                    else if (beat->kind == BEAT_UMBRELLA_CLAIM && !owns(ITEM_UMBRELLA))
                        dispatch(NEXT_BEAT);
                    else if (beat->kind == BEAT_ELLA_ECHO && !(world.service_flags & SERVICE_ELLA_HEARD))
                        dispatch(NEXT_BEAT);
                    else if (beat->kind == BEAT_RETURN && in_campaign() && campaign_script == CAM_BELL_PAIR &&
                             campaign_prepare_paired_pickup())
                        message(&campaign_message, NEXT_ROUTE);
                    else message(pocket_pickup(beat), NEXT_ROUTE);
                }
            }
            break;
        case TEXT:
            if (key & J_SELECT) {
                text_reveal = 0;
                text_tick = 0;
            } else if (key & J_A) {
                if (text_reveal < text_end - text) text_reveal = 255;
                else if (*text_end) {
                    text = text_end;
                    text_reveal = world.text_speed == TEXT_INSTANT ? 255 : 0;
                } else dispatch(text_next);
            }
            break;
        case MENU:
            if (key & J_UP) menu_cursor = (menu_cursor + menu_count - 1) % menu_count;
            else if (key & J_DOWN) menu_cursor = (menu_cursor + 1) % menu_count;
            else if (key & J_A) select_choice();
            else if ((key & J_SELECT) && menu_kind == CH_LOST)
                open_receipt(ITEM_JACKET, HISTORY_REFERENCE);
            else if (key & J_B) {
                if (menu_kind == CH_RESTART) {
                    title_cursor = 1;
                    screen_mode = TITLE;
                }
                else if (menu_options == pocket_options) screen_mode = INSPECT;
                else if (menu_kind == CH_JACKET_RETURN) screen_mode = RACK;
                else if (menu_kind == CH_VISIT || menu_kind == CH_RADIO) open_home();
                else open_counter();
            }
            break;
        case HISTORY:
            switch (history_input(key, history_parent == COUNTER)) {
                case HISTORY_TRACE:
                    rack_open(RACK_BROWSE, 0, 0);
                    rack.cursor = history_live_hook() - LOC_RACK;
                    rack.from_log = 1;
                    break;
                case HISTORY_BACK: screen_mode = history_parent; break;
                case HISTORY_USE_SLIP: message(&campaign_message, NEXT_RACK); break;
            }
            break;
        case CLOSING_SHEET:
            if (key & J_B) open_counter();
            else if (key & J_SELECT) {
                history_parent = CLOSING_SHEET;
                history_open_rack();
                screen_mode = HISTORY;
            } else if ((key & J_A) && quiet_closing()) {
                reconcile_rack();
                world.closing = 4;
                audio_effect(SFX_SWITCH);
                if (world.shift >= YEAR_FIRST_SHIFT) {
                    checkpoint();
                    night_text(CAM_NIGHT_CLOSING, 0, NEXT_LEAVE_WORK);
                } else close_step();
            } else if ((key & J_A) || ((key & J_RIGHT) && quiet_closing())) {
                world.closing = 1;
                checkpoint();
                audio_effect(SFX_PAPER);
                open_counter();
            }
            break;
        case SOUNDCHECK:
            switch (matinee_sound_input(key)) {
                case MAT_DONE:
                    work_audio(AUDIO_CLUB);
                    if (world.shift == MATINEE_LAST_SHIFT) audio_matinee_call(world.matinee_cue);
                    dispatch(NEXT_BEAT);
                    break;
                case MAT_BACK:
                    if (world.phase == PHASE_COMPLETE) { home_audio(); open_home(); }
                    else { work_audio(AUDIO_CLUB); open_counter(); }
                    break;
            }
            break;
        case RACK: rack_input(key); break;
        case FLAT_NOTES:
            switch (notes_input(key)) {
                case NOTES_CHANGED: checkpoint(); audio_effect(SFX_PAPER); break;
                case NOTES_EXIT: open_home(); break;
                case NOTES_BOOK: workbook_open(); screen_mode = FLAT_WORKBOOK; break;
            }
            break;
        case FLAT_WORKBOOK:
            switch (workbook_input(key)) {
                case BOOK_LEARNED: audio_effect(SFX_PAPER); checkpoint(); break;
                case BOOK_EXIT: screen_mode = FLAT_NOTES; break;
            }
            break;
        case INSPECT: inspect_input(key); break;
        case HOME: home_input(key); break;
        case OBJECTS: belongings_input(key); break;
        case MORNING: if (key & J_A) do_handoff(); break;
        case WINDOW:
            if (key & J_B) leave_window(0);
            else if (key & J_A) leave_window(1);
            break;
        case YEAR_TICKET:
            switch (year_ticket_input(key)) {
                case TICKET_COMMITTED: checkpoint(); break;
                case TICKET_FINISHED: dispatch(NEXT_ENDING); break;
            }
            break;
        case COMPLETE:
            switch (completion_input(key, &chapter_focus)) {
                case END_NEXT: start_next_shift(); break;
                case END_DAWN: watch_window(); break;
                case END_HISTORY: open_history(); break;
                case END_CALL:
                    audio_scene(AUDIO_HOME);
                    matinee_sound_open();
                    screen_mode = SOUNDCHECK;
                    break;
                case END_TICKET:
                    world.service_flags |= SERVICE_EPILOGUE_PENDING;
                    checkpoint();
                    open_year_ticket(0);
                    break;
                case END_FLAT:
                    world.service_flags |= SERVICE_STAY_AT_HOME;
                    checkpoint();
                    home_audio();
                    open_home();
                    break;
                case END_TITLE:
                    title_cursor = 1;
                    screen_mode = TITLE;
                    audio_scene(AUDIO_TITLE);
                    break;
            }
            break;
    }
}

void game(void) BANKED {
    uint8_t old = 0, keys, pressed;
    if (_cpu == CGB_TYPE) cpu_fast();
    render_init();
    world_reset();
    has_save = save_load();
    title_cursor = has_save;
    audio_init();
    audio_settings(world.music, world.sound);
    audio_scene(AUDIO_TITLE);
    screen_mode = TITLE;
    redraw();
    while (1) {
        vsync();
        audio_tick();
        keys = joypad();
        pressed = keys & ~old;
        old = keys;
        if (pressed) {
            input(pressed);
            redraw();
        }
        if (paused) continue;
        if ((screen_mode == COUNTER || screen_mode == TEXT) && portrait_turn_due()) redraw();
        if (screen_mode == SOUNDCHECK && matinee_sound_tick()) redraw();
        if (screen_mode == WINDOW) window_step();
        if (screen_mode == TEXT && text_reveal < text_end - text &&
            ++text_tick >= (world.text_speed == TEXT_SLOW ? 5 : 2)) {
            text_tick = 0;
            text_reveal += 2;
            redraw();
        }
        if (flash_frames && !--flash_frames && screen_mode == INSPECT) redraw();
    }
}
