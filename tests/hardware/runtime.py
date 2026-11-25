"""Native runtime measurements with the exact ROM and matching linker map."""

from dataclasses import dataclass
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
import re
import wave

import numpy as np


WRAM_START = 0xC000


def map_symbol(link_map, name):
    match = re.search(rf"\b([0-9A-F]{{8}})\s+{re.escape(name)}(?=\s|$)", link_map)
    if not match:
        raise ValueError(f"Linker map is missing {name}")
    return int(match[1], 16)


@dataclass(frozen=True)
class Layout:
    main: int
    static_end: int
    stack_top: int

    @classmethod
    def from_rom(cls, rom):
        with rom.open("rb") as stream:
            stream.seek(0x143)
            header = stream.read(7)
        assert (header[0], header[4], header[5], header[6]) == (0xC0, 0x1B, 5, 2)
        assert rom.stat().st_size == 32768 << header[5]
        link_map = rom.with_suffix(".map").read_text()
        layout = cls(*(map_symbol(link_map, symbol) for symbol in ("_main", "s__HEAP_E", ".STACK")))
        assert 0x150 <= layout.main < 0x4000
        assert WRAM_START < layout.static_end < layout.stack_top <= 0xE000
        return layout


class StackWatermark:
    def __init__(self, layout):
        self.layout = layout
        self.boots = 0
        self.deepest = layout.stack_top

    def attach(self, machine):
        self.guard = None
        machine.hook_register(0, self.layout.main, self.seed, machine)

    def seed(self, machine):
        self.boots += 1
        self.seed_end = machine.register_file.SP
        self.wram_bank = machine.memory[0xFF70] & 7
        start = self.layout.static_end
        assert start < self.seed_end <= self.layout.stack_top
        mask = 0xA5 if self.boots % 2 else 0x5A
        guard = [(address * 29 ^ address >> 4 ^ mask) & 255 for address in range(start, self.seed_end)]
        machine.memory[start:self.seed_end] = guard
        self.guard = guard

    def collect(self, machine):
        assert self.guard is not None, "Stack hook never reached the linked main entry"
        assert machine.memory[0xFF70] & 7 == self.wram_bank
        start = self.layout.static_end
        actual = machine.memory[start:self.seed_end]
        lowest_write = next((start + i for i, (old, new) in enumerate(zip(self.guard, actual)) if old != new), self.seed_end)
        assert lowest_write > start, "Stack reached the mapped WRAM reservation boundary"
        self.deepest = min(self.deepest, lowest_write)

    @property
    def stack_bytes(self):
        return self.layout.stack_top - self.deepest


class AudioEvidence:
    def __init__(self, output):
        self.output = Path(output)
        self.output.mkdir(parents=True, exist_ok=True)
        self.scenes = {}

    def record(self, machine, cue, frames, button=None):
        if button:
            machine.button(button, delay=3)
        chunks = []
        masks = []
        pulse2_envelopes = set()
        variable_frames = 0
        for _ in range(frames):
            machine.tick(1, True, True)
            mask = machine.memory[0xFF26] & 15
            masks.append(mask)
            if mask & 2:
                pulse2_envelopes.add(machine.memory[0xFF17])
            # PyBoy 2.7 slices stereo rows with a head measured in raw samples.
            sound = machine.sound
            samples = sound.ndarray[:sound.raw_buffer_head // 2].copy()
            if samples.size:
                chunks.append(samples)
                if np.any(np.ptp(samples.astype(np.int16), axis=0)):
                    variable_frames += 1
        samples = np.concatenate(chunks)
        with wave.open(str(self.output / f"{cue}.wav"), "wb") as clip:
            clip.setnchannels(samples.shape[1])
            clip.setsampwidth(2)
            clip.setframerate(machine.sound.sample_rate)
            clip.writeframes((samples.astype("<i2") << 8).tobytes())
        channels = [sum(bool(mask & (1 << bit)) for mask in masks) for bit in range(4)]
        peak_channels = max(mask.bit_count() for mask in masks)
        self.scenes[cue] = (
            f"{frames} frames, PCM varied in {variable_frames}, CH1/2/3/4 active in {channels}, "
            f"peak {peak_channels} simultaneous channels"
        )
        return masks, variable_frames, pulse2_envelopes


def report(output, rom, layout, stacks, audio):
    deepest = min(probe.deepest for probe in stacks.values())
    static = layout.static_end - WRAM_START
    stack = layout.stack_top - deepest
    assert stack <= 1024, "Observed stack exceeded the 1 KiB budget"
    assert static <= 6144, "Static mapped WRAM exceeded the 6 KiB budget"
    assert deepest - layout.static_end >= 1024, "Observed mapped WRAM margin fell below 1 KiB"
    lines = [
        f"ROM SHA-256: {sha256(rom.read_bytes()).hexdigest()}",
        f"PyBoy: {version('pyboy')}",
        f"Mapped static WRAM reservation through 0x{layout.static_end:04X}: {static} bytes (includes shadow OAM and linker gaps)",
        f"Deepest observed stack address: 0x{deepest:04X} ({stack} bytes touched from 0x{layout.stack_top:04X})",
        f"Static reservation plus stack high-water: {static + stack} bytes",
        f"Untouched space between static reservation and deepest observed stack: {deepest - layout.static_end} bytes",
        "Stack writes by playthrough and number of fresh boots:",
    ]
    lines.extend(f"  {name}: {probe.stack_bytes} bytes across {probe.boots} boot(s)" for name, probe in stacks.items())
    lines.append("Integrated Game Boy audio:")
    lines.extend(f"  {cue}: {stats}" for cue, stats in audio.scenes.items())
    lines += [
        "Watermarks describe WRAM writes observed after the GBDK main entry on the tested routes.",
        "WAV files contain PyBoy PCM. Speaker and headphone levels and analog noise remain pending physical validation.",
    ]
    Path(output, "runtime.txt").write_text("\n".join(lines) + "\n")
    print(f"Runtime audit wrote {Path(output, 'runtime.txt')}")
