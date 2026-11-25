"""Exercise the compiled CGB ROM using on-screen controls."""

import argparse
from pathlib import Path
import shutil
import tempfile

from pyboy import PyBoy

from hardware.runtime import AudioEvidence, Layout, StackWatermark, report


SHIFT_DATES = (1, 8, 15, 18, 22, 29, 36, 43, 50, 57, 64, 71, 78, 85, 92, *range(99, 366, 7))

MENUS = {
    "ELLA'S ARMFUL": "TAKE THE BAGS",
    "ASH-ROSE COAT 014": "HOLD TO DAY 15",
    "VERIFY LOST TICKET": "CHECK THE REPAIR",
    "UNCLAIMED ORNAMENT": "RETAIN AT WORK",
    "UNCLAIMED ITEM": "RETAIN AT WORK",
    "BLUE HOLDALL": "HOLD TO DAY 15",
    "ELLA / JUST YOU": "OF COURSE.",
    "ELLA / AT THE RACK": "TICKET, PLEASE.",
    "COAT 014 / HOLD": "RENEW TO DAY 22",
    "PAPER FLOWERS": "DECLINE",
    "BRASS LIGHTER": "DECLINE",
    "IT'S AT YOUR FLAT": "I'LL BRING IT.",
    "REGULAR / ALONE": "FINISH SERVICE",
    "RETURN PHOTOGRAPH": "LEAVE IT THERE",
    "COAT 014 / CLAIM": "KEEP THE HOLD",
    "UMBRELLA / LOAN": "DECLINE",
    "UMBRELLA / CLAIM": "I'LL BRING IT.",
}

ROUTE_CHOICES = {
    ("recorded", 8, "UNCLAIMED ITEM"): "RECORD STAFF CLAIM",
    ("donated", 8, "UNCLAIMED ITEM"): "PUT IN DONATE BOX",
    ("early", 1, "VERIFY LOST TICKET"): "HOLD FOR NOW",
    ("early", 1, "UNCLAIMED ORNAMENT"): "TAKE, MARK MISSING",
    ("early", 15, "ELLA / AT THE RACK"): "YOUR BLUE BAG?",
    ("early", 15, "ELLA / JUST YOU"): "I'M SORRY.",
    ("concealed", 1, "UNCLAIMED ORNAMENT"): "TAKE, MARK MISSING",
    ("concealed", 15, "IT'S AT YOUR FLAT"): "IT WENT MISSING.",
    ("photo", 1, "VERIFY LOST TICKET"): "ASK ABOUT LINING",
    ("photo", 8, "REGULAR / ALONE"): "I SAW THE PHOTO.",
    ("photo", 8, "RETURN PHOTOGRAPH"): "PROMISE TO BRING IT",
    ("connection", 8, "COAT 014 / CLAIM"): "CHECK WITH ELLA",
    ("connection", 8, "ELLA / JUST YOU"): "EVERYTHING OKAY?",
    ("connection", 8, "UNCLAIMED ITEM"): "RECORD STAFF CLAIM",
    ("connection", 8, "UMBRELLA / LOAN"): "BORROW UMBRELLA",
    ("connection", 15, "ELLA / AT THE RACK"): "WAIT FOR PRIVACY",
    ("connection", 15, "ELLA / JUST YOU"): "I UNDERSTAND.",
}

ROUTE_SCENES = {
    ("restraint", 15): {"THERE IT IS.": "direct-claim"},
    ("recorded", 8): {"RELEASE ENTERED.": "staff-claim"},
    ("early", 1): {"HELD FOR REVIEW.": "jacket-held", "ENTRY: MISSING.": "false-entry"},
    ("early", 15): {
        "STILL ON THE HOOK?": "jacket-still-held",
        "I THOUGHT YOU'D": "blue-disclosure",
        "COULD YOU GIVE ME": "step-aside",
        "YOU CAN ASK ME.": "private-boundary",
        "THANKS. HOLD THE": "apology",
        "THE FIRST SLIP.": "old-ticket",
        "MORNING'S FINE.": "admitted-custody",
        "TEA FOR YOU, REN.": "tea-after-apology",
    },
    ("concealed", 1): {"ENTRY: MISSING.": "false-entry"},
    ("concealed", 15): {"TRY DOWN THE ROAD.": "false-entry-maintained"},
    ("donated", 8): {"IN THE CRATE.": "crated", "THE DONATION CRATE": "dispatched"},
    ("donated", 15): {"OH. ALL RIGHT.": "later-claim"},
    ("photo", 1): {"THAT FLAP CATCHES.": "regular-notices-flap"},
    ("photo", 8): {"I'D LIKE IT BACK.": "asked-to-return", "I'LL BRING IT DOWN": "promise"},
    ("connection", 1): {"I'LL CLOSE THIS.": "ella-closes-zip"},
    ("connection", 8): {
        "I ASKED YOU TO": "initial-boundary",
        "I HAVE THE STUB.": "check-with-ella",
        "THE CATCH STICKS.": "umbrella-loan",
    },
    ("connection", 15): {
        "YOU CAN ASK ME.": "private-boundary",
        "HERE'S THE STUB I": "coat-stub",
        "I'LL WAIT AT THE": "umbrella-promise",
        "TEA FOR YOU, REN.": "tea",
    },
}

