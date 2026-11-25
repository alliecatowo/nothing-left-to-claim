"""Play Ren's five optional papers, both signs, and both endings on the cartridge."""

import argparse
from pathlib import Path
import shutil
import tempfile

from edge_cases import (
    COMPLETE, HOME, NESTED, PHOTO, V6_OPTIONS, V6_RECEIPTS, V6_TAIL, V8_RECEIPTS,
    newest_payload, payload, resume, seed_sram, slot_bytes,
)
from playthrough import Game, SHIFT_DATES


DAYS = (1, 18, 99, 204, 365)
TITLES = ("THE RENT STUB", "THE BRUSH ROLL", "THE BLANK BOARD",
          "SATURDAY MONEY", "THE OTHER SIDE")
CALLBACKS = (
    ("LAST WEEK'S SAYS", "IT CAME STRAIGHT", "YOUR THIN BLUE", "NELL MENDS WITH A", "HERSELF. YOUR RED"),
    ("LAST WEEK'S SAYS", "UP TWO. LEFT. NELL", "SHE LIKES THE BLUE", "THE SILVER NEEDLE.", "HERSELF. SAVED YOU"),
)
RESULTS = (
    ("YOU RING IT ONCE.", "ONE BLUE HAIRLINE.", "NELL MENDS. BOTH", "FERRY RED. THE MAN", "ROOM SIX HANGS UP."),
    ("REN SLIPS ONTO THE", "THE FAT BLUE CURVE", "A SILVER NEEDLE.", "TWO EGGS EACH. SHE", "SHE HANGS THE NEW"),
)

KETTLE = (
    ("TEA IN ONE HAND.", "TEA ON THE SAUCER.", "NELL MENDS DRIES", "THE PAINT TIN SITS", "YOU HEAR ROOM SIX"),
    ("YOU LIFT THE KEY.", "THERE'S A BLUE", "YOU TURN THE SIGN", "TWO CUPS TO RINSE.", "NELL HAS SUNDAY"),
)


def open_post(game, waiting=True):
    game.home_action("NOTES")
    game.expect("RIGHT  " + ("NEW POST" if waiting else "REN'S POST"), 3)
    game.press("right")
    game.expect("REN'S POST", 0)


def board_pixels(game):
    # Omit the prompt and title. Only the new paint on the board may change.
    return game.machine.screen.image.crop((0, 8, 160, 96)).tobytes()


def read_paper(game, i, route):
    game.expect(">" + TITLES[i], 3 + i * 2)
    game.press("a")
    game.expect(TITLES[i], 0)
    game.press("a")
    assert CALLBACKS[route][i] in " ".join(game.screen()[12:15])
    game.press("a")
    game.press("a")


def paint(game, route):
    game.expect("A " + ("DRAW THE NEEDLE" if route else "LETTER NELL"), 16)
    untouched = board_pixels(game)
    game.press("a")
    game.expect("A " + ("LOOP THE THREAD" if route else "LETTER MENDS"), 16)
    first_stroke = board_pixels(game)
    assert first_stroke != untouched
    game.capture("stall-first-stroke")
    return first_stroke


def finish(game, i, route):
    read_paper(game, i, route)
    game.expect("A CHOOSE", 17)
    if route:
        game.press("down")
    game.press("a")
    if i == 2:
        # Try a full first stroke then back out. No ink is committed until the
        # second stroke; leaving this screen is safe, even across cold boot.
        first_stroke = paint(game, route)
        game.press("b")
        game.expect("A CHOOSE", 17)
        game.press("b")
        game.expect("UNANSWERED", 4 + i * 2)
        game.resume_from_sram()
        open_post(game)
        read_paper(game, i, route)
        if route:
            game.press("down")
        game.press("a")
        assert paint(game, route) == first_stroke
        game.press("a")
        assert board_pixels(game) != first_stroke
    game.expect(RESULTS[route][i], 12)
    game.capture(f"day{DAYS[i]:03}-filed")
    game.press("a")
    game.expect("REN'S POST", 0)


def skip_dates(rom, base, day):
    # Keep the cartridge's committed state. Move only the service date so
    # this focused test can visit calendar boundaries without replaying shifts.
    new = bytearray(base)
    new[0] = SHIFT_DATES.index(day)
    seed_sram(rom, slot_bytes(new, 2, 8))


def kit_recognizes_sign(game, rom, after_painting, route):
    # Jump to the two conversation beats, retaining the sign the player made.
    for day, beat, expected in (
        (106, 2, ("THAT N ON NELL'S", "THAT SILVER NEEDLE")),
        (323, 1, ("I PASS NELL'S SIGN", "FROM THE TOP DECK")),
    ):
        data = bytearray(after_painting)
        data[:4] = bytes((SHIFT_DATES.index(day), beat, 0, 0))
        seed_sram(rom, slot_bytes(data, 3, 8))
        game.boot()
        resume(game)
        game.expect("KIT", 15)
        wide = board_pixels(game)
        game.press("a")
        game.expect(expected[route], 13)
        if day == 106:
            assert wide != board_pixels(game)
            assert len(game.machine.screen.image.crop((0, 8, 160, 96)).getcolors(256)) > 8
        game.capture(f"day{day}-kit-remembers")
        game.stop(False)


