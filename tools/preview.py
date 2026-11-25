"""Serve the compiled cartridge with the plugin-installed Binjgb web player."""

import argparse
import functools
import hashlib
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import shutil
import sys

if __package__:
    from .preview_gallery import build_gallery
else:
    from preview_gallery import build_gallery


ROOT = Path(__file__).resolve().parent.parent
ROM = ROOT / "build/nothing-left-to-claim.gbc"
OUTPUT = ROOT / "build/preview"
DEFAULT_PORT = 8726

PREVIEW_STYLE = """<style>
  :root { color-scheme: dark; }
  body {
    background: radial-gradient(ellipse at 50% 32%, #32263b 0%, #1b1723 51%, #121019 85%);
    color: #ecddce;
    font: 400 13px/1.36 system-ui, sans-serif;
  }
  #game {
    display: grid; place-items: center; inset: 0 0 58px;
    height: auto; padding: 14px; box-sizing: border-box;
  }
  #game canvas {
    display: block; aspect-ratio: 10 / 9; object-fit: contain;
    width: min(calc(100vw - 36px), calc((100dvh - 98px) * 10 / 9), 640px);
    height: auto; background: #19151f; border-radius: 3px;
    box-shadow: 0 0 0 2px #100e17, 0 0 0 7px #4a364a, 0 16px 40px 6px #0b0912;
  }
  #game canvas:focus-visible { outline: 2px solid #e8b47e; outline-offset: 8px; }
  #controls {
    position: fixed; inset: auto max(12px, env(safe-area-inset-right)) 10px max(12px, env(safe-area-inset-left));
    display: flex; justify-content: center; align-items: center; gap: 16px;
  }
  #keys { display: flex; gap: 12px; flex-wrap: wrap; justify-content: center; }
  #keys span { white-space: nowrap; color: #c8b9ca; }
  kbd {
    font: 600 11px ui-monospace, monospace; color: #f3ded0;
    border: 1px solid #58445a; border-bottom-width: 2px;
    padding: 2px 5px; border-radius: 4px; margin-right: 3px; background: #292030;
  }
  #browser-actions { display: flex; align-items: center; gap: 8px; }
  #chapter-link, #gallery-link { color: #ecd5b8; padding: 6px 4px; }
  #controls button, #save-dialog button {
    cursor: pointer; flex: none; border: 1px solid #72566d; border-radius: 5px;
    background: #332639; color: inherit; font: inherit; padding: 6px 10px;
  }
  #controls button:hover, #save-dialog button:hover { background: #493349; }
  #controls button:focus-visible, #save-dialog :focus-visible {
    outline: 2px solid #e8b47e; outline-offset: 2px;
  }
  #controls button:disabled, #save-dialog button:disabled { opacity: .5; cursor: default; }
  #save-alert {
    position: fixed; z-index: 2; top: 12px; left: 50%; transform: translateX(-50%);
    width: min(88vw, 440px); padding: 8px 12px; background: #322639; border-radius: 5px;
  }
  #save-dialog {
    color: #ecddce; background: #211a29; width: min(84vw, 365px);
    border: 1px solid #72566d; border-radius: 8px; padding: 18px;
  }
  #save-dialog::backdrop { background: #100d16b8; }
  #save-heading { display: flex; justify-content: space-between; align-items: center; gap: 10px; }
  #save-heading h2 { font-size: 18px; margin: 0; }
  #save-dialog label { display: block; margin: 18px 0 8px; }
  #save-dialog input { max-width: 100%; }
  #save-status { min-height: 2em; }
  #save-actions { display: flex; flex-wrap: wrap; gap: 8px; }
  @media (max-width: 500px) and (pointer: fine) {
    #game { bottom: 100px; }
    #game canvas { width: min(calc(100vw - 36px), calc((100dvh - 140px) * 10 / 9), 640px); }
    #controls { flex-direction: column; gap: 8px; }
  }
  @media (pointer: coarse) {
    #keys { display: none; }
    #game { bottom: 224px; }
    #game canvas { width: min(calc(100vw - 36px), calc((100dvh - 257px) * 10 / 9), 640px); }
    #controls { bottom: 216px; }
  }
</style>"""

