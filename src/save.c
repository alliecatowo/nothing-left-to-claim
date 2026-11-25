#pragma bank 3

#include "save.h"
#include "world.h"
#include "matinee.h"
#include "campaign_runtime.h"
#include "ledger.h"
#include "visitors.h"
#include "ren_life.h"
#include "year_ending.h"
#include "workbook.h"
#include <gb/gb.h>
#include <string.h>

#define VERSION 8
#define PERSONAL_VERSION 7
#define YEAR_ITEMS 40
#define YEAR_VERSION 6
#define MATINEE_VERSION 5
#define LEGACY_ITEMS 34
#define JOURNAL_VERSION 4
#define PERSONAL_BYTES 3
#define YEAR_STORY_BYTES 5
#define STORY_BYTES (YEAR_STORY_BYTES + PERSONAL_BYTES)
#define MAGIC 0xC7
#define FIELDS 8
#define OLD_HEADER 6
#define HEADER 7
#define V1_ITEMS 12
#define V2_ITEMS 17
#define V3_ITEMS 29
#define V1_RECORD 6
#define OLD_RECORD 8
#define RECORD 9
#define OLD_OPTIONS 8
#define OPTIONS_SIZE 9
#define V1_LENGTH (FIELDS + V1_ITEMS * V1_RECORD)
#define V2_LENGTH (FIELDS + V2_ITEMS * OLD_RECORD + OLD_OPTIONS)
#define V3_LENGTH (FIELDS + V3_ITEMS * OLD_RECORD + OPTIONS_SIZE)
#define OPTIONS (FIELDS + ITEM_COUNT * RECORD)
#define LOG_COUNT (OPTIONS + OPTIONS_SIZE)
#define LOG_ROWS (LOG_COUNT + 1)
#define MAX_LENGTH (LOG_ROWS + RECEIPT_CAPACITY * RECEIPT_BYTES + STORY_BYTES)

typedef char payload_fits_slot[MAX_LENGTH + HEADER <= 0x0c00 ? 1 : -1];

static volatile uint8_t * const copies[2] = {(volatile uint8_t *)0xA000, (volatile uint8_t *)0xAC00};
static uint8_t generation;
static uint8_t active = 1;

