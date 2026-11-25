"""Compile the game mixer in a scratch cartridge and measure complete cues."""

import argparse
from collections import defaultdict
from pathlib import Path
import subprocess
import tempfile
import wave

import numpy as np
from pyboy import PyBoy


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_LCC = Path.home() / "Library/Application Support/modretro-chromatic/toolchain/.local/gbdk/bin/lcc"

HARNESS = """
#include <gb/gb.h>
#include "audio.h"
#include "content.h"

static volatile uint8_t *const scene = (volatile uint8_t *)0xc200;

static void frames_wait(uint16_t frames) {
    while (frames--) {
        audio_tick();
        vsync();
    }
}

static void play(uint8_t index, uint8_t cue, uint16_t frames) {
    *scene = index;
    audio_scene(cue);
    frames_wait(frames);
}

static void matinee(uint8_t index, uint8_t call, uint8_t perspective) {
    audio_scene(AUDIO_HOME);
    audio_scene(AUDIO_MATINEE);
    audio_matinee_call(call);
    *scene = index;
    frames_wait(24);
    if (perspective) audio_matinee_perspective(perspective == 2);
    frames_wait(696);
}

static void seasonal(uint8_t index, uint8_t week, uint8_t cue, uint16_t frames) {
    *scene = index;
    audio_scene(AUDIO_HOME);
    audio_work_scene(YEAR_FIRST_SHIFT + week, cue);
    frames_wait(frames);
}

static void station(uint8_t index, uint8_t week, uint8_t cue) {
    *scene = index;
    audio_scene(AUDIO_HOME);
    audio_home_station(YEAR_FIRST_SHIFT + week, cue);
    frames_wait(448);
}

static void effect(uint8_t index, uint8_t sound) {
    *scene = index;
    audio_effect(sound);
    for (uint8_t frame = 0; frame != 45; ++frame) {
        if (sound == SFX_KETTLE && frame == 1) audio_effect(SFX_TICKET);
        audio_tick();
        vsync();
    }
}

void main(void) {
    static const uint8_t season_start[] = {0, 9, 21, 30};
    audio_init();
    play(1, AUDIO_TITLE, 160);
    play(2, AUDIO_CLUB, 1792);
    play(3, AUDIO_CLOSING, 420);
    play(4, AUDIO_RADIO, 448);
    play(5, AUDIO_HOME, 100);
    play(6, AUDIO_LATE_CLUB, 1792);
    audio_pressure(1);
    play(7, AUDIO_LATE_CLUB, 1792);
    play(8, AUDIO_LATE_CLOSING, 420);
    play(9, AUDIO_LATE_RADIO, 448);
    play(10, AUDIO_FORECAST, 448);
    play(11, AUDIO_INTERFERENCE, 448);
    play(12, AUDIO_TAPE, 448);
    play(13, AUDIO_ROOF, 352);
    play(14, AUDIO_PIER, 448);
    play(15, AUDIO_HOME, 100);
    audio_settings(0, 1);
    effect(16, SFX_BELL);
    effect(17, SFX_LIGHTER);
    effect(18, SFX_KETTLE);
    audio_settings(0, 0);
    effect(19, SFX_BELL);
    audio_settings(1, 1);
    audio_pressure(0);
    matinee(20, 0, 0);
    matinee(21, 6, 0); /* bell, punch, zip */
    matinee(22, 24, 0); /* zip, punch, zip */
    matinee(23, 0, 1);
    matinee(24, 0, 2);
    play(25, AUDIO_MATINEE_CODA, 450);
    play(26, AUDIO_LOW_WATER_REDUCED, 1792);
    seasonal(27, 0, AUDIO_CLUB, 576);
    seasonal(28, 9, AUDIO_CLUB, 576);
    seasonal(29, 21, AUDIO_CLUB, 576);
    seasonal(30, 30, AUDIO_CLUB, 576);
    seasonal(31, 30, AUDIO_CLOSING, 450);
    seasonal(32, 38, AUDIO_CLOSING, 600);
    audio_settings(1, 0);
    matinee(33, 6, 0);
    audio_settings(0, 1);
    matinee(34, 6, 0);
    audio_settings(1, 1);
    for (uint8_t season = 0; season != 4; ++season) {
        station(35 + season, season_start[season], AUDIO_RADIO);
    }
    for (uint8_t season = 0; season != 4; ++season) {
        station(39 + season, season_start[season], AUDIO_FORECAST);
    }
    audio_settings(0, 1);
    effect(43, SFX_BRUSH);
    effect(44, SFX_PENCIL);
    effect(45, SFX_GLASS_TAPS);
    audio_settings(1, 1);
    play(46, AUDIO_TICKET_POCKET, 400);
    play(47, AUDIO_TICKET_GLASS, 400);
    audio_settings(0, 1);
    play(48, AUDIO_TICKET_POCKET, 100);
    play(49, AUDIO_TICKET_GLASS, 100);
    audio_settings(1, 0);
    play(50, AUDIO_TICKET_POCKET, 400);
    play(51, AUDIO_TICKET_GLASS, 400);
    audio_settings(0, 0);
    play(52, AUDIO_TICKET_POCKET, 120);
    *scene = 255;
    while (1) vsync();
}
"""

