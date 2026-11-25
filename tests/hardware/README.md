# Native runtime and cartridge checks

The runtime audit uses the Game Boy Color ROM built by `make`, its matching linker map, and the ModRetro plugin's PyBoy environment. It records stereo PCM from the game and observes mapped WRAM writes while exercising the playthroughs. The audit works with scratch copies of the ROM and SRAM files.

```sh
TOOLCHAIN="$HOME/Library/Application Support/modretro-chromatic/toolchain/.local"
PYBOY_PY="$TOOLCHAIN/pyboy-venv/bin/python"
"$PYBOY_PY" -B tests/playthrough.py build/nothing-left-to-claim.gbc --runtime build/runtime
```

The report in `build/runtime/runtime.txt` identifies the exact ROM by SHA-256. Its observed stack high-water measures the deepest stack write from the GBDK main entry on the tested routes. `build/runtime/audio/` has the unnormalized emulator PCM for the title ambience, club, doorway, closing, lighter strike, and home routines.

## Standalone SRAM diagnostic

This separate cartridge checks all 8,192 bytes in MBC5 SRAM bank zero. Boot measures retention without writing. START arms the destructive write and a fresh A press commits it. The diagnostic replaces the contents of those 8,192 bytes when confirmed. Use a spare test cartridge.

```sh
"$TOOLCHAIN/gbdk/bin/lcc" -Wm-yC -Wm-yt0x1b -Wm-yo2 -Wm-ya1 -Wm-ynNLTCSRAM \
  -o build/sram-probe.gbc tests/hardware/sram_probe.c
"$PYBOY_PY" -B tests/hardware/sram_probe_test.py build/sram-probe.gbc --frames build/runtime
```

On an authorized spare cartridge, confirm the write and wait for **WRITE VERIFY PASS**. After a full power-off and a fresh boot, expect **BOOT RETENTION PASS** and **MISMATCHES: 0**. This diagnostic tests the advertised 8 KiB SRAM window. The game itself still needs a boot and save check at its 1 MiB ROM size. Speaker and headphone levels need a physical test.
