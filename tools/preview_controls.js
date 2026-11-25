let saveFiles;
let saveIssue = "";
let replacingSave = false;
let validationRom;
let validationModule;
const chapterId = new URLSearchParams(location.search).get("chapter");
const sampleDay = chapterId === "day106" ? 106 : chapterId === "day99" ? 99 : 0;

function rememberValidationRom(romBuffer) {
  validationRom = new Uint8Array(romBuffer);
}

function reportSaveIssue(message) {
  saveIssue = message;
  const alert = document.getElementById("save-alert");
  if (alert) {
    alert.textContent = message;
    alert.hidden = !message;
  }
}

async function loadStoredSave() {
  try {
    saveFiles = new SaveFiles(localStorage, sampleDay ? SAVE_KEY + ".day" + sampleDay : SAVE_KEY);
    if (sampleDay && saveFiles.raw === null) {
      const response = await fetch("rom/day" + sampleDay + ".sav");
      if (!response.ok) throw new Error("The chapter checkpoint could not be loaded.");
      const bytes = new Uint8Array(await response.arrayBuffer());
      saveFiles.write(bytes);
    }
    if (saveFiles.raw !== null && !saveFiles.current) {
      reportSaveIssue("The browser save could not be read. Load a save file to recover.");
    }
    return saveFiles.current;
  } catch {
    reportSaveIssue("Browser storage is unavailable. Download a save file to keep your progress.");
    return null;
  }
}

function persistLiveSave() {
  if (!emulator || !saveFiles || replacingSave) return;
  try {
    saveFiles.write(emulator.getExtRam());
    reportSaveIssue("");
  } catch (error) {
    reportSaveIssue(error.message || "The browser could not keep this save. Download it to keep a copy.");
  }
}

vm.volume = 0.35;
window.addEventListener("DOMContentLoaded", () => {
  // A player can tab to the sound button while still holding a direction.
  document.addEventListener("focusin", event => {
    if (emulator && event.target.closest("a, button, input, dialog")) emulator.windowBlur();
  });
  const update = document.getElementById("new-cartridge");
  update.title = "A new cartridge build is ready. Reload when you reach a checkpoint.";
  update.addEventListener("click", () => window.location.reload());
  window.addEventListener("focus", async () => {
    if (!webConfig.revision || !update.hidden) return;
    try {
      const response = await fetch("gbstudio.json", {cache: "no-store"});
      if (!response.ok) return;
      const latest = await response.json();
      if (latest.revision && latest.revision !== webConfig.revision) update.hidden = false;
    } catch {
      // The cartridge already in memory stays playable while the server is offline.
    }
  });
  if (sampleDay) {
    const link = document.getElementById("chapter-link");
    link.href = location.pathname;
    link.textContent = "Main game";
    document.title = "Day " + sampleDay + " sample · Nothing Left to Claim";
  }
  const sound = document.getElementById("sound");
  sound.addEventListener("click", () => {
    const enabled = sound.getAttribute("aria-pressed") !== "true";
    vm.volume = enabled ? 0.35 : 0;
    sound.setAttribute("aria-pressed", String(enabled));
    sound.textContent = enabled ? "Sound on" : "Sound off";
  });

  const button = document.getElementById("save-tools");
  const dialog = document.getElementById("save-dialog");
  const download = document.getElementById("save-download");
  const file = document.getElementById("save-file");
  const load = document.getElementById("save-load");
  const restore = document.getElementById("save-restore");
  const status = document.getElementById("save-status");
  let wasPaused;
  let selection;
  let saveAttempt = 0;

  function hasLiveSave() {
    return emulator.module._emulator_read_mem(emulator.e, webConfig.saveFlag) === 1;
  }

  async function replaceSave(bytes) {
    const attempt = ++saveAttempt;
    status.textContent = "Checking save…";
    try {
      validationModule ??= Binjgb();
      const module = await validationModule;
      if (!dialog.open || attempt !== saveAttempt) return;
      if (!cartridgeAcceptsSave(module, validationRom, webConfig.saveFlag, bytes)) {
        status.textContent = "This file has no usable checkpoint for Nothing Left to Claim.";
        return;
      }
      const previous = hasLiveSave() ? emulator.getExtRam() : saveFiles.current;
      saveFiles.write(bytes, previous);
      replacingSave = true;
      window.location.reload();
    } catch (error) {
      if (dialog.open && attempt === saveAttempt)
        status.textContent = error.message || "The browser could not load this save.";
    }
  }

  gameReady.then(() => { button.disabled = false; }).catch(() => {
    reportSaveIssue("The game could not start. Reload the page to try again.");
  });
  button.addEventListener("click", () => {
    emulator.windowBlur();
    wasPaused = vm.paused;
    vm.paused = true;
    download.disabled = !hasLiveSave();
    file.value = "";
    file.disabled = !saveFiles;
    load.disabled = true;
    restore.disabled = !saveFiles?.previous;
    status.textContent = saveIssue || (download.disabled ? "Play to a checkpoint to create a save." : "");
    selection = null;
    dialog.showModal();
  });
  dialog.addEventListener("close", () => {
    ++saveAttempt;
    if (!replacingSave) vm.paused = wasPaused;
    button.focus();
  });
  download.addEventListener("click", () => {
    const url = URL.createObjectURL(new Blob([emulator.getExtRam()], { type: "application/octet-stream" }));
    const link = document.createElement("a");
    link.href = url;
    link.download = "nothing-left-to-claim.sav";
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    status.textContent = "Download requested.";
  });
  file.addEventListener("change", () => {
    ++saveAttempt;
    const picked = file.files[0];
    selection = picked?.size === SAVE_BYTES ? picked : null;
    load.disabled = !selection;
    status.textContent = picked && !selection ? "Choose an 8 KiB cartridge save." : "";
  });
  load.addEventListener("click", async () => {
    const picked = selection;
    if (!picked) return;
    try {
      const bytes = new Uint8Array(await picked.arrayBuffer());
      if (dialog.open && picked === selection) replaceSave(bytes);
    } catch {
      status.textContent = "The selected file could not be read.";
    }
  });
  restore.addEventListener("click", () => {
    if (saveFiles?.previous) replaceSave(saveFiles.previous);
  });
}, { once: true });

window.addEventListener("pagehide", () => {
  if (vm.extRamUpdated) persistLiveSave();
});