CUES = (
    "title", "through-the-ceiling", "first-closing", "first-radio", "home",
    "low-water", "crowded-low-water", "late-closing", "late-radio", "forecast",
    "interference", "cassette", "roof", "pier", "home-after-pier", "bell",
    "lighter", "kettle-priority", "effects-off", "first-pot", "door-call-in-score",
    "another-call-in-score", "at-the-desk", "on-the-floor", "first-pot-ending", "low-water-reduced",
    "after-the-room-reopening", "after-the-room-summer", "after-the-room-autumn", "after-the-room-winter",
    "year-closing", "year-final-cadence", "call-with-effects-off", "call-with-music-off",
    "night-service-reopening", "night-service-summer", "night-service-autumn", "night-service-winter",
    "forecast-reopening", "forecast-summer", "forecast-autumn", "forecast-winter",
    "paint-on-wood", "pencil-tick", "glass-taps",
    "ticket-pocket", "ticket-glass", "pocket-physical", "glass-physical",
    "pocket-score", "glass-score", "ticket-silent",
)


def collect(rom):
    game = PyBoy(str(rom), window="null", cgb=True)
    tracks = defaultdict(list)
    rate = game.sound.sample_rate
    try:
        for _ in range(31000):
            game.tick(1, False, True)
            index = game.memory[0xC200]
            if index == 255:
                return tracks, rate
            if 1 <= index <= len(CUES):
                # Keep the complete PCM frame. PyBoy may expose one extra
                # sample from its reused buffer on nominal 60 Hz boundaries.
                pcm = game.sound.ndarray[:rate // 60].copy()
                tracks[CUES[index - 1]].append((game.memory[0xFF26] & 15, game.memory[0xFF17], pcm))
        raise AssertionError("The scratch cartridge did not finish its cue schedule")
    finally:
        game.stop(save=False)


def channels(track):
    return tuple(sum(bool(mask & (1 << bit)) for mask, _, _ in track) for bit in range(4))


def tone_peak(track, rate, pitch):
    frames = [pcm[:, 0].astype(float) for _, _, pcm in track]
    pcm = np.concatenate([frame - frame.mean() for frame in frames])
    spectrum = np.abs(np.fft.rfft(pcm * np.hanning(len(pcm)))) / len(pcm)
    frequencies = np.fft.rfftfreq(len(pcm), 1 / rate)
    return spectrum[abs(frequencies - pitch) < 2.5].max()


def verify(tracks, rate):
    assert not any(channels(tracks["title"])[:3]) and channels(tracks["title"])[3] > 0
    for cue in ("through-the-ceiling", "low-water", "crowded-low-water"):
        track = tracks[cue]
        assert len(track) == 1792 and max(mask.bit_count() for mask, _, _ in track) == 4
        assert len({channels(track[start:start + 448]) for start in range(0, 1792, 448)}) == 4
    assert channels(tracks["crowded-low-water"])[3] > channels(tracks["low-water"])[3]
    for cue in ("first-closing", "late-closing"):
        track = tracks[cue]
        assert channels(track[:45])[2] > 0
        assert channels(track[175:])[1:3] == (0, 0) and channels(track[175:])[0] > 0
    for cue in ("first-radio", "late-radio"):
        assert channels(tracks[cue])[0] > 0 and channels(tracks[cue])[2] == 0
        assert channels(tracks[cue][224:])[1] > 0
    assert tone_peak(tracks["low-water"][:448], rate, 130.81) > 1.3 * tone_peak(tracks["through-the-ceiling"][:448], rate, 130.81)
    assert tone_peak(tracks["late-radio"][:224], rate, 349.23) > 1.5 * tone_peak(tracks["first-radio"][:224], rate, 349.23)
    assert all(channels(tracks["forecast"]))
    assert channels(tracks["interference"])[1:3] == (0, 0)
    assert channels(tracks["interference"])[3] > channels(tracks["interference"])[0] > 0
    assert channels(tracks["cassette"])[2] > 0 and channels(tracks["cassette"])[0] > 0
    assert channels(tracks["roof"])[1] > 0 and channels(tracks["roof"])[2] == 0
    assert channels(tracks["pier"])[2] > 0 and channels(tracks["pier"])[1] == 0
    for cue in ("home", "home-after-pier", "effects-off"):
        assert all(mask == 0 and not np.any(np.ptp(pcm.astype(int), axis=0)) for mask, _, pcm in tracks[cue][20:])
    for cue, envelope in (("bell", 0x62), ("lighter", 0x51), ("kettle-priority", 0x33)):
        assert any(mask & 2 and volume == envelope for mask, volume, _ in tracks[cue])
    brush = channels(tracks["paint-on-wood"])
    pencil = channels(tracks["pencil-tick"])
    assert brush[:3] == pencil[:3] == (0, 0, 0)
    assert 0 < pencil[3] < brush[3]
    taps = [np.ptp(pcm[:, 0].astype(int)) for _, _, pcm in tracks["glass-taps"]]
    assert max(taps[:4]) > max(taps[10:16]) > 0
    assert not any(taps[4:10]) and not any(taps[16:])
    verify_matinee_and_year(tracks, rate)
    verify_last_ticket(tracks, rate)
    for track in tracks.values():
        assert all(np.max(np.abs(pcm.astype(int))) < 127 for _, _, pcm in track)


def verify_last_ticket(tracks, rate):
    for ending in ("pocket", "glass"):
        foley = tracks[f"{ending}-physical"]
        score = tracks[f"{ending}-score"]
        full = tracks[f"ticket-{ending}"]
        assert channels(foley)[3] and channels(foley[20:]) == (0, 0, 0, 0)
        assert channels(score[1:22]) == (0, 0, 0, 0)
        assert channels(score[24:250])[0] and channels(score[24:280])[2]
        assert not channels(score)[3]
        assert all(abs(a - b) <= 2 for a, b in zip(channels(full[24:]), channels(score[24:])))
        assert channels(full[-100:]) == (0, 0, 0, 0)
    assert channels(tracks["pocket-physical"])[1] == 0 < channels(tracks["glass-physical"])[1]
    assert channels(tracks["pocket-score"])[1] == 0 < channels(tracks["glass-score"])[1]
    assert tone_peak(tracks["ticket-pocket"][24:36], rate, 440) > 3 * tone_peak(tracks["ticket-glass"][24:36], rate, 440)
    assert channels(tracks["ticket-silent"]) == (0, 0, 0, 0)


def verify_matinee_and_year(tracks, rate):
    plain = tracks["first-pot"]
    call = tracks["door-call-in-score"]
    other = tracks["another-call-in-score"]
    # Cue boundaries can round to ±1 host frame and the hardware length
    # counters run asynchronously to the video frame counter.
    assert all(abs(len(track) - 720) <= 1 for track in (plain, call, other))
    for offset in range(0, 576, 36):
        base = channels(plain[offset:offset + 36])
        mixed = channels(call[offset:offset + 36])
        assert abs(base[0] - mixed[0]) <= 3 and abs(base[2] - mixed[2]) <= 3
    for slot in range(3):
        assert channels(call[slot * 12:(slot + 1) * 12])[3]
    assert tone_peak(call[:12], rate, 1174.66) > 2 * tone_peak(other[:12], rate, 1174.66)
    assert tone_peak(call[12:24], rate, 880) > 1.3 * tone_peak(plain[12:24], rate, 880)
    assert channels(call[24:36])[1] == 0 < channels(call[24:36])[3]
    assert tone_peak(call[:12], rate, 1174.66) > 5 * tone_peak(call[576:588], rate, 1174.66)
    assert channels(call[576:612])[3] == channels(plain[576:612])[3] == 0
    assert channels(tracks["call-with-effects-off"][:36]) == channels(call[:36])
    assert channels(tracks["call-with-music-off"]) == (0, 0, 0, 0)
    desk, floor = tracks["at-the-desk"], tracks["on-the-floor"]
    assert abs(channels(desk)[0] - channels(floor)[0]) <= 3
    assert abs(channels(desk)[2] - channels(floor)[2]) <= 3
    assert tone_peak(floor[24:168], rate, 440) > 1.3 * tone_peak(desk[24:168], rate, 440)
    assert channels(floor[24:168])[3] > channels(desk[24:168])[3]
    assert all(abs(a - b) <= 3 for a, b in zip(channels(floor[168:]), channels(desk[168:])))
    for cue in ("first-pot-ending", "year-final-cadence"):
        track = tracks[cue]
        assert channels(track[72:])[1::2] == (0, 0)
        assert channels(track)[0] and channels(track)[2]
        assert channels(track[-110:]) == (0, 0, 0, 0)
        assert tone_peak(track[-240:-110], rate, 293.66) > tone_peak(track[-240:-110], rate, 277.18)
    full = channels(tracks["low-water"])
    reduced = channels(tracks["low-water-reduced"])
    assert abs(reduced[0] - full[0]) <= 3 and 0 < reduced[1] < full[1] and 0 < reduced[3] < full[3]
    seasons = [tracks[f"after-the-room-{part}"] for part in ("reopening", "summer", "autumn", "winter")]
    assert all(len(track) == 576 and all(channels(track)) for track in seasons)
    assert len({channels(track) for track in seasons}) == 4
    assert tone_peak(seasons[0][:144], rate, 739.99) > tone_peak(seasons[2][:144], rate, 739.99)
    assert tone_peak(seasons[2][:144], rate, 698.46) > tone_peak(seasons[0][:144], rate, 698.46)
    assert channels(tracks["year-closing"][220:])[1:3] == (0, 0)
    radio = [tracks[f"night-service-{part}"] for part in ("reopening", "summer", "autumn", "winter")]
    forecast = [tracks[f"forecast-{part}"] for part in ("reopening", "summer", "autumn", "winter")]
    assert all(channels(track)[0] and channels(track)[1] and not channels(track)[2] for track in radio)
    assert all(all(channels(track)) for track in forecast)
    assert tone_peak(radio[0], rate, 440) > 1.4 * tone_peak(radio[3], rate, 440)
    # The shared station sign-on occupies the first 16 steps. The autumn
    # bulletin has an F-natural answer where reopening used F-sharp.
    assert tone_peak(forecast[2][112:225], rate, 349.23) > 1.6 * tone_peak(forecast[0][112:225], rate, 349.23)


def write_captures(output, tracks, rate):
    output.mkdir(parents=True, exist_ok=True)
    lines = []
    for cue in CUES:
        track = tracks[cue]
        pcm = np.concatenate([frame for _, _, frame in track])
        with wave.open(str(output / f"{cue}.wav"), "wb") as clip:
            clip.setnchannels(2)
            clip.setsampwidth(2)
            clip.setframerate(rate)
            clip.writeframes((pcm.astype("<i2") << 8).tobytes())
        lines.append(f"{cue}: {len(track)} frames, CH1/2/3/4 active in {channels(track)}")
    (output / "audio-mix.txt").write_text("\n".join(lines) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lcc", type=Path, default=DEFAULT_LCC)
    parser.add_argument("--output", type=Path, help="Write scratch ROM PCM captures and channel counts")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="nltc-audio-mix-") as scratch:
        harness = Path(scratch) / "main.c"
        harness.write_text(HARNESS)
        rom = Path(scratch) / "audio.gbc"
        subprocess.run(
            [str(args.lcc), "-Wm-yC", "-Wm-yt0x19", "-Wm-yo64", f"-I{ROOT / 'src'}", "-o", str(rom),
             str(harness), str(ROOT / "src/audio.c")],
            cwd=scratch,
            check=True,
        )
        tracks, rate = collect(rom)
    verify(tracks, rate)
    if args.output:
        write_captures(args.output, tracks, rate)
    print("Verified complete scores, the Matinee call, seasonal parts, resolving codas, and effect arbitration")


if __name__ == "__main__":
    main()
