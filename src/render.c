#include "render.h"
#include "font.h"
#include "expressions.h"
#include "world.h"
#include <gb/gb.h>
#include <gb/cgb.h>
#include <string.h>
#include "art.inc"
#include "art_icons.inc"
#include "art_dawn.inc"

#define ICON_BASE 0
#define NEEDLE_TILE ITEM_COUNT
#define FOCUS_TILE (ITEM_COUNT + 1)
#define FOCUS_SPRITE 6
#define UI FONT_PALETTE
#define WIDTH 20
#define HEIGHT 18

/* Enamel finder corner and the brass cap on the tuning wire. */
static const uint8_t focus_tile[] = {
    0x7c,0x00, 0xfc,0x7c, 0xe0,0x40, 0xc0,0x40,
    0xc0,0x40, 0xc0,0x40, 0x40,0x00, 0x00,0x00
};
static const uint8_t needle_tile[] = {
    0x3c,0x00, 0x34,0x18, 0x38,0x10, 0x18,0x10,
    0x18,0x10, 0x18,0x10, 0x18,0x10, 0x08,0x08
};
static uint8_t map[WIDTH * HEIGHT];
static uint8_t attributes[WIDTH * HEIGHT];
static uint8_t loaded_art = ART_NONE, shown_art = ART_NONE, first_frame = 1;
static uint8_t change_scene, flip_pose, icon_mask, shown_shift;
static uint8_t staged_art = ART_NONE;
static uint8_t dawn_stage = 255, dawn_dust = 255;
static uint8_t portrait = ART_NONE, portrait_ticks, next_pose = ART_NONE;
#define TURN_AFTER 46
#define WAIT_AFTER 74

static uint8_t second_pose(uint8_t art) {
    uint8_t i;
    if (art >= ART_KIT_CLOSE && art <= ART_MIN_CLOSE)
        return art + ART_KIT_TURN - ART_KIT_CLOSE;
    for (i = 0; i != sizeof(waiting_base); ++i)
        if (art == waiting_base[i]) return ART_FIRST_WAIT + i;
    return ART_NONE;
}

/* One turn per uninterrupted shot. Text redraws and page breaks keep the pose. */
uint8_t portrait_turn_due(void) {
    if (next_pose == ART_NONE || world.calm || !portrait_ticks) return 0;
    return --portrait_ticks == 0;
}

static uint8_t tile_for(char c) {
    if (c >= 'a' && c <= 'z') c -= 'a' - 'A';
    if (c < ' ' || c > '_') c = '?';
    return FONT_BASE + (uint8_t)(c - ' ');
}

void render_init(void) {
    DISPLAY_OFF;
    HIDE_SPRITES;
    SPRITES_8x8;
    HIDE_WIN;
    SHOW_BKG;
    font_init();
    VBK_REG = VBK_BANK_1;
    set_sprite_data(ICON_BASE, sizeof(art_icon_palette), art_icon_tiles);
    /* The same icons are available in the signed rack page and the sprite page. */
    set_tile_data(ICON_BASE, ITEM_COUNT, art_icon_tiles, 0x90);
    set_sprite_data(FOCUS_TILE, 1, focus_tile);
    set_sprite_data(NEEDLE_TILE, 1, needle_tile);
    VBK_REG = VBK_BANK_0;
    set_sprite_palette(0, 7, art_icon_colors);
}

/* Signed and unsigned BG addressing each offer 128 private tiles per bank.
 * Common IDs 128..255 hold every text style, so flipping bit 4 cannot
 * disturb the HUD. Bank-one IDs below 64 are reserved for icons/sprites. */
static void load_tiles(const ArtScene *scene, uint8_t page) {
    uint8_t count = scene->tile_count;
    set_tile_data(0, count < 128 ? count : 128, scene->tiles, page);
    if (count > 128) {
        VBK_REG = VBK_BANK_1;
        set_tile_data(64, count - 128, scene->tiles + 2048, page);
        VBK_REG = VBK_BANK_0;
    }
}

/* Called from fixed ROM. The caller restores its source bank. */
static const ArtScene *select_art(uint8_t art) {
    uint8_t bank;
    const ArtScene *scene;
    SWITCH_ROM(ART_DIRECTORY_BANK);
    scene = art_entries[art].scene;
    bank = art_entries[art].bank;
    SWITCH_ROM(bank);
    return scene;
}