PREVIEW_CONTROLS = """<div id="controls" aria-label="Browser controls">
  <div id="keys" aria-label="Keyboard controls">
    <span><kbd>Arrows</kbd>Move</span><span><kbd>Z</kbd>A</span><span><kbd>X</kbd>B</span>
    <span><kbd>Enter</kbd>Start</span><span><kbd>Shift</kbd>Select</span>
  </div>
  <div id="browser-actions">
    <!-- ART GALLERY -->
    <button id="new-cartridge" type="button" hidden>Reload from checkpoint</button>
    <a id="chapter-link" href="?chapter=day99">Try Day 99</a>
    <button id="sound" type="button" aria-pressed="true">Sound on</button>
    <button id="save-tools" type="button" aria-haspopup="dialog" disabled>Save files</button>
  </div>
</div>
<div id="save-alert" role="status" hidden></div>
<dialog id="save-dialog" aria-labelledby="save-title">
  <div id="save-heading">
    <h2 id="save-title">Save files</h2>
    <form method="dialog"><button autofocus>Close</button></form>
  </div>
  <p>Download a cartridge save or load one from a file. Loading keeps a copy of your previous save.</p>
  <button id="save-download" type="button">Download current save</button>
  <label for="save-file">Choose an 8 KiB cartridge save</label>
  <input id="save-file" type="file" accept=".sav,.sram,.ram">
  <p id="save-status" role="status" aria-live="polite"></p>
  <div id="save-actions">
    <button id="save-load" type="button" disabled>Load selected save</button>
    <button id="save-restore" type="button" disabled>Restore previous save</button>
  </div>
</dialog>"""


def toolchain_vendor():
    if configured := os.environ.get("GB_STUDIO_SETUP_ROOT"):
        setup = Path(configured).expanduser()
    elif sys.platform == "darwin":
        setup = Path.home() / "Library/Application Support/modretro-chromatic"
    elif os.name == "nt":
        setup = Path(os.environ["LOCALAPPDATA"]) / "modretro-chromatic"
    else:
        setup = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share"))
        setup /= "modretro-chromatic"
    return setup / "toolchain/.local/vendor/gb-studio"


