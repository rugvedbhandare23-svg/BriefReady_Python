# BriefReady — Python Edition

A pure-Python desktop app (Tkinter) + CLI port of **BriefReady** with **zero third-party dependencies**. Paste any vague, detailed, messy, or mixed-language (Hinglish) client request and see every decision marked **Confirmed**, **Unclear**, or **Missing** — tied word for word to the client’s own text.

## Highlights

- **Modern editorial desktop GUI (no HTML required to run):** Light & dark themes, custom vector logo, circular readiness gauge, clickable inline highlights in the original wording, filterable finding cards, and a live bottom status bar.
- **4-tab workspace:**
  1. **Overview & Review** — highlighted original text, verbatim provenance check, readiness arc gauge, filterable findings.
  2. **Client Questions** — priority-badged open questions, live inline answers, *Copy Message*, *Export Sheet (.txt)*, *Export Sheet (.html)*, and a *Paste Answers* drawer (`Q1:/A1:` or numbered lists).
  3. **Draft Brief** — 12 editable fields, unclear hints, editable deliverables checklist, copy or save as `.md`.
  4. **Accuracy Benchmark** — live evaluation over `tests/labelled.json` (40 requests / 480 decisions) with KPI cards, Before vs. After bar chart, 3×3 confusion matrix, and per-decision accuracy strip.
- **Informal & Hinglish word list (`HINGLISH` in `engine.py`):** Handles phrases like *"jaldi"*, *"thoda"*, *"kuch aisa"*, *"ASAP bhai"*, *"next week tak"*, *"20k ke around"*, *"photo aur logo main bhej dunga"*, *"domain mere paas hai"*, and *"half advance de dunga"*.
- **CLI mode included:** Run headlessly in any terminal without a display.

## Run

Requires **Python 3.10+** (standard library only — `tkinter` comes bundled on Windows/macOS and via `python3-tk` on Debian/Ubuntu).

```bash
python3 app.py                 # launch the desktop GUI
python3 app.py --sample 3      # open GUI preloaded with the Hinglish sample
python3 app.py --cli           # interactive terminal mode
python3 app.py --file msg.txt  # analyze a request file in the terminal
python3 app.py --benchmark     # print accuracy report in the terminal
```

## Tests & measured accuracy

```bash
python3 tests/run.py
python3 tests/run.py --misses
```

**34 passed, 0 failed** — identical **480/480 (100.0%)** in-sample accuracy on the 40-request labelled benchmark (up from baseline **87.9% overall / 91.9% English / 75.8% Hinglish**), with **0 invented quotes** across all 40 requests.

## Files

```
briefready-python/
├── app.py               # Tkinter desktop GUI + CLI entry point
├── engine.py            # Rule engine (D, FE, HINGLISH), answer sheets & evaluator
├── ui_theme.py          # Light/dark palettes, fonts, gauge, chart & card widgets
├── requirements.txt     # Notes: stdlib only (no pip install needed)
├── tests/
│   ├── labelled.json    # 40 hand-labelled requests (480 decisions)
│   └── run.py           # Test suite & accuracy evaluator
└── README.md
```

## Licence

MIT © 2026 Rugved Ramesh Bhandare
