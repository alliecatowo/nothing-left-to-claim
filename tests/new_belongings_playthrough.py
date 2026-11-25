"""Handle four year belongings and resume older, in-flight coat-check claims."""

import argparse
from pathlib import Path
import shutil
import tempfile

from edge_cases import (
    NESTED, PHOTO, V6_OPTIONS, V6_RECEIPTS, V7_TAIL, V8_RECEIPTS, WORK,
    newest_payload, resume, seed_sram, slot_bytes,
)
from playthrough import Game, SHIFT_DATES


# Day, item index, ticket group (in rack order), face, reverse, lift prompt,
# hotspot on the reverse, and the observation the visitor remembers at pickup.
ITEMS = (
    (120, 40, ("RS",), "RED SCORE", "PAGE FOUR", "LIFT PAGE FOUR", "PENCILLED REST", "SEE MAY'S REST?"),
    (141, 41, ("BG", "HG"), "HEM GAUGE", "THE HEM NOTCH", "TURN THE GAUGE", "HEM NOTCH", "FEEL THAT NOTCH?"),
    (323, 42, ("TP", "FR"), "FARE ROLL", "LAST TRANSFER", "DRAW OUT A FARE", "TRANSFER MARK", "THEY WANT MY ROLL."),
    (358, 43, ("LP",), "TEST PRESSING", "SIDE B", "TURN TO SIDE B", "RUNOUT SCRATCH", "MY LITTLE CHAIR."),
)


def slip(day):
    return 81 + SHIFT_DATES[SHIFT_DATES.index(99):].index(day) % 9


def legacy(day, beat=0, holding=(), owner=17):
    """A valid version-7 save, with Ren's filed post, skill, and real v7 receipts."""
    count = len(holding)
    data = bytearray(V6_RECEIPTS + 1 + 9 * count + V7_TAIL)
    data[:8] = bytes((SHIFT_DATES.index(day), beat, WORK, 0, 0, 0, 1, 1))
    data[8 + 9 * PHOTO] = NESTED
    data[V6_OPTIONS + 2] = 1  # Hotspot labels on.
    data[V6_OPTIONS + 5] = 2  # Induction already finished.
    data[V6_RECEIPTS] = count
    data[-3:] = bytes((5, 0, 1))
    ticket = slip(day)
    for ref, item in enumerate(holding, 1):
        place = 8 + 9 * item
        row = V6_RECEIPTS + 1 + (ref - 1) * 9
        data[place:place + 9] = bytes((ref, ticket, day & 255, 0, 16 if day >= 256 else 0,
                                       0, owner, owner, ref))
        data[row:row + 9] = bytes((item, ticket, day & 255, owner, ref, 192 if day >= 256 else 0,
                                   day & 255, ticket, owner))
    return data


def until_rack(game, title):
    spoken = []
    for _ in range(18):
        rows = game.screen()
        if title in rows[0]:
            return spoken
        assert "SEL RACK" in rows[17] or rows[17].strip() in ("A CONTINUE", "A MORE"), rows
        if rows[17].strip() in ("A CONTINUE", "A MORE"):
            spoken.append(rows[13].strip())
        game.press("a")
    raise AssertionError(f"Never reached {title}")


def claim(game, items):
    cells, _ = game.rack()
    assert int(game.screen()[16][3]) == len(items)
    for code in items:
        game.rack_focus(cells.index(code))
        game.press("a")
    game.expect("A CONFIRM", 17)
    game.press("a")


