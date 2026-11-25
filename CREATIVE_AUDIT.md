# Nothing Left to Claim · Creative audit

24 November 2026 · Original audit of Game Boy Color build `33aa9e388e5a`

## The last Friday

On the previous cartridge I played both versions of the anniversary. Ivo either took the keys or pulled a second chair up to the rail. Ren went home, slept, read three lines, and landed on the same completion menu. The two choices already implied different futures. The missing part was the first ordinary night of living in one of them.

Day 365 now gives Ren a customer’s view of the job. You check in your own darned coat, collect it on ticket 83 and decide who will work Fridays. After the final night at home, the epilogue jumps to the following Friday. If you handed Ivo the desk, you can come downstairs to hear a song. If you chose to share the job, he has already set out two cups. The playable calendar still ends on Day 365.

At the counter, something from your year comes back. The long coat can brush your knee, still fit its owner, or still be upstairs where you carried it. If you and the Regular spoke about the photograph, the way he handles his cuff can carry the memory instead. A second detail belongs to Ren’s life outside work. Someone who left the letters unopened and declined every outing can still know the squeaky hinge well enough to reach for the oil at the same instant as Ivo.

The last input is to put the punched ticket somewhere. Under glass it fills the pale square Ren saw at closing. Inside the coat it lies against the map lining, across a bus stop that no longer exists. Either placement can close either working arrangement. There are four last lines, two sound cues that die away into room tone and silence, and enough time to leave the final image on screen. The flat and ledger remain accessible. A replay keeps the ticket where the player left it and remembers the personal detail as it was that night.

