"use strict";

const SAVE_BYTES = 8192;
const SAVE_KEY = "nothing-left-to-claim.sram";

function storedBytes(value) {
  if (!Array.isArray(value) || value.length !== SAVE_BYTES ||
      value.some(byte => !Number.isInteger(byte) || byte < 0 || byte > 255)) return null;
  return Uint8Array.from(value);
}

class SaveFiles {
  constructor(storage, key = SAVE_KEY) {
    this.key = key;
    this.storage = storage;
    this.raw = storage.getItem(this.key);
    let decoded;
    try {
      decoded = JSON.parse(this.raw);
    } catch {
      decoded = null;
    }
    // Older previews stored only the cartridge bytes, directly as an array.
    this.current = storedBytes(Array.isArray(decoded) ? decoded : decoded?.current);
    this.previous = storedBytes(decoded?.previous);
  }

  write(current, previous = this.previous) {
    if (current.byteLength !== SAVE_BYTES || (previous && previous.byteLength !== SAVE_BYTES)) {
      throw new Error("This is not an 8 KiB cartridge save.");
    }
    if (this.storage.getItem(this.key) !== this.raw) {
      throw new Error("Another tab changed the save. Download this copy or reload before saving.");
    }
    const raw = JSON.stringify({
      current: Array.from(current),
      previous: previous ? Array.from(previous) : null,
    });
    this.storage.setItem(this.key, raw);
    this.raw = raw;
    this.current = current;
    this.previous = previous;
  }
}

function createSaveCore(module, rom) {
  const romPtr = module._malloc(rom.byteLength);
  if (!romPtr) throw new Error("Could not allocate a cartridge to check the save.");
  module.HEAPU8.set(rom, romPtr);
  // Each Binjgb core owns and frees the ROM allocation passed to it.
  const core = module._emulator_new_simple(romPtr, rom.byteLength, 44100, 4096, 0);
  if (!core) throw new Error("Could not start a cartridge to check the save.");
  return core;
}

function cartridgeAcceptsSave(module, rom, saveFlag, bytes) {
  if (bytes.byteLength !== SAVE_BYTES) return false;
  const core = createSaveCore(module, rom);
  try {
    const data = module._ext_ram_file_data_new(core);
    try {
      if (module._get_file_data_size(data) !== bytes.byteLength) return false;
      module.HEAPU8.set(bytes, module._get_file_data_ptr(data));
      module._emulator_read_ext_ram(core, data);
    } finally {
      module._file_data_delete(data);
    }

    // Run an isolated boot and read the result of the game's own save loader.
    // No live state is touched, and both copies use the same ROM and core.
    const bootTicks = 2 * 4194304;
    while (!(module._emulator_run_until_f64(core, bootTicks) & 4)) {
      // Binjgb also returns for individual video frames and full audio buffers.
    }
    return module._emulator_read_mem(core, saveFlag) === 1;
  } finally {
    module._emulator_delete(core);
  }
}

if (typeof module === "object" && module.exports) {
  module.exports = { SAVE_BYTES, SAVE_KEY, SaveFiles, createSaveCore, cartridgeAcceptsSave };
}
