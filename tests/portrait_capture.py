"""Match each visitor's counter and dialogue performances to the compiled plate maps."""

from collections import defaultdict
import json
import re


def watch_turn(game, frames, wide, expected=True):
    """Inspect every displayed frame while the player waits at a settled shot."""
    machine = game.machine
    def pixels(box):
        return machine.screen.image.crop(box).tobytes()

    art_box = (0, 8, 160, 96)
    initial = previous = pixels(art_box)
    header = pixels((0, 0, 160, 8))
    # Dialogue may still be revealing glyphs in rows 13..16.
    hud_box = (0, 96, 160, 144 if wide else 104)
    hud = pixels(hud_box)
    changes = 0
    for frame in range(frames):
        machine.tick(1, True, False)
        assert machine.memory[0xFF40] & 0x80, f"LCD off on waiting frame {frame}"
        assert pixels((0, 0, 160, 8)) == header, f"Header flicker on waiting frame {frame}"
        assert pixels(hud_box) == hud, f"Controls/speaker flicker on waiting frame {frame}"
        current = pixels(art_box)
        if current != previous:
            changes += 1
            previous = current
    assert changes == int(expected), f"Expected {int(expected)} clean pose transition, saw {changes}"
    assert (previous != initial) == expected


class PortraitCapture:
    def __init__(self, build, output):
        self.output = output
        self.pending = defaultdict(list)
        scenes = json.loads((build / "art_manifest.json").read_text())["scenes"]
        by_name = {s["name"]: s for s in scenes}
        sources = {}

        def planes(scene):
            bank = scene["bank"]
            if bank not in sources:
                sources[bank] = (build / f"art_bank_{bank}.c").read_text()
            result = []
            for prefix in ("map", "attrs"):
                body = re.search(rf"\b{prefix}_{scene['id']}\[\]\s*=\s*\{{([^}}]+)", sources[bank])[1]
                result.append(bytes(int(v, 16) for v in re.findall(r"0x[\da-f]+", body)))
            return tuple(result)

        for second in scenes:
            name = second["name"]
            if name.endswith("-turn"):
                slug = name.removesuffix("-turn")
                base = (by_name["kit-at-the-door"] if slug == "kit" else
                        by_name.get(slug + "-speaks") or by_name[slug + "-speaking"])
                wide = False
            elif "alternate_of" in second:
                slug = name.removesuffix("-wait")
                base = scenes[second["alternate_of"]]
                wide = True
            else:
                continue
            first_map = planes(base)
            key = first_map[0][100:120]
            self.pending[key].append((slug, wide, first_map, planes(second)))
        assert sum(map(len, self.pending.values())) == 28
        if output:
            for folder in ("turns", "waiting", "waiting-turns"):
                (output / folder).mkdir(parents=True, exist_ok=True)

    @staticmethod
    def live_map(game):
        mem = game.machine.memory
        base = 0x9C00 if mem[0xFF40] & 8 else 0x9800
        return tuple(b"".join(bytes(mem[bank, p:p + 20]) for p in range(base + 32, base + 384, 32))
                     for bank in (0, 1))

    def observe(self, game):
        if not self.pending:
            return
        memory = game.machine.memory
        mid = (0x9C00 if memory[0xFF40] & 8 else 0x9800) + 6 * 32
        key = bytes(memory[0, mid:mid + 20])
        if key not in self.pending:
            return
        actual = self.live_map(game)
        for candidate in self.pending[key]:
            slug, wide, initial, held = candidate
            if actual != initial:
                continue
            rows = game.screen()
            if wide:
                if "SEL RACK" not in rows[17]:
                    continue
            elif rows[12].strip() != slug.replace("-", " ").upper():
                continue
            if self.output:
                prefix = "waiting/" if wide else ""
                game.machine.screen.image.save(self.output / f"{prefix}{slug}.png")
            watch_turn(game, 200 if wide else 150, wide)
            assert self.live_map(game) == held, f"{slug} failed to turn in the {'wide' if wide else 'dialogue'} shot"
            assert rows[12] == game.screen()[12], f"Head motion changed the active screen for {slug}"
            if self.output:
                prefix = "waiting-turns" if wide else "turns"
                game.machine.screen.image.save(self.output / f"{prefix}/{slug}.png")
            self.pending[key].remove(candidate)
            if not self.pending[key]:
                del self.pending[key]
            break

    def finish(self):
        missing = [(slug, "wide" if wide else "close") for group in self.pending.values()
                   for slug, wide, *_ in group]
        assert not missing, f"Missing portrait performances during play: {missing}"
