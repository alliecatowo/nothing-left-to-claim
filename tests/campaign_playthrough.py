"""Play the custody branches through all 54 shifts of the CGB cartridge."""

import argparse
from hashlib import sha256
from pathlib import Path
import shutil
import tempfile
import wave

import numpy as np

from hardware.runtime import AudioEvidence, Layout, StackWatermark, report
from playthrough import Game, SHIFT_DATES
from matinee_playthrough import play_matinee
from portrait_capture import PortraitCapture
from year_playthrough import play_year


DATES = tuple(day for day in SHIFT_DATES if 18 <= day <= 71)
CLAIMS = {
    (18, 80): ("RN",),
    (18, 42): ("ST", "WG"),
    (18, 43): ("BT", "RM"),
    (22, 61): ("14",),
    (22, 44): ("HB", "GB"),
    (22, 45): ("FC", "BN"),
    (29, 46): ("BB", "RM"),
    (29, 47): ("SC", "BH"),
    (36, 48): ("BT", "WG"),
    (36, 49): ("HB", "ST"),
    (43, 50): ("FC", "BN"),
    (43, 51): ("BG", "BL"),
    (50, 52): ("BH", "TC"),
    (50, 53): ("BB", "GB"),
    (50, 64): ("CS", "BU", "TM"),
    (57, 54): ("RM", "NT"),
    (57, 55): ("FC", "AE"),
    (57, 62): ("WC", "WG", "BT", "BB"),
    (57, 63): ("BG", "BL", "EC", "GB"),
    (57, 65): ("TP",),
    (64, 56): ("WG", "BT"),
    (64, 57): ("HB", "NT"),
    (71, 41): ("LC",),
    (71, 58): ("RC", "BB"),
    (71, 59): ("EC", "BG"),
    (71, 66): ("CS", "TM"),
}

CHOICE_PLANS = ("returned", "donated", "home")
TEA_MENUS = ("KIT'S TEA HATCH", "THE SPARE MAP", "MIRI / BUS BAY", "ELLA / YOUR MUG")
# Each path chooses the route on the map, its home, and any annotation.
TEA_PATHS = {
    "returned": ("BY THE FISH SIGN", "PIN IT AT WORK", "ADD THE BUS BAY", None, "DRIVER BOUGHT SIX"),
    "held": ("USE ANCHOR LANE", "PIN IT AT WORK", "KEEP IT SIMPLE", None, "MADE IT ON FOOT."),
    "ledger": ("BY THE FISH SIGN", "KEEP IT FOLDED", None, "STRONG AND PLAIN", "STRONG AND PLAIN."),
    "home": ("USE ANCHOR LANE", "KEEP IT FOLDED", None, "TWO SUGARS", "TWO SUGARS, REN."),
    "donated": ("LET ELLA DRAW IT", None, None, None, "KIT PAINTED A CUP"),
}
ENDINGS = {
    "returned": ("THE FIRST BUS", "THE FIRST BUS"),
    "donated": ("YOU LEAVE THE", "A FOLDED TICKET"),
    "home": ("THE LATCH CATCHES.", "THE DOOR LATCH"),
    "held": ("THE COAT STAYS ON", "ONE COAT ON HOLD"),
    "ledger": ("THE FIRST BUS", "THE FIRST BUS"),
}
MENUS = {
    "YOUR OWN TICKET": ("WRITE REN", "JUST THE NUMBER", "WRITE REN"),
    "BY THE ROOF DOOR": ("CAN I TAKE A LEAF?", "LEAVE THEM GROWING", "LEAVE THEM GROWING"),
    "LONG COAT / REVIEW": ("KEEP IT AT WORK", "DISPATCH DONATION", "RECORD STAFF CLAIM"),
    "LAST BUS": ("WHERE'S THE STOP?", "I'LL BE ALL RIGHT.", "WHERE'S THE STOP?"),
    "HEART KEYS / GIFT": ("ACCEPT GIFT", "LEAVE THEM", "ACCEPT GIFT"),
    "THE UPSTAIRS SONG": ("CAN THE ROOF HEAR?", "LET IT FINISH", "WHICH SONG IS IT?"),
    "HEART KEYS / CLAIM": ("KEEP THE GIFT", "KEEP THE GIFT", "I'LL BRING THEM."),
    "COAT / WASHED SLIP": ("ASK FOR A DETAIL", "READ THE LEDGER", "HOLD FOR REVIEW"),
    "LONG COAT / CLAIM": ("I'LL BRING IT.", "I'LL BRING IT.", "I'LL BRING IT."),
    "UP ON THE ROOF": ("I'LL COME UP.", "MAYBE ANOTHER TIME", "I'LL COME UP."),
    "DAWN AT PIER TWO": ("I'LL MEET YOU.", "I'LL HEAD HOME.", "I'LL MEET YOU."),
    "MIRI / LATE BUSES": ("WHERE'S THE DEPOT?", "I'M SET.", "WHERE'S THE DEPOT?"),
    "LEON / THE ARCADE": ("HOW DO YOU FIX IT?", "IT CAN WAIT.", "HOW DO YOU FIX IT?"),
    "THERMOS / HOLD": ("RETURN IT NOW", "RETURN IT NOW", "HOLD UNTIL DAY 64"),
    "MIRI / LAST BUS": ("WHICH BAY?", "I'LL WALK.", "WHICH BAY?"),
    "CASSETTE / LOAN": ("BORROW THE TAPE", "LEAVE IT WITH YOU", "BORROW THE TAPE"),
    "CASSETTE / RETURN": ("I'LL BRING IT.", "A BIT LONGER?", "I'LL BRING IT."),
}