def dated_route(rom, frames, route):
    seed_sram(rom, slot_bytes(payload(phase=HOME), 1, 2))
    game = Game(rom, f"post-{route}", frames)
    game.settle_frames = 30
    resume(game)
    marks = 0
    for i, day in enumerate(DAYS):
        open_post(game)
        game.expect("UNANSWERED", 4 + i * 2)
        assert all(title not in "".join(game.screen()) for title in TITLES[i + 1:])
        if i == 0:
            # Leave a reply highlighted, then come back with no decision made.
            read_paper(game, i, route)
            game.press("down")
            game.press("b")
            game.expect("UNANSWERED", 4)
        finish(game, i, route)
        assert all("UNANSWERED" not in line for line in game.screen())
        version, data = newest_payload(game.flush_sram())
        marks |= (route + 1) << (i * 2)
        assert version == 8 and int.from_bytes(data[-3:-1], "little") == marks
        game.boot()
        resume(game)
        game.home_action("MAKE TEA")
        game.expect(KETTLE[route][i], 13)
        game.advance_text()
        open_post(game, waiting=False)
        read_paper(game, i, route)
        game.expect(RESULTS[route][i], 12)
        # A filed paper reopens at its chosen outcome and cannot be changed.
        game.expect("A BACK TO POST", 16)
        game.stop(False)
        if i == 2:
            kit_recognizes_sign(game, rom, data, route)
        if i + 1 < len(DAYS):
            next_day = DAYS[i + 1]
            previous = SHIFT_DATES[SHIFT_DATES.index(next_day) - 1]
            skip_dates(rom, data, previous)
            game.boot()
            resume(game)
            game.home_action("MAKE TEA")
            assert KETTLE[route][i] not in game.screen()[13]
            game.advance_text()
            open_post(game, waiting=False)
            assert TITLES[i + 1] not in "".join(game.screen())
            game.stop(False)
            skip_dates(rom, data, next_day)
            game.boot()
            resume(game)


def shipped_save(rom):
    # Exercise the actual distributed year save with its full journal, then
    # work the shift and open the three waiting papers through normal controls.
    old_save = Path(__file__).resolve().parents[1] / "preview-saves" / "day99.sav"
    version, before = newest_payload(old_save)
    assert version == 6 and before[0] == SHIFT_DATES.index(99)
    shutil.copyfile(old_save, rom.with_suffix(".gbc.ram"))
    game = Game(rom, "shipped-post", None)
    game.settle_frames = 36
    resume(game)
    for _ in range(70):
        rows = game.screen()
        if rows[17].strip().startswith("A USE"):
            break
        if "CHECK IN / NO." in rows[0]:
            game.operate_rack(99)
        elif "CLOSING SHEET" in rows[0]:
            game.read_closing_sheet(99)
        else:
            assert "SEL RACK" in rows[17] or rows[17].strip() in ("A CONTINUE", "A MORE") or "SHIFT" in rows[0]
            game.press("a")
    else:
        raise AssertionError("The saved Day 99 shift did not reach the flat")
    open_post(game)
    for i in range(3):
        finish(game, i, 0)
    version, after = newest_payload(game.flush_sram())
    assert version == 8 and int.from_bytes(after[-3:-1], "little") == 0x15
    old_count = before[V6_RECEIPTS]
    start, end = V6_RECEIPTS + 1, V6_RECEIPTS + 1 + 9 * old_count
    assert after[V8_RECEIPTS] == old_count + 1
    new_start = V8_RECEIPTS + 1
    assert after[new_start:new_start + old_count * 9] == before[start:end]


def late_v6(rom):
    # A player past the ending can still find and answer every missed paper.
    data = bytearray(V6_RECEIPTS + 1 + V6_TAIL)
    data[:8] = bytes((SHIFT_DATES.index(365), 0, COMPLETE, 4, 0, 0, 1, 1))
    data[8 + 9 * PHOTO] = NESTED
    data[V6_OPTIONS + 5] = 2
    seed_sram(rom, slot_bytes(data, 1, 6))
    game = Game(rom, "late-post", None)
    game.settle_frames = 30
    resume(game)
    game.expect(">STAY IN THE FLAT", 13)
    game.press("a")
    open_post(game)
    for i, title in enumerate(TITLES):
        game.expect(">" + title, 3 + i * 2)
        finish(game, i, 0)
    game.press("b")
    game.expect("FLAT / NOTES", 0)
    game.expect("RIGHT  REN'S POST", 3)
    version, data = newest_payload(game.flush_sram())
    assert version == 8 and int.from_bytes(data[-3:-1], "little") == 0x155
    # Reject a bad newest personal journal record in favor of the older one.
    bad_cases = ((1, 0x05), (365, 0x08), (365, 0x03), (365, 0x400))
    for day, marks in bad_cases:
        bad = bytearray(data)
        bad[0] = SHIFT_DATES.index(day)
        bad[-3:-1] = marks.to_bytes(2, "little")
        seed_sram(rom, slot_bytes(data, 4, 8), slot_bytes(bad, 5, 8))
        game.boot()
        resume(game)
        open_post(game, waiting=False)
        game.expect(">" + TITLES[-1], 11)
        game.stop(False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    parser.add_argument("--frames", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        rom = Path(temp) / "post.gbc"
        shutil.copyfile(args.rom, rom)
        for route in (0, 1):
            dated_route(rom, args.frames, route)
        late_v6(rom)
        shipped_save(rom)
    print("Ren's post: five dates, both paths, reversible strokes, filing, migrations and cold boots passed.")


if __name__ == "__main__":
    main()
