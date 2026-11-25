"""Verify the standalone SRAM diagnostic across fresh PyBoy instances."""

import argparse
from pathlib import Path
import shutil
import tempfile

from pyboy import PyBoy


def boot(cart):
    game = PyBoy(str(cart), window="null", cgb=True, sound_emulated=False)
    game.tick(480, True, False)
    return game


def press(game, key, frames=60):
    game.button(key, delay=3)
    game.tick(frames, True, False)


def line(game, y):
    start = 0x9800 + 32 * y
    # The GBDK console's ASCII code is its tile index plus 32.
    return "".join(chr(tile + 32) for tile in game.memory[start:start + 20]).strip()


def capture(game, output, name):
    if output:
        output.mkdir(parents=True, exist_ok=True)
        game.screen.image.save(output / f"sram-{name}.png")


def verify(rom, output):
    with tempfile.TemporaryDirectory(prefix="nltc-sram-probe-") as scratch:
        cart = Path(scratch, "probe.gbc")
        shutil.copyfile(rom, cart)
        header = cart.read_bytes()
        assert len(header) == 32768
        assert (header[0x143], header[0x147], header[0x149]) == (0xC0, 0x1B, 0x02)
        save = cart.with_suffix(".gbc.ram")
        original = bytes([0xA5]) * 8192
        save.write_bytes(original)

        game = boot(cart)
        assert line(game, 5) == "BOOT PATTERN DIFFERS"
        capture(game, output, "boot")
        press(game, "a")
        press(game, "start")
        assert line(game, 11) == "WRITES ALL 8K BYTES"
        capture(game, output, "armed")
        press(game, "b")
        game.stop(save=True)
        assert save.read_bytes() == original

        game = boot(cart)
        press(game, "start")
        press(game, "a", 480)
        assert line(game, 5) == "WRITE VERIFY PASS" and line(game, 7) == "MISMATCHES: 0"
        capture(game, output, "written")
        game.stop(save=True)
        expected = bytes((0xA7 + (offset & 255) * 37 + (offset >> 8) * 53) & 255 for offset in range(8192))
        assert save.read_bytes() == expected

        game = boot(cart)
        assert line(game, 5) == "BOOT RETENTION PASS"
        capture(game, output, "booted")
        game.stop(save=True)
        assert save.read_bytes() == expected

        save.write_bytes(expected[:-1] + bytes([expected[-1] ^ 0xFF]))
        game = boot(cart)
        assert line(game, 5) == "BOOT PATTERN DIFFERS" and line(game, 7) == "MISMATCHES: 1"
        capture(game, output, "corrupted-byte")
        game.stop(save=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", nargs="?", type=Path, default=Path("build/sram-probe.gbc"))
    parser.add_argument("--frames", type=Path)
    args = parser.parse_args()
    verify(args.rom, args.frames)
    print("SRAM diagnostic passed read-only boot, canceled write, verified write, fresh boot retention, and final-byte corruption checks")


if __name__ == "__main__":
    main()
