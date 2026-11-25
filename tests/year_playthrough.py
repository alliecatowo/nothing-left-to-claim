"""Play the weekly shifts after the matinee with native controls and persistent saves."""

from pathlib import Path
import ast
import re

from edge_cases import V8_RECEIPTS, V7_TAIL, newest_payload, resume
from playthrough import Game, SHIFT_DATES


# Deposits in authored order. A plus denotes a group arriving together.
GOODS = ("KM VB SL+MN RS RN BT BG+HG FC MN TC NT VB TP+FR BN SC KM FC SL BT+RC WG LM TM MN+SL "
         "TC+WC NT+HG HB SC RS VB KM SL+MN BB TP+FR GB+RS EC+HG RN MN LP RN").split()
INVITES = {
    169: ("VESPER / ROOFTOP", "ON THE ROOF KIT", "KIT LEAVES A POD"),
    204: ("KIT'S NIGHT BUS", "KIT DIPS THE BUS", "THE BUS PASSES."),
    330: ("THE LATE FEES", "JUNE MISSES A BAR.", "UP THE DRAINPIPE"),
}
SEASONAL_TASKS = {120: "OIL THE DOOR", 190: "WATER THE MINT", 246: "BRUSH THE STEPS", 337: "DRY THE RAIL"}
VISIT_MEMORIES = {225: "THOSE PEAS WE ATE?", 323: "YOU SAT UP FRONT.", 358: "HEAR YOUR CHAIR?"}
DECISIONS = {
    113: ("TWO ON ONE SLIP", "SPLIT THE SLIP", "KEEP ONE SLIP"),
    148: ("FIRST PRINT", "THE WHOLE STREET", "THE KITCHEN SINK"),
    204: ("THE NEXT STOP", "LET KIT CALL IT", "CALL IT TOGETHER"),
    239: ("THE CHIPPED MUG", "TAKE IT HOME", "START A COIN CUP"),
    288: ("REHEARSAL WINDOW", "PROP IT OPEN", "DRAW THE CURTAIN"),
    316: ("ONE SHOP BELL", "HANG IT AT WORK", "KEEP IT WITH HER"),
    323: ("AT THE GLASS", "TAP TWICE BACK", "HOLD THE DOOR"),
    365: ("WHO HAS THE KEYS?", "GIVE IVO THE DESK", "WORK BESIDE IVO"),
}
STATION_REPORTS = {
    0: ("JUNE AT THE PIANO.", "LOW TIDE AT 05:40."),
    9: ("LAST BUS VIA THE", "FOG BEFORE SIX."),
    21: ("LIBRARY OPEN LATE.", "FROST BY MORNING."),
    30: ("THE LATE FEES LIVE", "ICE ON THE RAIL."),
    38: ("A YEAR OF FRIDAYS.", "THE TIDE IS STILL."),
}


def check_saved_dates(game, day):
    version, data = newest_payload(game.flush_sram())
    assert version == 8
    count = data[V8_RECEIPTS]
    start = V8_RECEIPTS + 1
    assert 1 <= count <= 176 and len(data) == start + count * 9 + V7_TAIL
    if day == 365:
        print(f"{game.outcome} day 365 journal: {count}/176 receipts in the reloaded save.")
    rows = [data[start + i * 9:start + (i + 1) * 9] for i in range(count)]
    decoded = [(row[2] + (256 if row[5] & 64 else 0),
                row[6] + (256 if row[5] & 128 else 0)) for row in rows]
    assert all(0 < intake <= changed <= day for intake, changed in decoded)
    assert decoded[-1] == (day, day)
    last = rows[-1]
    item = 8 + last[0] * 9
    assert data[item + 2] + (256 if data[item + 4] & 16 else 0) == day
    assert data[item + 8] == count
    if day > 255:
        assert last[5] & 192 == 192 and data[item + 4] & 16
    else:
        assert not last[5] & 192 and not data[item + 4] & 16
    game.boot()
    resume(game)


