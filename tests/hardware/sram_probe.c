/* Standalone, destructive-when-armed test for a spare MBC5 SRAM cartridge. */
#include <gb/gb.h>
#include <gbdk/console.h>
#include <stdio.h>

#define SRAM_BYTES 8192

static volatile uint8_t *const bytes = (volatile uint8_t *)0xA000;

/* Distinguish addresses within each page and distinguish the pages, so
 * mirrored or ignored address lines cannot pass the whole-bank comparison.
 */
static uint8_t pattern(uint16_t offset) {
    return (uint8_t)(0xA7u + (uint8_t)offset * 37u + (uint8_t)(offset >> 8) * 53u);
}

static uint16_t compare(void) {
    uint16_t offset, mismatches = 0;
    ENABLE_RAM;
    SWITCH_RAM(0);
    for (offset = 0; offset < SRAM_BYTES; ++offset)
        if (bytes[offset] != pattern(offset)) ++mismatches;
    DISABLE_RAM;
    return mismatches;
}

static void write_pattern(void) {
    uint16_t offset;
    ENABLE_RAM;
    SWITCH_RAM(0);
    for (offset = 0; offset < SRAM_BYTES; ++offset) bytes[offset] = pattern(offset);
    DISABLE_RAM;
}

static void screen(uint16_t mismatches, uint8_t wrote, uint8_t armed) {
    cls();
    gotoxy(0, 0);
    printf("8K SRAM DIAGNOSTIC");
    gotoxy(0, 2);
    printf("MBC5 BATTERY BANK 0");
    gotoxy(0, 5);
    if (wrote) printf(mismatches ? "WRITE VERIFY FAIL" : "WRITE VERIFY PASS");
    else printf(mismatches ? "BOOT PATTERN DIFFERS" : "BOOT RETENTION PASS");
    gotoxy(0, 7);
    printf("MISMATCHES: %u", mismatches);

    if (armed) {
        gotoxy(0, 11);
        printf("WRITES ALL 8K BYTES");
        gotoxy(0, 13);
        printf("A WRITE   B CANCEL");
    } else if (wrote && !mismatches) {
        gotoxy(0, 11);
        printf("POWER OFF AND BOOT");
        gotoxy(0, 13);
        printf("CHECK BOOT RESULT");
    } else {
        gotoxy(0, 11);
        printf("BOOT IS READ ONLY");
        gotoxy(0, 13);
        printf("START ARMS WRITE");
    }
    gotoxy(0, 16);
    printf("SPARE CARTRIDGE ONLY");
}

void main(void) {
    uint16_t mismatches = compare();
    uint8_t wrote = 0, armed = 0, old = joypad(), keys, pressed;
    screen(mismatches, wrote, armed);
    while (1) {
        vsync();
        keys = joypad();
        pressed = keys & ~old;
        old = keys;
        if (armed && (pressed & J_A)) {
            write_pattern();
            mismatches = compare();
            wrote = 1;
            armed = 0;
        } else if (pressed & J_B) armed = 0;
        else if (pressed & J_START) armed = 1;
        else continue;
        screen(mismatches, wrote, armed);
    }
}