static void apply_art(uint8_t art) {
    uint8_t previous = CURRENT_BANK;
    const ArtScene *scene = select_art(art);
    if (change_scene && !flip_pose) {
        uint8_t light = 0;
        if (scene->light_variants && world.shift >= YEAR_FIRST_SHIFT)
            light = 1 + calendar_season(world.shift - YEAR_FIRST_SHIFT);
        else if (scene->light_variants == 5 && world.shift >= MATINEE_FIRST_SHIFT && world.shift <= MATINEE_LAST_SHIFT)
            light = 5;
        if (loaded_art != art) {
            load_tiles(scene, 0x90);
            loaded_art = art;
        }
        set_bkg_palette(0, 7, scene->palettes + (uint8_t)(light * 28));
        dawn_stage = dawn_dust = 255;
    }
    memcpy(map + WIDTH, scene->map, 220);
    memcpy(attributes + WIDTH, scene->attrs, 220);
    if (change_scene && !flip_pose) {
        staged_art = ART_NONE;
        if (!world.calm && next_pose != ART_NONE && art == portrait) {
            load_tiles(select_art(next_pose), 0x80);
            staged_art = next_pose;
        }
    }
    SWITCH_ROM(previous);
}

void screen_begin(uint8_t art) {
    if (art != portrait) {
        portrait = art;
        next_pose = second_pose(art);
        portrait_ticks = next_pose < ART_FIRST_WAIT ? TURN_AFTER : WAIT_AFTER;
    } else if (!portrait_ticks && next_pose != ART_NONE && !world.calm) {
        art = next_pose;
    }
    memset(map, FONT_BASE, sizeof(map));
    memset(attributes, UI, sizeof(attributes));
    icon_mask = 0;
    change_scene = first_frame || art != shown_art ||
        (art != ART_NONE && ((art != loaded_art && art != staged_art) || world.shift != shown_shift));
    flip_pose = change_scene && !first_frame && art != ART_NONE &&
        art == staged_art && shown_art == portrait && world.shift == shown_shift;
    if (change_scene && !flip_pose) {
        DISPLAY_OFF;
        LCDC_REG &= ~LCDCF_BG8000;
        if (art == ART_NONE) staged_art = ART_NONE;
    }
    shown_shift = world.shift;
    shown_art = art;
    if (art != ART_NONE && art < sizeof(art_entries) / sizeof(art_entries[0])) apply_art(art);
    else if (change_scene) set_bkg_palette(0, 7, art_icon_colors);
    if (world.item[ITEM_BELL].place == LOC_DESK && art >= ART_BENCH_BAND_BIRD && art <= ART_BENCH_DOOR_ARROW) {
        icon_mask |= 1;
        set_sprite_tile(0, ITEM_BELL);
        set_sprite_prop(0, art_icon_palette[ITEM_BELL] | S_BANK);
        move_sprite(0, 131, 85);
    }
}

void dawn_frame(uint16_t elapsed, uint8_t dust, uint8_t pink, uint8_t calm) {
    uint8_t stage = elapsed / 28;
    if (stage >= ART_DAWN_STEPS) stage = ART_DAWN_STEPS - 1;
    if (stage != dawn_stage) {
        set_bkg_palette(3, 1, art_dawn_blue[stage]);
        if (pink) set_bkg_palette(5, 1, art_dawn_pink[stage]);
        dawn_stage = stage;
    }
    if (pink) {
        if (calm) dust = 0;
        if (dust != dawn_dust) {
#if ART_DAWN_DUST_TILE >= 128
            VBK_REG = VBK_BANK_1;
            set_tile_data(ART_DAWN_DUST_TILE - 64, 1, art_dawn_dust[dust], 0x90);
            VBK_REG = VBK_BANK_0;
#else
            set_tile_data(ART_DAWN_DUST_TILE, 1, art_dawn_dust[dust], 0x90);
#endif
            dawn_dust = dust;
        }
    }
}

void dawn_reset(void) {
    if (dawn_stage != 255) loaded_art = ART_NONE;
    dawn_stage = dawn_dust = 255;
}

void focus_marker(uint8_t x, uint8_t y) {
    icon_mask |= 1 << FOCUS_SPRITE;
    set_sprite_tile(FOCUS_SPRITE, FOCUS_TILE);
    set_sprite_prop(FOCUS_SPRITE, 5 | S_BANK);
    move_sprite(FOCUS_SPRITE, x + 8, y + 16);
}

void radio_needle(uint8_t station) {
    if (!station) return;
    icon_mask |= 1 << FOCUS_SPRITE;
    set_sprite_tile(FOCUS_SPRITE, NEEDLE_TILE);
    set_sprite_prop(FOCUS_SPRITE, 4 | S_BANK);
    move_sprite(FOCUS_SPRITE, 79 + station * 13, 61);
}

void home_icon(uint8_t anchor, uint8_t item) {
    if (item >= sizeof(art_icon_palette)) return;
    icon_mask |= 1 << anchor;
    set_sprite_tile(anchor, ICON_BASE + item);
    set_sprite_prop(anchor, art_icon_palette[item] | S_BANK);
    move_sprite(anchor, art_icon_x[anchor] + 8, art_icon_y[anchor] + 16);
}

