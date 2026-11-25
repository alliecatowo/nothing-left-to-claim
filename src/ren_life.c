#pragma bank 42

#include "ren_life.h"
#include "audio.h"
#include "expressions.h"
#include "home_notes.h"
#include "render.h"
#include "world.h"
#include <string.h>

enum { RENT_STUB, BRUSH_ROLL, STALL_BOARD, PAY_PACKET, OTHER_SIDE, PAPER_COUNT };
enum { POST_INDEX, POST_READING, POST_CHOICE, POST_PAINTING, POST_FILED };
typedef struct {
    uint16_t day;
    const char *title;
    const char *opening;
    const char *question;
    const char *options[2];
    const char *filed[2];
} Paper;

static const Paper papers[] = {
    {1, "The rent stub", "ROOM SIX.\nOne week, paid.\nThe ink's damp.",
        "A strip of paper.",
        {"Label the bell", "Tie it to the key"},
        {"You ring it once.\nYour first caller\nis you.",
         "REN slips onto the\nring beside the\nkey to number six."}},
    {18, "The brush roll", "From your sister.\nA parcel in a torn\nsleeve pattern.",
        "Try the brush.",
        {"Pull a thin line", "Fill a broad curve"},
        {"One blue hairline.\nYou used to do it\non a moving deck.",
         "The fat blue curve\nof a ferry S. Your\nthumb is blue too."}},
    {99, "The blank board", "Nell rents a stall\nat the old baths.\nSame old treadle.",
        "Paint her sign.",
        {"Paint NELL MENDS", "Paint a needle"},
        {"NELL MENDS. Both\nLs lean a little.\nJust like hers.",
         "A silver needle.\nThe thread loops\nback on itself."}},
    {204, "Saturday money", "Nell sends a photo\nand a pay packet.\nYour name on both.",
        "Spend the pay.",
        {"Buy red paint", "Breakfast for two"},
        {"Ferry red. The man\nstill has your old\naccount.",
         "Two eggs each. She\npockets the toast\nfor the walk home."}},
    {365, "The other side", "Nell sends back\nthe sign. She has\na shop window now.",
        "Turn the board.",
        {"Paint ROOM SIX", "Paint shop hours"},
        {"ROOM SIX hangs up.\nThe bent nail fits\nthe old hole.",
         "She hangs the new\nhours on a hook.\nSundays, closed."}},
};

static uint8_t paper, page, choice, post_mode;

static uint8_t mark(uint16_t value, uint8_t i) {
    return (value >> (i * 2u)) & 3u;
}

uint8_t ren_post_brushstroke(void) BANKED {
    return mark(world.ren_life, BRUSH_ROLL);
}

uint8_t ren_post_stall_sign(void) BANKED {
    return mark(world.ren_life, STALL_BOARD);
}

uint8_t ren_life_valid(uint16_t value, uint8_t shift) BANKED {
    uint8_t i;
    if (shift >= SHIFT_COUNT) return 0;
    for (i = 0; i < PAPER_COUNT && value; ++i) {
        uint8_t answer = value & 3u;
        if (!answer || answer == 3 || dates[shift] < papers[i].day) return 0;
        value >>= 2;
    }
    return value == 0;
}

static uint8_t available(void) {
    uint8_t i;
    for (i = 0; i < PAPER_COUNT; ++i) {
        if (dates[world.shift] < papers[i].day) return i;
        if (!mark(world.ren_life, i)) return i + 1;
    }
    return PAPER_COUNT;
}

uint8_t ren_post_waiting(void) BANKED {
    uint8_t count = available();
    return count && !mark(world.ren_life, count - 1);
}

uint8_t ren_post_kettle(char *out) BANKED {
    static const char *const tea[PAPER_COUNT][2] = {
        {"Tea in one hand.\nYou go downstairs\nto see REN again.",
         "You lift the key.\nIts new paper tail\nskims the tea."},
        {"Tea on the saucer.\nYou fish a blue\nhair out of it.",
         "There's a blue\nthumbprint on the\nhandle of the cup."},
        {"NELL MENDS dries\non the chair. You\nsip standing up.",
         "You turn the sign\naway from the cup.\nThat loop is wet."},
        {"The paint tin sits\nby the kettle. Red\non both handles.",
         "Two cups to rinse.\nA curl of toast\ncrust in the sink."},
        {"You hear ROOM SIX\nknock once as you\nput the kettle on.",
         "Nell has Sunday\noff now. You find\nthe second saucer."},
    };
    uint8_t i;
    for (i = 0; i < PAPER_COUNT; ++i) {
        uint8_t answer = mark(world.ren_life, i);
        if (!answer) break;
        if (dates[world.shift] == papers[i].day) {
            strcpy(out, tea[i][answer - 1]);
            return 1;
        }
    }
    return 0;
}

void ren_post_open(void) BANKED {
    paper = available() - 1;
    post_mode = POST_INDEX;
}

/* Each new paper carries an earlier gesture forward. Rereads use the same reply. */
static const char *second_page(void) {
    switch (paper) {
        case RENT_STUB:
            return "Last week's says\nC/O NELL. Here the\nbell has no name.";
        case BRUSH_ROLL:
            return mark(world.ren_life, RENT_STUB) == 1 ?
                "It came straight\nto the bell marked\nREN. Nell's hand." :
                "UP TWO. LEFT. Nell\nhas drawn your\ndoor on the wrap.";
        case STALL_BOARD:
            return mark(world.ren_life, BRUSH_ROLL) == 1 ?
                "She wants a sign.\nYour thin blue\nline is dry now." :
                "She wants a sign.\nShe likes the blue\nS on your scrap.";
        case PAY_PACKET:
            return mark(world.ren_life, STALL_BOARD) == 1 ?
                "A boy waits under\nNELL MENDS with a\nzip in his fist." :
                "A boy points up at\nthe silver needle.\nHis coat gapes.";
        default:
            return mark(world.ren_life, PAY_PACKET) == 1 ?
                "She did the glass\nherself. Your red\ntin still sloshes." :
                "She did the glass\nherself. Saved you\nthe last of blue.";
    }
}

