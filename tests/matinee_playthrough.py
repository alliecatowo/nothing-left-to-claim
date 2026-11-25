"""Play the sunrise matinee from the Day 71 chapter ending."""

from playthrough import Game, SHIFT_DATES

SLIPS = {41: ("LC",), 72: ("TP", "RM"), 73: ("TC", "WG"), 74: ("FC", "BN"),
         75: ("BH", "SC"), 76: ("HB", "GB"), 77: ("EC", "AE")}


def first_pot(game):
    # Capture a complete 6/8 loop plus the first two bars of the repeat.
    masks, audible, answers = game.audio.record(game.machine, "first-pot", 720)
    assert audible > 350 and answers == {0x22}
    assert 0 < sum(bool(mask & 8) for mask in masks) < 60
    # The wave bass marks each dotted quarter. Its one written rest spans
    # two beats. A different meter or a missing bass voice fails this check.
    attacks = [i for i in range(1, len(masks)) if masks[i] & 4 and not masks[i - 1] & 4]
    intervals = [b - a for a, b in zip(attacks, attacks[1:])]
    assert len(attacks) >= 17 and set(intervals) == {36, 72}, intervals


def sound_desk(game, day):
    final = day == 92
    game.expect("MATINEE / DOORS" if final else "MATINEE / PRACTICE", 0)
    if final:
        game.expect("BELL  PUNCH ZIP", 13)
        game.press("select")
        game.expect("LISTEN", 14)
        game.press("b")
        game.expect("YOUR CALL", 14)
    elif game.outcome == "ledger":
        game.press("a")
        game.resume_from_sram()
        game.expect("PLAY THE DOOR CALL", 14)
        game.press("a")
        game.advance_text()
        game.expect("___   ___   ___", 15)
    game.press("a")
    game.press("b")
    game.expect("___   ___   ___", 15)
    game.press("a")
    game.press("right")
    game.press("a")
    game.expect("B UNDO    SEL HEAR", 17)
    if not final or game.outcome != "donated":
        game.press("right")
    game.press("a")
    game.press("select")
    game.expect("LISTEN", 14)
    if game.audio is not None:
        masks, audible, _ = game.audio.record(game.machine, f"door-call-{day}", 110)
        assert audible and any(mask & 2 for mask in masks) and any(mask & 8 for mask in masks)
        assert all(mask & 5 == 0 for mask in masks)
    else:
        game.machine.tick(110, True, False)
    game.expect("YOUR CALL", 14)
    if game.outcome == "ledger":
        # Replay through every native frame. A scene reload used to whiten
        # the whole LCD for several frames each time the instrument changed.
        desk = game.machine.screen.ndarray[8:78].copy()
        game.machine.button("select", delay=3)
        for _ in range(115):
            game.machine.tick(1, True, False)
            assert (game.machine.screen.ndarray[8:78] == desk).all(), "Desk disappeared during playback"
        game.expect("YOUR CALL", 14)
    game.expect("A OPEN THE DOORS" if final else "A KEEP THIS CALL", 16)
    game.capture(f"day{day}-door-call")
    if final and game.audio is not None:
        masks, audible, _ = game.audio.record(game.machine, "door-call-in-room", 635, button="a")
        opening = next(i for i, mask in enumerate(masks) if mask & 5 == 5)
        assert audible > 290
        for eighth in range(3):
            start = opening + eighth * 12
            assert any(mask & 8 for mask in masks[start - 1 if start else 0:start + 12])
        # The pulse carries bell and punch. The choice for the third eighth
        # either replaces its pulse with zipper noise or sounds another punch.
        third = masks[opening + 26:opening + 34]
        assert any(mask & 2 for mask in third) == (game.outcome == "donated")
        assert all(mask & 10 == 0 for mask in masks[opening + 578:opening + 610])
    else:
        game.press("a")