/* CRC-16/CCITT, polynomial 0x1021, one byte per lookup. */
static const uint16_t crc_table[256] = {
    0x0000, 0x1021, 0x2042, 0x3063, 0x4084, 0x50a5, 0x60c6, 0x70e7,
    0x8108, 0x9129, 0xa14a, 0xb16b, 0xc18c, 0xd1ad, 0xe1ce, 0xf1ef,
    0x1231, 0x0210, 0x3273, 0x2252, 0x52b5, 0x4294, 0x72f7, 0x62d6,
    0x9339, 0x8318, 0xb37b, 0xa35a, 0xd3bd, 0xc39c, 0xf3ff, 0xe3de,
    0x2462, 0x3443, 0x0420, 0x1401, 0x64e6, 0x74c7, 0x44a4, 0x5485,
    0xa56a, 0xb54b, 0x8528, 0x9509, 0xe5ee, 0xf5cf, 0xc5ac, 0xd58d,
    0x3653, 0x2672, 0x1611, 0x0630, 0x76d7, 0x66f6, 0x5695, 0x46b4,
    0xb75b, 0xa77a, 0x9719, 0x8738, 0xf7df, 0xe7fe, 0xd79d, 0xc7bc,
    0x48c4, 0x58e5, 0x6886, 0x78a7, 0x0840, 0x1861, 0x2802, 0x3823,
    0xc9cc, 0xd9ed, 0xe98e, 0xf9af, 0x8948, 0x9969, 0xa90a, 0xb92b,
    0x5af5, 0x4ad4, 0x7ab7, 0x6a96, 0x1a71, 0x0a50, 0x3a33, 0x2a12,
    0xdbfd, 0xcbdc, 0xfbbf, 0xeb9e, 0x9b79, 0x8b58, 0xbb3b, 0xab1a,
    0x6ca6, 0x7c87, 0x4ce4, 0x5cc5, 0x2c22, 0x3c03, 0x0c60, 0x1c41,
    0xedae, 0xfd8f, 0xcdec, 0xddcd, 0xad2a, 0xbd0b, 0x8d68, 0x9d49,
    0x7e97, 0x6eb6, 0x5ed5, 0x4ef4, 0x3e13, 0x2e32, 0x1e51, 0x0e70,
    0xff9f, 0xefbe, 0xdfdd, 0xcffc, 0xbf1b, 0xaf3a, 0x9f59, 0x8f78,
    0x9188, 0x81a9, 0xb1ca, 0xa1eb, 0xd10c, 0xc12d, 0xf14e, 0xe16f,
    0x1080, 0x00a1, 0x30c2, 0x20e3, 0x5004, 0x4025, 0x7046, 0x6067,
    0x83b9, 0x9398, 0xa3fb, 0xb3da, 0xc33d, 0xd31c, 0xe37f, 0xf35e,
    0x02b1, 0x1290, 0x22f3, 0x32d2, 0x4235, 0x5214, 0x6277, 0x7256,
    0xb5ea, 0xa5cb, 0x95a8, 0x8589, 0xf56e, 0xe54f, 0xd52c, 0xc50d,
    0x34e2, 0x24c3, 0x14a0, 0x0481, 0x7466, 0x6447, 0x5424, 0x4405,
    0xa7db, 0xb7fa, 0x8799, 0x97b8, 0xe75f, 0xf77e, 0xc71d, 0xd73c,
    0x26d3, 0x36f2, 0x0691, 0x16b0, 0x6657, 0x7676, 0x4615, 0x5634,
    0xd94c, 0xc96d, 0xf90e, 0xe92f, 0x99c8, 0x89e9, 0xb98a, 0xa9ab,
    0x5844, 0x4865, 0x7806, 0x6827, 0x18c0, 0x08e1, 0x3882, 0x28a3,
    0xcb7d, 0xdb5c, 0xeb3f, 0xfb1e, 0x8bf9, 0x9bd8, 0xabbb, 0xbb9a,
    0x4a75, 0x5a54, 0x6a37, 0x7a16, 0x0af1, 0x1ad0, 0x2ab3, 0x3a92,
    0xfd2e, 0xed0f, 0xdd6c, 0xcd4d, 0xbdaa, 0xad8b, 0x9de8, 0x8dc9,
    0x7c26, 0x6c07, 0x5c64, 0x4c45, 0x3ca2, 0x2c83, 0x1ce0, 0x0cc1,
    0xef1f, 0xff3e, 0xcf5d, 0xdf7c, 0xaf9b, 0xbfba, 0x8fd9, 0x9ff8,
    0x6e17, 0x7e36, 0x4e55, 0x5e74, 0x2e93, 0x3eb2, 0x0ed1, 0x1ef0,
};

static uint16_t crc_start(uint8_t version, uint8_t serial) {
    return 0xffffu ^ serial ^ (version == 1 ? 0u : (uint16_t)version * 257u);
}

static uint16_t crc_bytes(uint16_t crc, const uint8_t *value, uint16_t length) {
    while (length--) {
        uint8_t index = (uint8_t)(crc >> 8) ^ *value++;
        crc = (crc << 8) ^ crc_table[index];
    }
    return crc;
}

static uint8_t item_count(uint8_t version) {
    if (version == VERSION) return ITEM_COUNT;
    if (version >= YEAR_VERSION) return YEAR_ITEMS;
    if (version >= JOURNAL_VERSION) return LEGACY_ITEMS;
    if (version == 3) return V3_ITEMS;
    return version == 2 ? V2_ITEMS : V1_ITEMS;
}

static uint8_t record_size(uint8_t version) {
    if (version >= JOURNAL_VERSION) return RECORD;
    return version == 1 ? V1_RECORD : OLD_RECORD;
}

static uint16_t slot_length(volatile const uint8_t *slot) {
    return slot[1] >= JOURNAL_VERSION ? (uint16_t)slot[2] | (uint16_t)slot[6] << 8 : slot[2];
}

/* The caller holds SRAM bank zero enabled for the full read. */
static const uint8_t *payload(volatile const uint8_t *slot) {
    return (const uint8_t *)slot + (slot[1] >= JOURNAL_VERSION ? HEADER : OLD_HEADER);
}

/* In v6 the spare flag bits carry the ninth bit of each calendar date. */
static uint16_t receipt_count_offset(uint8_t version) {
    return FIELDS + (uint16_t)item_count(version) * RECORD + OPTIONS_SIZE;
}

static uint16_t date_value(uint8_t low, uint8_t flags, uint8_t mask) {
    return (flags & mask ? 256u : 0u) + low;
}

