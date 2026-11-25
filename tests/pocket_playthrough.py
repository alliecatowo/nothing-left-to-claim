"""Turn five pocket still lifes, keep three coats in custody, and let their owners speak."""
import argparse
from dataclasses import dataclass
from pathlib import Path
import shutil
import tempfile

from edge_cases import HOME, RETURNED, V6_RECEIPTS, newest_payload, resume, seed_sram, slot_bytes
from new_belongings_playthrough import claim, legacy, old_claim
from playthrough import Game, SHIFT_DATES


@dataclass(frozen=True)
class Visit:
    day: int
    beat: int
    ticket: int
    owner: int
    items: tuple
    codes: tuple
    coat: int
    title: str
    reverse: str
    reply: str
    ordinary: str
    flag: int


VISITS = (
    Visit(15, 10, 34, 2, (9,), ("WC",), 9, "LIGHTHOUSE", "BEHIND THE PACK",
          "ONE FOR THE WALK.", "CHEERS, REN.", 32),
    Visit(260, 2, 86, 2, (16, 9), ("TC", "WC"), 9, "PILGRIM", "TWO FERRY TICKETS",
          "THAT RED ONE'S FOR", "OILED IT. NOW I", 64),
    Visit(57, 9, 62, 2, (9, 22, 21, 27), ("WC", "WG", "BT", "BB"), 9, "PILGRIM", "TWO FERRY TICKETS",
          "MY WIFE FOLDS HERS", "THAT'S FOUR. GOOD.", 64),
    Visit(71, 5, 58, 4, (10, 27), ("RC", "BB"), 10, "THE AMBER BOTTLE", "NEW HANDWRITING",
          "SWEET PEAS, REN.", "THE BELL MAY WORK", 64),
    Visit(253, 2, 85, 19, (39, 38), ("MN", "SL"), 39, "MIN'S MINT TIN", "UNDER THE LID",
          "WE BOTH GOT MILK.", "THE KETTLE'S IN", 32),
    Visit(155, 2, 89, 19, (39,), ("MN",), 39, "MIN'S MINT TIN", "UNDER THE LID",
          "DID I PUT MILK?", "SHE'S EARLY. I'M", 32),
    Visit(1, 8, 16, 4, (10, 11), ("RC", "BQ"), 10, "AMBER BOTTLE", "FOLDED LABEL",
          "SLEPT LAST NIGHT.", "TOO WINDY UP THERE", 32),
    Visit(225, 2, 81, 4, (21, 10), ("BT", "RC"), 10, "THE AMBER BOTTLE", "NEW HANDWRITING",
          "THE FIRST FLOWERS", "SOLD IT ALL. KEPT", 64),
)


def seed_visit(visit, state=0):
    """A genuine v7-format receipt and registered hook for every planned pickup."""
    data = legacy(120, visit.beat, visit.items, visit.owner)
    data[0] = SHIFT_DATES.index(visit.day)
    data[-3:] = bytes(3)
    date = visit.day & 255
    for i, item in enumerate(visit.items):
        ix = 8 + 9 * item
        data[ix + 1:ix + 3] = bytes((visit.ticket, date))
        data[ix + 4] = 16 if visit.day >= 256 else 0
        row = V6_RECEIPTS + 1 + 9 * i
        data[row + 1:row + 3] = bytes((visit.ticket, date))
        data[row + 5:row + 8] = bytes((192 if visit.day >= 256 else 0, date, visit.ticket))
    data[8 + 9 * visit.coat + 5] = state
    return data


def pickup(rom, frames, visit, examine):
    # An earlier look cannot reveal the later package's or seed bottle's detail.
    earlier = 32 if visit.flag == 64 else 0
    seed_sram(rom, slot_bytes(seed_visit(visit, earlier), 1, 7))
    game = Game(rom, f"pocket-{visit.day}-{'turn' if examine else 'close'}", frames)
    game.settle_frames = 38
    resume(game)
    game.press("select")
    game.rack_focus(visit.items.index(visit.coat))
    game.press("select")
    game.expect("A LOOK AT POCKET", 16)
    game.press("a")
    game.expect(visit.title, 0)
    crop = (0, 8, 160, 96)
    front = game.machine.screen.image.crop(crop)
    assert len(front.getcolors(256)) > 8, "Missing pocket illustration"
    game.capture("in-the-pocket")
    if examine:
        game.press("a")
        game.expect(visit.reverse, 0)
        game.expect("A PUT BACK", 16)
        # Putting it back or closing directly are both reversible routes.
        game.press("a")
        game.expect("A LOOK AT POCKET", 16)
        game.press("a")
        game.press("a")
        game.press("b")
    else:
        game.press("b")
    game.expect("A LOOK AT POCKET", 16)
    game.press("b")
    game.expect("COAT RACK", 0)
    game.press("b")
    game.resume_from_sram()
    game.press("a")
    game.expect(visit.reply if examine else visit.ordinary, 13)
    game.capture("pickup")
    game.advance_text()
    claim(game, visit.codes)
    version, result = newest_payload(game.flush_sram())
    obj = 8 + visit.coat * 9
    assert version == 8 and result[obj] == RETURNED
    assert result[obj + 5] == (earlier | (visit.flag if examine else 0))
    return front.tobytes()


def older_coat_in_flat(rom):
    visit = next(v for v in VISITS if v.day == 1)
    data = seed_visit(visit)
    data[0] = SHIFT_DATES.index(225)
    data[2] = HOME
    item = 8 + 9 * visit.coat
    data[item] = 17  # The first shelf.
    data[item + 4] = 5  # Missing from staff custody.
    data[V6_RECEIPTS + 1 + 5] = 4  # The original receipt says missing.
    seed_sram(rom, slot_bytes(data, 1, 7))
    game = Game(rom, "old-coat-at-home", None)
    resume(game)
    game.home_action("BELONGINGS")
    game.belonging_focus(0)
    game.press("select")
    game.press("a")
    assert game.screen()[0].strip() == "AMBER BOTTLE"
    game.press("a")
    game.expect("FOLDED LABEL", 0)
    _, saved = newest_payload(game.flush_sram())
    assert saved[item + 2] == 1 and saved[item + 5] == 32


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    parser.add_argument("--frames", type=Path)
    args = parser.parse_args()
    pictures = set()
    with tempfile.TemporaryDirectory() as folder:
        rom = Path(folder) / "pockets.gbc"
        shutil.copyfile(args.rom, rom)
        for visit in VISITS:
            turned = pickup(rom, args.frames, visit, True)
            closed = pickup(rom, args.frames, visit, False)
            assert closed == turned
            pictures.add(turned)
        assert len(pictures) == 5
        older_coat_in_flat(rom)
        # These were single-item intakes in earlier releases. A mid-shift
        # save must honor exactly the objects on the customer's actual slip.
        old_claim(rom, 225, 21, "BT", 4)
        old_claim(rom, 260, 16, "TC", 2)
    print("Five pocket still lifes, sixteen owner replies, old flat custody and both legacy pickups passed.")


if __name__ == "__main__":
    main()
