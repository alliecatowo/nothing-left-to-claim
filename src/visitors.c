#pragma bank 37
#include "visitors.h"
#include "audio.h"
#include "world.h"
#include "expressions.h"
#include "render.h"
#include "matinee.h"
#include <string.h>

typedef struct {
    const char *title, *labels[2], *replies[2];
    uint8_t speaker, flag;
} Decision;
static const Decision decisions[] = {
    {"Your own ticket", {"Write REN", "Just the number"},
     {"Three letters.\nHe has to ask you\nhow many Ns.", "He tears it clean.\nIt feels very thin\nfrom this side."}, SP_NONE, OWN_TAG},
    {"Two on one slip", {"Split the slip", "Keep one slip"},
     {"Give me the pen.\nI'll mark the one\nwith my loop.", "I'll wait for Min.\nWe can miss a bus\noccasionally."}, SP_SAL, TWO_SLIPS},
    {"First print", {"The whole street", "The kitchen sink"},
     {"My own window's\nin it. I had to\nstand in the rain.", "It's a good sink.\nRoom to wash a\nbaby in there."}, SP_TOURIST, STREET_PRINT},
    {"The next stop", {"Let Kit call it", "Call it together"},
     {"I practised it in\nthe bath. Got the\necho right.", "On three? Good.\nOne, two, old\nbaths!"}, SP_KIT, KIT_CALLS},
    {"Rehearsal window", {"Prop it open", "Draw the curtain"},
     {"There's a man out\nthere conducting\nwith his shopping.", "That's better.\nI can hear May\nbreathing in."}, SP_JUNE, OPEN_WINDOW},
    {"The chipped mug", {"Take it home", "Start a coin cup"},
     {"Keep a saucer\nunder it. You'll\nsee where it goes.", "Hear that?\nAlmost sounds\nlike a full till."}, SP_KIT, MUG_AT_HOME},
    {"One shop bell", {"Hang it at work", "Keep it with her"},
     {"First one in can\nring the place\nawake.", "I'll stick it on\nmy kitchen door.\nAnnoy the cat."}, SP_REGULAR, BELL_AT_DOOR},
    {"Who has the keys?", {"Give Ivo the desk", "Work beside Ivo"},
     {"Ivo takes your\npen. You go in\nwith your ticket.", "He pulls a second\nchair over. Both\nof you sit down."}, SP_NONE, IVO_ON_DESK},
    {"At the glass", {"Tap twice back", "Hold the door"},
     {"She takes hers\nwith milk now. You\nmake three, Ren.",
      "Ta. She used to\nhold this door for\nme, rain or shine."}, SP_MIRI, TAPPED_GLASS}
};

uint8_t visitors_title(uint8_t script, char *text) BANKED {
    if (script >= VIS_COUNT) return 0;
    strcpy(text, decisions[script - VIS_FIRST].title);
    return 1;
}
uint8_t visitors_option(uint8_t script, uint8_t index, CampaignOption *out) BANKED {
    const Decision *d;
    if (script >= VIS_COUNT || index > 1) return 0;
    d = &decisions[script - VIS_FIRST];
    strcpy(out->label, d->labels[index]);
    strcpy(out->text, d->replies[index]);
    out->speaker = d->speaker;
    out->action = CAM_ADVANCE;
    out->set_flags = out->block_flags = out->need_flags = 0;
    return 1;
}
uint8_t visitors_apply(uint8_t script, uint8_t choice) BANKED {
    if (script == VIS_MUG && !choice) {
        Object *mug = &world.item[ITEM_LEAKY_MUG];
        uint8_t slot = first_empty(LOC_CARRY, CARRY_SIZE);
        if (!slot || mug->place != LOC_RETURNED) return 0;
        mug->place = slot;
        mug->basis = BASIS_GIFT;
    }
    if (script == VIS_DEPOT) audio_effect(choice ? SFX_DOOR : SFX_GLASS_TAPS);
    if (!choice) {
        if (script == VIS_COAT) world.people_flags |= OWN_TAG;
        else world.year_flags |= decisions[script - VIS_FIRST].flag;
    }
    if (script == VIS_BELL && !choice && world.item[ITEM_BELL].place == LOC_RETURNED) {
        world.item[ITEM_BELL].place = LOC_DESK;
        world.item[ITEM_BELL].basis = BASIS_GIFT;
    }
    if (script == VIS_SLIPS && !choice && is_rack(world.item[ITEM_MIN_COAT].place))
        world.item[ITEM_MIN_COAT].ticket = 90;
    return 1;
}