static uint8_t valid_log(const uint8_t *bytes, uint16_t length, uint8_t version) {
    uint16_t offset = receipt_count_offset(version), today = dates[bytes[0]];
    uint8_t count = bytes[offset], row;
    uint8_t tail = version >= PERSONAL_VERSION ? STORY_BYTES : version == YEAR_VERSION ? YEAR_STORY_BYTES : version == MATINEE_VERSION ? 3 : 0;
    const uint8_t *p = bytes + offset + 1;
    if (count > (version >= YEAR_VERSION ? RECEIPT_CAPACITY : 128) || length != offset + 1 + (uint16_t)count * RECEIPT_BYTES + tail) return 0;
    for (row = 0; row < count; ++row, p += RECEIPT_BYTES) {
        uint16_t intake = date_value(p[2], p[5], 64), changed = date_value(p[6], p[5], 128);
        if (p[0] >= item_count(version) || !p[1] || !intake || intake > 365 ||
            p[3] >= SPEAKER_COUNT || p[4] > RACK_SIZE || (version < YEAR_VERSION && (p[5] & 0xc0)) ||
            changed < intake || changed > today || !p[7] || p[8] >= SPEAKER_COUNT) return 0;
    }
    return 1;
}

static uint8_t valid_state(const uint8_t *bytes, uint8_t version, uint16_t length) {
    uint8_t id, place, promise, matched = 0, index, public_reply;
    uint8_t count = item_count(version), size = record_size(version);
    const uint8_t *p = bytes + FIELDS;
    const uint8_t *options = p + (uint16_t)count * size;
    uint16_t year_end = version >= PERSONAL_VERSION ? length - PERSONAL_BYTES : length;
    uint32_t occupied = 0, flag;
    if (bytes[0] >= (version <= 2 ? FIRST_CHAPTER_SHIFTS : version < MATINEE_VERSION ? MATINEE_FIRST_SHIFT : version == MATINEE_VERSION ? YEAR_FIRST_SHIFT : SHIFT_COUNT) ||
        bytes[2] > PHASE_COMPLETE || bytes[3] > 4 || bytes[6] > 1 || bytes[7] > 1) return 0;
    if (bytes[2] == PHASE_WORK && bytes[1] >= shift_beat_count(bytes[0])) return 0;
    if ((bytes[2] == PHASE_MORNING && !bytes[5]) || (bytes[2] == PHASE_COMPLETE && bytes[5])) return 0;
    if (version != 1 && (options[0] > TEXT_SLOW || options[1] > 1 ||
        options[2] > 1 || options[3] > 1 ||
        options[4] >= (version >= JOURNAL_VERSION ? RADIO_COUNT : RADIO_FORECAST) ||
        ((uint16_t)options[7] << 8 | options[6]) > DAWN_DURATION ||
        (options[3] && bytes[2] != PHASE_HOME && bytes[2] != PHASE_COMPLETE))) return 0;
    if (version >= JOURNAL_VERSION) {
        if (!valid_log(bytes, length, version) ||
            ((options[5] & (SERVICE_STAY_AT_HOME | SERVICE_EPILOGUE_PENDING)) &&
                bytes[2] != PHASE_COMPLETE)) return 0;
        if ((options[5] & SERVICE_INTRO_INSIDE) &&
            (bytes[0] || bytes[1] || bytes[2] != PHASE_WORK || (options[5] & SERVICE_INTRO_DONE))) return 0;
        if ((options[5] & SERVICE_DATE_PENDING) &&
            (!bytes[0] || bytes[1] || bytes[2] != PHASE_WORK)) return 0;
        public_reply = options[5] & SERVICE_PUBLIC_MASK;
        if (public_reply && (public_reply == SERVICE_PUBLIC_MASK ||
            bytes[0] != 2 || bytes[2] != PHASE_WORK || !(bytes[4] & FLAG_PUBLIC) ||
            shifts[2][bytes[1]].kind != BEAT_ELLA_BLUE_RETURN)) return 0;
    }
    if (version >= MATINEE_VERSION) {
        uint16_t end = year_end - (version >= YEAR_VERSION ? 2 : 0);
        uint8_t matinee = bytes[end - 2];
        if (bytes[end - 1] > 27 || (matinee & 0xe0)) return 0;
        if (bytes[0] < MATINEE_FIRST_SHIFT && (matinee || bytes[end - 1])) return 0;
        if ((matinee & MAT_ENCORE_PENDING) && (bytes[0] != MATINEE_LAST_SHIFT || bytes[2] != PHASE_WORK)) return 0;
    }
    if (version >= PERSONAL_VERSION && (bytes[year_end + 2] & ~WORK_SKILLS_MASK ||
        !ren_life_valid(bytes[year_end] | (uint16_t)bytes[year_end + 1] << 8, bytes[0]))) return 0;
    for (id = 0; id < count; ++id, p += size) {
        place = p[0];
        if (place == LOC_DESK && (version < YEAR_VERSION || id != ITEM_BELL || !(bytes[year_end - 1] & BELL_AT_DOOR))) return 0;
        if (place > LOC_DESK || (version >= YEAR_VERSION ? (p[4] & 0xcf) : p[4]) > BASIS_LOAN) return 0;
        if (is_rack(place) && (!p[1] || (p[4] & 15) > BASIS_UNCLAIMED)) return 0;
        if (version < JOURNAL_VERSION && p[1] && (!p[2] || p[2] > dates[bytes[0]])) return 0;
        if (version >= YEAR_VERSION && (date_value(p[2], p[4], 16) > 365 || date_value(p[3], p[4], 32) > 372)) return 0;
        if (id >= ITEM_RED_SCORE && p[5] > 1) return 0;
        if (id == ITEM_REN_COAT && p[5] && (bytes[0] != SHIFT_COUNT - 1 ||
            bytes[2] != PHASE_COMPLETE || !(p[5] & TICKET_PLACE_MASK) ||
            (p[5] & TICKET_PLACE_MASK) > TICKET_GLASS || (p[5] >> 2) >= TICKET_MEMORIES)) return 0;
        if (place == LOC_NESTED && id != ITEM_PHOTO) return 0;
        if (version != 1 && (p[6] >= SPEAKER_COUNT || p[7] >= SPEAKER_COUNT)) return 0;
        if (version >= JOURNAL_VERSION) {
            index = p[8];
            if (index > options[OPTIONS_SIZE] || (p[1] && !index)) return 0;
            if (index) {
                const uint8_t *row = options + OPTIONS_SIZE + 1 + (uint16_t)(index - 1) * RECEIPT_BYTES;
                if (row[0] != id || date_value(row[2], row[5], 64) != date_value(p[2], p[4], 16) || row[7] != p[1]) return 0;
                if (is_rack(place)) {
                    uint8_t basis = p[4] & 15;
                    uint8_t status = basis == BASIS_HOLD ? RECEIPT_HELD :
                        basis == BASIS_UNCLAIMED ? RECEIPT_UNCLAIMED : RECEIPT_OPEN;
                    if (row[4] != place || (row[5] & RECEIPT_STATE_MASK) != status) return 0;
                }
            }
        }
        if (version >= JOURNAL_VERSION && id == ITEM_TAPE && options[4] == RADIO_TAPE &&
            ((p[4] & 15) != BASIS_LOAN || place < LOC_HOME || place >= LOC_NESTED ||
             (place >= LOC_CARRY && (bytes[5] & PROMISE_TAPE)))) return 0;
        promise = bytes[5] & promise_for(id);
        if (promise) {
            if (place < LOC_HOME || place >= LOC_NESTED ||
                (bytes[2] == PHASE_MORNING && place < LOC_CARRY)) return 0;
            matched |= promise;
        }
        if (place >= LOC_RACK && place < LOC_NESTED) {
            flag = 1ul << (place - LOC_RACK);
            if (occupied & flag) return 0;
            occupied |= flag;
        }
    }
    return matched == bytes[5];
}

