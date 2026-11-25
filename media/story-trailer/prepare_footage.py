"""Package verified cartridge pictures used in the story trailer.

Provide the root of the original gameplay capture archive with --takes.
The archive contains final-takes/ and root-takes/ with the original take.json
and emulator PNGs. The remaining illustrations come from the game's art build.
"""

import argparse
from bisect import bisect_right
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import shutil

from PIL import Image

from picture import DURATION, SHOTS

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FPS = 24
ART = (0, 8, 160, 96)
RACK = (0, 0, 160, 88)

# Native frame at the editorial in-point. The rack is a deliberate insert of
# the actual usable control, where the bag and its number appear on hook A2.
LIVE = {
    "ella-armful": (56, ART),
    "hook-commit": (50, RACK),
    "coat-slip": (96, ART),
    "regular-stub": (0, ART),
    "nell-sign": (95, ART),
    "morning-floor": (53, ART),
    "val-shoes": (16, ART),
    "closing-counter": (0, ART),
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def prepare_live(takes, output, name, frames, rom_hash):
    directory = next(
        (p for d in ("final-takes", "root-takes") if (p := takes / d / name / "take.json").exists()),
        None,
    )
    if directory is None:
        raise FileNotFoundError(f"No recorded take for {name} in {takes}")
    take = json.loads(directory.read_text())
    if take["rom"] != rom_hash:
        raise ValueError(f"Capture for {name} came from a different ROM")
    rate = Fraction(take["frame_rate"])
    first, crop = LIVE[name]
    source_changes = take["changes"]
    source_indices = [start for start, _ in source_changes]
    output.mkdir(parents=True, exist_ok=True)
    changes = []
    sources = []
    previous_pixels = None
    previous_file = None
    for frame in range(frames):
        read_frame = first + int(frame * rate / FPS)
        # This is a single elision inside a still hold on the temporary NELL
        # lettering. It gives the final hand-lettered NELL MENDS time to read.
        if name == "nell-sign" and frame >= 33:
            read_frame += 77
        if read_frame >= take["frames"]:
            raise ValueError(f"{name} does not cover editorial frame {frame}")
        source_at, filename = source_changes[bisect_right(source_indices, read_frame) - 1]
        if filename == previous_file:
            continue
        previous_file = filename
        with Image.open(directory.parent / filename) as screenshot:
            if screenshot.size != (160, 144):
                raise ValueError(f"Unexpected cartridge screen dimensions in {name}/{filename}")
            image = screenshot.convert("RGB").crop(crop)
        pixels = image.tobytes()
        if pixels == previous_pixels:
            continue
        out_name = f"{len(changes):03}.png"
        image.save(output / out_name, optimize=True)
        changes.append([frame, out_name])
        sources.append({"file": out_name, "capture_file": filename, "capture_frame": source_at})
        previous_pixels = pixels
    info = {
        "take": name,
        "fps": FPS,
        "frame_rate": FPS,
        "frames": frames,
        "width": 160,
        "height": 88,
        "changes": changes,
        "capture_rate": take["frame_rate"],
        "capture_in": first,
        "capture_crop": crop,
        "capture_frames": sources,
        "rom_sha256": rom_hash,
    }
    if name == "nell-sign":
        info["capture_elision"] = {"at_output_frame": 33, "skip_native_frames": 77}
    write_json(output / "take.json", info)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--takes", required=True, type=Path)
    parser.add_argument("--build", type=Path, default=ROOT / "build")
    parser.add_argument("--output", type=Path, default=HERE / "footage")
    args = parser.parse_args()
    art_manifest = json.loads((args.build / "art_manifest.json").read_text())
    scenes = {s["id"]: s["name"] for s in art_manifest["scenes"]}
    rom_hash = digest(args.build / "nothing-left-to-claim.gbc")
    args.output.mkdir(parents=True, exist_ok=True)
    all_shots = {}
    for i, shot in enumerate(SHOTS):
        end = SHOTS[i + 1].start if i + 1 < len(SHOTS) else DURATION
        frames = math.ceil((end - shot.start) * FPS - .000001)
        all_shots[shot.source] = max(frames, all_shots.get(shot.source, 0))
    stills, live = {}, {}
    for source, frames in sorted(all_shots.items()):
        if source.startswith("n."):
            scene_id = int(source[2:])
            filename = f"{scene_id:02}-{scenes[scene_id]}.png"
            native = args.build / "art_preview" / filename
            with Image.open(native) as color_check:
                if color_check.size != (160, 88):
                    raise ValueError(f"Unexpected native art size in {filename}")
            destination = args.output / f"{source}.png"
            shutil.copyfile(native, destination)
            stills[source] = {
                "file": destination.name, "scene": scenes[scene_id],
                "native_file": filename, "sha256": digest(native),
            }
        elif source.startswith("live."):
            prepare_live(args.takes, args.output / source, source[5:], frames, rom_hash)
            live[source] = f"{source}/take.json"
    write_json(args.output / "manifest.json", {
        "rom_sha256": rom_hash,
        "width": 160,
        "height": 88,
        "fps": FPS,
        "stills": stills,
        "live": live,
    })


if __name__ == "__main__":
    main()