SUPPORT_VIEWS = {
    "TP": ("TICKET PUNCH", "PUNCH JAWS"),
    "TH": ("BLUE THERMOS", "THERMOS LID"),
    "CS": ("CASSETTE", "CASSETTE / SIDE B"),
    "BU": ("BUTTON TIN", "INSIDE THE TIN"),
    "TM": ("BRASS THIMBLE", "THIMBLE RIM"),
}

SCENES = {
    "returned": {
        (18, "TAKE TWO. A LEAF"): "roof-conversation",
        (22, "IT'S ALL HERE."): "rose-returned",
        (29, "KEEP THE HOOK."): "coat-retained",
        (29, "UNDER THE RAMP."): "bus-stop",
        (36, "NEITHER KEY TURNS"): "gift-accepted",
        (43, "IF THE VENT'S UP."): "roof-followup",
        (64, "THEY LIT YOUR STOP"): "bus-followup",
        (71, "BOTTOM BUTTON'S"): "coat-verified",
        (71, "THERE IT IS. I'VE"): "coat-returned",
        (71, "THAT POT YOU SET"): "roof-visit-followup",
        (71, "YOU REMEMBER THE"): "pier-visit-followup",
        (71, "OF COURSE. I DID"): "gift-kept",
    },
    "donated": {
        (22, "I'VE CHANGED THE"): "rose-absent",
        (29, "THE COAT GOES IN"): "coat-donation",
        (36, "I'LL PUT THE RING"): "gift-declined",
        (71, "OH. RIGHT. I DID"): "coat-gone",
    },
    "home": {
        (22, "IT'S ALL HERE."): "rose-returned",
        (29, "THE RELEASE IS"): "staff-claim",
        (36, "NEITHER KEY TURNS"): "gift-accepted",
        (43, "LOW WATER. IT HAD"): "song-name",
        (64, "THEY LIT YOUR STOP"): "bus-followup",
        (71, "IF YOU HAVE IT,"): "coat-at-home",
        (71, "BEFORE THE BUS"): "coat-promise",
        (71, "ONLY IF IT SUITS"): "keys-promise",
        (71, "LOW WATER. YOU"): "song-followup",
    },
}


