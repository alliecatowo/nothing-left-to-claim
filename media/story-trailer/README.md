# Nothing Left to Claim — official story trailer

A three-minute film about Ren, the Electrician, and the cigarette someone keeps for the last ferry. Its original theatrical illustrations and animated harbor scenes imagine what happens outside the coat check. The playable version of this pocket story unfolds through inspecting belongings and speaking with the Electrician. The final coat ticket appears in the film. The player determines what happens to it.

The 1080p master, small screening copy and cover are available with the [1.0 cartridge release](https://github.com/alliecatowo/nothing-left-to-claim/releases/tag/v1.0.0).

## Rebuild the film

Use Python 3 with Pillow and NumPy, plus FFmpeg with libx264 and AAC. Production used Baskerville and DIN Condensed Bold on macOS. Linux builds can use the DejaVu Serif and Sans Condensed fonts. The bundled pictures, motion inserts and sound sources are enough to render the complete film.

From this directory, choose a working folder outside the repository.

```sh
python3 audio/score.py --sources audio/sources --output /tmp/claim-film/theatrical-score.wav
python3 render.py --work /tmp/claim-film/shots --score /tmp/claim-film/theatrical-score.wav --output /tmp/claim-film/story.mp4
python3 share.py /tmp/claim-film/story.mp4 --small /tmp/claim-film/share.mp4 --cover /tmp/claim-film/cover.jpg
```

The picture timeline in `picture.py` uses seconds with cuts rounded to the nearest 24 fps frame. Each shot renders as a separate intermediate so a long encode can resume after interruption. After changing the edit, pass `--overwrite` to render all shots again or add `--only 3 38` to render just those zero-based shot numbers before assembling the master. Use a fresh working folder when adding or reordering shots.

## Picture and sound

- `boards/` holds five original illustrated contact sheets and their art direction. The shot list selects panels by row starting at the upper left.
- `footage/` holds eight recorded gameplay takes and fifteen art plates, indexed by origin in its manifest. The source captures come from the final 1.0 ROM. The rack shot preserves the player moving to A2 and checking in the bag. The other excerpts use the cartridge picture area.
- `motion/` holds the animated door, ticket tear, wet bus windshield and night ferry, along with their source. `performance.py` animates the dancers and musicians on three illustrated plates.
- `audio/` holds the edit and all thirteen cartridge recordings used to build the stereo score. The bell, punch, and zip call at 1:23.5 is answered by the band at 1:30.

The title uses Ren’s ticket number, 83. The number on the torn ticket at the beginning is Ella’s, 12.