The completed cartridge has 247 illustrations and eight available scene IDs. The gallery includes the three ticket drawings. [Play the last shift](http://127.0.0.1:8726/?chapter=day365) · [The final ticket artwork](http://127.0.0.1:8726/art/papers.html#year-ticket-held)

## What made it into the year

The first fifteen playable shifts still take Ren from Day 1 to Day 92. The date counts days in Vesper, including the ones when Ren is away. The finished year adds thirty-nine playable Fridays. The last shift is number 54, on Day 365. Across the year Ren works fifty-three Fridays and one Monday.

**The counter.** Val sits forward on a bench to change her shoes. Her stocking, bare heel and wet work boots stay in place when she looks up. Kit steadies both mugs as she turns. Sal and Min reach for a single slip from opposite sides. All fourteen guests now have a working pose and a speaking pose that can change while the player waits. I kept thirteen existing first-angle close-ups after checking how their faces read at handheld size. In side-by-side trials a wider crop cost Ella her catchlight and softened the Cleaner’s glasses. Of the 236 earlier plates, 223 now have a different native image. Eight additional scenes bring the cartridge to 244. [Cast in the gallery](http://127.0.0.1:8726/art/) · [Val on Day 106](http://127.0.0.1:8726/?chapter=day106)

**The job.** The rack now helps Ren recover from a wrong hook or ticket while leaving the actual placement in the player’s hands. Routine Friday closings have a quick exit that still lets the last small thing in the room register. At home Ren can put a name on the bell, try a sister’s brush, paint the stall sign and decide what to do with the first pay packet. Ren’s two workbook lessons teach practical rack skills. Those are separate from the private details a guest entrusts to a coat.

**What people carry.** The Electrician’s first soft pack gives under Ren’s thumb. The hard pack that comes back has two ferry tickets and one cigarette marked with an L. Her pickup line gives that little mark a second life. Min keeps a half-smoked joint and a grocery list in a peppermint tin. Flower Boy keeps an old amber bottle. What changes inside it depends on when he brings the coat back. Ren can leave each pocket closed. Across the room, Kit and Miri develop a two-tap knock. The player gets a chance to answer it weeks later. [Pocket illustrations](http://127.0.0.1:8726/art/belongings.html#pocket-lighthouse)

**The cartridge.** Build `d6ed9e8e07b9` reached Day 365 and reloaded on all five tested campaign routes. Across 4,900 rendered frames all 28 idle pose transitions displayed exactly one image change and kept the LCD enabled. The title now selects an existing save by default. The year-end ledger contained 135 or 136 receipts out of 176. A separate test filled it completely and interrupted a save between writes. Physical display, speaker and battery retention checks remain open until the Chromatic arrives. [Finished ROM](build/nothing-left-to-claim.gbc) · [Runtime measurements](build/campaign-runtime/runtime.txt)

**Room to add more.** The current illustration index has eleven available entries. A new room or a single illustrated paper can use one. An additional regular illustrated at the counter and in dialogue, with two angles of each, would use four before giving them a separate encounter or belonging. The art packer has 53,836 bytes spread across its ordinary banks, including one entirely free 15,000-byte art allocation. A new independently tracked belonging also needs an icon, a custody record and a save migration. Extra conversations and returns that use existing art do not consume an illustration entry. [Scene directory](build/art_manifest.json) · [Cartridge map](build/memory.txt)

The following sections are the observations and proposals from the earlier fifteen-shift build.

## The game I would make from this build

I would keep the coat check small and let the city get bigger on its far side. The moment I would put on the back of the box is Ren returning a leather jacket. The guest's fingertips cover the last stitch of the repaired cuff. Ren could have finished the entire job without opening the inside pocket. If you did open it, the same pair of waiting hands means something else. The job, the drawing and the choice are all doing work in that scene.

Too many other visits have a different rhythm. A person appears in the usual spot, says a good line, hands over two objects and comes back to collect both. It's easy to play and surprisingly hard to remember who stood there afterwards. I'd spend the next round on what a visitor physically does to the room, what Ren can do in response, and what remains when both have gone. That gives a larger cast somewhere to live. [Jacket decision as played](build/test-frames/photo-jacket-decision.png)

## How fifteen shifts reach Day 92

Day 1 is a Friday. Day 92 is the Friday exactly thirteen weeks later. Counting both ends gives **fourteen Fridays**. Ren also works **one Monday, Day 18**, between Fridays 15 and 22. That makes fifteen playable shifts. The date is a story-calendar date. Only selected shifts, their time at home and certain morning handoffs are playable. The number says nothing about how many hours a first playthrough takes. [Calendar](src/world.c) · [Arrival cards](src/game_help.c)

| Chapter | Playable dates | What those dates do |
|---|---|---|
| First three nights | 1, 8, 15 | Learn the job, notice Ella's changing routine, decide how to handle the ornament and the photograph. |
| The club over time | 18, 22, 29, 36, 43, 50, 57, 64, 71 | A long coat stays behind. A bus stop moves, a shop opens, two more visitors arrive, promises come due. |
| Sunrise matinee | 78, 85, 92 | Help people coming off work put on their own show. The counter opens at 05:40. |

The current cards tell you the elapsed interval. The counter can still read `HERE, FOR NOWD 01`, and the chapter transitions offer completion before more shifts become available. I'd put **Shift 4 of 15** and **Monday · Day 18** on separate lines of the arrival card. Give that exceptional Monday an explicit reason in the fiction. Someone ringing Ren to cover would tell us more about their employment than another calendar explanation. [Actual Monday arrival](build/campaign-frames/returned-day18-arrival.png)

## What the playtests found

| Observation in the current ROM | Consequence for the design |
|---|---|
| From a fresh title screen, 44 consecutive A presses completed seven transactions and selected the first item in a two-item pickup. Ella's coats ended up side by side automatically. The first dialogue menu appeared after 56 inputs on this route. | The first exchange teaches the job successfully. The player can then keep succeeding long after the lesson is over. Give the next group one gentle decision that changes something visible. |
| On that two-item pickup the cursor stayed on the already-picked coat. Another A produced `ALREADY PICKED`. The footer offered inspection and undo, while the next useful action was moving to the other starred hook. | Keep independent selection and undo. In this state, say “Move to next *”. Keep the current item's identity visible. Shorten the instructions again after the player demonstrates the action. |
| The returned-coat route used five closing commands on every date, 75 in all. On Day 57 the tester counted 15 greetings and 39 rack A presses. This included a deliberate rush with two four-item groups. | Preserve one genuinely crowded shift. On an uneventful night, let the signed sheet carry Ren through routine closing. When a coat is due, a donation leaves or somebody waits by the door, stop and give that action time. |
| The flat's redesigned inventory shows room surfaces, box and bag together. Packing a promised item keeps it selected. The quick horizontal jump between containers is still easy to miss. Making tea and checking the plant each return the same interaction text on repeat visits. | A small navigation hint would finish the inventory work. Give the kettle or the kitchen window two or three authored changes over the season. Leave the player free to go straight to bed. |

These are controller observations on specific routes. Players can move and inspect earlier than this A-only experiment. Its value is showing how long the game can run before a newcomer has to form an intention. The absence of a measured human first-play duration is worth keeping separate from emulator completion times. [Opening schedule](src/content.c) · [Closing sequence](src/game.c) · [Rack view](src/rack_ui.c)

The purple band already answers “where is my cursor?” The harder question is “what am I agreeing to?” In the jacket scene, **Photo is in bag** leaves out whose bag. I would write **Photo in your bag** above **Return jacket only** and **Tuck photo inside**. In the rack, an asterisk means a requested item on pickup and a suitable location during placement. Keep the full sixteen-hook overview for people who plan ahead. Give the active guest, the thing in hand and the next verb first claim on the text rows. Keep the small item codes as a secondary reference. [Jacket and inventory screens](build/matinee-gameplay.png)

## Art direction at the size people actually play

Of the eight portraits on the supplied sheet, seven use the across-counter framing. The eighth is the Regular's special handover shot. Seeing them together exposes a disparity in how much attention the game gives each face. In four Day 1 portraits I compared with the empty room, **81–85% of the 160×88 illustration was pixel-identical**. That reuse establishes a familiar workplace. What hurts the figures is where the strong shapes land. A bright hanger cuts across snapping fingers. The stair wedge often gets the brightest, cleanest contour in the shot. The top of the counter hides the hands just as an exchange ought to become interesting. [Cast sheet](build/matinee-cast.png) · [Room compositions](tools/art_rooms.py)

Keep the wide view for finding your bearings. Use a nearer view when two people negotiate, a view along the counter when guests interrupt each other, and an insert when a hand changes custody. Clear the strip of wall directly behind the acting hand or the eyes. Give shiny leather one hard edge, wool a broad fold and glasses a glint that leaves the pupil visible. Test those choices after tile conversion at native size. I would first hold a pose longer or move a wrist four pixels. A generic talking-mouth loop would do little for these particular scenes.

| Visitor | What reads now | What I would redraw or stage |
|---|---|---|
| The Regular | The waiting fingers and repaired cuff carry the close-up. The continuous silver band at the temple can read as fabric. | Break the silver into tapered locks. Keep his eyes on the jacket until Ren has made the decision. |
| Ella | The silver ring and scarf are good hooks for recognition. Her bags are central to the story and seldom affect how she stands. | Let the blue bag pull one shoulder down. On the first night she arrives without it, let that shoulder stay high for a beat. A returning player could notice before she speaks. |
| Flower Boy | His bouquet breaks the usual silhouette. At handheld size the pale bows merge into the wrapping. | Show one hand holding the stem bundle tight while the other tries the knot. Put the second bow against dark paper. The player should be able to tell he succeeded from the pose. |
| The Cleaner | Reaching for the ledger communicates authority immediately. The glasses and rack lines cross the same patch of face. | View the book from Ren's side as it slides across. Later let the Cleaner appear on the guest side with both hands empty. Make that rare change of side an event. |
| The Electrician | The raised hand and grin finally give the joke a body. The fingers overlap a hanger. | Clear space behind the hand and let the wrist mark two beats from upstairs. Keep the quieter stance at the pier. Give ordinary happiness as much visual attention as a difficult conversation. |
| The Tourist | Cap and camera are readable. The lens can hold the eye longer than her face. | On the ornament claim, the camera hangs idle. She tips her glasses and turns the chipped edge toward the light. We should see what she recognizes. |
| Miri | Brim and badge establish an outline. Her coat falls into the rack, and the desk hides much of her at work. | Bring the thermos lid into the foreground. She puts the lid down before asking for a hold, then realizes she still needs it for a cup. Let Ren wait while she picks it up. |
| Leon | Glasses and ochre workwear give him a palette. His care for the cassette is more specific than the standard pose. | Give him both hands for winding side B with a pencil. He can finish one thought looking down and begin the next looking at Ren. |

## Writing, relationships and the size of Vesper

There are **155 scheduled counter beats** across the three chapters, including conditional entries. Of those, 40 are coded as ordinary intake and 35 as ordinary return before route-specific substitutions. The Cleaner opens the first **13 consecutive shifts**. Miri first appears on Day 43 and Leon on Day 50. The three sunrise shifts introduce a new gathering drawn entirely from faces Ren has already met. That is why a substantial script can still give the impression of a small cast. [First chapter](src/content.c) · [Middle chapter](src/campaign.c) · [Matinee](src/matinee.c)

The best existing jokes and emotional turns are specific to their owners. The Electrician's wife compares their dancing to a table being measured. Later they both go dancing. The Tourist needs a real ledger entry long after the player might have forgotten the coat. The empty fence in the heron photo is worth keeping. More broadly, many speakers share a setup, a line break and a neat little reversal. I'd edit a pass with the speaker labels covered. Give one person long practical sentences that spill onto another page, another the habit of answering only the second question, another the freedom to have an unremarkable night. Let Ella and Kit disagree in front of Ren and settle it between themselves.

**My proposed casting target is fourteen visible visitors.** Keep the eight current visitors, sketch four additional recurring people and two occasional faces. First put two of them through a complete encounter and a return. The names and encounters below are proposed additions.

| Possible addition | A playable encounter | What the return gives us |
|---|---|---|
| Kit, already present through Ella's stories | She brings two mismatched enamel mugs. One leaks at the handle. Turn either mug, ask which should stay dry, or let Kit put them down herself. | Ren later finds coins in the leaky mug at the tea hatch. Kit has an opinion about where her own shop belongs on Ella's map. She can arrive even on a route where Ren declined to draw it. |
| Val, the refuse collector already first on the matinee list | Val comes in wearing work boots, carrying dance shoes. She needs to exchange the two pairs under one ticket and get back out for the collection. Let Ren choose a hook she can reach quickly. | One Friday she comes on her day off. She still comes downstairs at the usual minute, looks at the clock and goes back up. The boots stay on their hook for one more song. |
| Ivo, who occasionally covers the desk | Use the extra Monday. Ivo is on duty when Ren arrives and asks for Ren's coat. The player chooses what to keep in its pocket, then receives the other half of a slip. | Later Ivo returns the coat using a habit learned from Ren. For once the player knows how an ordinary custody decision feels from the guest side. |
| June, who likes only the end of one record | She comes down the stairs when the music changes and says she'll take her coat if the record is nearly over. Ren can open the upstairs door briefly or simply offer the coat. | On another night she talks straight through her favorite ending because somebody has made her laugh. She has room to surprise a player who thinks they've learned her. |
| Sal and Min, occasional guests sharing one slip | They arrive together in similar coats and leave at different times. One states which coat belongs to whom while the other is present. The desk can record that instruction. | At pickup the absent person stays absent. The clear instruction lets Ren do a small job well. The two guests owe the player no personal explanation. |

I'd introduce some strangers on a quiet middle date and stage one encounter across two people already in the room. Replace a routine paired transaction to make space for it. Keep one encounter entirely funny, one permission to help that gets declined, and one person who remembers Ren's preference without needing anything in return. The four interior voices can disagree over what a gesture means. The player should still be able to close the pocket and follow an equally authored evening.

## Sound and the last three mornings

The cartridge already has a musical identity. *Through the Ceiling* and *Low Water* are distinct 16-bar club arrangements. The open door changes the mix, and closing takes layers away. The flat gives Ren real quiet. The cassette, roof and pier let the player hear something beyond the coat check. *First Pot* changes the meter to 6/8 at sunrise. These findings come from the score, cue routing and exact-build emulator audio captures. The available audio tools supported measurement of the recordings. Perceived balance still needs a listening pass, including on the handheld. [Score](src/audio.c) · [Recorded audio measurements](build/campaign-runtime/runtime.txt)

Three changes would give that music more dramatic range.

1. *Low Water* covers nine shifts. Its loop is around thirty seconds. Introduce its answer phrase through the wall before the full arrangement appears. Retire one familiar part after the vent repair. Somebody who never looks at a date card could still hear time passing.
2. *First Pot* has a roughly ten-second loop. Its current closing arrangement draws from alternate bars. Write a short ending with a last bass note and a rest long enough for a mug to land on the desk. Give the last room of the night an ending of its own.
3. The player already chooses the order of bell, punch and zipper. Playback supplies the spacing. At the Day 92 performance the arrangement resumes without quoting the player's choice. Let the band answer those exact three sounds once. Staying behind the desk could soften the upper voices. Stepping onto the floor could bring the answer forward on the same downbeat. Let the room acknowledge Ren through something the player can hear. [Door-call controls](src/matinee_sound.c) · [Performance and encore](src/matinee.c)

The poster and bench deserve the same attention visually. The pigeon or arrow comes back in dialogue. The bench has a different story depending on where Ren put it. Put the wet chalk mark on the actual landing and the work boots under the actual bench. One changed corner of a familiar image can carry more feeling than a whole page describing the crowd.

## What I would build first

| Order | Scope | How to judge it |
|---|---|---|
| 1 | Restage the first three customer exchanges. Start with Ella's weight-bearing pose. Add one clear choice about helping, one understandable second pickup, and a readable shift/date line. | A newcomer can explain who is waiting, what Ren is holding and what the next press will do. They can remember one guest by gesture after the labels disappear. |
| 2 | Give Kit and Val an arrival and a return on existing dates. Change who opens two nights. Condense routine closings and preserve the night with the full rack. | A player can retell what changed for either person. A player who declines intimacy still sees a payoff. Measure time spent making decisions separately from time spent acknowledging pages. |
| 3 | Give the poster and bench visible consequences and the door call an audible answer. Compare both encore choices at the same musical moment. | A returning player recognizes their earlier decision before anyone explains it. The scene also reads with sound off. |
| 4 | Expand the remaining cast and compositions after evaluating those scenes at 160×144. | Identify people by posture in grayscale, then check expressions in color. Verify the weakest lighting on the handheld when it arrives, and replay an existing save through each changed date. |

The current ROM is 512 KiB and contains 139 illustrated plates. Each standard Day 1 visitor shot I measured takes roughly 2.8–3.1 KB because it includes the room. The exporter reuses tiles within each plate. Six whole-room variants for one new cast member would use roughly a bank. There is room to prototype now. For a large cast, first measure the payoff of storing the room once and replacing the tiles around the visitor and their hands. The journal is a separate constraint. My completed held-coat test route used **85 of 128 item receipt records**. Other choices can change that count. Extra people can also arrive to dance, to fetch a friend or to work a shift without depositing another four items. [Art manifest](build/art_manifest.json) · [ROM space](build/memory.txt) · [Custody journal](src/ledger.h)

The recommendation I would protect if everything else got cut is the Monday role reversal. Take Ren's coat, put a slip in the player's hand, and leave the pocket exactly as they left it. That single encounter would give the player a new way to feel about every coat they handle afterwards.
