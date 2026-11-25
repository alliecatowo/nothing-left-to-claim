#pragma bank 39

#include "home_radio.h"
#include "audio.h"
#include "campaign.h"
#include <string.h>

static const Message forecast = {
    SP_NONE, "East wind at five.\nPlease check your\nferry lamps."
};
static const Message late_forecast = {
    SP_NONE, "Low tide at 05:40.\nThe pier gate will\nstay unlatched."
};
static const Message cassette = {
    SP_NONE, "Side B. A chair\nmoves, then three\npiano notes."
};
static const Message interference = {
    SP_NONE, "A voice breaks up.\nRain, or someone\nfolding a paper."
};

/* Both voices stay recognizably local as the town's year goes on. */
static const Message year_service[5] = {
    {SP_NONE, "June at the piano.\nIf you clap, wait\nfor the boats."},
    {SP_NONE, "Last bus via the\nold baths. Wave\nit down."},
    {SP_NONE, "Library open late.\nThe dog in chapter\nten is still lost."},
    {SP_NONE, "The Late Fees live\nfrom Vesper. We'll\nleave the mic on."},
    {SP_NONE, "A year of Fridays.\nSomeone's put the\nkettle back on."}
};
static const Message year_forecast[5] = {
    {SP_NONE, "Low tide at 05:40.\nWet paint on the\nhandrail at Two."},
    {SP_NONE, "Fog before six.\nListen for two\ntugs in the basin."},
    {SP_NONE, "Frost by morning.\nLift the wipers.\nThe hill's open."},
    {SP_NONE, "Ice on the rail.\nUse the steps by\nthe old works."},
    {SP_NONE, "The tide is still.\nDaybreak in seven\nminutes."}
};

void home_audio(void) BANKED {
    static const uint8_t scenes[RADIO_COUNT] = {
        AUDIO_HOME, AUDIO_RADIO, AUDIO_FORECAST, AUDIO_INTERFERENCE, AUDIO_TAPE
    };
    audio_home_station(world.shift, scenes[world.radio_station]);
}

uint8_t home_radio_tune(uint8_t station) BANKED {
    if (world.radio_station == station) return 0;
    world.radio_station = station;
    if (station == RADIO_TAPE) world.item[ITEM_TAPE].state |= TAPE_PLAYED;
    home_audio();
    return 1;
}

static const Message *broadcast(void) {
    if (world.shift >= YEAR_FIRST_SHIFT &&
        (world.radio_station == RADIO_SERVICE || world.radio_station == RADIO_FORECAST)) {
        uint8_t report = world.shift == SHIFT_COUNT - 1 ? 4 : calendar_season(world.shift - YEAR_FIRST_SHIFT);
        return world.radio_station == RADIO_FORECAST ? &year_forecast[report] : &year_service[report];
    }
    switch (world.radio_station) {
        case RADIO_SERVICE: return &msg_home_radio;
        case RADIO_FORECAST: return world.shift >= FIRST_CHAPTER_SHIFTS ? &late_forecast : &forecast;
        case RADIO_INTERFERENCE: return &interference;
        case RADIO_TAPE: return &cassette;
        default: return &msg_home_radio_off;
    }
}

const Message *home_radio_broadcast(void) BANKED {
    static Message reply;
    static char page[CAMPAIGN_PAGE_CAP];
    const Message *line = broadcast();
    strcpy(page, line->text);
    reply.speaker = line->speaker;
    reply.text = page;
    return &reply;
}
