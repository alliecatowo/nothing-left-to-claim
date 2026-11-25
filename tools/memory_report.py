#!/usr/bin/env python3
"""Write measured cartridge and linker sizes alongside the built ROM."""

import hashlib
import json
from pathlib import Path
import re
import sys

rom = Path(sys.argv[1])
data = rom.read_bytes()
assert data[0x143] == 0xC0, "Expected a CGB-only cartridge"
assert data[0x147] == 0x1B, "Expected MBC5 with SRAM and battery"
assert data[0x149] == 2, "Expected 8 KiB SRAM"
assert len(data) == 1024 * 1024, "Expected 1 MiB cartridge envelope"
assert (-(sum(data[0x134:0x14D]) + 25) & 255) == data[0x14D], "Bad header checksum"
lines = [
    f"ROM: {len(data):,} bytes (64 banks of 16 KiB)",
    f"SHA-256: {hashlib.sha256(data).hexdigest()}",
    "Header: CGB only, MBC5 + battery, 8 KiB SRAM",
    "Save format: v8, two committed copies, v1–v7 import",
]
seen_sections = set()
for name, address, size in re.findall(
    r"^([_A-Za-z][_A-Za-z0-9]*)\s+([A-Fa-f0-9]{8})\s+([A-Fa-f0-9]{8})\s+=",
    rom.with_suffix(".map").read_text(), re.MULTILINE,
):
    section = (name, address, size)
    if section in seen_sections:
        continue
    seen_sections.add(section)
    if name.startswith(("_CODE", "_DATA", "_BSS", "_INITIALIZED", "_HOME")):
        used = int(size, 16)
        lines.append(f"{name:<16} {address}  {used:,} bytes")
        end = (int(address, 16) & 0xFFFF) + used
        if name.startswith("_CODE_") and end > 0x8000:
            raise SystemExit(f"{name} exceeds a 16 KiB bank")
        if name in ("_CODE", "_HOME") and end > 0x4000:
            raise SystemExit(f"{name} exceeds the fixed 16 KiB bank")
manifest = json.loads(rom.with_name("art_manifest.json").read_text())
bank_count = len(data) // 16384
used_banks = {int(name[6:]) for name, _, size in seen_sections
              if name.startswith("_CODE_") and int(size, 16)}
empty = sorted(set(range(1, bank_count)) - used_banks)
fixed_end = max(int(address, 16) + int(size, 16) for name, address, size in seen_sections
                if name in ("_CODE", "_HOME", "_INITIALIZER", "_GSINIT", "_GSFINAL"))
scenes = manifest["scenes"]
# The exporter packs whole plates into ordinary art banks. Code banks and the
# shared music bank cannot be counted as freely spendable art space.
available = {n: manifest["bank_budget"] for n in range(4, bank_count)
             if n not in manifest["reserved_banks"]}
for scene in scenes:
    if scene["bank"] in available:
        available[scene["bank"]] -= scene["bytes"]
lines.extend([
    f"Completely unused ROM banks: {len(empty)} ({', '.join(map(str, empty))})",
    f"Free at end of fixed ROM bank 0: {16384 - fixed_end:,} bytes",
    f"Unallocated ordinary art-bank budget: {sum(available.values()):,} bytes across eligible banks",
    f"Illustrations: {len(scenes)}; free 8-bit scene IDs: {255 - len(scenes)} (255 is the empty scene)",
])
lines.append("Run make verify for exact-ROM emulator stack and audio evidence. Physical cartridge checks are separate.")
report = "\n".join(lines) + "\n"
rom.with_name("memory.txt").write_text(report)
print(report, end="")