def tone_peak(path, pitch):
    with wave.open(str(path), "rb") as clip:
        sample_rate = clip.getframerate()
        pcm = np.frombuffer(clip.readframes(clip.getnframes()), dtype="<i2")
        left = pcm[::clip.getnchannels()].astype(float)
    frame_size = sample_rate // 60
    frames = left[:len(left) // frame_size * frame_size].reshape(-1, frame_size)
    centered = (frames - frames.mean(axis=1, keepdims=True)).ravel()
    spectrum = np.abs(np.fft.rfft(centered * np.hanning(len(centered)))) / len(centered)
    frequencies = np.fft.rfftfreq(len(centered), 1 / sample_rate)
    return spectrum[abs(frequencies - pitch) < 2.5].max()


class CampaignGame(Game):
    def __init__(self, rom, outcome, frames, audio, stack, portraits=None):
        self.portraits = portraits
        self.outcome = outcome
        self.plan = "returned" if outcome in ("held", "ledger") else outcome
        self.late_frames = frames
        self.late_stack = stack
        self.late = False
        self.claimed = set()
        self.menu_titles = set()
        self.seen_scenes = set()
        self.support_views = set()
        super().__init__(rom, "connection" if outcome == "ledger" else "restraint", None, audio=audio)

    def boot(self):
        if self.late:
            self.stack = self.late_stack
        super().boot()

    def press(self, button):
        super().press(button)
        if self.portraits is not None:
            self.portraits.observe(self)

    def choose(self, option):
        if not self.late and self.plan == "donated" and self.screen()[12].strip() == "ASH-ROSE COAT 014":
            option = "RETURN IT NOW"
        super().choose(option)

    def ledger(self, expected):
        if not self.late and self.plan == "donated":
            expected = tuple(code for code in expected if code != "14")
        super().ledger(expected)

    def claim(self, wanted):
        cells, _ = self.rack()
        for code in wanted:
            assert cells.count(code) == 1, f"Claim {wanted} had missing or duplicate {code}"
            self.rack_focus(cells.index(code))
            self.press("a")
        self.expect("A CONFIRM", 17)
        self.press("a")

    def check_in_bell_pair(self):
        self.expect("PAIR IF ROOM", 1)
        self.expect("SET IN PADDED TRAY", 15)
        self.rack_focus(3)
        self.press("a")
        if self.outcome == "held":
            self.expect("NO ROOM TO PAIR", 1)
            assert "*" not in self.screen()[2]
        else:
            self.expect("* BESIDE FIRST", 1)
            self.expect(">A3*", 2)
        assert "B1*" not in self.screen()[5], "Stars must stay within the same rack row"
        self.capture("pair-options")
        separate = self.outcome in ("held", "ledger")
        self.rack_focus(4 if separate else 2)
        self.press("a")
        self.expect("PAIR APART / OK" if separate else "PAIR TOGETHER / OK", 1)
        self.expect("BBT", 3)
        self.expect("GBT", 6 if separate else 3)
        self.expect("PENDING IN TRAY", 15)
        self.expect("A CONFIRM", 17)
        self.press("a")

    def greet_bell_pickup(self):
        if self.outcome == "ledger":
            self.press("select")
            assert self.rack()[0][3:5] == ["BB", "GB"]
            self.rack_focus(4)
            self.expect("IN TRAY", 15)
            self.press("a")
            self.expect("* OPEN TO MOVE", 1)
            self.expect("A3*", 2)
            self.rack_focus(2)
            self.press("a")
            assert self.rack()[0][2:5] == ["GB", "BB", "--"]
            self.press("b")
        elif self.outcome == "held":
            self.resume_from_sram()
            self.expect("HANDLE A PICKUP", 14)
            self.expect("REGULAR", 15)
            self.press("select")
            assert self.rack()[0][3:5] == ["BB", "GB"]
            self.press("b")
        self.press("a")
        self.expect("ONE AT A TIME." if self.outcome == "held" else "TOGETHER. GOOD.", 13)
        self.capture("separate-pickup" if self.outcome == "held" else "paired-pickup")

    def operate_rack(self, day):
        rows = self.screen()
        if day == 50 and "CHECK IN / NO." in rows[0]:
            ticket = int(rows[0][17:19])
            if ticket == 52 and self.outcome == "held":
                for hook in (0, 2):
                    self.rack_focus(hook)
                    self.press("a")
                self.expect("A CONFIRM", 17)
                self.press("a")
                return
            if ticket == 53:
                self.check_in_bell_pair()
                return
        if "PICKUP / NO." not in rows[0]:
            super().operate_rack(day)
            return
        ticket = int(rows[0][17:19])
        if not self.late:
            if (day, ticket) == (1, 12) and self.plan == "donated":
                self.claim(("BG", "BL", "EC", "14"))
            else:
                super().operate_rack(day)
            return
        selected, due = map(int, rows[16][1:4].split("/"))
        if (day, ticket) == (71, 66) and self.plan == "home":
            wanted = ("TM",)
        elif (day, ticket) == (64, 65) or ((day, ticket) == (57, 65) and "TP" not in self.rack()[0]):
            wanted = ("TH",)
        else:
            wanted = CLAIMS[(day, ticket)]
        assert selected == 0 and due == len(wanted)
        if (day, ticket) in ((22, 61), (71, 41)):
            assert not ((day, ticket) == (71, 41) and self.outcome == "held")
            assert self.plan == "returned" or ((day, ticket) == (22, 61) and self.plan == "home")
            self.capture(f"day{day}-ticket{ticket}")
        if (day, ticket) == (57, 54):
            occupied = sum(code != "--" for code in self.rack()[0])
            assert occupied == (13 if self.plan == "returned" else 12)
            self.capture("day57-rack-peak")
        if self.audio is not None and (day, ticket) == (29, 46):
            self.verify_bell(self.rack()[0].index("BB"))
        present = set(self.rack()[0])
        for code in SUPPORT_VIEWS:
            if code not in present or code in self.support_views:
                continue
            self.rack_focus(self.rack()[0].index(code))
            self.press("select")
            self.expect(SUPPORT_VIEWS[code][0], 0)
            self.capture(f"item-{code}-front")
            self.press("a")
            self.expect(SUPPORT_VIEWS[code][1], 0)
            self.capture(f"item-{code}-back")
            self.press("b")
            self.support_views.add(code)
        self.claim(wanted)
        self.claimed.add((day, ticket))

    def inspect_custody(self, day):
        self.press("select")
        self.expect("COAT RACK", 0)
        cells, _ = self.rack()
        occupied = set(cells) - {"--"}
        expected = set()
        if day <= 22 and self.plan != "donated":
            expected.add("14")
        if day in (22, 29) or (day >= 36 and self.plan == "returned"):
            expected.add("LC")
        if day == 64 and self.plan == "home":
            expected.add("TH")
        assert occupied == expected, (day, expected, occupied)
        for code in expected:
            assert cells.count(code) == 1
        if day == 22:
            self.rack_focus(cells.index("LC"))
            self.press("select")
            self.expect("LONG COAT", 0)
            self.capture("day22-coat")
            self.press("a")
            self.expect("COAT LINING", 0)
            self.capture("day22-coat-pocket")
            self.press("b")
            self.press("a")
            self.rack_focus(15)
            self.press("a")
            assert self.rack()[0][15] == "LC"
        if day >= 29 and "LC" in expected:
            assert cells[15] == "LC", "Moving the coat changed its saved position"
        self.press("b")

    def campaign_shift(self, day):
        self.expect(f"D {day:02}", 0)
        self.capture(f"day{day}-counter")
        closing_steps = set()
        for _ in range(210):
            rows = self.screen()
            footer = rows[17].strip()
            if footer.startswith("A USE"):
                if "QUICK CLOSE" in closing_steps:
                    assert closing_steps == {"COUNT THE TICKETS", "QUICK CLOSE"}
                else:
                    assert {"COUNT THE TICKETS", "REVIEW THE RACK", "SWITCH OFF LIGHTS", "GO HOME"} <= closing_steps
                    assert len(closing_steps) >= 5
                return
            if footer.startswith("A CHOOSE"):
                title = rows[12].strip()
                self.menu_titles.add((day, title))
                if title == "THE UPSTAIRS SONG":
                    has_roof_followup = any("CAN THE ROOF HEAR?" in row for row in rows[13:17])
                    assert has_roof_followup == (self.plan == "returned")
                if title in TEA_MENUS:
                    option = TEA_PATHS[self.outcome][TEA_MENUS.index(title)]
                    assert option is not None, f"Unexpected tea-map choice on {self.outcome}: {title}"
                else:
                    option = MENUS[title][CHOICE_PLANS.index(self.plan)]
                if title == "THE UPSTAIRS SONG" and self.outcome == "ledger":
                    option = "WHICH SONG IS IT?"
                if day == 64 and title == "CASSETTE / RETURN" and self.plan == "home":
                    option = "A BIT LONGER?"
                if day == 71 and title == "COAT / WASHED SLIP" and self.outcome == "held":
                    option = "HOLD FOR REVIEW"
                if day == 71 and title == "COAT / WASHED SLIP" and self.outcome == "ledger":
                    option = "READ THE LEDGER"
                self.choose(option)
                if title == "MIRI / LATE BUSES" and option == "WHERE'S THE DEPOT?":
                    self.expect("OLD BATHS. HERE,", 13)
                if option == "READ THE LEDGER":
                    self.expect("CHECK IN SLIP", 0)
                    self.expect("FADED LONG COAT", 3)
                    self.expect("18", 5)
                    self.expect("41", 6)
                    self.expect("D4", 9)
                    self.expect("BY    TOURIST", 10)
                    self.expect("MATCHES THE CLAIM", 16)
                    self.capture("original-claim-proof")
                    self.press("a")
            elif "CHECK IN / NO." in rows[0] or "PICKUP / NO." in rows[0]:
                self.operate_rack(day)
            elif "CLOSING SHEET" in rows[0]:
                if self.read_closing_sheet(day): closing_steps.add("QUICK CLOSE")
            elif footer.startswith("SEL RACK"):
                if day == 50 and "HANDLE A PICKUP" in rows[14] and rows[15].strip() == "REGULAR":
                    self.greet_bell_pickup()
                    continue
                if rows[12].strip() == "CLOSING":
                    closing_steps.add(self.closing_step(rows))
                    if rows[14][2:].strip() == "COUNT THE TICKETS":
                        if day == 71:
                            self.ledger(("LC",) if self.outcome == "held" else ())
                        if day in (50, 71):
                            self.supporting_journal(day)
                        if day == 43 and self.audio is not None:
                            masks, audible, _ = self.audio.record(self.machine, "late-closing", 280)
                            assert audible and any(mask & 4 for mask in masks[:45])
                            assert all(mask & 6 == 0 for mask in masks[180:])
                self.press("a")
            elif footer in ("A CONTINUE", "A MORE"):
                for line in rows[13:17]:
                    key = (day, line.strip())
                    if key == (64, "THEY LIT YOUR STOP"):
                        assert self.plan != "donated"
                    if key == (71, "LOW WATER. YOU"):
                        assert self.plan == "home" or self.outcome == "ledger"
                    name = SCENES[self.plan].get(key)
                    if key == (71, TEA_PATHS[self.outcome][-1]):
                        name = "tea-map-payoff"
                    if day == 36 and line.strip() in ("MY FISH LOOKS LIKE", "I FIT ANCHOR LANE"):
                        expected = "MY FISH LOOKS LIKE" if TEA_PATHS[self.outcome][0] == "BY THE FISH SIGN" else "I FIT ANCHOR LANE"
                        assert line.strip() == expected
                        name = "tea-map-copy"
                    if self.outcome == "ledger" and key in ((43, "LOW WATER. IT HAD"), (71, "LOW WATER. YOU")):
                        name = SCENES["home"][key]
                    if (self.outcome, key) == ("ledger", (71, "DAY 18. SLIP 41.")):
                        name = "verified-by-ledger"
                    if name is not None:
                        self.seen_scenes.add(key)
                        self.capture(name)
                self.press("a")
            else:
                raise AssertionError(f"Unknown campaign screen on day {day}")
        raise AssertionError(f"Day {day} did not reach home")

    def gift_at_home(self, day):
        self.home_action("BELONGINGS")
        positions, _ = self.belongings()
        if self.plan == "donated":
            assert "HK" not in positions
        else:
            anchor = 1 if self.plan == "home" else 4
            assert positions.count("HK") == 1
            if day == 36:
                stored = positions.index("HK")
                assert 6 <= stored < 10
                self.belonging_focus(stored)
                self.press("select")
                self.expect("HEART KEYS", 0)
                self.capture("day36-heart-keys")
                self.press("a")
                self.expect("SCRATCHED BACK", 0)
                self.capture("day36-heart-keys-reverse")
                self.press("b")
                self.press("a")
                self.belonging_focus(anchor)
                self.press("a")
            assert self.belongings()[0][anchor] == "HK"
        self.press("b")

    def coat_at_home(self, day):
        self.home_action("BELONGINGS")
        assert self.belongings()[0].count("LC") == 1
        if day == 29:
            stored = self.belongings()[0].index("LC")
            assert 6 <= stored < 10
            self.belonging_focus(stored)
            self.press("a")
            self.belonging_focus(3)
            self.press("a")
            assert self.belongings()[0][3] == "LC"
            self.capture("coat-on-hook")
            self.press("select")
            self.expect("LONG COAT", 0)
            self.press("b")
            self.press("a")
            self.expect("FADED LONG COAT", 1)
            self.belonging_focus(4)
            self.expect("A PLACE", 17)
            self.press("a")
        assert self.belongings()[0][4] == "LC"
        self.press("b")
        if day == 29:
            self.capture("coat-as-blanket")

    def finish_campaign_handoffs(self):
        self.home_action("SLEEP")
        self.expect("PACK THE PROMISED", 13)
        self.advance_text()
        self.home_action("BELONGINGS")
        for count, (code, anchor) in enumerate((("HK", 1), ("LC", 4), ("CS", 2)), start=1):
            assert self.belongings()[0][anchor] == code
            self.belonging_focus(anchor)
            self.expect("START PACK", 17)
            if code == "LC":
                self.press("a")
                self.belonging_focus(13)
                self.expect("A PACK", 17)
                self.press("a")
            else:
                self.press("start")
            positions, _ = self.belongings()
            assert positions[anchor] == "--" and positions[10:].count(code) == 1
            self.expect(f"{count}/3 PACKED", 1)
            if count == 1:
                self.resume_from_sram()
                self.home_action("BELONGINGS")
                self.expect("1/3 PACKED", 1)
                assert self.belongings()[0] == positions
        self.capture("three-promises-packed")
        self.press("b")
        self.home_action("SLEEP")
        self.advance_text()

        for code, name, reply in (
            ("HK", "HEART KEYS", "AH. SHE'LL HANG"),
            ("LC", "FADED LONG COAT", "IT STILL FITS."),
            ("CS", "CASSETTE", "BACK IN ITS CASE."),
        ):
            self.resume_from_sram()
            self.expect("MORNING HANDOFF", 13)
            self.expect(name, 14)
            self.capture(f"dawn-handoff-{code.lower()}")
            self.press("a")
            self.expect(reply, 13)
            if code != "CS":
                self.advance_text()
            else:
                self.resume_from_sram()

    def tape_at_home(self):
        self.home_action("BELONGINGS")
        positions, _ = self.belongings()
        if self.plan == "donated":
            assert "CS" not in positions
            self.press("b")
            self.home_action("RADIO")
            assert not any("PLAY CASSETTE" in row for row in self.screen())
            self.press("b")
            return
        assert positions.count("CS") == 1
        self.belonging_focus(positions.index("CS"))
        self.press("a")
        self.belonging_focus(2)
        self.press("a")
        assert self.belongings()[0][2] == "CS"
        self.press("b")
        self.home_action("RADIO")
        self.expect("PLAY CASSETTE", 16)
        self.capture("cassette-tuner")
        if self.plan == "returned":
            self.choose("PLAY CASSETTE")
            self.expect("SIDE B. A CHAIR", 13)
            self.resume_from_sram()
            self.home_action("RADIO")
            self.expect(">PLAY CASSETTE", 16)
            if self.audio is not None:
                masks, audible, _ = self.audio.record(self.machine, "leon-side-b", 448)
                assert audible and all(any(mask & channel for mask in masks) for channel in (1, 4, 8))
                assert not any(mask & 2 for mask in masks)
        self.press("b")

    def tape_receipt(self, returned):
        self.press("b")
        for _ in range(70):
            active = next(row for row in self.screen()[5:16:2] if row.startswith(">"))
            if active[13:15] == "CS" and active[10:12] == "64":
                break
            self.press("down")
        else:
            raise AssertionError("Cassette receipt 64 missing")
        self.press("a")
        self.expect("50", 5)
        self.expect("64", 6)
        self.expect("OWNER LEON", 11)
        self.expect("64" if returned else "50", 13)
        self.expect("RETURNED" if returned else "ON LOAN", 13)
        self.expect("LOAN RETURNED" if returned else "PERSONAL LOAN", 15)
        self.capture("cassette-receipt-returned" if returned else "cassette-receipt-loan")
        self.press("b")
        self.press("b")

    def finish_early_tape(self):
        self.tune_radio("PLAY CASSETTE")
        self.advance_text()
        self.home_action("BELONGINGS")
        self.belonging_focus(2)
        self.expect("START PACK", 17)
        self.press("start")
        positions, _ = self.belongings()
        assert positions[2] == "--" and positions[10:].count("CS") == 1
        self.press("b")
        self.home_action("RADIO")
        self.expect(">OFF", 13)
        assert not any("PLAY CASSETTE" in row for row in self.screen())
        self.press("b")
        self.home_action("SLEEP")
        self.advance_text()
        self.resume_from_sram()
        self.expect("CASSETTE", 14)
        self.press("a")
        self.expect("SIDE B'S WOUND ON.", 13)
        self.capture("dawn-handoff-tape-played")
        self.advance_text()
        self.resume_from_sram()
        self.home_action("BELONGINGS")
        assert "CS" not in self.belongings()[0]
        self.press("b")

    def verify_late_music(self):
        masks, audible, _ = self.audio.record(self.machine, "late-club", 448)
        assert audible and all(any(mask & (1 << bit) for mask in masks) for bit in range(4))
        assert max(mask.bit_count() for mask in masks) >= 3
        # The late arrangement adds the C3 bass phrase to the earlier set.
        root = self.audio.output
        earlier = tone_peak(root / "club.wav", 130.81)
        later = tone_peak(root / "late-club.wav", 130.81)
        assert later > 1.3 * earlier
        self.audio.scenes["late-club"] += f". C3 spectral peak {later:.2f}, earlier set {earlier:.2f}"
        masks, audible, _ = self.audio.record(self.machine, "low-water-full", 1792)
        assert audible and max(mask.bit_count() for mask in masks) == 4
        return tuple(sum(bool(mask & channel) for mask in masks) for channel in (2, 8))

    def verify_reduced_music(self, full):
        masks, audible, _ = self.audio.record(self.machine, "low-water-reduced", 1792)
        assert audible and all(any(mask & channel for mask in masks) for channel in (1, 4))
        for channel, original in zip((2, 8), full):
            assert 0 < sum(bool(mask & channel) for mask in masks) < original

    def verify_bell(self, slot):
        self.rack_focus(slot)
        self.press("select")
        self.expect("BICYCLE BELL", 0)
        self.toggle_music()
        _, idle, _ = self.audio.record(self.machine, "bell-idle", 30)
        assert idle == 0
        masks, audible, envelopes = self.audio.record(self.machine, "bicycle-bell", 48, button="a")
        assert audible and 0x62 in envelopes and any(mask & 8 for mask in masks)
        assert all(mask & 5 == 0 for mask in masks)
        self.expect("BELL LEVER", 0)
        self.capture("bicycle-bell")
        self.toggle_music()
        self.press("b")

    def verify_late_radio(self):
        self.tune_radio("NIGHT SERVICE")
        masks, audible, _ = self.audio.record(self.machine, "late-radio", 448)
        assert audible and any(mask & 1 for mask in masks) and all(mask & 4 == 0 for mask in masks)
        root = self.audio.output
        for note, pitch, featured, other in (
            ("F4", 349.23, "late-radio", "home-radio"),
            ("G4", 392.00, "home-radio", "late-radio"),
        ):
            peak = tone_peak(root / f"{featured}.wav", pitch)
            background = tone_peak(root / f"{other}.wav", pitch)
            assert peak > 1.5 * background, (note, peak, background)
            self.audio.scenes["late-radio"] += f". {note} peak in {featured} {peak:.2f}, in {other} {background:.2f}"
        self.advance_text()
        self.tune_radio("HARBOR FORECAST")
        self.expect("LOW TIDE AT 05:40.", 13)
        self.capture("late-weather-bulletin")
        self.advance_text()
        self.tune_radio("OFF")
        self.advance_text()

    def supporting_journal(self, day):
        self.press("b")
        self.expect("TICKET HISTORY", 0)
        if day == 50:
            for _ in range(6):
                rows = self.screen()
                active = next(row for row in rows[5:16:2] if row.startswith(">"))
                if active[13:15] == "BU":
                    self.press("a")
                    self.expect("BUTTON TIN", 3)
                    self.expect("BY    LEON", 10)
                    self.expect("OWNER MIRI", 11)
                    self.capture("leon-depositor-miri-owner")
                    self.press("b")
                    break
                self.press("down")
            else:
                raise AssertionError("Button tin lost its custody receipt")
        if day == 71:
            latest = int(self.screen()[5][2:5])
            assert 60 <= latest <= 128
            self.capture("campaign-ticket-history")
        self.press("b")

    def visit(self, day):
        if self.plan == "donated":
            assert "SEL INVITE" not in self.screen()[17]
            return
        self.expect("SEL INVITE", 17)
        if day == 64:
            self.resume_from_sram()
            self.expect("SEL INVITE", 17)
            self.press("select")
        else:
            self.expect("GO OUT", 15)
            self.capture("go-out-action")
            self.home_action("GO OUT")
        self.expect("A LITTLE TIME", 12)
        if self.plan == "home":
            self.choose("STAY HOME")
        else:
            self.choose("GO OUT")
            self.expect("VESPER / ROOFTOP" if day == 50 else "VESPER / PIER TWO", 0)
            self.capture(f"day{day}-outing")
            if self.audio is not None:
                cue, frames, answer, absent = ("rooftop", 352, 2, 4) if day == 50 else ("pier-two", 448, 4, 2)
                masks, audible, _ = self.audio.record(self.machine, cue, frames)
                assert audible and any(mask & answer for mask in masks)
                assert not any(mask & absent for mask in masks)
        self.advance_text()
        assert "SEL INVITE" not in self.screen()[17]

    def verify_flat_notes(self, after_ending=False):
        titles = ["REVIEW REMINDER"]
        if self.outcome == "ledger":
            titles.append("ELLA'S WORDS")
        if self.plan != "donated":
            titles.append("THE LAST BUS")
            if self.plan == "home" or self.outcome == "ledger":
                titles.append("LOW WATER")
            titles.append("MIRI'S DEPOT")
        if after_ending and self.plan == "returned":
            titles.extend(("MINT ON THE ROOF", "ALONG THE PIER"))
        pocket_map = TEA_PATHS[self.outcome][1] == "KEEP IT FOLDED"
        if pocket_map:
            titles.append("ELLA'S POCKET MAP")
        self.home_action("NOTES")
        assert self.flat_notes() == titles
        if pocket_map:
            fish = TEA_PATHS[self.outcome][0] == "BY THE FISH SIGN"
            self.read_flat_note("ELLA'S POCKET MAP", "FISH ON A BICYCLE." if fish else "DOWN ANCHOR LANE.")
            self.press("a")
            if after_ending:
                self.expect("TWO SUGAR CUBES." if self.outcome == "home" else "A SOLID BLACK CUP.", 12)
                self.capture("annotated-pocket-map")
            else:
                assert not self.screen()[12].strip()
            self.press("b")
        if self.outcome == "ledger" and after_ending:
            self.capture("kept-notes")
            for title, excerpt, frame in (
                ("ALONG THE PIER", "FIRST BOLLARD.", "pier-note"),
                ("MINT ON THE ROOF", "MINT CALLED GEOFF.", "mint-note"),
                ("MIRI'S DEPOT", "BY THE OLD BATHS.", "kept-depot-note"),
                ("LOW WATER", "LOW WATER, IN", None),
                ("THE LAST BUS", "UNDER THE RAMP", None),
                ("ELLA'S WORDS", "LET HER FINISH.", None),
                ("REVIEW REMINDER", "SEVEN DAYS, THEN", None),
            ):
                self.read_flat_note(title, excerpt, frame)
        elif self.plan != "donated" and not after_ending:
            self.read_flat_note("MIRI'S DEPOT", "BY THE OLD BATHS.", "depot-note")
        self.press("b")

    def verify_epilogue(self):
        self.expect("CHAPTER COMPLETE", 13)
        self.press("up")
        self.expect(">TICKET HISTORY", 16)
        self.press("a")
        self.expect("TICKET HISTORY", 0)
        self.expect("B BACK", 17)
        self.press("a")
        self.expect("TICKET DETAIL", 0)
        self.press("b")
        if self.outcome == "held":
            latest = int(self.screen()[5][2:5])
            for _ in range(latest):
                active = next(row for row in self.screen()[5:16:2] if row.startswith(">"))
                if active[13:15] == "LC":
                    self.press("a")
                    self.expect("FADED LONG COAT", 3)
                    self.expect("41", 6)
                    self.expect("D4", 9)
                    self.expect("OWNER TOURIST", 11)
                    self.expect("HELD", 13)
                    self.expect("71", 13)
                    self.expect("REVIEW DAY", 14)
                    self.expect("78", 14)
                    self.capture("archived-hold")
                    self.press("b")
                    break
                self.press("down")
            else:
                raise AssertionError("Missing the held long coat in the completed campaign's ledger")
        self.press("b")
        self.expect("CHAPTER COMPLETE", 13)
        self.press("up")
        self.expect(">STAY IN THE FLAT", 15)
        self.press("a")
        self.expect("SEL LOG", 17)
        self.home_action("BELONGINGS")
        if self.plan == "returned":
            assert self.belongings()[0][4] == "HK"
            self.belonging_focus(4)
            self.press("a")
            self.belonging_focus(2)
            self.press("a")
            assert self.belongings()[0][2] == "HK"
        self.press("b")
        self.tune_radio("HARBOR FORECAST")
        self.expect("LOW TIDE AT 05:40.", 13)
        self.resume_from_sram()
        self.expect("SEL LOG", 17)
        self.verify_flat_notes(after_ending=True)
        self.home_action("RADIO")
        self.expect(">HARBOR FORECAST", 15)
        self.press("b")
        self.press("select")
        self.expect("TICKET HISTORY", 0)
        self.press("b")
        self.expect("SEL LOG", 17)
        if self.plan == "returned":
            self.home_action("BELONGINGS")
            assert self.belongings()[0][2] == "HK"
            self.press("b")
        self.home_action("LOOK OUT")
        self.expect("VESPER / DAWN", 0)
        self.resume_from_sram()
        self.expect("VESPER / DAWN", 0)
        self.press("b")
        self.expect("SEL LOG", 17)
        self.capture("epilogue-flat")
        self.home_action("ENDING")
        self.resume_from_sram()
        self.expect("CHAPTER COMPLETE", 13)
        self.expect(ENDINGS[self.outcome][1], 12)
        assert not any("NEXT CHAPTER" in row for row in self.screen())

    def verify_outcome(self):
        tea_path = TEA_PATHS[self.outcome]
        assert (71, tea_path[-1]) in self.seen_scenes
        for title, day, option in zip(TEA_MENUS, (22, 36, 57, 57), tea_path):
            assert ((day, title) in self.menu_titles) == bool(option)
        if tea_path[1]:
            assert (36, "MY FISH LOOKS LIKE" if tea_path[0] == "BY THE FISH SIGN" else "I FIT ANCHOR LANE") in self.seen_scenes
        expected_scenes = SCENES[self.plan].keys()
        if self.outcome == "held":
            expected_scenes = expected_scenes - {(71, "BOTTOM BUTTON'S"), (71, "THERE IT IS. I'VE")}
        elif self.outcome == "ledger":
            expected_scenes = expected_scenes - {(71, "BOTTOM BUTTON'S"), (43, "IF THE VENT'S UP.")} | {
                (71, "DAY 18. SLIP 41."), (43, "LOW WATER. IT HAD"), (71, "LOW WATER. YOU"),
            }
        assert expected_scenes <= self.seen_scenes, ("Missing scenes", expected_scenes - self.seen_scenes)
        assert (29, "LONG COAT / REVIEW") in self.menu_titles
        assert (36, "HEART KEYS / GIFT") in self.menu_titles
        assert (50, "CASSETTE / LOAN") in self.menu_titles
        assert ((64, "CASSETTE / RETURN") in self.menu_titles) == (self.plan != "donated")
        assert ((71, "CASSETTE / RETURN") in self.menu_titles) == (self.plan == "home")
        assert self.support_views == SUPPORT_VIEWS.keys()
        held_items = {(22, 61), (71, 41)}
        routine_claims = set(CLAIMS) - held_items
        assert routine_claims <= self.claimed
        assert ((64, 65) in self.claimed) == (self.plan == "home")
        if self.plan == "returned":
            assert (71, "COAT / WASHED SLIP") in self.menu_titles
            assert (22, 61) in self.claimed
            assert ((71, 41) in self.claimed) == (self.outcome != "held")
            assert (71, "HEART KEYS / CLAIM") in self.menu_titles
        elif self.plan == "donated":
            assert not (held_items & self.claimed)
            assert (71, "HEART KEYS / CLAIM") not in self.menu_titles
        else:
            assert (22, 61) in self.claimed and (71, 41) not in self.claimed
            assert (71, "HEART KEYS / CLAIM") in self.menu_titles
            assert (71, "LONG COAT / CLAIM") in self.menu_titles

    def run(self):
        super().run()
        self.late = True
        self.route = self.outcome
        self.frames = self.late_frames
        if self.late_stack is not None:
            # Begin the route's watermark on a fresh boot at the chapter boundary.
            self.resume_from_sram()
        self.expect("CHAPTER COMPLETE", 13)
        self.expect(">NEXT CHAPTER", 14)
        self.capture("chapter-handoff")
        self.press("a")
        self.enter_shift(18)
        for index, day in enumerate(DATES):
            self.expect(f"D {day:02}", 0)
            if day == 50:
                self.resume_from_sram()
                self.expect("D 50", 0)
            self.inspect_custody(day)
            if day == 57 and self.plan != "donated":
                self.tape_receipt(returned=False)
            if day == 71 and self.plan == "returned":
                self.tape_receipt(returned=True)
            if self.audio is not None:
                if day == 18:
                    full_music = self.verify_late_music()
                elif day == 43:
                    self.verify_reduced_music(full_music)
            self.campaign_shift(day)
            if day == 43:
                self.verify_flat_notes()
            if day in (50, 64):
                self.visit(day)
            if day == 50:
                self.tape_at_home()
            if day == 64 and self.plan == "returned":
                self.finish_early_tape()
            if self.plan == "home" and day >= 29:
                self.coat_at_home(day)
            if day in (36, 71):
                self.gift_at_home(day)
            if day == 43 and self.audio is not None:
                self.verify_late_radio()
            if day == 71 and self.plan == "home":
                self.finish_campaign_handoffs()
            else:
                self.home_action("SLEEP")
                if day != 71:
                    self.advance_text()
                    self.enter_shift(DATES[index + 1])
        line, _ = ENDINGS[self.outcome]
        self.expect(line, 13)
        self.capture("closing-moment")
        self.resume_from_sram()
        self.expect(line, 13)
        self.advance_text()
        self.verify_outcome()
        assert any("COMPLETE" in row for row in self.screen()[12:16])
        assert not any("NEXT CHAPTER" in row for row in self.screen())
        self.capture("campaign-complete")
        self.resume_from_sram()
        self.verify_epilogue()
        play_matinee(self)
        play_year(self)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", nargs="?", type=Path, default=Path("build/nothing-left-to-claim.gbc"))
    parser.add_argument("--frames", type=Path, help="Write native screenshot evidence")
    parser.add_argument("--audio", type=Path, help="Write native PCM clips for the first campaign route")
    parser.add_argument("--runtime", type=Path, help="Write campaign stack/WRAM and PCM evidence using the adjacent linker map")
    parser.add_argument("--route", choices=tuple(ENDINGS), help="Run one campaign branch")
    parser.add_argument("--art-build", type=Path, help="Check all visitor portraits against the art export")
    args = parser.parse_args()

    layout = Layout.from_rom(args.rom) if args.runtime else None
    audio_path = args.audio or (args.runtime / "audio" if layout else None)
    audio = AudioEvidence(audio_path) if audio_path else None
    stacks = {}

    with tempfile.TemporaryDirectory(prefix="nltc-campaign-") as scratch:
        for index, outcome in enumerate((args.route,) if args.route else ENDINGS):
            rom = Path(scratch) / f"{outcome}.gbc"
            shutil.copyfile(args.rom, rom)
            stack = StackWatermark(layout) if layout else None
            if stack is not None:
                stacks[outcome] = stack
            portraits = (PortraitCapture(args.art_build, args.frames / "cast" if args.frames else None)
                         if outcome == "returned" and args.art_build else None)
            game = CampaignGame(rom, outcome, args.frames, audio if index == 0 else None, stack, portraits)
            try:
                game.run()
                if portraits is not None:
                    portraits.finish()
            except (AssertionError, KeyError, ValueError, StopIteration):
                print(f"{outcome} stopped at this native screen:\n" + "\n".join(game.screen()))
                game.capture("failure")
                raise
            finally:
                game.stop(save=False)
            print(f"Verified {outcome} campaign through day 365 and fresh SRAM reload")
            if index == 0 and audio is not None and layout is None:
                digest = sha256(rom.read_bytes()).hexdigest()
                lines = [f"ROM SHA-256: {digest}", "PyBoy PCM and APU activity across both chapters"]
                lines.extend(f"{cue}: {activity}" for cue, activity in audio.scenes.items())
                (audio.output / "campaign-audio.txt").write_text("\n".join(lines) + "\n")

    if layout:
        report(args.runtime, args.rom, layout, stacks, audio)


if __name__ == "__main__":
    main()
