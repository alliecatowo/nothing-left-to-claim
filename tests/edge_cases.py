"""Exercise capacity, migration, dawn, and inspection assistance on the native ROM."""

import argparse
import hashlib
from pathlib import Path
import shutil
import tempfile

from playthrough import Game, SAVE_MAGIC, SAVE_OFFSETS, SHIFT_DATES


V2_ITEMS = 17
V4_ITEMS = 34
V4_OPTIONS = 8 + 9 * V4_ITEMS
V6_OPTIONS = 8 + 9 * 40
V6_RECEIPTS = V6_OPTIONS + 9
V6_TAIL = 5
V7_TAIL = 8
V8_OPTIONS = 8 + 9 * 44
V8_RECEIPTS = V8_OPTIONS + 9
PHOTO = 4
ORNAMENT = 7
LONG_COAT = 20
RAINCOAT = 10
WORK, CLOSE, HOME, COMPLETE = 0, 1, 2, 4
NESTED, RETURNED, CRATE = 31, 32, 34
V2_OPTIONS = 8 + 8 * V2_ITEMS


def payload(shift=0, beat=0, phase=WORK, version=2):
    length = 8 + 8 * 29 + 9 if version == 3 else V2_OPTIONS + 8
    data = bytearray(length)
    data[:8] = bytes((shift, beat, phase, 0, 0, 0, 1, 1))
    data[8 + 8 * PHOTO] = NESTED
    return data


def object_record(data, item, place, ticket=13, date=1, due=0, basis=0):
    start = 8 + 8 * item
    data[start:start + 8] = bytes((place, ticket, date, due, basis, 0, 6, 6))


def slot_bytes(data, serial, version):
    crc = 0xFFFF ^ serial
    if version != 1:
        crc ^= version * 257
    for byte in data:
        crc ^= byte << 8
        for _ in range(8):
            crc = ((crc << 1) ^ (0x1021 if crc & 0x8000 else 0)) & 0xFFFF
    header = bytes((SAVE_MAGIC, version, len(data) & 255, serial, crc & 255, crc >> 8))
    if version >= 4:
        header += bytes((len(data) >> 8,))
    return header + data


def seed_sram(path, *slots):
    battery = bytearray(8192)
    for offset, slot in zip(SAVE_OFFSETS, slots):
        battery[offset:offset + len(slot)] = slot
    path.with_suffix(".gbc.ram").write_bytes(battery)


def newest_payload(path):
    data = path.read_bytes()
    a, b = (data[offset:offset + 0xC00] for offset in SAVE_OFFSETS)
    if b[0] == SAVE_MAGIC and (a[0] != SAVE_MAGIC or 0 < (b[3] - a[3]) % 256 < 128):
        a = b
    assert a[0] == SAVE_MAGIC
    if a[1] >= 4:
        length = a[2] | a[6] << 8
        return a[1], a[7:7 + length]
    return a[1], a[6:6 + a[2]]


def resume(game):
    game.expect(">RETURN TO WORK", 15)
    game.press("a")


def keep_existing_shift(game):
    for dismiss in ("b", "a"):
        game.expect(">RETURN TO WORK", 15)
        game.press("up")
        game.press("a")
        game.expect(">KEEP MY SAVE", 13)
        game.press(dismiss)
    resume(game)
    game.expect("D 08", 0)


def screen_hash(game):
    return hashlib.sha256(game.machine.screen.ndarray.tobytes()).digest()


