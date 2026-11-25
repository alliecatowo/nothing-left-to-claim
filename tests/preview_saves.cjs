"use strict";

const assert = require("node:assert/strict");
const { readFileSync, writeFileSync } = require("node:fs");
const { resolve } = require("node:path");
const { SAVE_KEY, SAVE_BYTES, SaveFiles, createSaveCore, cartridgeAcceptsSave } = require("../tools/preview_save_files.js");

async function main() {
  const [previewPath, originalPath, recoverablePath, invalidPath, downloadedPath] = process.argv.slice(2);
  const preview = resolve(previewPath);
  const config = JSON.parse(readFileSync(resolve(preview, "gbstudio.json"), "utf8"));
  const runtime = require(resolve(preview, "js/binjgb.js"));
  const core = await runtime({ wasmBinary: readFileSync(resolve(preview, "js/binjgb.wasm")) });
  const rom = readFileSync(resolve(preview, config.rom));
  const original = new Uint8Array(readFileSync(originalPath));
  const recoverable = new Uint8Array(readFileSync(recoverablePath));
  const invalid = new Uint8Array(readFileSync(invalidPath));
  const accepts = bytes => cartridgeAcceptsSave(core, rom, config.saveFlag, bytes);
  assert.equal(config.romSize, rom.byteLength);
  assert.equal(accepts(original), true);
  assert.equal(accepts(recoverable), true);
  assert.equal(accepts(invalid), false);
  assert.equal(accepts(new Uint8Array(SAVE_BYTES)), false);
  assert.equal(accepts(original.subarray(1)), false);

  const storage = new Map([[SAVE_KEY, JSON.stringify(Array.from(original))]]);
  const browserStorage = { getItem: key => storage.get(key) ?? null, setItem: (key, value) => storage.set(key, value) };
  const open = new SaveFiles(browserStorage);
  const otherTab = new SaveFiles(browserStorage);
  const previewStart = new Uint8Array(readFileSync(resolve(preview, "rom/day99.sav")));
  assert.equal(accepts(previewStart), true);
  const valStart = new Uint8Array(readFileSync(resolve(preview, "rom/day106.sav")));
  assert.equal(accepts(valStart), true);
  assert.notDeepEqual(valStart, previewStart);
  const finaleStart = new Uint8Array(readFileSync(resolve(preview, "rom/day365.sav")));
  assert.equal(accepts(finaleStart), true);
  const finaleSlot = new SaveFiles(browserStorage, SAVE_KEY + ".day365");
  finaleSlot.write(finaleStart);
  assert.deepEqual(new SaveFiles(browserStorage, SAVE_KEY + ".day365").current, finaleStart);
  const separate = new SaveFiles(browserStorage, SAVE_KEY + ".day99");
  assert.equal(separate.current, null);
  separate.write(previewStart);
  assert.deepEqual(new SaveFiles(browserStorage, SAVE_KEY + ".day99").current, previewStart);
  assert.deepEqual(new SaveFiles(browserStorage).current, original);
  assert.deepEqual(open.current, original);
  open.write(recoverable, original);
  assert.throws(() => otherTab.write(original), /Another tab/);
  const reloaded = new SaveFiles(browserStorage);
  assert.deepEqual(reloaded.current, recoverable);
  assert.deepEqual(reloaded.previous, original);
  reloaded.write(reloaded.previous, reloaded.current);
  const restored = new SaveFiles(browserStorage);
  assert.deepEqual(restored.current, original);
  assert.deepEqual(restored.previous, recoverable);

  // Take the same external RAM file that the player downloads from Binjgb.
  const game = createSaveCore(core, rom);
  try {
    const data = core._ext_ram_file_data_new(game);
    try {
      const address = core._get_file_data_ptr(data);
      const size = core._get_file_data_size(data);
      core.HEAPU8.set(restored.current, address);
      core._emulator_read_ext_ram(game, data);
      core._emulator_write_ext_ram(game, data);
      const downloaded = core.HEAPU8.slice(address, address + size);
      assert.deepEqual(downloaded, original);
      writeFileSync(downloadedPath, downloaded);
    } finally {
      core._file_data_delete(data);
    }
  } finally {
    core._emulator_delete(game);
  }
}

main().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
