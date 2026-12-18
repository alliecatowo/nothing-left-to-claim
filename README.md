# Nothing Left to Claim

[![Release](https://img.shields.io/github/v/release/alliecatowo/nothing-left-to-claim)](https://github.com/alliecatowo/nothing-left-to-claim/releases)
[![License: MIT OR Apache-2.0](https://img.shields.io/badge/license-MIT%20OR%20Apache--2.0-blue)](#license)

Run the coat check beneath HERE, FOR NOW for a year in Vesper. Check belongings in and out, choose what to say across the counter, and take the things you actually keep back to Ren's flat.

![Val changing shoes, the Electrician and Min at the counter, and the objects in their coat pockets](media/at-the-counter.png)

The [1.0 release](https://github.com/alliecatowo/nothing-left-to-claim/releases/tag/v1.0.0) includes the playable cartridge, the **three-minute official story trailer**, and a separate gameplay film. The story trailer follows a marked cigarette to the last ferry, with original illustrations, cartridge footage and a stereo score. Load the `.gbc` in a Game Boy Color emulator to play. The earlier [*The Last Boat* preview](https://github.com/alliecatowo/nothing-left-to-claim/releases/tag/preview-d6ed9e8e) also has a short film and a silent GIF.

The Game Boy Color campaign opens on days 1, 8, and 15. A second chapter follows the club through day 71. A third opens the room at sunrise on days 78, 85, and 92. From there you can take every Friday through Day 365. Ren works 53 Fridays and one extra Monday, making 54 playable shifts. Fourteen recurring visitors bring 44 separately tracked belongings to the sixteen-hook rack. Three coats also carry optional pocket keepsakes.

## Play

Open the [local player](http://127.0.0.1:8726/) in the Codex browser while the preview server is running. The player runs the compiled cartridge in Binjgb. Click the screen to focus the game and enable audio. The browser sound button mutes the player without changing cartridge settings.

The playable checkpoints each have their own browser save slot. Press **Z** on **Return to work** to meet Kit on [Day 99](http://127.0.0.1:8726/?chapter=day99) or find Val on the boot bench on [Day 106](http://127.0.0.1:8726/?chapter=day106).

To try the ending, open the [final Friday checkpoint](http://127.0.0.1:8726/?chapter=day365). It starts at the beginning of Ren’s last scheduled shift and uses a third, separate browser save. You can work that shift, spend the evening at home and play the following Friday’s epilogue. The final menu keeps Ren’s flat, ticket history and last ticket within reach.

| Action | Browser | Handheld |
|---|---|---|
| Move focus or turn an object | Arrow keys | D-pad |
| Interact, advance, confirm | Z | A |
| Back, undo, or view ticket history at the counter | X | B |
| Open the rack, examine an item, replay a dialogue page | Shift | Select |
| Pause, save, open Help, or change settings | Enter | Start |
| Pack a promised return when prompted in Items | Enter | Start |

New games start outside the club and follow Ren downstairs to the coat check. B skips the introduction. Start opens illustrated help during the intro, and **How to play** is available in the Start menu during play. The counter highlights the next action. When Ella arrives with her arms full, choose whether to take her coats or her bags first. At intake, choose an empty hook for each item. Its icon and ticket appear on that hook while the check-in is pending. At pickup, an asterisk marks each item the guest is collecting. A plus marks a hook you’ve picked. B undoes the last pick, and A confirms the group once it’s ready. The filled highlight always follows your cursor. In rack browse, A starts a move and marks the source hook until you place the item or cancel with B. At the counter, B opens ticket history. Browse with the D-pad and use A for the original and latest ticket, last hook, depositor, stated owner, and outcome. Press Select in the list to show only tickets for items still on the rack. During the Regular’s lost-ticket request, Select shows his original slip while you decide which detail to check. Items with a hold or unclaimed status show H or U on their rack cell. Browse the rack to see if the Burgundy bag’s zipper or the jacket’s flap was left open. To explore a close-up, use left and right to turn the item and A for the action shown. Up and down focus an alternate detail where one is available. If Ren removes the photo from the jacket, the handover asks whether to return the jacket alone or put the photo back when it is still in the bag. The jacket flap stays as you left it. Select closes it while viewing the inner pocket. Start opens options for text speed, hotspot labels, scene motion, music, and effects.

When a guest asks for two things side by side, the rack marks open neighboring hooks with `*` and puts the cursor on the first one. You can pick another empty hook and still check everything in. The Regular responds to where you have his bell and pin when he returns. Pickups start on the first eligible hook, and rearranging items marks open destinations with `*`. A `T` means a small item is in a padded tray that takes up one rack position.

At home, **Items** lists the six places in the room together. The box and travel bag sit underneath, each with a four-slot capacity count. The highlight starts on an unpacked promise when one is due. Move it to see an object's full name, or press Select to examine the object. From the room, left jumps to the box and right jumps to the bag. A starts a move and marks every spot that can accept it. If two items can trade places, the screen names the object you’d swap with. A promised return shows `!` until it’s packed and `+` in the bag. Press Start on the item to pack it in the first empty bag slot. The highlight follows it into the bag. When the bag is full, Start opens a swap that you confirm with A. **Radio** opens the tuner. Choose the nightly ferry broadcast, the harbor forecast, interference between stations, or Off. Your station survives a reload during the evening. Later, Leon can lend you a cassette. The tuner offers **Play cassette** while you have it at home. Packing it for return stops playback. **Look out** opens a seven-minute dawn sequence. You can read the window note with A, leave with B, or pause with Start. Continuing from a save restores the watch if you left the game while it was open. If you accepted a rooftop or pier invitation at work, Select opens the choice to go out when you're back at the flat.

**Notes** opens the papers Ren has kept, including directions or a line from a conversation that actually happened. You can reread them after the ending. **Tickets** opens the work log from the flat. It changes to **Go out** while there’s an invitation to answer.

Five pieces of **Ren’s post** arrive over the year. Open **Notes** at the flat and press Right. The first envelope has a rent stub with no name on the bell. You choose what Ren does with it. Later papers remember the answer. At the old baths, Ren’s sign for Nell becomes something Kit recognizes on her rounds. Missed post waits in order, including in the flat after the final shift.

Open **Ren’s workbook** from Start, or press Select in the flat’s Notes. Check in a first item to practice **Trace a ticket**. Once learned, Select on a live slip in the counter log takes you to its current hook. Check in a group on one slip to practice **Gather a slip**. During a group pickup, select one matching item, then press A on the same hook to stage the remaining pieces. B undoes one pick at a time. A on the confirmation hands the items back.

At closing, **Count the tickets** opens the closing sheet. It shows how many items from that shift were checked in and picked up, what remains on the rack, and what’s in the donation crate. Select opens the rack’s receipts. On a quiet night you can sign and turn off the lights in one step. Right lets you do the closing tasks yourself. An item due for review or a donation waiting to go out brings you through the full routine. If the crate contains a donation, the lights-out action tells you it will be sent.

When the next shift starts, its date card shows the weekday, how many days passed, and a detail from the room. Press A to open the counter. If you power off while the card is open, **Return to Work** brings you back to it.

The cartridge saves committed work and home actions. **Return to Work** resumes the latest valid checkpoint. The browser player keeps the battery save in browser storage for this local address. Save format 8 imports versions 1 through 7, including claims still waiting on the rack. Imported ticket history starts with the latest custody records those saves contain. The first two endings follow the ornament and the long coat. Day 92 remembers who spent the encore with Ren. The anniversary remembers who holds the desk keys. A restart before you advance that moment resumes it after any committed returns. At the first chapter ending, **Next chapter** starts Day 18. **Stay in the flat** keeps the apartment open for rearranging belongings, tuning the radio, or watching the dawn after any chapter. Use Select in the flat to read ticket history or B to go back to the ending. On Day 71, Ren can ask for a physical detail, read and confirm the original check-in slip, or keep the coat on hold pending another visit. A mismatched entry stays readable and sends you back to the other options.

Ella returns with a hand-drawn map to her sister's tea hatch. You can walk the route by landmark or street name, then decide who gets to read the directions. Check the flat's Notes for a map Ella leaves with you.

**Play the matinee** continues a completed Day 71 save. You help put up the sign, choose where to put the spare bench, run six new group tickets, and settle the long coat if the original ticket is still on file. An eight-bar tune in 6/8, *First Pot*, accompanies the morning shifts. It falls quiet at the sound desk, where left and right choose the bell, punch, or zipper. A adds one sound and B undoes it. Select plays your sequence. After the third sound, A keeps the call. A week later the room knows it, and you can open the doors with the original sequence or a variation. The final screen lets you replay your performance.

**Work next Friday** continues a completed Day 92 save. Through the year, Sal and Min can use separate slips, Kit learns to call the bus stops, Val changes jobs, and June's choir plays its first paid gig. The Go out option in the flat lets Ren shell peas on the roof, ride Kit's bus, or hear the choir. Notes keep papers from the evenings Ren attends.

In the browser, **Save files** downloads the live cartridge save as an 8 KiB `.sav`. To bring a save into the browser, choose the file and select **Load selected save**. The game verifies the file before replacing anything and keeps your preceding save under **Restore previous save**.

Four more belongings turn up over the year. Open June’s red score to page four, turn Ella’s hem gauge, unroll Miri’s fare roll or turn over Leon’s test pressing. Each owner can ask about the detail Ren has seen. In the flat, **Notes** also holds the ferry stencil from Nell’s brush roll, Kit’s transfer after the bus invitation, and June’s set list after the gig invitation. The set list lets you tap the case three times and leave the fourth beat for May.

At the rack, examine the Electrician’s coat, Flower Boy’s raincoat or Min’s coat. Open the pocket with A. B closes it straight away. A lets Ren turn the pack or bottle, or lift the paper in Min’s tin. What Ren noticed can change what the guest says at pickup. A coat that stays in Ren’s custody keeps the contents it arrived with.

The fourteen visitors have a second angle at their counter encounter and in dialogue. If you wait, they turn once and settle while the controls stay active. **Start → Scene motion → Calm** keeps the first pose. The browser player’s **Art gallery** opens in its own tab. Select a visitor or a counter scene with **Turn head** to compare its two drawings. You can also browse the working poses, rooms, inspection views, papers, and 44 inventory icons.

## Build and verify

The tested toolchain is GBDK-2020 4.5.0, the ModRetro plugin's GB Studio 4.3.2 Binjgb runtime, and PyBoy 2.7.0. The game is standalone C, and the art exporter uses Python's standard library.

```sh
make
make verify
python3 -B tools/preview.py
```

The default compiler path is the macOS ModRetro toolchain directory. For another installation, set `GBDK=/path/to/gbdk` and `PYBOY_PY=/path/to/pyboy/python` when running make. `make test` runs the host checks without PyBoy.

`make verify-preview` uses Node.js and both emulators to round-trip a real checkpoint, including its rack and receipt history. It also checks that a corrupt checkpoint is rejected when both copies are unusable, and that a healthy older copy can still load.

`tests/hardware/audio_mix.py` uses the PyBoy environment to compile and play the cartridge mixer in isolation. It checks the year and matinee scores, including the crowded and quiet mixes, the four radio modes, and priority between simultaneous effects. Pass `--output build/audio-mix` to keep the PCM recordings.

- `build/nothing-left-to-claim.gbc` is the 1 MiB CGB-only MBC5 cartridge with an 8 KiB battery save profile.
- `build/memory.txt` records the linker areas and exact ROM digest. `build/runtime/runtime.txt` and `build/campaign-runtime/runtime.txt` record observed stack and audio behavior for the same ROM.
- `build/test-frames/`, `build/campaign-frames/`, and `build/edge-frames/` hold native emulator screenshots. `build/art_manifest.json` records each plate's dimensions, tile count, and bank.
- `build/campaign-frames/cast/` contains the fourteen speaking portraits as encountered in play. The campaign test matches both angles for each speaker against both VRAM banks during live dialogue.

## Verification

The full playthroughs verify every arrival date and elapsed interval. The chapter transition also survives an interrupted save after the date card was acknowledged, with the earlier card and its rack custody restored together.

Nine first-chapter playthroughs cover restraint, recorded acquisition, early taking followed by admission or concealment, donation, three ways to handle the nested photograph, and connection with a loan. Five full campaign routes continue through Day 365 and test direct recovery of the long coat by garment detail or check-in slip, donation, a recorded release followed by a return from home, and a hold with a Day 78 review date that survives the chapter ending and can be settled on Day 78. Later tests include a thirteen-hook rush, an optional gift and its later claim, a callback that depends on what Ren asked weeks earlier, and three successive morning handoffs with a cold boot between returns. The runs cover declining, playing, and returning Leon’s cassette, preserving its original check-in receipt through the loan. They also verify accepting or declining both outings, a cold boot with an invitation pending, and Miri recovering the thermos a week after asking for a hold. One route rereads all seven notes after restarting in the completed flat. Other routes confirm that notes from skipped conversations or declined outings are absent.

Targeted native scenarios fill all sixteen hooks and verify their icons, page through the corresponding slips, reject a mismatched claim entry, restart before using an unconfirmed slip, reconcile two dates sharing a slip number, restart on both sides of signing the closing sheet, check all 59 inspection views, resume an in-progress transaction after opening Help, keep the jacket flap and bag zipper open or closed across cold boots, discard uncommitted zipper changes on an interrupted intake, recover after an interrupted save between the two replies to a public disclosure, swap two apartment items and verify both positions after a cold boot, pack a promised return with all four bag slots occupied, unpack and repack it, verify both slow text and replay, run the full seven-minute dawn scene and resume it after power-off, check save migration and invalid-copy fallback, interrupt one-time gifts, and verify the receipt for an object that was moved, checked back in, or reported missing. The opening routes also pick items from a crowded rack, reject a wrong ticket and an item staying on the same ticket, and inspect and undo pending placements. Full routes check the split slip, retained mug, three evening visits, seasonal choices, both anniversary endings, and dates on either side of Day 255. All five full routes cold-boot before advancing their closing moments, reopen ticket history and the apartment after the ending, then cold-boot in the flat and at the dawn window. The sound audit samples the matinee’s eight-bar theme and coda, Ren’s three-sound call, both 16-bar club tracks, quiet closing codas, early and late radio broadcasts, the harbor interval signal, interference after a cold boot, and home and object effects. The work mix grows denser when nine or more hooks are occupied.

The placement tests check both of Ella’s responses, padded tray labels, and the Regular’s two pickup responses. They also test a blocked neighboring hook, a cold boot after separating his items, and moving them together while he waits at the counter. Holding A on the last unconfirmed placement leaves the transaction waiting for a separate confirmation press.

The [hardware test notes](tests/hardware/README.md) cover a separate SRAM diagnostic and the tests still needed on a physical cartridge. Physical screen readability, speaker levels, the 1 MiB boot, and save retention are pending.

## Source

- `src/content.c`, `src/campaign.c`, and `src/matinee.c` hold the shift schedules and dialogue. `src/tea_map.c` follows Ella’s directions, and `src/matinee_sound.c` runs Ren’s playable door call.
- `src/year_weeks.inc`, `src/year.c` and `src/visitors.c` hold the weekly encounters, six new visitors and their decisions.
- `src/world.c` and `src/world_transfers.c` own custody, slots, and transfers. `src/ledger.c` retains the work tickets, and `src/save.c` maintains two independently committed SRAM copies.
- `src/game.c` routes scenes. `src/render.c` swaps a complete tile map at vertical blank, and `src/font.c` supplies mixed-case dialogue, amber labels, and filled selection highlights. `src/game_help.c` draws the intro and reference guide. `src/rack_ui.c` draws the rack, pending items, and pickup cues. `src/options.c` and `src/hotspots.c` implement assistance settings and inspection focus.
- `src/audio.c` contains the original four-channel score and effects. `art/README.md` describes the editable art and converter.

The master specification is `Nothing_Left_to_Claim_Master_Specification.docx`. See [decisions](DECISIONS.md) for the save and cartridge layout and [credits](CREDITS.md) for project and tool attribution.

## License

Licensed under either of [Apache License, Version 2.0](LICENSE-APACHE) or [MIT license](LICENSE-MIT) at your option.

Unless you explicitly state otherwise, any contribution intentionally submitted for inclusion in this project by you, as defined in the Apache-2.0 license, shall be dual licensed as above, without any additional terms or conditions.