def play_matinee(game):
    other = game.outcome in ("donated", "held")
    choices = {
        "SIGN FOR THE DOOR": "CHALK AN ARROW" if other else "DRAW A PIGEON",
        "THE SPARE BENCH": "BESIDE THE DOOR" if other else "BESIDE THE BAND",
        "ONE LAST SONG": "TAKE THE FLOOR" if other else "STAY AT THE DESK",
    }
    game.expect(">PLAY THE MATINEE", 14)
    game.press("a")
    signed = set()
    for day in (78, 85, 92):
        game.expect(f"SHIFT {SHIFT_DATES.index(day) + 1:02}/{len(SHIFT_DATES)}", 0)
        game.expect(f"FRI D {day}", 0)
        game.expect("7 DAYS LATER", 12)
        game.resume_from_sram()
        game.expect(f"FRI D {day}", 0)
        game.press("a")
        game.expect("05:40", 16)
        game.capture(f"day{day}-daybreak")
        if day == 78 and game.audio is not None:
            first_pot(game)
        seen = set()
        for _ in range(160):
            rows = game.screen()
            footer = rows[17].strip()
            if footer.startswith("A USE"):
                break
            if rows[0].strip().startswith("MATINEE /"):
                sound_desk(game, day)
                seen.add("sound")
            elif footer.startswith("A CHOOSE"):
                title = rows[12].strip()
                game.choose(choices[title])
                if title == "ONE LAST SONG":
                    game.expect("LEAVE ME THE PEN." if other else "THEN BUDGE UP.", 13)
                    image = game.machine.screen.ndarray.copy()
                    game.resume_from_sram()
                    game.expect("LEAVE ME THE PEN." if other else "THEN BUDGE UP.", 13)
                    assert (game.machine.screen.ndarray[8:96] == image[8:96]).all()
                    game.capture("matinee-floor" if other else "matinee-shared-desk")
                seen.add(title)
            elif "CHECK IN / NO." in rows[0]:
                Game.operate_rack(game, day)
            elif "PICKUP / NO." in rows[0]:
                slip = int(rows[0][17:19])
                game.claim(SLIPS[slip])
                signed.add(slip)
            elif "CLOSING SHEET" in rows[0]:
                if day == 78 and game.audio is not None:
                    masks, audible, _ = game.audio.record(game.machine, "first-pot-coda", 480)
                    assert audible and any(mask & 1 for mask in masks) and any(mask & 4 for mask in masks)
                    assert all(mask & 10 == 0 for mask in masks[72:])
                    assert all(mask == 0 for mask in masks[-110:])
                game.read_closing_sheet(day)
                seen.add("closed")
            elif footer.startswith("SEL RACK"):
                game.press("a")
            elif footer in ("A CONTINUE", "A MORE"):
                seen.add(rows[13].strip())
                game.press("a")
            else:
                raise AssertionError((day, rows))
        else:
            raise AssertionError(f"Matinee did not close on day {day}")
        assert "closed" in seen
        if day == 78:
            assert "SIGN FOR THE DOOR" in seen
            assert (41 in signed) == (game.outcome == "held")
        if day == 85:
            assert {"sound", "THE SPARE BENCH", "YOUR CHALK ARROW" if other else "SOMEONE READ OUR"} <= seen
        if day == 92:
            assert {"sound", "ONE LAST SONG", "YOUR BENCH IS BY" if other else "YOUR BENCH IS UP",
                    "YOU CHANGED IT!" if game.outcome == "donated" else "THE WHOLE BACK ROW"} <= seen
        game.home_action("SLEEP")
    assert set(range(72, 78)) <= signed
    game.expect("YOU KICK OFF ONE" if other else "YOU LEFT THE DESK", 13)
    game.resume_from_sram()
    game.advance_text()
    game.expect("CHAPTER COMPLETE", 13)
    game.expect("CHALK ON YOUR SHOE" if other else "TWO ON THE BENCH", 12)
    game.capture("matinee-ending")
    game.press("down")
    game.expect(">PLAY THE DOOR CALL", 15)
    game.press("a")
    game.expect("MATINEE / KEEPSAKE", 0)
    game.expect("BELL  PUNCH PUNCH" if game.outcome == "donated" else "BELL  PUNCH ZIP", 14)
    game.press("b")
    game.expect("CHAPTER COMPLETE", 13)
    game.press("down")
    game.expect(">STAY IN THE FLAT", 16)
    game.press("a")
    game.expect("SEL LOG", 17)
    game.home_action("ENDING")
    game.expect(">STAY IN THE FLAT", 16)
    game.press("down")
    game.expect(">WORK NEXT FRIDAY", 14)
