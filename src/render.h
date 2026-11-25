#ifndef RENDER_H
#define RENDER_H

#include <stdint.h>

enum {
    ART_TITLE, ART_WORK, ART_HOME, ART_INSPECTION = 3,
    ART_WORK_8 = 23, ART_WORK_15, ART_HOME_PINK,
    ART_VISITOR = 26, ART_PUBLIC = 44, ART_EMPTY_POCKET, ART_LIGHTER_FLAME,
    ART_PLAIN_COAT, ART_BAG_OPEN = 51, ART_DOOR_CLOSED, ART_LIGHTS_OUT, ART_REPAIRED_JACKET,
    ART_HOME_DAWN, ART_UMBRELLA,
    ART_CAMPAIGN_OBJECTS = 61, ART_CAMPAIGN_WORK = 85, ART_CAMPAIGN_VISITOR = 88,
    ART_CAMPAIGN_CLOSING = 106,
    ART_ROOF = 112, ART_PIER, ART_MIRI, ART_LEON, ART_SUPPORT_OBJECTS,
    ART_RADIO = 126, ART_CLOSING_SHEET, ART_FLAT_NOTES, ART_NEW_BELONGINGS = 211,
    ART_YEAR_TICKET_HELD = 244, ART_YEAR_TICKET_POCKET, ART_YEAR_TICKET_GLASS, ART_NONE = 255
};

void render_init(void);
void screen_begin(uint8_t art);
uint8_t portrait_turn_due(void);
void screen_end(void);
void dawn_frame(uint16_t elapsed, uint8_t dust, uint8_t pink, uint8_t calm);
void dawn_reset(void);
void focus_marker(uint8_t x, uint8_t y);
void radio_needle(uint8_t station);
void home_icon(uint8_t anchor, uint8_t item);
void item_icon(uint8_t x, uint8_t y, uint8_t item);
void focus_marker_tile(uint8_t x, uint8_t y, char glyph);
void focus_label(uint8_t x, uint8_t y, const char *text);
void focus_band(uint8_t x, uint8_t y, uint8_t width);
void focus_command(uint8_t y, const char *name);
void focus_choice(uint8_t x, uint8_t y, uint8_t width, const char *name);
void accent_marker(uint8_t x, uint8_t y, char glyph);
void accent_label(uint8_t x, uint8_t y, const char *text);
void label(uint8_t x, uint8_t y, const char *text);
void number(uint8_t x, uint8_t y, uint8_t value);
void rule(uint8_t y);
void marker(uint8_t x, uint8_t y, char glyph);
const char *paragraph(uint8_t y, uint8_t rows, const char *text);
const char *paragraph_reveal(uint8_t y, uint8_t rows, const char *text, uint8_t visible);

#endif