def package(vendor, rom=ROM, output=OUTPUT):
    if not rom.is_file():
        raise FileNotFoundError(f"{rom} is missing. Build the cartridge first.")

    template = vendor / "appData/webTemplates/binjgb"
    runtime = vendor / "appData/wasm/binjgb"
    if not template.is_dir() or not runtime.is_dir():
        raise FileNotFoundError(f"The Binjgb template and runtime were not found under {vendor}.")

    linker_map = rom.with_suffix(".map").read_text(encoding="utf-8")
    save_symbol = re.search(r"\b([0-9A-Fa-f]{8})\s+_has_save(?=\s|$)", linker_map)
    if not save_symbol:
        raise OSError("The ROM's linker map has no save status address. Rebuild the game.")

    output.mkdir(parents=True, exist_ok=True)
    for name in ("css", "js", "rom"):
        (output / name).mkdir(exist_ok=True)
    for source, destination in (
        (template / "css/style.css", "css/style.css"),
        (template / "js/debugger.js", "js/debugger.js"),
        (runtime / "binjgb.js", "js/binjgb.js"),
        (runtime / "binjgb.wasm", "js/binjgb.wasm"),
        (runtime / "README.md", "BINJGB.md"),
        (vendor / "LICENSE", "GB-STUDIO-LICENSE"),
        (rom, f"rom/{rom.name}"),
        (ROOT / "preview-saves/day99.sav", "rom/day99.sav"),
        (ROOT / "preview-saves/day106.sav", "rom/day106.sav"),
        (ROOT / "preview-saves/day365.sav", "rom/day365.sav"),
    ):
        shutil.copyfile(source, output / destination)

    controls = PREVIEW_CONTROLS
    if (rom.parent / "art_manifest.json").is_file():
        build_gallery(rom.parent, output / "art")
        gallery = '<a id="gallery-link" href="art/" target="_blank" rel="noopener">Art gallery</a>'
        controls = controls.replace("<!-- ART GALLERY -->", gallery)
    html = (template / "index.html").read_text(encoding="utf-8")
    for token, replacement in (
        ("___PROJECT_NAME___", "Nothing Left to Claim"),
        ("___AUTHOR___", ""),
        ("___COLORS_HEAD___", PREVIEW_STYLE),
        ("___PROJECT_HEAD___", ""),
        ('id="mainCanvas"', 'id="mainCanvas" tabindex="0" aria-label="Game screen"'),
        ("</body>", f"{controls}\n</body>"),
    ):
        html = html.replace(token, replacement)
    (output / "index.html").write_text(html, encoding="utf-8")

    config = {
        "version": 1,
        "project": {"name": "Nothing Left to Claim"},
        "rom": f"rom/{rom.name}",
        "romSize": rom.stat().st_size,
        "revision": hashlib.sha256(rom.read_bytes()).hexdigest()[:12],
        "saveFlag": int(save_symbol.group(1), 16),
        "colorCorrection": "none",
        "customControls": {},
    }
    (output / "gbstudio.json").write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")

    script = (template / "js/script.js").read_text(encoding="utf-8")
    for token, replacement in (
        ("(async function go() {", "const gameReady = (async function go() {"),
        ('fetch("gbstudio.json")', 'fetch("gbstudio.json", {cache: "no-store"})'),
        ('fetch(webConfig.rom)', 'fetch(webConfig.rom + "?v=" + encodeURIComponent(webConfig.revision || ""))'),
        ("let romBuffer = await response.arrayBuffer();",
         "let romBuffer = await response.arrayBuffer();\n  rememberValidationRom(romBuffer);"),
        ('const extRam = new Uint8Array(JSON.parse(localStorage.getItem("extram")));',
         "const extRam = await loadStoredSave();"),
        ('const extram = emulator.getExtRam();\n    localStorage.setItem("extram", JSON.stringify(Array.from(extram)));',
         "persistLiveSave();"),
        ("keyDown(event) {\n", 'keyDown(event) {\n    if (event.target.closest?.("a, button, input, dialog")) return;\n'),
        ("keyUp(event) {\n", 'keyUp(event) {\n    if (event.target.closest?.("a, button, input, dialog")) return;\n'),
    ):
        if script.count(token) != 1:
            raise OSError("The installed Binjgb player template is incompatible.")
        script = script.replace(token, replacement)
    for name in ("preview_save_files.js", "preview_controls.js"):
        script += "\n" + (ROOT / "tools" / name).read_text(encoding="utf-8")
    (output / "js/script.js").write_text(script, encoding="utf-8")


class PreviewHandler(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".wasm": "application/wasm"}

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vendor-root", type=Path, default=toolchain_vendor(),
                        help="path to the GB Studio installation containing appData")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT,
                        help=f"loopback port, or 0 for a temporary port (default: {DEFAULT_PORT})")
    parser.add_argument("--prepare-only", action="store_true",
                        help="package the preview without starting a server")
    args = parser.parse_args()

    try:
        package(args.vendor_root)
        if args.prepare_only:
            print(OUTPUT / "index.html")
            return
        handler = functools.partial(PreviewHandler, directory=OUTPUT)
        with ThreadingHTTPServer(("127.0.0.1", args.port), handler) as server:
            print(f"http://127.0.0.1:{server.server_port}/", flush=True)
            server.serve_forever()
    except OSError as error:
        parser.exit(1, f"Preview unavailable: {error}\n")
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
