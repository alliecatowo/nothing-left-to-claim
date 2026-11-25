"""Drive the ticket journal with native controls and cold SRAM reloads."""

import argparse
from pathlib import Path
import shutil
import tempfile

from edge_cases import (
    HOME, NESTED, PHOTO, RAINCOAT, RETURNED, V7_TAIL, V8_OPTIONS, V8_RECEIPTS,
    resume, seed_sram, slot_bytes,
)
from playthrough import Game, SAVE_MAGIC, SAVE_OFFSETS, SHIFT_DATES


class LedgerGame(Game):
    def open_log(self):
        self.press("b")
        self.expect("TICKET HISTORY", 0)

    def detail(self, original, latest, state, hook=None):
        self.press("a")
        self.expect("TICKET DETAIL", 0)
        lines = self.screen()
        assert lines[6][16:18] == f"{original:02}"
        assert lines[7][16:18] == f"{latest:02}"
        assert lines[13][1:11].strip() == state
        if hook is not None:
            assert lines[9][16:18] == hook
        return int(lines[0][16:19])

    def operate_rack(self, day):
        rows = self.screen()
        first = day == 1 and "CHECK IN / NO." in rows[0] and rows[0][17:19] == "11"
        super().operate_rack(day)
        if not first:
            return
        self.advance_text()
        self.press("select")
        self.rack_focus(self.rack()[0].index("RC"))
        self.press("a")
        self.rack_focus(6)
        self.press("a")
        assert self.rack()[0][6] == "RC"
        self.press("b")
        self.open_log()
        assert self.detail(11, 11, "ON RACK", "B3") == 1
        self.capture("moved-hook")
        self.press("b")
        self.press("b")

    def opening_history(self):
        self.open_log()
        self.expect("SEL SHOW ON RACK", 2)
        self.press("select")
        self.expect("RACK TICKETS", 0)
        self.expect("SEL SHOW ALL", 2)
        active_receipts = {row[13:15] for row in self.screen()[5:16:2] if row.strip()}
        assert active_receipts == {"LJ", "14"}, active_receipts
        self.capture("only-active")
        self.press("a")
        self.expect("TICKET DETAIL", 0)
        self.expect("HELD", 13)
        self.press("b")
        self.expect("RACK TICKETS", 0)
        self.press("select")
        self.expect("TICKET HISTORY", 0)
        observed = {}
        for _ in range(11):
            self.press("a")
            rows = self.screen()
            self.expect("TICKET DETAIL", 0)
            ref = int(rows[0][16:19])
            observed[ref] = (
                rows[3][1:].strip(), int(rows[6][16:18]), int(rows[7][16:18]),
                rows[13][1:11].strip(), rows[9][16:18],
            )
            if observed[ref][3] == "MISSING":
                self.expect("MISSING ENTRY", 15)
                self.capture("false-record")
            self.press("b")
            self.press("down")
        self.press("b")
        assert len(observed) == 11
        assert observed[1] == ("RAINCOAT", 11, 11, "RETURNED", "B3")
        reissued = [row for row in observed.values() if row[0] == "ASH-ROSE 014"]
        assert len(reissued) == 1 and reissued[0][1:4] == (12, 61, "HELD")
        raincoats = [(row[1], row[3]) for row in observed.values() if row[0] == "RAINCOAT"]
        assert sorted(raincoats) == [(11, "RETURNED"), (16, "RETURNED")]
        assert any(row[:4] == ("PINK ORNAMENT", 15, 15, "MISSING") for row in observed.values())

    def damaged_receipt_falls_back(self):
        path = self.flush_sram()
        data = bytearray(path.read_bytes())
        a, b = SAVE_OFFSETS
        assert data[a] == data[b] == SAVE_MAGIC
        newest = b if (data[b + 3] - data[a + 3]) % 256 == 1 else a
        assert data[newest + 1] == 8
        length = data[newest + 2] | data[newest + 6] << 8
        serial = data[newest + 3]
        latest = bytearray(data[newest + 7:newest + 7 + length])
        # Redirect the raincoat to the burgundy bag's receipt while keeping
        # a valid CRC. The earlier copy still contains a coherent journal.
        latest[8 + 9 * 10 + 8] = 2
        original = slot_bytes(latest, serial, 8)
        data[newest:newest + len(original)] = original
        path.write_bytes(data)
        self.boot()
        self.expect(">RETURN TO WORK", 15)
        self.press("a")
        self.enter_shift(8)
        self.opening_history()

    def run(self):
        self.begin_shift()
        self.open_log()
        self.expect("NO RECEIPTS YET.", 7)
        self.press("select")
        self.expect("NO RACK RECEIPTS.", 7)
        self.press("b")
        self.shift(1)
        self.home_action("SLEEP")
        self.enter_shift(8)
        self.opening_history()
        self.resume_from_sram()
        self.opening_history()
        self.damaged_receipt_falls_back()


