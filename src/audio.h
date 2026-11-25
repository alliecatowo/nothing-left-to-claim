#ifndef NLTC_AUDIO_H
#define NLTC_AUDIO_H

#include <stdint.h>

enum AudioScene {
    AUDIO_TITLE,
    AUDIO_CLUB,
    AUDIO_CLOSING,
    AUDIO_VENT,
    AUDIO_HOME,
    AUDIO_RADIO,
    AUDIO_LATE_CLUB,
    AUDIO_LATE_RADIO,
    AUDIO_LATE_CLOSING,
    AUDIO_LATE_VENT,
    AUDIO_ROOF,
    AUDIO_PIER,
    AUDIO_FORECAST,
    AUDIO_INTERFERENCE, AUDIO_TAPE,
    AUDIO_LOW_WATER_REDUCED,
    AUDIO_MATINEE, AUDIO_MATINEE_CODA,
    AUDIO_YEAR_WORK, AUDIO_YEAR_CLOSE, AUDIO_YEAR_VENT, AUDIO_YEAR_END,
    AUDIO_YEAR_RADIO, AUDIO_YEAR_FORECAST,
    AUDIO_TICKET_POCKET, AUDIO_TICKET_GLASS
};

enum SoundEffect {
    SFX_DOOR,
    SFX_TICKET,
    SFX_CLOTH,
    SFX_ZIPPER,
    SFX_LIGHTER,
    SFX_PAPER,
    SFX_KETTLE,
    SFX_SWITCH,
    SFX_HOOK,
    SFX_BELL,
    SFX_BRUSH,
    SFX_PENCIL,
    SFX_GLASS_TAPS, SFX_TICKET_IN_WOOL, SFX_TICKET_ON_GLASS
};

void audio_init(void) __banked;
/* Call once per video frame, from the main loop. */
void audio_tick(void) __banked;
void audio_scene(uint8_t cue) __banked;
void audio_work_scene(uint8_t shift, uint8_t cue) __banked;
void audio_home_station(uint8_t shift, uint8_t cue) __banked;
void audio_pressure(uint8_t crowded) __banked;
void audio_matinee_call(uint8_t encoded_call) __banked;
void audio_matinee_perspective(uint8_t floor) __banked;
void audio_effect(uint8_t effect) __banked;
void audio_settings(uint8_t music, uint8_t effects) __banked;



#endif