def read_latest_receipt(game, day, name, original, current):
    game.home_action("TICKETS")
    game.expect("TICKET HISTORY", 0)
    game.press("a")
    game.expect(name, 3)
    game.expect(str(day), 5)
    game.expect(str(original), 6)
    game.expect(str(current), 7)
    game.expect("RETURNED", 13)
    game.expect(str(day), 13)
    game.capture(f"day{day}-receipt")
    game.press("b")
    game.press("b")


def audit_station(game, week, day):
    service, forecast = STATION_REPORTS[week]
    game.tune_radio("NIGHT SERVICE")
    game.expect(service, 13)
    game.advance_text()
    masks, audible, _ = game.audio.record(game.machine, f"day{day}-night-service", 448)
    assert audible and any(mask & 1 for mask in masks) and any(mask & 2 for mask in masks)
    assert not any(mask & 4 for mask in masks)
    game.tune_radio("HARBOR FORECAST")
    game.expect(forecast, 13)
    game.advance_text()
    masks, audible, _ = game.audio.record(game.machine, f"day{day}-forecast", 448)
    assert audible and all(any(mask & channel for mask in masks) for channel in (1, 2, 4, 8))
    game.tune_radio("OFF")
    game.advance_text()
    masks, audible, _ = game.audio.record(game.machine, f"day{day}-radio-off", 45)
    assert not any(masks) and audible == 0


