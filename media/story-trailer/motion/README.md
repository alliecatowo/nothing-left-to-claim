# Original trailer inserts

These silent files are 1280 × 720 H.264, 24 fps, 4:4:4 color. The trailer renderer can read them directly.

| Insert | Length | Action |
|---|---|---|
| `club.mp4` | 4.25 seconds, 102 frames | A glass door turns on its real jamb, spilling light across the wet step. The distant counter through the opening comes from the adjacent stairwell painting. |
| `ticket.mp4` | 4 seconds, 96 frames | The two halves share serial 012. The tear starts at 0.51 s, the last bridge gives at 1.73 s, and the paper has settled by 2.35 s. |
| `road.mp4` | 3.25 seconds, 78 frames | A fox crosses the lamplit road as the bus yields. A single wiper sweep clears the wet glass. |
| `ferry.mp4` | 6 seconds, 144 frames | The ferry advances across the harbor while its lit windows cast separate reflections on the swell. |

To rebuild with Python 3, NumPy, Pillow and an FFmpeg build with libx264, run this command from this directory.

```sh
python3 rebuild.py
python3 club.py
python3 road.py
```

Use `--ffmpeg /path/to/ffmpeg` to select a binary or `--output /path/to/output` to render the two inserts elsewhere. The entrance renderer accepts `--output /path/to/club.mp4` and reads its original exterior and interior from `../boards/arrival.png`.

The ferry drawing and animation are in `ferry.py`. The renderer scales its 320 × 180 grid by exactly four and encodes the resulting YUV planes losslessly. The ticket animation uses the original printed stock and counter in `ticket-art`, encoded at CRF 12 to retain the paper grain. Those included plates rebuild the shot on any supported OS. The optional `stock.py` redraws the plates using Bodoni 72 and DIN Condensed Bold on macOS, with fallback fonts on Linux.