def full_rack(game):
    resume(game)
    game.press("b")
    game.press("select")
    game.expect("RACK TICKETS", 0)
    active = set()
    for _ in range(3):
        active.update(row[2:5] for row in game.screen()[5:16:2] if row.strip())
        game.press("right")
    assert active == {f"{number:03}" for number in range(1, 17)}
    game.press("b")
    game.press("select")
    game.expect("16/16", 0)
    game.capture("occupied")
    frame = game.machine.screen.image
    for hook in range(16):
        x, y = (hook % 4 * 5 + 4) * 8, (hook // 4 * 3 + 3) * 8
        assert len(frame.crop((x, y, x + 8, y + 8)).getcolors()) > 1, f"Missing icon on hook {hook + 1}"
    before, _ = game.rack()
    assert len(set(before)) == 16
    game.press("a")
    game.expect(">A1=", 2)
    game.expect("NO EMPTY HOOKS", 1)
    game.expect("MOVING FROM A1", 15)
    game.expect("A/B CANCEL", 17)
    game.press("right")
    game.expect("A1=", 2)
    game.expect("B CANCEL", 17)
    game.press("a")
    game.expect("HOOK OCCUPIED", 16)
    assert "A FIND" not in game.screen()[17]
    assert game.rack()[0] == before
    game.press("b")
    game.press("b")
    game.press("a")
    game.press("a")
    game.expect("THERE IS NO ROOM", 13)
    game.capture("decline")
    game.press("a")
    game.press("select")
    game.expect("16/16", 0)
    assert game.rack()[0] == before


def closing_reconciliation(game):
    resume(game)
    game.expect("A COUNT THE TICKETS", 14)
    game.press("a")
    game.expect("CLOSING SHEET", 0)
    game.expect("A SIGN OFF", 16)
    for row, count in ((6, 3), (7, 1), (10, 1), (11, 1), (12, 1), (13, 2), (14, 1)):
        assert game.screen()[row][17:19] == f"{count:02}"
    game.expect("03/16", 9)
    game.capture("counts")
    game.press("select")
    game.expect("RACK TICKETS", 0)
    assert {row[13:15] for row in game.screen()[5:16:2] if row.strip()} == {"BG", "BL", "14"}
    game.press("a")
    game.expect("TICKET DETAIL", 0)
    game.press("b")
    game.press("b")
    game.expect("CLOSING SHEET", 0)
    game.press("b")
    game.expect("A COUNT THE TICKETS", 14)
    game.press("a")
    game.resume_from_sram()
    game.expect("A COUNT THE TICKETS", 14)
    game.press("a")
    game.press("a")
    game.expect("A LINE THE TRAY", 14)
    game.resume_from_sram()
    game.expect("A LINE THE TRAY", 14)
    game.press("a")
    game.advance_text()
    game.press("a")
    game.advance_text()
    game.expect("A SEND CRATE, LIGHTS", 14)
    game.expect("CRATE LEAVES NOW", 16)
    game.capture("dispatch-action")
    game.press("a")
    game.resume_from_sram()
    game.expect("A GO HOME", 14)
    game.press("b")
    game.expect("TICKET HISTORY", 0)
    for _ in range(6):
        active = next(row for row in game.screen()[5:16:2] if row.startswith(">"))
        if active[13:15] == "PK":
            break
        game.press("down")
    else:
        raise AssertionError("No receipt for the dispatched ornament")
    game.press("a")
    game.expect("PINK ORNAMENT", 3)
    game.expect("DONATED", 13)
    game.expect("22", 13)


def radio_checkpoint(game):
    resume(game)
    game.home_action("RADIO")
    game.expect(">NIGHT SERVICE", 14)
    game.capture("legacy-on-tuner")
    before = game.machine.screen.ndarray[45:53, 78:124].tobytes()
    game.press("down")
    game.expect(">HARBOR FORECAST", 15)
    assert game.machine.screen.ndarray[45:53, 78:124].tobytes() != before
    game.press("b")
    game.expect("NIGHT SERVICE", 16)
    game.tune_radio("HARBOR FORECAST")
    game.expect("EAST WIND AT FIVE.", 13)
    game.resume_from_sram()
    game.home_action("RADIO")
    game.expect(">HARBOR FORECAST", 15)
    game.capture("restored-station")
    game.choose("OFF")
    game.advance_text()
    game.resume_from_sram(interrupt_latest=True)
    game.home_action("RADIO")
    game.expect(">HARBOR FORECAST", 15)
    game.choose("OFF")
    game.resume_from_sram()
    game.home_action("RADIO")
    game.expect(">OFF", 13)


def skipped_blue_intake(game):
    resume(game)
    game.expect("D 08", 0)
    game.expect("SEL RACK", 17)
    game.press("a")
    game.expect("JUST THIS ONE.", 13)
    game.press("a")
    game.expect("HANDS FREE TODAY.", 13)
    game.advance_text()
    game.expect("SEL RACK", 17)


def onboarding(game):
    game.press("start")
    game.press("up")
    game.expect(">HOW TO PLAY", 11)
    game.press("a")
    game.expect("HOW TO PLAY", 0)
    game.press("b")
    game.expect("OPTIONS", 1)
    game.press("b")

    game.press("a")
    game.expect("REN'S FIRST SHIFT", 12)
    game.expect("A GO DOWNSTAIRS", 16)
    game.capture("intro")
    game.press("start")
    game.expect("CHECK IN", 3)
    game.expect(">A1", 7)
    game.expect("--", 8)
    game.expect("AFTER THE LAST PICK", 11)
    game.expect("A AGAIN CONFIRMS.", 12)
    game.expect("D-PAD MOVES FOCUS.", 14)
    game.capture("help")
    game.press("a")
    game.expect("RETURN", 3)
    game.expect(">A1*", 7)
    game.expect("11", 9)
    game.expect("12", 9)
    game.expect("AT THE COUNTER,", 13)
    game.expect("B OPENS WORK LOG.", 14)
    game.press("a")
    game.expect("GO HOME", 3)
    game.expect("START > BAG", 8)
    game.expect("PACK WHAT YOU OWE.", 11)
    game.expect("WORK AND HOME SAVE.", 14)
    game.expect("A DONE", 17)
    game.press("a")
    game.expect("REN'S FIRST SHIFT", 12)
    game.resume_from_sram()
    game.expect("REN'S FIRST SHIFT", 12)
    game.press("a")
    game.expect("THE COAT CHECK", 12)
    game.expect("ONE SLIP PER GROUP.", 15)
    game.expect("A OPEN THE COUNTER", 16)
    game.capture("inside")
    game.resume_from_sram()
    game.expect("THE COAT CHECK", 12)
    game.press("start")
    game.expect("HOW TO PLAY", 0)
    game.press("b")
    game.expect("THE COAT CHECK", 12)
    game.press("b")
    game.expect("SEL RACK", 17)
    game.resume_from_sram()
    game.expect("D 01", 0)
    game.expect("A HEAR THEM OUT", 14)

    game.press("a")
    game.advance_text()
    game.expect("A CHECK IN ITEMS", 14)
    game.capture("next-action")
    game.press("a")
    game.advance_text()
    game.expect("PICK AN EMPTY HOOK", 1)
    game.expect(">A1", 2)
    game.capture("first-intake")
    game.press("select")
    game.expect("RAIN BEADS ON THE", 12)
    game.capture("first-raincoat")
    game.press("b")
    game.press("right")
    game.expect(">A2", 2)
    game.machine.button_press("a")
    game.machine.tick(90, True, False)
    game.expect("TEAR OFF THEIR SLIP", 1)
    game.expect("RC", 3)
    game.expect("PENDING CHECK IN", 15)
    game.expect("1/1 SELECTED", 16)
    game.machine.button_release("a")
    game.machine.tick(4, True, False)
    game.capture("intake-confirm")
    game.press("start")
    game.press("up")
    game.expect(">REN'S WORKBOOK", 14)
    game.press("up")
    game.expect(">HOW TO PLAY", 13)
    game.press("a")
    game.expect("HOW TO PLAY", 0)
    game.press("b")
    game.press("b")
    game.expect(">A2+", 2)
    game.expect("1/1 SELECTED", 16)
    game.resume_from_sram()
    game.expect("A CHECK IN ITEMS", 14)
    game.press("a")
    game.advance_text()
    assert game.rack()[0] == ["--"] * 16
    game.expect("0/1 SELECTED", 16)
    game.press("right")
    game.press("a")
    game.press("a")
    game.expect("REN", 12)
    game.expect("A2 FOR THE COAT.", 13)
    game.capture("first-ticket")
    game.advance_text()
    game.expect("A HANDLE A PICKUP", 14)
    game.expect("FRI 23:54", 16)
    game.press("a")
    game.advance_text()
    game.expect("* ON THIS PICKUP", 1)
    game.expect("A2*", 2)
    game.expect("11", 4)
    game.capture("first-pickup")
    game.rack_focus(game.rack()[0].index("--"))
    game.press("a")
    game.expect("EMPTY HOOK", 16)
    game.expect("A FIND A2", 17)
    before, _ = game.rack()
    game.press("a")
    assert game.rack() == (before, 1)
    game.expect("0/1 SELECTED", 16)
    game.press("a")
    game.expect("HAND IT BACK", 1)
    game.press("a")
    game.expect("OH, THE INSIDE'S", 13)
    game.capture("first-return")
    game.advance_text()
    game.expect("ELLA", 15)
    game.expect("SAT 00:21", 16)
    game.press("a")
    game.advance_text()
    game.expect("ELLA'S ARMFUL", 12)
    game.capture("ella-first-choice")
    game.choose("LIFT THE COATS")
    game.expect("HERE. OOPS, THAT'S", 13)
    game.advance_text()
    game.expect("ELLA'S COAT", 14)
    game.press("a")
    game.expect("ASH-ROSE 014", 14)
    game.expect("* BESIDE FIRST", 1)
    game.press("left")
    game.press("a")
    game.expect("ALREADY PICKED", 16)
    game.expect("A FIND A2", 17)
    game.press("a")
    game.expect("ASH-ROSE 014", 14)
    game.expect("1/4 SELECTED", 16)
    for _ in range(4):
        game.press("a")
    game.expect("OH, TOGETHER.", 13)
    game.advance_text()
    game.press("select")
    assert game.rack()[0][:4] == ["EC", "14", "BG", "BL"]


def quiet_closing(game):
    resume(game)
    game.press("a")
    game.expect("A CLOSE UP AND LEAVE", 16)
    game.expect("RIGHT DO EACH TASK", 15)
    game.capture("choice")
    game.press("right")
    game.expect("A STEADY THE HOOK", 14)
    game.resume_from_sram()
    game.expect("A STEADY THE HOOK", 14)


def closing_old_tickets(game):
    resume(game)
    game.press("a")
    game.expect("THIS SHIFT", 5)
    game.expect("CHECKED IN", 6)
    game.expect("PICKED UP", 7)
    assert game.screen()[6][17:19] == "00" and game.screen()[7][17:19] == "01"
    game.expect("NEEDS REVIEW", 12)
    assert game.screen()[12][17:19] == "01"
    game.expect("A SIGN OFF", 16)
    game.capture("cross-shift-pickup-and-review")


def skip_intro(game):
    game.press("a")
    game.expect("REN'S FIRST SHIFT", 12)
    game.press("b")
    game.expect("A HEAR THEM OUT", 14)
    game.resume_from_sram()
    game.expect("A HEAR THEM OUT", 14)
    game.press("select")
    game.expect("00/16", 0)
    game.press("b")
    game.press("a")
    game.expect("YOU'RE UP, REN.", 13)


def washed_coat_ledger(game):
    resume(game)
    game.expect("D 71", 0)
    game.expect("A VERIFY A LOST SLIP", 14)
    game.press("select")
    cells, _ = game.rack()
    game.rack_focus(cells.index("LC"))
    game.press("a")
    game.rack_focus(6)
    game.press("a")
    assert game.rack()[0][6] == "LC"
    game.press("b")
    game.press("a")
    game.advance_text()
    game.expect("COAT / WASHED SLIP", 12)
    game.choose("READ THE LEDGER")
    game.expect("CHECK IN SLIP", 0)
    game.expect("FADED LONG COAT", 3)
    game.expect("B3", 9)
    game.expect("MATCHES THE CLAIM", 16)
    game.capture("proof")
    game.press("b")
    game.expect(">READ THE LEDGER", 14)
    game.press("a")
    game.expect("A USE SLIP", 17)
    game.resume_from_sram()
    game.expect("A VERIFY A LOST SLIP", 14)
    game.press("a")
    game.advance_text()
    game.choose("READ THE LEDGER")
    game.expect("MATCHES THE CLAIM", 16)
    game.press("a")
    game.expect("DAY 18. SLIP 41.", 13)
    game.advance_text()
    game.expect("41", 0)
    game.rack_focus(6)
    game.press("a")
    game.press("a")
    game.resume_from_sram()
    game.press("b")
    game.expect("TICKET HISTORY", 0)
    game.press("a")
    game.expect("FADED LONG COAT", 3)
    game.expect("18", 5)
    game.expect("41", 6)
    game.expect("B3", 9)
    game.expect("RETURNED", 13)


def washed_coat_hold(game):
    resume(game)
    game.press("a")
    game.advance_text()
    game.expect("COAT / WASHED SLIP", 12)
    game.expect("ASK FOR A DETAIL", 13)
    game.choose("READ THE LEDGER")
    game.expect("CHECK IN SLIP", 0)
    game.expect("BY    REGULAR", 10)
    game.expect("ENTRY DIFFERS", 16)
    assert "USE SLIP" not in game.screen()[17]
    game.press("a")
    game.expect("CHECK IN SLIP", 0)
    game.capture("different-entry")
    game.press("b")
    game.expect(">READ THE LEDGER", 14)
    game.choose("HOLD FOR REVIEW")
    game.expect("ALL RIGHT. I'LL", 13)
    game.resume_from_sram()
    game.press("select")
    cells, _ = game.rack()
    assert cells.count("LC") == 1
    game.rack_focus(cells.index("LC"))
    game.expect("TO D", 15)
    game.expect("78", 15)
    game.press("b")
    game.press("b")
    game.press("a")
    game.expect("HELD", 13)
    game.expect("41", 7)


def held_coat_ending(game):
    resume(game)
    game.home_action("SLEEP")
    game.expect("THE COAT STAYS ON", 13)
    game.resume_from_sram()
    game.expect("THE COAT STAYS ON", 13)
    game.advance_text()
    game.expect("CHAPTER COMPLETE", 13)
    game.expect("ONE COAT ON HOLD", 12)
    game.press("up")
    game.press("a")
    game.expect("TICKET HISTORY", 0)
    game.press("a")
    game.expect("FADED LONG COAT", 3)
    game.expect("OWNER TOURIST", 11)
    game.expect("HELD", 13)
    game.expect("REVIEW DAY", 14)
    game.expect("78", 14)
    game.capture("archived-hold")


def stay_after_first_chapter(game):
    resume(game)
    game.expect(">NEXT CHAPTER", 14)
    game.press("up")
    game.expect(">STAY IN THE FLAT", 16)
    game.press("a")
    game.expect("SEL LOG", 17)
    game.resume_from_sram()
    game.expect("SEL LOG", 17)
    game.press("b")
    game.expect("CHAPTER COMPLETE", 13)
    game.expect(">NEXT CHAPTER", 14)
    game.press("a")
    game.expect("MON D 18", 0)
    game.expect("3 DAYS LATER", 12)
    game.press("start")
    game.expect("PAUSED", 1)
    game.press("b")
    game.expect("MON D 18", 0)
    game.resume_from_sram()
    game.enter_shift(18)
    game.resume_from_sram(interrupt_latest=True)
    game.enter_shift(18)
    game.resume_from_sram()
    game.expect("D 18", 0)
    game.expect("SEL RACK", 17)
    game.ledger(("14", "PK"))


def empty_flat(game):
    resume(game)
    game.home_action("BELONGINGS")
    game.expect("THE EMPTY BOX", 12)
    game.press("a")
    game.expect("B FLAT", 17)
    game.capture("empty-box")
    game.press("b")
    game.expect("NOTHING STORED YET.", 16)
    game.press("right")
    game.expect("NEXT SHIFT FRI 08", 16)


def rearrange_home(game):
    resume(game)
    game.home_action("BELONGINGS")
    items = game.belongings()[0]
    assert items[:2] == ["LT", "PK"] and items[5] == "PH"
    game.press("up")
    assert game.belongings()[1] == 9
    game.press("right")
    assert game.belongings()[1] == 13
    game.press("down")
    assert game.belongings()[1] == 0

    game.belonging_focus(1)
    game.press("a")
    game.expect("PINK ORNAMENT", 1)
    game.expect("* FITS", 0)
    game.belonging_focus(5)
    game.expect("DOESN'T FIT HERE", 16)
    game.press("a")
    assert game.belongings()[0] == items
    game.belonging_focus(0)
    game.expect("A SWAP", 17)
    game.expect("LIGHTER*", 3)
    game.capture("swap-choice")
    game.press("b")
    assert game.belongings()[0] == items

    game.press("a")
    game.expect("BRASS LIGHTER", 1)
    game.belonging_focus(1)
    game.press("a")
    swapped = game.belongings()[0]
    assert swapped[:2] == ["PK", "LT"] and swapped[5] == "PH"
    game.capture("swapped")
    game.resume_from_sram()
    game.home_action("BELONGINGS")
    assert game.belongings()[0] == swapped


def pack_full_bag(game):
    resume(game)
    game.home_action("BELONGINGS")
    game.expect("0/1 PACKED", 1)
    game.expect("START SWAP", 17)
    game.belonging_focus(1)
    game.expect("! PACK   + PACKED", 16)
    game.belonging_focus(0)
    before, _ = game.belongings()
    game.press("start")
    assert game.belongings()[1] == 11
    game.press("up")
    game.expect("SWAP DOESN'T FIT", 16)
    game.press("a")
    assert game.belongings()[0] == before
    game.resume_from_sram()
    game.home_action("BELONGINGS")
    assert game.belongings()[0] == before
    game.press("start")
    assert game.belongings()[1] == 11
    game.expect("A SWAP", 17)
    game.capture("pack-swap")
    game.press("a")
    swapped, _ = game.belongings()
    assert swapped[0] == "LT" and swapped[11] == "PK"
    assert swapped[:11].count("PK") == 0
    game.expect("1/1 PACKED", 1)
    game.resume_from_sram()
    game.home_action("BELONGINGS")
    assert game.belongings()[0] == swapped
    game.belonging_focus(11)
    game.press("a")
    game.belonging_focus(1)
    game.press("a")
    game.expect("0/1 PACKED", 1)
    game.press("b")
    game.home_action("SLEEP")
    game.expect("PACK THE PROMISED", 13)
    game.advance_text()
    game.home_action("BELONGINGS")
    game.belonging_focus(1)
    game.press("a")
    game.belonging_focus(11)
    game.expect("A PACK", 17)
    game.press("a")
    game.expect("1/1 PACKED", 1)
    game.capture("packed")
    game.press("b")
    game.home_action("SLEEP")
    game.advance_text()
    game.expect("MORNING HANDOFF", 13)
    game.press("a")
    game.expect("THANKS. I THOUGHT", 13)
    game.resume_from_sram()
    game.advance_text()
    game.expect("CHAPTER COMPLETE", 13)
    game.press("up")
    game.press("a")
    game.home_action("BELONGINGS")
    items, _ = game.belongings()
    assert items[0] == "LT" and "PK" not in items


def text_assistance(game):
    game.press("start")
    game.expect("OPTIONS", 1)
    game.press("down")
    game.press("a")
    game.press("a")
    game.expect("SLOW", 6)
    game.press("down")
    game.press("a")
    game.expect("CALM", 7)
    game.press("down")
    game.press("a")
    game.expect("ON", 8)
    game.capture("options")
    game.press("b")
    game.begin_shift()
    game.press("a")
    game.expect("A SHOW  SEL REPLAY", 17)
    game.machine.button("a", delay=45)
    game.machine.tick(55, True, False)
    game.expect("A CONTINUE", 17)
    game.press("select")
    game.expect("A SHOW  SEL REPLAY", 17)
    game.capture("replay")
    game.machine.tick(240, True, False)
    game.expect("A CONTINUE", 17)
    game.resume_from_sram()
    game.press("start")
    game.expect("SLOW", 6)
    game.expect("CALM", 7)
    game.expect("ON", 8)


def dawn(game):
    resume(game)
    game.home_action("LOOK OUT")
    game.expect("VESPER / DAWN", 0)
    game.capture("start")
    first = screen_hash(game)
    game.machine.tick(60 * 30, True, False)
    assert first != screen_hash(game)
    game.capture("thirty-seconds")
    game.press("start")
    game.expect("PAUSED", 1)
    game.machine.tick(60 * 10, False, False)
    game.press("start")
    version, stored = newest_payload(game.flush_sram())
    assert version == 8
    options = stored[V8_OPTIONS:V8_OPTIONS + 9]
    assert 30 <= int.from_bytes(options[6:8], "little") <= 31
    assert options[3] == 1
    game.boot()
    resume(game)
    game.expect("VESPER / DAWN", 0)
    game.machine.tick(60 * 400, False, False)
    game.machine.tick(4, True, False)
    game.capture("seven-minutes")
    game.press("b")
    game.expect("VESPER / HOME", 0)
    version, stored = newest_payload(game.flush_sram())
    assert version == 8
    options = stored[V8_OPTIONS:V8_OPTIONS + 9]
    assert int.from_bytes(options[6:8], "little") == 420
    assert options[3] == 0
    game.boot()
    resume(game)
    game.expect("VESPER / HOME", 0)


def empty_dawn(game):
    resume(game)
    game.expect("CHAPTER COMPLETE", 13)
    game.press("down")
    game.expect(">WATCH THE DAWN", 15)
    game.press("a")
    game.expect("VESPER / DAWN", 0)
    game.capture("no-ornament")
    game.press("a")
    game.expect("A PALE RECTANGLE", 13)
    game.advance_text()
    game.expect("CHAPTER COMPLETE", 13)


VIEW_STEPS = {
    "BG": ("BURGUNDY BAG", "STRAP UNDERSIDE"),
    "BL": ("BLUE HOLDALL", "LUGGAGE LABEL"),
    "14": ("ASH-ROSE 014", "COAT LINING"),
    "LJ": ("LEATHER JACKET", "JACKET BACK", "LIFTED LINING"),
    "LT": ("BRASS LIGHTER", "LIGHTER BASE", "LIGHTER OPEN"),
    "FL": ("PAPER FLOWERS", "TRANSIT PAPER"),
    "PK": ("PINK ORNAMENT", "ORNAMENT BASE", "PINK IN THE LIGHT"),
    "UM": ("FOLDING UMBRELLA",),
    "NT": ("NET SHOPPING BAG",),
    "SC": ("KNIT SCARF",),
    "BH": ("BIKE HELMET",),
    "TC": ("TOOL CASE",),
}


def all_views(game):
    resume(game)
    game.press("select")
    cells, _ = game.rack()
    captured = 0
    for code, views in VIEW_STEPS.items():
        game.rack_focus(cells.index(code))
        game.press("select")
        for i, view in enumerate(views):
            if i:
                game.press("right")
            game.expect(view, 0)
            game.capture(f"{captured:02}-{view.lower().replace(' ', '-')}")
            captured += 1
        if code == "LJ":
            game.press("a")
            game.advance_text()
            game.expect("INNER POCKET", 0)
            game.capture("pocket")
            game.press("a")
            game.expect("POOL PHOTO", 0)
            game.capture("photo-front")
            game.press("right")
            game.expect("PHOTO REVERSE", 0)
            game.capture("photo-reverse")
            game.press("down")
            game.expect("A EXAMINE DETAIL", 16)
            game.press("a")
            game.expect("WED, NOT THURS.", 13)
            game.advance_text()
            game.press("b")
            captured += 3
        game.press("b")
    assert captured == 25


def zipper_persistence(game):
    resume(game)
    game.press("select")
    game.rack_focus(game.rack()[0].index("BG"))
    game.press("select")
    game.expect("A LIFT THE STRAP", 16)
    game.press("a")
    game.expect("STRAP UNDERSIDE", 0)
    game.press("select")
    game.expect("BAG INTERIOR", 0)
    game.press("a")
    game.expect("STRAP UNDERSIDE", 0)
    game.press("select")
    game.expect("BAG INTERIOR", 0)
    game.expect("A CLOSE ZIPPER", 16)
    game.press("b")

    for action in ("A CLOSE ZIPPER", "A LIFT THE STRAP"):
        game.resume_from_sram()
        game.press("select")
        game.rack_focus(game.rack()[0].index("BG"))
        game.expect("ZIPPER OPEN" if action == "A CLOSE ZIPPER" else "BY", 16)
        game.press("select")
        game.expect(action, 16)
        game.capture(action.lower().replace(" ", "-"))
        if action == "A CLOSE ZIPPER":
            game.press("a")
            game.expect("A LIFT THE STRAP", 16)


def flap_persistence(game):
    resume(game)
    game.press("select")
    game.open_jacket_flap(game.rack()[0].index("LJ"))
    game.expect("SEL CLOSE", 17)
    game.press("b")

    for action in ("A VIEW OPEN FLAP", "A OPEN CLOSED FLAP"):
        game.resume_from_sram()
        game.press("select")
        game.rack_focus(game.rack()[0].index("LJ"))
        game.expect("INNER FLAP OPEN" if action == "A VIEW OPEN FLAP" else "BY", 16)
        game.press("select")
        game.press("a")
        game.press("a")
        game.expect(action, 16)
        game.capture(action.lower().replace(" ", "-"))
        if action == "A VIEW OPEN FLAP":
            game.press("a")
            game.expect("INNER POCKET", 0)
            game.expect("A LOOK AT PHOTO", 16)
            game.press("select")
            game.expect("LIFTED LINING", 0)


CAMPAIGN_VIEWS = {
    "HK": ("HEART KEYS", "SCRATCHED BACK", "SCRATCHED SEVEN"),
    "ST": ("CONCERT STUB", "PENCIL NOTE", "PENCIL NOTE"),
    "AE": ("DROP EARRINGS", "EARRING BACKS", "RUBBER BACK"),
    "LC": ("LONG COAT", "COAT LINING", "LINING SEAM"),
    "BT": ("SEA SALT TIN", "TIN BASE", "RUBBED BASE"),
    "WG": ("WORK GLOVES", "GLOVE PALMS", "SHINED PALM"),
    "HB": ("HARBOR BIRDS", "RETURN SLIP", "RETURN SLIP"),
    "GB": ("GULL BROOCH", "BROOCH PIN", "WIRE LOOP"),
    "BN": ("BINOCULARS", "EYECUPS", "REPLACED EYECUP"),
    "FC": ("FILM CAMERA", "FILM DOOR", "KNOT"),
    "BB": ("BICYCLE BELL", "BELL LEVER", "LEVER"),
    "RM": ("TRANSIT MAP", "UNFOLDED MAP", "OLD BATHS STOP"),
}


def campaign_views(game):
    resume(game)
    game.expect("D 57", 0)
    game.press("select")
    cells, _ = game.rack()
    hashes = set()
    for code, (front, back, hotspot) in CAMPAIGN_VIEWS.items():
        game.rack_focus(cells.index(code))
        game.press("select")
        game.expect(front, 0)
        game.capture(f"{code}-front")
        hashes.add(hashlib.sha256(game.machine.screen.ndarray[8:96].tobytes()).digest())
        game.press("a")
        game.expect(back, 0)
        game.expect(hotspot, 15)
        game.capture(f"{code}-back")
        hashes.add(hashlib.sha256(game.machine.screen.ndarray[8:96].tobytes()).digest())
        game.press("left")
        game.expect(front, 0)
        game.press("b")
    assert len(hashes) == 24


def migrated(game):
    resume(game)
    game.expect("D 08", 0)
    game.ledger(("14", "PK"))
    game.press("start")
    game.expect("INSTANT", 6)
    game.press("down")
    game.press("a")
    game.expect("FAST", 6)
    game.resume_from_sram()
    game.expect("D 08", 0)
    game.ledger(("14", "PK"))
    game.press("start")
    game.expect("FAST", 6)


def gifts(game):
    resume(game)
    game.press("a")
    game.advance_text()
    game.expect("PAPER FLOWERS", 12)
    game.choose("ACCEPT THE GIFT")
    game.resume_from_sram()
    game.expect("ELLA", 15)
    _, saved = newest_payload(game.flush_sram())
    flower = saved[8 + 9 * 6:8 + 9 * 7]
    assert flower[0] == 27 and flower[4] == 4
    game.boot()
    resume(game)


def interrupted_lighter(game):
    resume(game)
    game.press("a")
    game.advance_text()
    game.expect("BRASS LIGHTER", 12)
    game.choose("ACCEPT THE GIFT")
    game.expect("PICKUP / NO.", 0)
    game.resume_from_sram()
    game.press("a")
    game.advance_text()
    game.expect("PICKUP / NO.", 0)
    game.expect("0/1 SELECTED", 16)
    assert "LT" not in game.rack()[0]
    game.rack_focus(game.rack()[0].index("WC"))
    game.press("a")
    game.press("a")
    game.advance_text()
    _, saved = newest_payload(game.flush_sram())
    lighter = saved[8 + 9 * 5:8 + 9 * 6]
    assert lighter[0] == 27 and lighter[4] == 4
    assert saved[8 + 9 * 9] == RETURNED
    row = V8_RECEIPTS + 1 + 9 * (lighter[8] - 1)
    assert saved[row + 5] & 7 == 7
    # A pre-fix journal left this same gift open. The signed receipt should
    # already read correctly on the first visit after loading that save.
    old = bytearray(saved)
    old[row + 5] = 0
    seed_sram(game.rom, slot_bytes(old, 60, 8))
    game.boot()
    resume(game)
    game.press("b")
    game.press("down")
    game.press("a")
    game.expect("BRASS LIGHTER", 3)
    game.expect("RETURNED", 13)
    game.expect("GIVEN AT PICKUP", 15)
    game.press("b")
    game.press("b")
    game.toggle_music()
    _, repaired = newest_payload(game.flush_sram())
    assert repaired[row:row + 9] == saved[row:row + 9]
    game.boot()
    resume(game)


def full_bag_lighter(game):
    resume(game)
    game.press("a")
    game.advance_text()
    game.choose("ACCEPT THE GIFT")
    game.expect("YOUR BAG IS FULL.", 13)
    game.advance_text()
    game.expect("PICKUP / NO.", 0)
    game.expect("0/2 SELECTED", 16)
    cells, _ = game.rack()
    for code in ("WC", "LT"):
        game.rack_focus(cells.index(code))
        game.press("a")
    game.press("a")
    game.advance_text()
    _, saved = newest_payload(game.flush_sram())
    assert saved[8 + 9 * 5] == RETURNED and saved[8 + 9 * 9] == RETURNED
    assert all(saved[8 + id * 9] == 27 + i for i, id in enumerate((4, 6, 7, 12)))
    game.boot()
    resume(game)


def legacy_between_shifts(game):
    resume(game)
    game.expect("D 08", 0)
    # Replace both copies with v8 records to exercise the full migration,
    # rather than silently resuming the old-format slot during the next boot.
    game.toggle_music()
    game.toggle_music()
    game.resume_from_sram()
    game.expect("D 08", 0)
    game.press("b")
    game.press("a")
    game.expect("PINK ORNAMENT", 3)
    game.expect("03", 5)
    game.expect("15", 6)
    game.expect("UNCLAIMED", 13)


def continue_v2(game):
    resume(game)
    game.expect("CHAPTER COMPLETE", 13)
    game.expect(">NEXT CHAPTER", 14)
    game.press("select")
    game.enter_shift(18)
    game.ledger(("14", "PK"))
    game.resume_from_sram()
    game.expect("D 18", 0)
    game.ledger(("14", "PK"))


def continue_v4(game):
    resume(game)
    game.expect("ONE COAT ON HOLD", 12)
    game.expect(">PLAY THE MATINEE", 14)
    game.press("a")
    game.expect("FRI D 78", 0)
    # Interrupt the first current-format commit. The v4 copy is still playable.
    game.resume_from_sram(interrupt_latest=True)
    game.expect(">PLAY THE MATINEE", 14)
    game.press("a")
    game.resume_from_sram()
    game.expect("FRI D 78", 0)
    game.press("a")
    game.ledger(("LC",))
    game.press("b")
    game.press("a")
    game.expect("FADED LONG COAT", 3)
    game.expect("REVIEW DAY", 14)
    game.expect("78", 14)


def crossing_held_date(game):
    resume(game)
    for attempt in range(2):
        game.expect("D 260", 0)
        game.press("b")
        game.press("a")
        game.expect("VAL'S BOOTS", 3)
        game.expect("253", 5)
        game.expect("A1", 9)
        game.expect("HELD", 13)
        game.expect("260", 13)
        game.expect("267", 14)
        game.press("b")
        game.press("b")
        if not attempt:
            game.press("start")
            for _ in range(6):
                game.press("down")
            game.expect(">SAVE CHECKPOINT", 11)
            game.press("a")
            game.resume_from_sram()


def continue_v5(game):
    resume(game)
    game.expect("CHAPTER COMPLETE", 13)
    game.expect(">WORK NEXT FRIDAY", 14)
    game.expect("WATCH THE DAWN", 15)
    game.press("a")
    game.resume_from_sram(interrupt_latest=True)
    game.expect(">WORK NEXT FRIDAY", 14)
    game.press("a")
    game.resume_from_sram()
    game.enter_shift(99)
    game.expect("23:00", 16)


def matinee_coat_from_home(game):
    resume(game)
    game.press("a")
    game.enter_shift(78)
    promised = False
    for _ in range(95):
        rows = game.screen()
        if rows[17].strip().startswith("A USE"):
            break
        if "CHECK IN / NO." in rows[0]:
            game.operate_rack(78)
        elif "PICKUP / NO." in rows[0]:
            codes = ("TP", "RM") if "72" in rows[0] else ("TC", "WG")
            cells, _ = game.rack()
            for code in codes:
                game.rack_focus(cells.index(code))
                game.press("a")
            game.press("a")
        elif "A CHOOSE" in rows[17]:
            if "LONG COAT" in rows[12]:
                game.choose("I'LL BRING IT.")
                promised = True
            else:
                game.choose("DRAW A PIGEON")
        else:
            game.press("a")
    assert promised
    game.home_action("BELONGINGS")
    game.belonging_focus(game.belongings()[0].index("LC"))
    game.press("start")
    game.press("b")
    game.home_action("SLEEP")
    game.advance_text()
    game.resume_from_sram()
    game.expect("FADED LONG COAT", 14)
    game.press("a")
    game.expect("IT STILL FITS.", 13)
    game.advance_text()
    game.home_action("SLEEP")
    game.expect("FRI D 85", 0)


def rejected_latest(game):
    resume(game)
    game.expect("D 08", 0)
    game.ledger(("PK",))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path, nargs="?", default=Path("build/nothing-left-to-claim.gbc"))
    parser.add_argument("--frames", type=Path)
    args = parser.parse_args()
    capacity = payload(beat=1)
    inspection = payload()
    slot = 0
    for item in range(V2_ITEMS):
        if item != RAINCOAT:
            slot += 1
            object_record(capacity, item, slot)
            if item != PHOTO:
                object_record(inspection, item, slot)
    inspection[V2_OPTIONS + 2] = 1
    morning = payload(shift=1, phase=HOME)
    object_record(morning, ORNAMENT, 17, 15, 1, basis=3)
    plain = payload(shift=2, phase=COMPLETE)
    plain[4] = 64
    object_record(plain, ORNAMENT, RETURNED, 15, 1, basis=3)
    migration = payload(shift=1)
    object_record(migration, ORNAMENT, 2, 15, 1, 8, 2)
    object_record(migration, 2, 1, 61, 1, 15, 1)
    complete_v2 = bytearray(migration)
    complete_v2[0] = 2
    complete_v2[2] = COMPLETE
    legacy = migration[:8] + b"".join(migration[8 + 8 * i:14 + 8 * i] for i in range(12))
    radio = payload(shift=1, phase=HOME)
    radio[V2_OPTIONS + 4] = 1
    flat = payload(shift=1, phase=HOME)
    object_record(flat, 5, 17, 14, 1, basis=4)
    object_record(flat, ORNAMENT, 18, 15, 1, basis=3)
    object_record(flat, PHOTO, 22, 0, 0, basis=5)
    full_bag = payload(shift=2, phase=HOME)
    full_bag[5] = 1  # Promised ornament.
    object_record(full_bag, ORNAMENT, 17, 15, 1, basis=3)
    object_record(full_bag, 3, 27, 13, 1, basis=3)
    object_record(full_bag, 5, 28, 14, 1, basis=4)
    object_record(full_bag, 6, 29, 0, 0, basis=4)
    object_record(full_bag, 2, 30, 12, 1, basis=3)
    refused_intake = payload(shift=1, beat=4)
    object_record(refused_intake, 0, RETURNED, 12, 1)
    object_record(refused_intake, 1, RETURNED, 12, 1)
    washed_coat = payload(shift=11, beat=3, version=3)
    object_record(washed_coat, LONG_COAT, 1, 41, 18, 25, 2)
    mismatched_coat = washed_coat[:]
    washed_coat[8 + 8 * LONG_COAT + 6:8 + 8 * LONG_COAT + 8] = bytes((3, 3))
    held_coat_home = payload(shift=11, phase=HOME, version=3)
    object_record(held_coat_home, LONG_COAT, 1, 41, 18, 78, 1)
    held_coat_home[8 + 8 * LONG_COAT + 6:8 + 8 * LONG_COAT + 8] = bytes((3, 3))
    closing = payload(shift=4, phase=CLOSE, version=3)
    object_record(closing, 0, 1, 49, 18, 29, 1)
    object_record(closing, 1, 2, 49, 22, 29, 2)
    object_record(closing, 2, 3, 49, 22)
    object_record(closing, 3, RETURNED, 51, 22)
    object_record(closing, 5, RETURNED, 53, 18)
    object_record(closing, ORNAMENT, CRATE, 15, 1, basis=6)
    fallback = payload(shift=1)
    object_record(fallback, ORNAMENT, 1, 15, 1, 8, 2)
    invalid = payload(shift=2)
    object_record(invalid, ORNAMENT, 1, 15, 1, 8, 2)
    object_record(invalid, 2, 1, 61, 1, 15, 1)
    lighter = payload(shift=1, beat=7)
    object_record(lighter, 5, 2, 24, 8)
    object_record(lighter, 9, 1, 24, 8)
    full_lighter = bytearray(lighter)
    for i, id in enumerate((4, 6, 7, 12)):
        object_record(full_lighter, id, 27 + i, 0, 0, basis=4)
    between = payload(shift=1)
    object_record(between, ORNAMENT, 1, 15, 3, 10, 2)
    missing_slip = bytearray(V8_RECEIPTS + 1 + V7_TAIL)
    missing_slip[:8] = bytes((SHIFT_DATES.index(120), 0, WORK, 0, 0, 0, 1, 1))
    missing_slip[8 + 9 * PHOTO] = NESTED
    missing_slip[8 + 9 * 43] = 16  # A record on D4, with no check-in slip.
    missing_slip[V8_OPTIONS + 5] = 2
    campaign = payload(shift=9, version=3)
    for position, item in enumerate(range(17, 29), 1):
        object_record(campaign, item, position, 78, 57)
    campaign[-7] = 1
    old_ending = bytearray(V4_OPTIONS + 10)
    old_ending[:8] = bytes((11, 12, COMPLETE, 4, 0, 0, 1, 1))
    old_ending[8 + 9 * PHOTO] = NESTED
    coat = 8 + 9 * LONG_COAT
    old_ending[coat:coat + 9] = bytes((16, 41, 18, 78, 1, 0, 3, 3, 1))
    old_ending[V4_OPTIONS + 5] = 2
    old_ending[-1] = 1
    old_ending.extend((LONG_COAT, 41, 18, 3, 16, 1, 71, 41, 3))
    released_ending = old_ending.copy()
    released_ending[coat:coat + 9] = bytes((20, 41, 18, 0, 3, 0, 3, 3, 1))
    released_ending[-4] = 3 | 8  # Released to staff at work.
    matinee_ending = bytearray(V4_OPTIONS + 10 + 3)
    matinee_ending[:8] = bytes((14, 0, COMPLETE, 4, 0, 0, 1, 1))
    matinee_ending[8 + 9 * PHOTO] = NESTED
    matinee_ending[V4_OPTIONS + 5] = 2
    # One v6 hold intake below the ninth-bit boundary, renewed above it.
    crossing = bytearray(V6_RECEIPTS + 1 + 9 + V6_TAIL)
    crossing[:8] = bytes((SHIFT_DATES.index(260), 0, WORK, 0, 0, 0, 1, 1))
    crossing[8 + 9 * PHOTO] = NESTED
    boots = 8 + 9 * 37
    crossing[boots:boots + 9] = bytes((1, 83, 253, 267 - 256, 1 | 32, 0, 15, 15, 1))
    crossing[V6_OPTIONS + 5] = 2
    crossing[V6_RECEIPTS:V6_RECEIPTS + 10] = bytes((1, 37, 83, 253, 15, 1, 1 | 128, 4, 83, 15))
    impossible_due = bytearray(crossing)
    impossible_due[boots + 3] = 200  # Together with bit 8, this is Day 456.
    future_update = bytearray(crossing)
    future_update[V6_RECEIPTS + 7] = 11  # A change on Day 267 at Day 260.
    wrong_hook = bytearray(crossing)
    wrong_hook[V6_RECEIPTS + 5] = 10  # The receipt says C2 while the boots are on A1.
    closing_old = bytearray(crossing)
    closing_old[2] = CLOSE
    closing_old[boots + 3] = 4  # The boots are due today, on Day 260.
    coat = 8 + 9 * RAINCOAT
    closing_old[coat:coat + 9] = bytes((RETURNED, 16, 253, 0, 0, 0, 1, 1, 2))
    closing_old[V6_RECEIPTS] = 2
    closing_old[-V6_TAIL:-V6_TAIL] = bytes((RAINCOAT, 16, 253, 1, 6, 7 | 128, 4, 16, 1))
    scenarios = {
        "closing-old-tickets": (closing_old_tickets, slot_bytes(closing_old, 1, 6)),
        "v6-held-date": (crossing_held_date, slot_bytes(crossing, 5, 6), slot_bytes(impossible_due, 6, 6)),
        "future-custody-change": (crossing_held_date, slot_bytes(crossing, 5, 6), slot_bytes(future_update, 6, 6)),
        "hold-on-wrong-hook": (crossing_held_date, slot_bytes(crossing, 5, 6), slot_bytes(wrong_hook, 6, 6)),
        "v5-year": (continue_v5, slot_bytes(matinee_ending, 6, 5)),
        "v4-matinee": (continue_v4, slot_bytes(old_ending, 6, 4)),
        "matinee-coat-from-home": (matinee_coat_from_home, slot_bytes(released_ending, 6, 4)),
        "full-rack": (full_rack, slot_bytes(capacity, 1, 2)),
        "closing-reconciliation": (closing_reconciliation, slot_bytes(closing, 1, 3)),
        "quiet-close-tasks": (quiet_closing, slot_bytes(payload(shift=1, phase=CLOSE), 1, 2)),
        "skipped-blue-intake": (skipped_blue_intake, slot_bytes(refused_intake, 1, 2)),
        "onboarding": (onboarding,),
        "skip-intro": (skip_intro,),
        "keep-existing-shift": (keep_existing_shift, slot_bytes(payload(shift=1), 1, 2)),
        "washed-coat-ledger": (washed_coat_ledger, slot_bytes(washed_coat, 1, 3)),
        "washed-coat-hold": (washed_coat_hold, slot_bytes(mismatched_coat, 1, 3)),
        "held-coat-ending": (held_coat_ending, slot_bytes(held_coat_home, 1, 3)),
        "stay-after-first-chapter": (stay_after_first_chapter, slot_bytes(complete_v2, 1, 2)),
        "radio-checkpoint": (radio_checkpoint, slot_bytes(radio, 1, 2)),
        "rearrange-home": (rearrange_home, slot_bytes(flat, 1, 2)),
        "empty-flat": (empty_flat, slot_bytes(payload(phase=HOME), 1, 2)),
        "pack-full-bag": (pack_full_bag, slot_bytes(full_bag, 1, 2)),
        "text-assistance": (text_assistance,),
        "dawn": (dawn, slot_bytes(morning, 1, 2)),
        "empty-dawn": (empty_dawn, slot_bytes(plain, 1, 2)),
        "inspection": (all_views, slot_bytes(inspection, 1, 2)),
        "zipper-persistence": (zipper_persistence, slot_bytes(inspection, 1, 2)),
        "flap-persistence": (flap_persistence, slot_bytes(inspection, 1, 2)),
        "campaign-inspection": (campaign_views, slot_bytes(campaign, 1, 3)),
        "saved-v1": (migrated, slot_bytes(legacy, 1, 1)),
        "saved-v2-next-chapter": (continue_v2, slot_bytes(complete_v2, 1, 2)),
        "invalid-newest": (rejected_latest, slot_bytes(fallback, 1, 2), slot_bytes(invalid, 2, 2)),
        "unregistered-hook": (rejected_latest, slot_bytes(fallback, 1, 2), slot_bytes(missing_slip, 2, 8)),
        "legacy-between-shifts": (legacy_between_shifts, slot_bytes(between, 9, 2)),
        "flower-gift": (gifts, slot_bytes(payload(shift=1, beat=3), 1, 2)),
        "lighter-gift": (interrupted_lighter, slot_bytes(lighter, 1, 2)),
        "full-bag-lighter": (full_bag_lighter, slot_bytes(full_lighter, 1, 2)),
    }
    with tempfile.TemporaryDirectory(prefix="nltc-edge-cases-") as scratch:
        for name, (check, *saves) in scenarios.items():
            path = Path(scratch) / f"{name}.gbc"
            shutil.copyfile(args.rom, path)
            if saves:
                seed_sram(path, *saves)
            game = Game(path, name, args.frames)
            try:
                check(game)
            except (AssertionError, StopIteration, ValueError):
                print(f"{name} stopped at this native screen:\n" + "\n".join(game.screen()))
                game.capture("failure")
                raise
            finally:
                game.stop(save=False)
            print(f"Verified {name}")


if __name__ == "__main__":
    main()