void item_icon(uint8_t x, uint8_t y, uint8_t item) {
    uint16_t offset = y * WIDTH + x;
    map[offset] = ICON_BASE + item;
    attributes[offset] = art_icon_palette[item] | BKGF_BANK1;
}

void screen_end(void) {
    uint8_t anchor;
    uint8_t *next = (LCDC_REG & 8) ? (uint8_t *)0x9800 : (uint8_t *)0x9c00;
    VBK_REG = VBK_ATTRIBUTES;
    set_tiles(0, 0, WIDTH, HEIGHT, next, attributes);
    VBK_REG = VBK_TILES;
    set_tiles(0, 0, WIDTH, HEIGHT, next, map);
    for (anchor = 0; anchor <= FOCUS_SPRITE; ++anchor) {
        if (!(icon_mask & (1 << anchor))) move_sprite(anchor, 0, 0);
    }
    if (!change_scene || flip_pose) vsync();
    /* Publish the hidden map and its staged image with one register write. */
    LCDC_REG ^= flip_pose ? 8 | LCDCF_BG8000 : 8;
    if (icon_mask) SHOW_SPRITES;
    else HIDE_SPRITES;
    if (change_scene && !flip_pose) DISPLAY_ON;
    first_frame = 0;
}

void marker(uint8_t x, uint8_t y, char glyph) {
    if (x >= WIDTH || y >= HEIGHT) return;
    map[y * WIDTH + x] = tile_for(glyph);
    attributes[y * WIDTH + x] = glyph >= 'a' && glyph <= 'z' ? UI | 8 : UI;
}

void focus_marker_tile(uint8_t x, uint8_t y, char glyph) {
    if (x >= WIDTH || y >= HEIGHT) return;
    map[y * WIDTH + x] = glyph >= 'a' && glyph <= 'z' ?
        FONT_FOCUS_LOWER + glyph - 'a' : FONT_FOCUS + tile_for(glyph) - FONT_BASE;
    attributes[y * WIDTH + x] = UI | 8;
}

void focus_band(uint8_t x, uint8_t y, uint8_t width) {
    for (; width && x < WIDTH; --width, ++x) focus_marker_tile(x, y, ' ');
}

void focus_label(uint8_t x, uint8_t y, const char *str) {
    for (; *str && x < WIDTH; ++str, ++x) focus_marker_tile(x, y, *str);
}

void focus_command(uint8_t y, const char *name) {
    focus_band(0, y, WIDTH);
    focus_marker_tile(0, y, 'A');
    focus_label(2, y, name);
}

void focus_choice(uint8_t x, uint8_t y, uint8_t width, const char *name) {
    focus_band(x, y, width);
    focus_marker_tile(x, y, '>');
    focus_label(x + 1, y, name);
}

void accent_marker(uint8_t x, uint8_t y, char glyph) {
    if (x >= WIDTH || y >= HEIGHT) return;
    map[y * WIDTH + x] = FONT_ACCENT + tile_for(glyph) - FONT_BASE;
    attributes[y * WIDTH + x] = UI;
}

void accent_label(uint8_t x, uint8_t y, const char *str) {
    for (; *str && x < WIDTH; ++str, ++x) accent_marker(x, y, *str);
}

void label(uint8_t x, uint8_t y, const char *str) {
    for (; *str && x < WIDTH; ++str, ++x) marker(x, y, *str);
}

void number(uint8_t x, uint8_t y, uint8_t value) {
    marker(x, y, '0' + value / 10 % 10);
    marker(x + 1, y, '0' + value % 10);
}

void rule(uint8_t y) {
    uint8_t x;
    for (x = 1; x < 19; ++x) accent_marker(x, y, '_');
}

const char *paragraph_reveal(uint8_t y, uint8_t rows, const char *str, uint8_t visible) {
    uint8_t col, length, last_space;
    const char *start = str;
    while (rows-- && *str) {
        while (*str == ' ') ++str;
        length = 0;
        last_space = 0;
        while (str[length] && str[length] != '\n' && length < 18) {
            if (str[length] == ' ') last_space = length;
            ++length;
        }
        if (length == 18 && str[length] && str[length] != ' ' &&
            str[length] != '\n' && last_space) length = last_space;
        for (col = 0; col < length && str + col - start < visible; ++col)
            marker(col + 1, y, str[col]);
        str += length;
        if (*str == '\n') ++str;
        ++y;
    }
    while (*str == ' ') ++str;
    return str;
}

const char *paragraph(uint8_t y, uint8_t rows, const char *str) {
    return paragraph_reveal(y, rows, str, 255);
}
