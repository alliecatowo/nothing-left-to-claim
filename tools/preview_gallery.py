"""Package the cartridge export as an offline, keyboard-browsable art gallery."""

import argparse
from html import escape
import json
from pathlib import Path
import re
import shutil
import struct
import zlib


ROOT = Path(__file__).resolve().parent.parent

# The first plate is the dialogue portrait. Earlier builds can use the encounter.
CAST = (
    ("Ren at the desk", "matinee-shared-desk", "matinee-dance-floor"),
    ("Ella", "ella-speaking", "ella-hooks-together"),
    ("The Regular", "regular-speaking", "regular-jacket-handoff"),
    ("Kit", "kit-at-the-door", "kit-mismatched-mugs"),
    ("Flower Boy", "flower-boy-speaking", "flower-boy-two-bows"),
    ("The Cleaner", "cleaner-speaking", "cleaner-passes-ledger"),
    ("The Electrician", "electrician-speaking", "electrician-second-beat"),
    ("The Tourist", "tourist-speaking", "tourist-finds-the-chip"),
    ("Miri", "miri-speaking", "work-miri"),
    ("Leon", "leon-speaking", "work-leon"),
    ("Val", "val-speaks", "val-changing-shoes"),
    ("Ivo", "ivo-speaks", "ivo-takes-rens-coat"),
    ("June", "june-speaks", "june-listening-at-the-door"),
    ("Sal", "sal-speaks", "sal-at-pickup"),
    ("Min", "min-speaks", "min-at-pickup"),
)
SECTIONS = (
    ("index", "Cast", "People of Vesper"),
    ("counter", "Encounters", "At the counter"),
    ("places", "Places", "Rooms & outings"),
    ("belongings", "Belongings", "The things they leave"),
    ("papers", "Ren’s papers", "Ren’s papers"),
    ("inventory", "Inventory icons", "The inventory"),
)
NAMES = {
    "year-ticket-held": "Ren’s last ticket",
    "year-ticket-pocket": "The darned lining",
    "year-ticket-glass": "Under the counter glass",
    "paper-ferry-stencil": "The ferry stencil", "paper-bus-transfer": "Kit’s transfer",
    "paper-set-list": "June’s set list",
    "paper-ferry-thumb": "Ren’s thumb against the stencil",
    "paper-transfer-lamplight": "Kit’s transfer held to the light",
    "paper-set-list-count": "Counting May in",
    "pocket-lighthouse": "Lighthouse soft pack",
    "pocket-pilgrim": "Pilgrim hard pack",
    "pocket-mint-tin": "Min’s peppermint tin",
    "pocket-amber-bottle": "The empty amber bottle",
    "pocket-sweet-peas": "Sweet peas",
    "title": "Vesper in the rain", "coat-check": "The coat check", "apartment": "Ren’s flat",
    "apartment-pink-light": "Pink light in the flat", "apartment-dawn": "Dawn at the window",
    "matinee-shared-desk": "Sharing the desk", "rooftop-mint": "Mint on the roof",
    "pier-dawn": "Dawn on the pier", "kit-night-bus": "Kit’s night bus",
    "the-late-fees": "The Late Fees", "matinee-sound-desk": "The sound desk",
    "ren-post-other-side": "The other side of the sign", "ren-workbook": "Ren’s workbook",
    "day-15-ella-and-regular": "Ella and the Regular · Day 15",
    "work-miri": "Miri at work", "work-leon": "Leon at work",
    "sal-and-min-one-slip": "Sal and Min share a slip",
    "ren-coat": "Ren’s coat", "ivo-takes-rens-coat": "Ivo takes Ren’s coat",
    "ivo-returns-rens-coat": "Ivo returns Ren’s coat", "leon-winds-side-b": "Leon winds Side B",
    "ren-post-sign-words": "Nell Mends", "ren-post-sign-nell": "The first coat of lettering",
    "ren-post-sign-room": "Room Six", "ren-post-sign-hours": "Opening hours",
    "ren-post-sign-needle": "The threaded needle", "ren-post-sign-bare-needle": "The bare needle",
}


