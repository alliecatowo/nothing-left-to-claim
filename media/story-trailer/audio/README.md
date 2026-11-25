# Nothing Left to Claim — theatrical score

Three-minute stereo mix for the theatrical trailer, 48 kHz, 16-bit PCM. Thirteen original emulator recordings provide the score, the sampled instruments, the percussion, and the material for the locations. The WAV files distributed alongside the script are its complete source library.

## Render

From this directory with Python 3, NumPy, and FFmpeg installed:

```sh
python3 score.py --sources sources --output render/theatrical-score.wav
```

Use `--ffmpeg /path/to/ffmpeg` when the executable is outside the search path. Rendering saves the sync marks and the SHA-256 of each input and the mix to `render/soundtrack-manifest.json`. Different NumPy or FFmpeg builds may round individual final PCM samples differently.

## Arrange

The `Cue.render` method is the score. Event positions are in seconds, pitches are MIDI note numbers, and spot levels are in dB. `Cue.scene` edits full stereo-mixed cartridge recordings from their mono-compatible signal and adds the trailer’s own room. `Cue.hit` places a single recorded prop sound. `Cue.note` and `Cue.chord` play instruments built from the game’s own closing notes. Adjust their voicings, quiet beats, and durations in the corresponding scene. Stereo room placement, return levels, and the stage mix appear in the same file.

| Mark | Cue |
|---|---|
| 00:00.72 | First tap at the cold hatch |
| 00:12.00 | The stair door opens onto the club |
| 00:32.00 | The work rhythm starts |
| 00:55.00 | Room Six, the slip and the brush |
| 01:16.00 | The matinee approaches |
| 01:23.50, 01:25.00, 01:26.50 | Three practical cues from the matinee |
| 01:30.00 | The room answers the call |
| 01:40.00 | The room opens onto the city |
| 02:01.00 | Ferry horn |
| 02:11.00–02:17.00 | Last-boat line, almost silent |
| 02:21.00 | Final Friday, the rising coat cue |
| 02:41.00 | Open hatch and approaching footsteps |
| 02:51.00 | Main title |
| 02:55.00, 02:56.30 | Returned knocks |
| 03:00.00 | End |

The opening club, rush, late room and dance cues were recorded from the game. The matinee answer comes from the played doors take. The brushes, hands, hatch, coat, horn and air are built by editing, pitching and stretching the original cartridge sounds. Source hashes are in the manifest.