static const char *third_page(void) {
    switch (paper) {
        case RENT_STUB:
            return "You write REN on\nthe blank margin\nand tear it off.";
        case BRUSH_ROLL:
            return "She felt the brush\nunder your cot in\nher sewing room.";
        case STALL_BOARD:
            return "The ferry signs\nare screens now.\nNell sends wood.";
        case PAY_PACKET:
            return "First paint money\nsince they took\nthe boards down.";
        default:
            return "She kept the front\nthe way you left\nit. The back fits.";
    }
}

static uint8_t file_paper(void) {
    world.ren_life |= (uint16_t)(choice + 1u) << (paper * 2u);
    post_mode = POST_FILED;
    return NOTES_CHANGED;
}

uint8_t ren_post_input(uint8_t key) BANKED {
    if ((key & J_B) && post_mode == POST_PAINTING) {
        post_mode = POST_CHOICE;
    } else if ((key & J_B) || (post_mode == POST_INDEX && (key & J_LEFT))) {
        if (post_mode == POST_INDEX) return NOTES_EXIT;
        ren_post_open();
    } else if (post_mode == POST_INDEX) {
        if ((key & J_UP) && paper) --paper;
        else if ((key & J_DOWN) && paper + 1 < available()) ++paper;
        else if (key & J_A) {
            post_mode = POST_READING;
            page = 0;
        }
    } else if (post_mode == POST_READING && (key & J_A)) {
        if (page < 2) ++page;
        else {
            choice = 0;
            post_mode = mark(world.ren_life, paper) ? POST_FILED : POST_CHOICE;
        }
    } else if (post_mode == POST_CHOICE) {
        if (key & J_DOWN) choice = 1;
        else if (key & J_UP) choice = 0;
        else if (key & J_A) {
            if (paper == STALL_BOARD) {
                page = 0;
                post_mode = POST_PAINTING;
                return NOTES_STAY;
            }
            return file_paper();
        }
    } else if (post_mode == POST_PAINTING && (key & J_A)) {
        audio_effect(SFX_BRUSH);
        if (page) return file_paper();
        ++page;
    } else if (post_mode == POST_FILED && (key & J_A)) {
        ren_post_open();
    }
    return NOTES_STAY;
}

uint8_t ren_post_art(void) BANKED {
    if (post_mode == POST_INDEX) return ART_NONE;
    if (post_mode == POST_PAINTING && page)
        return choice ? ART_BARE_NEEDLE : ART_FIRST_WORD;
    if (paper == STALL_BOARD && post_mode == POST_FILED)
        return mark(world.ren_life, STALL_BOARD) == 1 ? ART_SIGN_WORDS : ART_SIGN_NEEDLE;
    if (paper == PAY_PACKET && post_mode == POST_READING && page == 1)
        return mark(world.ren_life, STALL_BOARD) == 1 ? ART_SIGN_WORDS : ART_SIGN_NEEDLE;
    if (paper == OTHER_SIDE && post_mode == POST_FILED)
        return mark(world.ren_life, OTHER_SIDE) == 1 ? ART_SIGN_ROOM : ART_SIGN_HOURS;
    return ART_RENT_STUB + paper;
}

void ren_post_draw(void) BANKED {
    uint8_t i;
    const Paper *p = &papers[paper];
    accent_label(1, 0, post_mode == POST_INDEX ? "REN'S POST" : p->title);
    if (post_mode == POST_INDEX) {
        uint8_t count = available();
        rule(1);
        for (i = 0; i < count; ++i) {
            uint8_t row = 3 + i * 2;
            if (i == paper) focus_choice(1, row, 18, papers[i].title);
            else label(2, row, papers[i].title);
            if (!mark(world.ren_life, i)) accent_label(2, row + 1, "Unanswered");
        }
        label(1, 17, "A OPEN     B NOTES");
    } else if (post_mode == POST_PAINTING) {
        if (!page) paragraph(12, 3, choice ?
            "One dab of silver.\nPull it down to\na fine point." :
            "Mark two chalk\nlines. Leave room\nfor the tall Ls.");
        else paragraph(12, 3, choice ?
            "There is just room\nfor a loop through\nthe eye." :
            "Both Ls lean left.\nA little room for\nmends underneath.");
        focus_command(16, choice ? (page ? "Loop the thread" : "Draw the needle") :
            (page ? "Letter mends" : "Letter NELL"));
        label(1, 17, "B CHANGE DESIGN");
    } else if (post_mode == POST_CHOICE) {
        accent_label(1, 12, p->question);
        for (i = 0; i < 2; ++i) {
            if (choice == i) focus_choice(0, 14 + i, 20, p->options[i]);
            else label(1, 14 + i, p->options[i]);
        }
        label(1, 17, "A CHOOSE    B POST");
    } else {
        const char *line;
        if (post_mode == POST_FILED) line = p->filed[mark(world.ren_life, paper) - 1];
        else if (!page) line = p->opening;
        else line = page == 1 ? second_page() : third_page();
        paragraph(12, 3, line);
        focus_command(16, post_mode == POST_FILED ? "Back to post" :
            page < 2 ? "Read on" : mark(world.ren_life, paper) ? "See what you did" : "Choose");
        label(1, 17, "B POST");
    }
}
