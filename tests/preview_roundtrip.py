"""Exchange a real cartridge checkpoint between PyBoy and the Binjgb save tools."""

from pathlib import Path
from shutil import copyfile
from subprocess import run
from tempfile import TemporaryDirectory

from edge_cases import resume, slot_bytes
from playthrough import Game, SAVE_MAGIC, SAVE_OFFSETS


ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"


def main():
    with TemporaryDirectory(prefix="nltc-preview-save-") as scratch:
        rom = Path(scratch) / "outgoing.gbc"
        copyfile(BUILD / "nothing-left-to-claim.gbc", rom)
        game = Game(rom, "restraint", None)
        game.begin_shift()
        game.shift(1)
        game.home_action("SLEEP")
        game.expect("7 DAYS LATER", 12)
        outgoing = game.flush_sram()

        raw = bytearray(outgoing.read_bytes())
        first, second = SAVE_OFFSETS
        assert raw[first] == raw[second] == SAVE_MAGIC
        newest, previous = (second, first) if (raw[second + 3] - raw[first + 3]) % 256 == 1 else (first, second)
        length = raw[newest + 2] | raw[newest + 6] << 8
        invalid_payload = bytearray(raw[newest + 7:newest + 7 + length])
        invalid_payload[0] = 255  # Recompute the checksum around an impossible shift.
        replacement = slot_bytes(invalid_payload, raw[newest + 3], raw[newest + 1])
        raw[newest:newest + len(replacement)] = replacement
        recoverable = Path(scratch) / "recoverable.sav"
        recoverable.write_bytes(raw)
        raw[previous] = 0
        invalid = Path(scratch) / "invalid.sav"
        invalid.write_bytes(raw)

        restored_rom = Path(scratch) / "incoming.gbc"
        copyfile(rom, restored_rom)
        downloaded = restored_rom.with_suffix(".gbc.ram")
        run(["node", ROOT / "tests/preview_saves.cjs", BUILD / "preview", outgoing,
             recoverable, invalid, downloaded], check=True)

        restored = Game(restored_rom, "restraint", None)
        try:
            resume(restored)
            restored.enter_shift(8)
            restored.ledger(("14", "PK"))
        finally:
            restored.stop(save=False)
    print("Verified the PyBoy and Binjgb save round trip, corrupt checkpoint rejection, fallback, and browser restore")


if __name__ == "__main__":
    main()
