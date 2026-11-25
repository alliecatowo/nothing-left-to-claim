#ifndef NLTC_OPENING_SERVICE_H
#define NLTC_OPENING_SERVICE_H

#include "content.h"
#include "rack_ui.h"

enum { OPENING_TICKET, OPENING_RETURN, OPENING_BAGS, OPENING_COATS };
void opening_reply(Message *out, uint8_t line, uint8_t hook) BANKED;
void ella_coats_first(RackState *rack) BANKED;

#endif