def plate_label(name):
    if name in NAMES:
        return NAMES[name]
    # The encounter rows share the same shift or room, with a different visitor.
    for title, portrait, _ in CAST[1:]:
        slug = portrait.removesuffix("-speaking").removesuffix("-speaks").removesuffix("-at-the-door")
        if name.endswith("-" + slug):
            setting = name.removesuffix("-" + slug).replace("-", " ").capitalize()
            return f"{title} · {setting}"
        if name.startswith(slug + "-"):
            action = name.removeprefix(slug + "-").replace("-", " ")
            return f"{title} · {action.capitalize()}"
    return name.removeprefix("ren-post-").replace("-", " ").capitalize()


def plate_section(number, name):
    if name.startswith(("ren-post-", "paper-", "year-ticket-")) or name in ("flat-notes", "ren-workbook"):
        return "papers"
    if (name.startswith("pocket-") or 3 <= number <= 22 or 45 <= number <= 51 or 54 == number or
        56 <= number <= 84 or 116 <= number <= 125 or 144 <= number <= 149 or 211 <= number <= 218):
        return "belongings"
    if (26 <= number <= 44 or 88 <= number <= 105 or number in (114, 115) or
        129 <= number <= 134 or 138 <= number <= 143 or
        150 <= number <= 157 or 164 <= number <= 168):
        return "counter"
    return "places"


def array(text, name):
    body = re.search(r"\b" + name + r"\[\]\s*=\s*\{([^}]*)\}", text).group(1)
    return [int(value.strip(), 0) for value in body.split(",") if value.strip()]


def png_icon(path, data, shades):
    # Palette zero is transparent on a CGB sprite. Decode the two row planes
    # exactly as the machine does, including the native RGB555 channel levels.
    rows = bytearray()
    for lo, hi in zip(data[::2], data[1::2]):
        rows.append(0)
        for bit in range(7, -1, -1):
            i = (lo >> bit & 1) | ((hi >> bit & 1) << 1)
            rows.extend(round((shades[i] >> shift & 31) * 255 / 31) for shift in (0, 5, 10))
            rows.append(255 if i else 0)

    def chunk(name, contents):
        return (struct.pack(">I", len(contents)) + name + contents +
                struct.pack(">I", zlib.crc32(name + contents)))

    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 8, 8, 8, 6, 0, 0, 0)) +
                     chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))


def inventory(build, images):
    source = (build / "art_icons.inc").read_text()
    data = array(source, "art_icon_tiles")
    attrs = array(source, "art_icon_palette")
    shades = array(source, "art_icon_colors")
    item_table = (ROOT / "src/content.c").read_text().split("const ItemInfo item_info[ITEM_COUNT] = {")[1].split("};")[0]
    items = re.findall(r'\{\s*"([^"]+)"\s*,\s*"([^"]+)"', item_table)
    if len(data) != 16 * len(items) or len(attrs) != len(items):
        raise ValueError("Inventory names and exported native icon count differ")
    cards = []
    for n, (name, rack_code) in enumerate(items):
        filename = f"icon-{n:02}.png"
        palette = attrs[n] * 4
        png_icon(images / filename, data[n * 16:n * 16 + 16], shades[palette:palette + 4])
        cards.append((filename, name.capitalize().replace("'s", "’s"), rack_code))
    return cards


def card_html(card, icons, turns):
    filename, title, note = map(escape, card)
    anchor = filename.removesuffix(".png") if icons else filename.split("-", 1)[1].removesuffix(".png")
    size = 'width="8" height="8"' if icons else 'width="160" height="88"'
    alternate = ""
    if filename in turns:
        turn_file, _, turn_note = turns[filename]
        alternate = f' data-turn="images/{escape(turn_file)}" data-turn-note="{escape(turn_note)}"'
    return f'''<a class="card" id="{anchor}" href="images/{filename}" data-title="{title}" data-note="{note}"{alternate}>
  <span class="frame"><img loading="lazy" {size} src="images/{filename}" alt=""></span>
  <span class="caption">{title}</span>
</a>'''


