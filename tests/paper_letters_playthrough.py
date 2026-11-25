"""Handle the ferry stencil, transfer and set list through Ren's actual flat menu."""

import argparse
from pathlib import Path
import shutil
import tempfile

from edge_cases import (
    HOME, NESTED, PHOTO, V6_OPTIONS, V6_RECEIPTS, V7_TAIL,
    newest_payload, resume, seed_sram, slot_bytes,
)
from playthrough import Game, SHIFT_DATES


FERRY, TRANSFER, SET_LIST = "THE FERRY STENCIL", "KIT'S TRANSFER", "JUNE'S SET LIST"


def start(rom, frames, day, marks=0, people=0, year=0):
    # Version 7 has forty object records. The final eight story bytes persist
    # in later layouts too; decoding this old cartridge save is intentional.
    data = bytearray(V6_RECEIPTS + 1 + V7_TAIL)
    data[:8] = bytes((SHIFT_DATES.index(day), 0, HOME, 0, 0, 0, 1, 1))
    data[8 + 9 * PHOTO] = NESTED
    data[V6_OPTIONS + 5] = 2
    data[-5:-3] = bytes((people, year))
    data[-3:-1] = marks.to_bytes(2, 'little')
    seed_sram(rom, slot_bytes(data, 1, 7))
    game = Game(rom, f"paper-{day}-{marks}-{people}-{year}", frames)
    game.settle_frames = 30
    resume(game)
    game.home_action("NOTES")
    return game


def paper(game, title):
    for _ in range(18):
        if any((">" + title) in row for row in game.screen()[6:15]):
            break
        game.press("down")
    else:
        raise AssertionError(f"Missing paper {title}")
    game.press("a")
    game.expect(title, 0)
    game.expect("A TRY", 17)
    frame = game.machine.screen.image.crop((0, 8, 160, 96))
    assert len(frame.getcolors(256)) > 8, f"{title} has no cartridge illustration"
    game.press("down")
    after = game.machine.screen.image.crop((0, 8, 160, 96))
    assert after.tobytes() != frame.tobytes(), f"{title} did not move its hotspot"
    game.press("up")
    game.capture(title.lower().replace(" ", "-").replace("'", ""))


def picture(game):
    return game.machine.screen.image.crop((0, 8, 160, 96)).tobytes()


def inspect(game, verb, first_line, second=False):
    if second:
        game.press("down")
    game.expect(">" + verb, 15 if second else 14)
    original = picture(game)
    game.press("a")
    game.expect(first_line, 12)
    game.expect("A LOOK AGAIN", 16)
    if verb in ("FIT YOUR THUMB", "COUNT THE HOLES"):
        detail = picture(game)
        assert detail != original, f"{verb} did not reveal the detail illustration"
        game.machine.tick(80, True, False)
        assert picture(game) == detail, f"{verb} detail changed while the player held it"
        game.capture(verb.lower().replace(" ", "-"))
    game.press("a")
    game.expect(">" + verb, 15 if second else 14)
    assert picture(game) == original, f"{verb} failed to restore the overview"


def wet_ink(rom, frames, route):
    game = start(rom, frames, 18, marks=1)
    assert FERRY not in " ".join(game.flat_notes())
    game.press("right")
    game.expect(">THE BRUSH ROLL", 5)
    for _ in range(4):
        game.press("a")
    game.expect("A CHOOSE", 17)
    if route:
        game.press("down")
    game.press("a")
    game.expect("A BACK TO POST", 16)
    game.press("a")
    game.press("b")
    # The freshly filed paper is already on top before leaving the room.
    game.expect(">" + FERRY, 6)
    paper(game, FERRY)
    inspect(game, "FIT YOUR THUMB", "TWO THIN BRIDGES")
    inspect(game, "RUB THE RED EDGE", "A THUMBPRINT." if route else "A RED HAIR COMES", True)
    game.press("b")
    game.expect(">" + FERRY, 6)
    expected = 1 | (route + 1) << 2
    _, stored = newest_payload(game.flush_sram())
    assert int.from_bytes(stored[-3:-1], "little") == expected
    game.boot()
    resume(game)
    game.home_action("NOTES")
    paper(game, FERRY)
    inspect(game, "RUB THE RED EDGE", "A THUMBPRINT." if route else "A RED HAIR COMES", True)
    game.stop(False)


def pencil_and_punch(rom, frames, attended):
    # Seen flags are set for either answer to an invitation. Later choices
    # affect the same physical marks whenever a player comes back to them.
    people = 8 | 32 | (16 | 64 if attended else 0)
    year = (4 | 8) if attended else 0
    marks = 0x29 if attended else 0x15
    game = start(rom, frames, 330, marks, people, year)
    game.expect(">" + SET_LIST, 6)
    paper(game, SET_LIST)
    inspect(game, "TOUCH THE TREAD", "ONE TREAD MISSING." if attended else "THREE RIDGES. YOU")
    game.press("down")
    overview = picture(game)
    game.press("a")
    game.expect("A TAP ONE", 16)
    counting = picture(game)
    assert counting != overview, "Counting in May did not move the pencil to the case"
    game.press("a")
    game.expect("A TAP TWO", 16)
    game.press("b")
    game.expect(">COUNT MAY IN", 15)
    assert picture(game) == overview
    game.press("a")
    for prompt in ("ONE", "TWO", "THREE"):
        game.expect("A TAP " + prompt, 16)
        assert picture(game) == counting, "Case picture changed on a tap"
        game.press("a")
    game.expect("OUT IN THE STREET" if attended else "AFTER THREE, MAY", 12)
    game.capture("the-fourth-beat")
    game.press("b")
    game.press("b")
    paper(game, TRANSFER)
    inspect(game, "COUNT THE HOLES", "TWO HOLES TOUCH." if attended else "ON THE SILL, ONE")
    inspect(game, "FOLLOW THE FOX", "OLD BATHS BY ITS" if attended else "ITS TAIL RUNS OFF", True)
    game.press("b")
    paper(game, FERRY)
    inspect(game, "FIT YOUR THUMB", "YOU PAINTED NELL'S" if attended else "NELL'S NEW BOARD")
    _, stored = newest_payload(game.flush_sram())
    assert int.from_bytes(stored[-3:-1], "little") == marks
    assert tuple(stored[-5:-3]) == (people, year)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    parser.add_argument("--frames", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        rom = Path(temp) / "papers.gbc"
        shutil.copyfile(args.rom, rom)
        for route in (0, 1):
            wet_ink(rom, args.frames, route)
            pencil_and_punch(rom, args.frames, route)
    print("Flat papers: all three artworks, six hotspots, three taps, both invitation answers and cold rereads passed.")


if __name__ == "__main__":
    main()