static uint8_t valid(volatile const uint8_t *slot) {
    uint16_t crc, length;
    uint8_t version = slot[1];
    if (slot[0] != MAGIC) return 0;
    length = slot_length(slot);
    if (!((version == 1 && length == V1_LENGTH) ||
        (version == 2 && length == V2_LENGTH) ||
        (version == 3 && length == V3_LENGTH) ||
        (version >= JOURNAL_VERSION && version <= VERSION && length > receipt_count_offset(version) && length <= MAX_LENGTH))) return 0;
    const uint8_t *bytes = payload(slot);
    crc = crc_bytes(crc_start(version, slot[3]), bytes, length);
    return (uint8_t)crc == slot[4] && (uint8_t)(crc >> 8) == slot[5] && valid_state(bytes, version, length);
}

typedef struct {
    volatile uint8_t *next;
    uint16_t crc;
    uint8_t ok;
} SaveWriter;

static void write_record(SaveWriter *writer, const uint8_t *record, uint8_t size) {
    volatile uint8_t *destination = writer->next;
    writer->crc = crc_bytes(writer->crc, record, size);
    memcpy((void *)destination, record, size);
    writer->next += size;
    while (size--) {
        if (*destination++ != *record++) writer->ok = 0;
    }
}

/* Largest individual block is the options and the journal count. */
#define BLOCK_SIZE (OPTIONS_SIZE + 1)
typedef char records_fit_block[FIELDS <= BLOCK_SIZE && RECORD <= BLOCK_SIZE &&
    RECEIPT_BYTES <= BLOCK_SIZE && STORY_BYTES <= BLOCK_SIZE ? 1 : -1];