def page(section, heading, cards, plate_count, turns):
    icons = section == "inventory"
    nav = " ".join(
        f'<a href="{key}.html"{" aria-current=page" if key == section else ""}>{label}</a>'
        for key, label, _ in SECTIONS)
    entries = "\n".join(card_html(c, icons, turns) for c in cards)
    unit = "people" if section == "index" else "icons" if icons else "plates"
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(heading)} · Nothing Left to Claim</title><link rel="stylesheet" href="gallery.css">
<script defer src="gallery.js"></script></head><body>
<header><div class="bar"><a class="brand" href="index.html">Nothing Left to Claim</a>
<span class="collection">Art gallery</span><a class="game" href="../">Play the game <span aria-hidden="true">↗</span></a></div></header>
<main><nav aria-label="Gallery collections">{nav}</nav>
<div class="intro"><h1>{escape(heading)}</h1><p>{len(cards)} {unit}</p></div>
<div class="grid{' icons' if icons else ''}">{entries}</div>
<footer>{plate_count} cartridge plates <span>·</span> 160 × 88 px <span>·</span> Inventory icons 8 × 8 px</footer></main>
<dialog aria-labelledby="image-title"><div class="viewer-bar"><div><h2 id="image-title"></h2>
<small id="image-note"></small><a id="play-scene" hidden>Play this encounter</a></div><button type="button" id="close">Close</button></div>
<div class="zoom"><img id="image" alt=""></div><div class="viewer-foot">
<button type="button" id="prev">← Previous</button><button type="button" id="turn" hidden>Turn head</button><button type="button" id="next">Next →</button></div></dialog>
</body></html>'''


def build_gallery(build, out):
    manifest = json.loads((build / "art_manifest.json").read_text())
    scenes = manifest["scenes"]
    images = out / "images"
    images.mkdir(parents=True, exist_ok=True)
    groups = {key: [] for key, _, _ in SECTIONS}
    plates = {}
    for scene in scenes:
        name, number = scene["name"], scene["id"]
        filename = f"{number:02}-{name}.png"
        shutil.copyfile(build / "art_preview" / filename, images / filename)
        plates[name] = (filename, plate_label(name), f"Plate {number:03}")

    featured = set()
    turns = {}
    for scene in scenes:
        if "alternate_of" in scene:
            base_name = scenes[scene["alternate_of"]]["name"]
            turns[plates[base_name][0]] = plates[scene["name"]]
            featured.add(scene["name"])
    for title, primary, fallback in CAST:
        key = primary if primary in plates else fallback
        if key in plates:
            filename, _, note = plates[key]
            groups["index"].append((filename, title, note))
            if key.endswith(("-speaking", "-speaks")) or key == "kit-at-the-door":
                featured.add(key)
                turn = title.removeprefix("The ").lower().replace(" ", "-") + "-turn"
                if turn in plates:
                    turns[filename] = plates[turn]
                    featured.add(turn)
    for scene in scenes:
        name = scene["name"]
        if name not in featured:
            groups[plate_section(scene["id"], name)].append(plates[name])
    groups["inventory"] = inventory(build, images)
    for key, _, heading in SECTIONS:
        (out / f"{key}.html").write_text(page(key, heading, groups[key], len(scenes), turns), encoding="utf-8")
    for name in ("gallery.css", "gallery.js"):
        shutil.copyfile(ROOT / "tools" / name, out / name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path, help="directory containing the ROM art export")
    parser.add_argument("output", type=Path, help="gallery directory")
    args = parser.parse_args()
    build_gallery(args.build, args.output)
