"""Check the authored pages against the handheld's text panel."""

import ast
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parent.parent
C_STRING = re.compile(r'"(?:\\.|[^"\\])*"')


class ContentLayoutTest(unittest.TestCase):
    def test_pages_fit_panel(self):
        pages = 0
        limits = {
            "content.c": (3, 18),
            "opening_service.c": (3, 18),
            "pocket_keepsakes.c": (3, 18),
            "campaign.c": (3, 18),
            "tea_map.c": (3, 18),
            "matinee.c": (3, 18),
            "visitors.c": (3, 18),
            "year.c": (3, 18),
            "year_ending.c": (3, 19),
            "year_room.c": (3, 18),
            "year_weeks.inc": (3, 19),
            "home_radio.c": (3, 18),
            "game_help.c": (4, 19),
            "rack_ui.c": (1, 19),
            "belongings_ui.c": (1, 19),
            "home_notes.c": (4, 18),
            "ren_life.c": (3, 19),
            "workbook.c": (6, 19),
        }
        for name, (height, label_width) in limits.items():
            path = ROOT / "src" / name
            for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if line.lstrip().startswith("#"):
                    continue
                for literal in C_STRING.finditer(line):
                    page = ast.literal_eval(literal.group())
                    rows = page.split("\n")
                    pages += 1
                    with self.subTest(file=path.name, line=line_number, page=page):
                        self.assertLessEqual(len(rows), height)
                        for row in rows:
                            self.assertLessEqual(len(row), label_width if len(rows) == 1 else 18)
                            self.assertTrue(
                                all(" " <= glyph <= "_" or "a" <= glyph <= "z" for glyph in row),
                                "Text contains a glyph the ROM cannot render",
                            )
        self.assertGreater(pages, 0)

    def test_saved_ticket_memory_pages(self):
        header = (ROOT / "src/year_ending.h").read_text()
        source = (ROOT / "src/year_ending.c").read_text()
        memory_count = re.search(r"TICKET_MEMORIES\s*=\s*(\d+)", header)
        table = re.search(r"static const char \*const memories\[\] = \{(.*?)\};", source, re.S)
        self.assertIsNotNone(memory_count)
        self.assertIsNotNone(table)
        pages = [ast.literal_eval(match[0]) for match in C_STRING.finditer(table[1])]
        # v8 stores the index of one of these 16 memories in Ren's coat.
        self.assertEqual(int(memory_count[1]), 16)
        self.assertEqual(len(pages), 16)
        self.assertEqual(len(set(pages)), 16)
        self.assertTrue(all(len(page.splitlines()) == 3 for page in pages))


if __name__ == "__main__":
    unittest.main()
