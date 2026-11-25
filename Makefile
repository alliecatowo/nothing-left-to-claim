TOOLCHAIN ?= $(HOME)/Library/Application Support/modretro-chromatic/toolchain/.local
GBDK ?= $(TOOLCHAIN)/gbdk
LCC ?= $(GBDK)/bin/lcc
PYTHON ?= python3
PYBOY_PY ?= $(TOOLCHAIN)/pyboy-venv/bin/python
BUILD := build
ROM := $(BUILD)/nothing-left-to-claim.gbc
SOURCES := $(wildcard src/*.c)
HEADERS := $(wildcard src/*.h src/*.inc)
ART_FILES := $(wildcard tools/art*.py art/* art/*/*)

.PHONY: all test verify verify-preview clean
all: $(ROM)

$(BUILD)/art.inc: $(ART_FILES)
	$(PYTHON) tools/art_build.py --out $(BUILD)

$(ROM): $(SOURCES) $(HEADERS) $(BUILD)/art.inc tools/memory_report.py Makefile
	"$(LCC)" -I$(BUILD) -Wm-yC -Wm-yt0x1b -Wm-yo64 -Wm-ya1 -Wm-ynNOTHINGLEFT -Wl-m -o $@ $(SOURCES) $(BUILD)/art_bank_*.c
	$(PYTHON) tools/memory_report.py $(ROM)

test:
	mkdir -p $(BUILD)
	$(CC) -std=c99 -Wall -Wextra -Werror -Isrc src/world.c src/world_transfers.c src/belongings.c src/ledger.c tests/world_test.c -o $(BUILD)/world_test
	$(BUILD)/world_test
	$(PYTHON) -B tests/content_test.py
	$(PYTHON) -B tests/art_palette_test.py

verify: $(ROM) test
	"$(PYBOY_PY)" -B tests/playthrough.py $(ROM) --runtime $(BUILD)/runtime --frames $(BUILD)/test-frames
	"$(PYBOY_PY)" -B tests/edge_cases.py $(ROM) --frames $(BUILD)/edge-frames
	"$(PYBOY_PY)" -B tests/ledger_playthrough.py $(ROM) --frames $(BUILD)/ledger-frames
	"$(PYBOY_PY)" -B tests/workbook_playthrough.py $(ROM) --frames $(BUILD)/workbook-frames
	"$(PYBOY_PY)" -B tests/ren_life_playthrough.py $(ROM) --frames $(BUILD)/ren-life-frames
	"$(PYBOY_PY)" -B tests/paper_letters_playthrough.py $(ROM) --frames $(BUILD)/paper-frames
	"$(PYBOY_PY)" -B tests/new_belongings_playthrough.py $(ROM) --frames $(BUILD)/belonging-frames
	"$(PYBOY_PY)" -B tests/pocket_playthrough.py $(ROM) --frames $(BUILD)/pocket-frames
	"$(PYBOY_PY)" -B tests/last_ticket_playthrough.py $(ROM)
	"$(PYBOY_PY)" -B tests/kit_motion.py $(ROM) --frames $(BUILD)/kit-motion
	"$(PYBOY_PY)" -B tests/campaign_playthrough.py $(ROM) --frames $(BUILD)/campaign-frames --runtime $(BUILD)/campaign-runtime --art-build $(BUILD)

verify-preview: $(ROM)
	$(PYTHON) -B tools/preview.py --prepare-only
	node --check $(BUILD)/preview/js/script.js
	"$(PYBOY_PY)" -B tests/preview_roundtrip.py

clean:
	rm -rf $(BUILD)