/* Appended to the original Monday, so a pre-year save still resumes the same visitor. */
uint8_t visitors_beat(uint8_t index, Beat *out, char *text, uint8_t *script) BANKED {
    static const char *const words[] = {
        "My first cover.\nGive me your coat,\nRen. Try the rail.",
        "It's mine. The\nblue one with the\nold bus lining.",
        "What do you put\non your own tag?",
        "Your coat, Ren.\nShow me the slip\nlike anyone else."
    };
    if (index > 3) return 0;
    memset(out, 0, sizeof(*out));
    out->line.speaker = index == 1 ? SP_REN : SP_IVO;
    out->kind = index == 1 ? BEAT_INTAKE : index == 2 ? BEAT_CAMPAIGN_ASK : index == 3 ? BEAT_RETURN : BEAT_TALK;
    out->group = 80;
    out->items[0] = ITEM_REN_COAT;
    out->count = 1;
    *script = index == 2 ? VIS_COAT : CAM_NONE;
    strcpy(text, words[index]);
    out->line.text = text;
    return 1;
}

static const View objects[] = {
    {"REN'S COAT", "Cloth label", "The bus lining has\na stop on it that\nclosed years ago."},
    {"ENAMEL MUG", "Blue tick", "A blue tick under\nthe handle. You\ncan feel the burr."},
    {"CHIPPED MUG", "Hairline crack", "Water finds the\ncrack before your\nnail does."},
    {"VAL'S BOOTS", "Two soles", "The left heel has\nthree nails. The\nright one has two."},
    {"SAL'S COAT", "Hanging loop", "Doubled cord. The\nhook has worn one\nside smooth."},
    {"MIN'S COAT", "Darned cuff", "Pink stitches run\nthe other way on\nthe last inch."},
    {"RED SCORE", "Lift page four", "Three low notes in\nred. The fold cuts\nthe last in half."},
    {"PAGE FOUR", "Fold page back", "A rest in pencil.\nUnder it, in red,\nlet May breathe."},
    {"HEM GAUGE", "Turn the gauge", "Red thumb slide.\nFine blue chalk\nin its channel."},
    {"THE HEM NOTCH", "Turn face up", "A filed notch, one\nthumb wide. Short\nenough for a bike."},
    {"FARE ROLL", "Draw out a fare", "Blue fares wound\naround a cardboard\ncore. One left."},
    {"LAST TRANSFER", "Wind it back", "The last transfer\nhas a small moon\ncut out by hand."},
    {"TEST PRESSING", "Turn to side B", "Leon wrote A on\nthe white label.\nNo title yet."},
    {"SIDE B", "Turn to side A", "In the last groove\na little chair is\nscratched by hand."},
};
uint8_t visitors_view(uint8_t id, View *out, char *name, char *action, char *text) BANKED {
    const View *v;
    if (id >= sizeof(objects)/sizeof(objects[0])) return 0;
    v = &objects[id];
    strcpy(name, v->name); strcpy(action, v->action); strcpy(text, v->text);
    if (!id && (world.people_flags & OWN_TAG)) strcpy(text, "REN. The ink ran\ninto the weave.\nIt's there now.");
    out->name = name; out->action = action; out->text = text;
    return 1;
}