def inspect_route(rom, frames, entry):
    day, item, items, face, back, action, mark, answer = entry
    seed_sram(rom, slot_bytes(legacy(day), 5, 7))
    game = Game(rom, f"day{day}-belonging", frames)
    game.settle_frames = 36
    resume(game)
    until_rack(game, "CHECK IN / NO.")
    Game.operate_rack(game, day)
    game.resume_from_sram()
    game.press("select")
    cells, _ = game.rack()
    hook = cells.index(items[-1])
    game.rack_focus(hook)
    # The signed background tile used for the hook must contain the same 8x8
    # drawing as its unsigned object tile. A text glyph can look non-blank too.
    vram = game.machine.memory
    base = 0x9C00 if vram[0xFF40] & 8 else 0x9800
    cell = base + (3 + hook // 4 * 3) * 32 + 4 + hook % 4 * 5
    tile = vram[0, cell]
    assert tile == item and vram[1, cell] & 8
    rack_pixels = 0x9000 + tile * 16
    object_pixels = 0x8000 + item * 16
    pixels = bytes(vram[1, rack_pixels:rack_pixels + 16])
    assert any(pixels) and pixels == bytes(vram[1, object_pixels:object_pixels + 16])
    game.press("select")
    game.expect(face, 0)
    game.expect("A " + action, 16)
    art_crop = (0, 8, 160, 96)
    front = game.machine.screen.image.crop(art_crop)
    assert len(front.getcolors(256)) > 5
    game.capture("front")
    game.press("a" if item % 2 == 0 else "right")
    game.expect(back, 0)
    game.expect(mark, 15)
    assert game.machine.screen.image.crop(art_crop).tobytes() != front.tobytes()
    game.capture("reverse")
    # Power down with the back open. The independent mark, old skill, old
    # letters, open receipt, and hook assignment must all survive the reboot.
    version, saved = newest_payload(game.flush_sram())
    assert version == 8 and saved[-3:] == bytes((5, 0, 1))
    start = 8 + item * 9
    assert 1 <= saved[start] <= 16 and saved[start + 5] == 1
    ref = saved[start + 8]
    row = V8_RECEIPTS + 1 + 9 * (ref - 1)
    assert saved[row] == item and saved[row + 7] == slip(day)
    game.boot()
    resume(game)
    assert answer in until_rack(game, "PICKUP / NO.")
    claim(game, items)
    _, saved = newest_payload(game.flush_sram())
    assert saved[start] == 32 and saved[row + 5] & 7 == 7
    assert saved[start + 5] == 1
    return saved


def repeat_score(rom, saved):
    # Jump from the spring score to June's first paid gig without changing
    # its original spring receipt or the observation the player made then.
    data = bytearray(saved)
    day = 330
    data[:4] = bytes((SHIFT_DATES.index(day), 0, WORK, 0))
    seed_sram(rom, slot_bytes(data, 6, 8))
    game = Game(rom, "autumn-score", None)
    game.settle_frames = 36
    resume(game)
    until_rack(game, "CHECK IN / NO.")
    Game.operate_rack(game, day)
    assert "WE ALL WAITED ON" in until_rack(game, "PICKUP / NO.")
    claim(game, ("GB", "RS"))
    _, after = newest_payload(game.flush_sram())
    assert after[V8_RECEIPTS] == data[V8_RECEIPTS] + 2
    assert after[V8_RECEIPTS + 1:V8_RECEIPTS + 10] == data[V8_RECEIPTS + 1:V8_RECEIPTS + 10]


def old_claim(rom, day, old_id, code, owner):
    # These players had already hung the v7 item or v7 single-item group.
    # The v8 counter must honor the receipt even on a second cold boot.
    seed_sram(rom, slot_bytes(legacy(day, 2, (old_id,), owner), 3, 7))
    game = Game(rom, "old-pickup", None)
    game.settle_frames = 36
    resume(game)
    game.toggle_music()
    version, pending = newest_payload(game.flush_sram())
    assert version == 8 and pending[8 + 9 * old_id] == 1
    game.boot()
    resume(game)
    until_rack(game, "PICKUP / NO.")
    claim(game, (code,))
    version, saved = newest_payload(game.flush_sram())
    assert version == 8 and saved[V8_RECEIPTS] == 1
    assert saved[8 + 9 * old_id] == 32
    assert saved[V8_RECEIPTS + 1] == old_id
    assert saved[V8_RECEIPTS + 6] & 7 == 7
    assert saved[-3:] == bytes((5, 0, 1))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    parser.add_argument("--frames", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as directory:
        rom = Path(directory) / "belongings.gbc"
        shutil.copyfile(args.rom, rom)
        for item in ITEMS:
            saved = inspect_route(rom, args.frames, item)
            if item[1] == 40:
                repeat_score(rom, saved)
        for day, old_id, code, owner in (
            (120, 23, "HB", 17), (141, 0, "BG", 1), (323, 29, "TP", 12), (358, 33, "TM", 13),
        ):
            old_claim(rom, day, old_id, code, owner)
    print("Four new belongings: eight visual states, remembered marks, repeat receipts and v7 in-flight claims passed.")


if __name__ == "__main__":
    main()