static void serialize(SaveWriter *writer) {
    uint8_t id, block[BLOCK_SIZE];
    uint8_t *p = block;
    Object *item;
    Receipt *row;
    *p++ = world.shift;
    *p++ = world.beat;
    *p++ = world.phase;
    *p++ = world.closing;
    *p++ = world.flags;
    *p++ = world.promises;
    *p++ = world.music;
    *p++ = world.sound;
    write_record(writer, block, FIELDS);
    for (id = 0, item = world.item; id < ITEM_COUNT; ++id, ++item) {
        p = block;
        *p++ = item->place;
        *p++ = item->ticket;
        *p++ = item->intake_day;
        *p++ = item->due_day;
        *p++ = item->basis | (item->intake_day >= 256 ? 16 : 0) | (item->due_day >= 256 ? 32 : 0);
        *p++ = item->state;
        *p++ = item->depositor;
        *p++ = item->stated_owner;
        *p++ = item->receipt;
        write_record(writer, block, RECORD);
    }
    p = block;
    *p++ = world.text_speed;
    *p++ = world.calm;
    *p++ = world.hotspots;
    *p++ = world.dawn_open;
    *p++ = world.radio_station;
    *p++ = world.service_flags;
    *p++ = (uint8_t)world.dawn_seconds;
    *p++ = (uint8_t)(world.dawn_seconds >> 8);
    *p++ = world.campaign_flags;
    *p++ = receipt_count;
    write_record(writer, block, OPTIONS_SIZE + 1);
    for (id = 0, row = receipts; id < receipt_count; ++id, ++row) {
        p = block;
        *p++ = row->item;
        *p++ = row->original_ticket;
        *p++ = row->intake_day;
        *p++ = row->depositor;
        *p++ = row->hook;
        *p++ = row->status | (row->intake_day >= 256 ? 64 : 0) | (row->changed_day >= 256 ? 128 : 0);
        *p++ = row->changed_day;
        *p++ = row->current_ticket;
        *p++ = row->stated_owner;
        write_record(writer, block, RECEIPT_BYTES);
    }
    p = block;
    *p++ = world.story_flags;
    *p++ = world.matinee_flags;
    *p++ = world.matinee_cue;
    *p++ = world.people_flags;
    *p++ = world.year_flags;
    *p++ = (uint8_t)world.ren_life;
    *p++ = (uint8_t)(world.ren_life >> 8);
    *p++ = world.work_skills;
    write_record(writer, block, STORY_BYTES);
}

