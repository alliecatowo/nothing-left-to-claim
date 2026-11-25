"""Practice on paper and use both techniques on live, movable and held items."""
import argparse
from pathlib import Path
import shutil
import tempfile

from edge_cases import V6_OPTIONS, V8_OPTIONS, newest_payload, resume, seed_sram, slot_bytes
from playthrough import CLAIMS, Game

ROOT = Path(__file__).resolve().parents[1]


class WorkbookGame(Game):
    def open_book(self):
        self.press("start")
        self.press("up")
        self.expect(">REN'S WORKBOOK", 14)
        self.press("a")
        self.expect("REN'S WORKBOOK", 0)

    def close_book(self):
        self.press("b")
        self.expect("PAUSED", 1)
        self.press("b")

    def learn_trace(self):
        self.press("a")
        self.expect("TICKET 08", 3)
        self.press("a")
        self.expect("LOOK AT THE MOVE", 13)
        self.press("down")
        self.press("a")
        self.expect("IN MY HANDS", 3)
        self.press("b")
        self.expect("IN MY HANDS", 7)

    def learn_gather(self):
        self.press("down")
        self.expect("READY TO TRY", 10)
        self.press("a")
        self.press("down")
        self.press("a")
        self.expect("READ THE DIGITS", 13)
        self.press("up")
        self.press("a")
        self.expect("ONE MORE TO FIND", 13)
        self.capture("marking-stubs")
        self.press("up")
        self.press("a")
        self.expect("IN MY HANDS", 3)
        self.press("b")
        self.expect("IN MY HANDS", 10)

    def use_trace(self):
        self.press("b")
        self.press("a")
        self.expect("RAINCOAT", 3)
        self.expect("SEL HOOK", 17)
        self.press("select")
        self.expect("COAT RACK", 0)
        self.expect("B TO TICKET DETAIL", 1)
        cells, hook = self.rack()
        assert cells[hook] == "RC"
        self.press("a")
        self.rack_focus(6)
        self.press("a")
        self.press("b")
        self.expect("TICKET DETAIL", 0)
        self.expect("B3", 9)
        self.press("select")
        assert self.rack()[1] == 6
        self.press("b")
        self.press("b")
        self.press("b")

    def operate_rack(self, day):
        rows = self.screen()
        ticket = int(rows[0][17:19])
        if "PICKUP" in rows[0] and len(CLAIMS[(day, ticket)]) > 1:
            expected = set(CLAIMS[(day, ticket)])
            self.press("a")
            self.expect("GATHER THIS SLIP", 1)
            self.expect("A GATHER", 17)
            self.press("a")
            self.expect("A CONFIRM", 17)
            self.expect(f"{len(expected)}/{len(expected)} SELECTED", 16)
            cells, _ = self.rack()
            marked = {cells[i] for i in range(16) if self.screen()[2 + i // 4 * 3][i % 4 * 5 + 3] == "+"}
            assert marked == expected
            if ticket == 12:
                assert "14" in cells and "14" not in marked
                self.capture("hold-stays")
            self.press("b")
            self.expect(f"{len(expected)-1}/{len(expected)} SELECTED", 16)
            self.press("a")
            self.expect("A CONFIRM", 17)
            self.press("a")
            return
        super().operate_rack(day)
        if "CHECK IN" not in rows[0] or ticket not in (11, 12):
            return
        self.advance_text()
        self.open_book()
        if ticket == 11:
            self.learn_trace()
        else:
            self.learn_gather()
        self.close_book()
        if ticket == 11:
            self.use_trace()

    def complete_opening(self):
        self.begin_shift()
        self.open_book()
        self.expect("FOR LATER", 7)
        self.press("a")
        self.expect("REN'S WORKBOOK", 0)
        self.close_book()
        self.shift(1)
        self.resume_from_sram()
        self.home_action("NOTES")
        self.press("select")
        self.expect("IN MY HANDS", 7)
        self.expect("IN MY HANDS", 10)
        self.press("b")
        self.expect("FLAT / NOTES", 0)
        self.press("b")
        self.home_action("TICKETS")
        self.press("select")
        self.press("a")
        assert "SEL HOOK" not in self.screen()[17]
        self.press("select")
        self.expect("TICKET DETAIL", 0)


def migrate_sample(rom, frames):
    sample = ROOT / "preview-saves/day99.sav"
    version, old = newest_payload(sample)
    assert version == 6
    shutil.copyfile(sample, rom.with_suffix(".gbc.ram"))
    game = WorkbookGame(rom, "migration", frames)
    resume(game)
    game.open_book()
    game.learn_trace()
    version, new = newest_payload(game.flush_sram())
    assert version == 8
    assert new == old[:V6_OPTIONS] + bytes(V8_OPTIONS - V6_OPTIONS) + old[V6_OPTIONS:] + bytes((0, 0, 1))
    # A new slot with a good checksum and impossible skill bits must lose
    # to the preceding valid slot, including its original annual calendar.
    bad = new[:-1] + bytes((4,))
    seed_sram(rom, slot_bytes(new, 8, 8), slot_bytes(bad, 9, 8))
    game.boot()
    resume(game)
    game.open_book()
    game.expect("IN MY HANDS", 7)
    game.stop(False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    parser.add_argument("--frames", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="nltc-workbook-") as d:
        rom = Path(d) / "workbook.gbc"
        shutil.copyfile(args.rom, rom)
        game = WorkbookGame(rom, "workbook", args.frames)
        try:
            game.complete_opening()
        except AssertionError:
            print("\n".join(game.screen()))
            raise
        finally:
            game.stop(False)
        migrate_sample(rom, args.frames)
    print("Verified both lessons, real hook tracing and gathering, a held item, old Day 99 SRAM and invalid skill fallback")


if __name__ == "__main__":
    main()