uint8_t visitor_portrait(uint8_t guest, const Beat *beat, uint8_t speaker) BANKED {
    uint8_t kind = beat ? beat->kind : BEAT_TALK, group = beat ? beat->group : 0;
    /* Counter overviews show the objects. The speaker supplies the reverse shot;
       authored gestures, shared exchanges and outings take priority in background(). */
    static const uint8_t speaking[SPEAKER_COUNT] = {
        [SP_ELLA] = ART_ELLA_CLOSE, [SP_ELECTRICIAN] = ART_ELECTRICIAN_CLOSE,
        [SP_TOURIST] = ART_TOURIST_CLOSE, [SP_FLOWER_BOY] = ART_FLOWER_BOY_CLOSE,
        [SP_CLEANER] = ART_CLEANER_CLOSE, [SP_REGULAR] = ART_REGULAR_CLOSE,
        [SP_MIRI] = ART_MIRI_CLOSE, [SP_LEON] = ART_LEON_CLOSE, [SP_KIT] = ART_KIT_CLOSE,
        [SP_VAL] = ART_VAL_CLOSE, [SP_IVO] = ART_IVO_CLOSE, [SP_JUNE] = ART_JUNE_CLOSE,
        [SP_SAL] = ART_SAL_CLOSE, [SP_MIN] = ART_MIN_CLOSE
    };
    if (speaker < SPEAKER_COUNT && speaking[speaker]) return speaking[speaker];
    if (guest == SP_IVO || (guest == SP_REN && world.shift >= FIRST_CHAPTER_SHIFTS))
        return kind == BEAT_RETURN ? ART_IVO_RETURN : ART_IVO;
    if (guest == SP_KIT) return (world.shift > YEAR_FIRST_SHIFT + 20 &&
        !(world.year_flags & MUG_AT_HOME)) ? ART_KIT_COINS : ART_KIT;
    if (guest == SP_VAL) return kind == BEAT_INTAKE ? ART_VAL : ART_VAL_CLOCK;
    if (guest == SP_JUNE) return world.shift >= YEAR_FIRST_SHIFT + 33 ? ART_JUNE_LAUGH : ART_JUNE;
    if (guest == SP_SAL || guest == SP_MIN) {
        if (world.shift == YEAR_FIRST_SHIFT + 2 && (kind == BEAT_INTAKE || kind == BEAT_CAMPAIGN_ASK))
            return ART_SAL_MIN;
        if (world.shift == YEAR_FIRST_SHIFT + 22 || world.shift == YEAR_FIRST_SHIFT + 30) return ART_SAL_MIN;
        return guest == SP_SAL ? ART_SAL_SOLO : ART_MIN_SOLO;
    }
    if (guest == SP_ELLA && kind == BEAT_INTAKE && beat->count > 1 && beat->items[0] == ITEM_BURGUNDY)
        return ART_ELLA_LOADED;
    if (guest == SP_ELLA && kind == BEAT_TALK && world.shift >= MATINEE_FIRST_SHIFT) return ART_ELLA_LIGHT;
    if (guest == SP_MIRI) return beat && kind == BEAT_INTAKE && group == 65 ? ART_MIRI_CUP : ART_MIRI;
    if (guest == SP_LEON) return beat && kind == BEAT_INTAKE && group == 64 ? ART_LEON_SIDE_B : ART_LEON;
    if (guest == SP_CLEANER && world.shift == MATINEE_LAST_SHIFT) return ART_CLEANER_GUEST;
    if (guest == SP_ELECTRICIAN && !world.shift && kind == BEAT_RETURN && group == 14) return ART_ELECTRIC_BEAT;
    if (guest == SP_TOURIST && kind == BEAT_ORNAMENT_CLAIM && is_rack(world.item[ITEM_ORNAMENT].place))
        return ART_TOURIST_CHIP;
    if (!guest || guest == SP_ATTENTION || guest == SP_STATIC || guest == SP_PROCEDURE || guest == SP_TENDERNESS) {
        uint8_t arrow = (world.matinee_flags & MAT_ARROW) != 0;
        if (world.shift >= MATINEE_LAST_SHIFT || (world.shift == MATINEE_LAST_SHIFT - 1 && world.beat > 5))
            return ART_BENCH_BAND_BIRD + ((world.matinee_flags & MAT_BENCH) ? 2 : 0) + arrow;
        if (world.shift > MATINEE_FIRST_SHIFT || (world.shift == MATINEE_FIRST_SHIFT && world.beat > 2))
            return ART_POSTER_BIRD + arrow;
    }
    return ART_NONE;
}