def full_journal(ticket):
    count = 176
    data = bytearray(V8_RECEIPTS + 1 + count * 9 + V7_TAIL)
    data[:8] = bytes((SHIFT_DATES.index(365), 0, HOME, 0, 0, 0, 1, 1))
    data[8 + PHOTO * 9] = NESTED
    item = 8 + RAINCOAT * 9
    previous = count - 4
    data[item:item + 9] = bytes((RETURNED, ticket, previous, 0, 0, 0, 2, 2, previous))
    data[V8_OPTIONS + 5] = 2
    data[V8_RECEIPTS] = count
    for i in range(previous):
        p = V8_RECEIPTS + 1 + 9 * i
        data[p:p + 9] = bytes((RAINCOAT, ticket, i + 1, 2, 1, 7, i + 1, ticket, 2))
    # End the largest possible payload with each new item and its observation.
    # The final item is still on hold across the 9-bit calendar boundary.
    day_low, review_low = 365 & 255, 372 & 255
    for i, which in enumerate(range(40, 44), previous):
        held = which == 43
        place, hook = (16, 16) if held else (RETURNED, 1)
        p = 8 + 9 * which
        basis = 16 | (1 | 32 if held else 0)
        data[p:p + 9] = bytes((place, ticket, day_low, review_low if held else 0,
                                basis, 1, 13, 13, i + 1))
        p = V8_RECEIPTS + 1 + 9 * i
        status = 64 | 128 | (1 if held else 7)
        data[p:p + 9] = bytes((which, ticket, day_low, 13, hook, status, day_low, ticket, 13))
    data[-5:] = bytes((8 | 16 | 32 | 64, 8, 0x55, 1, 3))  # Bus, band, five post choices, both skills.
    return data


def start_music_save(game):
    game.press("start")
    for _ in range(8):
        if any(">MUSIC" in row for row in game.screen()):
            break
        game.press("down")
    else:
        raise AssertionError("No music option on pause screen")
    game.machine.button("a", delay=3)


def wait_for_partial_write(game, first, last):
    target = 0xA000 + SAVE_OFFSETS[1]
    memory = game.machine.memory
    for _ in range(60):
        game.machine.tick(1, True, False)
        if memory[target] == 0 and memory[first] == 11 and memory[last] == 22:
            return
    raise AssertionError("No partial replacement of the full journal observed")


def interrupted_full_journal(rom):
    active, stale = full_journal(11), full_journal(22)
    original = slot_bytes(active, 9, 8)
    seed_sram(rom, original, slot_bytes(stale, 8, 8))
    battery = rom.with_suffix(".gbc.ram")
    # Put a distinctive pattern outside both slots to detect unintended writes.
    tail = bytes(range(256)) * 8
    battery.write_bytes(battery.read_bytes()[:0x1800] + tail)
    game = Game(rom, "full-journal", None)
    game.settle_frames = 50
    resume(game)
    first = 0xA000 + SAVE_OFFSETS[1] + 7 + V8_RECEIPTS + 2
    last = first + 9 * 175
    start_music_save(game)
    wait_for_partial_write(game, first, last)
    # Cut emulator power with the first new receipt written and the last old
    # one still on the cartridge. No manual edits to either slot follow.
    cut = game.flush_sram().read_bytes()
    assert cut[:len(original)] == original and cut[SAVE_OFFSETS[1]] == 0
    assert cut[0x1800:] == tail
    # On the retry, inject a fault in a row already read back. The final
    # whole-slot CRC must leave that slot uncommitted.
    next_row = next(i for i in range(176) if cut[first - 0xA000 + 9 * i] == 22)
    game.boot()
    resume(game)
    start_music_save(game)
    wait_for_partial_write(game, first + 9 * next_row, last)
    game.machine.memory[first] = 77
    game.machine.tick(80, True, False)
    damaged = game.flush_sram().read_bytes()
    assert damaged[first - 0xA000] == 77 and damaged[SAVE_OFFSETS[1]] == 0
    assert damaged[:len(original)] == original
    game.boot()
    resume(game)
    game.toggle_music()
    restored = game.flush_sram().read_bytes()
    active[6] = 0
    committed = slot_bytes(active, 10, 8)
    assert len(active) == 2006
    assert restored[:len(original)] == original and restored[0x1800:] == tail
    assert restored[SAVE_OFFSETS[1]:SAVE_OFFSETS[1] + len(committed)] == committed
    game.boot()
    resume(game)
    game.expect("365", 0)
    game.home_action("TICKETS")
    game.press("a")
    game.expect("TEST PRESSING", 3)
    game.expect("D4", 9)
    game.expect("HELD", 13)
    game.expect("372", 14)
    game.press("b")
    game.press("b")
    game.home_action("NOTES")
    game.expect(">JUNE'S SET LIST", 6)
    game.stop(save=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path, nargs="?", default=Path("build/nothing-left-to-claim.gbc"))
    parser.add_argument("--frames", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="nltc-ledger-") as folder:
        rom = Path(folder) / "journal.gbc"
        shutil.copyfile(args.rom, rom)
        game = LedgerGame(rom, "ledger", args.frames)
        game.route = "early"
        try:
            game.run()
        except (AssertionError, KeyError, ValueError, StopIteration):
            print("Ledger route stopped at:\n" + "\n".join(game.screen()))
            game.capture("failure")
            raise
        finally:
            game.stop(save=False)
        print("Verified ticket journal, hook history, split ticket, and public missing entry across cold reload and invalid receipt fallback")
        interrupted_full_journal(rom)
        print("Verified real mid-write power loss, rejected write fault, and a byte-exact 176-receipt checkpoint")


if __name__ == "__main__":
    main()
