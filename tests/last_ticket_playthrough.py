"""Open the last ticket from an actual completed save of the previous release."""

import argparse
from pathlib import Path
import shutil
import tempfile

from edge_cases import newest_payload, resume, seed_sram, slot_bytes
from playthrough import Game


# Produced by the returned route on ROM d6ed9e8e07b9, before the ticket coda existed.
LEGACY = Path(__file__).parent / 'fixtures' / 'last-ticket-v8.sav'
COAT_STATE = 8 + 9 * 34 + 5


def open_ticket(game):
    game.expect('THE LAST TICKET', 15)
    for _ in range(4):
        if game.screen()[15].strip().startswith('>THE LAST TICKET'):
            break
        game.press('down')
    game.expect('>THE LAST TICKET', 15)
    game.press('a')
    game.expect('NEXT FRIDAY', 0)
    game.press('a')
    game.expect('A TAKE OUT THE SLIP', 16)
    return game.screen()[12:15]


def play(rom, glass):
    save = rom.with_suffix('.gbc.ram')
    shutil.copyfile(LEGACY, save)
    _, original = newest_payload(save)
    assert original[COAT_STATE] == 0
    game = Game(rom, 'old-ending', None)
    game.settle_frames = 36  # This old save commits 136 receipts before opening the new screen.
    try:
        resume(game)
        game.expect('>STAY IN THE FLAT', 13)
        memory = open_ticket(game)
        game.press('a')
        game.expect('YOUR OWN NO. 83', 12)
        game.press('down')
        game.press('b')
        assert game.screen()[12:15] == memory
        game.press('a')
        game.press('down' if glass else 'up')
        game.press('a')
        expected = 'ONE CORNER CURLS.' if glass else 'YOUR THUMB SMOOTHS'
        game.expect(expected, 12)
        game.resume_from_sram()
        game.expect(expected, 12)
        game.press('a')
        game.expect('ON THE FLOOR', 0)
        game.press('a')
        assert open_ticket(game) == memory
        game.press('a')
        game.expect(expected, 12)
        game.press('a')
        game.press('a')
        saved = game.flush_sram()
    except BaseException:
        game.stop(False)
        raise
    _, result = newest_payload(saved)
    assert result[COAT_STATE] & 3 == (2 if glass else 1)
    assert original[:COAT_STATE] == result[:COAT_STATE]
    assert original[COAT_STATE + 1:] == result[COAT_STATE + 1:]
    for bad_state in (3, 65):
        damaged = bytearray(result)
        damaged[COAT_STATE] = bad_state
        seed_sram(rom, slot_bytes(original, 122, 8), slot_bytes(damaged, 123, 8))
        fallback = Game(rom, 'ticket-fallback', None)
        fallback.settle_frames = 36
        try:
            resume(fallback)
            open_ticket(fallback)
            fallback.press('a')
            fallback.expect('YOUR OWN NO. 83', 12)
        finally:
            fallback.stop(False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('rom', type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as directory:
        rom = Path(directory) / 'ending.gbc'
        shutil.copyfile(args.rom, rom)
        for glass in (False, True):
            play(rom, glass)
    print('Previous-release ending, both placements, interrupted progress, replay, and invalid-slot fallback passed.')