CLAIMS = {
    (1, 11): ("RC",),
    (1, 12): ("BG", "BL", "EC"),
    (1, 13): ("LJ",),
    (1, 14): ("WC", "LT"),
    (1, 16): ("RC", "BQ"),
    (8, 22): ("BG",),
    (8, 24): ("WC", "LT"),
    (8, 26): ("NT", "SC", "BH", "TC"),
    (15, 13): ("LJ",),
    (15, 15): ("PK",),
    (15, 22): ("BL",),
    (15, 33): ("LJ",),
    (15, 34): ("WC",),
}

HANDOFF_ITEMS = {
    "PK": (0, "PINK ORNAMENT", "THANKS. I THOUGHT"),
    "PH": (5, "POOL PHOTO", "THANKS. I'LL PUT"),
    "UM": (3, "FOLDING UMBRELLA", "CHEERS. HE DOESN'T"),
}

SAVE_OFFSETS = (0, 0xC00)
SAVE_MAGIC = 0xC7


class Game:
    settle_frames = 14

    def __init__(self, rom, route, frames, stack=None, audio=None):
        self.rom = rom
        self.route = route
        self.frames = frames
        self.stack = stack
        self.audio = audio
        self.boot()

    def boot(self):
        self.machine = PyBoy(str(self.rom), window="null", cgb=True, sound_emulated=self.audio is not None)
        if self.stack is not None:
            self.stack.attach(self.machine)
        self.machine.tick(120, True, False)
        self.expect("BEGIN SHIFT", 14)

    def stop(self, save):
        if self.stack is not None:
            self.stack.collect(self.machine)
        self.machine.stop(save=save)

    def flush_sram(self):
        self.stop(save=True)
        save = self.rom.with_suffix(self.rom.suffix + ".ram")
        assert save.stat().st_size == 8192
        return save

    def resume_from_sram(self, interrupt_latest=False):
        save = self.flush_sram()
        if interrupt_latest:
            data = bytearray(save.read_bytes())
            a, b = SAVE_OFFSETS
            assert data[a] == data[b] == SAVE_MAGIC
            difference = (data[b + 3] - data[a + 3]) % 256
            assert difference in (1, 255)
            latest = b if difference == 1 else a
            # Model a power loss after invalidating the target slot but
            # before the payload and final commit marker can finish writing.
            data[latest] = 0
            payload_offset = 7 if data[latest + 1] >= 4 else 6
            data[latest + payload_offset] ^= 0xFF
            save.write_bytes(data)
        self.boot()
        self.expect(">RETURN TO WORK", 15)
        self.press("a")

    def reject_future_save_version(self):
        save = self.flush_sram()
        data = bytearray(save.read_bytes())
        for offset in SAVE_OFFSETS:
            assert data[offset] == SAVE_MAGIC
            data[offset + 1] = 0xFF
        save.write_bytes(data)
        self.boot()
        assert "RETURN TO WORK" not in self.screen()[15]

    def screen(self):
        # Normalize regular, lowercase, highlighted, and amber font tiles.
        def letter(tile, attr):
            if attr & 7 != 7:
                return " "
            if attr & 8 and 192 <= tile < 218:
                return chr(tile - 192 + ord("A"))
            if tile >= 192:
                return chr(tile - 160)
            if tile >= 128:
                return chr(tile - 128 + ord(" "))
            return " "

        rows = []
        base = 0x9C00 if self.machine.memory[0xFF40] & 8 else 0x9800
        for start in range(base, base + 18 * 32, 32):
            tiles = self.machine.memory[0, start:start + 20]
            attributes = self.machine.memory[1, start:start + 20]
            rows.append("".join(letter(tile, attr) for tile, attr in zip(tiles, attributes)))
        return rows

    def begin_shift(self):
        self.press("a")
        self.expect("REN'S FIRST SHIFT", 12)
        self.expect(f"SHIFT 01/{len(SHIFT_DATES)}", 0)
        self.expect("FRI D 01", 0)
        self.press("a")
        self.expect("THE COAT CHECK", 12)
        self.press("a")

    def enter_shift(self, day):
        index = SHIFT_DATES.index(day)
        previous = SHIFT_DATES[index - 1]
        weekday = ("FRI", "SAT", "SUN", "MON", "TUE", "WED", "THU")[(day - 1) % 7]
        self.expect(f"SHIFT {index + 1:02}/{len(SHIFT_DATES)}", 0)
        self.expect(f"{weekday} D{(' ' if day < 100 else '')}{day:02}", 0)
        self.expect(f"{day - previous} DAYS LATER", 12)
        self.expect("A OPEN THE COUNTER", 16)
        self.capture(f"day{day:02}-arrival")
        self.press("a")
        self.expect(f"D {day:02}", 0)
        self.expect(weekday, 16)
        self.expect("SEL RACK", 17)

    def wait_display(self):
        for _ in range(12):
            if self.machine.memory[0xFF40] & 0x80:
                return
            self.machine.tick(1, True, False)
        raise AssertionError("Display remained off")

    def press(self, button):
        self.wait_display()
        self.machine.button(button, delay=3)
        self.machine.tick(self.settle_frames, True, False)
        self.wait_display()
        # Give the game an unpressed sample after any LCD-off redraw before
        # pressing the same button again.
        self.machine.tick(2, True, False)
        self.wait_display()

    def expect(self, text, row):
        assert text in self.screen()[row], f"Expected {text!r} on row {row}"

    def capture(self, name):
        if self.frames is not None:
            self.frames.mkdir(parents=True, exist_ok=True)
            self.machine.screen.image.save(self.frames / f"{self.route}-{name}.png")

    def choose(self, option):
        rows = self.screen()
        cursor = next(i for i in range(12, 17) if rows[i][0] == ">")
        target = next((i for i in range(12, 17) if rows[i][1:].strip() == option), None)
        assert target is not None, f"Missing menu option {option!r}"
        for _ in range(abs(target - cursor)):
            self.press("up" if target < cursor else "down")
        self.press("a")

    def advance_text(self):
        for _ in range(10):
            if self.screen()[17].strip() not in ("A CONTINUE", "A MORE"):
                return
            self.press("a")
        raise AssertionError("Text kept advancing for more than ten pages")

    def rack(self):
        rows = self.screen()
        cells = [rows[3 + i // 4 * 3][1 + i % 4 * 5:3 + i % 4 * 5] for i in range(16)]
        cursor = next(i for i in range(16) if rows[2 + i // 4 * 3][i % 4 * 5] == ">")
        return cells, cursor

    def rack_focus(self, target):
        _, cursor = self.rack()
        for _ in range((target // 4 - cursor // 4) % 4):
            self.press("down")
        for _ in range((target % 4 - cursor % 4) % 4):
            self.press("right")
        assert self.rack()[1] == target

    def toggle_music(self):
        self.press("start")
        assert any("PAUSED" in row for row in self.screen())
        for _ in range(8):
            if any(">MUSIC" in row for row in self.screen()):
                break
            self.press("down")
        else:
            raise AssertionError("Music was missing from the pause menu")
        self.press("a")
        self.press("b")

    def audit_inspection_audio(self, slot):
        self.rack_focus(slot)
        self.press("select")
        self.expect("BRASS LIGHTER", 0)
        self.press("a")
        self.press("a")
        self.expect("A STRIKE WHEEL", 16)
        self.toggle_music()
        _, quiet, _ = self.audio.record(self.machine, "inspection-idle", 50)
        assert quiet == 0
        masks, audible, envelopes = self.audio.record(self.machine, "lighter-strike", 60, button="a")
        assert audible and 0x51 in envelopes and any(mask & 8 for mask in masks)
        assert all(mask & 5 == 0 for mask in masks)
        self.toggle_music()
        self.press("b")

    def open_jacket_flap(self, slot):
        self.rack_focus(slot)
        self.press("select")
        self.expect("LEATHER JACKET", 0)
        self.press("a")
        self.expect("JACKET BACK", 0)
        self.press("a")
        self.expect("LIFTED LINING", 0)
        self.press("right")
        self.expect("LIFTED LINING", 0)
        self.press("a")
        self.advance_text()
        self.expect("INNER POCKET", 0)

    def take_photo(self, slot, remove=True):
        self.open_jacket_flap(slot)
        self.press("a")
        self.expect("POOL PHOTO", 0)
        self.capture("nested-photo")
        self.press("a")
        self.expect("PHOTO REVERSE", 0)
        self.press("select")
        self.expect("WED, NOT THURS.", 13)
        self.capture("photo-transcript")
        self.advance_text()
        self.press("a")
        self.choose("REPLACE PHOTO")
        self.expect("A LOOK AT PHOTO", 16)
        if not remove:
            self.expect("SEL CLOSE", 17)
            self.press("select")
            self.expect("A OPEN CLOSED FLAP", 16)
            self.press("b")
            return
        # Reopen the same flap and take the physical photograph.
        self.press("a")
        self.expect("POOL PHOTO", 0)
        self.press("a")
        self.press("a")
        self.choose("KEEP THE PHOTO")
        self.expect("THE PHOTOGRAPH IS", 13)
        self.advance_text()
        self.expect("IS EMPTY.", 13)
        self.press("b")

    def operate_rack(self, day):
        rows = self.screen()
        ticket = int(rows[0][17:19])
        selected, count = map(int, rows[16][1:4].split("/"))
        assert selected == 0
        if "CHECK IN / NO." in rows[0]:
            if self.route == "connection" and (day, ticket) == (1, 12):
                self.press("select")
                self.expect("BURGUNDY BAG", 0)
                self.press("select")
                self.expect("A CLOSE ZIPPER", 16)
                self.press("b")
                self.press("select")
                self.expect("A CLOSE ZIPPER", 16)
                self.press("b")
                self.press("b")
                self.press("a")
                self.advance_text()
                self.choose("TAKE THE BAGS")
                self.advance_text()
                self.expect("CHECK IN / NO.", 0)
                self.press("select")
                self.expect("A LIFT THE STRAP", 16)
                self.press("select")
                self.resume_from_sram()
                self.press("a")
                self.advance_text()
                self.choose("TAKE THE BAGS")
                self.advance_text()
                self.expect("CHECK IN / NO.", 0)
                self.press("select")
                self.expect("A LIFT THE STRAP", 16)
                self.press("select")
                self.press("b")
            separate_coats = self.route == "connection" and (day, ticket) == (1, 12)
            if separate_coats:
                positions = (1, 0, 5, 9)
            for index in range(count):
                if separate_coats:
                    self.rack_focus(positions[index])
                cells, cursor = self.rack()
                assert cells[cursor] == "--"
                self.press("a")
            if separate_coats:
                cells, _ = self.rack()
                assert tuple(cells[slot] for slot in positions) == ("BG", "BL", "EC", "14")
                self.capture("ella-staged-intake")
                self.rack_focus(positions[0])
                self.expect("PENDING CHECK IN", 15)
                self.press("select")
                self.expect("BAG INTERIOR", 0)
                self.expect("A CLOSE ZIPPER", 16)
                self.press("b")
                self.press("b")
                assert self.rack()[0][positions[-1]] == "--"
                self.expect("3/4 SELECTED", 16)
                self.press("a")
            if (day, ticket) == (1, 12):
                self.expect("PAIR APART / OK" if separate_coats else "PAIR TOGETHER / OK", 1)
        else:
            wanted = CLAIMS[(day, ticket)]
            cells, cursor = self.rack()
            assert len(wanted) == count
            slots = [cells.index(code) for code in wanted]
            assert cursor == min(slots), f"Pickup {ticket} should focus the first eligible hook"
            if self.route == "connection" and (day, ticket) == (8, 22):
                self.rack_focus(cells.index("BL"))
                self.press("a")
                self.expect("OUTSIDE THIS PICKUP", 16)
                assert self.rack()[0] == cells
                self.expect("A FIND", 17)
                self.press("a")
                assert self.rack() == (cells, slots[0])
                self.expect("0/1 SELECTED", 16)
                self.press("select")
                self.expect("A LIFT THE STRAP", 16)
                self.press("select")
                self.expect("A CLOSE ZIPPER", 16)
                self.press("b")
            if self.audio is not None and (day, ticket) == (1, 14):
                self.audit_inspection_audio(cells.index("LT"))
            if self.route in ("photo", "photo-restored", "photo-read") and (day, ticket) == (1, 13):
                self.take_photo(slots[0], remove=self.route != "photo-read")
            if self.route in ("photo", "photo-restored", "photo-read") and (day, ticket) == (15, 33):
                self.open_jacket_flap(slots[0])
                if self.route == "photo":
                    self.expect("IS EMPTY.", 13)
                    self.capture("jacket-still-empty")
                else:
                    self.expect("A LOOK AT PHOTO", 16)
                    self.capture("photo-still-in-jacket")
                self.press("b")
            if (day, ticket) == (1, 16):
                assert sum(cell != "--" for cell in cells) == 10
                self.capture("day01-peak-rack")
                # Wrong tickets are rejected immediately. Undo still works for a valid pick.
                self.rack_focus(cells.index("BG"))
                self.press("a")
                self.expect("DIFFERENT TICKET", 16)
                assert "HAND THEM BACK" not in self.screen()[1]
                self.rack_focus(slots[0])
                self.press("a")
                self.expect("MOVE TO NEXT *", 1)
                self.expect("D-PAD MOVE", 17)
                self.press("a")
                self.expect("ALREADY PICKED", 16)
                if self.route == "connection":
                    self.expect("A FIND", 17)
                    self.press("a")
                    assert self.rack() == (cells, slots[1])
                    self.expect("1/2 SELECTED", 16)
                self.press("b")
                assert self.rack()[0] == cells
                self.expect("0/2 SELECTED", 16)
            for slot in slots:
                self.rack_focus(slot)
                row, column = 2 + slot // 4 * 3, slot % 4 * 5 + 3
                assert self.screen()[row][column] == "*"
                self.press("a")
        self.expect("A CONFIRM", 17)
        self.press("a")
        if "CHECK IN" in rows[0] and (day, ticket) == (1, 12):
            self.expect("NEXT TIME, COULD" if self.route == "connection" else "OH, TOGETHER.", 13)
        if self.route in ("photo", "photo-restored") and (day, ticket) == (1, 13) and "PICKUP" in rows[0]:
            self.expect("PHOTO IN YOUR BAG", 12)
            self.capture("jacket-decision")
            self.press("b")
            self.expect("1/1 SELECTED", 16)
            self.press("a")
            if self.route == "photo-restored":
                self.resume_from_sram()
                self.expect("A VERIFY A LOST SLIP", 14)
                self.press("a")
                self.advance_text()
                self.choose("CHECK THE REPAIR")
                self.advance_text()
                self.expect("PICKUP / NO.", 0)
                self.rack_focus(self.rack()[0].index("LJ"))
                self.press("a")
                self.press("a")
                self.expect("PHOTO IN YOUR BAG", 12)
            self.choose("RETURN WITH PHOTO" if self.route == "photo-restored" else "RETURN JACKET ONLY")
        if self.route == "photo" and (day, ticket) == (15, 33) and "PICKUP" in rows[0]:
            self.expect("PHOTO AT YOUR FLAT", 12)
            assert not any("RETURN WITH PHOTO" in row for row in self.screen())
            self.choose("RETURN JACKET ONLY")
        if self.route == "connection" and (day, ticket) == (8, 22) and "PICKUP" in rows[0]:
            self.expect("THE ZIP'S OPEN.", 14)
            self.resume_from_sram()
            self.expect("BURGUNDY TODAY.", 13)
            self.expect("THE ZIP'S OPEN.", 14)
            self.capture("resumed-blue-bag-reply")

    def ledger(self, expected):
        self.press("select")
        self.expect("COAT RACK", 0)
        cells, _ = self.rack()
        assert sorted(cell for cell in cells if cell != "--") == sorted(expected)
        for held in ("14", "LJ", "BL"):
            if held in expected:
                self.rack_focus(cells.index(held))
                self.expect("TO D", 15)
        self.press("b")

    def closing_step(self, rows):
        action = rows[14][2:].strip()
        if action == "SEND CRATE, LIGHTS":
            self.expect("CRATE LEAVES NOW", 16)
            return "SWITCH OFF LIGHTS"
        return action

    def read_closing_sheet(self, day):
        self.expect(f"D {day:02}", 0)
        quick = "A CLOSE UP AND LEAVE" in self.screen()[16]
        if quick:
            self.expect("DO EACH TASK", 15)
            assert day != 1 and self.screen()[12][17:19] == self.screen()[14][17:19] == "00"
        else:
            self.expect("A SIGN OFF", 16)
        if self.route == "donated" and day in (8, 29):
            self.expect("DONATION CRATE  01", 14)
            self.capture(f"day{day:02}-crate-count")
        if day == 1 or day == 71:
            self.capture(f"day{day:02}-closing-sheet")
        self.press("a")
        return quick

    def shift(self, day):
        self.expect(f"D {day:02}", 0)
        self.capture(f"day{day:02}-counter")
        steps = set()
        maintenance = {1: "WIPE THE COUNTER", 8: "STEADY THE HOOK", 15: "RELABEL THE TRAY"}[day]
        required = ROUTE_SCENES.get((self.route, day), {})
        seen = set()
        for _ in range(180):
            rows = self.screen()
            footer = rows[17].strip()
            if footer.startswith("A USE"):
                if "QUICK CLOSE" in steps:
                    assert steps == {"COUNT THE TICKETS", "QUICK CLOSE"}
                else:
                    assert {"COUNT THE TICKETS", maintenance, "REVIEW THE RACK", "SWITCH OFF LIGHTS", "GO HOME"} <= steps
                assert required.keys() <= seen, f"Unseen dialogue on day {day}: {required.keys() - seen}"
                self.capture(f"day{day:02}-home")
                return
            if footer.startswith("A CHOOSE"):
                title = rows[12].strip()
                if self.route == "restraint" and title == "VERIFY LOST TICKET":
                    self.expect("SELECT READ SLIP", 16)
                    self.press("select")
                    self.expect("CHECK IN SLIP", 0)
                    self.expect("LEATHER JACKET", 3)
                    self.expect("13", 6)
                    self.expect("BY    REGULAR", 10)
                    self.expect("B BACK", 17)
                    self.capture("jacket-slip")
                    self.press("a")
                    self.expect("CHECK IN SLIP", 0)
                    self.press("b")
                    self.expect(">CHECK THE REPAIR", 13)
                self.choose(ROUTE_CHOICES.get((self.route, day, title), MENUS[title]))
                if self.route == "early" and title == "ELLA / AT THE RACK":
                    self.resume_from_sram()
                    self.expect("I THOUGHT YOU'D", 13)
            elif "CHECK IN / NO." in rows[0] or "PICKUP / NO." in rows[0]:
                self.operate_rack(day)
            elif "CLOSING SHEET" in rows[0]:
                if self.read_closing_sheet(day): steps.add("QUICK CLOSE")
            elif footer.startswith("SEL RACK"):
                if rows[12].strip() == "CLOSING":
                    steps.add(self.closing_step(rows))
                    if day == 15 and rows[14][2:].strip() == "COUNT THE TICKETS":
                        self.ledger(("14",))
                    if self.audio is not None and day == 1 and rows[14][2:].strip() == "COUNT THE TICKETS":
                        masks, audible, _ = self.audio.record(self.machine, "closing", 280)
                        assert audible and any(mask & 4 for mask in masks[:40])
                        assert all(mask & 6 == 0 for mask in masks[175:])
                elif self.audio is not None and day == 1 and rows[15].strip() == "FLOWER BOY" and "doorway" not in self.audio.scenes:
                    _, audible, envelopes = self.audio.record(self.machine, "doorway", 45, button="a")
                    assert audible and 0x31 in envelopes
                    continue
                self.press("a")
            elif footer in ("A CONTINUE", "A MORE"):
                for line in rows[13:17]:
                    line = line.strip()
                    if line == "TEA FOR YOU, REN.":
                        assert self.route in ("early", "connection")
                    if line == "I THOUGHT YOU'D":
                        assert self.route == "early"
                    if line in required and line not in seen:
                        self.capture(required[line])
                        seen.add(line)
                self.press("a")
                if self.route == "early" and rows[13].strip() == "I THOUGHT YOU'D":
                    self.expect("COULD YOU GIVE ME", 13)
                    self.resume_from_sram(interrupt_latest=True)
                    self.expect("I THOUGHT YOU'D", 13)
                    self.press("a")
                    self.resume_from_sram()
                    self.expect("COULD YOU GIVE ME", 13)
                elif self.route == "early" and rows[13].strip() == "COULD YOU GIVE ME":
                    self.resume_from_sram()
                    self.expect("A HANDLE A PICKUP", 14)
            else:
                raise AssertionError(f"Unknown screen during day {day}")
        raise AssertionError(f"Day {day} did not reach home")

    def home_action(self, action):
        rows = self.screen()
        actions = [rows[12 + i // 2][1 + i % 2 * 10:10 + i % 2 * 10].strip() for i in range(8)]
        cursor = next(i for i in range(8) if rows[12 + i // 2][i % 2 * 10] == ">")
        names = {action, "BELONGING", "ITEMS"} if action == "BELONGINGS" else {action}
        if action == "NOTES":
            names.add("NOTES NEW")
        target = next(i for i, name in enumerate(actions) if name in names)
        for _ in range((target // 2 - cursor // 2) % 4):
            self.press("down")
        if target % 2 != cursor % 2:
            self.press("right")
        self.press("a")

    def flat_notes(self):
        self.expect("FLAT / NOTES", 0)
        return [row[2:].strip() for row in self.screen()[6:17] if row.strip()]

    def read_flat_note(self, title, excerpt, capture=None):
        titles = self.flat_notes()
        cursor = next(i for i, row in enumerate(self.screen()[6:17]) if row[1] == ">")
        target = titles.index(title)
        for _ in range(abs(cursor - target)):
            self.press("down" if target > cursor else "up")
        self.press("a")
        self.expect(title, 6)
        self.expect(excerpt, 9)
        if capture:
            self.capture(capture)
        self.press("b")
        self.expect(">" + title, 6 + target)

    def belongings(self):
        rows = self.screen()
        assert rows[0].strip() in ("FLAT / BELONGINGS", "FLAT / MOVE  * FITS")
        if rows[12].strip() == "THE EMPTY BOX":
            return ["--"] * 14, None
        codes = dict(zip(
            ("RED BAG", "HOLDALL", "ROSE", "JACKET", "PHOTO", "LIGHTER", "FLOWERS", "GLASS",
             "ELLA'S", "WORK", "SLICKER", "BOUQUET", "BROLLY", "NET BAG", "SCARF", "HELMET",
             "TOOLS", "KEYS", "STUB", "AMBER", "COAT", "TIN", "GLOVES", "BIRDS", "BROOCH",
             "LENSES", "CAMERA", "BELL", "MAP", "PUNCH", "THERMOS", "TAPE", "BUTTONS", "THIMBLE",
             "REN'S", "ENAMEL", "CHIPPED", "BOOTS", "SAL'S", "MIN'S"),
            "BG BL 14 LJ PH LT FL PK EC WC RC BQ UM NT SC BH TC HK ST AE LC BT WG HB GB BN FC BB RM TP TH CS BU TM RN KM LM VB SL MN".split(),
        ))
        positions, cursor = [], None
        for slot in range(14):
            x = 10 if slot >= 10 else 0
            row = rows[3 + slot] if slot < 6 else rows[11 + (slot - 6) % 4]
            name_x = 12 if slot < 6 else x + 2
            name = row[name_x:name_x + 7].strip()
            positions.append(codes[name] if name else "--")
            if row[x] == ">":
                cursor = slot
        assert cursor is not None
        return positions, cursor

    def belonging_focus(self, position):
        _, cursor = self.belongings()
        assert cursor is not None
        if position < 6 and cursor >= 6:
            for _ in range(4 - (cursor - 6) % 4):
                self.press("down")
            cursor = 0
        elif position >= 6 and cursor < 6:
            self.press("right" if position >= 10 else "left")
            cursor = 10 if position >= 10 else 6
        elif position >= 6 and (cursor >= 10) != (position >= 10):
            self.press("right")
            cursor += 4 if position >= 10 else -4
        for _ in range(abs(position - cursor)):
            self.press("down" if position > cursor else "up")
        assert self.belongings()[1] == position

    def place_ornament(self):
        self.home_action("BELONGINGS")
        positions, _ = self.belongings()
        stored = positions.index("PK")
        assert 6 <= stored < 10
        self.belonging_focus(stored)
        self.press("select")
        self.expect("PINK ORNAMENT", 0)
        self.capture("ornament-inspection")
        self.press("right")
        self.expect("ORNAMENT BASE", 0)
        self.press("b")
        self.press("a")
        self.belonging_focus(0)
        self.press("a")
        assert self.belongings()[0].count("PK") == 1
        assert self.belongings()[0][0] == "PK"
        self.press("b")

    def place_umbrella(self):
        self.home_action("BELONGINGS")
        stored = self.belongings()[0].index("UM")
        assert 6 <= stored < 10
        self.belonging_focus(stored)
        self.press("select")
        self.expect("FOLDING UMBRELLA", 0)
        self.capture("umbrella-inspection")
        self.press("b")
        self.press("a")
        self.belonging_focus(3)
        self.press("a")
        assert self.belongings()[0][3] == "UM"
        assert self.belongings()[0].count("UM") == 1
        self.capture("umbrella-on-hook")
        self.press("b")

    def tune_radio(self, station):
        self.home_action("RADIO")
        assert any("TUNE THE RADIO" in row for row in self.screen()[11:13])
        self.choose(station)

    def audit_home_audio(self):
        masks, audible, _ = self.audio.record(self.machine, "home-silence", 65)
        assert not any(masks) and audible == 0
        self.home_action("MAKE TEA")
        masks, audible, _ = self.audio.record(self.machine, "home-kettle", 42)
        assert audible and any(mask & 2 for mask in masks)
        self.advance_text()
        self.tune_radio("NIGHT SERVICE")
        self.expect("THE FERRY LEAVES", 13)
        masks, audible, _ = self.audio.record(self.machine, "home-radio", 448)
        assert audible and any(mask & 1 for mask in masks) and all(mask & 4 == 0 for mask in masks)
        self.advance_text()
        self.tune_radio("HARBOR FORECAST")
        self.expect("EAST WIND AT FIVE.", 13)
        self.advance_text()
        self.machine.tick(20, True, False)
        masks, audible, _ = self.audio.record(self.machine, "harbor-forecast", 448)
        assert audible and all(any(mask & channel for mask in masks) for channel in (1, 2, 4, 8))
        assert 0 < sum(bool(mask & 2) for mask in masks) <= 25
        self.home_action("LOOK OUT")
        self.expect("VESPER / DAWN", 0)
        masks, audible, _ = self.audio.record(self.machine, "dawn-with-radio-paused", 45)
        assert not any(masks) and audible == 0
        self.press("b")
        masks, audible, _ = self.audio.record(self.machine, "forecast-after-dawn", 140)
        assert audible and any(mask & 4 for mask in masks)
        self.tune_radio("BETWEEN STATIONS")
        self.expect("A VOICE BREAKS UP.", 13)
        self.resume_from_sram()
        masks, audible, _ = self.audio.record(self.machine, "radio-interference-after-reload", 448)
        assert audible and sum(bool(mask & 8) for mask in masks) > 100
        assert 0 < sum(bool(mask & 1) for mask in masks) < 20
        assert not any(mask & 6 for mask in masks)
        self.tune_radio("OFF")
        self.advance_text()
        self.machine.tick(30, True, False)
        masks, audible, _ = self.audio.record(self.machine, "home-radio-off", 40)
        assert not any(masks) and audible == 0

    def finish_handoffs(self, *items):
        self.home_action("SLEEP")
        self.expect("PACK THE PROMISED", 13)
        self.advance_text()
        self.home_action("BELONGINGS")
        for code in items:
            anchor, _, _ = HANDOFF_ITEMS[code]
            assert self.belongings()[0][anchor] == code
            self.belonging_focus(anchor)
            self.expect("START PACK", 17)
            self.press("start")
            positions, cursor = self.belongings()
            assert positions[anchor] == "--"
            assert positions[10:].count(code) == 1
            assert cursor == positions.index(code)
        self.press("b")
        self.home_action("SLEEP")
        self.advance_text()
        self.expect("MORNING HANDOFF", 13)
        self.resume_from_sram()
        self.expect("MORNING HANDOFF", 13)
        if self.route == "recorded":
            self.resume_from_sram(interrupt_latest=True)
            self.expect("VESPER / HOME", 0)
            self.home_action("BELONGINGS")
            positions, _ = self.belongings()
            assert positions[0] == "--"
            assert positions[10:].count("PK") == 1
            self.press("b")
            self.home_action("SLEEP")
            self.advance_text()
            self.expect("MORNING HANDOFF", 13)
        for index, code in enumerate(items):
            _, name, reply = HANDOFF_ITEMS[code]
            if index:
                self.resume_from_sram()
            self.expect("MORNING HANDOFF", 13)
            self.expect(name, 14)
            self.capture("dawn-handoff" if len(items) == 1 else f"dawn-handoff-{code.lower()}")
            self.press("a")
            self.expect(reply, 13)
            if index + 1 < len(items):
                self.advance_text()
            elif self.route == "recorded":
                # Power off after the return committed, while the recipient is still speaking.
                self.resume_from_sram()
            else:
                self.press("a")

    def run(self):
        assert "RETURN TO WORK" not in self.screen()[15]
        self.capture("title")
        if self.audio is not None:
            masks, audible, _ = self.audio.record(self.machine, "title-ambience", 120)
            assert audible and any(mask & 8 for mask in masks) and all(mask & 7 == 0 for mask in masks)
        self.begin_shift()
        if self.audio is not None:
            masks, audible, _ = self.audio.record(self.machine, "club", 448)
            assert audible and all(any(mask & (1 << bit) for mask in masks) for bit in range(4))
            masks, audible, _ = self.audio.record(self.machine, "through-the-ceiling-full", 1792)
            assert audible and max(mask.bit_count() for mask in masks) == 4
        self.shift(1)
        if self.route == "restraint":
            self.home_action("NOTES")
            assert self.flat_notes() == ["REVIEW REMINDER"]
            self.read_flat_note("REVIEW REMINDER", "SEVEN DAYS, THEN")
            self.press("b")
            self.home_action("TICKETS")
            self.expect("TICKET HISTORY", 0)
            self.press("b")
        if self.route in ("early", "concealed"):
            self.place_ornament()
        if self.route in ("photo-restored", "photo-read"):
            self.resume_from_sram()
            self.home_action("BELONGINGS")
            assert "PH" not in self.belongings()[0]
            self.press("b")
        if self.route == "photo":
            self.home_action("BELONGINGS")
            self.belonging_focus(self.belongings()[0].index("PH"))
            self.press("a")
            self.belonging_focus(5)
            self.press("a")
            assert self.belongings()[0][5] == "PH"
            self.press("b")
        if self.audio is not None:
            self.audit_home_audio()
        else:
            self.home_action("MAKE TEA")
            self.advance_text()
        self.home_action("SLEEP")
        self.enter_shift(8)
        self.ledger({
            "early": ("14", "LJ"), "concealed": ("14",)
        }.get(self.route, ("14", "PK")))
        self.shift(8)
        if self.route in ("recorded", "connection"):
            self.place_ornament()
            if self.route == "connection":
                self.place_umbrella()
            self.resume_from_sram()
            self.home_action("BELONGINGS")
            assert self.belongings()[0][0] == "PK"
            if self.route == "connection":
                assert self.belongings()[0][3] == "UM"
            self.press("b")
            self.home_action("LOOK OUT")
            if "VESPER / DAWN" in self.screen()[0]:
                if self.stack is not None:
                    self.machine.tick(960, True, False)
                self.capture("dawn-window")
                self.press("a")
            self.expect("THE LIGHT MOVES", 13)
            self.capture("pink-window")
            self.advance_text()
        if self.route == "donated":
            self.home_action("BELONGINGS")
            assert "PK" not in self.belongings()[0]
            self.press("b")
        self.home_action("SLEEP")
        self.enter_shift(15)
        extra = {
            "restraint": ("PK",), "early": ("LJ",), "photo": ("PK",),
            "photo-restored": ("PK",), "photo-read": ("PK",)
        }
        self.ledger(("14", "BL") + extra.get(self.route, ()))
        self.shift(15)
        if self.route in ("early", "connection"):
            self.home_action("NOTES")
            assert self.flat_notes() == ["REVIEW REMINDER", "ELLA'S WORDS"]
            self.read_flat_note("ELLA'S WORDS", "LET HER FINISH.")
            self.press("b")
        if self.route == "concealed":
            self.resume_from_sram()
            self.home_action("BELONGINGS")
            assert self.belongings()[0][0] == "PK"
            self.press("b")
        if self.route in ("recorded", "early"):
            self.finish_handoffs("PK")
        elif self.route == "photo":
            self.finish_handoffs("PH")
        elif self.route == "connection":
            self.finish_handoffs("PK", "UM")
        else:
            self.home_action("SLEEP")
        line, caption = {
            "recorded": ("WHERE THE PINK", "BLUE ON THE WALL"),
            "connection": ("WHERE THE PINK", "BLUE ON THE WALL"),
            "concealed": ("PINK MOVES OVER", "PINK AT THE SILL"),
            "donated": ("THE TAPE FROM THE", "TAPE ON YOUR CUFF"),
        }.get(self.route, ("ON THE WALL,", "THE USUAL BLUE"))
        self.expect(line, 13)
        self.capture("ending")
        self.resume_from_sram()
        self.expect(line, 13)
        self.advance_text()
        self.expect(caption, 12)
        self.expect("CHAPTER COMPLETE", 13)
        self.capture("complete")
        self.resume_from_sram()
        self.expect(caption, 12)
        self.expect("CHAPTER COMPLETE", 13)
        if self.route == "concealed":
            self.press("up")
            self.expect(">STAY IN THE FLAT", 16)
            self.press("a")
            self.home_action("BELONGINGS")
            positions, _ = self.belongings()
            assert positions[0] == "PK"
            box = positions.index("--", 6, 10)
            self.belonging_focus(0)
            self.press("a")
            self.belonging_focus(box)
            self.press("a")
            assert self.belongings()[0][box] == "PK"
            self.press("b")
            self.press("b")
            self.expect("PINK PUT AWAY", 12)
            self.capture("ornament-put-away")
            self.resume_from_sram()
            self.expect("PINK PUT AWAY", 12)
        if self.route == "recorded":
            self.reject_future_save_version()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", nargs="?", type=Path, default=Path("build/nothing-left-to-claim.gbc"))
    parser.add_argument("--frames", type=Path, help="Optional directory for native framebuffer captures")
    parser.add_argument("--runtime", type=Path, help="Write native stack/WRAM and PCM evidence using the ROM's adjacent linker map")
    routes = (
        "restraint", "recorded", "early", "concealed", "donated", "photo", "photo-restored",
        "photo-read", "connection"
    )
    parser.add_argument("--route", choices=routes, help="Run a single route")
    args = parser.parse_args()

    layout = Layout.from_rom(args.rom) if args.runtime else None
    audio = AudioEvidence(args.runtime / "audio") if layout else None
    stacks = {}

    with tempfile.TemporaryDirectory(prefix="nltc-playthrough-") as scratch:
        for index, route in enumerate((args.route,) if args.route else routes):
            rom = Path(scratch) / f"{route}.gbc"
            shutil.copyfile(args.rom, rom)
            stack = StackWatermark(layout) if layout else None
            if stack is not None:
                stacks[route] = stack
            game = Game(rom, route, args.frames, stack, audio if index == 0 else None)
            try:
                game.run()
            except (AssertionError, KeyError, ValueError, StopIteration):
                print(f"{route} stopped at this native screen:\n" + "\n".join(game.screen()))
                game.capture("failure")
                raise
            finally:
                game.stop(save=False)
            print(f"Verified {route} route through all three shifts and SRAM reload")

    if layout:
        report(args.runtime, args.rom, layout, stacks, audio)


if __name__ == "__main__":
    main()