static void deserialize(const uint8_t *p, uint8_t version) {
    uint8_t id, count = item_count(version);
    Object *item;
    Receipt *row;
    world_reset();
    world.shift = *p++;
    world.beat = *p++;
    world.phase = *p++;
    world.closing = *p++;
    world.flags = *p++;
    world.promises = *p++;
    world.music = *p++;
    world.sound = *p++;
    for (id = 0; id < count; ++id) {
        item = &world.item[id];
        item->place = *p++;
        item->ticket = *p++;
        item->intake_day = *p++;
        item->due_day = *p++;
        item->basis = *p++;
        if (version >= YEAR_VERSION) {
            item->intake_day = date_value(item->intake_day, item->basis, 16);
            item->due_day = date_value(item->due_day, item->basis, 32);
            item->basis &= 15;
        }
        item->state = *p++;
        if (version != 1) {
            item->depositor = *p++;
            item->stated_owner = *p++;
        }
        if (version >= JOURNAL_VERSION) item->receipt = *p++;
    }
    if (version != 1) {
        world.text_speed = *p++;
        world.calm = *p++;
        world.hotspots = *p++;
        world.dawn_open = *p++;
        world.radio_station = *p++;
        world.service_flags = *p++;
        world.dawn_seconds = p[0] | (uint16_t)p[1] << 8;
        p += 2;
        if (version >= 3) world.campaign_flags = *p++;
    }
    if (version < JOURNAL_VERSION) {
        world.service_flags = (world.service_flags & ~(SERVICE_INTRO_INSIDE | SERVICE_DATE_PENDING)) |
            SERVICE_INTRO_DONE;
        ledger_import();
        return;
    }
    receipt_count = *p++;
    for (id = 0, row = receipts; id < receipt_count; ++id, ++row) {
        row->item = *p++;
        row->original_ticket = *p++;
        row->intake_day = *p++;
        row->depositor = *p++;
        row->hook = *p++;
        row->status = *p++;
        row->changed_day = *p++;
        row->current_ticket = *p++;
        row->stated_owner = *p++;
        if (version >= YEAR_VERSION) {
            row->intake_day = date_value(row->intake_day, row->status, 64);
            row->changed_day = date_value(row->changed_day, row->status, 128);
            row->status &= 63;
        }
        /* Older journals left a gifted lighter open. It was given at pickup
           on its intake day. Preserve the recorded hook and every earlier slip. */
        if (row->item == ITEM_LIGHTER && world.item[ITEM_LIGHTER].basis == BASIS_GIFT &&
            world.item[ITEM_LIGHTER].receipt == id + 1 && (row->status & RECEIPT_STATE_MASK) == RECEIPT_OPEN)
            row->status |= RECEIPT_RETURNED;
    }
    if (version >= MATINEE_VERSION) {
        world.story_flags = *p++;
        world.matinee_flags = *p++;
        world.matinee_cue = *p++;
        if (version >= YEAR_VERSION) {
            world.people_flags = *p++;
            world.year_flags = *p++;
            if (version >= PERSONAL_VERSION) {
                world.ren_life = p[0] | (uint16_t)p[1] << 8;
                world.work_skills = p[2];
            }
        }
    }
}

uint8_t save_load(void) BANKED {
    uint8_t a, b, version;
    ENABLE_RAM;
    SWITCH_RAM(0);
    a = valid(copies[0]);
    b = valid(copies[1]);
    if (!(a || b)) {
        DISABLE_RAM;
        return 0;
    }
    active = b && (!a || (int8_t)(copies[1][3] - copies[0][3]) > 0);
    generation = copies[active][3];
    version = copies[active][1];
    deserialize(payload(copies[active]), version);
    DISABLE_RAM;
    return 1;
}

/* Read through a separate function so SDCC emits a physical SRAM read even
   when the caller checked the same byte immediately after writing it. */
static uint8_t marker_is(volatile const uint8_t *slot, uint8_t marker) {
    return *slot == marker;
}

static uint8_t write_slot(volatile uint8_t *slot, uint8_t serial) {
    uint16_t length, seed = crc_start(VERSION, serial);
    SaveWriter writer;
    writer.next = slot + HEADER;
    writer.crc = seed;
    writer.ok = 1;
    slot[0] = 0;
    if (!marker_is(slot, 0)) return 0;
    serialize(&writer);
    if (!writer.ok) return 0;
    length = writer.next - (slot + HEADER);
    slot[1] = VERSION;
    slot[2] = (uint8_t)length;
    slot[3] = serial;
    slot[4] = (uint8_t)writer.crc;
    slot[5] = (uint8_t)(writer.crc >> 8);
    slot[6] = (uint8_t)(length >> 8);
    /* After each block's exact comparison, check for aliasing or damage
       elsewhere in the finished payload before making the slot visible. */
    if (slot[0] || slot[1] != VERSION || slot[3] != serial || slot_length(slot) != length ||
        slot[4] != (uint8_t)writer.crc || slot[5] != (uint8_t)(writer.crc >> 8) ||
        crc_bytes(seed, (const uint8_t *)(slot + HEADER), length) != writer.crc) return 0;
    slot[0] = MAGIC;
    return marker_is(slot, MAGIC);
}

uint8_t save_commit(void) BANKED {
    uint8_t next = active ^ 1u, serial = generation + 1, stored;
    if (receipt_count > RECEIPT_CAPACITY) return 0;
    ledger_sync();
    ENABLE_RAM;
    SWITCH_RAM(0);
    stored = write_slot(copies[next], serial);
    DISABLE_RAM;
    if (stored) {
        active = next;
        generation = serial;
    }
    return stored;
}