def play_year(game):
    # A full journal takes longer to checksum and commit on cartridge.
    game.settle_frames = 36
    variant = game.outcome in ("held", "donated")
    game.expect(">WORK NEXT FRIDAY", 14)
    game.press("a")
    years = SHIFT_DATES[SHIFT_DATES.index(99):]
    assert len(years) == len(GOODS) == 39
    decisions = set()
    remembers = set()
    closing_paths = set()
    heard_tea_signal = False
    # Compare the cartridge's decoded text cells to the actual authored page.
    # This catches a fast-close skip, a repeated seasonal page, or an off-by-one.
    week_source = (Path(__file__).resolve().parents[1] / "src/year_weeks.inc").read_text()
    closings = [ast.literal_eval(literal).upper().splitlines() for literal in
                re.findall(r'^      ("[^"]*") }', week_source, re.MULTILINE)]
    assert len(closings) == len({tuple(page) for page in closings}) == 39
    for week, day in enumerate(years):
        game.enter_shift(day)
        game.expect("23:00", 16)
        if game.audio is not None and week in STATION_REPORTS:
            masks, audible, _ = game.audio.record(game.machine, f"day{day}-after-the-room", 576)
            assert audible and all(any(mask & channel for mask in masks) for channel in (1, 2, 4, 8))
        goods = list(GOODS[week].split("+"))
        slip = 81 + week % 9
        pickups = [(slip, goods)]
        if day in (99, 176):
            pickups = []
        elif day == 106:
            pickups.insert(0, (81, ["KM"]))
        elif day == 183:
            pickups.insert(0, (83, ["VB"]))
        elif day == 113:
            pickups = [(83 if variant else 90, ["MN"]), (83, ["SL"])]
        deposits, closed = 0, False
        closing_path, closing_seen = None, False
        expected_closing = closings[week]
        if not variant and day == 323:
            expected_closing = ["KIT HOLDS UP THREE", "FINGERS. MIRI PUTS", "THE KETTLE ON."]
        if not variant and day == 351:
            expected_closing = ["SAL HEARS TWO TAPS", "AND TURNS. KIT HAS", "A SEAT FOR MIN."]
        for _ in range(95):
            rows = game.screen()
            footer = rows[17].strip()
            if footer.startswith("A USE"):
                break
            if "CHECK IN / NO." in rows[0]:
                assert int(rows[0][17:19]) == slip
                assert int(rows[16][3]) == len(goods)
                Game.operate_rack(game, day)
                deposits += 1
            elif "PICKUP / NO." in rows[0]:
                ticket, items = pickups.pop(0)
                assert int(rows[0][17:19]) == ticket
                assert int(rows[16][3]) == len(items)
                if day == 113:
                    game.capture(f"slip-{ticket}-{items[0]}")
                game.claim(items)
            elif "CLOSING SHEET" in rows[0]:
                closed = True
                if day == 365 and game.audio is not None:
                    masks, audible, _ = game.audio.record(game.machine, "day365-final-cadence", 600)
                    assert audible and any(mask & 1 for mask in masks) and any(mask & 4 for mask in masks)
                    assert all(mask & 10 == 0 for mask in masks)
                    assert not any(masks[-110:])
                if game.outcome == "ledger" and day in SEASONAL_TASKS:
                    closing_path = "manual"
                    game.expect("RIGHT DO EACH TASK", 15)
                    game.press("right")
                    game.expect("A " + SEASONAL_TASKS[day], 14)
                else:
                    closing_path = "quick" if game.read_closing_sheet(day) else "manual"
            elif footer.startswith("A CHOOSE"):
                title, first, second = DECISIONS[day]
                game.expect(title, 12)
                game.choose(second if variant else first)
                decisions.add(day)
                if day == 113:
                    game.expect("I'LL WAIT FOR MIN." if variant else "GIVE ME THE PEN.", 13)
                if day == 323:
                    assert not pickups, "Depot recognition came before Miri received her belongings"
                    game.expect("TA. SHE USED TO" if variant else "SHE TAKES HERS", 13)
                    game.capture("day323-answer-the-glass")
                if day == 365:
                    game.expect("HE PULLS A SECOND" if variant else "IVO TAKES YOUR", 13)
            elif footer.startswith("SEL RACK") or footer in ("A CONTINUE", "A MORE"):
                if day == 134 and rows[13].strip() == "I TAP TWICE. KIT":
                    heard_tea_signal = True
                if closed and [r.strip() for r in rows[13:16]] == expected_closing:
                    assert not closing_seen, (day, "closing repeated")
                    closing_seen = True
                    closing_paths.add(closing_path)
                if day in VISIT_MEMORIES and rows[13].strip() == VISIT_MEMORIES[day]:
                    remembers.add(day)
                game.press("a")
            else:
                raise AssertionError((day, rows))
        else:
            raise AssertionError(f"Day {day} did not reach the flat")
        assert closed and closing_seen and deposits == 1 and not pickups, (day, closing_seen, deposits, pickups)
        if day == 323:
            version, saved = newest_payload(game.flush_sram())
            assert version == 8 and bool(saved[-4] & 128) == (not variant)
            game.boot()
            resume(game)
            game.expect("VESPER / HOME", 0)
        if day in (183, 323):
            game.home_action("NOTES")
            excerpt = "D183. EARLY TURN." if day == 183 else (
                "D323. LAST RUN." if variant else "D323. ONE FOR REN.")
            game.read_flat_note("DEPOT ROTA", excerpt, f"day{day}-depot-carbon")
            game.press("b")
        if day == 351:
            game.home_action("MAKE TEA")
            game.expect("YOU PROP THE DOOR" if variant else "TWO TAPS BELOW.", 13)
            game.advance_text()
        game.expect(str(day), 0)
        if day in INVITES:
            where, going, staying = INVITES[day]
            game.expect("SEL INVITE", 17)
            game.home_action("GO OUT")
            game.expect("A LITTLE TIME", 12)
            game.choose("STAY HOME" if variant else "GO OUT")
            game.expect("VESPER / HOME" if variant else where, 0)
            game.expect(staying if variant else going, 13)
            game.capture(f"day{day}-outing")
            game.advance_text()
            game.resume_from_sram()
            assert "SEL INVITE" not in game.screen()[17]
        if day == 113:
            read_latest_receipt(game, day, "MIN'S COAT", 83, 83 if variant else 90)
        if day == 239 and not variant:
            game.home_action("BELONGINGS")
            positions, _ = game.belongings()
            game.belonging_focus(positions.index("LM"))
            game.expect("CHIPPED MUG", 16)
            game.press("select")
            game.expect("CHIPPED MUG", 0)
            game.press("b")
            game.press("a")
            game.belonging_focus(0)
            game.press("a")
            assert game.belongings()[0][0] == "LM"
            game.press("b")
            game.home_action("PLANT")
            game.expect("ONE DROP SEEPS OUT", 13)
            game.advance_text()
        if day in (253, 260, 365):
            check_saved_dates(game, day)
            game.expect("VESPER / HOME", 0)
            game.expect(str(day), 0)
            if day == 260:
                read_latest_receipt(game, 260, "WORK COAT", slip, slip)
        if game.audio is not None and week in STATION_REPORTS:
            audit_station(game, week, day)
        game.home_action("SLEEP")
    assert heard_tea_signal and "quick" in closing_paths
    if game.outcome == "ledger":
        assert "manual" in closing_paths
    assert decisions == set(DECISIONS)
    assert remembers == (set() if variant else set(VISIT_MEMORIES))
    ending = "TWO CHAIRS BY THE" if variant else "FROM UPSTAIRS YOU"
    game.expect(ending, 13)
    game.resume_from_sram()
    game.expect(ending, 13)
    game.advance_text()
    game.expect("NEXT FRIDAY", 0)
    game.expect("A LOOK ROUND", 16)
    game.capture("day365-next-friday")
    game.press("a")
    for _ in range(3):
        if "A PLACE" in game.screen()[17]:
            break
        game.capture("day365-memory-" + str(_))
        game.press("a")
    game.expect("YOUR OWN NO. 83", 12)
    game.press("b")
    game.press("a")
    game.expect(">TUCK INTO LINING", 14)
    under_glass = game.outcome in ("donated", "returned")
    if under_glass:
        game.press("down")
        game.expect(">SLIP UNDER GLASS", 15)
    game.press("a")
    result = "ONE CORNER CURLS." if under_glass else "YOUR THUMB SMOOTHS"
    game.expect(result, 12)
    game.resume_from_sram()
    game.expect(result, 12)
    game.press("a")
    endings = {(False, False): "YOU SHUT YOUR EYES", (False, True): "BEYOND THE RAIL, A",
               (True, False): "'SWAP?' SAYS IVO.", (True, True): "IVO TAPS THE 83."}
    game.expect(endings[variant, under_glass], 12)
    game.capture("day365-last-line")
    game.press("a")
    game.expect(">STAY IN THE FLAT", 13)
    game.expect("THE LAST TICKET", 15)
    game.capture("day365-ending")
    game.press("up")
    game.expect(">TICKET HISTORY", 16)
    game.press("a")
    game.press("a")
    game.expect("REN'S COAT", 3)
    game.expect("365", 5)
    game.expect("RETURNED", 13)
    game.expect("365", 13)
    game.press("b")
    game.press("b")
    game.resume_from_sram()
    game.expect(">STAY IN THE FLAT", 13)
    game.press("down")
    game.expect(">PLAY THE DOOR CALL", 14)
    game.press("a")
    game.expect("MATINEE / KEEPSAKE", 0)
    game.expect("BELL  PUNCH PUNCH" if game.outcome == "donated" else "BELL  PUNCH ZIP", 14)
    if game.audio is not None:
        masks, audible, _ = game.audio.record(game.machine, "day365-door-call-keepsake", 110, button="select")
        assert audible and any(mask & 2 for mask in masks) and any(mask & 8 for mask in masks)
        assert not any(mask & 5 for mask in masks)
    game.press("b")
    game.expect(">PLAY THE DOOR CALL", 14)
    game.press("up")
    game.expect(">STAY IN THE FLAT", 13)
    game.press("a")
    game.expect("365", 0)
    game.home_action("ENDING")
    game.expect("THE LAST TICKET", 15)
