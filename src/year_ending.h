#ifndef NLTC_YEAR_ENDING_H
#define NLTC_YEAR_ENDING_H

#include <gb/gb.h>

enum { TICKET_STAY, TICKET_COMMITTED, TICKET_FINISHED };
/* The two low bits of Ren's coat state store where the slip was put.
   The rest index the remembered evening in year_ending.c. */
enum { TICKET_LINING = 1, TICKET_GLASS = 2, TICKET_PLACE_MASK = 3, TICKET_MEMORIES = 16 };

void year_ticket_open(uint8_t resume) BANKED;
uint8_t year_ticket_input(uint8_t key) BANKED;
uint8_t year_ticket_art(void) BANKED;
uint8_t year_ticket_saved_art(void) BANKED;
uint8_t year_ticket_filed(void) BANKED;
void year_ticket_draw(void) BANKED;

#endif
