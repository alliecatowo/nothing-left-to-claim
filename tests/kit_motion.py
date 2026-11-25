"""Revisit the shipped Day 99 checkpoint and hold Kit's first line in both motion modes."""

import argparse
from pathlib import Path
import shutil
import tempfile

from edge_cases import resume
from playthrough import Game
from portrait_capture import watch_turn
from hardware.runtime import map_symbol


def capture(game, output, name):
    image = game.machine.screen.image.copy()
    if output:
        output.mkdir(parents=True, exist_ok=True)
        image.save(output / f"{name}.png")
    return image.crop((0, 8, 160, 96)).tobytes()


def play(rom, calm, output, lcd_off):
    game = Game(rom, "kit", None)
    try:
        resume(game)
        game.expect("D 99", 0)
        game.press("a")
        game.expect("CHECK IN ITEMS", 14)
        game.expect("KIT", 15)
        if calm:
            game.press("start")
            game.press("down")
            game.press("down")
            game.expect(">SCENE MOTION", 7)
            game.press("a")
            game.expect("CALM", 7)
            game.press("b")
        waiting = capture(game, output, "mugs")
        def unexpected_blank(_):
            raise AssertionError("Automatic portrait motion called display_off()")
        game.machine.hook_register(0, lcd_off, unexpected_blank, None)
        watch_turn(game, 180, True, not calm)
        game.machine.hook_deregister(0, lcd_off)
        game.expect("CHECK IN ITEMS", 14)
        glance = capture(game, output, "mug-glance")
        assert (waiting == glance) == calm, "The wide counter shot should follow Scene motion"
        game.press("a")
        game.expect("KIT", 12)
        opened = capture(game, output, "speaking")
        game.machine.hook_register(0, lcd_off, unexpected_blank, None)
        watch_turn(game, 150, False, not calm)
        game.machine.hook_deregister(0, lcd_off)
        game.expect("TEA FOR THE DOOR.", 13)
        held = capture(game, output, "held")
        assert (opened == held) == calm, "Full and Calm should give different motion"
        game.machine.tick(180, True, False)
        game.wait_display()
        assert held == capture(game, None, "settled"), "The portrait should settle"
        game.press("a")
        game.expect("CHECK IN / NO.", 0)
    finally:
        game.stop(False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    parser.add_argument("--frames", type=Path)
    args = parser.parse_args()
    # The short-form aslink map truncates public names to nine characters.
    lcd_off = map_symbol(args.rom.with_suffix(".map").read_text(), "_display_")
    sample = Path(__file__).resolve().parents[1] / "preview-saves/day99.sav"
    with tempfile.TemporaryDirectory() as directory:
        rom = Path(directory) / "day99.gbc"
        shutil.copyfile(args.rom, rom)
        for calm in (False, True):
            shutil.copyfile(sample, rom.with_suffix(".gbc.ram"))
            play(rom, calm, args.frames if not calm else None, lcd_off)
    print("Day 99 Kit holds the mugs, turns once in Full, and holds the first angle in Calm")
