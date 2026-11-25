#pragma bank 18

#include "opening_service.h"
#include <string.h>

void opening_reply(Message *out, uint8_t line, uint8_t hook) BANKED {
    static const char *const lines[] = {
        "A1 for the coat.\nHere's your half\nof ticket eleven.",
        "Oh, the inside's\nstill dry. Thanks\nfor hanging it up.",
        "Thanks. The blue\nhandle was on my\nlittle finger.",
        "Here. Oops, that's\nmy sleeve. Let me\nget my elbow out."
    };
    static char page[60];
    strcpy(page, lines[line]);
    if (line == OPENING_TICKET) {
        page[0] = 'A' + (hook >> 2);
        page[1] = '1' + (hook & 3);
    }
    out->speaker = line == OPENING_TICKET ? SP_REN : line == OPENING_RETURN ? SP_FLOWER_BOY : SP_ELLA;
    out->text = page;
}

void ella_coats_first(RackState *rack) BANKED {
    uint8_t i;
    if (rack->total != 4) return;
    for (i = 0; i < 2; ++i) {
        uint8_t bag = rack->expected[i];
        rack->expected[i] = rack->expected[i + 2];
        rack->expected[i + 2] = bag;
    }
    rack->second_in_pair = 1;
}
